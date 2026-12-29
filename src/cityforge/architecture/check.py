"""Compare the assembled surface against original samples in the fitted local frame."""

import numpy as np

from cityforge.contracts.base import require


def sample_roof(scene, xy):
    """Highest vertical ray intersection, including roof overhangs and ornaments."""
    out = np.full(len(xy), -np.inf)
    for mesh in scene.geometry.values():
        triangles = mesh.triangles.copy()
        triangles[:, :, 2] *= -1
        a, b, c = triangles.transpose(1, 0, 2)
        u, v = b - a, c - a
        det = u[:, 0] * v[:, 2] - u[:, 2] * v[:, 0]
        # Decorated facades have many vertical triangles. Filter them first.
        ids = np.flatnonzero(abs(det) > 1e-9)
        for start in range(0, len(ids), 256):
            chosen = ids[start : start + 256]
            block = triangles[chosen][:, :, [0, 2]]
            low = block.min(axis=1)
            high = block.max(axis=1)
            x, y = xy.T
            rows, cols = np.where(
                (x >= low[:, 0, None])
                & (x <= high[:, 0, None])
                & (y >= low[:, 1, None])
                & (y <= high[:, 1, None])
            )
            idx = chosen[rows]
            dx, dy = (xy[cols] - a[idx][:, [0, 2]]).T
            alpha = (dx * v[idx, 2] - dy * v[idx, 0]) / det[idx]
            beta = (dy * u[idx, 0] - dx * u[idx, 2]) / det[idx]
            valid = (alpha >= -1e-9) & (beta >= -1e-9) & (alpha + beta <= 1 + 1e-9)
            h = a[idx, 1] + alpha * u[idx, 1] + beta * v[idx, 1]
            np.maximum.at(out, cols[valid], h[valid])
    return np.maximum(out, 0)


def compare(scene, cells, diagnostics):
    a, b = diagnostics["axis_xy"]
    require(np.isclose(a * a + b * b, 1), "orientation")
    xy = (cells[:, :2] - diagnostics["origin_xy_m"]) @ np.array([[a, -b], [b, a]])
    height = sample_roof(scene, xy)
    error = height - cells[:, 2]
    return {
        "count": len(height),
        "uncovered": int((height == 0).sum()),
        "mae_m": float(abs(error).mean()),
        "bias_m": float(error.mean()),
        "p90_m": float(np.percentile(abs(error), 90)),
    }
