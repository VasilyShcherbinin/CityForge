"""Batch survey and camera integrity checks for the cumulative city review."""

import json
from hashlib import sha256
from pathlib import Path

import pytest
import shapely as sh
from PIL import Image

from scripts.audit import roof_compare as rc


def test_batch_partitions_hotel_and_retains_holes(monkeypatch):
    shapes = {
        rc.terminus.HOTEL: sh.box(1, 2, 11, 12),
        rc.terminus.CAFE: sh.box(3, 4, 5, 6),
        "site": sh.box(13, 2, 23, 12).difference(sh.box(14, 3, 16, 5)),
    }
    calls = []

    def read_map(path):
        calls.append(path)
        return {
            "features": [
                {"id": key, "geometry": sh.geometry.mapping(g), "properties": {}}
                for key, g in shapes.items()
            ]
        }

    monkeypatch.setattr(rc, "read", read_map)
    sites = rc.footprints([rc.terminus.HOTEL, "site"], [1, 2])
    assert len(calls) == 1
    assert sites[rc.terminus.HOTEL].area == 96
    assert sites["site"].bounds == (12, 0, 22, 10)
    assert not sites["site"].contains(sh.Point(14, 2))
    assert rc.footprint(rc.terminus.CAFE, [1, 2]).area == 4


def test_parallel_pairs_preserve_order_hashes_and_failures(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path("scripts/audit").resolve()))
    import oldtown_review as review

    poses = [{"name": name, "size": [16, 12]} for name in ("B", "A", "C")]
    (tmp_path / "poses.json").write_text(json.dumps(poses))
    for stage in ("prior", "latest"):
        (tmp_path / stage).mkdir()
        for pose in poses:
            path = tmp_path / stage / (pose["name"] + ".png")
            Image.new("L", (16, 12), ord(pose["name"])).save(path)
    views = review.captures("latest", tmp_path, "prior", 3)
    assert [v["name"] for v in views] == ["B", "A", "C"]
    for v in views:
        for stage in ("before", "after"):
            data = (tmp_path / v[stage]).read_bytes()
            assert v[stage + "_hash"] == sha256(data).hexdigest()
    Image.new("L", (16, 12), 0).save(tmp_path / "latest/A.png")
    with pytest.raises(ValueError, match="A.png"):
        review.captures("latest", tmp_path, "prior", 3)
