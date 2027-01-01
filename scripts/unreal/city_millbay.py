"""Millbank Wharf, survey folds and office-facing elevations."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/millbay.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (154, 82, 56)
TEAL = (62, 76, 76)


class Mill(Row):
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

    def door(self, x, col, h=2.137, w=0.994):
        self.panel(x, 0.053, -0.178, w, h + 0.178, INK)
        self.panel(x, 0.073, 0.027, w - 0.11, h - 0.069, col)
        self.box(x - w * 0.331, -0.115, 0.888, 0.124, 0.074, 0.042, SLATE)

    def lamp(self, x, z):
        self.box(x, -0.12, z, 0.405, 0.242, 0.254, INK)
        self.box(x, -0.263, z + 0.051, 0.355, 0.062, 0.162, PALE)

    def ridge(self, x, y, h, length, across=False):
        a, b = (length, 0.189) if across else (0.189, length)
        self.box(x, y, h - 0.053, a, b, 0.09, (145, 147, 143))

    def rib(self, x, a, b, z, s, w, c):
        self.poly(
            [
                (x, a, z),
                (x + w, a, z),
                (x + w, b, z + s * (b - a)),
                (x, b, z + s * (b - a)),
            ],
            c,
            "paint",
        )

    def loading(self, x, w, h):
        self.panel(x, 0.063, -0.4, w + 0.277, h + 0.587, INK)
        self.panel(x, 0.081, -0.31, w, h + 0.31, (89, 91, 86))
        for z in np.arange(0.055, h, 0.268):
            self.panel(x, 0.096, z, w, 0.041, SLATE)
        self.box(x, -0.121, h - 0.02, w + 0.379, 0.27, 0.188, INK)

    def link(self):
        prism(
            self,
            self.plan,
            -0.88,
            self.h,
            WHITE,
            "paint",
            axis=1,
            ridge=4.94,
            rise=0.594,
            roof=(156, 160, 157),
        )
        self.ridge(10.75, 4.94, self.h, 21.45, True)
        for x in [1.6, 5.4, 9.2, 13.0, 16.8, 19.41]:
            self.rib(x, 1.1, 3.84, 5.676, 0.594, 0.735, (135, 144, 143))
            self.rib(x, 6.15, 8.37, 7.252, -0.594, 0.735, (183, 188, 183))
        for i in [2, 6]:
            w = self.face(i)
            self.panel(w / 2, 0.044, 5.612, 2.216, 0.592, INK)
            for j in range(6):
                self.panel(w / 2, 0.063, 5.616 + j * 0.099, 2.216, 0.045, SLATE)
            for x in (0.226, w - 0.226):
                self.box(x, -0.046, -0.46, 0.095, 0.179, 4.834, PALE)
            self.box(w / 2, -0.019, 0.034, w, 0.117, 0.326, (137, 141, 140))
            self.angles.pop()
        self.face(2)
        self.panel(2.062, 0.104, -0.27, 1.182, 2.452, INK)
        self.panel(2.062, 0.122, 0.012, 1.08, 2.074, SLATE)
        self.angles.pop()

    def counter(self):
        prism(
            self,
            self.plan,
            -0.848,
            self.h,
            WHITE,
            "paint",
            ridge=10.22,
            rise=0.301,
            roof=(218, 217, 206),
        )
        self.ridge(10.22, 9.423, self.h, 18.78)
        for u in [12.51, 13.45, 14.39, 15.33]:
            self.poly(
                [
                    (x, y, self.h + 0.036 - 0.301 * (x - 10.22))
                    for x, y in [
                        (u, 10.53),
                        (u + 0.891, 10.53),
                        (u + 0.891, 13.146),
                        (u, 13.146),
                    ]
                ],
                (143, 148, 147),
                "paint",
            )
        for index in (0, 2):
            w = self.face(index)
            self.panel(w / 2, 0.029, -0.417, w, 0.959, (183, 183, 170))
            for x in np.arange(0.269, w, 0.438):
                self.panel(x, 0.036, 0.574, 0.025, 4.511, (191, 191, 183))
            self.box(0.163, -0.04, 0.037, 0.103, 0.125, 5.335, (156, 156, 146))
            self.angles.pop()
        w = self.face(3)
        self.panel(w / 2, 0.021, -0.446, w, 2.758, CLAY, "brick")
        self.box(w / 2, -0.084, 5.274, w, 0.223, 0.191, (180, 48, 45))
        for x in np.arange(0.119, w, 0.248):
            self.panel(x, 0.024, 2.323, 0.033, 2.947, (188, 192, 190))
        self.light(1.835, 1.023, 2.16, 1.028, n=3)
        self.door(3.763, (68, 98, 146), 2.127, 1.131)
        self.light(6.723, 0.045, 4.332, 2.316, n=4)
        self.sign(6.347, 2.597, 5.264, 0.395, (193, 46, 55), "WELCOME")
        self.sign(6.243, 4.202, 7.391, 1.583, (195, 46, 59), "ELLIOTTS")
        self.panel(13.727, 0.121, -0.395, 10.218, 3.889, (78, 81, 82))
        for x in np.arange(8.659, 18.814, 0.219):
            self.panel(x, 0.141, -0.322, 0.026, 3.83, (104, 108, 105))
        for x in (0.182, 18.677):
            self.box(x, -0.142, -0.376, 0.112, 0.169, 5.716, SLATE)
        self.lamp(0.384, 4.414)
        self.angles.pop()

    def shed(self):
        a, b = 17.59, 31.96
        for end, begin, crest, ridge, slope, roof in [
            (a, -5, 7.434, 9.26, 0.303, (115, 110, 100)),
            (b, a, 7.022, 24.69, 0.299, (103, 100, 95)),
            (45, b, 4.848, 31.879, 0.144, (119, 116, 105)),
        ]:
            prism(
                self,
                self.plan.intersection(sh.box(begin, -1, end, 45)),
                -0.834,
                crest,
                CLAY,
                "brick",
                ridge=ridge,
                rise=slope,
                roof=roof,
            )
        for x, y, h, l in [
            (9.26, 14.245, 7.434, 28.456),
            (24.69, 13.687, 7.022, 27.517),
        ]:
            self.ridge(x, y, h, l)
            for t in (2.1, 6.68, 11.26, 15.84, 20.42, 25):
                for side in (1, -1):
                    y = t + side * 0.213
                    self.poly(
                        [
                            (
                                x + u,
                                y + v,
                                h + 0.045 - (0.303 if x < 12 else 0.299) * abs(u),
                            )
                            for u, v in [
                                (-5 * side, 0),
                                (-2 * side, 0),
                                (-2 * side, 1.529),
                                (-5 * side, 1.529),
                            ]
                        ],
                        (162, 162, 145),
                        "paint",
                    )
        w = self.face(2)
        self.panel(w / 2, 0.042, 2.915, w, 1.666, (67, 99, 104))
        for x in np.arange(0.145, w, 0.238):
            self.panel(x, 0.056, 2.962, 0.046, 1.558, (56, 83, 90))
        self.box(w / 2, -0.077, 4.483, w, 0.237, 0.165, SLATE)
        self.loading(16.76, 5.667, 3.162)
        self.loading(22.87, 4.631, 3.127)
        self.door(7.616, WHITE)
        self.door(11.629, PALE)
        for x in (0.544, 8.956, 25.869, 27.58, 29.261):
            self.box(x, -0.128, -0.466, 0.14, 0.205, 4.579, PALE)
        for x in (10.297, 26.579):
            self.lamp(x, 3.853)
        self.angles.pop()
        self.box(15.95, -0.03, 0.036, 31.9, 0.151, 0.545, (121, 115, 107))
        for x in (1.083, 9.226, 17.541, 24.711, 31.543):
            self.box(x, -0.059, -0.466, 0.144, 0.193, 4.891, SLATE)
        for x in (9.2, 24.727):
            self.panel(x, 0.06, 5.583, 2.534, 0.659, (96, 95, 90))
        self.face(5)
        for x in np.arange(0.746, 31.52, 5.762):
            self.box(x, -0.058, -0.458, 0.331, 0.18, 4.077, (145, 87, 61), "brick")
        self.angles.pop()

    def office(self):
        old = self.plan.intersection(sh.box(-2, -1, 12.302, 9))
        prism(
            self,
            old,
            -0.874,
            self.h,
            (210, 197, 171),
            "paint",
            axis=1,
            ridge=3.63,
            rise=0.543,
            roof=(96, 91, 80),
        )
        self.ridge(6.982, 3.63, self.h, 10.533, True)
        body = self.plan - old
        prism(self, body, -0.853, 6.236, (157, 105, 80), "brick", roof=(154, 151, 144))
        self.box(12.011, 3.232, 6.208, 0.486, 0.716, 3.038, CLAY, "brick")
        self.box(12.011, 3.232, 9.213, 0.542, 0.817, 0.147, SLATE)
        for i, axes in [(0, 2), (1, 5), (2, 8), (3, 1), (4, 5), (5, 4), (6, 6)]:
            w = self.face(i)
            if i in (2, 3, 4, 5, 6):
                self.box(w / 2, -0.039, 6.137, w, 0.208, 0.194, PALE)
            self.box(w / 2, -0.046, 2.89, w, 0.121, 0.143, WHITE)
            for j in range(axes):
                x = w * (j + 0.5) / axes
                if i == 1 and j == 3:
                    x = 10.954
                l = 1.897 if (i == 1 and j == 3) else min(2.141, w / axes - 0.78)
                self.light(x, 3.934, l, 1.322, n=3)
                if (i == 1 and j == 2) or (i == 4 and j == 1):
                    self.panel(x, 0.032, -0.112, 2.724, 3.092, INK)
                    self.light(x, 0.038, 2.127, 2.455, 0.094, PALE)
                    self.box(x, -0.197, 2.794, 2.86, 0.589, 0.137, WHITE)
                else:
                    self.light(x, 1.044, l, 1.377, n=3)
            for x in (0.186, w - 0.186):
                self.box(x, -0.117, -0.388, 0.107, 0.166, 6.454, SLATE)
            self.angles.pop()


def build(m, key):
    site = Mill(rows()[key], REGISTER[key])
    {"4328": site.link, "4374": site.counter, "4476": site.shed, "4367": site.office}[
        site.n
    ]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
