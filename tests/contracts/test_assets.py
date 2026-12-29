import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest

from cityforge.contracts import (
    AssetManifest,
    BuildingModel,
    BuildingSpec,
    FixtureFacts,
    MeshArrays,
    ModelBundle,
)
from cityforge.contracts.base import AXIS

ROOT = Path("fixtures/reference_building")
SPEC = BuildingSpec.read(ROOT / "spec.json")
FACTS = FixtureFacts.read(ROOT / "facts.json")


def parse(cls, data):
    return cls.parse(json.dumps(data).encode())


def example():
    # Only a structural example. Independent WP05 geometry checks must reject dummy solids.
    nodes = []
    openings = []
    meshes = []

    def add(id, p, level, kind, edge=None):
        ids = [id + "_mesh"] if kind == "solid" else []
        nodes.append(
            {
                "id": id,
                "parent_id": p,
                "kind": kind,
                "level": level,
                "mesh_ids": ids,
                "edge_id": edge,
            }
        )
        if ids:
            meshes.append(
                {
                    "id": ids[0],
                    "node_id": id,
                    "material_id": "gray",
                    "vertex_count": 3,
                    "face_count": 1,
                    "vertices_hash": "0" * 64,
                    "faces_hash": "0" * 64,
                }
            )

    add("site", None, 0, "site")
    add("zone0", "site", 1, "zone")
    for i in range(3):
        band = f"s{i}"
        add(band, "zone0", 2, "storey")
        for k in range(4):
            facade = f"side_{i}_{k}"
            add(facade, band, 3, "facade", f"zone0_0_{k}")
            add("w" + facade, facade, 4, "wall")
            add("solid" + facade, "w" + facade, 5, "solid")
    for o in FACTS.openings:
        facade = "side_" + o.storey_id[1] + "_0"
        add(o.id, facade, 4, o.kind)
        add("cut" + o.id, o.id, 5, "cutter")
        slot = o.model_dump(exclude={"kind"})
        slot.update(
            depth_m=0.25,
            local_to_building=[
                [1, 0, 0, o.u_m],
                [0, 1, 0, 0],
                [0, 0, 1, int(o.storey_id[1]) * 3 + o.z_m],
                [0, 0, 0, 1],
            ],
        )
        openings.append(
            {"id": o.id, "kind": o.kind, "wall_id": "w" + facade, "slot": slot}
        )
    add("top", "s2", 3, "roof_system")
    add("roof", "top", 4, "roof")
    add("slab", "roof", 5, "solid")
    return {
        "schema_version": "1.0",
        "spec_hash": SPEC.digest(),
        "nodes": nodes,
        "openings": openings,
        "meshes": meshes,
        "materials": [{"id": "gray", "rgb": [0.5] * 3}],
    }


def test_model_and_sidecar():
    raw = example()
    model = parse(BuildingModel, raw)
    model.bind(SPEC, FACTS)
    mapping = []
    for i, n in enumerate(model.nodes):
        box = None
        if n.kind in ("window", "door"):
            o = next(o for o in FACTS.openings if o.id == n.id)
            z = int(o.storey_id[1]) * 3 + o.z_m
            box = {
                "min": [o.u_m - 0.6, 0, z],
                "max": [o.u_m + 0.6, 0.25, z + o.height_m],
            }
        mapping.append(
            {
                "id": n.id,
                "slot_bounds": box,
                "primitives": [[k, i, 0] for k in n.mesh_ids],
            }
        )
    args = {
        "schema_version": "1.0",
        "building_id": SPEC.building_id,
        "spec_hash": SPEC.digest(),
        "nodes": raw["nodes"],
        "frame": SPEC.site.frame.model_dump(),
        "model_hash": model.digest(),
        "glb_path": "asset.glb",
        "glb_hash": sha256(b"example").hexdigest(),
        "axis_transform": AXIS,
        "bounds": {"min": [0] * 3, "max": [12, 8, 9]},
        "compiler_version": "example",
        "node_mapping": mapping,
    }
    asset = parse(AssetManifest, args)
    asset.bind(SPEC, model, b"example")
    with pytest.raises(ValueError):
        asset.bind(SPEC, model, b"stale")
    with pytest.raises(ValueError):
        parse(AssetManifest, dict(args, glb_path="../asset.glb"))
    first, second, *_ = [m for m in mapping if m["primitives"]]
    first["primitives"][0][1] = second["primitives"][0][1]
    with pytest.raises(ValueError):
        parse(AssetManifest, args)


@pytest.mark.parametrize(
    "key", ["parent", "material", "ownership", "slot", "wall", "roof"]
)
def test_model_corruption(key):
    data = example()
    if key == "parent":
        data["nodes"][2]["parent_id"] = "s0"
    if key == "material":
        data["meshes"][0]["material_id"] = "bad"
    if key == "ownership":
        data["meshes"][0]["node_id"] = "site"
    if key == "slot":
        data["openings"][0]["slot"]["local_to_building"][1][1] = -1
    if key == "wall":
        data["openings"][0]["wall_id"] = "wside_2_1"
    if key == "roof":
        data["nodes"][-3]["parent_id"] = "s0"
    with pytest.raises(ValueError):
        parse(BuildingModel, data).bind(SPEC, FACTS)


@pytest.mark.parametrize("name", ["first", "second"])
def test_trial_handoff(name):
    folder = Path("trial/evidence") / name
    sidecar = json.loads((folder / "manifest.json").read_text())
    report = json.loads((folder / "report.json").read_text())
    assert sha256((folder / "wall.glb").read_bytes()).hexdigest() == sidecar["glb_hash"]
    assert set(sidecar["openings"]) == {
        o.id for o in FACTS.openings if o.storey_id == "s0" and o.u_m <= 6
    }
    with np.load(folder / "meshes.npz", allow_pickle=False) as a:
        v, f = a["wall_vertices"], a["wall_faces"]
    arrays = MeshArrays(v, f)
    data = example()
    for m in data["meshes"]:
        m.update(
            vertex_count=len(v),
            face_count=len(f),
            vertices_hash=sha256(v.tobytes()).hexdigest(),
            faces_hash=sha256(f.tobytes()).hexdigest(),
        )
    model = parse(BuildingModel, data)
    # Reuse the binary payload for descriptor checks only.
    pairs = tuple((m.id, arrays) for m in model.meshes)
    ModelBundle(model, pairs)
    assert len(f) == 48 and len(v) == 24 and report["exit"] == 0
    with pytest.raises(ValueError):
        arrays.vertices.setflags(write=True)
    v[0, 0] += 1
    with pytest.raises(ValueError):
        ModelBundle(model, ((pairs[0][0], MeshArrays(v, f)), *pairs[1:]))
    f[0, 0] = -1
    with pytest.raises(ValueError):
        MeshArrays(v, f)
