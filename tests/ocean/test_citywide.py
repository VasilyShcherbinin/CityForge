"""Regression checks for the expanded map and the offline comparison tour."""

import json
from hashlib import sha256

import numpy as np
import pytest
import shapely as sh

from cityforge.ocean import blocks, landmarks
from cityforge.ocean.citywide import profile
from cityforge.ocean.district import ROOT
from cityforge.ocean.profiles import DATA, samples
from cityforge.ocean.roofs import _pitch
from cityforge.scene.details import Assembly


def test_sample_origin_and_voids():
    cells = np.full((2060, 3440), -32768, dtype=np.int16)
    cells[0, 0] = 418
    x, y, z = samples(sh.box(-2240, 1598, -2238, 1600), cells)
    assert (x.tolist(), y.tolist(), z.tolist()) == ([-2239.5], [1599.5], [4.18])


def test_ridge_west_of_marina():
    p = sh.box(-2010, 0, -2000, 8)
    x, y = np.mgrid[-2009.5:-2000, 0.5:8]
    z = 5 + 2.4 * (1 - abs(y - 4) / 4)
    obs = x.flatten(), y.flatten(), z.flatten()
    h, roof, _ = profile(p, {}, obs)
    assert h == pytest.approx(7.4)
    assert roof["eave"] == pytest.approx(5)
    assert profile(p, {"roof:shape": "flat"}, obs)[1] is None
    m = Assembly()
    _pitch(
        m,
        p,
        roof["axis"],
        roof["offset"],
        roof["half"],
        roof["eave"],
        roof["rise"],
        (20, 30, 40),
        (80, 60, 50),
    )
    assert m.scene().bounds[1, 1] == pytest.approx(10)


def test_missing_heights():
    obs = (np.array([]),) * 3
    p = sh.box(0, 0, 10, 10)
    assert profile(p, {}, obs)[2] == "assumed"
    assert profile(p, {"building:levels": "3"}, obs) == (9, None, "Mapped storeys")


def test_city_pairs():
    demo = ROOT.parents[1] / "demo/ocean-village"
    baseline = json.loads((DATA / "prior-fit.json").read_text())
    assert len(baseline["fits"]) == 4672
    assert landmarks.IDS | blocks.IDS <= baseline["fits"].keys()
    camera = ROOT / "photos/city.json"
    tour = json.loads((ROOT / "photos/city-tour.json").read_text())
    assert tour.keys() == json.loads(camera.read_text()).keys()
    assert all(
        r["id"] in baseline["fits"] and r["url"].startswith("https://")
        for r in tour.values()
    )
    for name in ("original", "city"):
        path = demo / name
        manifest = json.loads((path / "frames.json").read_text())
        if name == "original":
            assert manifest["model"] == baseline["baseline"]
        assert manifest["cameras"] == sha256(camera.read_bytes()).hexdigest()
        assert manifest["frames"].keys() == tour.keys()
        for key, digest in manifest["frames"].items():
            assert sha256((path / (key + ".jpg")).read_bytes()).hexdigest() == digest
