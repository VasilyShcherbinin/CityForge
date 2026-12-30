"""Eastern-sector regressions against the source outlines and height samples."""

import json

import numpy as np
import shapely as sh
from shapely.affinity import translate

from cityforge.ocean import peartree, profiles
from cityforge.ocean.district import BASE, polygons
from cityforge.ocean.review import face_ranges, roof_check
from cityforge.scene.details import Assembly


def test_peartree_elevations():
    features = json.loads((profiles.DATA / "itchen.geojson").read_bytes())["features"]
    grid = np.load(profiles.DATA / "profiles.npz")["heights"]
    sites = {
        f["id"]: translate(sh.geometry.shape(f["geometry"]), -442960, -110840)
        for f in features
        if f["id"] in peartree.IDS
    }
    assert sites.keys() == peartree.IDS
    for key, site in sites.items():
        (p,) = polygons(site)
        m = Assembly()
        height, _ = peartree.build(m, p, {"osm_id": key}, 8, None)
        scene = m.scene()
        fit = roof_check(scene, face_ranges(m, {}), profiles.samples(p, grid), BASE)
        assert fit["hits"] == fit["cells"] and fit["median"] < 1.2
        assert abs(scene.bounds[1][1] - BASE - height) < 0.02
        assert "Balconies" not in m.parts
        for mesh in scene.geometry.values():
            assert np.isfinite(mesh.vertices).all()
            assert mesh.area_faces.min() > 1e-9
        if key == peartree.CHURCH:
            assert height > 11
            assert len(m.parts["Glass"]) >= 15
        else:
            assert len(m.parts["Roof_tiles"]) == 3
            assert "Joinery" in m.parts
