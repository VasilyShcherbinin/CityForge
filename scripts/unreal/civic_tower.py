"""Kimber's Tower. Coordinates in local projected metres, absolute heights in ODN."""

import math
from itertools import pairwise

import numpy as np

CENTRE = (-1200.50, 1390.0)
PEAK = 68.45
LIME = (203, 195, 176)
EDGE = (219, 210, 192)
PATINA = (96, 142, 131)
DARK = (39, 42, 43)
BRONZE = (85, 79, 67)


def half(z):
    # About 1:40 inward batter on each side. The upper storey steps in again.
    return 3.79 - 0.0245 * (z - 29.4)


def cornice(m, z, w, h, c=LIME, role="stone"):
    m.box(0, 0, z, w, w, h, c, role)


def face(m, x, y, z, w, h, c, role="plain"):
    m.poly(
        [
            (x - w / 2, -y, z),
            (x + w / 2, -y, z),
            (x + w / 2, -y, z + h),
            (x - w / 2, -y, z + h),
        ],
        c,
        role,
    )


def clock(m):
    z = 56.75

    def radial(angle, r, d):
        return (math.sin(angle) * r, -d, z + math.cos(angle) * r)

    circle = np.linspace(0, math.tau, 97)

    def rim(r, s, d, e, c):
        for a, b in pairwise(circle):
            m.poly(
                [radial(a, r, d), radial(b, r, d), radial(b, s, e), radial(a, s, e)],
                c,
                "paint",
            )

    # Translucent-looking opal panels separated by bronze ribs.
    m.poly(
        [radial(a, 1.86, 3.197) for a in circle[:-1][::-1]], (241, 232, 206), "plain"
    )
    rim(1.87, 1.93, 3.195, 3.11, BRONZE)
    rim(1.80, 1.88, 3.237, 3.237, DARK)
    rim(1.28, 1.313, 3.222, 3.222, BRONZE)
    rim(0.73, 0.75, 3.219, 3.219, BRONZE)

    def mark(angle, r, s, width, d, tone):
        x, y = math.cos(angle) * width / 2, math.sin(angle) * width / 2
        m.poly(
            [
                np.array(radial(angle, k, d)) + [i * x, 0, -i * y]
                for k, i in ((r, -1), (r, 1), (s, 1), (s, -1))
            ],
            tone,
            "paint",
        )

    for i in range(60):
        a = math.tau * i / 60
        if i % 5:
            mark(a, 1.71, 1.82, 0.028, 3.231, BRONZE)
        else:
            mark(a, 0.02, 1.29, 0.021, 3.226, BRONZE)
            mark(a, 1.31, 1.81, 0.125, 3.241, DARK)
            mark(a, 1.43, 1.68, 0.209, 3.246, DARK)
            for sign in (-1, 1):
                mark(a + sign * 0.073, 1.47, 1.64, 0.081, 3.249, DARK)
    for a, r, w, d in [
        (-math.radians(55), 1.06, 0.147, 3.28),
        (math.pi / 3, 1.51, 0.095, 3.31),
    ]:
        mark(a, -0.21, r, w, d, DARK)
        mark(a, 0.52 * r, 0.83 * r, w * 1.6, d + 0.012, DARK)
    m.poly([radial(a, 0.139, 3.345) for a in circle[:-1][::-4]], DARK, "paint")


