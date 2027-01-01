"""Check CityPass additions in the exact frame used for FBX export."""

import numpy as np


def check_faces(xyz, key, role):
    positions = np.asarray(xyz, dtype=np.float32) * 100
    a, b, c = positions.transpose(1, 0, 2)
    lost = np.flatnonzero((np.cross(b - a, c - a) == 0).all(axis=1))
    if lost.size:
        raise ValueError(("Collapsed centimetre face", key, role, int(lost[0])))
