"""The continuous three-storey painted terrace at Broad Green.

Use its eastern elevation even where the closest road is an end street.
One common roof datum is supported by the 13 southern surveys and the
photographed roof line at both the street and the garden. Leave the
northern house open in the audit while its mixed returns are unresolved.
"""

import json
import math
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    BRASS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    WHITE,
    House,
)
from port_harbour import opening
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/broad.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
PAINT = {
    "ivory": IVORY,
    "emerald": (67, 160, 114),
    "ochre": (191, 142, 71),
    "cream": (216, 204, 163),
    "lilac": (207, 202, 219),
    "peach": (219, 157, 130),
    "lemon": (219, 203, 131),
    "sky": (135, 167, 193),
    "aqua": (130, 192, 178),
    "rose": (209, 145, 139),
    "periwinkle": (157, 170, 210),
    "butter": (224, 203, 145),
    "salmon": (232, 146, 126),
    "sage": (138, 180, 113),
}
DOORS = {
    "white": WHITE,
    "claret": (90, 41, 37),
    "navy": (42, 55, 69),
    "forest": (44, 69, 55),
    "brown": (96, 54, 39),
}


class Terrace(House):
    def __init__(self, row, spec):
        self.n = spec["number"]
        self.colour = PAINT[spec["colour"]]
        self.door = DOORS[spec["door"]]
        self.frame = FRAME
        p = np.asarray(row["outline"][0])
        self.origin = (p[2] + p[3]) / 2
        self.width = np.linalg.norm(p[3] - p[2])
        self.u = (p[3] - p[2]) / self.width
        self.v = np.array([-self.u[1], self.u[0]])
        self.plan = (p - self.origin) @ np.stack([self.u, self.v]).T
        Site.__init__(self, *self.origin, 5.525, math.atan2(*self.u[::-1]))

    def lobby(self, side):
        x = side * (self.width / 2 - 0.723)
        z = 0.04
        depth = {13: 0.71, 17: 0.79, 23: 0.85, 27: 0.73, 31: 0.89}.get(self.n, 0.123)
        # Each pair meets under one canopy. Only the enclosed halves project.
        if depth > 0.2:
            self.box(x, -depth / 2, z - 0.329, 1.316, depth, 2.478, self.door, "paint")
            self.angles.append((-side * math.pi / 2, x - side * 0.661, -depth / 2))
            opening(self, 0, 0.021, 0.94, depth - 0.19, 0.986, 1, 1, self.door)
            self.angles.pop()
        self.box(x, -depth, 0.021, 1.064, 0.134, 2.117, IVORY)
        self.box(x, -depth - 0.082, 0.058, 0.934, 0.072, 2.009, self.door, "paint")
        if self.n == 29:
            for j in range(16):

                def pt(i):
                    return (
                        x + 0.236 * math.cos(i * math.pi / 8),
                        -depth - 0.134,
                        1.426 + 0.402 * math.sin(i * math.pi / 8),
                    )

                self.poly(
                    [(x, -depth - 0.134, 1.426), pt(j), pt(j + 1)],
                    (73, 91, 99),
                    "glass",
                )
        else:
            opening(
                self,
                x,
                depth + 0.139,
                0.937,
                0.707,
                0.917,
                2 if self.n in (13, 15, 19, 23) else 1,
                1,
                self.door,
            )
        self.box(x, -depth - 0.157, 0.701, 0.271, 0.047, 0.054, BRASS)
        self.box(x + 0.355, -depth - 0.153, 0.93, 0.066, 0.081, 0.143, BRASS)
        self.box(x, -0.599, -1.045, 1.247, 1.535, 1.084, ASH, "stone")
        cover = side * (self.width * 0.5 - 0.789)
        self.box(cover, -0.591, 2.145, 1.576, 1.274, 0.097, IVORY)
        self.box(cover, -0.601, 2.238, 1.576, 1.31, 0.064, SLATE)
        if self.n in (7, 15, 23, 29):
            self.pole(x - side * 0.671, -1.119, 0.028, -0.462, 2.169, DARK, 8)

    def garden(self, side):
        x = -side * 0.924
        z = self.surface(x, -2.117)
        h = 0.493 if self.n != 29 else 0.316
        colour = {
            15: (151, 57, 46),
            17: HEATH,
            21: (105, 77, 66),
            29: (222, 158, 142),
        }.get(self.n, HEATH)
        self.box(x, -2.117, z - 0.43, 2.685, 0.199, h + 0.43, colour, "brick")
        if self.n == 29:
            # Open pattern in the small pink screen. Do not fill it with a solid wall.
            for i in range(12):
                self.box(
                    x - 1.274 + i * 0.232, -2.117, z + h, 0.076, 0.145, 0.194, colour
                )
            h += 0.194
        self.box(x, -2.117, z + h - 0.008, 2.706, 0.235, 0.049, colour)
        self.box(
            x - side * 1.267,
            -1.051,
            z - 0.402,
            0.154,
            2.059,
            h + 0.414,
            colour,
            "brick",
        )

    def draw(self):
        side = 1 if self.n % 4 == 1 else -1
        top = 13.34 - self.z
        prism(
            self, sh.Polygon(self.plan), -1.897, top, self.colour, "paint", roof=SLATE
        )
        self.box(0, -0.043, top - 0.057, self.width, 0.166, 0.086, SLATE)
        self.box(0, -0.054, -1.092, self.width, 0.162, 1.124, HEATH, "brick")
        self.light(-side * 0.804, 0.051, 0.739, 1.931, 1.171, 3)
        self.light(0, 0.036, 3.196, 2.601, 1.419, 3)
        for x in (-1.143, 1.143):
            self.light(x, 0.044, 5.918, 1.085, 1.121, 2)
        self.lobby(side)
        self.garden(side)
        # Recessed service doors and paired upper lights on the garden side.
        rear = (self.plan[0] + self.plan[1]) / 2
        self.angles.append((math.pi, *rear))
        self.box(side * 1.149, -0.073, -0.383, 0.98, 0.171, 2.458, self.door, "paint")
        self.light(-side * 0.715, 0.076, 0.813, 1.364, 1.116, 2)
        for x in (-1.131, 1.131):
            for z in (3.278, 5.914):
                self.light(x, 0.061, z, 1.034, 1.142, 2)
        self.angles.pop()


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in data["extension"] if r["id"] in KEYS}


def build(m, key):
    home = Terrace(rows()[key], REGISTER[key])
    home.draw()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
