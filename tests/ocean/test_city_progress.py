"""Tests for grade change and outstanding city lists."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path("scripts/audit").resolve()))
from city_progress import compare, records


def test_grade_lists_keep_holds_and_regressions(tmp_path):
    old, new = "SurveyCityPass24", "SurveyCityPass25"
    a, b = (tmp_path / "quality" / v for v in (old, new))
    shots = tmp_path / "citypass" / new
    for p in (a, b, shots):
        p.mkdir(parents=True)
    prev = a / "all-buildings.csv"
    prev.write_text("Building ID,Grade\ny,B\nz,C\nx,D\n")
    (b / "all-buildings.csv").write_text("Building ID,Grade\nx,B\ny,C\nz,C\n")
    (shots / "register.csv").write_text(
        "ID,Number,Now\nx,C0001,B\ny,C0002,C\nz,C0003,C\n"
    )
    (shots / "city-pass.csv").write_text(
        "ID,Camera,After,Evidence\ny,C0002,C,plan\nx,C0001,B,direct\n"
    )
    for name in ("C0001", "C0002"):
        (shots / f"{name}.png").touch()
    assert compare(tmp_path, old, new) == (2, 2)
    changes = records(b / "changed.csv", "Building ID")
    held = records(b / "open.csv", "Building ID")
    assert changes.keys() == {"x", "y"}
    assert changes["y"]["Previous grade"] == "B"
    assert held.keys() == {"y", "z"}
    assert held["z"]["Reopened view"] == ""
    assert held["y"]["Reopened view"].endswith("/C0002.png")
    (shots / "C0002.png").unlink()
    with pytest.raises(ValueError, match="reopened"):
        compare(tmp_path, old, new)
    prev.write_text("Building ID,Grade\ny,B\nz,C\ny,D\n")
    with pytest.raises(ValueError, match="duplicate"):
        compare(tmp_path, old, new)