def shaft(m):
    for side in range(4):
        m.angles.append((side * math.pi / 2, 0, 0))

        def pt(u, z, bias=0):
            return [u * half(z), -half(z) - bias, z]

        def slab(left, right, bottom, top, d, c, role="plain"):
            m.poly(
                [
                    pt(left, bottom, d),
                    pt(right, bottom, d),
                    pt(right, top, d),
                    pt(left, top, d),
                ],
                c,
                role,
            )

        slab(-1, 1, 29.3, 60.26, 0, (158, 151, 134), "stone")
        # Staggered Portland stone blocks. Narrow shadow joints at true scale.
        for j, (a, b) in enumerate(pairwise(np.linspace(29.36, 60.25, 57))):
            n = 6 if a < 43 else 5
            cuts = (
                [-1]
                + [
                    float(u)
                    for u in np.linspace(-1, 1, n + 1)[1:-1]
                    + (0.1 if j % 2 else -0.055)
                ]
                + [1]
            )
            for s, t in pairwise(cuts):
                shade = m.rng.integers(-13, 11) - int(8 * (abs(s) > 0.8))
                slab(
                    s + 0.001,
                    t - 0.001,
                    a + 0.006,
                    b - 0.006,
                    0.014,
                    np.array(LIME) + shade,
                )
        for sign in [-1, 1]:
            slab(
                sign * 0.857 - 0.009,
                sign * 0.857 + 0.009,
                29.39,
                59.94,
                0.024,
                (146, 136, 119),
            )
            slab(
                sign * 0.918 - 0.058,
                sign * 0.918 + 0.058,
                29.4,
                59.98,
                0.035,
                EDGE,
                "stone",
            )
        for j in range(6):
            z = 30.07 + j * 4.10
            d = half(z)
            slab(-0.060, 0.060, z - 0.11, z + 1.55, 0.036, EDGE, "stone")
            slab(-0.049, 0.049, z, z + 1.47, 0.052, (79, 76, 70))
            slab(-0.031, 0.031, z + 0.044, z + 1.40, 0.064, (37, 43, 46), "paint")
            m.box(0, -d - 0.083, z - 0.078, 0.46, 0.188, 0.091, LIME, "stone")
        clock(m)
        # Recessed bell louvres between solid ashlar piers.
        m.box(0, -2.62, 60.76, 2.01, 0.11, 4.13, (27, 30, 29), "paint")
        for i in range(24):
            h = 60.89 + i * 0.157
            m.box(0, -2.724, h, 1.94, 0.207, 0.058, (66, 67, 60), "paint")
        for sign in [-1, 1]:
            m.box(sign * 1.845, -2.50, 60.22, 1.76, 0.45, 5.32, LIME, "stone")
            m.box(sign * 1.04, -2.786, 60.42, 0.195, 0.232, 4.72, EDGE, "stone")
            m.box(sign * 2.33, -2.72, 60.36, 0.447, 0.238, 4.93, EDGE, "stone")
            for j in range(1, 9):
                m.box(
                    sign * 1.855,
                    -2.742,
                    60.37 + j * 0.543,
                    1.39,
                    0.039,
                    0.021,
                    (156, 151, 136),
                    "plain",
                )
            m.box(sign * 1.484, -3.081, 59.12, 0.321, 0.45, 0.78, LIME, "stone")
            m.box(sign * 1.484, -3.204, 59.64, 0.471, 0.46, 0.23, EDGE, "stone")
        m.box(0, -3.057, 59.86, 3.62, 0.72, 0.34, PATINA, "paint")
        m.box(0, -3.247, 60.15, 3.69, 0.41, 0.091, (74, 115, 107), "paint")
        for i in range(-3, 4):
            m.box(i * 0.495, -3.424, 59.85, 0.033, 0.037, 0.31, (69, 111, 106), "paint")
        m.box(0, -2.68, 60.32, 2.13, 0.49, 0.56, LIME, "stone")
        m.box(0, -2.675, 64.59, 2.22, 0.47, 0.851, EDGE, "stone")
        for i in range(-4, 5):
            m.box(i * 0.692, -2.82, 65.41, 0.19, 0.57, 0.41, BRONZE, "paint")
        m.angles.pop()
    for z, w, h, c in [
        (59.94, 6.28, 0.155, EDGE),
        (60.095, 6.07, 0.27, LIME),
        (60.36, 5.84, 0.155, EDGE),
        (65.29, 5.79, 0.162, EDGE),
        (65.45, 5.99, 0.24, LIME),
        (65.69, 6.28, 0.135, EDGE),
        (65.825, 6.79, 0.205, BRONZE),
        (66.03, 6.87, 0.196, PATINA),
    ]:
        cornice(m, z, w, h, c, "paint" if c in (BRONZE, PATINA) else "stone")
    for side in range(4):
        m.angles.append((math.pi / 2 * side, 0, 0))
        for i, (a, b) in enumerate(pairwise(np.linspace(-3.43, 3.43, 15))):
            m.poly(
                [(a, -3.43, 66.216), (b, -3.43, 66.216), (0, 0, PEAK)],
                np.array(PATINA) + ((i * 7) % 13 - 6),
                "paint",
            )
        m.angles.pop()


