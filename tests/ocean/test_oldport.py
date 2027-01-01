"""Check waterfront study inputs without needing generated city assets."""

import json
import runpy
from pathlib import Path

ROOT = Path("studies/old-port")


def read(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


def test_waterfront_evidence_and_cameras():
    views = runpy.run_path("scripts/unreal/oldport_views.py")
    records = {}
    for name in ("pier", "harbour", "winkle", "canal"):
        section = read(name)
        assert records.keys().isdisjoint(section)
        records.update(section)
    shots = list(views["CAMERAS"].values())
    assert len(shots) == len(records) == 22
    for key, e in records.items():
        shots.remove((e["eye"], e["target"], e["fov"]))
        assert all(e[s].strip() for s in ("observed", "change", "unknown", "title"))
        assert e["url"].startswith("https://"), key
    review = read("review")
    assert len(review) == 16
    assert "way/1482370313" not in review
    for key, d in review.items():
        assert d["reason"].strip()
        if d["grade"] in ("B", "P"):
            assert records[key]["scope"] == "direct"
        else:
            assert d["grade"] == "C"


def test_orchard_place_identity():
    studies = read("winkle")
    assert "Bowling Green House" in studies["way/543776223"]["title"]
    assert "Lower Canal Walk" in studies["way/183690159"]["title"]
    assert "way/183690159" not in read("review")
