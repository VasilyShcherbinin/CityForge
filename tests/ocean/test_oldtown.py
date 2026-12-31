"""Source checks independent of the large local survey and Unreal packages."""

import json
import re
from pathlib import Path

ROOT = Path("studies/old-town")


def read(p):
    return json.loads(p.read_bytes())


def sources():
    records = {}
    for p in sorted(ROOT.glob("*.json")):
        if p.stem == "review":
            continue
        entries = read(p)
        assert not (records.keys() & entries.keys())
        records.update(entries)
    return records


def test_register():
    entries = sources()
    assert len(entries) == 283
    for k, e in entries.items():
        assert re.fullmatch(r"(way|relation)/[0-9]+", k)
        for field in ("title", "url", "observed", "unknown", "change"):
            assert e[field].strip(), k
        assert e["url"].startswith(("http://", "https://"))
        if e.get("eye"):
            assert len(e["eye"]) == len(e["target"]) == 3
            assert 15 <= e["fov"] <= 120
            assert e["eye"] != e["target"]


def test_decisions_need_evidence():
    records = sources()
    review = read(ROOT / "review.json")
    assert "way/1482370313" not in review
    assert review.keys() <= records.keys()
    for k, r in review.items():
        e = records[k]
        assert r["reason"] and r["grade"] in ("B", "P", "C")
        if r["grade"] in {"B", "P"}:
            assert e.get("scope") not in ("context", "group")
        if r["grade"] == "P":
            assert e["secondary"] and e["secondary"] != e["url"]
            assert e["eye"] and re.search(r"20[0-9]{2}", r["reason"])