def pedestal(m):
    cornice(m, 19.25, 10.86, 7.32, LIME)
    for z, w, h, c in [
        (26.53, 11.19, 0.34, EDGE),
        (26.87, 9.32, 1.01, LIME),
        (27.88, 9.44, 0.23, EDGE),
        (28.11, 8.8, 0.56, LIME),
        (28.67, 8.41, 0.19, EDGE),
        (28.86, 8.15, 0.34, PATINA),
        (29.20, 7.89, 0.19, PATINA),
    ]:
        cornice(m, z, w, h, c, "paint" if c == PATINA else "stone")
    for side in range(4):
        m.angles.append((math.pi / 2 * side, 0, 0))
        for sign in (-1, 1):
            m.box(sign * 4.66, -5.46, 21.11, 0.96, 0.42, 5.52, EDGE, "stone")
            face(m, sign * 3.68, 5.461, 23.44, 0.36, 1.96, DARK)
        m.angles.pop()


def build(m):
    m.angles.append((0.008, *CENTRE))
    podium(m)
    pedestal(m)
    shaft(m)
    m.angles.pop()
    west_wing(m)


def west_wing(m):
    # SeaCity Museum, way/251061517. Local +X is south. Keep the outer
    # perimeter, door backing and all other wings of the retained building.
    for a, b in [
        ((-1219.96, 1398.37), (-1220.02, 1423.70)),
        ((-1220.33, 1356.23), (-1220.36, 1383.31)),
    ]:
        u, v = np.subtract(a, b)
        w = math.hypot(u, v)
        m.angles.append((math.atan2(v, u), *np.mean([a, b], axis=0)))
        for h, d, y, c in [
            (15.91, 0.33, 0.24, LIME),
            (16.31, 0.124, 0.36, EDGE),
            (16.45, 0.49, 0.15, LIME),
            (20.87, 0.145, 0.27, LIME),
            (21.08, 0.13, 0.45, EDGE),
            (21.23, 0.34, 0.23, LIME),
        ]:
            m.box(0, -y / 2, h, w, y + 0.07, d, c, "stone")
        for h in np.arange(14.04, 15.92, 0.36):
            face(m, 0, 0.047, h, w, 0.029, (142, 137, 126))
        for x in np.linspace(-w / 2 + 1.81, w / 2 - 1.81, 8):
            for h, height, width in [(14.29, 1.46, 1.11), (17.02, 3.43, 1.48)]:
                face(m, x, 0.062, h, width, height, DARK, "paint")
                face(
                    m,
                    x,
                    0.075,
                    h + 0.076,
                    width - 0.17,
                    height - 0.17,
                    (54, 68, 74),
                    "paint",
                )
                for sign in [-1, 1]:
                    m.box(
                        x + sign * (width + 0.094) / 2,
                        -0.115,
                        h - 0.028,
                        0.112,
                        0.228,
                        height + 0.129,
                        EDGE,
                        "stone",
                    )
                m.box(x, -0.187, h - 0.121, width + 0.39, 0.416, 0.123, EDGE, "stone")
                m.box(x, -0.113, h + height, width + 0.26, 0.224, 0.162, LIME, "stone")
                for s in [0.32, 0.64] if h < 15 else [0.72]:
                    m.box(
                        x,
                        -0.133,
                        h + height * s,
                        width,
                        0.062,
                        0.048,
                        (166, 173, 162),
                        "paint",
                    )
                for s in [-0.16, 0.16] if h < 15 else [0]:
                    m.box(
                        x + width * s,
                        -0.137,
                        h,
                        0.042,
                        0.067,
                        height,
                        (164, 169, 157),
                        "paint",
                    )
            for k in [-1, 0, 1]:
                face(m, x + 0.118 * k, 0.164, 16.60, 0.052, 0.19, BRONZE)
        m.angles.pop()

    m.angles.append((-math.pi / 2 + 0.0165, -1221.59, 1390.83))
    # The tall arched west portal projects beyond the recessed grille.
    m.box(0, 1.76, 20.9, 14.99, 3.69, 2.05, LIME, "stone")
    m.box(0, 1.95, 22.86, 15.17, 4.38, 0.25, EDGE, "stone")
    m.box(0, 0.72, 13.73, 8.85, 1.79, 12.05, LIME, "stone")
    for h, d, w in [(25.36, 0.117, 9.08), (25.54, 0.28, 9.42), (25.83, 0.21, 9.64)]:
        m.box(0, 0.34, h, w, 3.22, d, EDGE, "stone")
    for i in range(7):
        m.box(
            0,
            -1.94 + 0.198 * i,
            13.71,
            8.56,
            3.75 - 0.396 * i,
            0.26 + i * 0.165,
            LIME,
            "stone",
        )
    for s in [-1, 1]:
        m.box(s * 3.65, -0.41, 14.71, 1.78, 1.27, 10.67, LIME, "stone")
        m.box(s * 3.646, -1.064, 16.74, 0.44, 0.123, 1.65, BRONZE, "paint")
        for j in range(14):
            face(m, s * 3.65, 1.056, 14.94 + j * 0.737, 1.78, 0.016, (156, 149, 137))
        m.box(s * 2.73, -0.611, 14.97, 0.29, 1.025, 6.31, EDGE, "stone")
        m.box(s * 2.73, -0.612, 21.18, 0.46, 1.172, 0.18, LIME, "stone")
        for k in range(7):
            m.box(
                s * 4.07,
                -3.58 + 0.43 * k,
                13.8,
                0.528,
                0.47,
                0.604 + 0.165 * k,
                EDGE,
                "stone",
            )

    def pt(t, r, d):
        return (r * math.cos(t), -d, 21.34 + r * math.sin(t))

    for l, r in pairwise(np.linspace(0, math.pi, 35)):
        m.poly(
            [pt(l, 2.67, 0.208), pt(r, 2.67, 0.208), (0, -0.208, 21.34)], DARK, "paint"
        )
        m.poly(
            [
                pt(l, 2.57, 0.207),
                pt(r, 2.57, 0.207),
                pt(r, 2.57, 1.14),
                pt(l, 2.57, 1.14),
            ],
            LIME,
            "stone",
        )
        m.poly(
            [
                pt(l, 2.57, 1.14),
                pt(l, 2.89, 1.14),
                pt(r, 2.89, 1.14),
                pt(r, 2.57, 1.14),
            ],
            EDGE,
            "stone",
        )
        m.poly(
            [
                pt(l, 2.876, 1.057),
                (*pt(l, 2.876, 1.057)[:2], 25.48),
                (*pt(r, 2.876, 1.057)[:2], 25.48),
                pt(r, 2.876, 1.057),
            ],
            LIME,
            "stone",
        )
    face(m, 0, 0.21, 14.92, 5.29, 6.44, (35, 48, 54), "paint")
    for i in range(-6, 7):
        x = i * 0.384
        m.box(
            x,
            -0.32,
            15.01,
            0.063,
            0.085,
            6.32 + math.sqrt(2.53**2 - x**2),
            BRONZE,
            "paint",
        )
    for h in [17.88, 18.2, 19.72, 21.29, 22.45, 23.14]:
        w = 2 * math.sqrt(2.54**2 - max(0, h - 21.34) ** 2)
        m.box(0, -0.398, h, w, 0.128, 0.097, BRONZE, "paint")
    # Door frames and the projecting keystone centred on the lamp.
    for s in [-1, 1]:
        m.box(s * 1.15, -0.46, 15.0, 0.147, 0.22, 3.28, EDGE, "stone")
        m.box(s * 0.142, -0.61, 16.12, 0.044, 0.067, 0.64, (182, 148, 88), "paint")
        m.box(s * 1.91, -0.48, 15.0, 1.21, 0.32, 1.01, PATINA, "paint")
    m.box(0, -0.52, 18.18, 2.51, 0.31, 0.21, EDGE, "stone")
    m.box(0, -1.183, 23.82, 0.53, 0.407, 0.76, EDGE, "stone")
    for a in np.linspace(0.176, math.pi - 0.176, 15):
        if abs(a - math.pi / 2) > 0.06:
            m.poly(
                [
                    pt(a, 2.58, 1.155),
                    pt(a, 2.87, 1.155),
                    pt(a + 0.009, 2.87, 1.155),
                    pt(a + 0.009, 2.58, 1.155),
                ],
                (144, 134, 122),
                "plain",
            )
    m.box(0, -1.14, 21.93, 0.072, 0.072, 2.22, DARK, "paint")
    m.box(0, -1.14, 20.41, 0.737, 0.739, 1.55, (171, 182, 171), "plain")
    for h in [20.35, 20.67, 21.23, 21.95]:
        m.box(0, -1.14, h, 0.839, 0.841, 0.074, BRONZE, "paint")
    for x in [-0.353, 0, 0.353]:
        m.box(x, -1.522, 20.36, 0.04, 0.063, 1.66, DARK, "paint")
    m.angles.pop()


