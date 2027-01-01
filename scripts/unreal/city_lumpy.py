"""Lumpy Lane end terrace and the stepped Northam Road flats."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import IVORY
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/lumpy.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


from old_holyrood import beam
from precinct_north import logo

BRICK = (152, 85, 55)
CREAM = (213, 204, 179)
WOOD = (109, 76, 55)
OAK = (82, 61, 47)
IRON = (80, 88, 92)
ROOF = (128, 138, 144)
PALE = (147, 155, 158)
STONE = (146, 137, 126)


class Plot(Terrace):
    def balcony(self, x, y, z, w, screen=False):
        self.box(x, y - 0.55, z - 0.162, w, 1.211, 0.175, IRON, "paint")
        for u in np.linspace(x - w / 2, x + w / 2, 1 + round(w / 0.109)):
            self.box(u, y - 1.087, z - 0.053, 0.036, 0.039, 1.142, IRON, "paint")
        self.box(x, y - 1.088, z + 1.043, w + 0.048, 0.064, 0.051, IRON, "paint")
        for sign in (-1, 1):
            for p in np.arange(0.049, 1.071, 0.11):
                self.box(
                    x + w * 0.5 * sign,
                    y - p,
                    z - 0.031,
                    0.032,
                    0.033,
                    1.102,
                    IRON,
                    "paint",
                )
            self.box(
                x + w * 0.5 * sign,
                y - 0.534,
                z + 1.043,
                0.054,
                1.077,
                0.051,
                IRON,
                "paint",
            )
        if screen:
            for p in np.linspace(-w * 0.476, w * 0.476, 25):
                self.box(
                    x + p,
                    y - 1.134,
                    z - 0.05,
                    w * 0.037,
                    0.037,
                    1.167,
                    (146, 133, 115),
                    "paint",
                )

    def end_house(self):
        w = self.width
        one = self.label == "1"
        b = self.base
        # Step back only the brick bay to leave a deep timber soffit over
        # both the balcony and the projected pale render panel.
        left = -w * 0.25
        part = self.shape.difference(sh.box(-5, -2, -0.032, 0.817))
        prism(
            self,
            part,
            -1.162,
            self.high,
            BRICK,
            "brick",
            1,
            self.peak,
            self.pitch,
            roof=None,
        )
        roof = [(x, y, self.high - y * self.pitch) for x, y in self.q[:-1]]
        for j in (2, 3) if one else (0, 1):
            roof[j] = (roof[j][0], -0.992, self.high + 0.992 * self.pitch)
        # Mitre the two projecting eaves at their common party line.
        j = 3 if one else 0
        roof[j] = (2.329119 if one else -2.363825, -0.992, roof[j][2])
        self.poly(roof, ROOF, "paint")
        for a, c in pairwise(roof + [roof[0]]):
            self.poly(
                [(a[0], a[1], a[2] - 0.248), (c[0], c[1], c[2] - 0.248), c, a],
                PALE,
                "paint",
            )
        for j in np.arange(-0.982, 0.782, 0.158):
            y = min(0.807, j + 0.154)
            self.poly(
                [
                    (
                        side * (w / 2 + 0.165967 * t if (side == 1) == one else w / 2),
                        t,
                        self.high - t * self.pitch - 0.232,
                    )
                    for side, t in [(-1, y), (1, y), (1, j), (-1, j)]
                ],
                WOOD if j < 0 else OAK,
                "paint",
            )
        self.box(
            w * 0.25,
            -0.051,
            -0.354,
            w * 0.5 + 0.042,
            0.115,
            self.high + 0.254,
            CREAM,
            "paint",
        )
        if one:
            self.box(
                -w * 0.5 + 0.066,
                0.269,
                -0.459,
                0.162,
                1.141,
                self.high + 0.308,
                CREAM,
                "paint",
            )
        opening(self, left, -0.763, b + 0.634, 1.341, 1.365, 2, 1, IRON)
        opening(self, left, -0.761, b + 2.824, 1.338, 2.013, 2, 1, IRON)
        self.balcony(left, 0.718, b + 2.818, w * 0.5 - 0.084, one)
        # Bracket, restrained grey satellite dish and timber canopy.
        self.box(-0.248, 0.557, b + 4.833, 0.067, 0.426, 0.311, IRON, "paint")
        for t1, t2 in pairwise(np.linspace(0, 2 * np.pi, 17)):
            self.poly(
                [
                    (-0.3, 0.297, b + 5.122),
                    (-0.3 + 0.213 * np.cos(t1), 0.359, b + 5.122 + 0.179 * np.sin(t1)),
                    (-0.3 + 0.213 * np.cos(t2), 0.359, b + 5.122 + 0.179 * np.sin(t2)),
                ],
                PALE,
                "paint",
            )
        x = w * 0.25
        self.box(x, -0.127, b - 0.051, 1.302, 0.126, 3.376, OAK, "paint")
        for j in np.arange(b + 0.021, b + 3.321, 0.174):
            self.box(x, -0.191, j, 1.271, 0.04, 0.021, WOOD, "paint")
        opening(self, x, 0.157, b + 3.346, 1.269, 1.128, 2, 1, IRON)
        self.box(x, -0.24, b - 0.021, 0.942, 0.116, 2.043, IRON, "paint")
        for j in (-0.146, 0.146):
            self.box(
                x + j, -0.308, b + 1.126, 0.159, 0.054, 0.806, (98, 115, 120), "glass"
            )
        self.box(x, -0.341, b + 0.861, 0.287, 0.043, 0.058, (168, 137, 76), "paint")
        self.box(x, -0.64, b + 2.104, 1.309, 1.023, 0.085, IRON, "paint")
        for j in (-0.548, 0.548):
            beam(
                self,
                (x + j, -0.198, b + 3.18),
                (x + j, -1.067, b + 2.169),
                0.021,
                IRON,
                5,
            )
        self.box(0.239, -0.184, b + 1.826, 0.157, 0.163, 0.157, IVORY, "paint")
        if not one:
            for j, clr in enumerate(((79, 104, 48), (61, 84, 66))):
                x = 0.108 * (-1) ** j - 0.31 * j
                y = -0.786 - 0.505 * j
                z = self.surface(x, y)
                self.box(x, y, z - 0.162, 0.495, 0.478, 1.138, clr, "paint")
                self.box(
                    x,
                    y,
                    z + 0.94,
                    0.52,
                    0.522,
                    0.096,
                    (61, 79, 94) if j else clr,
                    "paint",
                )
                logo(self, "2", x, 0.308 - y, z + 0.778, 0.285, 0.131, IVORY, None)
            for x in (-0.716, 1.714):
                z = self.surface(x, -2.313)
                self.box(
                    x, -2.313, z - 0.283, 0.139, 0.148, 1.089, (134, 114, 89), "paint"
                )
        self.run(0 if one else 3)
        for j in (-1, 1):
            x = j * 1.82
            self.box(x, -0.112, 1.818, 1.376, 0.147, 2, WOOD, "paint")
            opening(self, x, 0.178, 0.174, 1.471, 1.992, 2, 1, IRON)
            opening(
                self,
                x,
                0.178,
                3.632,
                1.287 if j > 0 else 0.606,
                1.316,
                2 if j > 0 else 1,
                1,
                IRON,
            )
        self.angles.pop()
        if one:
            self.box(
                -3.351, 13.716, -0.722, 0.146, 5.038, 2.642, (127, 72, 55), "brick"
            )
            self.box(-3.351, 13.716, 1.896, 0.188, 5.052, 0.093, OAK, "stone")

    def flats(self):
        # The 2024 cloud shows three distinct shelves rather than a continuous
        # pitched slab. Keep the v2 back edge while the lateral offset is checked.
        for left, right, top, floors, count in [
            (-20.267, -7.317, 10.113, 3, 4),
            (-7.317, 3.464, 12.955, 4, 4),
            (3.464, 20.17, 15.784, 5, 6),
        ]:
            part = self.shape.intersection(sh.box(left, 1.96, right, 9))
            prism(self, part, -1.316, top, BRICK, "brick", 1, 0, 0.091, ROOF)
            bay = (right - left) / count
            for orient, y in ((0, 1.96), (np.pi, 6.971)):
                self.angles.append((orient, (left + right) * 0.5, y))
                for i in range(count):
                    x = bay * (i + 0.5 - count / 2)
                    if i == count - 1:
                        self.box(
                            x,
                            -0.059,
                            -0.352,
                            bay,
                            0.134,
                            top - y * 0.091 + 0.311,
                            CREAM,
                            "paint",
                        )
                    for j in range(floors):
                        z = 0.206 + 2.986 * j
                        if i == 1 and j:
                            opening(self, x, 0.083, z, 1.448, 2.153, 2, 1, IRON)
                            self.balcony(x, -0.079, z, bay * 0.868)
                        elif not j and i == 1:
                            opening(self, x, 0.088, z, 1.485, 2.254, 2, 2, IRON)
                        else:
                            opening(
                                self,
                                x,
                                0.133,
                                z + 0.683,
                                0.685 if i == count - 1 else 1.55,
                                1.298,
                                2,
                                1,
                                IRON,
                            )
                self.box(
                    0,
                    -0.092,
                    top - y * 0.091 - 0.432,
                    right - left,
                    0.203,
                    0.433,
                    ROOF,
                    "paint",
                )
                self.angles.pop()
        for x, h in [(-7.317, 12.114), (3.464, 14.921)]:
            self.box(x, 7.045, -0.523, 1.141, 0.177, h + 0.618, IRON, "paint")
            for z in np.arange(0.419, h - 1.033, 1.314):
                self.box(x, 7.159, z, 0.998, 0.107, 1.217, (74, 105, 98), "glass")
        self.angles.append((-np.pi / 2, -20.267, 4.247))
        self.box(-1.961, -0.092, -0.307, 1.449, 0.199, 9.899, CREAM, "paint")
        for z in (1.013, 4.023, 7.045):
            opening(self, 0.046, 0.142, z, 1.067, 1.349, 1, 1, IRON)
        self.angles.pop()
        self.paving(self.shape.intersection(sh.box(-25, -1, 25, 1.96)))

    def generate(self):
        if self.style == "flats":
            self.flats()
        else:
            self.end_house()


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
