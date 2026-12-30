"""Verify the CityForge parking overlay independently of Unreal and Blender."""

import numpy as np
import pytest
import shapely as sh
from shapely.affinity import rotate

from scripts.unreal.parking import PAVEMENT, paint, rows, vehicle


def test_rotated_lot_and_crossing():
    lot = rotate(sh.box(-27, -10, 27, 10), 19)
    crossing = rotate(sh.box(-3, -10, 3, 10), 19)
    space = lot.difference(crossing)
    result = rows(lot, space.buffer(-0.08), lot)
    assert result
    polygons = []
    for centres, along, outward in result:
        stripes = list(paint(centres, along, outward))
        assert len(stripes) == len(centres) + 2
        for quad in stripes:
            poly = sh.Polygon(quad)
            assert space.covers(poly)
            assert poly.exterior.is_ccw
            polygons.append(poly)
    assert sum(p.area for p in polygons) == pytest.approx(sh.union_all(polygons).area)
    assert not rows(lot, lot, sh.Polygon())


def test_contact_on_slope():
    position = np.array([20, 36])
    forward = np.array([0, 1])

    def ground(xy):
        return xy @ [-0.02, 0.05] + 2

    _, _, z, yaw, pitch, roll, size = vehicle(position, forward, ground, 2)
    assert z == pytest.approx(ground(position) + PAVEMENT)
    assert yaw == pytest.approx(90)
    assert np.tan(np.radians(pitch)) == pytest.approx(0.05)
    assert np.tan(np.radians(roll)) == pytest.approx(0.02)
    assert size == 1
    assert vehicle(position, forward, lambda xy: xy[..., 1], 0) is None
