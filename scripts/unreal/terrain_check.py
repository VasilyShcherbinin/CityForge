import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

from cityforge.ocean.terrain import Terrain

d = Path(sys.argv[1])
r = json.loads((d / "report.json").read_text())
assert r["glb_sha256"] == hashlib.sha256((d / "model.glb").read_bytes()).hexdigest()
assert (
    r["flat_sha256"] == hashlib.sha256((d / "comparison.glb").read_bytes()).hexdigest()
)
s = trimesh.load_scene(d / "model.glb", process=False)
old = trimesh.load_scene(d / "comparison.glb", process=False)
ground = Terrain.__new__(Terrain)
ground.grid = np.array(r["terrain"]["cm"]) / 100
assert all(
    np.isfinite(m.vertices).all() and m.area_faces.min() > 1e-12
    for m in s.geometry.values()
)
for k in ["Water", "Boats", "Pontoons"]:
    assert np.array_equal(old.geometry[k].vertices, s.geometry[k].vertices)
for k, z in [
    ("Land", 0),
    ("Grass", 0.01),
    ("Roads", 0.05),
    ("Paths", 0.025),
    ("Car_Parks", 0.015),
    ("Promenade", 0.018),
    ("Precinct", 0.018),
]:
    mesh = s.geometry[k]
    centers = mesh.triangles_center
    diff = abs(centers[:, 1] - ground(centers[:, [0, 2]] * [1, -1]) - z)
    print(k, len(diff), diff.max())
    assert diff.max() < 1e-4
rows = r["buildings"] + r["extension"]
assert len({b["id"] for b in rows}) == 4978
for row in rows:
    for key, (a, b) in row["faces"].items():
        mesh = s.geometry[key]
        assert 0 <= a < b <= len(mesh.faces), (row["id"], key)
        if key == "Foundations":
            continue
        ids = mesh.faces[a:b]
        flat = old.geometry[key]
        assert np.array_equal(flat.faces[a:b], ids)
        assert (
            np.max(
                abs(
                    (mesh.vertices[ids] - flat.vertices[ids])
                    - [0, row["ground"] - 2.6, 0]
                )
            )
            < 0.0001
        ), (key, row["id"])
print("Verified 4978 rigid building shifts, land, paving, paths and water.")
