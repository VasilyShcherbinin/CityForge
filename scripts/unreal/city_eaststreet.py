"""East Street at the former shopping centre. See studies/city-pass/eaststreet.json."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_orchardlane import Facade
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/eaststreet.json").read_bytes())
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

    def broadway(self):
        p = self.plan
        east = p.intersection(sh.box(-1, -1, 6.017, 30))
        rear = east.intersection(sh.box(-1, 7.85, 7, 27))
        prism(self, rear, -1.187, 4.704, BRICK, "brick")
        prism(
            self,
            east - rear,
            -1.187,
            8.434,
            BRICK,
            "brick",
            axis=1,
            ridge=3.785,
            rise=0.327,
        )
        cinema = (p - east).intersection(sh.box(5, 4.11, 17, 29))
        prism(
            self,
            cinema,
            -1.185,
            self.h,
            PALE,
            "paint",
            axis=0,
            ridge=10.571,
            rise=0.491,
        )
        prism(self, (p - east) - cinema, -1.185, 7.526, PALE, "paint")
        self.box(10.849, 2.986, 7.52, 9.61, 3.537, 2.534, (177, 175, 168))
        self.box(10.849, 2.986, 10.037, 9.833, 3.679, 0.104, INK)
        self.panel(10.976, 0.019, -0.43, 9.94, 8.454, (212, 211, 203))
        for a, b in ((0, 6.014), (6.014, 15.913)):
            x = (a + b) / 2
            self.box(x, -0.066, 6.968, b - a, 0.282, 0.96, (184, 181, 169), "paint")
            for z in (6.947, 7.906, 3.512):
                self.box(x, -0.122, z, b - a, 0.338, 0.116, PALE, "paint")
            for t, v in pairwise(np.linspace(0, math.pi, 16)):
                self.poly(
                    [
                        (x, -0.199, 7.919),
                        (x + 1.097 * math.cos(t), -0.199, 7.919 + 0.487 * math.sin(t)),
                        (x + 1.097 * math.cos(v), -0.199, 7.919 + 0.487 * math.sin(v)),
                    ],
                    PALE,
                    "paint",
                )
        for x in (0.199, 3.066, 5.912, 8.958, 12.873, 15.711):
            self.box(x, -0.081, 6.91, 0.211, 0.314, 1.316, WHITE, "paint")
            self.lathe(
                x, -0.075, [(0.082, 8.23), (0.134, 8.315), (0.018, 8.413)], PALE, 8
            )
        for x, w, trim in (
            (1.547, 1.472, BLACK),
            (4.43, 1.472, BLACK),
            (7.883, 1.79, WHITE),
            (10.981, 0.798, WHITE),
            (13.949, 1.79, WHITE),
        ):
            self.light(
                x, 4.418, w, 1.793, 0.067, trim, 3 if w > 1.7 else 2 if w > 1 else 1
            )
            for t, v in pairwise(np.linspace(0, math.pi, 13)):
                self.poly(
                    [
                        (x, -0.066, 6.194),
                        (
                            x + w * 0.501 * math.cos(t),
                            -0.066,
                            6.194 + 0.177 * math.sin(t),
                        ),
                        (
                            x + w * 0.501 * math.cos(v),
                            -0.066,
                            6.194 + 0.177 * math.sin(v),
                        ),
                    ],
                    trim,
                    "paint",
                )
        self.sign(2.986, 3.089, 5.692, 0.894, BLACK, "WHITWORTH")
        self.light(2.974, 0.213, 5.429, 2.423, 0.086, BLACK, 4)
        self.sign(10.271, 2.895, 8.267, 1.217, ROSE)
        self.panel(10.351, 0.256, 2.432, 2.214, 0.881, PALE)
        self.light(10.251, 0.073, 8.083, 2.311, 0.081, SLATE, 6)
        for z in np.arange(0.186, 2.324, 0.172):
            self.panel(10.251, 0.158, z, 8.081, 0.035, PALE)
        self.panel(15.023, 0.063, 0.071, 1.073, 2.362, WHITE)
        self.panel(15.023, 0.077, 1.602, 0.476, 0.153, INK)
        for x in (0.183, 6.046, 15.792):
            self.box(x, -0.159, -0.333, 0.213, 0.362, 4.502, WHITE, "paint")

    def tattoo(self):
        p = self.plan
        yard = p.intersection(sh.box(-2, 15.54, 9, 26))
        prism(self, yard, -0.85, 2.957, EARTH, "brick")
        front = (p - yard).intersection(sh.box(-2, -1, 9, 7.225))
        prism(self, (p - yard) - front, -1, 6.118, EARTH, "brick")
        prism(self, front, -1, self.h, BRICK, "brick")
        self.light(3.198, 4.331, 3.893, 1.414, 0.129, WHITE, 6)
        self.box(3.198, -0.075, 5.727, 4.149, 0.272, 0.127, PALE)
        self.sign(2.971, 3.462, 5.917, 1.182, INK, "BAMBOO TATTOO", GOLD)
        self.box(3.777, -0.039, 0.041, 4.368, 0.187, 2.951, BLACK)
        self.light(3.69, 0.139, 3.916, 1.952, 0.176, MINT, 3)
        self.panel(4.556, 0.216, 0.31, 1.682, 0.209, MINT)
        for z in np.arange(2.155, 2.895, 0.068):
            self.panel(3.69, 0.204, z, 3.912, 0.018, SLATE)
        self.panel(0.766, 0.074, 0.065, 1.023, 2.263, BROWN)
        self.panel(0.766, 0.092, 2.053, 0.951, 0.568, GLASS, "glass")
        self.bollard(4.721, 1.329)

    def anchor(self):
        p = self.plan
        mid = self.w / 2
        rear = p.intersection(sh.box(-1, 13.6, 7, 22))
        prism(self, rear, -1.02, 5.191, EARTH, "brick")
        prism(
            self,
            p - rear,
            -1.02,
            self.h,
            (206, 200, 185),
            "paint",
            axis=0,
            ridge=mid,
            rise=0.914,
            roof=(104, 70, 59),
        )
        self.box(mid, -0.147, 5.699, self.w, 0.319, 2.932, (209, 203, 188), "paint")
        self.box(mid, -0.272, 8.443, self.w, 0.664, 0.236, BLACK, "paint")
        self.poly(
            [(0, -0.549, 8.58), (self.w, -0.549, 8.58), (mid, -0.549, self.h)],
            WHITE,
            "paint",
        )
        for x in np.linspace(0.127, self.w - 0.127, 12):
            self.beam(x, x, 3.421, 5.72, 0.107, 0.055)
            self.beam(x, x, 5.83, 8.494, 0.143, 0.322)
            self.beam(x, x, 8.598, self.h - abs(x - mid) * 0.886, 0.143, 0.557)
        self.beam(0.081, mid, 8.504, 10.974, 0.282, 0.575)
        self.beam(self.w - 0.081, mid, 8.504, 10.974, 0.282, 0.575)
        self.beam(0, 1.002, 8.217, 6.223, 0.176, 0.334)
        self.beam(self.w, self.w - 1.002, 8.217, 6.223, 0.176, 0.334)
        self.light(mid, 6.689, 2.397, 1.344, 0.35, PALE, 4)
        self.box(mid, -0.219, 3.884, 2.209, 0.481, 1.612, BLACK, "paint")
        self.light(mid, 4.018, 1.83, 1.407, 0.472, PALE, 3)
        for z in np.arange(4.141, 5.382, 0.173):
            self.panel(mid, 0.526, z, 1.728, 0.019, DARK)
        self.box(mid, -0.19, 5.611, self.w, 0.573, 0.224, BLACK, "paint")
        self.sign(mid, 3.174, self.w, 0.82, BLACK)
        for x in (0.411, self.w - 0.411):
            self.box(x, -0.127, -0.79, 0.734, 0.465, 3.57, EARTH, "brick")
            self.box(x, -0.13, 2.525, 0.832, 0.498, 0.226, BROWN, "paint")
        self.panel(mid, 0.043, -0.11, 3.478, 2.864, (64, 45, 33))
        self.panel(mid + 0.509, 0.09, 0.066, 1.737, 2.334, (125, 83, 47))
        for x in (1.245, mid, 3.731):
            self.box(x, -0.331, 3.723, 0.056, 0.617, 0.052, BLACK)
            self.box(x, -0.625, 3.574, 0.271, 0.173, 0.149, GOLD)
        self.bollard(2.669, 1.383)

    def store(self):
        prism(self, self.plan, -1.127, self.h, BRICK, "brick")
        for k in (0, 1):
            for x in (1.202, 3.381):
                self.light(x, 4.118 + 3.116 * k, 1.271, 1.738, 0.087, PALE, 1)
        self.sign(
            2.343, 3.023, 4.451, 0.936, (213, 182, 63), "ABS LOCAL", (52, 114, 61)
        )
        self.light(2.361, 0.162, 4.061, 2.436, 0.086, BLACK, 4)
        for x in (0.761, 1.697, 3.859):
            self.panel(x, 0.182, 0.973, 0.691, 0.535, (155, 180, 161))
        self.box(0.219, -0.191, -0.336, 0.131, 0.361, 2.783, (206, 170, 54))
        self.pole(0.742, -1.926, 0.075, -0.532, 1.031, INK)
        self.box(0.742, -1.926, 0.763, 0.159, 0.15, 0.085, WHITE)
        self.box(self.w * 0.5, -0.051, self.h - 0.011, self.w, 0.213, 0.08, INK)

    def restaurants(self):
        p = self.plan
        upper = p.intersection(sh.box(-2, -1, 18, 11.369)) - sh.box(
            5.727, 6.447, 9.272, 13
        )
        prism(self, p - upper, -1.312, 3.636, EARTH, "brick")
        prism(self, upper, -1.312, self.h, BRICK, "brick")
        self.box(self.w * 0.5, -0.091, self.h - 0.076, self.w, 0.216, 0.142, INK)
        for i in range(6):
            self.light(1.111 + i * 2.29, 3.936, 1.132, 1.414, 0.072, PALE, 1)
        for z in (3.42, 5.476):
            self.panel(self.w * 0.5, 0.049, z, self.w - 0.113, 0.06, SLATE)
        self.box(2.117, -0.065, 3.511, 0.105, 0.14, 1.984, SLATE)
        self.sign(
            2.633, 2.862, 4.921, 0.754, (132, 50, 66), "SHEN YANG", (218, 187, 129)
        )
        self.light(2.617, 0.177, 4.743, 2.326, 0.072, (179, 139, 63), 4)
        self.sign(7.092, 2.881, 3.72, 0.672, (169, 148, 127))
        self.light(7.092, 0.153, 3.54, 2.296, 0.074, (119, 52, 42), 3)
        self.sign(11.41, 2.89, 4.339, 0.714, (131, 52, 48))
        self.light(11.41, 0.162, 4.33, 2.337, 0.079, PALE, 4)
        for x in (5.197, 9.016):
            self.box(x, -0.077, -0.31, 0.135, 0.168, 3.862, SLATE)

    def frontage(self):
        {
            "2947": self.broadway,
            "2949": self.tattoo,
            "2967": self.anchor,
            "2970": self.store,
            "2972": self.restaurants,
        }[self.n]()


def build(m, key):
    site = Row(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