def drive_grid(data):
    # Only the newly modelled portal steps extend onto the old open ground.
    size = 4120 * 6880
    grid = np.frombuffer(data, dtype="u1", count=size).reshape(4120, 6880).copy()
    zone = grid[409:427, 2029:2037]
    if (zone > 1).any():
        raise ValueError("Check west entrance clearance")
    zone[:] = 1
    return grid.tobytes() + data[size:]


def podium(m):
    """Terraced roof junction beneath the shaft, measured across the west wing."""
    m.box(-3.3, 0, 21.27, 18.18, 23.05, 2.48, LIME, "stone")
    m.box(-3.3, 0, 23.74, 18.36, 23.18, 0.24, EDGE, "stone")
    m.box(-3.3, 0, 23.96, 18.03, 22.86, 0.09, (126, 124, 120), "plain")
    # The H-shaped plan belongs below the taper. Stepped transverse returns
    # occupy the two high strips on the 1 m profile near northings 1386 and 1394.
    for s in (-1, 1):
        m.box(0, s * 4.04, 23.91, 11.41, 2.54, 5.55, LIME, "stone")
        m.box(0, s * 4.04, 29.46, 11.62, 2.71, 0.178, EDGE, "stone")
        m.box(0, s * 4.04, 29.638, 11.24, 2.38, 0.24, (158, 156, 143), "stone")
        m.box(0, s * 7.57, 23.94, 5.13, 4.8, 2.76, LIME, "stone")
        m.box(0, s * 7.57, 26.69, 5.42, 4.99, 0.173, EDGE, "stone")
        m.box(0, s * 7.57, 26.863, 5.18, 4.83, 0.129, (137, 135, 127), "plain")
        for i in (-1, 1):
            m.box(i * 2.568, s * 7.98, 24.56, 0.052, 0.43, 1.36, DARK, "paint")
            m.box(i * 5.72, s * 4.04, 25.56, 0.053, 0.37, 1.78, DARK, "paint")
            m.box(i * 5.739, s * 4.04, 28.12, 0.019, 0.27, 0.59, DARK, "paint")
            m.box(i * 1.38, s * 9.98, 24.55, 0.36, 0.053, 1.36, DARK, "paint")
        # Patinated transition flashing and the short hipped roof on each return.
        m.box(0, s * 3.87, 29.88, 7.62, 0.56, 0.19, PATINA, "paint")
        for t in (-1, 1):
            m.poly(
                [
                    (-2.6, s * 7.57 + t * 2.41, 26.99),
                    (2.6, s * 7.57 + t * 2.41, 26.99),
                    (0.81, s * 7.57, 27.59),
                    (-0.81, s * 7.57, 27.59),
                ][::-t],
                (106, 138, 126),
                "paint",
            )
            m.poly(
                [
                    (t * 2.6, s * 7.57 - 2.41, 26.99),
                    (t * 2.6, s * 7.57 + 2.41, 26.99),
                    (t * 0.81, s * 7.57, 27.59),
                ][::t],
                (112, 144, 129),
                "paint",
            )
    m.box(-15, 0, 21.34, 6.14, 8.24, 2.31, LIME, "stone")
    m.box(-15, 0, 23.61, 6.29, 8.39, 0.22, EDGE, "stone")
    m.box(-15, 0, 23.83, 6.07, 8.14, 0.128, (105, 135, 125), "paint")
