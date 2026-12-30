"""Geographic regression checks for the waterfront extension."""

import json

import numpy as np
import pytest
import shapely as sh
import trimesh
from shapely.affinity import translate

from cityforge.ocean.itchen import (
    DECK,
    FRAME,
    MAP,
    SPIRE,
    STADIUM,
    church,
    crossing,
    stadium,
)
from cityforge.scene.details import Assembly


@pytest.fixture(scope="module")
def features():
    return {
        f["id"]: (
            translate(sh.geometry.shape(f["geometry"]), -442960, -110840),
            f["properties"],
        )
        for f in json.loads(MAP.read_bytes())["features"]
    }


def test_crossing(features):
    river = features["relation/3534881"][0]
    axis, tags = features[DECK]
    assert axis.length == pytest.approx(774, abs=1)
    assert river.contains(axis.interpolate(400))
    assert not river.intersects(axis.boundary)
    assert len(tags["deck"]) == 81
    m = Assembly()
    crossing(m, features)
    scene = m.scene()
    deck = scene.geometry["Itchen_Bridge"]
    assert deck.bounds[0, 0] < axis.bounds[0] and deck.bounds[1, 0] > axis.bounds[2]
    assert 28 < deck.bounds[1, 1] < 30
    assert scene.geometry["Itchen_Piers"].bounds[0, 1] <= 0
    assert all(g.area_faces.min() > 0 for g in scene.geometry.values())


def test_landmarks(features):
    site = features[SPIRE][0]
    scene = trimesh.Scene()
    church(scene, site)
    model = scene.geometry["St_Marys_Church"]
    assert model.bounds[1, 1] == pytest.approx(63.6, abs=0.1)
    x, _, z = model.vertices[np.argmax(model.vertices[:, 1])]
    assert site.contains(sh.Point(x, -z))
    stands, tags = features[STADIUM]
    pitch = features["way/497396512"][0]
    assert FRAME.contains(stands) and FRAME.contains(site)
    assert sh.Polygon(stands.interiors[0]).contains(pitch)
    m = Assembly()
    stadium(m, stands, pitch, tags["p90"])
    mesh = m.scene().geometry["St_Marys_Stadium"]
    roof = mesh.triangles[mesh.triangles[:, :, 1].min(axis=1) > 18]
    assert len(roof) > 20
    assert not sh.contains_xy(
        sh.polygons(roof[:, :, [0, 2]] * [1, -1]), pitch.centroid.x, pitch.centroid.y
    ).any()


def test_city_centre(features):
    from cityforge.ocean import centre

    sea = features["relation/3535360"][0]
    assert sea.contains(sh.Point(-1700, 0))
    assert not sea.intersects(sh.Point(-1440, 860))
    site = features[centre.GATE][0]
    scene = trimesh.Scene()
    peak, faces = centre.gate(scene, site)
    gate = scene.geometry["District_Bargate"]
    assert peak == pytest.approx(12.079)
    assert faces["District_Bargate"] == [0, len(gate.faces)]
    x, _, z = gate.bounds.mean(axis=0)
    assert site.centroid.distance(sh.Point(x, -z)) < 1.5
    assert sum(t.get("barrier") == "city_wall" for _, t in features.values()) >= 10
    for key in (centre.STORE, centre.NORTH, centre.SOUTH, *centre.DECKS):
        footprint, tags = features[key]
        assert FRAME.contains(footprint) and sea.disjoint(footprint)
        m = Assembly()
        assert centre.build(m, key, footprint, tags["p90"])
        model = m.scene()
        assert all(mesh.area_faces.min() > 0 for mesh in model.geometry.values())
        assert model.bounds[1, 1] == pytest.approx(tags["p90"] + 2.6, abs=2)
