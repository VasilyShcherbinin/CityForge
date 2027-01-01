"""Former Olleco yard on Royal Crescent Road, existing buildings on the survey date."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/olleco.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (154, 82, 56)
TEAL = (62, 76, 76)


class Works(Row):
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

    def low(self):
        prism(self, self.plan, -0.956, self.h, CLAY, "brick", roof=(78, 72, 63))
        for i in range(6):
            w = self.face(i)
            self.box(w / 2, -0.029, 3.039, w + 0.044, 0.125, 0.161, SLATE)
            if i == 4:
                self.panel(w * 0.5, 0.025, -0.76, w, 2.061, (142, 110, 98), "brick")
                for x in (1.147, 8.583, 15.729):
                    self.box(
                        x, -0.042, -0.405, 0.131, 0.093, 3.466, (136, 79, 61), "brick"
                    )
            if i in (0, 2):
                self.box(w * 0.5, -0.094, 2.836, w + 0.061, 0.238, 0.152, PALE)
                for x in (w * 0.072, w * 0.944):
                    self.box(x, -0.104, -0.116, 0.093, 0.142, 3.048, INK)
                self.light(w * 0.672, 0.979, 1.628, 1.39, 0.074, WHITE, 3)
                self.door(w * 0.361, TEAL)
                self.lamp(w * 0.352, 2.469)
                if i == 0:
                    self.light(2.191, 0.836, 1.559, 1.455, 0.073, WHITE, 2)
                    self.light(6.661, 0.977, 1.238, 1.39, 0.074, WHITE, 2)
                else:
                    self.box(w * 0.366, -0.365, 2.339, 1.942, 0.79, 0.10, SLATE)
            self.angles.pop()

    def warehouse(self):
        # West-to-east local x. Main pitch and old gable profiles from EA.
        back = sh.box(-2, -3, 12.59, 22)
        p = self.plan.intersection(back)
        prism(
            self,
            p,
            -0.914,
            self.h,
            CLAY,
            "brick",
            axis=1,
            ridge=8.60,
            rise=0.199,
            roof=(99, 102, 100),
        )
        for x in (2.245, 6.232, 10.041):
            for a, b in ((2.158, 7.983), (9.18, 15.648)):
                self.poly(
                    [
                        (i, j, self.h + 0.031 - 0.199 * abs(j - 8.60))
                        for i, j in (
                            (x - 0.441, a),
                            (x + 0.441, a),
                            (x + 0.441, b),
                            (x - 0.441, b),
                        )
                    ],
                    (123, 153, 152),
                    "glass",
                )
        for lo, ridge, hi in (
            (-2.13, 1.102, 4.426),
            (4.426, 7.762, 11.128),
            (11.128, 14.506, 20),
        ):
            p = self.plan.intersection(sh.box(12.59, lo, 29, hi))
            prism(
                self,
                p,
                -0.906,
                6.656,
                (146, 76, 55),
                "brick",
                axis=1,
                ridge=ridge,
                rise=0.542,
                roof=(78, 75, 74),
            )
            self.poly(
                [
                    (x, y, 6.69 - 0.542 * abs(y - ridge))
                    for x, y in (
                        (13.076, ridge + 0.22),
                        (23.73, ridge + 0.22),
                        (23.73, ridge + 2.076),
                        (13.076, ridge + 2.076),
                    )
                ],
                (112, 133, 135),
                "glass",
            )
            self.box(18.32, ridge, 6.653, 11.502, 0.145, 0.092, SLATE)
        w = self.face(5)
        self.panel(w * 0.5, 0.021, -0.707, w, 2.113, (145, 108, 94), "brick")
        self.angles.pop()
        w = self.face(6)
        self.panel(w * 0.5, 0.021, -0.707, w, 2.113, (145, 108, 94), "brick")
        for x in (0.994, 4.831, 7.672, 11.74, 14.789):
            self.panel(x, 0.069, 2.541, 1.746, 1.471, WHITE)
            self.box(x, -0.067, 2.475, 1.863, 0.187, 0.083, (87, 82, 75))
        for x in (3.43, 10.233, 17.037):
            self.box(x, -0.136, -0.471, 0.143, 0.142, 5.374, INK)
            self.box(x, -0.136, 4.433, 0.255, 0.174, 0.352, SLATE)
        for x in (1.63, 7.94, 15.146):
            self.lamp(x, 4.103)
        self.angles.pop()
        w = self.face(0)
        self.door(w - 0.974, WHITE, 2.617)
        for x in (3.434, 7.808, 12.479):
            self.light(x, 1.336, 1.25, 1.637, 0.076, TEAL, 3)
            self.lamp(x, 4.166)
        self.angles.pop()
        for i in (1, 7):
            w = self.face(i)
            x0 = 0 if i == 1 else w - 12.69
            self.panel(x0 + 6.287, 0.034, -0.274, 12.49, 6.133, INK)
            self.box(x0 + 6.284, -0.132, 5.385, 12.633, 0.308, 0.656, (118, 118, 111))
            for x in np.linspace(x0 + 0.087, x0 + 12.523, 55):
                self.box(x, -0.294, 5.411, 0.056, 0.073, 0.627, (81, 79, 71))
            for j in range(3):
                x = x0 + 2.127 + j * 4.122
                self.panel(
                    x,
                    0.072,
                    -0.167,
                    3.929,
                    5.26,
                    (144 + j * 6, 145 + j * 5, 144 + j * 4),
                )
                for z in np.linspace(0.063, 5, 28):
                    self.panel(x, 0.094, z, 3.876, 0.026, (105, 110, 110))
                self.box(x, -0.149, 4.956, 3.975, 0.272, 0.329, SLATE)
            for j in range(4):
                self.box(
                    x0 + 0.109 + j * 4.117, -0.155, -0.225, 0.161, 0.317, 5.553, TEAL
                )
            if i == 7:
                self.door(9.449, (113, 105, 92), 3.736, 2.588)
                self.door(4.776, WHITE, 2.055, 0.96)
                self.lamp(8.449, 4.43)
            self.angles.pop()
        w = self.face(3)
        self.door(w * 0.56, (139, 86, 82), 3.466, 3.494)
        self.box(w * 0.56, -0.116, 3.551, 3.954, 0.266, 0.148, INK)
        self.angles.pop()

    def office(self):
        prism(
            self, self.plan, -0.677, 2.598, (141, 84, 61), "brick", roof=(102, 78, 56)
        )
        # The outer planes of the two intersecting hips cover the whole
        # T including the three splayed faces. Ridge offsets follow EA.
        tile = (134, 82, 56)
        main = [
            (-0.145, -0.154, 2.638),
            (21.061, -0.154, 2.638),
            (21.061, 7.318, 2.638),
            (-0.145, 7.318, 2.638),
        ]
        a = (3.476, 3.912, self.h)
        b = (17.661, 3.912, self.h)
        for vertices in (
            (main[0], main[1], b, a),
            (main[1], main[2], b),
            (main[2], main[3], a, b),
            (main[3], main[0], a),
        ):
            self.poly(vertices, tile, "tile")
        self.box(10.571, 3.912, 4.078, 14.251, 0.156, 0.12, (151, 91, 64), "tile")
        l = (10.761, 4.96, 2.612)
        r = (17.321, 4.96, 2.612)
        base = [
            l,
            r,
            (17.321, 10.751, 2.612),
            (15.546, 12.453, 2.612),
            (12.768, 12.453, 2.612),
            (10.774, 10.827, 2.612),
        ]
        a = (14.16, 4.311, 3.838)
        b = (14.16, 9.59, 3.838)
        self.poly([r, base[2], b, a], tile, "tile")
        self.poly([base[-1], l, a, b], tile, "tile")
        for j in (2, 3, 4):
            self.poly([base[j], base[j + 1], b], tile, "tile")
        self.box(14.16, 7.054, 3.817, 0.129, 5.129, 0.112, CLAY, "tile")
        for i in range(10):
            w = self.face(i)
            self.box(w * 0.5, -0.069, 2.511, w + 0.043, 0.178, 0.167, WHITE)
            self.box(w * 0.5, -0.166, 2.586, w + 0.08, 0.115, 0.095, PALE)
            if i in (3, 4, 5, 6, 7):
                self.light(w * 0.5, 0.699, w - 0.359, 1.612, 0.082, WHITE, 3)
                self.box(w * 0.5, -0.144, 0.585, w - 0.212, 0.332, 0.113, (92, 78, 69))
                self.box(0.059, -0.085, -0.044, 0.079, 0.058, 2.624, PALE)
            elif i in (1, 8):
                for x in np.arange(1.611, w - 0.68, 3.627):
                    self.light(x, 1.156, 1.779, 1.113, 0.064, PALE, 2)
                if i == 8:
                    self.panel(w - 1.461, 0.056, 0.021, 2.356, 2.316, (96, 69, 61))
                    self.door(w - 1.46, PALE)
                    self.panel(w - 1.46, 0.099, 0.884, 0.707, 1.014, TEAL)
                    self.box(w - 1.422, -0.328, 2.359, 2.304, 0.68, 0.133, WHITE)
                self.box(0.176, -0.104, -0.291, 0.097, 0.099, 2.899, WHITE)
            elif i == 2:
                self.light(w * 0.56, 1.494, 1.645, 0.703, 0.078, WHITE, 2)
            self.angles.pop()

    def portable(self):
        prism(self, self.plan, -0.741, self.h, (202, 201, 193), roof=(128, 124, 114))
        for i in range(4):
            w = self.face(i)
            self.box(w * 0.5, -0.042, 2.764, w + 0.058, 0.161, 0.194, (221, 217, 206))
            self.box(w * 0.5, -0.104, 2.632, w + 0.094, 0.129, 0.087, SLATE)
            if i in (0, 1):
                for x in np.arange(0.086, w, 1.189):
                    self.box(x, -0.009, 0.052, 0.042, 0.044, 2.598, (174, 171, 164))
                self.box(w - 0.113, -0.081, -0.021, 0.077, 0.103, 2.728, INK)
                self.box(w * 0.5, -0.095, 2.523, w + 0.048, 0.065, 0.064, INK)
                if i == 1:
                    for x in (0.869, 2.398):
                        for f in (x - 0.549, x + 0.549):
                            self.box(f, -0.101, 0.645, 0.038, 0.142, 1.648, SLATE)
                        self.light(x, 0.677, 1.109, 1.532, 0.062, PALE, 2)
                        for x1 in np.linspace(x - 0.575, x + 0.575, 10):
                            self.box(x1, -0.146, 0.591, 0.019, 0.046, 1.711, SLATE)
                        for z in np.linspace(0.612, 2.291, 9):
                            self.box(x, -0.142, z, 1.169, 0.045, 0.024, SLATE)
                    self.lamp(w - 0.511, 2.709)
                else:
                    for x in (1.419, 4.044, 8.922, 15.133):
                        self.light(x, 0.821, 1.426, 1.277, 0.056, PALE, 2)
                    self.door(11.929, WHITE)
            self.angles.pop()


def build(m, key):
    site = Works(rows()[key], REGISTER[key])
    {
        "2239": site.low,
        "2302": site.warehouse,
        "2396": site.office,
        "2399": site.portable,
    }[site.n]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
