"""Offline checks for the geographic mask and Southampton-specific façades."""

import numpy as np
import pytest
import shapely as sh

from scripts.unreal import urban_layout as u
from scripts.unreal.roof_relief import clusters
from scripts.unreal.union_castle import build


def test_mask_and_hole(monkeypatch):
    monkeypatch.setattr(u, "RES", 1024)
    green = sh.box(-160, 0, 160, 80).difference(sh.box(-20, 20, 20, 60))
    cover = u.cover_map([("yard", [sh.box(-300, -300, 300, 300)]), ("green", [green])])

    def at(x, y):
        i, j = u.pixel([x, y])
        uv = np.array([x, -y]) / 4096 + 0.625
        np.testing.assert_array_equal([i, j], np.floor(uv * 1024))
        return cover[j, i]

    assert at(0, 40) == 2
    assert at(80, 40) == 0
    assert at(80, -40) == 2


def test_raised_volume():
    plate = sh.box(-2239, 1574, -2216, 1599)
    surface = np.full((30, 30), 10.0)
    surface[6:10, 7:10] += 1.6
    surface[11, 12] += 2
    ((corners, rise, n),) = clusters(plate, 10, surface)
    assert n == 12 and rise == pytest.approx(1.6)
    assert plate.contains(sh.Polygon(corners))
    assert not list(clusters(plate, 8, surface))


def test_custom_house_replay():
    first, second = build(), build()
    for role, parts in first.parts.items():
        a, c = map(np.array, zip(*parts))
        b, d = map(np.array, zip(*second.parts[role]))
        np.testing.assert_array_equal(a, b)
        np.testing.assert_array_equal(c, d)
        assert np.isfinite(a).all()
        assert (
            np.min(
                np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=-1)
            )
            > 1e-7
        )
        assert a[:, :, 0].min() > -20 and a[:, :, 0].max() < 26
    assert max(p[:, 2].max() for p, c in first.parts["Castle"]) == pytest.approx(15.62)
