import json
from pathlib import Path

import pytest
import shapely as sh
from shapely.affinity import translate

from cityforge.ocean.survey import survey


def test_waterfront_cameras():
    root = Path(__file__).resolve().parents[2] / "studies/ocean-village/osm"
    source = json.loads((root / "ocean.geojson").read_text())
    features = [
        (translate(sh.geometry.shape(f["geometry"]), -442960, -110840), f["properties"])
        for f in source["features"]
    ]
    water = sh.union_all([g for g, t in features if t.get("natural") == "water"])
    land = sh.box(-410, -390, 440, 410).difference(water)
    plots = {
        t["osm_id"]: g
        for g, t in features
        if t.get("building") not in (None, "boat", "roof") and land.contains(g.centroid)
    }
    views = survey(features, [{"id": key} for key in plots])
    assert views.keys() == plots.keys() and len(views) == 306
    assert next(iter(views)) == "way/31861783"
    museum = views["way/31861783"]
    assert museum["street"] == "Royal Crescent Road"
    assert museum["clear"]
    assert 50.8976 < museum["lat"] < 50.8978
    assert -1.3938 < museum["lon"] < -1.3935
    assert 70 < museum["heading"] < 90
    assert sh.Point(museum["target"]).distance(sh.Point(-201.521, 250.088)) < 0.1
    streets = sh.STRtree([g for g, t in features if "highway" in t])
    buildings = sh.STRtree(list(plots.values()))
    keys = list(plots)
    for key, view in views.items():
        eye = sh.Point(view["eye"])
        target = sh.Point(view["target"])
        assert plots[key].contains(target)
        assert len(streets.query(eye.buffer(0.001), predicate="intersects"))
        assert not len(buildings.query(eye, predicate="intersects"))
        assert 0 <= view["heading"] < 360
        if view["clear"]:
            hits = buildings.query(sh.LineString([eye, target]), predicate="intersects")
            assert [keys[i] for i in hits] == [key]
    # This footprint overlaps a second mapped polygon. It cannot get a clear ray.
    assert not views["way/217642288"]["clear"]


def test_named_street_order_and_occlusion():
    street = (
        sh.LineString([(-10, 0), (100, 0)]),
        {"name": "Test Street", "highway": "residential"},
    )
    path = (sh.LineString([(-10, 25), (100, 25)]), {"highway": "footway"})
    buildings = [
        (sh.box(x, 10, x + 5, 17), {"osm_id": str(x), "building": "yes"})
        for x in (70, 30, 10)
    ]
    records = [{"id": t["osm_id"]} for _, t in buildings]
    views = survey([street, path, *buildings], records)
    assert list(views) == ["10", "30", "70"]
    assert all(v["street"] == "Test Street" for v in views.values())
    wall = (sh.box(-20, 5, 105, 7), {"osm_id": "wall", "building": "yes"})
    views = survey([street, path, *buildings, wall], records)
    assert all(v["street"] == "Unnamed footway" and v["clear"] for v in views.values())
    with pytest.raises(ValueError, match="roads"):
        survey(buildings, records)
