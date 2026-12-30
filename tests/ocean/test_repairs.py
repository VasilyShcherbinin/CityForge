"""Regression checks for street-facing opening heights."""

import numpy as np
import pytest

from cityforge.ocean.repairs import threshold


class Front:
    def pos(self, x, z, depth):
        return x, depth, z


@pytest.mark.parametrize(
    ("rise", "height", "expected"),
    [(0.15, 4, 0), (2.09, 7, 2.13), (1.52, 6, 1.56), (2.09, 3, 0)],
)
def test_threshold(rise, height, expected):
    def ground(points):
        assert np.allclose(points[:, 1], 0.23)
        profile = np.full(len(points), 10 + rise)
        profile[-1] += 5
        return profile

    assert threshold(Front(), 8, height, ground, 10) == expected
    assert threshold(Front(), 8, height, None, 10) == 0
