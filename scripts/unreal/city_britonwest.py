"""Friary House and the twin curved balconies at the head of Lower Canal Walk."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/britonwest.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
TEAK = (84, 52, 44)
BROWN = (60, 46, 40)
PITCH = (72, 65, 59)
GLASS = (103, 125, 132)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class Briton(Row):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        self.outline = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T

    def face(self, i):
        a, b = self.outline[i : i + 2]
        dx, dy = b - a
        self.angles.append((math.atan2(dy, dx), *a))
        return math.hypot(dx, dy)

    def friary(self):
        dark = (102, 66, 55)
        prism(self, self.plan, -1.387, 13.939, dark, "brick", roof=CHAR)
        attic = self.plan.buffer(-1.192, join_style=2)
        prism(self, attic, 13.922, 17.671, (90, 86, 86))
        self.box(14.27, 21.41, 17.63, 9.034, 22.611, 3.314, (147, 144, 138), "paint")
        self.box(14.27, 21.43, 20.934, 9.148, 22.623, 0.061, SLATE, "paint")
        self.box(14.411, 19.362, 17.616, 14.647, 1.814, 2.344, PALE, "paint")
        self.box(23.753, 28.151, 17.614, 3.412, 1.72, 2.889, SLATE, "paint")
        for i in range(4):
            w = self.face(i)
            count = 4 if i % 2 == 0 else 6
            step = w / count
            for z in (1.928, 6.197, 10.067):
                for j in range(count):
                    if z < 2 and i == 0 and j in (1, 2):
                        continue
                    x = (j + 0.5) * step
                    width = step - (0.834 if z > 2 else 1.042)
                    self.panel(x, 0.089, z, width, 2.221, CHAR)
                    for n in range(5):
                        self.panel(
                            x + (n - 2) * width / 5,
                            0.11,
                            z + 0.112,
                            width / 5 - 0.085,
                            2.007,
                            [(74, 81, 86), (84, 89, 94), (67, 75, 81)][(i + j + n) % 3],
                            "glass",
                        )
                    if z < 2:
                        self.box(
                            x - width * 0.5,
                            -0.154,
                            -0.977,
                            0.383,
                            0.355,
                            6.021,
                            dark,
                            "brick",
                        )
                self.box(
                    w * 0.5, -0.051, z + 2.214, w + 0.132, 0.208, 0.112, CHAR, "paint"
                )
            self.box(w * 0.5, -0.098, 5.864, w + 0.11, 0.247, 0.147, BROWN, "paint")
            self.box(w * 0.5, -0.097, 13.754, w + 0.156, 0.316, 0.194, CHAR, "paint")
            for x in np.arange(2.131, w - 2.077, 0.551):
                self.poly(
                    [
                        (a, y, b)
                        for a, y, b in (
                            (x, 0, 13.946),
                            (x + 0.519, 0, 13.946),
                            (x + 0.519, 1.189, 17.683),
                            (x, 1.189, 17.683),
                        )
                    ],
                    (81, 83, 89),
                    "paint",
                )
            for j in range(count - 1):
                x = (j + 1) * step
                self.box(x, 0.606, 14.711, step - 0.821, 0.968, 1.761, INK, "paint")
                for n in range(4):
                    self.panel(
                        x + (n - 1.5) * (step - 0.941) / 4,
                        -0.081,
                        14.914,
                        (step - 1.411) / 4,
                        1.404,
                        (74, 87, 101),
                        "glass",
                    )
            self.angles.pop()
        logo(self, "FRIARY HOUSE", 14.444, 0.243, 5.171, 6.924, 0.692, WHITE, None)
        self.box(14.436, -0.126, -0.792, 10.064, 0.309, 5.127, CHAR, "paint")
        self.light(14.437, 1.593, 8.868, 2.619, 0.311, INK, 8)
        for j in range(10):
            self.box(
                14.456,
                -0.467 - 0.32 * j,
                -1.287,
                7.268,
                0.732 if j == 0 else 0.345,
                2.869 - j * 0.169,
                (106, 98, 91),
                "stone",
            )
        for s in (-1, 1):
            x = 14.449 + s * 3.493
            for j in range(4):
                self.box(
                    x,
                    -0.46 - 0.938 * j,
                    -1.269,
                    0.061,
                    0.074,
                    3.813 - j * 0.495,
                    CHAR,
                    "paint",
                )
            self.poly(
                [
                    (x, y, z)
                    for y, z in (
                        (-0.46, 2.444),
                        (-3.305, 0.944),
                        (-3.305, 1.033),
                        (-0.46, 2.537),
                    )
                ],
                INK,
                "paint",
            )
            self.box(
                14.466 + s * 8.055, -2.044, -1.234, 8.67, 3.416, 2.117, dark, "brick"
            )
            for t in range(7):
                self.lathe(
                    14.448 + s * (5.031 + 1.03 * t),
                    -2.246,
                    [(0.617, 0.797), (0.872, 1.468), (0.682, 1.934), (0.112, 2.347)],
                    (65, 86 + t * 3, 52),
                    9,
                )
        # Pair of low brick cheeks to the sloping approach along the screen.
        for y in (-3.817, -5.038):
            self.poly(
                [
                    (x, y, z)
                    for x, z in (
                        (18.157, -1.326),
                        (28.392, -1.326),
                        (28.392, 0.017),
                        (18.157, 1.577),
                    )
                ],
                dark,
                "brick",
            )
        self.poly(
            [
                (x, y, z)
                for x, y, z in (
                    (18.157, -5.038, 1.577),
                    (28.392, -5.038, 0.017),
                    (28.392, -3.817, 0.017),
                    (18.157, -3.817, 1.577),
                )
            ],
            (121, 113, 101),
            "stone",
        )
        for j in range(9):
            self.box(
                18.287 + j * 1.232,
                -5.013,
                -1.202,
                0.082,
                0.074,
                3.681 - j * 0.185,
                CHAR,
                "paint",
            )
        self.poly(
            [
                (x, -5.041, z)
                for x, z in (
                    (18.287, 2.371),
                    (28.126, 0.883),
                    (28.126, 0.994),
                    (18.287, 2.494),
                )
            ],
            INK,
            "paint",
        )

    def corner(self):
        # Two quarter-round balcony bays and the projecting middle panel.
        s = self.plan
        north = s.intersection(sh.box(-10, -1, 22.731, 21))
        mid = s.intersection(sh.box(22.731, -1, 31.716, 21))
        south = s.intersection(sh.box(31.716, -1, 60, 21))
        c = (220, 216, 205)
        ash = (142, 140, 136)
        prism(self, north, -1.233, 19.824, c, "paint", roof=PALE)
        high = mid.intersection(sh.box(-1, -1, 33, 11.847))
        prism(self, high, -1.223, 17.116, BUFF, "brick")
        prism(self, mid - high, -1.223, 14.092, c)
        prism(self, south, -1.291, 11.807, (161, 112, 81), "brick")
        self.box(54.915, 5.812, 11.783, 2.861, 5.27, 2.661, c)
        for sign, cy in ((1, 3.911), (-1, 14.269)):

            def p(a, r, z, cy=cy, sign=sign):
                return (-2.964 + r * math.cos(a), cy + sign * r * math.sin(a), z)

            ts = np.linspace(math.pi, math.pi * 1.5, 11)

            def strip(a, b, r, z, h, col, role="paint", sign=sign, p=p):
                self.poly(
                    [p(t, r, v) for t, v in ((a, z), (b, z), (b, z + h), (a, z + h))][
                        ::sign
                    ],
                    col,
                    role,
                )

            for a, b in pairwise(ts):
                strip(a, b, 4.168, -0.817, 20.638, BUFF, "brick")
                for j in range(6):
                    z = 0.067 + 2.868 * j
                    strip(a, b - 0.008, 4.219, z, 2.363, PALE)
                    strip(
                        a,
                        b - 0.015,
                        4.27,
                        z + 0.134,
                        1.996,
                        [(108, 124, 131), (109, 118, 126), (97, 110, 117)][j % 3],
                        "glass",
                    )
                    strip(a, b, 4.316, z + 1.713, 0.064, PALE)
                    strip(a, b, 5.423, z - 0.172, 0.205, PALE)
                    self.poly(
                        [
                            p(t, r, z + 0.035)
                            for t, r in ((a, 4.123), (a, 5.437), (b, 5.437), (b, 4.123))
                        ][::sign],
                        PALE,
                        "paint",
                    )
                    if not j:
                        continue
                    strip(a, b, 5.39, z + 1.044, 0.062, ash)
                    strip(a, b, 5.39, z + 0.161, 0.048, ash)
                    for t in np.linspace(a, b, 6, endpoint=False):
                        strip(t, t + 0.007, 5.37, z + 0.03, 1.04, ash)
                strip(a, b - 0.008, 4.227, 17.428, 1.961, (95, 111, 119), "glass")
                strip(a, b, 4.383, 19.534, 0.327, c)
        w = self.face(25)
        for j in range(7):
            for x in (1.613, 4.746):
                self.light(x, 0.462 + j * 2.781, 2.447, 1.906, 0.092, WHITE, 3)
                self.panel(x, 0.147, 1.742 + j * 2.781, 2.435, 0.068, PALE)
        self.angles.pop()
        for i, levels, num, bal in (
            (33, 7, 8, False),
            (35, 4, 7, False),
            (37, 4, 2, False),
            (38, 4, 2, False),
            (41, 4, 4, False),
            (3, 4, 3, True),
            (5, 4, 3, False),
            (7, 5, 2, True),
            (9, 5, 2, False),
            (11, 7, 2, True),
            (13, 7, 2, False),
            (15, 7, 2, True),
            (17, 7, 3, False),
        ):
            w = self.face(i)
            if i == 33:
                for x in (3.587, 11.523, 18.969):
                    self.panel(x, 0.086, -0.114, 5.583, 19.546, (161, 107, 78), "brick")
                self.hedge(8.437, 6.111, 1.253)
            if bal:
                self.panel(
                    w * 0.5,
                    0.065,
                    -0.338,
                    w - 0.243,
                    levels * 2.772,
                    (179, 131, 84),
                    "brick",
                )
            for j in range(levels):
                z = 0.068 + j * 2.764
                for x in np.linspace(w / (2 * num), w - w / (2 * num), num):
                    self.light(
                        x,
                        z + (0.179 if bal else 0.529),
                        min(w / num - 0.438, 1.862),
                        2.021 if bal else 1.762,
                        0.121,
                        WHITE,
                        2,
                    )
                if bal and j:
                    self.box(
                        w * 0.5,
                        -0.449,
                        z - 0.119,
                        w + 0.063,
                        1.168,
                        0.166,
                        PALE,
                        "paint",
                    )
                    self.box(w * 0.5, -0.966, z + 1.02, w, 0.055, 0.068, ash, "paint")
                    for x in np.arange(0.073, w, 0.155):
                        self.panel(x, 1.024, z, 0.032, 1.031, ash)
            self.angles.pop()


def build(m, key):
    site = Briton(rows()[key], REGISTER[key])
    if site.n == "1687":
        site.friary()
    else:
        site.corner()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
