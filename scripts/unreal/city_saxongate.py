"""Saxongate and The Walls. See studies/city-pass/saxongate.json."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_orchardlane import Facade
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/saxongate.json").read_bytes())
KEYS = REPLACE = set(REGISTER)

WHITE = (228, 226, 211)
PALE = (205, 205, 195)
BUFF = (169, 148, 109)
RED = (180, 43, 62)
INK = (48, 51, 52)
EARTH = (128, 77, 60)
GLASS = (76, 91, 99)
SLATE = (77, 80, 82)
GREEN = (83, 97, 57)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


BRICK = (135, 76, 54)
BROWN = (94, 56, 35)
BLACK = (40, 34, 32)
GOLD = (181, 149, 101)
ROSE = (168, 49, 98)
MINT = (154, 183, 147)
DARK = (52, 52, 51)


class Row(Facade):
    def __init__(self, r, info):
        super().__init__(r, info)
        j = info["front"]
        a, b = self.edges[j]
        u = (b - a) / np.linalg.norm(b - a)
        self.angles[1] = (math.atan2(u[1], u[0]), *a)
        pts = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T
        self.w = np.linalg.norm(b - a)
        self.plan = sh.set_precision(sh.Polygon(pts), 0.001)

    def bollard(self, x, d):
        self.lathe(
            x,
            -d,
            [(0.128, -0.43), (0.132, 0.611), (0.098, 0.73), (0.028, 0.765)],
            (74, 72, 68),
            8,
        )
        self.box(x, -d, -0.38, 0.334, 0.332, 0.607, (95, 91, 84), "stone")

    def sign(self, x, z, w, h, col, text="", paint=WHITE):
        self.box(x, -0.119, z - h / 2, w, 0.259, h, col, "paint")
        if text:
            logo(self, text, x, 0.267, z, w * 0.819, h * 0.65, paint, None)

    def beam(self, a, b, z, t, w, d):
        self.poly(
            [
                (a - w * 0.5, -d, z),
                (a + w * 0.5, -d, z),
                (b + w * 0.5, -d, t),
                (b - w * 0.5, -d, t),
            ],
            BLACK,
            "paint",
        )

    def rail(self, x, d, w, z):
        for h in (0.169, 0.988):
            self.box(x, -d, z + h, w, 0.045, 0.05, INK)
        for u in np.linspace(x - w / 2, x + w / 2, 1 + round(w / 0.245)):
            self.panel(u, d + 0.03, z, 0.032, 0.997, INK)

    def walls(self):
        buff = (159, 127, 83)
        stone = (197, 171, 129)
        p = self.plan
        # Setbacks above the retained eastern block and within the lightwell.
        main = p.intersection(sh.box(2.365, -2, 39, 15.39))
        court = main.intersection(sh.box(12.61, 11.84, 20.91, 22))
        main = main - court
        north = (p - main).intersection(sh.box(-5, -1, 2.365, 15.39))
        lower = (p - main) - north
        front = lower.intersection(sh.box(21.161, 14.002, 38, 31))
        prism(self, front, -1.07, 11.11, EARTH, "brick")
        prism(self, (lower - court) - front, -1.136, 6.443, EARTH, "brick")
        prism(self, court, -1.351, 0.106, SLATE)
        prism(self, north, -1.17, 11.113, EARTH, "brick")
        prism(self, main, -1.18, 9.864, buff, "brick")
        prism(self, main, 9.862, self.h, stone, "brick", roof=SLATE)
        self.box(18.037, -0.056, 9.782, 31.222, 0.133, 0.143, (130, 100, 77))
        self.walls_bays(2.5, 33.92, 11, False)
        self.angles.append((math.atan2(0.0 + 14.1, -0.189), 34.094, 0))
        self.walls_bays(0.031, 14.09, 6, True)
        self.box(12.005, -0.051, -0.236, 4.074, 0.188, 3.662, INK)
        self.light(11.358, 0.047, 2.508, 2.984, 0.163, INK)
        self.box(13.171, -0.195, -0.138, 1.614, 0.235, 3.486, (171, 23, 35), "paint")
        logo(self, "THE WALLS", 13.171, 0.327, 1.414, 1.43, 0.185, WHITE, None)
        logo(self, "24", 13.171, 0.33, 1.079, 0.681, 0.183, WHITE, None)
        self.box(12.011, -0.101, 3.343, 4.037, 0.368, 0.135, WHITE)
        self.box(-0.041, -0.213, 9.107, 0.069, 1.351, 2.127, INK, "paint")
        for x in (3.352, 5.456, 7.874):
            for off in (-0.369, 0.369):
                self.box(x + off, -1.072, -0.387, 0.058, 0.062, 1.003, DARK)
            self.box(x, -1.072, 0.579, 0.791, 0.06, 0.054, DARK)
        self.lamp(0.792, 1.293)
        self.pole(-0.172, -0.765, 0.044, -0.34, 2.928, INK)
        self.ring(-0.171, -0.829, 2.702, 0.01, 0.318, (176, 36, 32))
        self.panel(-0.171, 0.853, 2.639, 0.455, 0.123, WHITE)
        self.angles.pop()
        for i in range(6):
            for k in range(3):
                self.angles.append((math.pi / 2, 33.75, 15.477))
                self.light(
                    i * 1.712 + 0.755, k * 3.331 + 0.847, 1.09, 1.558, 0.158, PALE
                )
                self.angles.pop()

    def walls_bays(self, a, b, num, gate):
        w = b - a
        for i in range(num):
            x = a + w * (i + 0.5) / num
            if gate and i in (2, 4):
                self.panel(x, 0.079, 10.402, 0.953, 5.383, (171, 145, 111), "brick")
                self.panel(x, 0.096, 10.484, 0.872, 5.245, (197, 171, 129), "brick")
            else:
                self.panel(x, 0.079, 10.389, 1.027, 5.447, INK)
                self.light(x, 10.482, 0.888, 2.376, 0.091, INK, 1)
                self.light(x, 13.261, 0.888, 2.407, 0.091, INK, 1)
            for k in range(3):
                if gate and k == 0 and i >= 4:
                    continue
                z = k * 3.169 + 0.847
                blind = i == (1 if k == 2 else 2) if gate else (i + 3 * k) % 9 == 1
                if blind:
                    self.panel(x, 0.079, z, 1.007, 1.697, (182, 149, 109), "brick")
                elif k == 0 and gate and i == 1:
                    self.panel(x, 0.078, 0.372, 1.684, 2.677, (62, 83, 125))
                else:
                    self.light(x, z, 0.998, 1.691, 0.077, INK, 1)

    def gate(self):
        p = self.plan
        yard = sh.box(9.816, 10.113, 17.692, 23.843)
        main = (p - yard).intersection(sh.box(3.18, 1.521, 27, 32))
        # Ground-level path through to courtyard.
        low = p.intersection(sh.box(-1, 1.521, 3.182, 32))
        passage = sh.box(10.429, 1.52, 13.926, 10.148)
        prism(self, p - sh.union_all([low, main]), -1.291, 0.061, SLATE)
        prism(self, main - passage, -1.115, 3.441, BRICK, "brick")
        front = main.intersection(sh.box(-3, 0, 30, 3.777))
        prism(self, main - front, 3.438, self.h, (178, 144, 96), "brick", roof=DARK)
        prism(self, front, 3.439, 10.789, (178, 144, 96), "brick", roof=DARK)
        prism(self, low, -1.083, 3.441, BRICK, "brick")
        prism(self, low, 3.438, 10.789, (184, 151, 101), "brick")
        self.box(12.287, 1.421, 3.172, 3.341, 0.503, 10.784, BRICK, "brick")
        self.box(12.22, 1.276, 3.249, 23.867, 0.675, 0.646, (207, 191, 155), "paint")
        self.panel(12.175, -1.033, 1.648, 3.433, 0.068, INK)
        for x in np.arange(10.511, 13.917, 0.177):
            self.panel(x, -0.987, 0.082, 0.044, 3.109, DARK)
        logo(self, "SAXONGATE", 12.286, -0.897, 3.537, 3.884, 0.486, INK, None)
        self.light(12.283, 4.033, 1.699, 6.105, -1.026, INK, 1)
        for z in (5.344, 6.135, 7.71, 8.192):
            self.panel(12.283, -0.911, z, 1.682, 0.244, INK)
        self.light(12.283, 10.696, 1.422, 1.946, -1.065, INK, 1)
        for side in (-1, 1):
            for z in (1.297, 2.419, 4.297, 6.769, 9.675):
                self.panel(
                    12.231 + side * 6.832, -1.487, z, 9.975, 0.11, EARTH, "brick"
                )
            for i in range(4):
                x = 12.216 + side * (2.487 + 2.124 * i)
                if i > 0:
                    self.light(x, 0.89, 1.253, 1.361, -1.459, INK, 1)
                else:
                    self.light(x, 0.141, 1.231, 2.136, -1.449, INK, 1)
                for k in range(2):
                    self.light(x, 4.674 + 3.09 * k, 1.127, 1.632, -1.424, INK, 1)
                if i < 2:
                    self.poly(
                        [
                            (x - 0.121, -1.531, 2.314),
                            (x - 0.121, -0.921, 3.309),
                            (x - 0.121, -1.521, 3.303),
                        ],
                        PALE,
                        "paint",
                    )
        self.box(12.139, 0.357, -0.307, 17.433, 0.352, 0.698, EARTH, "brick")
        self.rail(12.139, -0.335, 17.433, 0.379)
        for x in (1.784, 10.428, 21.132):
            self.pole(x, 2.251, 0.075, -0.661, 0.939, INK, 8)
            self.box(x, 2.251, 0.792, 0.157, 0.156, 0.063, (141, 57, 49))
        self.angles.append((math.pi / 2, 9.816, 10.113))
        for i in range(5):
            for k in range(3):
                self.light(
                    1.38 + i * 2.66, 1.477 + k * 3.133, 1.316, 1.139, 0.067, INK, 1
                )
        self.angles.pop()
        self.angles.append((-math.pi / 2, 17.692, 23.843))
        for i in range(5):
            for k in range(3):
                self.light(
                    1.38 + i * 2.66, 1.477 + k * 3.133, 1.316, 1.139, 0.067, INK, 1
                )
        self.angles.pop()

    def north(self):
        p = self.plan
        main = p.intersection(sh.box(1.84, 1.392, 11, 31.47)) - sh.box(
            -1, 11.764, 5.844, 19.765
        )
        prism(self, p - main, -0.927, 0.074, SLATE)
        prism(self, main, -1.016, self.h, EARTH, "brick")
        self.box(5.974, 1.379, self.h - 0.137, 8.224, 0.191, 0.153, DARK)
        for x in (3.342, 5.95, 8.49):
            self.panel(x, -1.329, 1.543, 1.871, 7.977, (98, 91, 82), "brick")
            for k in range(3):
                self.light(x, 1.025 + 3.407 * k, 1.847, 1.711, -1.272, WHITE, 3)
        self.box(9.809, 1.253, 0.028, 0.115, 0.246, 10.774, INK)

    def frontage(self):
        {"2363": self.walls, "2677": self.gate, "2733": self.north}[self.n]()


def build(m, key):
    site = Row(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
