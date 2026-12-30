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
