"""Returns at St Alban's Road, Southampton and the former school by the railway."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import (
    BRICK,
    FELT,
    FRAME,
    IVORY,
    PALE,
    SLATE,
    WHITE,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/alban.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


OCHRE = (182, 136, 79)
RED = (143, 73, 47)
GARNET = (105, 42, 37)
IRON = (41, 42, 44)
TERRACOTTA = (114, 77, 55)
COPPER = (181, 149, 95)
STONE = (144, 140, 130)


class Plot(Terrace):
    def arch(self, x, z, w=1.22, h=1.135, d=0.045, shutter=False):
        opening(self, x, d, z, w, h, 2 if w > 1 else 1, 1, IRON)
        self.box(x, -d - 0.145, z + h * 0.701, w, 0.046, 0.054, IRON, "paint")
        self.box(x, -d - 0.077, z - 0.184, w + 0.245, 0.178, 0.107, RED, "brick")
        for s in (-1, 1):
            self.box(
                x + s * (w / 2 + 0.083), -d, z, 0.092, 0.087, h + 0.154, RED, "brick"
            )
        if shutter:
            self.box(
                x, -d - 0.179, z + 0.74, w + 0.119, 0.074, 0.68, (135, 76, 56), "paint"
            )
            for zz in np.arange(z + 0.76, z + 1.419, 0.105):
                self.box(x, -d - 0.221, zz, w + 0.116, 0.026, 0.019, GARNET, "paint")
        for i in range(8):
            for s in (-1, 1):
                self.box(
                    x + s * (w + 0.183) * (0.469 - 0.0625 * i),
                    -d,
                    z + h + 0.11 + i * 0.078,
                    0.145,
                    0.093,
                    0.071,
                    RED,
                    "brick",
                )

    def courses(self, l, r, ht=7.4):
        for z in (0.726, 3.683, ht - 0.557, ht - 0.136):
            self.box((l + r) * 0.5, -0.022, z, r - l, 0.075, 0.136, RED, "brick")
            self.box((l + r) * 0.5, -0.021, z + 0.23, r - l, 0.073, 0.043, RED, "brick")
        for x in (l + 0.057, r - 0.054):
            self.box(x, -0.044, 0.12, 0.119, 0.088, ht - 0.115, RED, "brick")
            for z in np.arange(0.355, ht - 0.182, 0.246):
                self.box(x, -0.061, z, 0.272, 0.092, 0.099, RED, "brick")

    def centre(self):
        # Brickwork meets a recessed 45-degree entrance under the uncut roof.
        a, b = self.q[:2]
        q0 = b + (a - b) * (1.713 / (a - b)[1])
        q1 = b + np.array([1.713, 0])
        shape = sh.Polygon([a, q0, q1, *self.q[2:]])
        west = shape.intersection(sh.box(-15, -1, 7.032, 3.171))
        rear = shape.intersection(sh.box(-15, 3.171, -4.81, 12))
        middle = shape.intersection(sh.box(-4.81, 3.171, 7.032, 12))
        east = shape.intersection(sh.box(7.032, -1, 13, 12))
        # Separate roof planes follow the L-shaped high ridge at the junction.
        cap = west.intersection(sh.box(-13, -1, -8.989, 4))
        prism(self, cap, -1.798, 7.738, OCHRE, "brick", roof=None)
        # Hipped entrance eaves continue over the splayed corner.
        apex = (-8.989, 3.171, self.high)
        self.poly([(-12.531, 0, 7.738), (-8.989, 0, 7.738), apex], TERRACOTTA, "tile")
        self.poly(
            [(-12.361, 3.171, 7.738), (-12.531, 0, 7.738), apex], TERRACOTTA, "tile"
        )
        self.poly(
            [(-12.531, 0, 7.738), (-12.438, 1.757, 7.738), (-10.809, 0, 7.738)],
            FRAME,
            "paint",
        )
        prism(
            self,
            west.difference(cap),
            -1.798,
            self.high,
            OCHRE,
            "brick",
            1,
            self.peak,
            self.pitch,
            TERRACOTTA,
        )
        prism(
            self,
            middle,
            -1.791,
            self.high,
            OCHRE,
            "brick",
            1,
            self.peak,
            0.683,
            TERRACOTTA,
        )
        prism(self, rear, -1.793, 9.991, OCHRE, "brick", 0, -9.021, 0.708, TERRACOTTA)
        prism(self, east, -1.797, 8.469, OCHRE, "brick", 1, 3.069, 0.558, TERRACOTTA)
        self.courses(q1[0], 7.02)
        self.courses(7.054, 12.491, 6.528)
        for x in (-7.919, -4.183, -0.304, 3.447, 8.817):
            self.arch(x, 4.633)
            self.arch(x, 1.631, shutter=True)
        self.door(5.921, 1.053, 2.721, GARNET, z=0.202)
        opening(self, 5.921, 0.212, 1.46, 0.776, 0.931, 1, 1, IRON)
        for x in (-5.874, 1.264, 7.194, 11.888):
            self.box(
                x,
                -0.115,
                -0.247,
                0.116,
                0.111,
                7.613 if x < 7 else 6.912,
                IRON,
                "paint",
            )
        self.box(-1.773, -0.103, 7.528, 18.012, 0.248, 0.111, IRON, "paint")
        self.run(0)
        self.courses(-5.698, 4.038)
        for x in (-4.562, -2.962):
            self.arch(x, 1.687, 0.96, 1.178)
        self.arch(-2.959, 4.656, 0.967)
        self.box(-3.872, -0.117, -0.477, 0.106, 0.117, 7.669, IRON, "paint")
        self.box(-0.776, -0.096, 7.496, 9.973, 0.21, 0.112, IRON, "paint")
        self.angles.pop()
        mid = (q0 + q1) * 0.5
        self.angles.append((np.arctan2(*(q1 - q0)[::-1]), *mid))
        self.courses(-1.083, 1.082)
        self.arch(0, 4.741, 0.982, 1.178)
        self.door(0, 1.874, 2.673, GARNET, boards=False, z=0.246)
        opening(self, 0, 0.194, 0.448, 1.634, 2.056, 2, 2, GARNET)
        logo(self, "CULTURAL CENTRE", 0, 0.122, 3.491, 2.015, 0.467, COPPER, IRON)
        logo(self, "FITRAH SOUTHAMPTON", 0, 0.124, 2.994, 1.946, 0.212, IRON, WHITE)
        for i in range(3):
            self.box(
                0,
                -0.458 + i * 0.132,
                -0.349,
                1.997,
                0.32,
                0.492 + 0.092 * i,
                RED,
                "brick",
            )
        self.angles.pop()
        self.box(-9.732, -0.359, -0.175, 0.085, 0.082, 1.071, IRON, "paint")
        self.box(-8.275, -0.359, -0.175, 0.085, 0.082, 1.071, IRON, "paint")
        logo(self, "ST ALBANS ROAD", -9, 0.397, 0.849, 1.629, 0.227, IRON, IVORY)
        for y in np.linspace(2.014, 9.977, 26):
            self.box(-13.287, y, -0.253, 0.034, 0.034, 1.318, IRON, "paint")
        for z in (0.31, 0.991):
            self.box(-13.29, 6.003, z, 0.041, 8.03, 0.056, IRON, "paint")
        for x, y in ((-13.716, 0.979), (-11.681, -0.924)):
            self.box(x, y, -0.41, 0.116, 0.115, 1.416, IRON, "paint")
            self.box(x, y, 0.652, 0.123, 0.121, 0.232, WHITE, "paint")
        for y in (5.417, 6.143, 7.899):
            self.box(-13.389, y, -0.183, 0.581, 0.571, 1.21, (57, 84, 52), "paint")
            self.box(-13.389, y, 1.022, 0.622, 0.623, 0.08, (65, 95, 62), "paint")
        beam(self, (-13.563, 2.147, 0.022), (-13.563, 2.147, 0.877), 0.297, STONE, 9)

    def front(self, x, z, mirror=False):
        dx = -1 if mirror else 1
        self.door(x + dx * 1.584, 0.931, 2.193, IVORY, boards=False, z=z - 0.059)
        opening(self, x + dx * 1.584, 0.209, 1.313, 0.641, 0.642, 2, 1, WHITE)
        self.box(x + dx * 1.584, -0.247, 2.302, 1.318, 0.671, 0.097, TERRACOTTA, "tile")
        opening(self, x - dx * 0.414, 0.084, 0.835, 2.126, 1.371, 3, 1, FRAME)
        opening(self, x - dx * 0.414, 0.084, 3.121, 1.874, 1.31, 3, 1, FRAME)
        self.box(x - dx * 0.414, -0.263, 2.291, 2.459, 0.689, 0.129, TERRACOTTA, "tile")
        self.box(x - dx * 2.284, -0.081, -0.317, 0.089, 0.091, 5.271, IRON, "paint")

    def rail(self):
        for i, c in enumerate((IVORY, BRICK, FRAME, RED)):
            l, r = -10.5 + i * 5.087, -10.5 + (i + 1) * 5.087
            if i == 3:
                r = 10.533
            prism(
                self,
                self.shape.intersection(sh.box(l, -1, r, 13)),
                -1.541,
                self.high,
                c,
                "brick" if i % 2 else "paint",
                1,
                self.peak,
                self.pitch,
                SLATE,
            )
            self.front((l + r) * 0.5, 0.136, i % 2)
        self.run(0)
        for x in np.arange(-8.609, 10, 2.437):
            for z in (1.173, 3.252):
                opening(self, x, 0.055, z, 1.326, 1.119, 2, 1, IVORY)
        self.angles.pop()

    def corner(self):
        side = -1 if self.style == "left" else 1
        right = side > 0
        x = {"4741": 0.38, "4746": -0.096, "4831": 0.071, "4833": 0.405}[self.number]
        principal = self.shape.intersection(
            sh.box(x if right else -11, -1, 11 if right else x, 10)
        )
        extension = self.shape.difference(principal)
        prism(
            self,
            principal,
            -1.621,
            self.high,
            BRICK,
            "brick",
            1,
            self.peak,
            self.pitch,
            TERRACOTTA,
        )
        prism(
            self,
            extension,
            -1.63,
            6.827 if self.number in ("4741", "4831") else 6.341,
            BRICK,
            "brick",
            1,
            2.016,
            0.219,
            SLATE,
        )
        for u in (-7.256, -4.159, 1.727, 6.913):
            for z in (1.167, 3.832):
                opening(self, u, 0.077, z, 1.015, 0.928, 2, 1, IVORY)
        self.door(0.074, 0.92, 2.148, FRAME)
        edge = {"4741": 5, "4746": 6, "4831": 6, "4833": 0}[self.number]
        self.run(edge)
        opening(self, 0, 0.088, 3.641, 1.634, 1.234, 3, 1, IVORY)
        self.door(-1.686, 0.945, 2.173, PALE, z=0.112)
        opening(self, 0.658, 0.087, 0.778, 1.828, 1.361, 3, 1, IVORY)
        self.angles.pop()
        self.box(side * 8.43, -0.06, -0.393, 0.096, 0.1, 6.026, IRON, "paint")
        self.box(side * 7.086, -0.124, 0.562, 1.636, 0.091, 0.193, FRAME, "paint")
        logo(
            self, "ST ALBANS ROAD", side * 7.086, 0.179, 0.653, 1.571, 0.177, IRON, None
        )

    def generate(self):
        if self.style == "centre":
            self.centre()
        elif self.style == "rail":
            self.rail()
        elif self.style == "back":
            prism(
                self,
                self.shape.intersection(sh.box(-5, -1, 5, 6.51)),
                -1.522,
                self.high,
                BRICK,
                "brick",
                1,
                self.peak,
                self.pitch,
                TERRACOTTA,
            )
            prism(
                self,
                self.shape.intersection(sh.box(-0.315, 6.505, 5, 11)),
                -1.532,
                3.533,
                BRICK,
                "brick",
                roof=FELT,
            )
            self.front(-0.779, 0.076)
            for z in (0.94, 3.215):
                opening(self, 2.779, 0.063, z, 1.192, 1.247, 2, 1, IVORY)
        else:
            self.corner()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
