"""Portcullis keeps an office elevation despite its residential use."""

import numpy as np
import shapely as sh

from cityforge.ocean import conversions
from cityforge.scene.details import Assembly


def test_retained_front():
    grid = conversions.PROFILES["way/367779305"]
    for start in (0, 2):
        p = sh.Polygon(np.roll([[0, 0], [50, 0], [50, 11], [0, 11]], start, axis=0))
        m = Assembly()
        conversions.build(m, p, 12.34, np.array([25, 35]), grid)
        assert "Balconies" not in m.parts
        glazing = [v for v, _, _ in m.parts["Glass"] if v[:, 1].mean() > 10]
        assert len(glazing) == 121
        upper = [v for v in glazing if v[:, 2].min() > 5]
        assert len(upper) == 120
        assert len({round(v[:, 0].mean(), 3) for v in upper}) == 40
        assert len({round(v[:, 2].min(), 3) for v in upper}) == 3
        assert all(v[:, 1].max() < 11 for v in upper)
        (entry,) = [v for v in glazing if v[:, 2].min() < 5]
        assert np.isclose(entry[:, 0].mean(), 43)
        for parts in m.parts.values():
            for v, faces, _ in parts:
                a, b, c = v[faces].transpose(1, 0, 2)
                assert np.all(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-8)
