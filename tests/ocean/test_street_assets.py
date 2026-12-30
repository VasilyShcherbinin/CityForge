"""Check the procedural extras independently of Blender, Unreal and downloaded data."""

import numpy as np
import pytest

from scripts.unreal.street_cars import make_car
from scripts.unreal.street_people import make_person
from scripts.unreal.street_trees import make_tree


def geometry(parts):
    for triangles, colours in parts.values():
        assert triangles.shape == (len(colours), 3, 3)
        assert colours.shape == (len(triangles), 3)
        assert colours.dtype == np.uint8
        assert np.isfinite(triangles).all()
        a, b, c = triangles.transpose(1, 0, 2)
        assert np.all(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10)
    return np.concatenate([part[0] for part in parts.values()]).reshape(-1, 3)


@pytest.mark.parametrize("index", range(6))
def test_vehicles(index):
    parts = make_car(index)
    assert set(parts) == {"rubber", "window", "metal", "body", "light"}
    points = geometry(parts)
    length, width, height = np.ptp(points, axis=0)
    assert 4 < length < 5 and 2 < width < 2.4 and 1.3 < height < 1.8
    assert abs(points[:, 2].min()) < 0.01


@pytest.mark.parametrize("index", range(10))
def test_pedestrians(index):
    points = geometry({"cloth": make_person(index)})
    assert points[:, 2].min() == pytest.approx(0, abs=0.001)
    assert 1.55 < points[:, 2].max() < 1.95


@pytest.mark.parametrize("index", range(4))
def test_canopy(index):
    parts = make_tree(index)
    assert set(parts) == {"foliage", "bark"}
    points = geometry(parts)
    assert 6 < points[:, 2].max() < 8
    assert len(parts["foliage"][0]) == 30240
    assert np.array_equal(make_tree(index)["foliage"][0], parts["foliage"][0])
