import json

import numpy as np
import pytest
import trimesh

from cityforge.architecture import compile_study, controls, read_controls, template
from cityforge.architecture.check import sample_roof
from cityforge.architecture.photo import measure, proportions
from cityforge.compiler.artifacts import ROOT


@pytest.mark.parametrize("site", ["st_marys", "bargate"])
def test_replay_and_edit(site, tmp_path):
    expected = json.loads((ROOT / "demo/architecture" / (site + ".json")).read_text())
    report = compile_study(site, tmp_path)
    assert report["glb_sha256"] == expected["glb_sha256"]
    assert report["errors"] == report["warnings"] == 0
    assert report["in_sample"]["uncovered"] <= 1
    file = tmp_path / "changed.json"
    request = report["controls"]
    for k, (_, lo, hi) in report["limits"].items():
        request["values"][k] = hi
    file.write_text(json.dumps(request))
    new = compile_study(site, tmp_path / "modified", file)
    assert new["glb_sha256"] != report["glb_sha256"]
    assert new["triangles"] == report["triangles"]
    assert new["controls"] == request
    with pytest.raises(ValueError, match="fresh"):
        compile_study(site, tmp_path)


def test_controls_reject_unknown_or_nonfinite(tmp_path):
    expected = controls("bargate", template("bargate")[0])
    path = tmp_path / "invalid.json"
    for patch in [
        {"source": "old"},
        {"site": "st_marys"},
        {"values": {}},
        {"values": expected["values"] | {"peak": float("nan")}},
        {"values": expected["values"] | {"arch_width": 9}},
    ]:
        path.write_text(json.dumps(expected | patch))
        with pytest.raises(ValueError):
            read_controls(path, expected)


def test_scan(tmp_path):
    record = json.loads((ROOT / "studies/st-marys/east-lancets.json").read_text())
    params = proportions(record)
    assert params["central_rise_fraction"] > params["outer_rise_fraction"]
    assert params["lancet_pitch_fraction"] == pytest.approx(0.185, abs=0.002)
    source = tmp_path / "wrong.jpg"
    source.write_bytes(b"invalid")
    with pytest.raises(ValueError, match="photograph"):
        measure(source)


def test_vertical_measurement():
    scene = trimesh.Scene()
    for h in (5.0, 9.0):
        box = trimesh.creation.box([2, h, 3])
        box.apply_translation([4, h / 2, -7])
        scene.add_geometry(box)
    assert np.allclose(sample_roof(scene, np.array([[4.0, 7.0], [0, 0]])), [9.0, 0.0])
