"""Offline consistency checks for the tracked City Centre register."""

import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

STUDY = Path(__file__).resolve().parents[2] / "studies/city-centre"


def records(name):
    return json.loads((STUDY / (name + ".json")).read_bytes())


def test_centre_evidence():
    ids = set()
    scopes = Counter()
    for sector in ("south", "mid", "north"):
        refs = records(sector)
        trials = records(sector + "-check")
        decisions = records(sector + "-final")
        assert refs.keys() == trials.keys() == decisions.keys()
        assert len(refs) == 82 and not ids.intersection(refs)
        ids.update(refs)
        for key, r in refs.items():
            assert urlparse(r["url"]).scheme in ("http", "https")
            assert r["credit"] and r["observed"] and r["unknown"]
            assert trials[key].strip() and decisions[key]["note"].strip()
            assert decisions[key]["grade"] in {"B", "C"}
            scopes[r["scope"]] += 1
    assert scopes == {"direct": 80, "group": 123, "aerial": 43}
    for k, review in records("followup").items():
        assert k in ids and review["grade"] in {"B", "C"} and review["note"].strip()


def test_followup_coverage():
    earlier = {
        k
        for part in ("north", "mid", "south")
        for k, e in records(part).items()
        if e["scope"] == "aerial"
    }
    reviewed = {}
    for stem in ("west", "top", "highstreet"):
        evidence = records(stem + "-research")
        assert not evidence.keys() & reviewed.keys()
        reviewed.update(evidence)
    assert earlier == reviewed.keys()
    assert Counter(r["evidence"] for r in reviewed.values()) == {
        "direct": 20,
        "group": 13,
        "aerial": 10,
    }
    for r in reviewed.values():
        assert urlparse(r["url"]).scheme == "https"
        assert all(
            r[k].strip() for k in ("credit", "observed", "limitations", "review")
        )
    old = records("screen06")
    flagged = {k for k, r in old.items() if not r["passed"]}
    assert len(flagged) == 50
    assert len(flagged & earlier) == 3
    assert len({v["camera"] for v in old.values()}) == 90
    assert flagged | earlier == old.keys() == records("revision").keys()


def test_stepped_roofs():
    import shapely as sh

    from scripts.unreal.centre_sections import SECTIONS, WINGS, partitions

    # Exercise a concave footprint with an internal courtyard.
    shape = (
        sh.box(-50, -10, 80, 110)
        .difference(sh.box(0, 52, 11, 60))
        .difference(sh.box(-55, 20, -20, 35))
    )
    for key, profile in SECTIONS.items():
        blocks = partitions(shape, profile, WINGS.get(key, ()))
        assert all(g.is_valid and h > 0 for g, h in blocks)
        assert shape.equals(sh.union_all([g for g, _ in blocks]))
        assert abs(sum(g.area for g, _ in blocks) - shape.area) < 0.001
    east = partitions(sh.box(-3, 0, 3, 18), SECTIONS[28])
    assert [(p.area, z) for p, z in east] == [(60, 6.28), (48, 2.95)]
