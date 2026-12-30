import json

import numpy as np
import shapely as sh
from shapely.affinity import translate

from cityforge.ocean import profiles, tudor
from cityforge.ocean.district import BASE, polygons
from cityforge.scene.details import Assembly


def test_museum_frontage():
    row = next(
        f
        for f in json.loads((profiles.DATA / "itchen.geojson").read_bytes())["features"]
        if f["id"] in tudor.IDS
    )
    (p,) = polygons(translate(sh.geometry.shape(row["geometry"]), -442960, -110840))
    m = Assembly()
    height, name = tudor.build(m, p, row["properties"], 8.63, None)
    assert name == "Tudor House Museum"
    assert len([v for v, _, _ in m.parts["Stonework"] if len(v) == 3]) == 4
    assert len(m.parts["Glass"]) > 30
    top = 0
    for parts in m.parts.values():
        triangles = np.concatenate([vertices[faces] for vertices, faces, _ in parts])
        assert np.isfinite(triangles).all()
        top = max(top, np.max(triangles[:, :, 2]))
        a, b, c = triangles.transpose(1, 0, 2)
        assert np.linalg.norm(np.cross(b - a, c - a), axis=1).min() > 1e-8
    assert np.isclose(BASE + height, top)
