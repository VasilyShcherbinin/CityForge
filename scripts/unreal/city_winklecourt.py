"""Winkle Street, Back of the Walls and the two garage rows at Porter's Lane.

Local y points into the plot from the chosen edge. Dimensions follow the
survey and individual photographs credited in the register.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import BRICK, EARTH, GLASS, INK, PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/winklecourt.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STONE = (198, 176, 138)
TILE = (103, 58, 42)
MASON = (141, 69, 49)
DARK = (47, 45, 43)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


class Court(Row):
    def gothic(self, x, z, w, h, door=False):
        # Paired pointed heads inside a rectangular stone hood.
        n = 1 if door else 2
        self.box(x, -0.055, z, w + 0.23, 0.15, h + 0.22, STONE, "stone")
        for j in range(n):
            u = x + w * ((j + 0.5) / n - 0.5)
            r = w / n * 0.46
            s = z + h - 0.39
            c = (67, 45, 32) if door else GLASS
            self.panel(
                u, 0.142, z + 0.066, r * 2, h - 0.45, c, "paint" if door else "glass"
            )
            for sign in (-1, 1):
                a = u + r * sign
                self.poly(
                    [(u, -0.142, s), (a, -0.142, s), (u, -0.142, s + 0.38)][::sign],
                    c,
                    "paint" if door else "glass",
                )
                self.poly(
                    [
                        (a, -0.163, s),
                        (u, -0.163, s + 0.38),
                        (u, -0.163, s + 0.435),
                        (a, -0.163, s + 0.055),
                    ][::-sign],
                    PALE,
                    "stone",
                )
            if door:
                for t in range(5):
                    self.panel(u + (t - 2) * 0.15, 0.158, z, 0.017, h - 0.39, DARK)
            else:
                self.panel(u, 0.158, s - 0.32, r * 2, 0.045, PALE)
                self.panel(u, 0.158, z + 0.08, 0.031, h - 0.27, PALE)
        self.box(x, -0.099, z + h + 0.16, w + 0.36, 0.214, 0.096, STONE, "stone")
        self.box(x, -0.089, z - 0.054, w + 0.31, 0.209, 0.117, STONE, "stone")

    def stack(self, x, y, top, across):
        self.angles.append((math.pi * 0.5 if across else 0, x, y))
        base = 3.717 if across else -0.243
        self.box(0, 0, base, 0.971, 0.578, top - base - 2.602, MASON, "brick")
        self.box(0, 0, top - 2.712, 1.011, 0.642, 0.122, STONE, "stone")
        for offset in (-0.248, 0.248):
            self.box(offset, 0, top - 2.62, 0.396, 0.414, 1.971, EARTH, "brick")
            self.pole(offset, 0, 0.138, top - 0.661, top - 0.123, STONE, 9)
            self.pole(offset, 0, 0.17, top - 0.129, top, PALE, 9)
        self.box(0, 0, top - 1.096, 1.058, 0.623, 0.477, EARTH, "brick")
        self.box(0, 0, top - 1.129, 1.12, 0.682, 0.108, TILE, "paint")
        self.angles.pop()

    def almshouse(self):
        one = self.n == "1314"
        w = self.w
        depth = 8.272 if one else 8.437
        q = self.plan.intersection(sh.box(-1, -1, 17, depth + 0.17))
        prism(
            self,
            q,
            -0.69,
            self.h,
            MASON,
            "brick",
            axis=1,
            ridge=depth * 0.5,
            rise=0.957,
            roof=TILE,
        )
        self.box(
            w * 0.5,
            depth * 0.5,
            self.h - 0.028,
            w + 0.142,
            0.218,
            0.136,
            (159, 87, 56),
            "tile",
        )
        for x in np.arange(0.085, w, 0.197):
            self.panel(x, -depth * 0.5, self.h + 0.104, 0.052, 0.097, TILE, "tile")
        self.box(w * 0.5, depth + 1.035, -0.519, 4.56, 2.166, 6.227, BRICK, "brick")
        self.box(w * 0.5, depth + 1.035, 5.679, 4.736, 2.364, 0.185, SLATE, "paint")
        for side in (0, 1):
            self.angles.append((side * math.pi, side * w, side * depth))
            # Vary the quoin length at each course, add a contrasting tile band.
            for x in (0.105, w - 0.105):
                for i in range(18):
                    self.panel(
                        x,
                        0.067,
                        i * 0.329,
                        0.327 if i % 2 == 0 else 0.196,
                        0.314,
                        STONE,
                        "stone",
                    )
            self.box(w / 2, -0.061, 6.046, w + 0.084, 0.141, 0.143, DARK, "paint")
            for t in (1.095, 1.208, 2.141, 2.23):
                v = (t / self.h) * 0.01
                self.poly(
                    [
                        (xx, yy, self.h - 0.957 * (depth * 0.5 - yy) + 0.024 + v)
                        for xx, yy in [
                            (-0.01, t),
                            (w + 0.01, t),
                            (w + 0.01, t + 0.071),
                            (-0.01, t + 0.071),
                        ]
                    ],
                    (122, 71, 47),
                    "tile",
                )
            if not side:
                for x in (2.02, 5.362, w - 5.362, w - 2.02):
                    self.gothic(x, 0.714, 1.22, 1.724)
                    self.gothic(x, 3.586, 1.22, 1.762)
                for x in (3.727, w - 3.727):
                    self.gothic(x, -0.038, 0.963, 2.35, True)
            else:
                for x in (3.955, w - 3.955):
                    self.gothic(x, 0.977, 0.91, 1.176)
                    self.gothic(x, 3.858, 0.91, 1.194)
            self.angles.pop()
            self.angles.append(((0.5 + side) * math.pi, w * (1 - side), side * depth))
            for x in (0.103, depth - 0.103):
                for i in range(18):
                    self.panel(
                        x,
                        0.058,
                        i * 0.327,
                        0.311 if i % 2 == 0 else 0.202,
                        0.319,
                        STONE,
                        "stone",
                    )
            for sill in (0.753, 3.79):
                self.gothic(depth - 1.622, sill, 1.228, 1.842)
            self.gothic(depth * 0.5, 7.398, 0.516, 0.967)
            self.box(depth * 0.5, -0.029, 0.52, depth, 0.138, 0.092, STONE, "stone")
            self.angles.pop()
            self.angles.append(
                (
                    (0.5 + side) * math.pi,
                    w * 0.5 + (1 - 2 * side) * 2.28,
                    depth + side * 2.118,
                )
            )
            for z in (1.246, 4.262):
                self.light(1.097, z, 0.896, 1.025, 0.066, WHITE)
            self.pole(1.96, -0.119, 0.048, -0.307, 5.711, DARK)
            self.angles.pop()
        self.stack(0.251, 2.773, 12.298, True)
        self.stack(w - 0.297, 2.25, 11.784, True)
        self.stack(2.58, depth - 0.028, 12.479, False)
        self.stack(w - 2.664, depth - 0.037, 11.982, False)
        if one:
            # Return of the precinct wall, terminating before the access lane.
            self.box(
                w - 0.088, depth + 1.61, -0.745, 0.301, 3.23, 2.709, BRICK, "brick"
            )
            self.box(w - 0.088, depth + 1.61, 1.942, 0.328, 3.26, 0.114, TILE, "paint")

    def shelter(self):
        short = self.n == "1381"
        # EA first returns trace a regular slope over many ground echoes.
        # Use a translucent-panel parking shelter and keep views through it.
        d = 4.91 if short else 4.705
        w = self.w
        n = 4 if short else 9
        front = 3.303 if short else 3.262
        rear = 2.416 if short else 2.311

        def h(y):
            return front + (rear - front) * y / d

        for i in range(n):
            l, r = w * i / n, w * (i + 1) / n
            self.poly(
                [(x, y, h(y)) for x, y in [(l, 0), (r, 0), (r, d), (l, d)]],
                (111, 127, 121),
                "glass",
            )
            for j in (0, 0.5):
                x = l + j * (r - l)
                self.poly(
                    [
                        (x, 0, h(0)),
                        (x, d, h(d)),
                        (x, d, h(d) - 0.13),
                        (x, 0, h(0) - 0.13),
                    ],
                    INK,
                    "paint",
                )
        for y in (0.148, d - 0.148):
            self.box(w / 2, y, h(y) - 0.173, w, 0.135, 0.204, SLATE, "paint")
            for x in np.linspace(0.078, w - 0.078, n + 1):
                self.box(x, y, -0.35, 0.114, 0.115, h(y) + 0.278, INK, "paint")
                self.box(x, y, -0.174, 0.202, 0.21, 0.515, PALE, "stone")
        for i in range(n + 1):
            self.box(w * i / n, d / 2, -0.31, 0.081, d - 0.13, 0.358, PALE, "paint")
        self.box(w / 2, d, 0.023, w, 0.15, 0.468, EARTH, "brick")
        for x in (0.178, w - 0.178):
            self.pole(x, d - 0.035, 0.054, -0.19, rear, SLATE)

    def garage(self):
        n = 5 if self.n == "1458" else 4
        prism(self, self.plan, -0.475, self.h - 0.138, EARTH, "brick")
        prism(
            self,
            self.plan.buffer(0.055, join_style="mitre"),
            self.h - 0.147,
            self.h,
            PALE,
            roof=SLATE,
        )
        pitch = self.w / n
        for i in range(n):
            x = (i + 0.5) * pitch
            self.panel(x, 0.025, -0.18, pitch - 0.202, 2.419, INK)
            self.panel(x, 0.052, -0.106, pitch - 0.342, 2.277, (151, 152, 141))
            for t in np.linspace(0.213, 2.05, 11):
                self.panel(x, 0.061, t, pitch - 0.365, 0.022, (94, 104, 104))
            self.box(x, -0.097, 0.836, 0.182, 0.089, 0.062, DARK, "paint")
        for x in (0.12, self.w - 0.12):
            self.pole(x, -0.112, 0.063, -0.227, self.h - 0.099, INK)

    def notebeme(self):
        # Barrel profile fitted to the survey, with a higher core.
        prism(self, self.plan, -0.827, 12.922, PALE, "stone", roof=None)

        def roof(x):
            return 15.43 - 0.065 * (x - 5.749) ** 2

        for left, right in pairwise(np.linspace(0, self.w, 25)):
            self.poly(
                [
                    (x, y, roof(x))
                    for x, y in (
                        (left, -0.12),
                        (right, -0.12),
                        (right, 23.62),
                        (left, 23.62),
                    )
                ],
                (142, 153, 154),
                "paint",
            )
            for side, y in ((1, -0.113), (-1, 23.618)):
                self.poly(
                    [
                        (left, y, 12.75),
                        (right, y, 12.75),
                        (right, y, roof(right)),
                        (left, y, roof(left)),
                    ][::side],
                    SLATE,
                    "paint",
                )
        for x in (0, self.w):
            self.box(x, 11.757, 12.81, 0.143, 23.66, roof(x) - 12.822, SLATE, "paint")
        self.box(3.618, 13.551, 13.018, 7.169, 6.347, 3.246, PALE, "paint")
        self.box(3.618, 13.551, 16.25, 7.367, 6.555, 0.108, SLATE, "paint")
        for i in range(4):
            w = self.w if i % 2 == 0 else 23.485
            x, y = [(0, 0), (self.w, 0), (self.w, 23.485), (0, 23.485)][i]
            self.angles.append((i * math.pi / 2, x, y))
            bays = 3 if i % 2 == 0 else 7
            for level in range(4):
                z = level * 3.15
                for j in range(bays):
                    x = w * (j + 0.5) / bays
                    if i == 0 and j == 1 and not level:
                        self.light(x, -0.15, 2.73, 2.65, 0.126, INK, 4)
                        self.box(x, -0.528, 2.555, 3.34, 1.162, 0.179, SLATE, "paint")
                    elif i == 3 and j == 2 and not level:
                        self.panel(x, 0.066, -0.112, 3.131, 2.416, INK)
                    else:
                        self.light(x, z + 0.676, w / bays - 0.612, 1.981, 0.071, INK, 4)
                self.box(w * 0.5, -0.061, z + 2.852, w, 0.251, 0.274, WHITE, "paint")
            for x in np.linspace(0.132, w - 0.132, bays + 1):
                self.box(x, -0.111, -0.51, 0.313, 0.256, 13.419, PALE, "stone")
            self.angles.pop()

    def residence(self):
        p = self.plan - sh.box(5.71, 17.16, 15, 21.6)
        for lo, hi, peak, ridge, slope in (
            (-0.5, 17.16, 12.218, 5.972, 0.557),
            (17.16, 21.6, 10.35, 4.01, 0.246),
            (21.6, 36.76, 12.213, 5.958, 0.553),
            (36.76, 45.33, 10.871, 2.07, 0.451),
        ):
            prism(
                self,
                p.intersection(sh.box(-11, lo, 27, hi)),
                -0.74,
                peak,
                PALE,
                "paint",
                axis=0,
                ridge=ridge,
                rise=slope,
                roof=(147, 149, 140),
            )
        for a, b, h, col in (
            (-10, 3.2, 10.803, PALE),
            (3.2, 19.39, 9.141, WHITE),
            (19.39, 25, 6.093, BRICK),
        ):
            prism(
                self,
                p.intersection(sh.box(a, 45.33, b, 57)),
                -0.74,
                h,
                col,
                "brick" if col == BRICK else "paint",
                roof=SLATE,
            )
        for x, y, w, ang, n, levels in (
            (0, 0, 12.69, 0, 4, 3),
            (0, 36.41, 36.31, -math.pi / 2, 11, 3),
            (12.73, 0, 17.01, math.pi / 2, 5, 3),
            (12.602, 21.61, 15.94, math.pi / 2, 5, 3),
            (5.71, 17.192, 4.384, math.pi / 2, 1, 3),
            (23.56, 45.74, 8.106, math.pi / 2, 3, 2),
            (-0.72, 53.325, 8.11, math.pi, 3, 3),
            (-8.845, 53.54, 8.016, -math.pi / 2, 3, 3),
        ):
            self.angles.append((ang, x, y))
            for j in range(n):
                x = w * (j + 0.5) / n
                for i in range(levels):
                    if j == n // 2 and i == 0 and n % 2 and n != 3:
                        self.light(x, -0.121, 1.825, 2.42, 0.195, INK, 3)
                        self.box(x, -0.404, 2.39, 2.46, 0.902, 0.157, SLATE, "paint")
                    else:
                        self.light(x, 0.814 + i * 2.86, 1.821, 1.528, 0.241, WHITE, 3)
            for x in (0.236, w - 0.236):
                self.pole(x, -0.113, 0.052, -0.142, 2.87 * levels, SLATE)
            self.angles.pop()
        # Glazing on the curved end of the Back of the Walls stair tower.
        for a, b in self.edges[11:16]:
            v = b - a
            self.angles[1] = (math.atan2(v[1], v[0]), *a)
            for i in range(3):
                self.light(
                    np.linalg.norm(v) * 0.5,
                    i * 2.908 + 0.493,
                    1.164,
                    1.958,
                    0.07,
                    INK,
                    2,
                )

    def frontage(self):
        {
            "1314": self.almshouse,
            "1375": self.almshouse,
            "1381": self.shelter,
            "1403": self.shelter,
            "1458": self.garage,
            "1505": self.garage,
            "1316": self.notebeme,
            "1449": self.residence,
        }[self.n]()


def build(m, key):
    site = Court(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
