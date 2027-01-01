"""Horizon Cruise Terminal at berth 102, Southampton Western Docks.

Roof sections follow the 7 May 2024 EA flight, not the pre-build composite.
Local x follows the quay and y runs from ship to passenger drop-off.
"""

import math
from itertools import pairwise

import numpy as np
import shapely as sh
from city_marine import datum, paved
from horizon_apron import offset
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from special_sites import Site

KEYS = REPLACE = {"way/1237218979"}
SHELL = (81, 86, 91)
EDGE = (169, 171, 171)
GLULAM = (192, 143, 94)
FASCIA = (92, 87, 83)
TIMBER = (174, 126, 79)
DARK = (39, 45, 49)
GLASS = (56, 77, 85)
SAND = (164, 148, 120)
WHITE = (212, 211, 207)
GOLD = (233, 178, 50)
PV = (50, 61, 73)
ORIGIN = (-2061.56, 690.83)
ANGLE = math.atan2(-17.25, 33.51)
BAYS = np.linspace(-0.91, 109.91, 49)
DEPTH = [
    5.893,
    10.736,
    18.934,
    30.843,
    42.965,
    50.933,
    62.72,
    69.819,
    75.932,
    81.974,
    89.817,
    96.972,
    104.117,
    111.274,
]
OUTER = [
    20.532,
    19.285,
    17.387,
    15.27,
    14.019,
    13.883,
    14.281,
    14.768,
    15.112,
    15.435,
    16.042,
    16.669,
    17.395,
    17.967,
]
CENTRE = [
    20.532,
    19.285,
    17.387,
    15.27,
    14.019,
    13.883,
    14.557,
    15.221,
    15.935,
    16.712,
    18.157,
    19.43,
    21.018,
    22.621,
]


def roof(x, y):
    ratio = np.interp(y, [51, 64, 90, 111], [8, 11, 16.937, 24.318])
    rise = 0.5 + 0.5 * math.cos(math.pi * min(1, abs(x - 54.76) / ratio))
    a = np.interp(y, DEPTH, OUTER)
    return a + (np.interp(y, DEPTH, CENTRE) - a) * rise


