"""Check CityPass additions in the exact frame used for FBX export."""

import numpy as np


def check_faces(xyz, key, role):
    positions = np.asarray(xyz, dtype=np.float32) * 100
    a, b, c = positions.transpose(1, 0, 2)
    lost = np.flatnonzero((np.cross(b - a, c - a) == 0).all(axis=1))
    if lost.size:
        raise ValueError(("Collapsed centimetre face", key, role, int(lost[0])))


def check_canted_glass(triangles, key, origin, axes, ground):
    """Require a projecting three-face bay and separate upper pane at the street."""
    xyz = np.asarray(triangles, dtype=float).reshape(-1, 3, 3)
    centers = xyz.mean(axis=1)
    depth = (centers[:, :2] - origin) @ axes[:, 1]
    height = centers[:, 2] - ground
    bay = (depth < -0.25) & (height > 0.5) & (height < 2.6)
    upper = (depth < 0) & (height > 3)
    # Door lites and garden-facing windows cannot satisfy either check.
    if bay.sum() < 6 or upper.sum() < 2:
        raise ValueError(("Missing bay or upper glazing", key, bay.sum(), upper.sum()))
