import json
from importlib import import_module
from shutil import copyfile

import numpy as np
import pytest

from cityforge.architecture.fit import fit
from cityforge.compiler.artifacts import ROOT, digest
from cityforge.reconstruction.sites import SITES


def test_church_calibration_and_height_bands():
    result = fit("st_marys")
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    assert result["params"] == pytest.approx(
        {
            "width": 11.97,
            "length": 48.85,
            "tower_width": 8.76,
            "ridge": 19.06,
            "eaves": 12.81,
            "aisle_height": 8.38,
            "tower_height": 35.52,
            "peak": 53.28,
        },
        abs=0.01,
    )
    info = result["diagnostics"]
    assert info["samples"]["tower_all"]["count"] == 79
    assert info["origin_xy_m"] == pytest.approx([16.037, -31.666], abs=0.001)
    assert info["axis_xy"] == pytest.approx([0.996717, -0.080963], abs=0.00001)
    assert info["tower_top_pair_m"] == [53.165, 53.28]


def test_gate_uses_robust_peak():
    result = fit("bargate")
    assert result["params"] == pytest.approx(
        {"width": 16.34, "depth": 14.33, "wall_height": 10.69, "peak": 12.08},
        abs=0.01,
    )
    assert result["diagnostics"]["observed_max_m"] == 13.32


def test_unknown_site():
    with pytest.raises(ValueError, match="unknown architectural site"):
        fit("../elsewhere")


@pytest.mark.parametrize("site", ["st_marys", "bargate"])
def test_height_response_and_source_validation(site, tmp_path, monkeypatch):
    reference = fit(site)["params"]
    path = "demo/reconstruction/" + site
    target = tmp_path / path
    target.mkdir(parents=True)
    outline = "studies/" + SITES[site][1] + "/footprint.geojson"
    (tmp_path / outline).parent.mkdir(parents=True)
    copyfile(ROOT / outline, tmp_path / outline)
    cells = np.array(json.loads((ROOT / path / "cells.json").read_text()))
    report = json.loads((ROOT / path / "report.json").read_text())
    monkeypatch.setattr(import_module("cityforge.architecture.fit"), "ROOT", tmp_path)

    def save():
        file = target / "cells.json"
        file.write_text(json.dumps(cells.tolist()))
        report["cells_sha256"] = digest(file)
        (target / "report.json").write_text(json.dumps(report))

    cells[:, 3:] = -100
    save()
    assert fit(site)["params"] == reference
    cells[:, 2] += 1
    save()
    changed = fit(site)["params"]
    for key, value in reference.items():
        delta = 0 if key in {"length", "width", "depth", "tower_width"} else 1
        assert changed[key] == pytest.approx(value + delta, abs=0.001)
    cells[:, 2] = 0
    save()
    with pytest.raises(ValueError, match="unresolved"):
        fit(site)
    (target / "cells.json").write_text("[]")
    with pytest.raises(ValueError, match="mismatched observations"):
        fit(site)
    (tmp_path / outline).write_text("{}")
    with pytest.raises(ValueError, match="recalibration"):
        fit(site)
