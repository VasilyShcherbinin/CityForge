"""Non-standard buildings from the suspect review. Southampton ENU and ODN metres."""

import math
from itertools import pairwise

import numpy as np
from union_castle import Geometry

IRON = (47, 47, 44)
PALE = (194, 187, 163)
STONE = (152, 145, 128)
SILVER = (174, 183, 186)
DARK = (41, 42, 38)


class Site(Geometry):
    def __init__(self, x, y, z, yaw=0):
        super().__init__()
        self.angles.append((yaw, x, y))
        self.z = z

    def poly(self, points, color, role="plain"):
        super().poly([(x, y, z + self.z) for x, y, z in points], color, role)

    def box(self, x, y, z, w, d, h, color, role="plain"):
        super().box(x, y, z, w, d, h, color, role)

    def pole(self, x, y, r, z, top, color, n=12):
        self.lathe(x, y, [(r, z), (r, top), (0.01, top)], color, n)

    def ring(self, x, y, z, inside, r, color, n=40):
        for a, b in pairwise(np.linspace(0, math.tau, n + 1)):
            self.poly(
                [
                    (x + radius * math.cos(t), y, z + radius * math.sin(t))
                    for t, radius in [(a, inside), (a, r), (b, r), (b, inside)]
                ],
                color,
                "paint",
            )


def cross_house():
    # Historic England 1339995. Four open bays formed by intersecting rubble walls.
    m = Site(159.13, 467.83, 2.91, 0.28)
    b = m.box
    m.lathe(0, 0, [(2.19, -0.47), (2.19, 0.05), (0.01, 0.05)], STONE, 48)
    for i in range(4):
        m.angles.append((math.pi * i / 2, 0, 0))
        b(1, 0, 0.01, 2, 0.39, 1.59, STONE, "stone")
        for j in range(7):
            b(1.91, 0, 0.05 + j * 0.218, 0.30, 0.46, 0.208, PALE, "ashlar")
        b(1, 0, 1.58, 2.08, 0.46, 0.11, PALE, "stone")
        b(1, 0, 1.69, 2, 0.27, 0.65, STONE, "stone")
        b(1.12, 0.425, 0.436, 1.54, 0.47, 0.105, (132, 114, 92), "paint")
        for x in (0.49, 1.74):
            b(x, 0.40, 0.05, 0.17, 0.31, 0.386, STONE, "stone")
        m.pole(1.79, 0, 0.084, 1.69, 2.36, IRON)
        m.angles.pop()
    m.lathe(0, 0, [(2.27, 2.25), (2.30, 2.38)], IRON, 48)
    for i in range(12):

        def profile(t):
            return 2.31 - 1.94 * t, 2.37 + 1.7 * t + 0.32 * t * (1 - t)

        r, z = profile(i / 12)
        r2, z2 = profile((i + 1) / 12)
        for a, f in pairwise(np.linspace(0, math.tau, 49)):
            m.poly(
                [
                    (radius * math.cos(t), radius * math.sin(t), h)
                    for t, radius, h in [
                        (a, r, z),
                        (f, r, z),
                        (f, r2 - 0.026, z2 + 0.029),
                        (a, r2 - 0.026, z2 + 0.029),
                    ]
                ],
                np.array([135, 76, 49]) * m.rng.uniform(0.87, 1.11),
                "clay",
            )
    m.lathe(0, 0, [(0.395, 4.04), (0.32, 4.16), (0.08, 4.26), (0.027, 4.54)], IRON, 24)
    return m


def walkway():
    # Harbour Parade. The box truss has a 30 m span and a short western cantilever.
    m = Site(-1237.53, 780.79, 3.62, math.atan2(-2.64, 42.85))
    b = m.box
    for x in (-10.9, 19.1):
        for y in (-1.38, 1.38):
            b(x, y, -0.55, 0.46, 0.46, 8.04, IRON, "paint")
            b(x, y, 7.48, 0.59, 0.56, 0.33, IRON, "paint")
        b(x, 0, 7.79, 0.61, 3.9, 0.26, IRON, "paint")
    b(0, 0, 8, 43, 4.01, 0.22, (121, 127, 126), "paint")
    b(0, 0, 11.86, 43, 4, 0.18, (210, 215, 217), "paint")
    for side in (-1, 1):
        y = side * 1.989
        for z in (8.01, 11.81):
            b(0, y, z, 43, 0.175, 0.23, SILVER, "paint")
        for i in range(28):
            x = -21.5 + (i + 0.5) * 43 / 28
            b(
                x,
                y,
                8.22,
                43 / 28 - 0.012,
                0.048,
                3.60,
                np.array([94, 127, 138]) * m.rng.uniform(0.94, 1.07),
                "glass",
            )
            b(x - 21.5 / 28, y, 8.22, 0.028, 0.069, 3.60, (49, 62, 69), "paint")
            for z in (8.42, 9.94, 11.61):
                b(x - 0.695, y + side * 0.045, z, 0.065, 0.061, 0.065, SILVER, "paint")
        for x in np.linspace(-20, 20, 21):
            for sign in (-1, 1):
                # Sidewall diagonal stiffeners outside the opaque proxy for glass.
                v = y + side * (0.054 if sign == 1 else 0.089)
                m.poly(
                    [
                        (x - sign * 1.38 + dx, v, 8.22)
                        if low
                        else (x + sign * 1.38 + dx, v, 11.82)
                        for low, dx in [
                            (True, -0.073),
                            (True, 0.073),
                            (False, 0.073),
                            (False, -0.073),
                        ]
                    ],
                    (147, 159, 163) if sign == 1 else (121, 138, 145),
                    "paint",
                )
    return m


