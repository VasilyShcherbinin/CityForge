"""Terminus Terrace retains mapped ownership and the two facing elevations."""

import json

import numpy as np
import shapely as sh
from shapely.affinity import translate

from cityforge.ocean import profiles, terminus
from cityforge.ocean.district import polygons
from cityforge.scene.details import Assembly


def test_terminus():
    sites = {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            dict(f["properties"], osm_id=f["id"]),
        )
        for f in json.loads((profiles.DATA / "itchen.geojson").read_bytes())["features"]
        if f["id"] in terminus.IDS
    }
    assert sites.keys() == terminus.IDS
    original = sites[terminus.HOTEL][0]
    terminus.partition(sites)
    main = sites[terminus.HOTEL][0]
    cafe = sites[terminus.CAFE][0]
    assert main.intersection(cafe).area < 1e-7
    assert original.symmetric_difference(main.union(cafe)).area < 1e-7
    assert len(main.interiors) == 1
    for key, (site, tags) in sites.items():
        m = Assembly()
        (p,) = polygons(site)
        height, _ = terminus.build(m, p, tags, 12, None)
        assert height > 0 and "Glass" in m.parts
        arches = [v for v, _, _ in m.parts["Glass"] if len(v) == 18]
        if key == terminus.KEEP:
            assert len(arches) == 8
            assert "Balconies" not in m.parts
        if key in terminus.HOUSES:
            assert len(arches) == 1, key
            assert "Roof_tiles" in m.parts
        for parts in m.parts.values():
            for vertices, _, _ in parts:
                assert np.isfinite(vertices).all()
