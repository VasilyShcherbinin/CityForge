"""Architectural details over the original ENU Bargate study, way/27050359."""

import itertools
import math

import numpy as np
from precinct_walk import paving

W, DEPTH, H = 16.342, 14.33, 10.694
LEVEL = 5.12
ROT = math.atan2(0.198, 16.34)
A = np.array([math.cos(ROT), math.sin(ROT)])
B = np.array([-A[1], A[0]])
C = np.array([-973.442, 792.086]) + A * W / 2
Z = 10.48
PALE = np.array([197, 182, 154])
LIGHT = (211, 198, 175)
DARK = (52, 51, 45)
GOLD = (176, 135, 72)
LIME = (175, 157, 130)


def oval(m, c, r, col, n=10):
    """Faceted carved detail with tapering end caps."""
    x, y, z = c
    rx, ry, rz = r

    def ring(t):
        return [
            (
                x + math.cos(a) * rx * math.cos(t),
                y + math.sin(a) * ry * math.cos(t),
                z + math.sin(t) * rz,
            )
            for a in np.arange(n) * math.tau / n
        ]

    rows = [ring(t) for t in np.linspace(-1.24, 1.24, 5)]
    for a, b in itertools.pairwise(rows):
        for j in range(n):
            m.poly([a[j - 1], a[j], b[j], b[j - 1]], col, "plain")
    m.poly(rows[0][::-1], col, "plain")
    m.poly(rows[-1], col, "plain")


def line(m, a, b, w, col, role="paint"):
    a, b = np.array(a), np.array(b)
    dx, _, dz = b - a
    n = np.array([dz, 0, -dx]) * w / (2 * math.hypot(dx, dz))
    m.poly([a + n, b + n, b - n, a - n], col, role)


def rubble(m, rng):
    """Weathered small rubble instead of long pale courses. Leave openings clear."""
    z = 0.002
    while z < H - 0.04:
        h = min(rng.uniform(0.137, 0.217), H - z)
        x = -W / 2 + 0.8
        while x < W / 2 - 0.85:
            w = min(rng.uniform(0.19, 0.49), W / 2 - 0.8 - x)
            u = abs(x + 0.5 * w)
            if z < LEVEL:
                skip = False
                for pos, width, apex in [
                    (0, 3.6, 4.6),
                    (0.247 * W, 1.83, 3.77),
                    (0.382 * W, 1.18, 2.47),
                ]:
                    if z < apex + 0.22:
                        t = max(0.0, 1 - math.sqrt((apex + 0.22 - z) / (0.57 * width)))
                        if abs(u - pos) < width / 2 * (1 - t * t) + w / 2 + 0.18:
                            skip = True
            else:
                skip = (
                    (u < 0.61 + w / 2 and z < 7.78)
                    or (
                        z < 8.6
                        and min(abs(u - 0.095 * W), abs(u - 0.28 * W)) < 0.837 + w / 2
                    )
                    or (u < 0.47 + w / 2 and z > 9.8)
                )
            if not skip and w > 0.12:
                f = rng.uniform(-0.053, -0.026)
                col = rng.choice(
                    [
                        [170, 151, 130],
                        [143, 130, 111],
                        [175, 158, 133],
                        [185, 176, 150],
                        [151, 139, 128],
                    ]
                ) * rng.uniform(0.89, 1.08)
                skin = [
                    (x + 0.018, f, z + 0.012),
                    (x + w - 0.018, f, z + 0.018),
                    (x + w - 0.022, f, z + h - 0.022),
                    (x + 0.027, f, z + h - 0.011),
                ]
                outer = [
                    (x + 0.004, -0.006, z + 0.002),
                    (x + w - 0.005, -0.006, z + 0.003),
                    (x + w - 0.004, -0.006, z + h - 0.004),
                    (x + 0.005, -0.006, z + h - 0.002),
                ]
                m.poly(skin, col, "stone")
                for i in range(4):
                    m.poly(
                        [skin[i - 1], outer[i - 1], outer[i], skin[i]],
                        col * 0.88,
                        "stone",
                    )
            x += w
        z += h


