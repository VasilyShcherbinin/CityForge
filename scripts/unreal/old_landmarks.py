"""Old Town landmarks, metre ENU. See studies/old-town/landmarks.json for photographs."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh

OAK = (64, 53, 47)
SILVER = (101, 91, 80)
PLASTER = (229, 221, 204)
RED = (152, 83, 58)
TILE = (119, 81, 61)
RUBBLE = (167, 156, 135)
TRIM = (210, 201, 178)
IRON = (33, 33, 33)
SHADE = (30, 30, 26)
LEAD = (84, 88, 83)


def strip(m, a, b, d, w, c):
    """Raised face of a flat strap, in facade coordinates."""
    x, z = a
    u, v = b
    k = w / (2 * math.hypot(u - x, v - z))
    s, t = (z - v) * k, (u - x) * k
    m.poly(
        [
            (x - s, -d, z - t),
            (u - s, -d, v - t),
            (u + s, -d, v + t),
            (x + s, -d, z + t),
        ],
        c,
        "plain",
    )


def tube(m, x, y, profile, c, n=10, role="paint"):
    def ring(z, r):
        return [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]

    for lo, hi in pairwise(profile):
        a, b = ring(*lo), ring(*hi)
        for i in range(n):
            m.poly([a[i - 1], a[i], b[i], b[i - 1]], c, role)
    m.poly(b, c, role)


def lights(m, x, d, z, w, h, n, c=OAK, lead=True):
    """Transom and diamond quarries, clipped to each window."""
    m.box(x, -d, z - 0.07, w + 0.16, 0.14, h + 0.14, c, "paint")
    m.poly(
        [
            (x + a * w, -d - 0.08, z + b * h)
            for a, b in [(-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1)]
        ],
        (68, 77, 76),
        "glass",
    )
    if lead:
        for direction in [-1, 1]:
            for s in np.arange(-h / 1.65 + 0.14, w, 0.21):
                a, b = max(0, -1.65 * s), min(h, 1.65 * (w - s))
                if b - a > 0.04:
                    strip(
                        m,
                        (x + direction * (s + a / 1.65 - w / 2), z + a),
                        (x + direction * (s + b / 1.65 - w / 2), z + b),
                        d + 0.09,
                        0.015,
                        LEAD,
                    )
    for i in range(n + 1):
        m.box(x - w / 2 + i * w / n, -d - 0.1, z, 0.053, 0.065, h, c, "paint")
    if h > 1.05:
        m.box(x, -d - 0.11, z + 0.52 * h, w, 0.08, 0.056, c, "paint")
    m.box(x, -d - 0.08, z - 0.1, w + 0.18, 0.20, 0.085, c, "paint")


def gable(m, x, a, b, half, base, top, c, role="paint", roof=TILE):
    for y in (a, b):
        points = [(x - half, y, base), (x + half, y, base), (x, y, top)]
        m.poly(points if y == a else points[::-1], c, role)
    for i, j in pairwise([(x - half, base), (x, top), (x + half, base)]):
        m.poly(
            [(u, v, z) for (u, z), v in ((i, a), (j, a), (j, b), (i, b))], roof, "tile"
        )
    m.box(x, (a + b) / 2, top - 0.025, 0.13, b - a, 0.09, roof, "paint")


def merchant(m, z, shape):
    start = {role: len(pieces) for role, pieces in m.parts.items()}
    # The projecting storey rests on four posts. Set the shop face well behind.
    width, length = 7.35, 18.91
    eaves, peak = z + 5.96, z + 9.37
    m.box(
        width / 2,
        (1.12 + length) / 2,
        z - 1,
        width,
        length - 1.12,
        6.96,
        RUBBLE,
        "stone",
    )
    m.box(width / 2, 0.54, z + 3.3, width, 1.2, 2.66, PLASTER, "paint")
    gable(
        m,
        width / 2,
        -0.1,
        length + 0.04,
        width / 2 + 0.12,
        eaves,
        peak,
        PLASTER,
        roof=(108, 87, 67),
    )
    for side in [-1, 1]:
        strip(
            m, (width / 2 + side * 3.81, eaves), (width / 2, peak), 0.15, 0.17, SILVER
        )
        strip(
            m,
            (width / 2 + side * 3.71, eaves),
            (width / 2, peak - 0.1),
            0.14,
            0.11,
            OAK,
        )
    # Repaired masonry and brick patching on the northern return.
    for j, y in enumerate((1.32, 4.9, 10.3, 14.8, 18.68)):
        m.box(width, y, z, 0.12, 0.34 + 0.14 * (j % 2), 5.9, RED, "brick")
    m.box(width - 0.44, 10, z + 4, 0.89, 1.24, 4.15, (132, 72, 56), "brick")
    m.box(width - 0.44, 10, z + 8.1, 0.99, 1.34, 0.16, TILE, "brick")
    for i in (3.1, 7.6, 14.2):
        m.box(width, i, z + 3.34, 0.1, 0.53, 1.17, TRIM, "ashlar")
        m.box(width + 0.05, i, z + 3.45, 0.05, 0.31, 0.96, SHADE, "plain")
    m.box(1.07, 0.11, z - 0.32, 1.95, 2.32, 0.54, RUBBLE, "stone")
    m.box(1.07, 1.08, z + 0.22, 1.54, 0.13, 2.9, SHADE, "plain")
    m.box(4.62, 1.06, z - 0.52, 5.17, 0.2, 1.84, PLASTER, "paint")
    lights(m, 4.65, -1.06, z + 1.33, 4.76, 1.79, 6, SILVER, False)
    for j in range(5):
        m.box(4.64, 0.82, z + 1.16 + 0.21 * j, 5.02, 0.15, 0.2, (42, 37, 32), "paint")
    for i in (2.66, 3.6, 4.6, 5.67, 6.59):
        m.box(i, 0.91, z + 0.63, 0.12, 0.13, 0.55, SILVER, "plain")
    m.box(5.99, 0.53, z - 0.84, 2.82, 1.25, 1.46, RUBBLE, "stone")
    m.box(3.31, 1.01, z - 0.17, 2.23, 0.36, 0.77, SHADE, "paint")
    for i in (0.16, 2.03, 4.7, 7.19):
        m.box(i, 0, z - 0.71, 0.46, 0.54, 1.33, RUBBLE, "stone")
        m.box(i, 0, z + 0.59, 0.49, 0.57, 0.08, TRIM, "ashlar")
        m.box(i, 0, z + 0.66, 0.25, 0.26, 2.77, SILVER, "paint")
    for i in (2.82, 3.86):
        m.box(i, 0.16, z - 0.33, 0.065, 0.065, 1.57, SILVER, "paint")
    m.box(3.34, 0.16, z + 1.21, 1.11, 0.07, 0.06, SILVER, "paint")
    m.box(3.34, 0.16, z + 0.74, 1.11, 0.07, 0.06, SILVER, "paint")
    for sign in (-1, 1):
        pts = [
            (1.095 + sign * 0.83 * math.cos(a), -0.092, z + 2.38 + 0.89 * math.sin(a))
            for a in np.linspace(0, math.pi / 2, 10)
        ]
        for a, b in pairwise(pts):
            p = [a, (1.095 + sign * 0.85, -0.092, z + 3.31), b]
            m.poly(p if sign > 0 else p[::-1], SILVER, "paint")
    for h, w in ((3.31, 7.38), (5.9, 7.41), (7.67, 3.68)):
        m.box(width / 2, -0.11, z + h, w, 0.16, 0.21, SILVER, "paint")
    for i in range(-6, 7):
        x = width / 2 + 0.584 * i
        if i:
            m.box(
                x,
                -0.095,
                z + 3.39,
                0.14,
                0.12,
                (1.21 if abs(i) == 1 else 2.51),
                SILVER,
                "paint",
            )
        m.box(x, -0.11, eaves, 0.15, 0.12, 3.33 - 0.54 * abs(i), SILVER, "paint")
    m.box(width / 2, -0.1, z + 3.41, 0.13, 0.12, 1.18, SILVER, "paint")
    m.box(width / 2, -0.09, z + 4.52, 2.06, 0.1, 1.26, SHADE, "plain")
    m.box(width / 2, -0.13, z + 4.49, 2.15, 0.11, 0.13, SILVER, "paint")
    for i in range(-4, 5):
        m.box(
            width / 2 + i * 0.217, -0.15, z + 4.58, 0.03, 0.047, 1.24, SILVER, "paint"
        )
    # Hoist, barrel staves and iron hoops.
    m.box(width / 2, -1.04, z + 7.73, 0.16, 2.15, 0.19, OAK, "paint")
    tube(m, width / 2, -1.95, [(z + 7.29, 0.021), (z + 7.73, 0.021)], IRON)
    for i in range(16):
        a = i * math.tau / 16
        c = (107 + 9 * (i % 3), 62 + 6 * (i % 3), 38)
        for h, l in pairwise([0, 0.27, 0.56, 0.84, 1.11]):
            m.poly(
                [
                    (
                        width / 2 + (0.451 - 0.21 * (b - 0.555) ** 2) * math.cos(t),
                        -1.95 + (0.451 - 0.21 * (b - 0.555) ** 2) * math.sin(t),
                        z + 6.19 + b,
                    )
                    for t, b in ((a, h), (a + 0.391, h), (a + 0.391, l), (a, l))
                ],
                c,
                "paint",
            )
    m.poly(
        [
            (width / 2 + 0.392 * math.cos(t), -1.95 + 0.392 * math.sin(t), z + 6.186)
            for t in np.linspace(math.tau, 0, 16, endpoint=False)
        ],
        OAK,
        "paint",
    )
    for h in [0, 0.16, 0.41, 0.88, 1.07]:
        r = 0.466 - 0.21 * (h - 0.555) ** 2
        tube(m, width / 2, -1.95, [(z + 6.19 + h, r), (z + 6.23 + h, r)], IRON, 16)
    # Preserve mapped width and frontage. Fit overall ridge height to the DSM.
    for role, pieces in m.parts.items():
        for points, _ in pieces[start.get(role, 0) :]:
            points[:, 2] = z + 0.93 * (points[:, 2] - z)
    for x in (-0.3, 5.0):
        tube(
            m,
            x,
            -1.05,
            [
                (z - 0.48, 0.085),
                (z + 0.78, 0.085),
                (z + 0.83, 0.105),
                (z + 0.89, 0.1),
                (z + 0.97, 0.051),
            ],
            IRON,
        )
        tube(m, x, -1.05, [(z + 0.8, 0.109), (z + 0.86, 0.109)], (171, 45, 29))
    m.box(-0.52, 0.15, z + 0.29, 0.74, 0.07, 1.42, (33, 42, 37), "paint")
    for x in (-0.86, -0.18):
        m.box(x, 0.15, z - 0.46, 0.04, 0.08, 2.18, IRON, "paint")
    for i in range(4):
        m.box(-0.52, 0.104, z + 0.64 + i * 0.24, 0.49, 0.02, 0.027, PLASTER, "paint")


BLUE = (29, 53, 108)
COPPER = (126, 157, 142)


def arch(m, x, d, z, w, h, c, role="paint"):
    """Two-centred head and straight jambs. Return profile for secondary tracery."""
    rise = 0.61 * w
    spring = z + h - rise
    p = [(x - w / 2, -d, z), (x + w / 2, -d, z)]
    for i in range(-10, 11):
        f = i / 10
        p.append(
            (
                x - w * f / 2,
                -d,
                spring + rise * math.sqrt(1.6 * (1 - abs(f)) - 0.6 * (1 - abs(f)) ** 2),
            )
        )
    m.poly(p, c, role)


def lancet(m, x, z, w, h, n):
    # Three stepped archivolts, a dark recess and individual pointed lights.
    for i, c in enumerate((RUBBLE, TRIM, (155, 145, 130), (188, 176, 150))):
        r = 0.34 - 0.093 * i
        arch(m, x, 0.04 + 0.018 * i, z, w + 2 * r, h + r, c, "ashlar")
    arch(m, x, 0.11, z, w, h, SHADE)
    for sign in (-1, 1):
        m.box(
            x + sign * (w / 2 + 0.09),
            -0.099,
            z,
            0.14,
            0.18,
            h - 0.61 * w,
            TRIM,
            "ashlar",
        )
    m.box(x, -0.1, z - 0.13, w + 0.69, 0.37, 0.15, RUBBLE, "ashlar")
    m.box(x, -0.165, z - 0.038, w + 0.63, 0.31, 0.065, TRIM, "ashlar")
    # Reflective glazing behind narrow glazing bars. Avoid rectangular room UVs here.
    top = z + h - 0.61 * w

    def head(q):
        f = max(0, 1 - abs(q) * 2 / w)
        return top + 0.61 * w * math.sqrt(1.6 * f - 0.6 * f * f)

    width = w / n
    for i in range(n):
        u = -w / 2 + width * (i + 0.5)
        crest = head(abs(u) + width * 0.42)
        j = min(crest - 0.13, top + width * 0.96)
        arch(m, x + u, 0.125, z, width, j - z, TRIM, "ashlar")
        arch(m, x + u, 0.136, z, width - 0.107, j - z - 0.092, (43, 52, 62), "glass")
        for off in (-0.19, 0.19):
            strip(
                m,
                (x + u + off * width, z),
                (x + u + off * width, j - 0.19),
                0.142,
                0.015,
                LEAD,
            )
        for t in np.arange(z + 0.43, j - 0.45, 0.43):
            strip(
                m,
                (x + u - width * 0.425, t),
                (x + u + width * 0.425, t),
                0.142,
                0.019,
                LEAD,
            )
        # Paired vertical sub-lights rise through the upper wheel.
        for s in (-1, 1):
            offset = u + width * 0.22 * s
            if head(offset) > j + 0.22:
                strip(
                    m,
                    (x + offset, j - 0.127),
                    (x + offset, head(offset)),
                    0.15,
                    0.054,
                    TRIM,
                )
        if i:
            mid = u - width * 0.5
            strip(m, (x + mid, j - 0.43), (x + mid, head(mid)), 0.15, 0.064, TRIM)
            for sign in (-1, 1):
                strip(
                    m,
                    (x + mid, j - 0.29),
                    (
                        x + mid + sign * width * 0.42,
                        min(j + 0.64, head(mid + sign * width * 0.42)),
                    ),
                    0.152,
                    0.062,
                    TRIM,
                )


def church_door(m, x, z):
    # Square hood with projecting stops around a recessed blue west door.
    m.box(x, -0.036, z - 0.08, 2.7, 0.17, 2.93, TRIM, "ashlar")
    for i in range(4):
        r = 1.012 + 0.101 * i
        d = 0.15 + i * 0.045
        c = [RUBBLE, TRIM, (162, 145, 120), TRIM][i]
        for sign in (-1, 1):
            m.box(
                x + sign * r,
                -d,
                z + (1.57 if i == 3 else 0),
                0.083,
                0.16,
                2.61 + 0.08 * i - (1.57 if i == 3 else 0),
                c,
                "ashlar",
            )
        m.box(x, -d, z + 2.57 + 0.08 * i, 2 * r + 0.08, 0.16, 0.09, c, "ashlar")
    arch(m, x, 0.145, z, 1.97, 2.59, RUBBLE)
    arch(m, x, 0.16, z, 1.88, 2.53, SHADE)
    arch(m, x, 0.175, z, 1.67, 2.43, BLUE)
    for i in range(-4, 5):
        strip(
            m,
            (x + i * 0.18, z),
            (x + i * 0.18, z + 2.35 - 0.133 * abs(i)),
            0.18,
            0.011,
            (21, 30, 53),
        )
    for sign in (-1, 1):
        q = x + sign * 2.37
        m.box(q, -0.16, z + 1.14, 1.19, 0.16, 0.89, LEAD, "paint")
        m.box(q, -0.25, z + 1.18, 1.12, 0.035, 0.81, BLUE, "paint")
        if sign == 1:
            for i in [-1, 0, 1]:
                m.box(
                    q + i * 0.345,
                    -0.27,
                    z + 1.24,
                    0.319,
                    0.02,
                    0.51,
                    (181, 184 - 12 * i, 182),
                    "paint",
                )
        else:
            for i in range(5):
                m.box(
                    q,
                    -0.27,
                    z + 1.31 + 0.104 * i,
                    0.81 - 0.04 * (i % 3),
                    0.02,
                    0.013,
                    PLASTER,
                    "plain",
                )
        m.box(q, -0.61, z + 0.42, 1.61, 0.54, 0.072, SILVER, "paint")
        for off in (-0.71, 0.71):
            m.box(q + off, -0.81, z - 0.21, 0.068, 0.078, 0.67, SILVER, "paint")
            m.box(q + off, -0.39, z - 0.21, 0.068, 0.078, 1.22, SILVER, "paint")
        m.box(q, -0.39, z + 0.96, 1.61, 0.09, 0.074, SILVER, "paint")
        for off in range(-4, 5):
            m.box(q + off * 0.15, -0.39, z + 0.47, 0.064, 0.05, 0.5, SILVER, "paint")


def spire(m, x, y, z):
    # Crossing follows the high DSM cells, not the footprint centroid.
    m.box(x, y, z + 9, 6.01, 6.15, 10.1, RUBBLE, "stone")
    for h, w, t in [
        (12.6, 6.17, 0.25),
        (17.58, 6.19, 0.19),
        (17.9, 6.42, 0.28),
        (18.44, 6.29, 0.55),
        (18.96, 6.52, 0.21),
    ]:
        m.box(x, y, z + h, w, w + 0.14, t, TRIM, "ashlar")
    for sign in (-1, 1):
        for side in (-1, 1):
            m.box(
                x + sign * 2.805,
                y + side * 2.87,
                z + 11,
                0.47,
                0.47,
                6.96,
                TRIM,
                "ashlar",
            )
    for i in range(4):
        a = i * math.pi / 2
        radius = 3.075 if i % 2 == 0 else 3.005
        m.angles.append((a, x + radius * math.sin(a), y - radius * math.cos(a)))
        arch(m, 0, 0.052, z + 13.91, 1.07, 2.55, TRIM, "ashlar")
        arch(m, 0, 0.071, z + 14.08, 0.81, 2.14, SHADE)
        for j in range(11):
            m.box(
                0,
                -0.093,
                z + 14.1 + 0.147 * j,
                0.78,
                0.085,
                0.06,
                (77, 67, 54),
                "paint",
            )
        for s in (-1, 1):
            m.box(s * 1.42, -0.038, z + 12.79, 0.16, 0.09, 0.61, SHADE, "plain")
        m.angles.pop()

    # Pale masonry planes, narrow weathered bands and metal finial.
    def radius(t):
        return 2.91 * (49.18 - t) / 30.01 + 0.05

    for i in range(8):
        a = math.pi * (i + 0.5) / 4
        for j in range(10):
            h = 19.17 + 3 * j
            for l, u, c in [
                (h, h + 0.08, (132, 130, 119)),
                (h + 0.08, h + 3, (191 + 3 * (i % 3), 187 + 3 * (i % 3), 173)),
            ]:
                m.poly(
                    [
                        (
                            x + radius(t) * math.cos(b),
                            y + radius(t) * math.sin(b),
                            z + t,
                        )
                        for b, t in (
                            (a, l),
                            (a + math.pi / 4, l),
                            (a + math.pi / 4, u),
                            (a, u),
                        )
                    ],
                    c,
                    "ashlar",
                )
    tube(
        m,
        x,
        y,
        [(z + 49.16, 0.07), (z + 49.49, 0.16), (z + 49.63, 0.08), (z + 50.24, 0.031)],
        (135, 106, 57),
    )
    m.box(x, y, z + 49.93, 0.073, 0.86, 0.07, (135, 106, 57), "paint")


def church(m, z, shape):
    mid = 10.42
    # Survey west edge normal points along the nave. The low north roof starts
    # inside the mapped outline. East chapels share a lower ridge.
    m.box(mid, 16.8, z - 1.16, 18.39, 33.6, 8.83, RUBBLE, "stone")
    m.box(mid, 16.8, z - 0.41, 18.59, 33.79, 1.04, (141, 133, 118), "stone")
    m.box(mid, 16.8, z + 0.59, 18.71, 33.81, 0.13, TRIM, "ashlar")
    for side in (-1, 1):
        a = mid + side * 3.69
        b = mid + side * 9.28
        for offset in [0, 33.6]:
            h = [(a, offset, z + 7.67), (b, offset, z + 7.67), (a, offset, z + 9.92)]
            m.poly(h if (offset == 0) == (side == 1) else h[::-1], RUBBLE, "stone")
        roof = [
            (a, 0, z + 9.92),
            (b, 0, z + 7.67),
            (b, 33.6, z + 7.67),
            (a, 33.6, z + 9.92),
        ]
        m.poly(roof if side == 1 else roof[::-1], COPPER, "paint")
        for j in range(30):
            d = j * 1.15
            p = [
                (a, d, z + 9.957),
                (b, d, z + 7.707),
                (b, d + 0.035, z + 7.707),
                (a, d + 0.035, z + 9.957),
            ]
            m.poly(p if side == 1 else p[::-1], LEAD, "paint")
        strip(m, (a, z + 9.92), (b, z + 7.67), 0.092, 0.22, TRIM)
        m.box(b, 16.8, z + 7.56, 0.15, 33.7, 0.19, LEAD, "paint")
        m.angles.append((side * math.pi / 2, mid + side * 9.195, 16.8))
        for j in range(7):
            lancet(m, (j - 3) * 4.64, z + 2.26, 2.24, 4.14, 3)
        for j in range(8):
            m.box(
                (j - 3.5) * 4.64, -0.112, z - 0.44, 0.43, 0.31, 7.98, RUBBLE, "ashlar"
            )
        m.angles.pop()
    for a, b, h in ((0, 23.44, 12.78), (23.44, 33.6, 11.51)):
        m.box(mid, (a + b) / 2, z + 7.665, 7.6, b - a, 3.06, RUBBLE, "stone")
        gable(m, mid, a, b, 3.86, z + 10.725, z + h, TRIM, "stone", LEAD)
    for side in (-1, 1):
        strip(m, (mid, z + 12.78), (mid + side * 3.86, z + 10.725), 0.092, 0.225, TRIM)
        x = mid + side * 3.62
        for h, w, d, t in [
            (-0.48, 1.1, 1.33, 1.41),
            (0.93, 0.95, 1.17, 3.46),
            (4.39, 0.78, 0.87, 3.14),
        ]:
            m.box(x, -d / 2, z + h, w, d, t, RUBBLE, "ashlar")
            m.box(x, -d / 2, z + h + t - 0.12, w + 0.15, d + 0.23, 0.18, TRIM, "ashlar")
        lancet(m, mid + side * 6.22, z + 2.21, 2.25, 4.18, 3)
    lancet(m, mid, z + 3.67, 4.02, 5.71, 5)
    church_door(m, mid, z)
    m.box(mid, 0, z + 12.68, 0.093, 0.11, 0.87, RUBBLE, "ashlar")
    m.box(mid, 0, z + 13.21, 0.49, 0.11, 0.08, RUBBLE, "ashlar")
    m.angles.append((math.pi, mid, 33.6))
    lancet(m, 0, z + 2.98, 4.13, 5.95, 5)
    for i in (-1, 1):
        lancet(m, 6.39 * i, z + 2.37, 2.18, 4.28, 3)
    m.angles.pop()
    spire(m, mid, 23.39, z)


@lru_cache(maxsize=1)
def outlines():
    report = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        b["id"]: b
        for b in report["buildings"] + report["extension"]
        if b["id"] in BUILDERS
    }


def build(m, key):
    """First x axis follows the principal facade. Positive local y runs inward."""
    index, builder = BUILDERS[key]
    b = outlines()[key]
    points = np.array(b["outline"][0])
    x, y = points[index]
    u, v = points[index + 1] - points[index]
    angle = math.atan2(v, u)
    c, s = math.cos(angle), math.sin(angle)
    m.angles.append((angle, x, y))
    builder(m, b["ground"], sh.Polygon((points - [x, y]) @ np.array([[c, -s], [s, c]])))
    m.angles.pop()


def wing(m, shape, z, x0, x1, y0, y1, base, ridge, axis=0):
    """Clip the two pitches to a surveyed wing, including the inner courtyard."""
    half = ((x1 - x0) if axis == 0 else (y1 - y0)) / 2
    center = (x0 if axis == 0 else y0) + half

    def height(p):
        return z + ridge - (ridge - base) * abs(p[axis] - center) / half

    region = sh.intersection(shape, sh.box(x0, y0, x1, y1))
    for boundary in (
        sh.box(-100, -100, center if axis == 0 else 100, center if axis else 100),
        sh.box(center if axis == 0 else -100, center if axis else -100, 100, 100),
    ):
        for face in sh.get_parts(sh.intersection(region, boundary)):
            if face.area < 0.001:
                continue
            face = sh.orient_polygons(face)
            for triangle in sh.get_parts(sh.constrained_delaunay_triangles(face)):
                points = sh.orient_polygons(triangle).exterior.coords
                m.poly([(x, y, height((x, y))) for x, y in points[:-1]], TILE, "tile")
            for a, b in pairwise(face.exterior.coords):
                if a[axis] == b[axis] == center:
                    continue
                m.poly(
                    [(*a, z - 2.15), (*b, z - 2.15), (*b, height(b)), (*a, height(a))],
                    RED,
                    "brick",
                )


def stack(m, x, y, z, n):
    w = 0.21 + 0.31 * n
    m.box(x, y, z - 3.04, w, 0.57, 3.05, (117, 77, 56), "brick")
    m.box(x, y, z, w + 0.12, 0.7, 0.18, (101, 85, 62), "stone")
    for i in range(n):
        q = x + (i - (n - 1) / 2) * 0.31
        tube(
            m,
            q,
            y,
            [(z + 0.16, 0.133), (z + 0.58, 0.087), (z + 0.59, 0.11), (z + 0.66, 0.11)],
            (172, 110, 71),
        )
        tube(m, q, y, [(z + 0.66, 0.092), (z + 0.669, 0.092)], SHADE)


def jetty(m, x, w, d, z, depth, h, n):
    """Curved plaster soffit on repeating projecting timber brackets."""

    def p(a):
        return -d + depth * math.cos(a), z + h * math.sin(a)

    for a, b in pairwise(np.linspace(0, math.pi / 2, 7)):
        m.poly(
            [
                (q, *p(t))
                for q, t in (
                    (x - w / 2, a),
                    (x + w / 2, a),
                    (x + w / 2, b),
                    (x - w / 2, b),
                )
            ],
            PLASTER,
            "paint",
        )
        for q in np.linspace(x - w / 2 + 0.05, x + w / 2 - 0.05, n):
            m.poly(
                [
                    (q + dx, p(t)[0] - 0.017, p(t)[1] - 0.014)
                    for dx, t in ((-0.025, a), (0.025, a), (0.025, b), (-0.025, b))
                ],
                OAK,
                "plain",
            )
    for sign in (-1, 1):
        m.poly(
            [
                (x + sign * w / 2, -d + depth, z),
                (x + sign * w / 2, -d, z + h),
                (x + sign * w / 2, -d + depth, z + h),
            ][::sign],
            OAK,
            "paint",
        )
    for offset, s, t in [(0, 0.08, 0.13), (0.09, 0.15, 0.057), (0.151, 0.09, 0.062)]:
        m.box(x, -d, z + h + offset, w, s * 2, t, OAK, "paint")


def timbers(m, x, d, z, w, h, n, frame=OAK):
    for q in np.linspace(x - w / 2 + 0.053, x + w / 2 - 0.053, n + 1):
        m.box(q, -d, z, 0.10, 0.112, h, frame, "paint")
    for v in (z, z + h - 0.161):
        m.box(x, -d, v, w, 0.17, 0.161, frame, "paint")


def braced_gable(m, x, d, z, w, h, window=False):
    for sign in (-1, 1):
        strip(m, (x + sign * w / 2, z), (x, z + h), d + 0.11, 0.16, OAK)
        strip(
            m,
            (x + sign * (w / 2 + 0.056), z),
            (x, z + h + 0.091),
            d + 0.124,
            0.052,
            SILVER,
        )
        strip(
            m,
            (x + sign * w * 0.137, z),
            (x + sign * w * 0.137, z + h * 0.72),
            d + 0.12,
            0.108,
            OAK,
        )
    strip(m, (x, z), (x, z + h), d + 0.125, 0.14, OAK)
    strip(
        m,
        (x - w * 0.288, z + h * 0.417),
        (x + w * 0.288, z + h * 0.417),
        d + 0.128,
        0.108,
        OAK,
    )
    if window:
        lights(m, x, d + 0.178, z + 0.16, 0.83, 0.76, 1)


def tudor_lane(m, z):
    # Blue Anchor Lane. Local x runs away from the square along the lane.
    m.angles.append((math.pi / 2, 20.05, 0))
    m.box(0.55, 0.316, z - 0.66, 1.11, 0.706, 3.67, RED, "brick")
    m.box(0.55, 0.316, z + 3.01, 1.11, 0.706, 4.13, PLASTER, "paint")
    timbers(m, 0.55, 0.106, z + 0.31, 1.11, 6.87, 4)
    m.box(7.58, 0.444, z - 1.2, 14.02, 0.61, 8.34, RED, "brick")
    m.box(7.58, 0.23, z - 1.02, 14.02, 0.52, 1.61, TRIM, "stone")
    m.box(7.58, 0.238, z + 0.59, 14.02, 0.48, 2.37, RED, "brick")
    m.box(7.58, 0.155, z + 2.96, 14.02, 0.44, 4.18, PLASTER, "paint")
    timbers(m, 7.58, 0.059, z + 0.46, 14.02, 2.53, 39)
    timbers(m, 7.58, 0.119, z + 2.99, 14.02, 4.21, 41)
    m.box(7.58, -0.11, z + 5.04, 14.02, 0.26, 0.22, OAK, "paint")
    for i in range(7):
        x = 2.01 + i * 2.0
        strip(m, (x - 1, z + 6.9), (x, z + 5.46), 0.187, 0.178, OAK)
        strip(m, (x + 1, z + 6.9), (x, z + 5.46), 0.187, 0.178, OAK)
    for i in range(4):
        x = 8.67 + i * 1.66
        strip(
            m,
            (x - 0.83, z + (4.96 if i % 2 else 3.07)),
            (x + 0.83, z + (3.07 if i % 2 else 4.96)),
            0.19,
            0.146,
            OAK,
        )
    for x, h, w in [
        (1.42, 1.34, 1.32),
        (5.68, 3.66, 1.38),
        (7.14, 1.78, 1.19),
        (9.17, 5.61, 0.68),
        (11.67, 5.39, 1.49),
        (13.38, 1.76, 1.77),
        (13.66, 5.59, 0.78),
    ]:
        c = OAK if x < 2 else PLASTER
        projecting = x in (5.68, 11.67)
        if projecting:
            m.box(x, -0.318, z + h - 0.114, w + 0.147, 0.516, 1.32, c, "paint")
            m.box(x, -0.363, z + h - 0.19, w + 0.22, 0.57, 0.084, c, "paint")
        lights(
            m,
            x,
            0.571 if projecting else 0.232,
            z + h,
            w,
            1.1,
            3 if w > 1 else 2,
            c,
            x < 2,
        )
    m.poly(
        [
            (7.92, -0.204, z + 7.17),
            (15.14, -0.204, z + 7.17),
            (11.53, -0.204, z + 10.01),
        ],
        PLASTER,
        "paint",
    )
    braced_gable(m, 11.53, 0.25, z + 7.17, 7.22, 2.84)
    for s in (-1, 1):
        strip(m, (11.53, z + 7.17), (11.53 + s * 1.74, z + 8.61), 0.414, 0.118, OAK)
    tube(m, 3.44, -0.25, [(z - 0.23, 0.054), (z + 7.31, 0.054)], IRON)
    # Visitor information totem. No invented text.
    m.box(7.33, -0.28, z - 0.21, 0.41, 0.219, 2.83, (122, 125, 124), "paint")
    m.box(7.33, -0.409, z + 1.41, 0.417, 0.052, 1.19, (43, 44, 49), "paint")
    m.box(7.33, -0.438, z + 1.41, 0.397, 0.02, 0.41, (32, 59, 92), "paint")
    m.angles.pop()


def tudor(m, z, shape):
    # OSM survey outline and 1 m roof profiles. Southern service wing, inner
    # court, garden cross-range and the stepped west extension remain separate.
    wing(m, shape, z, -12, 0, 2, 11, 6.24, 8.65, 1)
    wing(m, shape, z, -12, 0, 11, 17, 6.24, 7.47, 1)
    wing(m, shape, z, 0, 19.46, 0.68, 8, 7.04, 9.25, 1)
    wing(m, shape, z, 0, 20.03, 8, 15.04, 7.14, 10.01, 1)
    wing(m, shape, z, 0, 11.86, 15.04, 26.2, 6.19, 10.28, 1)
    wing(m, shape, z, 11.86, 20, 15.04, 28.1, 6.28, 8.9)
    wing(m, shape, z, 11.1, 20, 28.1, 39, 4.68, 7.05)
    m.box(9.71, 1.22, z - 1, 19.42, 1.24, 4.14, RED, "brick")
    m.box(9.71, 0.86, z - 0.76, 19.42, 0.68, 1.14, TRIM, "stone")
    m.box(9.71, 0.327, z + 3.12, 19.42, 1.14, 4.05, PLASTER, "paint")
    jetty(m, 9.71, 19.42, 0.224, z + 2.89, 0.81, 0.37, 24)
    timbers(m, 9.71, 0.255, z + 3.46, 19.42, 0.684, 56)
    jetty(m, 9.71, 19.42, 0.609, z + 4.02, 0.38, 0.29, 24)
    m.box(9.71, -0.336, z + 4.32, 19.42, 0.566, 2.84, PLASTER, "paint")
    m.box(9.71, -0.717, z + 6.48, 19.42, 0.28, 0.146, OAK, "paint")
    timbers(m, 9.71, 0.663, z + 6.61, 19.42, 0.651, 50)
    m.box(9.71, -0.67, z + 7.21, 19.42, 0.24, 0.14, LEAD, "paint")
    # Doorways and five brick-edged lower openings.
    for x in (1.73, 17.67):
        m.box(x, 0.526, z + 0.06, 2.89, 0.16, 2.91, OAK, "paint")
        m.box(x, 0.405, z + 0.05, 2.47, 0.11, 2.62, SHADE, "paint")
        lights(m, x, -0.286, z + 1.56, 2.11, 0.86, 4)
        for i in range(6):
            m.box(
                x + (i - 2.5) * 0.361,
                0.323,
                z + 0.1,
                0.342,
                0.048,
                1.30,
                (53, 45, 38),
                "paint",
            )
        for i in (-1, 1):
            m.box(x + i * 1.38, 0.41, z - 0.31, 0.31, 0.58, 0.72, RUBBLE, "stone")
    for i in range(5):
        x = 4.88 + i * 2.42
        lights(m, x, -0.472, z + 0.824, 1.38, 1.786, 2)
        for sign in (-1, 1):
            strip(m, (x + sign * 0.69, z + 2.36), (x, z + 2.67), -0.292, 0.094, OAK)
        m.box(x - 1.21, 0.52, z + 0.23, 0.147, 0.23, 2.69, OAK, "paint")
    # Low iron railings on masonry.
    m.box(9.71, -0.135, z - 0.13, 12.02, 0.24, 0.43, RUBBLE, "stone")
    for i, x in enumerate(np.linspace(3.71, 15.71, 79)):
        w = 0.045 if i % 13 == 0 else 0.019
        m.box(x, -0.135, z + 0.29, w, w, 1.01 + 2 * w, IRON, "paint")
    for h in (0.42, 1.254):
        m.box(9.71, -0.135, z + h, 12.06, 0.039, 0.039, IRON, "paint")
    # Three shallow-arched transomed windows between deep end bays.
    for x in (5.71, 9.71, 13.71):
        lights(m, x, 0.684, z + 4.49, 3.18, 1.767, 6)
        for sign in (-1, 1):
            for a, b in pairwise(np.linspace(0, math.pi / 2, 10)):
                strip(
                    m,
                    (x + sign * 1.625 * math.cos(a), z + 5.74 + 0.52 * math.sin(a)),
                    (x + sign * 1.625 * math.cos(b), z + 5.74 + 0.52 * math.sin(b)),
                    0.835,
                    0.11,
                    OAK,
                )
            m.box(x + sign * 1.945, -0.692, z + 4.34, 0.108, 0.25, 2.33, OAK, "paint")
            strip(
                m,
                (x + sign * 1.941, z + 5.84),
                (x + sign * 1.51, z + 6.46),
                0.837,
                0.103,
                OAK,
            )
    for x, w, h in [
        (1.87, 3.74, 2.37),
        (7.2, 3.32, 1.92),
        (12.22, 3.32, 1.92),
        (17.55, 3.74, 2.37),
    ]:
        outer = x < 3 or x > 16
        d = 1.087 if outer else 0.72
        gable(m, x, -d, 7.88 if outer else 4.01, w / 2, z + 7.21, z + 7.21 + h, PLASTER)
        braced_gable(m, x, d, z + 7.21, w, h, not outer)
        if outer:
            jetty(m, x, w, d, z + 3.274, 0.87, 0.817, 7)
            m.box(x, 0.519, z + 4.094, w, 3.15, 3.16, PLASTER, "paint")
            timbers(m, x, d, z + 4.214, w, 3.046, 8)
            lights(m, x, d + 0.31, z + 4.47, 2.89, 1.59, 6)
            m.box(x, -d - 0.157, z + 4.339, 3.083, 0.366, 1.829, OAK, "paint")
            for sign in (-1, 1):
                m.angles.append((sign * math.pi / 2, x + sign * w / 2, -d))
                timbers(m, sign * 1.555, 0.031, z + 4.12, 3.11, 3.11, 7)
                m.angles.pop()
    tudor_lane(m, z)
    for x, y, top, n in [
        (2, 6.31, 10.42, 3),
        (10.32, 5.21, 10.33, 2),
        (17.96, 6.09, 10.39, 1),
        (13.22, 11.63, 10.66, 3),
        (7.31, 21.09, 10.59, 2),
    ]:
        stack(m, x, y, z + top, n)
    # Recessed honey-coloured range visible to the left of the jetties.
    m.angles.append((math.atan2(0.6, 11.7), -11.81, 2.41))
    ochre = (184, 153, 105)
    m.box(5.89, -0.046, z - 1.15, 11.73, 0.195, 7.58, ochre, "brick")
    m.box(5.89, -0.097, z + 6.36, 11.79, 0.36, 0.16, TRIM, "ashlar")
    for x in np.linspace(0.15, 11.57, 33):
        m.box(x, -0.176, z + 6.21, 0.132, 0.246, 0.158, TRIM, "ashlar")
    for x in (1.37, 4.31, 7.28, 10.24):
        lights(m, x, 0.193, z + 3.84, 1.19, 1.9, 3, PLASTER, False)
        m.box(x, -0.186, z + 5.817, 1.46, 0.135, 0.126, TRIM, "ashlar")
    for x in (1.37, 7.28, 10.24):
        lights(m, x, 0.193, z + 1.27, 1.46, 1.76, 3, PLASTER, False)
        m.box(x, -0.186, z + 3.12, 1.68, 0.135, 0.142, TRIM, "ashlar")
    arch(m, 4.31, 0.171, z + 0.21, 1.63, 2.86, TRIM, "ashlar")
    arch(m, 4.31, 0.19, z + 0.21, 1.38, 2.68, SHADE)
    m.angles.pop()
    stack(m, -6.11, 7.38, z + 9.26, 2)
    # Rear windows on individual facets of the garden return.
    points = list(shape.exterior.coords)
    for i in (4, 5, 6, 7):
        a, b = np.array(points[i : i + 2])
        m.angles.append((math.atan2(*(b - a)[::-1]), *np.mean([a, b], axis=0)))
        for h in (1.01, 4.19):
            lights(m, 0, 0.079, z + h, 1.28, 1.42, 3)
        m.angles.pop()


BUILDERS = {
    "way/184117645": (2, merchant),
    "way/184120201": (28, tudor),
    "way/27334243": (0, church),
}
