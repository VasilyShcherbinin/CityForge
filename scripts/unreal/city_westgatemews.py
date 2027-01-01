"""Westgate Street courtyard flanks and northern Merchants Walk return."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/westgatemews.json").read_bytes())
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


class Walk(Row):
    def oriel(self, x, z, w, h, d, wood, inside=False):
        # Glazed returns on the projecting timber boxes.
        self.box(x, -d / 2, z - 0.137, w, d + 0.054, h + 0.228, wood, "paint")
        self.box(x, -d / 2, z + h + 0.058, w + 0.105, d + 0.166, 0.106, BROWN, "paint")
        self.box(x, -d / 2, z - 0.182, w + 0.086, d + 0.137, 0.083, BROWN, "paint")
        self.light(x, z, w - 0.049, h, d + 0.061, wood, 2 if w > 1.523 else 1)
        if inside:
            self.panel(x, d + 0.133, z + h * 0.26, w - 0.097, 0.061, wood)
        for s in (-1, 1):
            self.angles.append((s * math.pi * 0.5, x + s * w * 0.5, -d * 0.5))
            self.light(0, z + 0.032, d - 0.057, h - 0.084, 0.046, wood, 1)
            self.angles.pop()

    def plank(self, x, d, z, w, h, col):
        self.box(x, -d * 0.5, z, w, d + 0.018, h, col, "paint")
        for k in np.arange(z + 0.057, z + h - 0.019, 0.113):
            self.panel(x, d + 0.022, k, w, 0.013, BROWN)

    def entrance(self, x, z, colour, d=0.067):
        self.box(x, -d, z - 0.02, 1.202, 0.167, 2.331, BROWN, "paint")
        self.panel(x, d + 0.093, z + 0.066, 1.061, 2.173, colour)
        self.panel(x, d + 0.108, z + 1.989, 1.043, 0.209, GLASS, "glass")
        self.box(x + 0.389, -d - 0.128, z + 0.895, 0.058, 0.057, 0.164, PALE, "paint")
        self.panel(x, d + 0.126, z + 0.653, 0.292, 0.065, SLATE)

    def garages(self):
        # Two rear entrances beneath the shallower garden eaves.
        prism(
            self,
            self.plan,
            -0.752,
            self.h,
            STOCK,
            "brick",
            axis=1,
            ridge=2.27,
            rise=0.52,
            roof=PITCH,
        )
        self.box(6, -0.023, 2.244, 12.074, 0.159, 0.114, BROWN, "paint")
        for left, right in ((0, 2.27), (2.27, 5.638)):
            self.poly(
                [
                    (12.04, y, self.h - 0.52 * abs(2.27 - y) + z)
                    for y, z in (
                        (left, -0.107),
                        (right, -0.107),
                        (right, 0.041),
                        (left, 0.041),
                    )
                ],
                (102, 59, 43),
                "paint",
            )
        self.box(6, 2.267, 3.444, 12.084, 0.151, 0.092, PITCH, "paint")
        for x in [1.528, 4.503, 7.464, 10.445]:
            self.box(x, -0.044, -0.342, 2.738, 0.102, 2.546, BROWN, "paint")
            self.panel(x, 0.104, -0.355, 2.542, 2.474, PALE)
            for z in np.arange(0.058, 2.08, 0.171):
                self.panel(x, 0.137, z, 2.531, 0.017, (135, 135, 126))
            self.panel(x, 0.129, 0.957, 0.049, 0.134, INK)
        self.angles.append((math.pi + 0.005, 12.028, 5.656))
        for x in (2.292, 10.604):
            self.box(x, -0.022, -0.459, 1.03, 0.071, 2.241, BROWN, "paint")
            self.panel(x, 0.068, -0.447, 0.914, 2.119, TEAK)
            self.panel(x - 0.387, 0.092, 0.648, 0.103, 0.047, SLATE)
            self.box(x + 0.738, -0.036, -0.44, 0.072, 0.114, 2.217, INK, "paint")
            for t in np.arange(-0.486, 0.52, 0.108):
                self.panel(x + t, 0.081, 1.721, 0.092, 0.16, SAND, "brick")
        for j in range(3):
            self.box(
                10.592,
                -1.942 - j * 0.249,
                -0.492,
                1.665,
                0.271,
                0.495 + 0.142 * j,
                (162, 155, 133),
                "stone",
            )
        for x in (9.658, 11.469):
            self.box(x, -1.104, -0.354, 0.223, 1.585, 0.543, STOCK, "brick")
            for y in np.linspace(-1.846, -0.373, 11):
                self.box(x, y, 0.127, 0.032, 0.028, 0.837, INK, "paint")
            self.box(x, -1.104, 0.962, 0.059, 1.592, 0.055, INK, "paint")
        self.angles.pop()

    def pair(self):
        prism(
            self,
            self.plan,
            -1.31,
            self.h,
            STOCK,
            "brick",
            axis=1,
            ridge=4.04,
            rise=0.49,
            roof=PITCH,
        )
        for x, y, angle, width, mirror in (
            (-6.451, 0.287, 0.039, 6.37, False),
            (0.012, 0.0, 0.0, 6.657, True),
        ):
            self.angles.append((angle, x, y))
            self.box(
                width * 0.5,
                -0.031,
                5.163 if mirror else 5.321,
                width,
                0.171,
                0.127,
                BROWN,
                "paint",
            )
            self.box(width - 0.121, -0.042, -0.252, 0.071, 0.083, 5.457, BROWN, "paint")
            door = 1.089 if mirror else 5.069
            box = 4.631 if mirror else 1.96
            self.entrance(door, 0.021, TEAK if mirror else (165, 143, 112))
            for j in range(2 if mirror else 1):
                self.box(
                    door,
                    -0.338 - j * 0.481,
                    -0.62,
                    1.323,
                    0.617 if not j else 0.334,
                    0.642 - 0.14 * j,
                    (152, 143, 127),
                    "stone",
                )
            self.box(door, -0.265, 2.292, 1.351, 0.592, 0.118, BROWN, "paint")
            self.light(door, 3.584, 0.947, 0.991, 0.064, BROWN, 1)
            self.light(box, 0.956, 1.714, 1.235, 0.068, BROWN, 2)
            self.oriel(box, 3.049, 1.721, 1.721, 0.378, BROWN, True)
            self.angles.pop()
        for x, y in ((6.447, 6.59), (-0.252, 5.098)):
            self.angles.append((math.pi + 0.02, x, y))
            self.light(1.711, 0.139, 1.839, 2.116, 0.082, BROWN, 2)
            self.oriel(1.711, 2.973, 1.844, 1.856, 0.369, BROWN, True)
            self.light(4.226, 3.593, 1.179, 1.034, 0.086, BROWN, 1)
            self.angles.pop()

    def east(self):
        prism(
            self,
            self.plan,
            -0.69,
            self.h,
            SAND,
            "brick",
            ridge=-2.7,
            rise=0.52,
            roof=PITCH,
        )
        self.angles.append((-0.025, -2.711, 0.071))
        for start, stop in ((-3.286, 0.0), (0.0, 5.322)):
            self.poly(
                [
                    (x, -0.092, self.h - 0.52 * abs(x) + t)
                    for x, t in (
                        (start, -0.145),
                        (stop, -0.145),
                        (stop, 0.017),
                        (start, 0.017),
                    )
                ],
                TEAK,
                "paint",
            )
        self.light(1.833, 4.174, 1.519, 0.946, 0.056, BROWN, 2)
        self.light(1.811, 7.477, 1.543, 0.621, 0.069, BROWN, 1)
        self.angles.pop()
        self.angles.append((-math.pi * 0.5 + 0.022, -6.106, 10.368))
        for x in (1.968, 7.961):
            self.oriel(x, 3.121, 1.678, 1.892, 0.387, BROWN, True)
            self.oriel(x, 5.873, 1.678, 1.928, 0.387, BROWN, True)
            self.light(x, 0.879, 1.426, 1.277, 0.084, BROWN)
        for z in (1.175, 4.12, 6.865):
            self.light(4.502, z, 1.118, 0.968, 0.078, TEAK, 1)
        self.angles.pop()
        self.angles.append((math.pi - 0.068, 0.454, 9.898))
        self.entrance(0.846, 0.079, BROWN)
        for x in (1.363, 4.612):
            self.light(x, 7.217, 1.438, 0.852, 0.128, BROWN, 2)
        self.angles.pop()

    def north(self):
        # Join the two actual re-entrant corners so the low link has no slivers.
        main = sh.Polygon([p for p in self.plan.exterior.coords[:-1] if p[0] >= 0])
        assert main.is_valid and (self.plan - main).geom_type == "Polygon"
        prism(
            self,
            main,
            -1.715,
            self.h,
            STOCK,
            "brick",
            ridge=3.86,
            rise=0.45,
            roof=PITCH,
        )
        prism(self, self.plan - main, -1.304, 6.386, PALE, "paint", roof=SLATE)
        self.entrance(5.701, 0.032, BROWN)
        for j in range(4):
            self.box(
                5.701,
                -0.343 - j * 0.313 - (0.132 if j else 0),
                -1.009,
                1.492,
                0.616 if not j else 0.328,
                1.041 - 0.153 * j,
                (155, 148, 128),
                "stone",
            )
        self.box(5.701, -0.31, 2.363, 1.517, 0.678, 0.106, BROWN, "paint")
        self.light(2.434, 0.847, 1.604, 1.191, 0.117, BROWN)
        for x in np.linspace(1.744, 3.124, 11):
            self.panel(x, 0.195, 0.871, 0.027, 1.151, INK)
        for z in (3.23, 5.94):
            self.oriel(2.434, z, 1.857, 1.981, 0.427, BROWN, True)
            self.light(5.512, z + 0.711, 1.142, 0.927, 0.072, BROWN, 1)
        self.plank(2.434, 0.445, 5.246, 1.879, 0.657, TEAK)
        self.angles.append((math.pi * 0.5 - 0.023, 6.941, 0.028))
        for z in (3.392, 6.138):
            self.oriel(1.8, z, 1.713, 1.743, 0.416, BROWN, True)
            self.light(4.616, z + 0.372, 1.304, 1.101, 0.068, BROWN, 1)
        self.light(2.112, 0.118, 1.838, 2.14, 0.124, BROWN)
        self.angles.pop()

    def patio(self):
        prism(
            self,
            self.plan,
            -0.694,
            self.h,
            STOCK,
            "brick",
            axis=1,
            ridge=3.87,
            rise=0.52,
            roof=PITCH,
        )
        # Patio of 2 Westgate. The white seam falls at the terrace junction.
        self.panel(5.507, 0.076, 0.036, 0.314, 5.385, PALE)
        self.panel(2.426, 0.021, 0.266, 1.721, 1.829, (134, 95, 73), "brick")
        for x in np.arange(1.483, 3.39, 0.102):
            self.panel(x, 0.048, 2.082, 0.093, 0.206, SAND, "brick")
        self.light(2.784, 3.271, 1.402, 1.379, 0.053, BROWN, 1)
        self.box(2.839, -0.021, 5.391, 5.842, 0.128, 0.136, BROWN, "paint")
        # Number 2 private paved terrace at 6.86 ODN adjoining lower steps.
        self.box(2.876, -4.263, -0.276, 5.381, 4.838, 0.87, (111, 108, 95), "stone")
        for i in range(9):
            for j in range(8):
                if (i, j) == (4, 4):
                    continue
                v = (i * i + 3 * i + j * 7 + i * j) % 13
                self.box(
                    0.482 + i * 0.597,
                    -2.152 - j * 0.601,
                    0.589,
                    0.588,
                    0.592,
                    0.028,
                    (143 + v, 138 + v, 121 + v),
                    "stone",
                )
        # The gravel square visible near the middle of WE2-17.
        for i in range(6):
            for j in range(6):
                v = (i * 31 + j * 17) % 43
                self.box(
                    2.615 + i * 0.099,
                    -4.301 - j * 0.099,
                    0.595,
                    0.091,
                    0.091,
                    0.024,
                    (138 + v, 120 + v, 99 + v),
                    "stone",
                )
        # Keep the bed and gravel well inside this private court.
        self.box(3.221, -1.312, -0.281, 4.09, 1.141, 0.884, (94, 75, 58), "brick")
        for x in np.arange(1.464, 5.009, 0.281):
            h = 1.029 + 0.22 * math.cos(3 * x)
            for yy in (-1.214, -1.49):
                v = int(24 * math.sin(x * 4.71 + yy))
                self.lathe(
                    x,
                    yy,
                    [
                        (0.128, 0.574),
                        (0.302, h - 0.164),
                        (0.224, h + 0.158),
                        (0.012, h + 0.243),
                    ],
                    (92 + v, 113 + v, 53 + v),
                    7,
                )
        self.angles.append((math.pi + 0.021, 5.541, 7.224))
        self.light(1.691, 0.122, 1.847, 2.111, 0.088, TEAK)
        self.oriel(1.691, 3.032, 1.923, 1.748, 0.445, BROWN, True)
        self.light(4.489, 3.429, 1.214, 1.01, 0.089, BROWN, 1)
        self.angles.pop()

    def frontage(self):
        {
            "2011": self.garages,
            "2023": self.pair,
            "2024": self.east,
            "2028": self.north,
            "2062": self.patio,
        }[self.n]()


def build(m, key):
    site = Walk(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