def portal(m, rng, u, width, h, north=False):
    """Stepped pointed intrados overlays the gatehouse's rounder boolean arch."""
    # Retain straight clearance at the springing and use a pointed upper lining.
    v = DEPTH if north else 0.0
    sign = 1 if north else -1
    thick = 0.413 if u == 0 else 0.21

    def point(side, t, d, raise_by):
        return (
            u + side * (width / 2 + thick * raise_by) * (1 - t * t),
            v + sign * d,
            h + 1.08 * thick * raise_by - 0.57 * width * (1 - t) ** 1.24,
        )

    for side in [-1, 1]:
        for i in range(14):
            a, b = i / 14, (i + 1) / 14
            for lo, hi, d in [
                (0, 0.2, 0.267),
                (0.2, 0.45, 0.214),
                (0.45, 0.86, 0.273),
                (0.86, 1.08, 0.244),
            ]:
                color = PALE * rng.uniform(0.85, 1.06) * (0.64 if lo == 0.2 else 1)
                m.poly(
                    [
                        point(side, a, d, lo),
                        point(side, a, d, hi),
                        point(side, b, d, hi),
                        point(side, b, d, lo),
                    ],
                    color,
                    "stone",
                )
                m.poly(
                    [
                        point(side, a, d, lo),
                        point(side, b, d, lo),
                        point(side, b, 0.12, lo),
                        point(side, a, 0.12, lo),
                    ],
                    LIME,
                    "plain",
                )
                if lo == 0.45:
                    m.poly(
                        [
                            point(side, a, 0.18, hi),
                            point(side, b, 0.18, hi),
                            point(side, b, d, hi),
                            point(side, a, d, hi),
                        ],
                        LIME,
                        "plain",
                    )
            m.poly(
                [
                    point(side, a, 0.12, 0),
                    point(side, b, 0.12, 0),
                    point(side, b, -0.18, 0),
                    point(side, a, -0.18, 0),
                ],
                LIME,
                "stone",
            )
        # Below the southern sill there is a fall to the retained terrain.
        for j in range(10):
            z = -0.36 + j * (h - 0.57 * width + 0.36) / 10
            top = -0.36 + (j + 1) * (h - 0.57 * width + 0.36) / 10
            m.box(
                u + side * (width + thick) / 2,
                v + sign * 0.118,
                z,
                thick,
                0.24,
                top - z - 0.004,
                PALE * rng.uniform(0.86, 1.03),
                "stone",
            )
    if u != 0:
        return
    if north:
        return
    for j in range(22):
        y0 = 0.18 + (DEPTH - 0.36) * j / 22
        y1 = 0.18 + (DEPTH - 0.36) * (j + 1) / 22
        for side in (-1, 1):
            for i in range(14):
                a, b = i / 14, (i + 1) / 14
                m.poly(
                    [
                        point(side, a, -y0, 0),
                        point(side, b, -y0, 0),
                        point(side, b, -y1, 0),
                        point(side, a, -y1, 0),
                    ],
                    PALE * rng.uniform(0.52, 0.84),
                    "stone",
                )
            for k in range(12):
                z = -0.365 + k * 2.912 / 12
                m.box(
                    side * 1.821,
                    (y0 + y1) / 2,
                    z,
                    0.064,
                    (y1 - y0) - 0.01,
                    0.237,
                    PALE * rng.uniform(0.54, 0.83),
                    "stone",
                )
    for y in (0.32, 4.82, 9.51, 14.01):
        for side in (-1, 1):
            for i in range(14):
                a, b = i / 14, (i + 1) / 14
                for d in (y - 0.106, y + 0.106):
                    m.poly(
                        [
                            point(side, a, -d, 0),
                            point(side, b, -d, 0),
                            point(side, b, -d, -0.29),
                            point(side, a, -d, -0.29),
                        ],
                        LIME,
                        "stone",
                    )
                m.poly(
                    [
                        point(side, a, -y + 0.106, -0.29),
                        point(side, b, -y + 0.106, -0.29),
                        point(side, b, -y - 0.106, -0.29),
                        point(side, a, -y - 0.106, -0.29),
                    ],
                    LIME,
                    "stone",
                )
            m.box(side * 1.741, y, -0.32, 0.137, 0.22, 2.868, LIME, "stone")
            m.box(side * 1.754, y, 2.40, 0.251, 0.26, 0.17, PALE, "stone")