def arch(m, x, z, w, h, face):
    """Pointed opening with a pair of stone bands and a dark recess."""
    m.box(x, face, z, w, 0.068, h - w * 0.79, DARK)
    for side in (-1, 1):
        m.box(
            x + side * (w / 2 + 0.049),
            face - 0.027,
            z,
            0.103,
            0.158,
            h - w * 0.79,
            PALE,
            "ashlar",
        )
        for a, b in pairwise(np.linspace(0, 1, 10)):

            def p(t, d, side=side):
                return (
                    x + side * ((1 - t**1.96) * w * 0.5 + d * (1 - t)),
                    face - 0.091,
                    z + h - w * 0.79 * (1 - t) + d * t,
                )

            m.poly([p(a, 0), p(b, 0), p(b, 0.124), p(a, 0.124)], PALE, "ashlar")
            m.poly([(x, face - 0.056, z + h - w * 0.79), p(a, 0), p(b, 0)], DARK)


def holyrood():
    m = Site(-919.8076, 458.8605, 6.9, 0.037)
    b = m.box
    b(0, 0, -0.67, 5.123, 5.634, 21.09, STONE, "stone")
    for i in range(4):
        m.angles.append((i * math.pi / 2, 0, 0))
        w, y = (5.123, -2.817) if i % 2 == 0 else (5.634, -2.5615)
        m.angles.append((0, 0, y))
        for z in (3.22, 9.6, 15.29, 20.29):
            b(0, 0, z, w + 0.204, 0.31, 0.157, PALE, "ashlar")
        for side in (-1, 1):
            for z, top, d in [
                (-0.39, 3.3, 0.65),
                (3.3, 9.61, 0.52),
                (9.61, 15.29, 0.38),
                (15.29, 19.96, 0.21),
            ]:
                x = side * (w / 2 - 0.33)
                b(x, -d / 2, z, 0.601, d + 0.095, top - z, STONE, "ashlar")
                b(x, -d / 2, top - 0.13, 0.68, d + 0.14, 0.149, PALE, "stone")
        for x in np.linspace(-w / 2 + 0.15, w / 2 - 0.15, 14):
            b(x, -0.125, 20.012, 0.172, 0.28, 0.236, PALE, "ashlar")
        # Paired louvres and roundel under the Gothic belfry arch.
        arch(m, 0, 15.63, 1.68, 3.965, -0.06)
        for x in (-0.394, 0.394):
            for z in np.arange(15.81, 18.36, 0.189):
                b(x, -0.152, z, 0.697, 0.041, 0.049, (82, 78, 62), "paint")
        b(0, -0.153, 15.65, 0.111, 0.13, 2.86, PALE, "ashlar")
        m.ring(0, -0.168, 18.77, 0.212, 0.314, PALE)
        if i in (0, 3):
            # High Street and Bernard Street clock faces.
            m.ring(0, -0.059, 13.612, 0.005, 0.823, (221, 218, 200))
            m.ring(0, -0.093, 13.612, 0.81, 0.921, (91, 77, 55))
            for t in np.arange(0, math.tau, math.tau / 12):
                b(
                    0.695 * math.sin(t),
                    -0.109,
                    13.612 + 0.695 * math.cos(t) - 0.06,
                    0.055,
                    0.051,
                    0.122,
                    IRON,
                    "paint",
                )
            for t, r in [(2.11, 0.43), (0.81, 0.626)]:
                m.poly(
                    [
                        (
                            length * math.sin(t) + a * math.cos(t),
                            -0.141,
                            13.612 + length * math.cos(t) - a * math.sin(t),
                        )
                        for length, a in [
                            (0, -0.04),
                            (r, -0.025),
                            (r, 0.025),
                            (0, 0.04),
                        ]
                    ],
                    IRON,
                    "paint",
                )
        if i == 3:
            arch(m, 0, 0.07, 1.03, 2.5, -0.075)
            b(0, -0.1, 10.21, 1.845, 0.222, 1.11, PALE, "ashlar")
            b(0, -0.227, 10.37, 1.56, 0.052, 0.84, DARK)
            for side in (-1, 1):
                m.lathe(
                    side * 0.245,
                    -0.311,
                    [(0.194, 10.64), (0.101, 10.931), (0.07, 11.07)],
                    (92, 81, 53),
                )
        elif i == 0:
            arch(m, 0, 4.55, 0.707, 2.8, -0.064)
        m.angles.pop()
        m.angles.pop()
    b(0, 0, 20.43, 5.5, 6, 0.286, PALE, "stone")
    b(0, 0, 20.716, 5.37, 5.87, 0.057, (74, 73, 70), "paint")
    return m


