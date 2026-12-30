"""Exercise exact v2 matching without needing the downloaded assets or Blender."""

import struct
import zlib

import numpy as np
import pytest

from scripts.unreal.exclude_union import attributes, face_keys, matching


def test_matching_uses_exact_vertices_and_winding():
    face = np.array([[0, 1, 2], [3, 4, 5], [6, 7, 8]], dtype="<f4")
    near = face.copy()
    near[1, 2] = np.nextafter(near[1, 2], np.float32(10))
    xyz = np.array([face, face[[0, 2, 1]], near, face], dtype="<f8")
    target = face_keys(face[None])
    ids = matching(xyz, target, face.min(0), face.max(0))
    assert ids == [0, 3]
    # Two matches for one face must be reported as ambiguous by the exporter.
    assert face_keys(xyz[ids]) != target


def field(name, values, indices=False):
    a = np.array(values, dtype="<i4" if indices else "<f8")
    body = a.tobytes() if indices else zlib.compress(a.tobytes())
    return (
        bytes([len(name)])
        + name.encode()
        + (b"i" if indices else b"d")
        + struct.pack("<III", len(a), int(not indices), len(body))
        + body
    )


def test_recover_corner_uv_and_linear_colours_from_v2_indices():
    data = (
        field("PolygonVertexIndex", [0, 1, ~2], True)
        + field("UV", [1.1, -0.5, 0.0, 3.0, 2.0, 4.0])
        + field("UVIndex", [1, 0, 2], True)
        + field("Colors", [0.0, 0.1, 0.2, 1.0, 0.9, 0.8, 0.7, 1.0])
        + field("ColorIndex", [1, 1, 0], True)
    )
    uv, rgba = attributes(data)
    np.testing.assert_array_equal(uv[0], [[0.0, 3.0], [1.1, -0.5], [2.0, 4.0]])
    np.testing.assert_array_equal(rgba[0, :, 0], [0.9, 0.9, 0.0])
    with pytest.raises(ValueError, match="triangle soup"):
        attributes(field("PolygonVertexIndex", [0, 1, ~0], True))