def carving(m):
    # Niche on the south elevation. The old simple figure remains inside
    # this light stone relief. Small folds and shadows break up the outline.
    pale = (193, 173, 142)
    for s in [-1, 1]:
        x = s * 0.145
        oval(m, (x, -0.389, LEVEL + 0.53), (0.093, 0.132, 0.409), pale)
        oval(m, (x, -0.414, LEVEL + 0.16), (0.099, 0.171, 0.079), pale)
    oval(m, (0, -0.375, LEVEL + 1.305), (0.257, 0.175, 0.349), LIGHT)
    oval(m, (0, -0.384, LEVEL + 1.735), (0.158, 0.171, 0.191), pale)
    for i in range(11):
        t = i * 0.49
        oval(
            m,
            (0.14 * math.cos(t), -0.389 + 0.148 * math.sin(t), LEVEL + 1.845),
            (0.052, 0.054, 0.063),
            pale,
            7,
        )
    oval(m, (0, -0.548, LEVEL + 1.723), (0.025, 0.034, 0.043), LIGHT, 7)
    for i in range(15):
        t = (i - 7) / 7
        a = np.array([0.19 * t, -0.527, LEVEL + 1.151])
        b = np.array([0.333 * t, -0.51, LEVEL + 0.666 + 0.042 * t * t])
        line(m, a, b, 0.034, pale if i % 2 else LIGHT, "plain")
    for s in (-1, 1):
        arm = (0.343 * s, -0.46, LEVEL + 1.21)
        line(m, (s * 0.191, -0.455, LEVEL + 1.519), arm, 0.123, pale, "plain")
        line(
            m,
            arm,
            (
                s * (0.19 if s == 1 else 0.369),
                -0.535,
                LEVEL + (0.992 if s == 1 else 0.827),
            ),
            0.093,
            pale,
            "plain",
        )
        oval(m, (s * 0.222, -0.401, LEVEL + 1.474), (0.111, 0.104, 0.119), pale)
        for i in range(8):
            x = s * (0.012 + i * 0.024)
            oval(m, (x, -0.542, LEVEL + 1.116), (0.023, 0.022, 0.029), LIME, 6)
    m.box(0, -0.284, LEVEL + 0.04, 0.91, 0.64, 0.097, pale, "stone")
    # Sundial with a projecting gnomon and radial marks.
    for a in np.linspace(-1.24, 1.24, 13):
        x = 0.4 * math.sin(a)
        z = H - 0.001 - 0.714 * math.cos(a)
        line(m, (x * 0.908, -0.152, z + 0.04), (x, -0.152, z), 0.013, DARK)
    m.poly(
        [(0, -0.164, H + 0.04), (0, -0.43, H - 0.32), (0, -0.164, H - 0.49)],
        DARK,
        "paint",
    )


