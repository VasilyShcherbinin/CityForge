"""The inferred trim must follow the actual v2 panel frame, including on slopes."""

import numpy as np
import pytest

from scripts.unreal import frontages as f


def panel(a, u, w, h):
    """Two triangles in GLB east/up/south metres, as exported by streets.panel."""
    b = a + w * u
    rise = np.array([0, 0, h])
    enu = np.array([[a, b, b + rise], [a, b + rise, a + rise]])
    return enu[:, :, [0, 2, 1]] * [1, 1, -1]


def test_study_filter():
    row = {
        "model": f.BLOCK,
        "target": [-240, 864],
        "faces": {"District_Glass": [101, 103]},
        "evidence": "Mapped use",
    }
    assert f.selected(row)
    assert not f.selected(row | {"id": "way/184359502", "target": [-492, 144]})
    assert not f.selected(row | {"model": "St Mary’s Church"})
    assert not f.selected(row | {"evidence": "Individual study"})
    assert not f.selected(row | {"target": [-1500, 300]})
    for target in ([1000, 300], [-72, 1157]):
        assert f.selected(row | {"target": target})
        assert not f.selected(row | {"target": target, "model": "Shopfront"})
        assert not f.selected(row | {"target": target, "evidence": "Individual study"})


@pytest.mark.parametrize("model", [f.BLOCK, "Street block", "Shopfront"])
def test_trim_uses_absolute_base_and_outward_facing(model):
    u = np.array([0.6, 0.8, 0])
    n = np.array([0.8, -0.6, 0])
    a = np.array([-277, 802, 8.3])
    unused = panel(a + [10, 20, 20], u, 2, 1.6)
    glass = panel(a, u, 2.4, 1.7)
    meshes = {
        "Glass": np.concatenate((unused, glass, unused)),
        "Joinery": panel(a - [0, 0, 1], u, 1.6, 2.34),
        "Stonework": np.empty((0, 3, 3)),
    }
    row = {
        "model": model,
        "id": "way/99",
        "ground": 7.3,
        "faces": {"District_Glass": [2, 4], "District_Joinery": [0, 2]},
    }
    parts = dict(f.detail(row, meshes))
    assert ("entrance" in parts) == (model != "Shopfront")
    xyz, rgb = parts["window"]
    assert len(xyz) == len(rgb) and rgb.dtype == np.uint8
    cross = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    assert np.min(np.linalg.norm(cross, axis=1)) > 1e-6
    assert np.all(cross[:2] @ n > 0)
    assert np.max((xyz - a) @ n) == pytest.approx(0.17, abs=0.0001)
    assert np.min(xyz[:, :, 2]) == pytest.approx(8.3 - 0.15)
    assert np.max((xyz - a) @ u) < 2.55
    replay = dict(f.detail(row, meshes))
    for key, part in parts.items():
        for old, new in zip(part, replay[key], strict=True):
            np.testing.assert_array_equal(old, new)
    if model == "Shopfront":
        assert not list(f.detail(row | {"street_lift": 0.8}, meshes))


def test_invalid_or_clipped_panels_skipped():
    a = np.array([20.0, 100.0, 3.0])
    u = np.array([1, 0, 0])
    t = panel(a, u, 3, 2)
    t[1, 2, 0] += 0.1
    assert not list(f.rectangles(t))
    assert not list(f.rectangles(t[:1]))


def test_wide_campus_lights_are_not_shop_displays():
    # Grove Street's long walls have 4.09 m ribbons on Aspire.
    row = {
        "id": "way/587470501",
        "ground": 3.86,
        "model": f.BLOCK,
        "faces": {"District_Glass": [0, 2]},
    }
    meshes = {
        "Glass": panel(
            np.array([-231.2, 853.41, 4.91]), np.array([0, 1, 0]), 4.09, 2.36
        ),
        "Joinery": np.empty((0, 3, 3)),
        "Stonework": np.empty((0, 3, 3)),
    }
    assert list(dict(f.detail(row, meshes))) == ["window"]
    assert not list(f.detail(row | {"model": "Shopfront"}, meshes))


def test_rainwater_pipe_omitted_at_glazed_corner():
    a = np.array([-261.0, 862.0, 3.1])
    u = np.array([1.0, 0.0, 0.0])
    row = {
        "id": "way/90",
        "ground": 3.1,
        "model": f.BLOCK,
        "faces": {"District_Stonework": [0, 2], "District_Glass": [0, 2]},
    }

    def fascia(x):
        meshes = {
            "Stonework": panel(a + [0, -0.015, 9.76], u, 9, 0.24),
            "Glass": panel(a + [x, -0.04, 0.9], u, 2.7, 1.7),
            "Joinery": np.empty((0, 3, 3)),
        }
        return dict(f.detail(row, meshes))["fascia"][0]

    assert fascia(0.1)[:, :, 2].min() > 12.8
    assert fascia(0.8)[:, :, 2].min() == pytest.approx(3.14)
