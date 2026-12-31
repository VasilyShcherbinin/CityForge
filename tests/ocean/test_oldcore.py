"""Old Town street revisions must be traceable without a generated checkout."""

import json
import runpy
from pathlib import Path

ROOT = Path("studies/old-core")


def sources():
    records = {}
    for name in ("high", "square", "bank", "bugle"):
        block = json.loads((ROOT / (name + ".json")).read_bytes())
        assert not records.keys() & block.keys()
        records.update(block)
    return records


def test_register_and_cameras():
    entries = sources()
    views = runpy.run_path("scripts/unreal/oldcore_views.py")
    primary = views["CAMERAS"]
    assert len(primary) == len(entries) == 40
    assert len(views["EXTRA"]) == 9
    poses = list(primary.values())
    for k, e in entries.items():
        assert all(e[f].strip() for f in ("observed", "title", "change", "unknown")), k
        assert e["url"].startswith("https://")
        poses.remove((e["eye"], e["target"], e["fov"]))
    for n, k in [
        (148, "way/183691889"),
        (161, "way/183691886"),
        (165, "way/183692908"),
    ]:
        assert primary[n][0] == entries[k]["eye"]


def test_evidence_for_grades():
    entries = sources()
    decisions = json.loads((ROOT / "review.json").read_bytes())
    assert len(decisions) == 36
    assert entries.keys() - decisions.keys() == {
        "way/183691887",
        "way/183691883",
        "way/183691888",
        "way/183692907",
    }
    for k, record in decisions.items():
        assert record["reason"].strip()
        assert record["grade"] in {"C", "B", "P"}
        if record["grade"] != "C":
            assert entries[k]["scope"] == "direct", k
        if record["grade"] == "P":
            assert entries[k]["secondary"] != entries[k]["url"]