def pavilion():
    """Hoglands Park, based on Stanley Howe's 2010 view. Long axis follows the map."""
    m = Site(-631.415, 927.255, 4.33, math.atan2(12.24, 8.72))
    b = m.box
    rose = (211, 163, 152)
    sage = (127, 157, 138)
    roof = (63, 92, 81)
    trim = (206, 194, 175)
    b(0, 0, -0.5, 15.08, 8.87, 1.48, sage, "stone")
    b(0, 0, 0.978, 15, 8.79, 2.45, rose, "stone")
    for side in range(4):
        w, d = (15, 8.79) if side % 2 == 0 else (8.79, 15)
        m.angles.extend([(side * math.pi / 2, 0, 0), (0, 0, -d / 2)])
        for z, h, col in [
            (0.843, 0.113, sage),
            (1.022, 0.115, trim),
            (3.34, 0.145, trim),
        ]:
            b(0, 0, z, w + 0.21, 0.257, h, col)
        for x in np.linspace(-w / 2 + 0.1, w / 2 - 0.1, round(w / 1.12)):
            b(x, -0.048, 1.14, 0.088, 0.105, 2.244, rose)
            b(x, -0.24, 3.08, 0.091, 0.49, 0.297, trim, "paint")
        for x in [-5.52, -4.26, -2.95, 2.95, 4.26, 5.52] if w > 10 else [-2.89, 2.89]:
            b(x, -0.104, 1.51, 0.859, 0.117, 1.35, (65, 78, 74), "glass")
            for dx in np.linspace(-0.411, 0.411, 4):
                b(x + dx, -0.168, 1.48, 0.034, 0.08, 1.403, trim, "paint")
            for z in np.linspace(1.48, 2.87, 5):
                b(x, -0.169, z, 0.878, 0.082, 0.038, trim, "paint")
            b(x, -0.16, 1.416, 1, 0.288, 0.077, trim)
        b(0, -0.11, 0.33, 1.54, 0.155, 2.52, (79, 63, 54), "paint")
        for x in [-0.347, 0.347]:
            b(x, -0.194, 0.397, 0.662, 0.065, 2.376, (105, 88, 76), "paint")
            b(x, -0.227, 1.423, 0.09, 0.11, 0.235, IRON, "paint")
        for j in range(3):
            b(
                0,
                -0.633 + 0.139 * j,
                -0.19 + 0.171 * j,
                2.12,
                1.305 - 0.278 * j,
                0.218,
                STONE,
                "stone",
            )
        b(0, -0.283, 3.39, w + 1.11, 0.579, 0.167, trim, "paint")
        m.angles.pop()
        m.angles.pop()
    # A hipped apron rises to a steeper central roof with small gablets.
    for sign in (-1, 1):
        m.poly(
            [
                (-8.104, sign * 5, 3.54),
                (8.104, sign * 5, 3.54),
                (6.04, sign * 1.794, 4.879),
                (-6.04, sign * 1.794, 4.879),
            ],
            roof,
            "tile",
        )
        m.poly(
            [
                (sign * 8.104, -5, 3.54),
                (sign * 8.104, 5, 3.54),
                (sign * 6.04, 1.794, 4.879),
                (sign * 6.04, -1.794, 4.879),
            ],
            roof,
            "tile",
        )
        m.poly(
            [
                (-6.04, sign * 1.794, 4.879),
                (6.04, sign * 1.794, 4.879),
                (6.04, 0, 6.886),
                (-6.04, 0, 6.886),
            ],
            roof,
            "tile",
        )
        for x, y, z, radius in [(sign * 6.04, 0, 4.879, 1.794)]:
            m.poly(
                [(x, y - radius, z), (x, y + radius, z), (x, 0, 6.886)],
                (80, 105, 96),
                "paint",
            )
            for end in (-1, 1):
                m.poly(
                    [
                        (x + sign * 0.02, end * radius, z),
                        (x + sign * 0.02, end * (radius - 0.128), z),
                        (x + sign * 0.02, 0, 6.755),
                        (x + sign * 0.02, 0, 6.898),
                    ],
                    trim,
                    "paint",
                )
        m.poly(
            [
                (-1.24, sign * 2.5, 4.56),
                (1.24, sign * 2.5, 4.56),
                (0, sign * 2.5, 5.959),
            ],
            (80, 105, 96),
            "paint",
        )
        for end in (-1, 1):
            m.poly(
                [
                    (end * 1.24, sign * 2.5, 4.56),
                    (0, sign * 2.5, 5.959),
                    (0, 0, 5.959),
                    (end * 1.24, 0, 4.56),
                ],
                roof,
                "tile",
            )
        b(0, sign * 2.56, 4.56, 2.54, 0.088, 0.089, trim, "paint")
    b(0, 0, 6.853, 12.151, 0.149, 0.08, IRON, "paint")
    return m


def build():
    return {
        "way/445594426": cross_house(),
        "way/466122648": walkway(),
        "way/1315223105": holyrood(),
        "way/1331428377": pavilion(),
    }
