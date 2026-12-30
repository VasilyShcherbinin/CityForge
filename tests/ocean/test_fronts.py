"""Ocean Village elevation reviews can be checked without local photos or Unreal."""

import json
import re
from hashlib import sha256

from cityforge.ocean.district import ROOT


def read(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


def test_shared_fronts():
    shared = read("fronts-shared")
    photos = read("photo-homes")
    homes = read("marina-homes")
    decisions = read("fronts-review")
    assert shared.keys() <= homes.keys() & decisions.keys()
    assert not shared.keys() & set(shared.values())
    for target, source in shared.items():
        assert target != source
        ref = photos[source]
        assert ref["view"] == "street"
        assert homes[target]["title"] == homes[source]["title"]
        if target in photos:
            assert photos[target]["view"] == "garden"
        if decisions[target]["match"]:
            assert decisions[target]["sha256"] == ref["sha256"]


def test_fronts_judgements():
    refs = read("photo-homes")
    shared = read("fronts-shared")
    judgements = read("fronts-review")
    for ident, row in judgements.items():
        assert row["observed"].strip() and row["limits"].strip()
        if not row["match"]:
            assert "camera" not in row and "sha256" not in row
            continue
        assert re.fullmatch("[0-9a-f]{64}", row["sha256"])
        assert row["camera"] in ("BridgeTerrace", "Castle", "W" + ident.split("/")[1])
        if ident in refs and ident not in shared:
            assert row["sha256"] == refs[ident]["sha256"]
    approved = read("photo-review") | judgements
    assert sum(x["match"] for x in approved.values()) == 85
    assert sum(judgements[x]["match"] for x in shared) == 16


def test_fronts_inputs():
    inputs = read("fronts-inputs")
    assert set(inputs) == {"cameras", "addressIndex", "additions", "retained", "shared"}
    assert all(re.fullmatch("[0-9a-f]{64}", h) for h in inputs.values())
    assert (
        inputs["shared"]
        == sha256((ROOT / "fronts-shared.json").read_bytes()).hexdigest()
    )
