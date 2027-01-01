"""Photo grades require an explicit elevation, period and comparison."""

import json
import runpy
from pathlib import Path

import pytest

STUDY = Path("studies/old-match")


def read(path):
    return json.loads(path.read_bytes())


def evidence():
    result = {}
    for path in STUDY.glob("*.json"):
        if path.stem == "review":
            continue
        records = read(path)
        assert not result.keys() & records.keys()
        result.update(records)
    return result


def test_oldmatch_sources():
    records = evidence()
    decisions = read(STUDY / "review.json")
    assert len(records) == 68
    assert records.keys() == decisions.keys()
    for key, e in records.items():
        d = decisions[key]
        assert d["reason"].strip()
        assert d["grade"] in {"C", "B", "P"}
        assert all(
            e[f].strip()
            for f in ("face", "era", "title", "observed", "unknown", "change")
        ), key
        assert e["url"].startswith("https://")
        assert len(e["eye"]) == len(e["target"]) == 3 and e["eye"] != e["target"]
        if d["grade"] != "C":
            assert e["scope"] == "direct"
        if d["grade"] == "P":
            assert e["secondary"].startswith("https://") and e["secondary"] != e["url"]
            assert d["camera"].startswith("M")


def test_selection_and_control_views(monkeypatch):
    monkeypatch.syspath_prepend(str(Path("scripts/unreal").resolve()))
    views = runpy.run_path("scripts/unreal/oldmatch_views.py")
    ids = [f"way/{n}" for n in range(283)]
    pin = {
        "level": "SurveyOldCore03",
        "sequence_sha256": views["SEQUENCE"],
        "ids": ids,
        "buildings": [
            {"id": k, "grade": "C" if 0 < n <= 200 else "B"} for n, k in enumerate(ids)
        ],
    }
    chosen = views["selection"](pin)
    assert chosen[2] == ids[1] and chosen[201] == ids[200]
    assert set(views["EXTRA"]) >= {"Bugle", "Westgate", "Control", "Aerial"}
    pin["buildings"][3]["grade"] = "P"
    with pytest.raises(ValueError):
        views["selection"](pin)
    pin["level"] = "SurveyOldWest03"
    with pytest.raises(ValueError):
        views["selection"](pin)


def test_no_pending_property_claimed_as_matched():
    pending = {}
    for path in (STUDY / "pending").glob("*.json"):
        data = read(path)
        assert not pending.keys() & data.keys()
        pending.update(data)
    assert len(pending) == 132
    assert pending.keys().isdisjoint(evidence())
    for entry in pending.values():
        assert entry["need"].strip()
        assert not entry["lead"] or entry["lead"].startswith(("https://", "http://"))
