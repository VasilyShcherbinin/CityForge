import json

import numpy as np
import shapely as sh

from cityforge.ocean import commercial, profiles
from cityforge.ocean.district import BASE, polygons
from cityforge.scene.details import Assembly


def test_wyndham_units_and_pilotis():
    seen = set()
    for record in json.loads((profiles.DATA / "itchen.geojson").read_bytes())[
        "features"
    ]:
        key = record["id"]
        if key not in commercial.COURT_SHOPS and key != commercial.COURT:
            continue
        seen.add(key)
        g = sh.affinity.translate(
            sh.geometry.shape(record["geometry"]), -442960, -110840
        )
        (p,) = polygons(g)
        m = Assembly()
        height = commercial.build(m, p, 19.86, {"osm_id": key}, None)
        for parts in m.parts.values():
            for v, t, _ in parts:
                a, b, c = v[t].transpose(1, 0, 2)
                assert np.all(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-9)
        if key == commercial.COURT:
            assert height > 25
            assert (
                min(v[:, 2].min() for v, _, _ in m.parts["Glass"])
                > BASE + commercial.SOFFIT
            )
        else:
            assert 2.6 < height < 4
            assert np.isclose(height + commercial.COURT_SHOPS[key], commercial.SOFFIT)
    assert seen == commercial.COURT_SHOPS.keys() | {commercial.COURT}
