import json
from collections import Counter

import numpy as np
import pytest
import shapely as sh

from cityforge.ocean.benchmark import (
    CRITERIA,
    PHOTOS,
    action,
    decisions,
    digest,
    sources,
)
from cityforge.ocean.proposals import candidate, fit, propose


def test_published_pairs():
    results = json.loads((PHOTOS / "results.json").read_text())
    records = results["checks"]
    assert len(records) == 306
    frames = PHOTOS.parents[2] / "demo/ocean-village/benchmark"
    manifest = json.loads((frames / "frames.json").read_text())
    assert manifest["model"] == results["glb_sha256"]
    assert (
        manifest["cameras"]
        == digest(PHOTOS / "cameras.json")
        == results["cameras_sha256"]
    )
    photos = sources(records)
    grades = json.loads((PHOTOS / "inspection.json").read_text())["grades"]
    assert len(photos) == len(manifest["frames"]) == 10
    assert not any(p["independent"] for p in photos.values())
    for key, p in photos.items():
        assert p == records[key]["photo"]
        assert grades[key] == records[key]["visual"]
        assert (
            digest(frames / (p["camera"] + ".jpg")) == manifest["frames"][p["camera"]]
        )
    assert sum(r["proposal"] == "review" for r in records.values()) == 6
    assert Counter(r["route"] for r in records.values())["Visual discrepancy"] == 0


def test_unflagged_roof_does_not_clear_facade():
    grades = json.loads((PHOTOS / "rebuild.json").read_text())["buildings"][
        "way/184356108"
    ]["original"]
    assert all(grades[k] == "mismatch" for k in CRITERIA)
    assert (
        action({"flags": []}, {"state": "review"}, grades, {})[1]
        == "Visual discrepancy"
    )
    assert action({}, {}, grades, {"status": "fix", "notes": "test"}) == (
        0,
        "Requested correction",
        "test",
    )


def test_decisions_bound_to_model_and_unique(tmp_path):
    file = tmp_path / "review.json"
    row = {"id": "x", "status": "fix", "notes": "gable"}
    file.write_text(json.dumps({"glb_sha256": "a", "reviews": [row]}))
    assert decisions(file, "a", {"x"})["x"]["notes"] == "gable"
    with pytest.raises(ValueError):
        decisions(file, "b", {"x"})
    with pytest.raises(ValueError):
        decisions(file, "a", {"y"})
    file.write_text(json.dumps({"glb_sha256": "a", "reviews": [row, row]}))
    with pytest.raises(ValueError):
        decisions(file, "a", {"x"})


def test_held_out_blocks_decide_promotion_to_review():
    p = sh.box(-10, -10, 10, 10)
    scene = candidate(p, {"shape": "flat", "eave": 9}, {})
    row = {
        "model": "Generic",
        "source": "DSM-DTM p90",
        "faces": {k: (0, len(m.faces)) for k, m in scene.geometry.items()},
    }
    raster = np.full((800, 850), 7.0)
    result = propose(scene, row, p, {}, raster)
    assert result["state"] == "review" and "mesh" in result
    assert result["candidate"]["median"] == 0
    y, x = np.indices(raster.shape)
    raster[((x - 409.5) // 4 + (409.5 - y) // 4) % 2 == 0] = 9
    other = propose(scene, row, p, {}, raster)
    assert result["recipe"] == other["recipe"]
    assert other["state"] == "reject" and "mesh" not in other
    assert propose(scene, {"model": "Museum"}, p, {}, raster)["state"] == "preserve"


def test_pitch_selection():
    x, y = np.mgrid[-9:10, -5:6].reshape(2, -1)
    recipe = fit(sh.box(-10, -6, 10, 6), x, y, 6 + 3 * (1 - abs(y) / 6))
    assert recipe["shape"] == "gable" and recipe["rise"] == 3
    assert recipe["eave"] == 6


def test_rebuild_frames():
    changes = json.loads((PHOTOS / "rebuild.json").read_text())
    primary = json.loads((PHOTOS / "cameras.json").read_text())
    extra = json.loads((PHOTOS / "angles.json").read_text())
    assert len(extra) == 3
    base = PHOTOS.parents[2] / "demo/ocean-village"
    for folder, key, config in [
        ("angles", "revision", "angles.json"),
        ("generic", "previous", "cameras.json"),
    ]:
        frames = json.loads((base / folder / "frames.json").read_text())
        assert frames["model"] == changes[key]
        assert frames["cameras"] == digest(PHOTOS / config)
        assert len(frames["frames"]) == 3
        for name, checksum in frames["frames"].items():
            assert name in (primary if folder == "generic" else extra)
            assert digest(base / folder / (name + ".jpg")) == checksum
    assert {v["angle"] for v in changes["buildings"].values() if "angle" in v} == set(
        extra
    )


def test_rebuild_tour():
    coverage = json.loads((PHOTOS / "coverage.json").read_text())
    tour = json.loads((PHOTOS / "tour.json").read_text())
    checks = json.loads((PHOTOS / "results.json").read_text())["checks"]
    assert set(coverage["buildings"]) == set(checks)
    assert sum(v["updated"] for v in checks.values()) == 264
    assert sum(v["evidence"] == "Unresolved exterior" for v in checks.values()) == 15
    base = PHOTOS.parents[2] / "demo/ocean-village"
    assert len(tour) == 17
    for item in tour.values():
        assert checks[item["id"]]["updated"] and item["url"].startswith("https://")
    for folder, rev in [
        ("prior", "previous"),
        ("earlier", "previous"),
        ("streets", "revision"),
    ]:
        index = json.loads((base / folder / "frames.json").read_text())
        assert index["model"] == coverage[rev]
        assert index["cameras"] == digest(
            PHOTOS / ("cameras.json" if folder == "prior" else "streets.json")
        )
        if folder == "prior":
            assert len(index["frames"]) == 7
        else:
            assert index["frames"].keys() == tour.keys()
        for k, h in index["frames"].items():
            assert digest(base / folder / (k + ".jpg")) == h
