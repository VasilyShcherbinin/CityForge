"""Geographic and scene checks for the pinned district study."""

import itertools
import json

import numpy as np
import pytest
import shapely as sh
from shapely.affinity import translate

from cityforge.ocean.boats import boat
from cityforge.ocean.district import ROOT, build, estimate


@pytest.mark.parametrize("kind", ["motor", "sail", "cruiser"])
def test_hull_envelope(kind):
    mesh = boat(kind).scene().geometry["details"]
    assert mesh.bounds[:, 0] == pytest.approx([-0.5, 0.5])
    assert abs(mesh.vertices[:, 2]).max() <= 0.16
    assert mesh.bounds[0, 1] < 0 < mesh.bounds[1, 1]
    assert mesh.area_faces.min() > 0


def test_raster_axes_and_cell_centres():
    raster = np.zeros((800, 850))
    raster[400, 413] = 23
    assert estimate(sh.box(3, 9, 4, 10), raster) == 23


def test_district():
    scene, report = build()
    assert report["piers"] == 28
    assert report["basin_m2"] == 67472.72
    assert len(report["buildings"]) == 306
    named = {row["name"]: row["height"] for row in report["buildings"]}
    assert named["Moresby Tower"] == pytest.approx(79.1, abs=0.1)
    assert named["Hawkins Tower"] == pytest.approx(44.6, abs=0.1)
    assert named["Maritimo Lounge"] < 10
    assert 180 < report["boats"] < 320
    assert "Hotel_terraces" in scene.geometry
    rows = {r["id"]: r for r in report["buildings"]}
    assert len(rows) == 306
    museum = rows["way/31861783"]
    assert museum["use"] == "museum" and museum["model"] == "Museum study"
    assert museum["fit"]["hits"] == 1130
    assert museum["fit"]["median"] < 0.5 and museum["fit"]["large"] == 0
    assert scene.geometry["Lightship"].bounds[1, 1] == pytest.approx(16.07, abs=0.02)
    assert rows["way/89935280"]["model"] == "Parking decks"
    assert rows["way/53669936"]["model"] == "Cinema study"
    assert rows["way/53669936"]["fit"]["hits"] >= 590
    assert rows["relation/366200"]["fit"]["hits"] == 10026
    assert rows["relation/366200"]["fit"]["large"] < 700
    assert rows["way/217642288"]["clear"]
    assert rows["way/53669937"]["model"] == "Gabled"
    assert rows["way/31861773"]["fit"]["large"] < 25
    for key, limit in [
        ("way/184359510", 3),
        ("way/509291786", 1.5),
        ("way/516805504", 0.8),
        ("way/53669937", 1),
    ]:
        assert rows[key]["fit"]["median"] < limit
    for key in ("way/184359510", "way/509291786", "relation/366200"):
        assert rows[key]["flags"]
    changed = json.loads((ROOT / "photos/rebuild.json").read_text())["buildings"]
    for key, group in [
        ("way/184356108", "Canute_front"),
        ("way/184356095", "Curtis_fascia"),
        ("way/217642288", "Albert_roof"),
        ("way/185004144", "Albert_wings"),
    ]:
        assert group in rows[key]["faces"]
        fit = rows[key]["fit"]
        assert fit == changed[key]["after"]
        assert fit["hits"] == fit["cells"] == changed[key]["before"]["cells"]
        assert fit["median"] < changed[key]["before"]["median"]
        assert fit["large"] <= changed[key]["before"]["large"]
    # Check pinned evidence after any change to geometry or anomaly criteria.
    batch = json.loads((ROOT / "batch.json").read_text())["buildings"]
    assert len(batch) == 49
    for key, item in batch.items():
        assert rows[key]["fit"] == item["after"]
        assert rows[key]["flags"] == item["remaining"]
        assert rows[key]["model"] == item["model"]
    # A click on any building face should have a single owner after filtering.
    spans = {}
    for row in rows.values():
        assert row["faces"]
        for name, (start, end) in row["faces"].items():
            assert 0 <= start < end <= len(scene.geometry[name].faces)
            spans.setdefault(name, []).append((start, end))
    for name, parts in spans.items():
        assert sum(b - a for a, b in parts) == len(scene.geometry[name].faces)
        assert all(b == c for (_, b), (c, _) in itertools.pairwise(sorted(parts)))
    for group in (
        "Terracotta",
        "Balustrades",
        "Spandrels",
        "Planters",
        "Shopfronts",
        "Terraces",
    ):
        assert group in scene.geometry
    assert len([r for r in rows.values() if r["model"] == "Quayside retail"]) == 3
    for mesh in scene.geometry.values():
        assert np.isfinite(mesh.vertices).all()
        assert mesh.area_faces.min() > 1e-12
    features = json.loads((ROOT / "osm/ocean.geojson").read_text())["features"]
    basin = next(
        sh.geometry.shape(f["geometry"])
        for f in features
        if f["properties"].get("leisure") == "marina"
    )
    piers = sh.union_all(
        [
            sh.geometry.shape(f["geometry"])
            for f in features
            if f["properties"].get("man_made") == "pier"
        ]
    )
    # The display margin may support outlying buildings but must never fill
    # the basin. Only use upward-facing ground, excluding the undersides of posts.
    quays = scene.geometry["Quays"]
    top = quays.triangles[
        (quays.face_normals[:, 1] > 0.99)
        & np.all(np.isclose(quays.triangles[:, :, 1], 2.6), axis=1)
    ]
    assert len(top) > 0
    ground = sh.union_all(sh.polygons(top[:, :, [0, 2]] * [1, -1]))
    assert not ground.intersects(translate(basin, -442960, -110840).buffer(-0.01))
    clear = translate(basin.buffer(-1).difference(piers.buffer(1)), -442960, -110840)
    x, _, z = scene.geometry["Boats"].vertices.T
    assert sh.contains_xy(clear, x, -z).all()
