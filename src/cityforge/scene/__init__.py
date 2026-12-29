"""Trusted fixture compiler. All three profiles share export and verification."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import trimesh

from cityforge.compiler import (
    APPROVED,
    FIXTURE,
    certify,
    digest,
    inputs,
    read_bundle,
    regular_tree,
    run_reference,
    save,
)
from cityforge.compiler.artifacts import ROOT, sidecar, validate_glb
from cityforge.contracts.base import BINARY_LIMIT, require
from cityforge.massing import assemble, example_zones
from cityforge.runtime import exclusive

from . import st_marys
from .details import Assembly, Face, ashlar, slate

PROFILES = {
    FIXTURE: "structural shell",
    "st_marys": "exterior study",
    "guildhall": "multi-zone envelope",
}
HEIGHTS = {FIXTURE: 9.0, "st_marys": 61.0, "guildhall": 9.0}


def guildhall():
    """Exercise the same Gothic details on an unrelated synthetic building."""
    model = Assembly()
    for name, mesh in assemble(example_zones()).items():
        model.group = name
        model.put(
            mesh.vertices,
            mesh.faces,
            slate if name.endswith("_roof") else (185, 152, 121),
        )
    model.group = "masonry"
    front = Face(model, 0, 0, 0)
    front.blocks(13, 0, 6, 6.5)
    for u in (0.5, 3.5, 6.5, 9.5, 12.5):
        front.pier(u, 5.25, 0.48, 0.45)
    for u in (2, 5, 8, 11):
        front.tracery(u, 1.15, 1.8, 4)
    front.rect(6.5, 5.78, 13, 0.22, 0, 0.22, ashlar)
    west = Face(model, 0, 4, -90)
    west.blocks(8, 0, 6)
    west.circle(0, 6.58, 1.05, 0.02)
    west.portal(0, 0.12, 2.55, 4.7)
    for u in (-2.75, 2.75):
        west.lancet(u, 1.2, 1.05, 3.6)
        west.pier(u * 1.27, 5.25, 0.45, 0.45)
    # Cover the exposed porch and wing. Lead seams follow each roof pitch.
    Face(model, 15, 0, 0).blocks(4, 0, 3)
    Face(model, 16, 3, 0).blocks(6, 3.2, 4)
    Face(model, 18, 3, 0).blocks(2, 0, 3.2)
    Face(model, 17, 1.5, 90).blocks(3, 0, 3)
    Face(model, 19, 7.5, 90).blocks(9, 0, 4)
    Face(model, 16, 12, 180).blocks(6, 0, 4)
    Face(model, 6.5, 8, 180).blocks(13, 0, 6)
    Face(model, 13, 10, -90).blocks(4, 0, 4)
    for sign in (-1, 1):
        for x in np.linspace(0, 13, 18):
            model.beam((x, 4, 8.96), (x, 4 + sign * 4, 6), 0.065, (110, 116, 120))
        for y in np.linspace(3, 12, 13):
            model.beam((16, y, 5.96), (16 + sign * 3, y, 4), 0.065, (110, 116, 120))
    model.box((6.5, 4, 8.94), (13.1, 0.24, 0.12), ashlar)
    model.box((16, 7.5, 5.94), (0.22, 9.1, 0.12), ashlar)
    Face(model, 15, 0, 0).portal(0, 0.12, 1.42, 2.42)
    for side in (Face(model, 19, 7.5, 90), Face(model, 16, 12, 180)):
        for u in (-1.75, 0, 1.75):
            side.lancet(u, 0.8, 1.0, 2.6)
    for i in range(5):
        Face(model, 6.5, 8, 180).lancet((i - 2) * 2.5, 1.3, 1.4, 3.8)
    return model.scene()


def reference(folder, *, generate):
    target = folder / "inputs"
    if generate:
        source = ROOT / "fixtures" / FIXTURE
        inputs(source)
        target.mkdir()
        for key in APPROVED:
            (target / key).write_bytes((source / key).read_bytes())
        inputs(target)
        run_reference(folder, target)
    spec, facts, *_ = inputs(target)
    bundle = certify(read_bundle(folder), spec, facts).bundle
    model = Assembly()
    for name, mesh in bundle.arrays:
        model.group = name
        model.put(mesh.vertices, mesh.faces, None)
    return model.scene(), bundle, spec


def check_meshes(scene, expected):
    names = set(expected.geometry)
    require(
        names and set(scene.geometry) == names == set(scene.graph.nodes_geometry),
        "scene membership",
    )
    counts = {}
    for name in sorted(names):
        matrix, key = scene.graph[name]
        require(key == name and np.array_equal(matrix, np.eye(4)), "node placement")
        mesh = scene.geometry[name]
        original = expected.geometry[name]
        require(
            len(mesh.faces) > 0
            and np.isfinite(mesh.vertices).all()
            and mesh.area_faces.min() > 1e-12,
            "invalid triangles",
        )
        require(
            np.array_equal(mesh.faces, original.faces)
            and np.array_equal(mesh.vertices, original.vertices.astype(np.float32)),
            "geometry changed",
        )
        if original.visual.kind == "vertex":
            require(
                np.array_equal(
                    mesh.visual.vertex_colors, original.visual.vertex_colors
                ),
                "colours changed",
            )
        counts[name] = len(mesh.faces)
    return counts


def measure(folder, fixture, expected):
    path = folder / "asset.glb"
    require(path.stat().st_size <= BINARY_LIMIT, "GLB size")
    issues = validate_glb(path)["issues"]
    scene = trimesh.load_scene(path, process=False)
    counts = check_meshes(scene, expected)
    require(
        np.allclose(scene.bounds[:, 1], [0, HEIGHTS[fixture]], rtol=0, atol=1e-5),
        "height",
    )
    if fixture == "guildhall":
        for name, mesh in scene.geometry.items():
            if name != "masonry":
                require(mesh.is_volume, "open zone")
    if fixture == "st_marys":
        require(
            scene.geometry["Spire"].bounds[1, 1] == 61
            and scene.geometry["Tower"].bounds[0, 2] > 0,
            "tower",
        )
    return {
        "schema_version": "0.2",
        "fixture": fixture,
        "profile": PROFILES[fixture],
        "glb_sha256": digest(path),
        "bounds_y_up_m": scene.bounds.tolist(),
        "triangles": counts,
        "errors": issues["numErrors"],
        "warnings": issues["numWarnings"],
    }


def process(folder, fixture, *, generate):
    require(fixture in PROFILES, "unknown scene")
    if fixture == FIXTURE:
        expected, bundle, spec = reference(folder, generate=generate)
    else:
        expected = st_marys.build() if fixture == "st_marys" else guildhall()
    path = folder / "asset.glb"
    if generate:
        expected.export(path)
    report = measure(folder, fixture, expected)
    if fixture == FIXTURE:
        manifest = sidecar(bundle, spec, path)
        manifest.bind(spec, bundle.model, path.read_bytes())
        if generate:
            save(folder / "manifest.json", manifest)
        require(
            (folder / "manifest.json").read_bytes() == manifest.canonical(),
            "stale manifest",
        )
        report["manifest_sha256"] = digest(folder / "manifest.json")
    record = folder / "scene.json"
    raw = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if generate:
        record.write_text(raw)
    require(record.read_text() == raw, "stale scene report")
    return report


def compile_scene(root, fixture):
    out = Path(root).absolute()
    with exclusive(out):
        dest = out / "scene"
        require(not dest.exists(), "use a fresh output directory")
        with TemporaryDirectory(dir=out) as work:
            folder = Path(work)
            report = process(folder, fixture, generate=True)
            folder.rename(dest)
            return report


def inspect_scene(root):
    folder = Path(root).absolute() / "scene"
    regular_tree(folder)
    record = folder / "scene.json"
    require(record.stat().st_size < 65536, "oversized report")
    return process(folder, json.loads(record.read_bytes())["fixture"], generate=False)
