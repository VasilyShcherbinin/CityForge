"""The narrow hipped front at 37B Victoria Road and the two rear breaks in the EA survey."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/victoria37.json").read_bytes())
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


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class Shop(Row):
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

    def body(self):
        # The two small court surfaces follow the source 8 m TIN. The gate
        # screens the rear strip from the vehicle lane. No collision change.
        heights = np.asarray(json.loads(REPORT.read_bytes())["terrain"]["cm"]) * 0.01
        angle, ax, ay = self.angles[1]

        def grade(x, y):
            u = (2240 + ax + math.cos(angle) * x - math.sin(angle) * y) / 8
            v = (1600 - ay - math.sin(angle) * x - math.cos(angle) * y) / 8
            i, j = int(u), int(v)
            u, v = u - i, v - j
            return (
                heights[j, i] * (1 - max(u, v))
                + heights[j + 1, i + 1] * min(u, v)
                + max(0, u - v) * heights[j, i + 1]
                + max(0, v - u) * heights[j + 1, i]
                - 10.48
            )

        for x0, y0, y1 in ((1.809, 8.439, 13.015), (2.988, 25.62, 30.48)):
            for a, b in pairwise(np.linspace(x0, 7.744, 13)):
                for c, d in pairwise(np.linspace(y0, y1, 11)):
                    self.poly(
                        [
                            (x, y, grade(x, y) + 0.044)
                            for x, y in ((a, c), (b, c), (b, d), (a, d))
                        ],
                        (119, 114, 106),
                        "stone",
                    )
        # The grade at the street edge is 0.6 to 1.45 above the plot datum.
        prism(
            self,
            self.plan.intersection(sh.box(0.731, -1, 8, 8.487)),
            -1.322,
            7.16,
            (204, 186, 164),
            "paint",
        )
        prism(
            self,
            self.plan.intersection(sh.box(-1, -1, 0.731, 6.897)),
            -1.141,
            4.747,
            (114, 72, 49),
            "brick",
        )
        roof = (76, 73, 66)
        # Four real slopes meet a short ridge over the shop. Rear edge
        # steps over the side access with a small eaves overhang.
        a = (0.57, -0.119, 7.138)
        b = (7.859, -0.119, 7.138)
        c = (7.859, 8.617, 7.138)
        d = (1.826, 8.617, 7.138)
        west = (4.29, 3.526, 8.875)
        east = (4.29, 4.526, 8.875)
        cut = (1.826 - 0.57) / (4.29 - 0.57)
        q = 7.138 + cut * (8.875 - 7.138)
        p = (1.826, 8.617 - cut * (8.617 - 4.526), q)
        l = (1.826, 6.876, q)
        e = (0.57, 6.876, 7.138)
        # Clip to the return of the hall. The L-shaped western hip
        # terminates in two cut ends against the party wall.
        self.poly([l, p, (1.826, p[1], 7.126), (1.826, 6.876, 7.126)], SLATE, "paint")
        self.poly([l, e, (0.57, 6.876, 7.126), (1.826, 6.876, 7.126)], SLATE, "paint")
        for panel in [
            [a, b, west],
            [b, c, east, west],
            [c, d, p, east],
            [p, l, west, east],
            [l, e, a, west],
        ]:
            self.poly(panel, roof, "tile")
        self.box(4.29, 4.024, 8.799, 0.146, 1.134, 0.157, (92, 81, 76), "tile")
        # The visible white upper floor is one unit between the earlier hall
        # entrance and the narrow gap before the taller group to the south.
        self.box(4.24, -0.077, 4.261, 7.031, 0.169, 2.841, (214, 201, 183), "paint")
        self.box(4.24, -0.138, 7.014, 7.291, 0.314, 0.166, (102, 95, 86), "paint")
        self.box(4.239, -0.114, 6.935, 7.24, 0.253, 0.095, WARM, "paint")
        for x in (1.97, 5.747):
            self.light(x, 4.744, 1.225, 1.864, 0.188, WHITE, 2)
            self.box(x, -0.24, 4.625, 1.414, 0.275, 0.123, WHITE, "ashlar")
            self.box(x, -0.109, 6.635, 1.453, 0.28, 0.103, (206, 191, 163), "ashlar")
        self.box(3.318, -0.208, 6.697, 0.196, 0.199, 0.136, CHAR, "paint")
        self.box(7.681, -0.167, 0.178, 0.103, 0.137, 6.909, SLATE, "paint")
        self.box(4.19, -0.11, 4.157, 7.199, 0.221, 0.133, TEAK, "paint")
        self.box(0.446, -0.061, 0.609, 0.737, 0.159, 2.918, TEAK, "paint")
        self.light(0.43, 1.947, 0.539, 1.102, 0.174, TEAK, 1)
        self.box(4.331, -0.089, 0.526, 6.457, 0.206, 3.124, WHITE, "paint")
        self.light(1.924, 1.599, 1.063, 1.762, 0.221, PALE, 1)
        self.box(1.914, -0.181, 1.258, 1.237, 0.111, 0.393, PALE, "paint")
        self.box(2.332, -0.299, 2.118, 0.077, 0.11, 0.254, CHAR, "paint")
        for x in np.linspace(3.196, 6.831, 4):
            self.light(x, 1.712, 1.25, 1.797, 0.204, WHITE, 1)
            self.box(x, -0.211, 1.636, 1.256, 0.217, 0.085, PALE, "ashlar")
        self.box(4.248, -0.193, 3.527, 6.856, 0.45, 0.68, (213, 206, 190), "paint")
        self.box(4.251, -0.427, 3.531, 6.854, 0.057, 0.056, (158, 146, 137), "paint")
        for x in (1.422, 3.363, 5.434, 7.036):
            self.box(x, -0.339, 3.454, 0.183, 0.149, 0.046, PALE, "paint")
        # Closed service gate in the party-wall gap.
        self.box(7.539, -0.046, 0.153, 0.459, 0.162, 2.627, (122, 56, 54), "paint")
        self.angles.append((math.pi, 7.704, 8.485))
        for x in (1.356, 4.338):
            self.light(x, 4.926, 1.341, 1.386, 0.076, PALE, 2)
        self.box(1.637, -0.058, -0.885, 1.156, 0.141, 2.531, SLATE, "paint")
        self.angles.pop()
        rear = self.plan.intersection(sh.box(-1, 12.972, 8, 25.72))
        prism(
            self,
            rear,
            -1.412,
            3.637,
            STOCK,
            "brick",
            axis=0,
            ridge=1.76,
            rise=0.215,
            roof=(115, 111, 99),
        )
        self.box(7.752, 19.378, 2.236, 0.168, 12.61, 0.145, CHAR, "paint")
        self.box(4.45, 12.906, -0.944, 2.806, 0.167, 2.739, PITCH, "paint")
        for j in range(17):
            self.box(
                4.45, 12.794, -0.766 + 0.146 * j, 2.602, 0.071, 0.061, SLATE, "paint"
            )
        self.box(7.739, 10.663, -1.096, 0.136, 4.393, 2.165, (105, 70, 43), "brick")
        self.box(5.39, 30.514, -1.137, 4.783, 0.18, 2.726, TEAK, "paint")
        for x in np.linspace(3.126, 7.685, 22):
            self.box(x, 30.627, -0.37, 0.152, 0.058, 1.934, (116, 80, 58), "paint")


def build(m, key):
    site = Shop(rows()[key], REGISTER[key])
    site.body()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
