"""Gatehouse solids and passages in the exported Y-up frame."""

import numpy as np
import pytest

from cityforge.architecture.bargate import build

FITTED = {"width": 16.342, "depth": 14.33, "wall_height": 10.694, "peak": 12.079}


def _intersections(triangles, x, z):
    """Intersect a north-south line with the mesh, without an optional ray library."""
    a, b, c = triangles.transpose(1, 0, 2)
    u, v = b - a, c - a
    det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    idx = abs(det) > 1e-10
    a, u, v, det = a[idx], u[idx], v[idx], det[idx]
    alpha = ((x - a[:, 0]) * v[:, 1] - (z - a[:, 1]) * v[:, 0]) / det
    beta = ((z - a[:, 1]) * u[:, 0] - (x - a[:, 0]) * u[:, 1]) / det
    hit = (alpha >= -1e-8) & (beta >= -1e-8) & (alpha + beta <= 1 + 1e-8)
    return -(a[:, 2] + alpha * u[:, 2] + beta * v[:, 2])[hit]


@pytest.mark.parametrize(
    "params",
    [FITTED, {**FITTED, "width": 17.0, "arch_width": 4.45, "arch_height": 5.3}],
)
def test_open_gate_and_blind_posterns(params):
    scene = build(params)
    assert set(scene.geometry) == {
        "Gatehouse",
        "Masonry",
        "Arches",
        "Windows",
        "Heraldry",
        "Battlements",
        "Towers",
    }
    assert scene.geometry["Gatehouse"].is_volume
    assert np.allclose(scene.bounds[:, 1], [0, params["peak"]])
    center = params["width"] / 2
    span = params.get("arch_width", 3.6)
    crown = params.get("arch_height", 4.6)
    all_faces = np.concatenate([m.triangles for m in scene.geometry.values()])
    for dx, z in [(0, crown - 0.12), (-span * 0.48, 1.4), (span * 0.48, 1.4)]:
        assert not _intersections(all_faces, center + dx, z).size
    core = scene.geometry["Gatehouse"].triangles
    assert _intersections(core, center, crown + 0.05).size
    for d in [-0.382, -0.247, 0.247, 0.382]:
        back = _intersections(core, center + d * params["width"], 1.2)
        assert back.min() == pytest.approx(params["depth"] * 0.34)
    assert all(m.area_faces.min() > 1e-12 for m in scene.geometry.values())


def test_reject_impossible_dimensions():
    with pytest.raises(ValueError, match="envelope"):
        build({**FITTED, "peak": 10.2})
    with pytest.raises(ValueError, match="arch"):
        build({**FITTED, "arch_width": 20})
