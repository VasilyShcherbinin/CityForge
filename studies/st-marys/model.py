"""St Mary's, Southampton. Church-local metres: east along nave, north left, Z up."""

import json
import math
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from shapely import Polygon

from cityforge.scene.st_marys import build

HERE = Path(__file__).parent


def save():
    scene = build()
    path = HERE / "st-marys.glb"
    scene.export(path)
    check = trimesh.load_scene(path, process=False)
    assert np.allclose(scene.bounds, check.bounds, atol=1e-5)
    assert set(check.geometry) == set(scene.geometry)
    for name, mesh in scene.geometry.items():
        assert np.max(np.abs(mesh.triangles - check.geometry[name].triangles)) < 1e-5
    assert abs(check.bounds[1, 1] - 61) < 1e-5
    data = json.loads((HERE / "footprint.geojson").read_text())
    coords = np.array(data["geometry"]["coordinates"][0])
    xy = (coords - coords[3]) * [70350, 111260]
    a = math.atan2(*(xy[7] - xy[8])[::-1]) + math.pi
    plan = xy @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) - [
        0,
        6,
    ]
    report = {
        "glb_sha256": sha256(path.read_bytes()).hexdigest(),
        "height_m": float(check.bounds[1, 1]),
        "mapped_area_m2": round(Polygon(plan).area, 2),
        "mapped_local_m": plan.round(2).tolist(),
        "triangles": {k: len(m.faces) for k, m in check.geometry.items()},
    }
    (HERE / "measurements.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


if __name__ == "__main__":
    save()