def gallery(m):
    for u in (-0.28, -0.095, 0.095, 0.28):
        for s in (-1, 1):
            x = u * W + s * 0.321
            z = LEVEL + 0.16
            # Dark inset and clipped diagonal lead strips between mullions.
            m.box(x, -0.17, z, 0.487, 0.019, 1.825, (62, 82, 84), "plain")
            for side in (-1, 1):
                for lift in np.arange(-0.28, 2.27, 0.225):
                    a = max(-0.24, -lift / 1.42)
                    b = min(0.24, (1.815 - lift) / 1.42)
                    if a + 0.01 < b:
                        line(
                            m,
                            (x + a * side, -0.186, z + lift + 1.42 * a),
                            (x + b * side, -0.186, z + lift + 1.42 * b),
                            0.009,
                            (126, 124, 111),
                        )
            # Small corbel beneath each outside hood moulding.
            oval(
                m,
                (u * W + s * 0.849, -0.156, LEVEL + 2.09),
                (0.084, 0.113, 0.107),
                LIME,
                8,
            )
        for j in range(3):
            t = math.tau * j / 3
            oval(
                m,
                (
                    u * W + 0.116 * math.sin(t),
                    -0.242,
                    LEVEL + 2.558 + 0.112 * math.cos(t),
                ),
                (0.101, 0.055, 0.114),
                (43, 49, 46),
                8,
            )
    # Slender iron guards in each opening between south merlons.
    pitch = W / 6.75
    for j in range(-3, 3):
        x = (j + 0.5) * pitch
        m.box(x, 0.125, H + 0.461, pitch * 0.287, 0.039, 0.031, DARK, "paint")
        for dx in [-0.19, 0, 0.19]:
            m.box(x + dx, 0.125, H, 0.019, 0.024, 0.477, DARK, "paint")
    for s in (-1, 1):
        for u in (0.247 * W, 0.382 * W):
            z = 2.84 if u < 5 else 1.856
            for i in range(-3, 4):
                x = s * u + i * 0.124
                h = (3 - abs(i)) * 0.085 + 0.037
                m.box(x, 0.182, z - 0.15, 0.02, 0.02, h + 0.21, DARK, "paint")
                m.box(x, 0.183, z + h, 0.137, 0.021, 0.024, DARK, "paint")


def lions(m):
    # Restored golden heraldic supporters and their upright standards.
    for sign in (-1, 1):
        x = sign * (0.27 * W - 0.39)
        y = DEPTH + 0.57
        m.box(x, DEPTH + 0.58, 1.342, 1.08, 1.15, 0.208, (138, 130, 110), "stone")
        m.box(x, DEPTH + 0.58, 1.793, 1.124, 1.19, 0.151, PALE, "stone")
        m.box(x, DEPTH + 0.58, 1.947, 1, 0.95, 0.063, LIME, "stone")

        def lion(a, b, c, w, d, h, tone=GOLD, x=x, y=y, sign=sign):
            oval(m, (x + sign * a, y + b, c), (w, d, h), tone)

        lion(0, 0, 2.38, 0.375, 0.378, 0.506)
        lion(0, 0.038, 2.872, 0.277, 0.298, 0.573, (191, 151, 79))
        lion(0.041, 0.031, 3.437, 0.256, 0.287, 0.307)
        for s in (-1, 1):
            lion(s * 0.24, 0.143, 2.217, 0.192, 0.234, 0.25)
            lion(s * 0.23, 0.339, 2.09, 0.122, 0.19, 0.106)
            lion(s * 0.167, 0.31, 2.49, 0.09, 0.123, 0.39)
            lion(s * 0.17, 0.37, 2.952, 0.098, 0.133, 0.142)
            lion(s * 0.091, 0.274, 3.505, 0.035, 0.039, 0.042, DARK)
            lion(s * 0.18, -0.02, 3.657, 0.069, 0.082, 0.111)
        lion(0, 0.29, 3.37, 0.163, 0.122, 0.098, (201, 158, 85))
        lion(0, 0.39, 3.411, 0.065, 0.051, 0.042, DARK)
        lion(0, 0.303, 3.259, 0.119, 0.08, 0.046, (149, 42, 31))
        for j in range(14):
            t = j * math.tau / 14
            lion(
                0.233 * math.cos(t),
                -0.028 + 0.206 * math.sin(t),
                3.24 + 0.04 * math.sin(3 * t),
                0.073,
                0.082,
                0.213,
                (161, 113, 55),
            )
        staff = x - sign * 0.188
        m.box(staff, y + 0.44, 2.029, 0.038, 0.038, 2.59, (88, 76, 49), "paint")
        oval(m, (staff, y + 0.44, 4.653), (0.042, 0.041, 0.082), GOLD, 8)
        for i in range(6):
            m.box(
                staff,
                y + 0.44,
                3.96 + i * 0.09,
                0.046,
                0.046,
                0.078,
                (165, 45, 30) if i % 2 else LIGHT,
                "paint",
            )
        # Projecting stone pedestal with recessed metal tablet.
        m.box(x, DEPTH + 0.967, 0.746, 0.51, 0.048, 0.354, (128, 125, 109), "paint")
        for i in range(5):
            m.box(
                x,
                DEPTH + 0.994,
                0.797 + i * 0.045,
                0.364 if i != 4 else 0.29,
                0.009,
                0.01,
                (83, 80, 68),
                "paint",
            )
    # Weathered heraldic panel field and notched dressings.
    for i in range(-2, 3):
        x = i * 0.744
        for j in range(3):
            m.box(
                x - 0.143 + j * 0.143,
                DEPTH + 0.409,
                5.555,
                0.058,
                0.019,
                0.193,
                (159 + j * 9, 127 + j * 7, 83),
                "paint",
            )
    for s in (-1, 1):
        for x in (2.53, 4.022):
            m.box(
                s * x,
                DEPTH + 0.612 if x < 3 else DEPTH + 0.402,
                5.22,
                0.689,
                0.073,
                0.72,
                (98, 95, 81),
                "plain",
            )
            oval(
                m,
                (s * x, DEPTH + 0.671 if x < 3 else DEPTH + 0.469, 5.582),
                (0.198, 0.071, 0.227),
                LIME,
                8,
            )
    # Empty flagstaff. Flag state varies with the day.
    m.box(0, DEPTH - 0.67, H, 0.059, 0.059, 4.94, DARK, "paint")


