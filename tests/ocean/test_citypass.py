"""Regression checks for the full-map register and open-cohort review."""

import json
from pathlib import Path

import pytest

STUDY = Path("studies/city-pass")


@pytest.fixture
def modules(monkeypatch):
    for folder in ("scripts/unreal", "scripts/audit"):
        monkeypatch.syspath_prepend(str(Path(folder).resolve()))
    import citypass_views
    import oldport_review

    return citypass_views, oldport_review


def test_fully_replaced_surface_disappears_only_in_child(modules):
    _, op = modules
    old = ["SM_CF_Trim_10", "TrimStone", 3336]
    parent = {"trim": old, "roof": ["slate", "Slate", 512]}
    new = {"bay": ["new", "Brick", 76]}
    reopened = {"roof": parent["roof"], **new}
    op.verify_surfaces(parent, new, {"trim": old}, reopened)
    assert parent["trim"] == old
    for retired, actual in [
        ({}, reopened),
        ({"trim": old}, parent | new),
        ({"trim": old}, new),
        ({"trim": old[:2] + [3335]}, reopened),
        ({"trim": old, "missing": old}, reopened),
    ]:
        with pytest.raises(ValueError):
            op.verify_surfaces(parent, new, retired, actual)
    with pytest.raises(ValueError):
        op.verify_surfaces(parent, {"trim": old}, {"trim": old}, parent)


def test_citypass_cohort_and_labels(modules):
    cv, _ = modules
    ids = [f"way/{i}" for i in range(4978)]
    rows = [{"id": k, "grade": "PBCDC"[i % 5]} for i, k in enumerate(ids)]
    pin = {"ids": ids, "buildings": rows, "level": cv.PARENT}
    eligible = cv.allowed(pin)
    assert eligible[ids[2]] == "C0003"
    assert eligible[ids[3]] == "C0004"
    assert not set(ids[:2]) & eligible.keys()
    with pytest.raises(ValueError):
        list(cv.poses(pin, {ids[1]: {}}))
    pin["ids"] = ids[::-1]
    with pytest.raises(ValueError):
        cv.allowed(pin)


def test_citypass_review(modules):
    _, op = modules
    evidence = op.evidence(STUDY)
    reviews = json.loads((STUDY / "review.json").read_bytes())
    assert evidence.keys() == reviews.keys()
    assert len({r["camera"] for r in reviews.values()}) == len(evidence)
    for key, r in reviews.items():
        e = evidence[key]
        assert len(e["eye"]) == len(e["target"]) == 3 and e["eye"] != e["target"]
        assert 20 <= e["fov"] <= 120
        assert r["camera"].startswith("C") and len(r["camera"]) == 5
        assert r["reason"].strip()
        if r["grade"] == "B":
            assert e["scope"] in {"direct", "plan"}


def test_citypass_exceptions_are_local(modules):
    _, op = modules
    notes = op.evidence(STUDY)
    key = "way/1354212906"
    entry = notes[key]
    decision = {
        "grade": "B",
        "camera": "C0489",
        "reason": "End of row",
        "exception": "phase6",
    }
    fit = {"hits": 10, "coverage": 1, "median_abs_m": 8, "fraction_over_3m": 1}
    model = {"replaced": True, "builder": "city_quay"}
    op.validate_city(key, "C0489", decision, entry, fit, model)
    for variants in [
        ("way/999", "C0489", decision, entry, fit, model),
        (key, "C0100", decision, entry, fit, model),
        (key, "C0489", decision, {**entry, "scope": "group"}, fit, model),
        (key, "C0489", decision, entry, {**fit, "coverage": 0.5}, model),
        (key, "C0489", decision, entry, fit, {**model, "replaced": False}),
    ]:
        with pytest.raises(ValueError):
            op.validate_city(*variants)
