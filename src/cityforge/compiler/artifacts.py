"""Data-only exchange between trusted worker, host and GLB consumers."""

import json
import struct
import subprocess
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

import numpy as np
import trimesh

from cityforge.contracts import AssetManifest, BuildingModel, MeshArrays, ModelBundle
from cityforge.contracts.assets import Mapping
from cityforge.contracts.base import AXIS, BINARY_LIMIT, Box, require

from .oracle import inspect

ROOT = Path(__file__).resolve().parents[3]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, doc):
    path.write_bytes(doc.canonical())


def write_bundle(folder, bundle):
    save(folder / "model.json", bundle.model)
    np.savez(
        folder / "meshes.npz",
        **{
            k + "_" + key: getattr(a, key)
            for k, a in bundle.arrays
            for key in ("vertices", "faces")
        },
    )


def read_bundle(folder):
    model = BuildingModel.read(folder / "model.json")
    path = folder / "meshes.npz"
    require(path.stat().st_size <= BINARY_LIMIT, "archive size")
    with ZipFile(path) as z:
        expected = {
            m.id + "_" + key + ".npy": (count, typ)
            for m in model.meshes
            for key, count, typ in (
                ("vertices", m.vertex_count, "<f8"),
                ("faces", m.face_count, "<i8"),
            )
        }
        require(sorted(z.namelist()) == sorted(expected), "archive members")
        for name, (count, typ) in expected.items():
            info = z.getinfo(name)
            require(
                info.compress_type == ZIP_STORED and info.file_size <= BINARY_LIMIT,
                "compression",
            )
            with z.open(info) as stream:
                require(np.lib.format.read_magic(stream) == (1, 0), "array version")
                shape, order, dtype = np.lib.format.read_array_header_1_0(stream)
                require(
                    shape == (count, 3)
                    and not order
                    and dtype.str == typ
                    and info.file_size == stream.tell() + 24 * count,
                    "array descriptor",
                )
    with np.load(path, allow_pickle=False) as data:
        return ModelBundle(
            model,
            tuple(
                (m.id, MeshArrays(data[m.id + "_vertices"], data[m.id + "_faces"]))
                for m in model.meshes
            ),
        )


@dataclass(frozen=True)
class VerifiedBundle:
    bundle: ModelBundle
    spec_hash: str
    facts_hash: str
    checks: tuple
    metrics: tuple


def certify(bundle, spec, facts):
    return VerifiedBundle(
        bundle, spec.digest(), facts.digest(), *inspect(bundle, spec, facts)
    )


def sidecar(bundle, spec, path):
    glb = path.read_bytes()
    require(
        len(glb) <= BINARY_LIMIT
        and glb[:4] == b"glTF"
        and struct.unpack_from("<I", glb, 8)[0] == len(glb),
        "GLB header",
    )
    doc = json.loads(glb[20 : 20 + struct.unpack_from("<I", glb, 12)[0]])
    require(
        len(doc["buffers"]) == 1
        and "uri" not in doc["buffers"][0]
        and not doc.get("images"),
        "external data",
    )
    ids = {n["name"]: i for i, n in enumerate(doc["nodes"]) if "mesh" in n}
    require(
        len(ids) == len(bundle.arrays) == len(doc["meshes"])
        and all(len(m["primitives"]) == 1 for m in doc["meshes"]),
        "primitive count",
    )
    bounds = {}
    for o in bundle.model.openings:
        s = o.slot
        x, y, z = np.array(s.local_to_building)[:3, 3]
        bounds[o.id] = Box(
            min=(x - s.width_m / 2, y, z),
            max=(x + s.width_m / 2, y + s.depth_m, z + s.height_m),
        )
    mapping = tuple(
        Mapping(
            id=n.id,
            primitives=tuple((k, ids[k], 0) for k in n.mesh_ids),
            slot_bounds=bounds.get(n.id),
        )
        for n in bundle.model.nodes
    )
    return AssetManifest(
        schema_version="1.0",
        building_id=spec.building_id,
        frame=spec.site.frame,
        spec_hash=spec.digest(),
        model_hash=bundle.model.digest(),
        nodes=bundle.model.nodes,
        glb_path="asset.glb",
        glb_hash=sha256(glb).hexdigest(),
        axis_transform=AXIS,
        bounds=Box(min=(0.0, 0.0, 0.0), max=(12.0, 8.0, 9.0)),
        compiler_version="0.1",
        node_mapping=mapping,
    )


def export_glb(verified, spec, artifact_root):
    bundle = verified.bundle
    require(
        verified.spec_hash == spec.digest() == bundle.model.spec_hash, "spec mismatch"
    )
    scene = trimesh.Scene()
    for k, a in bundle.arrays:
        mesh = trimesh.Trimesh(
            a.vertices @ np.array(AXIS)[:3, :3].T, a.faces, process=False
        )
        scene.add_geometry(mesh, node_name=k, geom_name=k)
    path = artifact_root / "asset.glb"
    scene.export(path)
    manifest = sidecar(bundle, spec, path)
    save(artifact_root / "manifest.json", manifest)
    return manifest


def validate_glb(path):
    result = subprocess.run(
        ["node", str(ROOT / "trial/validate.cjs"), str(path)],
        capture_output=True,
        check=True,
        timeout=20,
    )
    report = json.loads(result.stdout)
    require(report["issues"]["numErrors"] == 0, "GLB validator")
    return report


def reload_glb(root, bundle, spec):
    path = root / "asset.glb"
    manifest = AssetManifest.read(root / "manifest.json")
    require(path.stat().st_size <= BINARY_LIMIT, "GLB size")
    require(manifest == sidecar(bundle, spec, path), "stale mapping")
    manifest.bind(spec, bundle.model, path.read_bytes())
    report = validate_glb(path)
    scene = trimesh.load_scene(path, process=False)
    require(
        set(scene.graph.nodes_geometry) == {k for k, _ in bundle.arrays}, "scene nodes"
    )
    for k, a in bundle.arrays:
        transform, geom = scene.graph[k]
        actual = scene.geometry[geom].triangles @ np.array(AXIS)[:3, :3]
        expected = a.vertices[a.faces]
        require(
            np.array_equal(transform, np.eye(4))
            and actual.shape == expected.shape
            and np.linalg.norm(actual - expected, axis=2).max() <= 0.001,
            "GLB triangles",
        )
    return manifest, report
