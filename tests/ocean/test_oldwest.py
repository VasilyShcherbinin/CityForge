"""Old Town street revisions must be traceable without a generated checkout."""

import json
import runpy
from pathlib import Path

ROOT = Path("studies/old-west")


def sources():
    records = {}
    for name in ("high", "gate", "french", "bugle"):
        block = json.loads((ROOT / (name + ".json")).read_bytes())
        assert not records.keys() & block.keys()
        records.update(block)
    return records


def test_register_and_cameras():
    entries = sources()
    views = runpy.run_path("scripts/unreal/oldwest_views.py")
    primary = views["CAMERAS"]
    assert len(primary) == len(entries) == 33
    assert len(views["EXTRA"]) == 11
    poses = list(primary.values())
    for k, e in entries.items():
        assert all(e[f].strip() for f in ("observed", "title", "change", "unknown")), k
        assert e["url"].startswith("https://")
        poses.remove((e["eye"], e["target"], e["fov"]))
    for n, k in [(54, "way/184121087"), (63, "way/184121080")]:
        assert primary[n][0] == entries[k]["eye"]
    assert "way/184121094" not in entries


def test_evidence_for_grades():
    entries = sources()
    decisions = json.loads((ROOT / "review.json").read_bytes())
    assert len(decisions) == 31
    assert entries.keys() - decisions.keys() == {"way/184121097", "way/184121084"}
    for k, record in decisions.items():
        assert record["reason"].strip()
        assert record["grade"] in {"C", "B", "P"}
        if record["grade"] != "C":
            assert entries[k]["scope"] == "direct", k
        if record["grade"] == "P":
            assert entries[k]["secondary"] != entries[k]["url"]
