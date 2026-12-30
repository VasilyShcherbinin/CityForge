"""Control geometry for photo-aligned building review."""

import numpy as np
import pytest

from scripts.audit.facade_compare import compare_profile, skyline
from scripts.audit.photo_pose import check_eyes, project, solve


def test_enu_camera_and_hidden_points():
    pose = [0, 0, 2, 90, 0, 90]
    xy = project([[0, 10, 2], [5, 10, 4]], pose, [200, 100])
    np.testing.assert_allclose(xy, [[100, 50], [150, 30]])
    with pytest.raises(ValueError, match="behind"):
        project([[0, -1, 2]], pose, [200, 100])


def test_fit_resolves_street_camera():
    ref = {"name": "Survey", "size": [800, 520], "seed": [2, -17, 2, 85, 16, 80]}
    xyz = np.array([[x, y, z] for x in [-8, 8] for y in [0, 8] for z in [0, 12]])
    expected = [0, -15, 2, 90, 14, 76]
    ref["controls"] = np.column_stack([xyz, project(xyz, expected, ref["size"])])
    np.testing.assert_allclose(solve(ref, 0)["pose"], expected, atol=1e-5)


def test_eyes_exclude_neighbouring_buildings():
    rows = [
        {
            "id": "way/1",
            "outline": [[[0, 0], [2, 0], [2, 2], [0, 2]]],
            "ground": 2,
            "height": 13,
        }
    ]
    with pytest.raises(ValueError, match="way/1"):
        check_eyes([{"eye": [1, 1, 4], "name": "Corner"}], rows)
    check_eyes([{"eye": [1, 1, 17], "name": "Aerial"}], rows)


def test_skyline_uses_top_hit_and_common_columns():
    y = skyline(np.array([[[0, 7], [3, 7]], [[2, 2], [0, 0]]]), 5)
    np.testing.assert_equal(y, [0, 1, 2, 7, np.inf])
    pose = {"pose": [0, 0, 0, 90, 0, 90], "size": [100, 100]}
    tri = np.array([[[-10, 10, 4], [10, 10, 4], [0, 10, 0]]])
    data = compare_profile([[12, 25], [88, 25]], pose, [tri, tri + [0, 0, 1]])
    assert data["before"]["median_px"] == 5 and data["after"]["median_px"] == 0
    assert data["shared_columns"] == 77
    with pytest.raises(ValueError, match="coverage"):
        compare_profile([[12, 25], [88, 25]], pose, [tri, tri + [50, 0, 0]])
