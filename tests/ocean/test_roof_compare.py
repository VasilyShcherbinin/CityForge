"""Cell registration, roof rays and paired metrics for the Southampton study."""

import json

import numpy as np
import pytest
import shapely as sh

from scripts.audit.roof_compare import (
    NORTH,
    SOURCE,
    WEST,
    compare,
    evaluate,
    inset,
    metrics,
    roof_hits,
    samples,
    verified,
)


def test_samples_and_inset():
    area = sh.box(WEST, NORTH - 2, WEST + 2, NORTH)
    h = np.array([[100, -32768], [400, 200]], dtype=np.int16)
    dtm = np.array([[125, 40], [260, 120]], dtype=np.int16)
    xy, surface, relative = samples(area, h, dtm)
    np.testing.assert_array_equal(
        xy - [WEST, NORTH], [[0.5, -0.5], [0.5, -1.5], [1.5, -1.5]]
    )
    np.testing.assert_allclose(surface, [2.25, 6.60, 3.20])
    np.testing.assert_allclose(relative, [1, 4, 2])
    assert inset(area)[1] == 0.35
    assert inset(sh.box(0, 0, 0.4, 10))[1] == 0
    assert inset(sh.box(0, 0, 12, 12))[1] == 1.5


def test_highest_hit_skips_vertical_walls_and_misses():
    triangles = np.array(
        [
            [[0, 0, 2], [2, 0, 4], [0, 2, 6]],
            [[0, 0, 1], [0, 2, 1], [2, 0, 1]],
            [[1, 0, 8], [1, 1, 8], [1, 0, 10]],
        ]
    )
    xy = np.array([[1, 0.5], [0, 0], [1.5, 1.5], [0, 2]])
    np.testing.assert_allclose(roof_hits(triangles, xy), [4, 2, -np.inf, 6])
    with pytest.raises(ValueError, match="shape"):
        roof_hits(triangles[0], xy)
    with pytest.raises(ValueError, match="Invalid triangle"):
        roof_hits(triangles * np.nan, xy)


def test_coverage_does_not_mask_missing_areas():
    xy = np.array([[0, 0], [1, 0]])
    observed = np.array([4, 12])
    old = np.array([[[0, 0, 1], [1, 0, 1], [0, 1, 1]]])
    new = np.array([[[0, 0, 4], [0.5, 0, 4], [0, 1, 4]]])
    data = compare((xy, observed, observed - 2), old, new, 2)
    assert data["baseline"]["coverage"] == 1
    assert data["baseline"]["over_3m"] == 1
    assert data["baseline"]["median_abs_m"] == 7
    assert data["baseline_ndsm"] == data["baseline"]
    assert data["revised"]["coverage"] == 0.5
    assert data["paired"]["baseline"]["median_abs_m"] == 3
    assert data["paired"]["revised"]["median_abs_m"] == 0
    empty = metrics(np.array([-np.inf]), np.array([42]))
    assert empty["hits"] == 0 and empty["median_abs_m"] is None
    json.dumps(empty, allow_nan=False)


def test_bad_report_rejected(tmp_path):
    (tmp_path / "report.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="pinned"):
        verified(tmp_path)


@pytest.mark.skipif(
    not (SOURCE / "model.glb").is_file(), reason="Local Southampton v2 GLB needed"
)
def test_empress_release_and_revision(tmp_path):
    # Two triangles spanning the entire building at the original roof height.
    a, b, c, d = [(x, y, 22.58) for x in (-520, -450) for y in (445, 505)]
    npz = tmp_path / "revision.npz"
    np.savez(npz, triangles=[[a, b, c], [c, d, b]])
    data = evaluate("way/31119372", npz)
    reported = data["v2_report_fit"]
    for name in ("baseline", "revised"):
        assert data["inset"][name]["median_abs_m"] == 5.69
        assert data["inset"][name]["over_3m"] == 1258
        assert data["full"][name]["hits"] == 1964
        assert data["full"][name]["median_abs_m"] == 5.70
    relative = data["inset"]["baseline_ndsm"]
    assert relative["hits"] == reported["cells"] == 1709
    assert relative["over_3m"] == reported["large"] == 1260
    assert relative["median_abs_m"] == reported["median"] == 5.66
    json.dumps(data, allow_nan=False)