class Hall(Site):
    def skin(self):
        for x, X in pairwise(BAYS):
            for y, Y in pairwise(DEPTH):
                top = [(u, v, roof(u, v)) for u, v in ((x, y), (X, y), (X, Y), (x, Y))]
                self.poly(top, EDGE, "paint")
                self.poly([(u, v, h - 0.428) for u, v, h in top[::-1]], GLULAM, "paint")
                for j in range(4):
                    if (y == DEPTH[0], X == BAYS[-1], Y == DEPTH[-1], x == BAYS[0])[j]:
                        a, b = top[j], top[(j + 1) % 4]
                        self.poly(
                            [b, a, (*a[:2], a[2] - 0.428), (*b[:2], b[2] - 0.428)],
                            FASCIA,
                            "paint",
                        )
                if Y >= 69 or y < 12:
                    a, b = (x, y, roof(x, y) - 0.609), (x, Y, roof(x, Y) - 0.609)
                    for dx in (-0.108, 0.108):
                        self.poly(
                            [
                                (u + dx, v, h + t)
                                for (u, v, h), t in (
                                    (a, -0.397),
                                    (b, -0.397),
                                    (b, 0.307),
                                    (a, 0.307),
                                )
                            ][:: 1 if dx > 0 else -1],
                            TIMBER,
                            "paint",
                        )
                    self.poly(
                        [
                            (u + dx, v, h - 0.398)
                            for (u, v, h), dx in (
                                (a, -0.108),
                                (b, -0.108),
                                (b, 0.108),
                                (a, 0.108),
                            )
                        ],
                        GLULAM,
                        "paint",
                    )
                    if y > 70 and int((x + 1) * 0.433) % 4 == 1:
                        self.box(
                            x + 1.023,
                            y + 0.638,
                            a[-1] + 0.067,
                            0.493,
                            1.285,
                            0.096,
                            WHITE,
                            "lamp",
                        )

    def solar(self):
        # Two broad fields at the front, a narrow belt and six smaller rear banks.
        for x0, x1, y0, rows in [
            (3, 40, 58, 23),
            (69, 106, 58, 23),
            (2, 107, 32, 8),
        ] + [(6 + 18 * i, 16 + 18 * i, 16, 6) for i in range(6)]:
            for x in np.arange(x0, x1 - 1, 1.814):
                for j in range(rows):
                    y = y0 + j * 2.169
                    self.poly(
                        [
                            (u, v, roof(u, v) + 0.219)
                            for u, v in [
                                (x, y),
                                (x + 1.745, y),
                                (x + 1.745, y + 2.062),
                                (x, y + 2.062),
                            ]
                        ],
                        PV,
                        "paint",
                    )

    def front(self):
        self.angles.append((math.pi, 54.5, 71.642))
        b = self.box
        for sign in (-1, 1):
            x = sign * 36.921
            b(x, 0.276, 2.511, 33.893, 0.515, 7.983, SAND, "stone")
            b(x, 0.352, 8.418, 33.894, 0.709, 5.926, DARK, "paint")
            for j in range(37):
                b(
                    x + (j - 18) * 0.916,
                    -0.043,
                    8.363,
                    0.044,
                    0.057,
                    5.962,
                    SHELL,
                    "paint",
                )
            for k in (-12.471, 11.284):
                opening(self, x + k, 0.088, 3.524, 1.435, 2.408, 2, 1, DARK, SHELL)
            for t in (-7, 6.5):
                b(x + t, -0.187, 5.567, 0.37, 0.471, 0.122, WHITE, "lamp")
        opening(self, 0, 0.07, 3.324, 40.042, 11.145, 24, 3, DARK, GLASS)
        for j in range(13):
            x = (j - 6) * 3.343
            b(
                x,
                -0.196,
                2.836,
                0.191,
                0.218,
                roof(54.5 - x, 71.642) - 3.198,
                DARK,
                "paint",
            )
        for sign in (-1, 1):
            x = sign * 11.893
            b(x, -1.067, 2.872, 8.255, 2.054, 4.311, SHELL, "paint")
            opening(self, x, 2.115, 3.264, 8.019, 3.589, 6, 2, DARK, GLASS)
            logo(self, "ENTRANCE", x, 2.31, 7.211, 8.305, 0.859, DARK, GOLD)
            for dx in (-4.26, -2.31, 2.31, 4.26):
                self.pole(x + dx, -3.726, 0.087, 2.613, 4.347, EDGE)
        self.angles.pop()

    def frame(self):
        import horizon_frame as truss

        y = truss.DEPTH

        def support(x):
            return x, y, roof(x, y) - 1.096

        for x in truss.COLUMNS:
            self.pole(x, y, 0.226, 2.664, support(x)[2], DARK)
            self.pole(x, y, 0.293, 2.749, 4.023, EDGE)
        for a, u, b in truss.BRACES:
            self.pole(u, y, 0.384, 2.664, 4.019, EDGE)
            for x in (a, b):
                beam(self, (u, y, 3.742), support(x), 0.168, DARK, 10)
        for a, b in pairwise(sorted((*truss.COLUMNS, truss.CENTER))):
            beam(self, support(a), support(b), 0.22, DARK, 10)
        # Recessed rectangular lights between central timber members.
        for x in (truss.CENTER - 3.462, truss.CENTER + 3.462):
            for v in np.arange(79.261, 92.227, 1.437):

                def panel(w, d, h, c, mat):
                    self.poly(
                        [
                            (x + a, v + b, roof(x + a, v + b) - h)
                            for a, b in ((-w, -d), (-w, d), (w, d), (w, -d))
                        ],
                        c,
                        mat,
                    )

                panel(0.692, 0.711, 0.533, DARK, "paint")
                panel(0.595, 0.649, 0.556, (157, 177, 183), "lamp")

    def sides(self):
        for x, angle in [(1.141, -math.pi / 2), (107.889, math.pi / 2)]:
            self.angles.append((angle, x, 42.298))
            b = self.box
            for j in range(49):
                u = (j - 24) * 1.199
                h = roof(x, 42.298 + u * math.sin(angle))
                b(u, 0.087, 2.434, 1.203, 0.172, h - 2.633, SHELL, "paint")
                b(u - 0.584, -0.026, 2.47, 0.042, 0.063, h - 2.711, DARK, "paint")
            opening(self, 7.655, 0.083, 3.447, 6.235, 4.221, 4, 1, DARK, SHELL)
            self.angles.pop()
        # Quayside glazing and shaded baggage access with a horizontal service rail.
        b = self.box
        b(54.514, 13.18, 2.187, 106.903, 0.497, 15.873, SHELL, "paint")
        opening(self, 54.512, -12.837, 8.492, 102.491, 8.925, 56, 2, DARK, GLASS)
        b(54.522, 11.607, 8.044, 105.714, 2.943, 0.427, EDGE, "paint")
        for j in range(14):
            x = 6.68 + j * 7.33
            b(x, 11.886, 2.693, 0.297, 0.463, 5.358, DARK, "paint")
            b(x, 10.314, 8.225, 0.153, 0.214, 9.819, DARK, "paint")
            if j % 2 == 1:
                opening(
                    self, x - 3.631, -12.763, 3.398, 5.328, 4.532, 5, 1, SHELL, DARK
                )


def build(m, key):
    site = Hall(*ORIGIN, 0, ANGLE)
    site.skin()
    site.solar()
    site.front()
    site.frame()
    site.sides()
    # Colour bands and parallel pedestrian crossing on the covered drop-off.
    world = Site(0, 0, 0)

    def surface(x, y):
        return datum(x, y) + offset(x, y)

    def mark(u, v, w, h, c, z):
        def xy(x, y):
            return ORIGIN + np.array(
                [
                    x * math.cos(ANGLE) - y * math.sin(ANGLE),
                    x * math.sin(ANGLE) + y * math.cos(ANGLE),
                ]
            )

        paved(
            world,
            sh.Polygon(
                [xy(x, y) for x, y in ((u, v), (u + w, v), (u + w, v + h), (u, v + h))]
            ),
            c,
            z,
            elevation=surface,
        )

    mark(1.414, 72, 106.169, 57.106, (86, 88, 89), 0.091)
    for y, c in [
        (85.371, (38, 141, 152)),
        (94.098, (45, 120, 157)),
        (101.153, (48, 121, 149)),
    ]:
        mark(1.748, y, 105.592, 2.994, c, 0.114)
        for side in (0, 3.091):
            mark(1.748, y + side, 105.592, 0.106, WHITE, 0.126)
    # Conspicuous centre crossing, aligned with the gap between the portals.
    for j in range(10):
        mark(52.45, 109.751 + 0.981 * j, 4.239, 0.478, WHITE, 0.137)
    for j in range(18):
        mark(2.85 + j * 5.849, 116.404, 2.532, 0.122, WHITE, 0.131)
    for j in range(28):
        mark(52.45, 77.093 + 0.981 * j, 4.239, 0.478, WHITE, 0.137)
    for part in [site, world]:
        for role, parts in part.parts.items():
            m.parts[role].extend(parts)
