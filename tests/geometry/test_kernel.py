import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from cityforge import geometry as g
from cityforge.contracts.inputs import Polygon


@given(st.integers(1, 20), st.integers(1, 20), st.integers(1, 20))
def test_volume(x, y, z):
    a = g.box((x, y, z))
    assert a.volume == pytest.approx(x * y * z)
    assert np.array_equal(g.to_mesh(a).vertices, g.to_mesh(a).vertices)


def test_hole():
    p = Polygon(
        exterior=((0.0, 0.0), (4.0, 0.0), (4.0, 4.0), (0.0, 4.0)),
        holes=(((1.0, 1.0), (1.0, 2.0), (2.0, 2.0), (2.0, 1.0)),),
    )
    assert g.extrude(p, 2).volume == pytest.approx(30)


def test_rigid_and_empty():
    unit = g.box((1, 1, 1))
    for gap in (0, 0.0009, 0.0011):
        m = np.eye(4)
        m[0, 3] = 1 + gap
        other = g.transform(unit, m)
        empty = g.intersection(unit, other)
        assert empty.is_empty and not len(g.to_mesh(empty).faces)
        assert g.union([unit, other]).volume == pytest.approx(2)
    assert g.difference(unit, g.box((0.5, 1, 1))).volume == pytest.approx(0.5)
    with pytest.raises(g.GeometryError):
        g.transform(unit, np.diag([-1, 1, 1, 1]))
    with pytest.raises(g.GeometryError):
        g.box((1, 0, 2))
    with pytest.raises(g.GeometryError):
        g.union([])
