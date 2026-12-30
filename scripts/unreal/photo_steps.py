"""Four-storey marina houses, public side only. Coordinates in ENU metres ODN."""

from math import cos, pi, sin

import numpy as np
from fronts_cut import selection
from marina_homes import BRASS, DARK, IVORY, WHITE, orient, strip
from union_castle import Geometry

CAST = (206, 193, 165)
TREAD = (190, 170, 140)
IRON = (48, 52, 51)
PALE = (202, 210, 203)
SLATE = (68, 62, 58)


def arch(m, x, z, r, depth, shade, full=False):
    n = 32 if full else 16

    def point(i, radius, d):
        t = i * pi / 16
        return (x + radius * cos(t), -d, z + radius * sin(t))

    for i in range(n):
        m.poly(
            [(x, -depth, z), point(i, r, depth), point(i + 1, r, depth)], shade, "glass"
        )
        m.poly(
            [
                point(i, r, depth + 0.03),
                point(i, r + 0.105, depth + 0.03),
                point(i + 1, r + 0.105, depth + 0.03),
                point(i + 1, r, depth + 0.03),
            ],
            CAST,
            "stone",
        )
        m.poly(
            [
                point(i, r + 0.105, depth - 0.05),
                point(i, r + 0.105, depth + 0.03),
                point(i + 1, r + 0.105, depth + 0.03),
                point(i + 1, r + 0.105, depth - 0.05),
            ],
            CAST,
            "stone",
        )


def light(m, x, z, w, h, face, arched=False, ribbon=False):
    d = face + 0.032
    glass = (95, 126, 144)
    strip(m, x, z, w + 0.108, h + 0.05, d, DARK)
    strip(m, x, z + 0.036, w - 0.052, h - 0.079, d + 0.01, glass, "glass")
    # Occasional half-drawn blinds. Per-address seed gives stable variations.
    if m.rng.random() < 0.38:
        length = m.rng.uniform(0.14, 0.65) * h
        strip(
            m,
            x,
            z + h - length,
            w - 0.073,
            length - 0.03,
            d + 0.015,
            (161, 159, 146),
            "plain",
        )
    for offset in [-0.5, 0, 0.5]:
        m.box(x + offset * w, -d - 0.043, z, 0.056, 0.095, h + 0.016, WHITE, "paint")
    for offset in [0, h] if ribbon else [0, 0.61 * h, h]:
        m.box(x, -d - 0.04, z + offset - 0.02, w + 0.05, 0.087, 0.046, IVORY, "paint")
    m.box(x, -face - 0.09, z - 0.103, w + 0.244, 0.199, 0.098, CAST, "stone")
    if arched:
        arch(m, x, z + h, w / 2, d + 0.02, glass)
        m.box(x, -d - 0.057, z + h, 0.051, 0.052, w / 2, WHITE, "paint")
        for sign in [-1, 1]:
            m.box(
                x + sign * (w / 2 + 0.072),
                -d - 0.015,
                z,
                0.108,
                0.115,
                h,
                CAST,
                "stone",
            )


def stair(m, x, base, h, side, brick, role, planted):
    # Stair measured from landing toward street. Parallel frontages have
    # alternating outside stringers and a planted cheek to the paired side.
    step = h / 14
    tread = 0.25
    for j in range(14):
        z = base + h - step * j
        y = -0.72 - (j + 0.5) * tread
        m.box(x, y, base - 0.21, 1.45, tread, z - base + 0.16, brick, role)
        m.box(x, y - 0.012, z - 0.055, 1.52, 0.269, 0.055, TREAD, "stone")
        if j % 3 == 0 or j == 13:
            for s in (-1, 1):
                m.box(x + s * 0.727, y, z - 0.035, 0.036, 0.035, 0.934, IRON, "metal")
        if planted:
            # Small boxed beds stepping with the stair on its inside edge.
            cx = x + side * 0.953
            m.box(cx, y, base - 0.18, 0.362, tread, z - base + 0.45, brick, role)
            m.box(cx, y, z + 0.27, 0.387, tread, 0.048, TREAD, "stone")
            for i in range(4):
                dx, dy = m.rng.uniform(-0.113, 0.113, 2)
                top = z + m.rng.uniform(0.44, 0.71)
                m.poly(
                    [
                        (cx + dx - 0.088, y + dy, z + 0.31),
                        (cx + dx + 0.093, y + dy, z + 0.31),
                        (cx + dx + 0.148, y + dy + 0.13, top - 0.04),
                        (cx + dx - 0.032, y + dy + 0.06, top),
                    ],
                    (75 + 6 * i, 98 + 4 * i, 49),
                    "plain",
                )
    m.box(x, -0.386, base - 0.18, 1.47, 0.755, h + 0.13, brick, role)
    m.box(x, -0.389, base + h - 0.054, 1.492, 0.742, 0.054, TREAD, "stone")
    for s in (-1, 1):
        cx = x + s * 0.727
        for j in range(2):
            z = base + h + 0.87 - 0.359 * j
            m.box(cx, -0.518, z, 0.044, 0.629, 0.043, IRON, "metal")
            # Square rail with a continuous sloping profile.
            for k in range(4):

                def pt(i, end, cx=cx, z=z):
                    return (
                        cx + (-0.023 if i % 4 < 2 else 0.023),
                        -0.816 - end * 3.325,
                        z - end * 13 * step + (0.044 if i % 4 in [1, 2] else 0),
                    )

                m.poly([pt(k, 0), pt(k + 1, 0), pt(k + 1, 1), pt(k, 1)], IRON, "metal")


