"""Photo screening and the matched camera archive."""

import json
from hashlib import sha256

from cityforge.ocean.district import ROOT

PHOTO = ROOT / "photos"
DEMO = ROOT.parents[1] / "demo/ocean-village"


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def test_matching_scope():
    pages = {p[0] for p in read(PHOTO / "commons.json")}
    leads = read(PHOTO / "shortlist.json")
    checked = read(PHOTO / "city/checks.json")
    deferred = read(PHOTO / "deferred.json")
    for options in leads.values():
        assert 1 <= len(options) <= 3
        for o in options:
            assert o["page"] in pages
            assert o["distance"] <= (55 if o["match"] == "street" else 135)
    named = {k for k, v in leads.items() if v[0]["match"] == "name"}
    assert named - checked.keys() == deferred.keys()
    assert all(
        leads[k][0]["page"] == v["page"] and v["note"] for k, v in deferred.items()
    )
    occupants = read(ROOT / "osm/occupants.json")
    assert len({v["id"] for v in occupants.values()}) == len(occupants)
    assert all(v["id"].startswith("node/") for v in occupants.values())


def test_photo_archive():
    checked = read(PHOTO / "city/checks.json")
    views = (
        read(PHOTO / "facades.json")
        | read(PHOTO / "matched.json")
        | read(PHOTO / "city-tour.json")
    )
    for key, entry in checked.items():
        assert views[entry["key"]]["id"] == key
        note = read(PHOTO / entry["source"])[key]
        assert note["url"].startswith("https://")
        assert all(note[k] for k in ["observed", "change", "unknown"])
        if ref := entry.get("reference"):
            assert (
                ref["author"]
                and ref["date"]
                and ref["license_url"].startswith("https://creativecommons.org/")
            )
            assert digest(PHOTO / ref["file"]) == ref["sha256"]


def test_identical_model_camera_pairs():
    earlier = read(DEMO / "city/frames.json")["model"]
    model = read(DEMO / "rechecked/frames.json")["model"]
    assert earlier != model
    for name, cameras, expected in [
        ("matched", "matched", model),
        ("unmatched", "matched", earlier),
        ("postcheck", "facades", model),
        ("precheck", "facades", earlier),
        ("rechecked", "city", model),
    ]:
        folder = DEMO / name
        manifest = read(folder / "frames.json")
        path = PHOTO / (cameras + ".json")
        assert manifest["model"] == expected and manifest["cameras"] == digest(path)
        assert manifest["frames"].keys() == read(path).keys()
        assert all(
            digest(folder / (k + ".jpg")) == v for k, v in manifest["frames"].items()
        )
