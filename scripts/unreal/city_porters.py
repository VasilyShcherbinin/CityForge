"""Open medieval fabric on Porters Lane. Retain the Survey masonry system."""

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
import watergate as wg
from precinct_north import logo

REGISTER = json.loads(Path("studies/city-pass/porters.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
MOSS = (95, 99, 64)
FLINT = (116, 110, 99)
SILL = (169, 158, 134)


def age(model):
    # Shared vertices receive identical offsets. Vary course height and
    # projection without moving the footprint or sealing openings.
    stones = model.parts["stone"]
    xyz = np.asarray([p for p, c in stones])
    colors = np.asarray([c for p, c in stones], dtype=float)
    x, y, z = xyz.transpose(2, 0, 1)
    ox = 0.019 * np.sin(y * 12.35 + z * 5.147) * np.cos(x * 7.127)
    oy = 0.021 * np.sin(x * 11.33 - z * 6.147) * np.cos(y * 7.327)
    oz = 0.025 * np.sin(x * 7.77 - y * 4.432) * np.sin(z * 13.571 + y * 2.111)
    xyz += np.stack([ox, oy, oz], 2)
    cx, cy, cz = xyz.mean(axis=1).T
    wet = np.exp(-(((cz - 3.533) / 1.443) ** 2))
    salt = 0.5 * np.cos(0.871 * cx + 1.566 * cy - 0.526 * cz) + 0.5 * np.sin(
        3.731 * cx - 1.371 * cy + 1.673 * cz
    )
    colors *= (
        np.array([0.827, 0.852, 0.896]) * (1 + 0.115 * salt - 0.063 * wet)[:, None]
    )
    # Subdued staining of the lowest courses.
    colors[:, 0] -= wet * 2
    model.parts["stone"] = list(zip(xyz, np.clip(colors, 28, 232), strict=True))


def palace():
    m = wg.palace()
    m.angles = m.angles[:2]
    # The thin, fractured masonry over the door seen from the open court.
    m.box(12.211, 0.709, 2.281, 1.816, 0.612, 0.154, FLINT)
    for x in (11.317, 13.109):
        for j in range(7):
            m.box(x, 0.994, 0.351 + j * 0.265, 0.211, 0.169, 0.239, SILL)
    for j in range(3):
        m.box(
            12.164,
            1.83 - 0.293 * j,
            0.091 + j * 0.125,
            1.636,
            0.081,
            0.068,
            (103, 95, 79),
        )
    for x in (14.982, 15.117):
        m.box(x, 3.921, -0.583, 0.261, 1.456, 0.688, (122, 118, 106))
    # The inner face of the west opening has a projecting ashlar sill.
    m.box(0.991, 3.886, 6.302, 0.242, 1.812, 0.152, SILL)
    m.box(0.997, 3.883, 6.391, 0.248, 0.166, 1.29, wg.LIME)
    for j in range(4):
        for y in (3.138, 4.637):
            m.box(1.023, y, 6.401 + j * 0.286, 0.198, 0.159, 0.246, SILL)
    age(m)
    return m


def tower():
    m = wg.Ruin(-995.134, 136.713, 3.31, 0.285)
    # Four blind corbel heads on the seaward face. The slits belong
    # farther around the drum, not in the corbel arches.
    m.wall(
        (0, 0),
        (5.2, -0.34),
        [9.32, (2.56, 9.62), 9.841],
        [wg.arch(2.608, 4.229, 4.936, 0.106, 0.191)],
        1.12,
    )
    for j in range(4):
        x = 0.743 + 1.126 * j
        m.hood(x, 7.693, 0.423, 0.497, -0.249)
        for a, b in pairwise(np.linspace(0, math.pi, 13)):
            m.poly(
                [
                    (x + 0.421 * math.cos(t), d, 7.697 + 0.495 * math.sin(t))
                    for t, d in ((a, -0.245), (a, 0.071), (b, 0.071), (b, -0.245))
                ],
                FLINT,
            )
    for j in range(5):
        for i in range(3):
            m.box(
                0.174 + 1.126 * j,
                -0.093 - 0.113 * i,
                7.186 + i * 0.188,
                0.317,
                0.379 + 0.188 * i,
                0.179,
                SILL,
            )
    m.wall(
        (5.3, 6.22),
        (0, 6.22),
        [6.63, (1.07, 9.113), (2.16, 8.924), (3.5, 9.329), 7.412],
        [wg.arch(2.55, -1, 2.59, 0.69, 0.77), sh.box(1.07, 4.26, 1.78, 5.18)],
        1.11,
    )
    m.hood(2.55, 2.59, 0.77, 0.69, -0.12)
    m.wall((0, 6.22), (0, 0), [7.429, (4.9, 8.417), 9.36], depth=0.83)
    profile = [
        (5.19, -0.35, 9.916),
        (5.33, 1.36, 8.24),
        (6.57, -0.28, 9.35),
        (8.41, -1.22, 10.16),
        (10.46, -1.28, 9.13),
        (12.35, -0.44, 8.46),
        (13.68, 1.14, 8.452),
        (14.19, 3.14, 7.263),
        (13.79, 5.16, 1.54),
        (14.37, 11.78, 0.71),
    ]
    apertures = {
        2: [wg.arch(1, 5.46, 6.24, 0.14, 0.33)],
        3: [
            wg.arch(0.978, 3.213, 4.494, 0.242, 0.587),
            sh.box(1.141, 6.024, 1.622, 6.997),
            sh.box(0.556, 9.126, 0.793, 9.398),
        ],
        4: [sh.box(0.302, 5.971, 1.42, 7.324)],
        5: [wg.arch(0.909, 5.461, 6.24, 0.142, 0.352)],
        6: [sh.box(0.428, 5.001, 1.33, 6.327)],
    }
    for i, (a, b) in enumerate(pairwise(profile)):
        m.wall(a[:2], b[:2], [a[2], b[2]], apertures.get(i, ()), 1.24)
        if i == 3:
            m.hood(0.978, 4.494, 0.587, 0.242, 1.367)
            m.box(0.998, 1.192, 3.079, 1.499, 0.45, 0.13, SILL)
    m.wall(
        (14.37, 11.78),
        (5.34, 11.78),
        [0.71, (5.9, 0.85), (7.91, 1.53), 3.28],
        depth=0.72,
    )
    m.wall(
        (5.34, 11.78), (5.3, 6.22), [3.25, (1.35, 1.26), (3.64, 0.87), 4.8], depth=0.77
    )
    # Paired round-headed recesses at the foot of the drum. The backs
    # are deliberately closed. Retain the low northern parapet and sign.
    m.wall(
        (10.722, 0.836),
        (7.124, 1.021),
        [2.447, (1.342, 2.163), 2.238],
        [
            wg.arch(1.096, -1, 1.062, 0.617, 0.639),
            wg.arch(2.801, -1, 1.191, 0.404, 0.359),
        ],
        0.568,
    )
    m.hood(1.096, 1.062, 0.639, 0.617, -0.098)
    m.hood(2.801, 1.191, 0.359, 0.404, -0.103)
    m.angles = m.angles[:2]
    m.angles.append((math.pi, 12.945, 12.034))
    m.box(1.175, 0.033, 0.647, 1.727, 0.093, 0.335, wg.LIME, "paint")
    logo(m, "PORTERS LANE", 1.175, 0.034, 0.831, 1.675, 0.239, wg.IRON, None)
    for x in (0.494, 1.853):
        m.box(x, 0.039, -0.417, 0.067, 0.078, 1.146, wg.IRON, "paint")
    m.angles.pop()
    for j in range(8):
        m.lathe(
            6.439 + 0.251 * j,
            2.036 + 0.177 * math.sin(j),
            [(0.083, -0.236), (0.113, 0.082), (0.017, 0.265 + 0.062 * (j % 3))],
            MOSS,
            5,
        )
    age(m)
    return m


def build(m, key):
    model = tower() if key == wg.TOWER else palace()
    for role, parts in model.parts.items():
        m.parts[role].extend(parts)
