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

    def access(self):
        # Way 692992427 runs between the two mapped party walls. OSM
        # records a building_passage here, not a front door at grade.
        prism(
            self,
            self.shape,
            3.02,
            self.high,
            BRICK,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        self.poly(
            [
                (*pt, 3.016)
                for pt in [(-1.04, 0), (-1.04, 7.21), (3.18, 7.21), (3.18, 0)]
            ],
            IVORY,
            "paint",
        )
        for x in (-0.92, 3.06):
            self.box(x, 3.63, -1.2, 0.255, 7.26, 4.26, CLAY, "brick")
        for y in (0.015, 7.232):
            self.box(1.083, y, 3.01, 4.26, 0.136, 0.25, PALE, "stone")
        opening(self, 1.113, 0.072, 3.608, 1.879, 1.253, 3, 1, WHITE)
        self.angles.append((np.pi, 1.078, 7.305))
        opening(self, 0, 0.068, 3.595, 1.752, 1.214, 2, 1, FRAME)
        self.angles.pop()

    def forecourt(self, index):
        # The rightmost house abuts the passage beside the white pair.
        # Its stair is higher and the retaining wall meets a planted bed.
        length = (2.276, 2.948, 3.555)[index]
        step = (0.262, 0.512, 0.842)[index]
        toe = self.surface(-1.415, -length)
        treads = (6, 7, 8)[index]
        self.box(
            0.716,
            -length / 2,
            -1.512,
            3.045,
            length,
            step + 1.249,
            (149, 132, 102) if index == 1 else HEDGE,
            "stone" if index == 1 else "paint",
        )
        for x in (-2.146, -0.732):
            for j in range(treads):
                edge = length * (j + 0.5) / treads
                top = step - (step - toe) * j / treads
                self.box(
                    x,
                    -edge,
                    -1.456,
                    0.175,
                    length / treads + 0.002,
                    top + 1.711,
                    BRICK,
                    "brick",
                )
                self.box(
                    x, -edge, top + 0.255, 0.203, length / treads, 0.077, IRON, "stone"
                )
                if x < -1:
                    self.box(
                        -1.441,
                        -edge,
                        -1.494,
                        1.259,
                        length / treads,
                        top + 1.494,
                        (127, 81, 64),
                        "brick",
                    )
        self.box(0.762, -length, -1.47, 3.143, 0.208, step + 1.39, BRICK, "brick")
        self.box(0.762, -length, step - 0.08, 3.162, 0.225, 0.079, IRON, "stone")
        self.box(-0.712, -length, -1.45, 0.341, 0.345, step + 1.769, CLAY, "brick")
        self.box(-0.712, -length, step + 0.319, 0.359, 0.366, 0.098, IRON, "stone")
        if index == 2:
            from old_holyrood import beam

            for j in range(7):
                x = 0.433 + j * 0.233
                self.box(
                    x,
                    -2.172 + 0.51 * np.cos(j * 2),
                    step - 0.361,
                    0.531,
                    0.593,
                    0.49 + 0.11 * (j % 3),
                    HEDGE,
                    "paint",
                )
            self.box(
                1.481, -2.9, step - 0.383, 0.126, 0.125, 1.612, (106, 79, 51), "paint"
            )
            for angle in np.arange(0, 6.26, 0.384):
                beam(
                    self,
                    (1.48, -2.9, step + 1.151),
                    (
                        1.48 + 0.647 * np.cos(angle),
                        -2.9 + 0.615 * np.sin(angle),
                        step + 1.319 + 0.43 * np.cos(angle * 5),
                    ),
                    0.048,
                    (91, 87, 46),
                    4,
                )
        return step

    def white_pair(self):
        # The right door and projecting room appear at different dates.
        # Recess the entrance relative to the curved ground floor lights.
        prism(self, self.shape, -1.665, 5.885, (221, 211, 188), "paint", roof=None)
        self.hip(-4.321, -0.162, 4.266, 9.018, 5.837, self.high, 1, SLATE)
        self.box(-0.15, 3.589, 6.272, 0.586, 0.871, 2.35, (128, 112, 99), "stone")
        for y in (3.341, 3.809):
            self.box(-0.126, y, 8.572, 0.23, 0.251, 0.416, CLAY, "brick")
        self.box(0, -0.098, 5.77, 8.316, 0.128, 0.144, IRON, "paint")
        self.box(-0.097, -0.068, -0.31, 0.113, 0.104, 6.121, IRON, "paint")
        for side in (-1, 1):
            x = side * 1.582
            opening(
                self, x, 0.063, 3.789, 2.191, 1.356, 3 if side == 1 else 2, 1, WHITE
            )
            self.box(x, -0.252, 0.616, 2.423, 0.528, 1.942, IVORY, "paint")
            opening(self, x, 0.565, 0.84, 2.308, 1.547, 4, 1, WHITE)
            self.box(x, -0.632, 2.107, 2.36, 0.045, 0.065, FRAME, "paint")
            self.door(
                side * 3.353,
                1,
                2.437,
                FRAME if side == 1 else (88, 61, 49),
                0.098,
                boards=False,
                z=0.053,
            )
            opening(self, side * 3.353, 0.216, 0.839, 0.804, 1.31, 1, 1, WHITE)
            self.box(side * 3.357, -0.169, 2.479, 1.031, 0.181, 0.212, IRON, "paint")
            self.box(side * 0.548, -0.142, 2.919, 0.337, 0.232, 0.321, IRON, "paint")
        self.box(-2.087, -0.354, 2.635, 4.125, 0.927, 0.139, (106, 87, 74), "tile")
        self.box(-0.632, -1.5, -1.462, 6.922, 3.046, 1.472, (126, 117, 98), "stone")
        for l, r in [(-4.06, 2.802), (3.814, 4.081)]:
            self.box((l + r) / 2, -3.121, -1.67, r - l, 0.233, 2.023, PALE, "paint")
            self.box((l + r) / 2, -3.118, 0.353, r - l, 0.261, 0.086, CLAY, "brick")
        for j in range(8):
            self.box(
                3.299,
                -1.076 - j * 0.29,
                -1.372,
                0.974,
                0.293,
                1.446 - j * 0.153,
                DARKGREY,
                "stone",
            )
        for x in (2.566, 3.857):
            self.box(x, -2.429, -0.517, 0.037, 0.041, 1.62, IRON, "paint")
            self.box(x, -1.568, 1.049, 0.043, 1.826, 0.043, IRON, "paint")
        self.angles.append((np.pi, 0, 8.903))
        for x in (-1.245, 1.315):
            for z in (0.958, 3.788):
                opening(self, x, 0.066, z, 1.47, 1.288, 2, 1, FRAME)
        self.angles.pop()

    def higher(self):
        x = -2.492
        self.box(-4.335, -0.132, -0.855, 0.386, 0.315, 6.696, IVORY, "paint")
        opening(self, x, 0.082, 3.512, 1.426, 1.977, 1, 2, WHITE)
        self.box(x, -0.194, 2.706, 1.856, 0.41, 0.218, IVORY, "paint")
        for z in (3.526, 3.877, 4.022):
            self.box(x, -0.221, z, 1.521, 0.035, 0.039, IRON, "paint")
        for xx in np.linspace(x - 0.716, x + 0.716, 10):
            self.box(xx, -0.221, 3.526, 0.023, 0.028, 0.515, IRON, "paint")
        self.box(-2.716, -2.518, -1.352, 3.541, 0.316, 1.435, CLAY, "brick")
        for j in range(6):
            self.box(
                -4.044 + j * 0.513,
                -2.295,
                -0.059,
                0.766,
                0.815,
                1.511 + 0.11 * np.cos(j),
                HEDGE,
                "paint",
            )

    def step(self):
        # The paired and triple plans each step backwards as the road rises.
        triple = self.number == "4090"
        breaks = [-4, 2.487, 7.592, 14] if triple else [-4, 2.607, 9]
        edges = (9, 11, 13) if triple else (8, 10)
        backs = (5, 3, 1) if triple else (6, 3)
        ys = (0, 0.677, 1.421) if triple else (0, 0.864)
        for i, (l, r) in enumerate(pairwise(breaks)):
            part = self.shape.intersection(sh.box(l, -1, r, 18))
            # The front setback steps are deeper than the rises.
            h = (7.984, 8.434, 8.879)[i] if triple else self.high + ys[i] * 0.634
            prism(
                self,
                part,
                -1.733,
                h,
                BRICK,
                "brick",
                1,
                (5.074, 5.839, 6.588)[i] if triple else self.peak + ys[i],
                0.581 if triple else self.pitch,
                SLATE,
            )
            self.run(edges[i])
            if triple:
                self.entrance(i)
            else:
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

    def entrance(self, index):
        from old_holyrood import beam

        z = self.forecourt(index)
        self.door(-1.428, 0.973, z + 2.043, WHITE, boards=False, z=z)
        for x in (-1.43,) if index == 1 else (-1.625, -1.289):
            opening(
                self,
                x,
                0.182,
                z + 0.964,
                0.483 if index == 1 else 0.241,
                0.86,
                1,
                1,
                WHITE,
            )
        self.box(
            -0.633, -0.091, z + 0.908, 0.415, 0.121, 0.563, (164, 106, 62), "paint"
        )
        self.box(0.758, -0.176, z + 0.764, 2.162, 0.396, 1.65, FRAME, "paint")
        opening(self, 0.75, 0.412, z + 0.834, 2.046, 1.422, 3, 1, WHITE)
        self.box(0.75, -0.262, z + 0.659, 2.25, 0.506, 0.18, IVORY, "stone")
        self.poly(
            [
                (x, y, z + 2.74 + 0.418 * y)
                for x, y in (
                    (-2.254, -0.031),
                    (-2.254, -0.83),
                    (2.256, -0.83),
                    (2.256, -0.031),
                )
            ],
            SLATE,
            "tile",
        )
        self.box(0, -0.814, z + 2.291, 4.526, 0.097, 0.133, SLATE, "tile")
        for x in (-2.097, 2.073):
            beam(self, (x, -0.093, z + 1.892), (x, -0.707, z + 2.302), 0.057, FRAME, 4)
        opening(self, -1.368, 0.056, z + 3.522, 0.729, 1.11, 1, 1, FRAME)
        opening(self, 0.837, 0.051, z + 3.505, 1.62, 1.185, 2, 1, FRAME)
        for x, w in ((-1.368, 0.836), (0.837, 1.713)):
            self.box(x, -0.089, z + 3.396, w, 0.168, 0.112, IRON, "brick")
        self.box(0, -0.181, z + 4.695, 4.651, 0.464, 0.145, IVORY, "paint")
        self.box(0, -0.412, z + 4.797, 4.647, 0.115, 0.091, IRON, "paint")
        self.box(2.221, -0.119, -0.546, 0.103, 0.134, z + 5.412, IRON, "paint")

    def small_house(self):
        prism(self, self.shape, -1.684, 5.812, PALE, "paint", roof=None)
        for x in (-2.329, 2.307):
            self.hip(x - 2.302, -0.111, x + 2.302, 8.754, 5.781, self.high, 1, SLATE)
        for edge in (self.edge, 1):
            self.run(edge)
            for x in (-1.419, 1.421):
                if edge != self.edge or x > 0:
                    opening(self, x, 0.057, 3.393, 1.767, 1.318, 2, 1, FRAME)
                opening(self, x, 0.057, 0.861, 1.785, 1.419, 3, 1, FRAME)
            if edge == self.edge:
                for x in (-3.173, 3.173):
                    self.door(x, 0.824, 2.172, IRON, z=-0.083)
                    self.box(x, -0.325, 2.304, 1.476, 0.739, 0.153, SLATE, "tile")
            self.angles.pop()

    def generate(self):
        if self.number == "4092":
            self.access()
        elif self.number == "4088":
            self.white_pair()
        elif self.style == "seven":
            self.seven()
        elif self.style == "steps":
            self.step()
        elif self.style == "twin":
            self.small_house()
            self.higher()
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
            self.run(1)
            for x in (-1.741, 1.764):
                self.door(x, 1.429, 2.129, DARKGREY, double=True, z=-0.361)
            self.angles.pop()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
