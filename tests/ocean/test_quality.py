"""Southampton quality screens should keep uncertainty distinct from bad geometry."""

from types import SimpleNamespace

import numpy as np
import pytest

from scripts.audit.quality import (
    PHOTOS,
    UNION,
    classify,
    geometry,
    index,
    read,
    references,
)


def sample(median=0.2, hits=20, large=0, source="EA median"):
    return {
        "id": "way/123",
        "source": source,
        "clear": True,
        "fit": {"cells": 20, "hits": hits, "large": large, "median": median},
    }


def test_no_automatic_photorealism():
    assert classify(sample(), 100, True, False)[0] == "C"
    assert classify(sample(), 100, True, True)[0] == "B"
    assert classify(sample(), 0, False, True)[0] == "E"
    assert classify(sample(), 1, False, False)[0] == "D"
    assert classify(sample(None, 0), 10, True, True)[0] == "C"


def test_roof_evidence():
    assert "roof" not in classify(sample(1, 20, 5), 10, True, False)[2]
    assert "roof" in classify(sample(1, 20, 6), 10, True, False)[2]
    assert classify(sample(4, 18, 12), 10, True, False)[0] == "D"
    assert classify(sample(4, 17, 12), 10, True, False)[0] == "C"
    assert (
        "conflict"
        in classify(sample(5, 20, 19, "estimated podium"), 10, True, False)[2]
    )
    assert "conflict" in classify(sample(4, 20, 19), 10, True, True)[2]
    with pytest.raises(ValueError, match="sample counts"):
        classify(sample(4, 6, 12), 10, True, True)


def test_v2_vs_drive():
    row = sample() | {"id": UNION}
    assert classify(row, 100, True, True)[0] == "D"
    assert classify(row, 100, True, True, drive=True)[0] == "B"


def test_register_validation():
    with pytest.raises(ValueError, match="Duplicate"):
        index([sample(), sample()], {"way/123"})
    with pytest.raises(ValueError, match="mismatch"):
        index([sample()], {"way/125"})


def test_glb_south_axis_and_ranges():
    mesh = SimpleNamespace(
        vertices=np.array([[0, 1, -21], [1, 1, -20], [0, 10, -20]]),
        faces=np.array([[0, 1, 2]]),
    )
    scene = SimpleNamespace(geometry={"Wall": mesh})
    row = sample() | {
        "outline": [[[0, 20], [1, 21], [1, 20], [0, 20]]],
        "faces": {"Foundations": [0, 9]},
    }
    assert geometry(scene, row) == (0, False)
    row["faces"]["Wall"] = [0, 1]
    assert geometry(scene, row) == (1, True)
    mesh.vertices[:, 2] *= -1
    assert geometry(scene, row) == (1, False)
    row["faces"]["Wall"] = [0, 2]
    with pytest.raises(ValueError, match="interval"):
        geometry(scene, row)


def test_photo_links_cover_archived_direct_checks():
    refs = references()
    checks = read(PHOTOS / "results.json")["checks"]
    direct = {k for k, v in checks.items() if v["evidence"] == "Building photograph"}
    direct.update(read(PHOTOS / "city/checks.json"))
    assert all(refs[key]["url"] and refs[key]["guided"] for key in direct)
