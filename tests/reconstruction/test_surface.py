import json
from pathlib import Path

import numpy as np
import pytest
import shapely

from cityforge.reconstruction import reconstruct, sensitivity
from cityforge.reconstruction.export import build
from cityforge.reconstruction.sites import GRID, load_site

ROOT = Path(__file__).resolve().parents[2]
PLAN = shapely.box(2, -18, 18, -2)


def test_held_out_observation_cannot_change_its_prediction():
    z = np.full((20, 20), 7.0)
    _, scores, original = reconstruct(PLAN, z)
    assert scores["all"]["surface"]["mae_m"] < 1e-10
    z[8, 8] = 23
    _, _, changed = reconstruct(PLAN, z)
    i = np.where((original[:, 0] == 8.5) & (original[:, 1] == -8.5))[0][0]
    assert changed[i, 2] == 23
    np.testing.assert_array_equal(changed[i, 3:], original[i, 3:])


@pytest.mark.parametrize(
    "plan",
    [PLAN, PLAN - shapely.box(8, -12, 12, -8), PLAN - shapely.box(10, -10, 20, 0)],
)
def test_closed_flat_mesh(plan):
    z = np.full((20, 20), 10.0)
    mesh, _, samples = reconstruct(plan, z)
    assert mesh.is_volume
    assert mesh.volume == pytest.approx(plan.area * 10)
    assert len(samples) == plan.area


def test_coverage_and_support():
    with pytest.raises(ValueError, match="incomplete coverage"):
        reconstruct(PLAN, np.ones((16, 16)))
    with pytest.raises(ValueError, match="missing heights"):
        reconstruct(PLAN, np.full((20, 20), np.nan))
    with pytest.raises(ValueError, match="insufficient roof support"):
        reconstruct(PLAN, np.zeros((20, 20)))
    with pytest.raises(ValueError, match="unsupported footprint"):
        z = np.full((20, 20), 10.0)
        z[:10, :] = 0
        reconstruct(PLAN, z)


def test_offset_direction():
    z = np.full((20, 20), 8.0)
    z[1, :] = 0.0
    shifts = sensitivity(PLAN, z)
    assert [s["north_m"] for s in shifts if s["below_2m"]] == [1]


def require_geo():
    pytest.importorskip("rasterio")
    pytest.importorskip("pyproj")


def test_reject_wrong_grid(tmp_path):
    require_geo()
    (tmp_path / GRID).write_bytes(b"wrong")
    with pytest.raises(ValueError, match="incorrect OSTN15"):
        load_site("st_marys", tmp_path)


@pytest.mark.parametrize(("site", "count"), [("st_marys", 1105), ("bargate", 215)])
def test_pinned_replay(tmp_path, site, count):
    require_geo()
    grid = ROOT / "runs"
    if not (grid / GRID).exists():
        pytest.skip("OSTN15 missing")
    report = build(site, tmp_path, grid)
    assert report["errors"] == report["warnings"] == 0
    scores = report["scores"]["all"]
    assert scores["surface"]["count"] == count
    assert scores["surface"]["mae_m"] < scores["flat"]["mae_m"]
    saved = json.loads(
        (ROOT / "demo/reconstruction" / site / "report.json").read_text()
    )
    assert report["glb_sha256"] == saved["glb_sha256"]
    assert report["cells_sha256"] == saved["cells_sha256"]
    with pytest.raises(ValueError, match="fresh"):
        build(site, tmp_path, grid)
