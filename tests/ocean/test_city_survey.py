"""A denser flight can resolve sparse measurements but cannot override a conflict."""

from pathlib import Path

import numpy as np
import pytest
import shapely as sh


@pytest.fixture
def survey(monkeypatch):
    for name in ("scripts/unreal", "scripts/audit"):
        monkeypatch.syspath_prepend(str(Path(name).resolve()))
    import city_survey
    import oldport_review

    return city_survey, oldport_review


def test_pinned_flight(survey, tmp_path, monkeypatch):
    cs, _ = survey
    data = cs.samples()
    assert len(data) == 159
    assert sum(map(len, data.values())) == 4668
    bad = tmp_path / "edited.csv"
    bad.write_bytes(cs.CSV.read_bytes() + b"\n")
    monkeypatch.setattr(cs, "CSV", bad)
    with pytest.raises(ValueError, match="hash"):
        cs.samples()


def test_one_ray_per_occupied_cell(survey):
    cs, _ = survey
    roof = np.array([[[0.0, 0.0, 4.0], [6.0, 0.0, 4.0], [0.0, 6.0, 4.0]]])
    pts = np.array(
        [
            [0.1, 0.1, 4.0, 6],
            [0.2, 0.2, 4.0, 6],
            [0.3, 0.4, 7.0, 6],
            [0.55, 0.2, 3.0, 2],
        ]
    )
    info = cs.compare(sh.box(0, 0, 1, 1), pts, roof)
    assert info["fit"]["cells"] == 2 and info["fit"]["median_abs_m"] == 0.5
    assert info["returns"] == 4 and info["building_returns"] == 3
    with pytest.raises(ValueError, match="inset"):
        cs.compare(sh.box(0, 0, 0.5, 0.5), pts, roof)


def test_sparse_approval_requires_two_agreeing_surveys_and_photo(survey):
    cs, op = survey
    key, cam = "way/123", "C0001"
    model = {"replaced": True, "builder": "city_argyle"}
    decision = {
        "camera": cam,
        "grade": "B",
        "reason": "Paired bay in photo and capture",
        "survey": "ea2024",
    }
    entry = {k: "present" for k in ("face", "era", "observed", "change", "unknown")}
    entry.update(scope="direct", url="https://example.com")
    fit = {
        "cells": 6,
        "hits": 6,
        "coverage": 1.0,
        "median_abs_m": 0.3,
        "fraction_over_3m": 0.0,
    }
    extra = {
        "fit": {**fit, "hits": 18, "cells": 18},
        "area_m2": 8.0,
        "returns": 25,
        "building_returns": 25,
        "sample_sha256": cs.SHA,
    }
    op.validate_city(key, cam, decision, entry, fit, model, extra)
    for d, e, f, m, x in [
        (decision, entry, fit, model, None),
        ({**decision, "survey": ""}, entry, fit, model, extra),
        (decision, {**entry, "scope": "plan"}, fit, model, extra),
        (decision, entry, {**fit, "cells": 8}, model, extra),
        (decision, entry, {**fit, "median_abs_m": 3}, model, extra),
        (decision, entry, {**fit, "fraction_over_3m": 0.4}, model, extra),
        (decision, entry, fit, {"replaced": False}, extra),
        (decision, entry, fit, model, {**extra, "area_m2": 30}),
        (decision, entry, fit, model, {**extra, "building_returns": 20}),
        (decision, entry, fit, model, {**extra, "sample_sha256": "other"}),
        (
            decision,
            entry,
            fit,
            model,
            {**extra, "fit": {**extra["fit"], "median_abs_m": 3}},
        ),
    ]:
        with pytest.raises(ValueError):
            op.validate_city(key, cam, d, e, f, m, x)