def entrance(m, x, z, gable, tint):
    strip(m, x, z, 1.134, 2.08, 0.055, IVORY)
    strip(m, x, z + 0.035, 0.982, 2.011, 0.068, tint)
    if gable:
        arch(m, x, z + 2.068, 0.524, 0.09, (68, 85, 86))
        m.box(x, -0.162, z + 2.032, 1.148, 0.115, 0.062, CAST, "stone")
    else:
        m.box(x, -0.147, z + 2.082, 1.233, 0.144, 0.104, CAST, "stone")
        strip(m, x, z + 1.737, 0.87, 0.252, 0.083, (87, 109, 115), "glass")
    for s in [-1, 1]:
        m.box(x + s * 0.567, -0.114, z, 0.103, 0.147, 2.084, CAST, "stone")
        for height in [0.17, 0.932]:
            strip(m, x + s * 0.215, z + height, 0.321, 0.605, 0.084, (52, 38, 35))
            strip(m, x + s * 0.215, z + height + 0.027, 0.273, 0.55, 0.094, tint)
    m.box(x, -0.12, z + 0.852, 0.269, 0.061, 0.061, BRASS, "metal")
    m.box(x + 0.36, -0.145, z + 1.038, 0.079, 0.075, 0.083, BRASS, "metal")
    m.box(x - 0.752, -0.136, z + 1.65, 0.129, 0.169, 0.236, IRON, "metal")
    strip(m, x - 0.752, z + 1.682, 0.103, 0.144, 0.224, (218, 204, 180))


def build():
    out = {}
    for ident, (a, b, n, w, top, num, street) in selection()[0].items():
        m = Geometry()
        m.rng = np.random.default_rng(int(ident.split("/")[1]))
        orient(m, a, b)
        red = street == "Alcantara Crescent"
        # Six-house rows, read from the street. North and south groups
        # are numbered in opposite directions on the two closes.
        pos = (num - (69 if num >= 69 else 1)) % 6
        if not red:
            pos = 5 - pos
        gable = pos in {1, 4}
        side = -1 if pos % 2 == 0 else 1
        brick, role = ((173, 84, 62), "brick") if red else ((190, 161, 119), "buff")
        z = a[2]
        step = (top - z) / 4
        cx = w / 2
        door = cx + side * (cx - 1.16)
        garage = cx - side * (cx - 1.43)
        m.box(cx, -0.018, z - 0.06, w - 0.006, 0.049, top - z + 0.059, brick, role)
        strip(m, garage, z, 2.53, step * 0.89, 0.052, DARK)
        strip(m, garage, z + 0.025, 2.38, step * 0.865, 0.06, PALE)
        for j in range(1, 24):
            strip(
                m,
                garage + (j - 12) * 0.097,
                z + 0.044,
                0.009,
                step * 0.841,
                0.065,
                (157, 164, 157),
            )
        m.box(garage, -0.093, z + 0.99, 0.178, 0.055, 0.061, DARK, "metal")
        m.box(garage, -0.108, z + step * 0.89, 2.677, 0.171, 0.107, brick, role)
        stair(m, door, z, step, side, brick, role, gable)
        tint = (112, 47, 44) if gable else (69, 56, 55) if num % 4 else (39, 54, 76)
        entrance(m, door, z + step, gable, tint)
        light(m, garage, z + step + 0.995, 1.146, 0.901, 0.05)
        for x in (w * 0.254, w * 0.746):
            light(m, x, z + 2 * step + 0.49, 1.13, 1.539, 0.052)
        rail = top - 2.03
        m.box(cx, -0.088, rail - 0.09, w - 0.02, 0.135, 0.089, CAST, "stone")
        if gable:
            # Short ridge over the street bay dies into the original pitched roof.
            for y, rev in [(-0.192, False), (0.22, True)]:
                points = [
                    (0, y, top - 0.038),
                    (w, y, top - 0.038),
                    (cx, y, top + 1.406),
                ]
                m.poly(points[::-1] if rev else points, brick, role)
            m.box(cx, -0.088, rail, w - 0.006, 0.198, top - rail, brick, role)
            for edge in (0, w):
                m.poly(
                    [
                        (edge, -0.201, top - 0.038),
                        (cx, -0.201, top + 1.406),
                        (cx, 0.22, top + 1.406),
                        (edge, 0.22, top - 0.038),
                    ],
                    SLATE,
                    "slate",
                )
                for d in [-0.23, -0.177]:
                    m.poly(
                        [
                            (edge, d, top - 0.063),
                            (cx, d, top + 1.39),
                            (cx, d, top + 1.485),
                            (edge, d, top + 0.032),
                        ],
                        SLATE,
                        "slate",
                    )
            for x in (w * 0.266, w * 0.734):
                light(m, x, rail + 0.223, 1.113, top - rail - 0.272, 0.205, True)
            arch(m, cx, top + 0.617, 0.351, 0.245, (99, 118, 126), True)
        else:
            for x in (w * 0.261, w * 0.739):
                light(m, x, top - 1.295, 0.454 * w, 1.072, 0.063, ribbon=True)
            m.box(cx, -0.119, top - 0.167, w, 0.272, 0.15, SLATE, "metal")
        m.box(0.056, -0.121, z, 0.059, 0.068, top - z - 0.156, DARK, "metal")
        out[ident] = m
    return out
