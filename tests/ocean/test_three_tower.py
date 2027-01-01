"""Check the full-scene packer without requiring the local survey files."""

from io import BytesIO
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture
def packer(monkeypatch):
    monkeypatch.syspath_prepend(
        str(Path(__file__).resolve().parents[2] / "scripts/three")
    )
    import tower

    return tower


@pytest.mark.parametrize("faces", [2, 101])
def test_preserve_corner_attributes(packer, faces):
    buffers = {
        "position": np.tile(np.eye(3, dtype="<f4"), (faces, 1, 1)),
        "uv": np.zeros((faces, 3, 2), dtype="<f4"),
        "color": np.zeros((faces, 3, 3), dtype="u1"),
    }
    buffers["uv"][0, 0, 0] = 1
    buffers["color"][1, 1, 1] = 255
    stream = BytesIO()
    stream.write(b"x")
    result = packer.pack(stream, buffers)
    attrs = result["attrs"]
    assert result["count"] == faces * 3
    assert all(offset % 4 == 0 for offset, _ in attrs.values())
    if faces == 101:
        assert result["vertices"] == 5
        offset, width = attrs["index"]
        indices = np.frombuffer(stream.getvalue(), f"<u{width}", faces * 3, offset)
    else:
        assert "index" not in attrs
        indices = np.arange(faces * 3)
    for name, source in buffers.items():
        offset, channels = attrs[name]
        data = np.frombuffer(
            stream.getvalue(), source.dtype, result["vertices"] * channels, offset
        )
        assert data.reshape(-1, channels)[indices].tobytes() == source.tobytes()


def test_spatial_batches_keep_face_channels_together(packer):
    ids = np.arange(12000)
    positions = np.zeros((len(ids), 3, 3), dtype="<f4")
    positions[:, :, 0] = np.where(ids % 2, -400, 400)[:, None]
    batches = list(packer.split({"position": positions, "id": ids}))
    assert len(batches) == 2
    np.testing.assert_array_equal(
        np.sort(np.concatenate([b["id"] for b in batches])), ids
    )
    for batch in batches:
        np.testing.assert_array_equal(batch["position"], positions[batch["id"]])
