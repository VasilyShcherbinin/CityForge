"""Test the measured coordinate frame and continuity of the land overlays."""

import json

import numpy as np
import pytest
import shapely as sh
from shapely.affinity import translate

from cityforge.ocean.district import BASE, sheet
from cityforge.ocean.itchen import DECK, MAP, crossing
from cityforge.ocean.terrain import Terrain, cut, drape
from cityforge.scene.details import Assembly


@pytest.fixture(scope="module")
def site():
    features = {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            f["properties"],
        )
        for f in json.loads(MAP.read_bytes())["features"]
    }
    water = sh.union_all(
        [g for g, t in features.values() if t.get("natural") == "water"]
    )
    return Terrain(water, features["way/497396512"][0]), features


def test_datum_and_orientation(site):
    ground, features = site
    assert ground.grid.shape == (259, 431)
    assert np.isfinite(ground.grid).all()
    assert ground.grid.min() > 0 and 33 < ground.grid.max() < 35
    for key, expected in [
        ("way/27050359", 10.5),
        ("way/30914400", 3.3),
        ("way/185281223", 4.9),
        ("relation/3369797", 15),
    ]:
        ring = features[key][0].exterior.segmentize(2)
        assert np.median(ground(ring.coords)) == pytest.approx(expected, abs=1)
    # The sloping approach from the Westquay precinct to the Bargate.
    assert ground((-965, 799)) - ground((-1170, 750)) > 5


def test_shared_facets(site):
    ground, _ = site
    # Cross the join of the two rasters, then a long diagonal through town.
    for points in [
        [(-805, 810), (-640, 820), (-780, 870)],
        [(-1340, 642), (-916, 925), (-1161, 830)],
    ]:
        a, b, c = np.array(points, dtype=float)
        triangles = cut(np.array([[a, b, c]]))
        area = np.linalg.det(triangles[:, 1:] - triangles[:, :1]) / 2
        assert area.min() >= -1e-8
        assert area.sum() == pytest.approx(sh.Polygon(points).area)
        assert ground(triangles.mean(axis=1)) == pytest.approx(
            ground(triangles).mean(axis=1)
        )
        m = Assembly()
        sheet(m, sh.Polygon(points), BASE + 0.05, (86, 86, 85))
        road = drape(m.scene().geometry["details"], ground)
        x, h, z = road.triangles_center.T
        assert h - ground(np.column_stack([x, -z])) == pytest.approx(0.05, abs=0.0001)


def test_bridge_ground_contacts(site):
    ground, features = site
    m = Assembly()
    crossing(m, features, ground)
    scene = m.scene()
    deck = scene.geometry["Itchen_Bridge"]
    axis, t = features[DECK]
    assert deck.bounds[1, 1] == pytest.approx(max(t["deck"]) + 1.33, abs=0.15)
    assert deck.bounds[1, 1] > ground(axis.interpolate(400).coords[0]) + 20
    for key in ["way/154260056", "way/979561312"]:
        road = features[key][0]
        end = max(road.coords, key=lambda pt: axis.distance(sh.Point(pt)))
        x, h, z = deck.vertices.T
        at_end = np.hypot(x - end[0], z + end[1]) < 6
        assert np.min(abs(h[at_end] - ground(end))) < 0.15
