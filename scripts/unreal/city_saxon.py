"""Railway side of Saxon Road, Freemantle."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import (
    BRICK,
    DARKGREY,
    FRAME,
    IVORY,
    PALE,
    SLATE,
    WHITE,
)
from city_swiftplots import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/saxon.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


IRON = (55, 54, 56)
CLAY = (144, 76, 56)
HEDGE = (70, 84, 52)


class Plot(Terrace):
    def seven(self):
        prism(
            self,
            self.shape,
            -1.611,
            self.high,
            CLAY,
            "brick",
            1,
            self.peak,
            self.pitch,
            (132, 93, 69),
        )
        self.box(0, -0.132, 5.415, 6.891, 0.234, 0.127, IRON, "paint")
        self.box(-3.216, 3.945, 7.412, 0.665, 0.869, 1.85, CLAY, "brick")
        self.box(-3.218, 3.939, 9.146, 0.777, 0.973, 0.151, PALE, "stone")
        self.box(0.166, -0.089, -0.341, 0.118, 0.109, 5.839, IRON, "paint")
        for x, w in ((-1.415, 2.046), (1.774, 1.409)):
            opening(self, x, 0.081, 3.645, w, 1.557, 3 if x < 0 else 2, 1, WHITE)
        opening(self, -1.435, 0.09, 0.834, 2.097, 1.455, 3, 1, WHITE)
        self.box(1.889, -0.059, -0.16, 2.351, 0.119, 2.534, IVORY, "paint")
        self.door(1.514, 0.892, 2.058, FRAME, 0.161, z=-0.113)
        opening(self, 1.512, 0.276, 0.861, 0.763, 1.089, 1, 1, WHITE)
        opening(self, 2.375, 0.169, 0.869, 0.722, 1.183, 1, 1, WHITE)
        self.box(1.878, -0.225, 2.224, 2.488, 0.496, 0.161, IVORY, "paint")
        self.run(0)
        for x in (2.354, 3.561):
            opening(self, x, 0.056, 3.47, 0.486, 1.127, 1, 1, FRAME)
        opening(self, 1.687, 0.067, 1.217, 0.546, 0.844, 1, 1, WHITE)
        self.angles.pop()
        self.run(1)
        for x in (-1.366, 1.691):
            opening(self, x, 0.093, 3.364, 1.636, 1.319, 2, 1, WHITE)
        opening(self, -1.468, 0.081, 0.217, 1.821, 1.947, 2, 1, FRAME)
        opening(self, 1.741, 0.071, 0.927, 1.692, 1.129, 2, 1, FRAME)
        self.angles.pop()
        self.yard(1.001, 2.845, -2.667, -0.169)
        self.box(-1.076, -2.512, -0.83, 4.246, 0.201, 1.198, CLAY, "brick")
        self.box(-1.088, -2.433, 0.366, 4.143, 0.621, 0.827, HEDGE, "paint")
        self.box(0.968, -2.507, -0.845, 0.278, 0.298, 1.591, CLAY, "brick")

    def step(self):
        # The paired and triple plans each step backwards as the road rises.
        triple = self.number == "4090"
        breaks = [-4, 2.487, 7.592, 14] if triple else [-4, 2.607, 9]
        edges = (9, 11, 13) if triple else (8, 10)
        backs = (5, 3, 1) if triple else (6, 3)
        ys = (0, 0.677, 1.421) if triple else (0, 0.864)
        for i, (l, r) in enumerate(pairwise(breaks)):
            part = self.shape.intersection(sh.box(l, -1, r, 18))
            h = self.high + ys[i] * 0.634
            prism(
                self,
                part,
                -1.733,
                h,
                BRICK,
                "brick",
                1,
                self.peak + ys[i],
                self.pitch,
                SLATE,
            )
            self.run(edges[i])
            self.door(-1.428, 0.889, 2.278, FRAME, boards=False, z=0.213)
            opening(self, -1.429, 0.183, 1.238, 0.569, 0.838, 1, 1, WHITE)
            self.box(0.749, -0.132, 0.681, 2.274, 0.347, 1.797, FRAME, "paint")
            opening(self, 0.75, 0.341, 0.804, 2.066, 1.461, 3, 1, IVORY)
            self.box(0, -0.251, 2.534, 4.562, 0.674, 0.138, SLATE, "tile")
            opening(self, -1.368, 0.056, 3.573, 0.765, 1.091, 1, 1, FRAME)
            opening(self, 0.837, 0.051, 3.392, 1.62, 1.202, 2, 1, FRAME)
            self.box(-2.25, -0.053, -0.56, 0.094, 0.103, 5.636, IRON, "paint")
            for j in range(4):
                self.box(
                    -1.427,
                    -0.206 - 0.283 * j,
                    -1.173,
                    1.251,
                    0.291,
                    1.432 - j * 0.153,
                    CLAY,
                    "brick",
                )
            self.angles.pop()
            self.run(backs[i])
            opening(self, -0.761, 0.057, 3.726, 1.518, 1.225, 2, 1, FRAME)
            opening(self, -0.827, 0.07, 0.972, 1.712, 1.213, 2, 1, FRAME)
            self.door(1.131, 0.917, 2.167, PALE, z=0.041)
            self.angles.pop()

    def small_house(self):
        if self.style == "hip":
            prism(self, self.shape, -1.665, 5.885, BRICK, "brick", roof=None)
            self.hip(-4.321, -0.162, 4.266, 9.018, 5.837, self.high, 1, SLATE)
        else:
            prism(self, self.shape, -1.684, 5.812, PALE, "paint", roof=None)
            for x in (-2.329, 2.307):
                self.hip(
                    x - 2.302, -0.111, x + 2.302, 8.754, 5.781, self.high, 1, SLATE
                )
        for edge in (self.edge, 1 if self.number == "4082" else 2):
            if edge == 2:
                self.angles.append((np.pi, 0, 8.903))
            else:
                self.run(edge)
            for x in (-1.419, 1.421):
                opening(self, x, 0.057, 3.393, 1.767, 1.318, 2, 1, FRAME)
                opening(self, x, 0.057, 0.861, 1.785, 1.419, 3, 1, FRAME)
            if edge == self.edge:
                for x in (-3.173, 3.173):
                    self.door(x, 0.824, 2.172, IRON, z=-0.083)
                    self.box(x, -0.325, 2.304, 1.476, 0.739, 0.153, SLATE, "tile")
            self.angles.pop()

    def generate(self):
        if self.style == "seven":
            self.seven()
        elif self.style == "steps":
            self.step()
        elif self.style in ("hip", "twin"):
            self.small_house()
        else:
            prism(
                self,
                self.shape,
                -1.615,
                self.high,
                BRICK,
                "brick",
                1,
                self.peak,
                self.pitch,
                SLATE,
            )
            if self.style == "hut":
                self.run(1)
                for x in (-1.741, 1.764):
                    self.door(x, 1.429, 2.129, DARKGREY, double=True, z=-0.361)
                self.angles.pop()
            else:
                self.door(0.22, 0.943, 2.056, IRON)
                for z in (0.882, 3.177):
                    opening(self, 1.968, 0.086, z, 1.251, 1.222, 2, 1, FRAME)
                opening(self, 0.161, 0.074, 3.451, 0.686, 0.971, 1, 1, FRAME)


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
