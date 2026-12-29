"""Rigid solid geometry in local metres."""

from dataclasses import dataclass

import manifold3d as md
import numpy as np

from cityforge.contracts import MeshArrays
from cityforge.contracts.inputs import Polygon


class GeometryError(ValueError):
    pass


@dataclass(frozen=True)
class Solid:
    _body: md.Manifold

    def __post_init__(self):
        if self._body.status() != md.Error.NoError:
            raise GeometryError(str(self._body.status()))

    @property
    def is_empty(self):
        return self._body.is_empty()

    @property
    def volume(self):
        return self._body.volume()


def box(size):
    a = np.asarray(size)
    if a.shape != (3,) or not np.isfinite(a).all() or np.min(a) <= 0:
        raise GeometryError("invalid size")
    return Solid(md.Manifold.cube(tuple(size)))


def extrude(profile: Polygon, height):
    if not isinstance(profile, Polygon) or not np.isfinite(height) or height <= 0:
        raise GeometryError("invalid extrusion")
    shape = md.CrossSection([profile.exterior, *profile.holes])
    result = Solid(shape.extrude(height))
    if result.is_empty:
        raise GeometryError("collapsed extrusion")
    return result


def transform(solid, matrix):
    m = np.asarray(matrix, dtype=float)
    r = m[:3, :3] if m.ndim == 2 else None
    if (
        m.shape != (4, 4)
        or not np.isfinite(m).all()
        or not np.array_equal(m[3], [0, 0, 0, 1])
        or not np.allclose(r.T @ r, np.eye(3), atol=1e-10, rtol=0)
        or np.linalg.det(r) < 0
    ):
        raise GeometryError("expected proper rigid transform")
    return Solid(solid._body.transform(m[:3]))


def difference(a, b):
    return Solid(a._body - b._body)


def intersection(a, b):
    return Solid(a._body ^ b._body)


def union(solids):
    if not solids:
        raise GeometryError("empty union")
    return Solid(md.Manifold.batch_boolean([s._body for s in solids], md.OpType.Add))


def to_mesh(solid):
    data = solid._body.to_mesh64()
    return MeshArrays(
        np.asarray(data.vert_properties[:, :3], dtype="<f8"),
        np.asarray(data.tri_verts, dtype="<i8"),
    )