def paving_band(m, rng):
    # Two dark borders flank flags running through the opening.
    def point(x, y, lift=0.014):
        e, n = C + x * A + y * B
        return x, y, paving(e, n) + lift - Z

    for j in range(-20, 45):
        a = j * 0.45
        b = a + 0.447
        for k in range(-3, 3):
            x = k * 0.476
            tone = rng.uniform(0.85, 1.06) * np.array([151, 143, 128])
            m.poly(
                [point(x, a), point(x + 0.473, a), point(x + 0.473, b), point(x, b)],
                tone,
                "plain",
            )
        for sign in (-1, 1):
            x = 1.43 * sign
            m.poly(
                [
                    point(x, a),
                    point(x + 0.142 * sign, a),
                    point(x + 0.142 * sign, b),
                    point(x, b),
                ],
                (81, 79, 73),
                "plain",
            )
    # Narrow side strips below the existing base, preserving all five voids.
    for a, b in [
        (-8.17, -6.83),
        (-5.66, -4.94),
        (-3.12, -1.8),
        (1.8, 3.12),
        (4.94, 5.66),
        (6.83, 8.17),
    ]:
        m.box((a + b) / 2, 0.214, -0.32, b - a, 0.48, 0.321, LIME, "stone")


def build(m):
    rng = np.random.default_rng(27050359)
    local = type(m)()
    rubble(local, rng)
    for s in (-1, 1):
        portal(local, rng, s * W * 0.382, 1.18, 2.47)
        portal(local, rng, s * W * 0.247, 1.83, 3.77)
    portal(local, rng, 0, 3.6, 4.6)
    portal(local, rng, 0, 3.6, 4.6, True)
    gallery(local)
    carving(local)
    lions(local)
    paving_band(local, rng)
    rotation = np.array([[*A, 0], [*B, 0], [0, 0, 1]])
    for role, parts in local.parts.items():
        xyz, rgb = zip(*parts, strict=True)
        m.parts[role].extend(
            zip(np.asarray(xyz) @ rotation + [*C, Z], rgb, strict=True)
        )
