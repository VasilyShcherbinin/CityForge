"""Validate tree geometry and square placement without UE or downloaded assets."""

import numpy as np
import pytest

from scripts.unreal import grove_ground, grove_square, grove_trees


@pytest.mark.parametrize("index", range(6))
def test_tree_channels(index):
    data = grove_trees.make(index)
    assert set(data) == {"foliage", "bark"}
    for xyz, rgb, uv in data.values():
        assert xyz.shape == (len(rgb), 3, 3)
        assert rgb.shape == (len(xyz), 3)
        assert uv.shape == (len(xyz), 3, 2)
        assert np.isfinite(uv).all() and np.isfinite(xyz).all()
        assert rgb.min() >= 0 and rgb.max() <= 255
        a, b, c = xyz.transpose(1, 0, 2)
        assert np.all(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10)
        u, v, w = uv.transpose(1, 0, 2)
        assert np.all(np.abs(np.linalg.det(np.stack([v - u, w - u], 1))) > 1e-10)
    leaves, _, st = data["foliage"]
    assert st.min() == 0 and st.max() == 1
    assert 7 < leaves[:, :, 2].max() < 10
    assert data["bark"][0][:, :, 2].min() < 0
    diameter = np.ptp(leaves.reshape(-1, 3)[:, :2], axis=0).mean()
    assert (diameter > 8) if index >= 4 else (diameter < 8)


def test_square(monkeypatch, tmp_path):
    grid = tmp_path / "ground.bin"
    monkeypatch.setattr(grove_square, "GRID", grid)
    cells = np.zeros((4120, 6880), dtype=np.uint8)
    terrain = np.full((259, 431), 16.25, dtype="<f4")
    grid.write_bytes(cells.tobytes() + terrain.tobytes())
    sites = grove_square.build()
    assert sites == grove_square.build() and len(sites) == 12
    for form, x, y, z, *_ in sites:
        assert form in (1, 3) and z == pytest.approx(16.25)
        assert x > -1052 and not 1374 < y < 1393
    data = grove_ground.updated(grid.read_bytes(), sites)
    assert data[cells.size :] == terrain.tobytes()
    changed = np.frombuffer(data, dtype="u1", count=cells.size).reshape(cells.shape)
    # Independent grid-to-world check at each obstacle.
    row, col = np.nonzero(changed)
    centres = np.column_stack([col / 2 - 2239.75, 1599.75 - row / 2])
    distances = np.linalg.norm(centres[:, None, :] - np.array(sites)[:, 1:3], axis=2)
    assert len(centres) == 38 and (distances.min(1) <= 0.48).all()
    assert (distances.min(0) < 0.48).all()
    _, x, y, *_ = sites[0]
    cells[int((1600 - y) * 2), int((x + 2240) * 2)] = 2
    grid.write_bytes(cells.tobytes() + terrain.tobytes())
    with pytest.raises(ValueError, match="Obstructed tree pit"):
        grove_square.build()
    with pytest.raises(ValueError, match="open cells"):
        grove_ground.updated(grid.read_bytes(), sites)
