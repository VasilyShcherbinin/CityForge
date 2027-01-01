"""College Street row and the two Threefield Lane returns."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/collegerow.json").read_bytes())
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


class College(Row):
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

    def course(self, x, y, z, w):
        self.box(x, y, z, w, 0.084, 0.139, (95, 61, 47), "brick")
        self.box(x, y - 0.014, z + 0.11, w, 0.093, 0.031, (177, 125, 79), "brick")

    def door(self, x, col):
        self.panel(x, 0.019, -0.149, 1.089, 2.557, BROWN)
        self.panel(x, 0.036, 0.049, 0.911, 2.052, col)
        for z in (0.209, 1.143):
            for s in (-1, 1):
                self.panel(x + s * 0.199, 0.048, z, 0.331, 0.804, (161, 157, 144))
                self.panel(x + s * 0.199, 0.054, z + 0.028, 0.28, 0.741, col)
        self.box(x + 0.316, -0.094, 1.114, 0.129, 0.084, 0.041, INK)
        self.box(x, -0.077, 0.693, 0.291, 0.059, 0.056, BROWN)
        self.light(x, 2.109, 0.963, 0.282, 0.059, PALE, 1)
        self.box(x, -0.029, 2.391, 1.238, 0.126, 0.203, FACING, "stone")
        self.box(x, -0.171, -0.663, 1.201, 0.426, 0.773, (111, 105, 97), "stone")

    def bay(self, x, span, hood=False):
        red = (147, 77, 59)
        # Individual angled cheeks with a single pane flanking the central pair.
        points = [
            (x - span * 0.491, 0.021),
            (x - span * 0.335, -0.563),
            (x + span * 0.335, -0.563),
            (x + span * 0.491, 0.021),
        ]
        prism(self, sh.Polygon(points), -0.681, 2.909, red, "brick")
        for j, ((x0, y0), (x1, y1)) in enumerate(pairwise(points)):
            self.angles.append((math.atan2(y1 - y0, x1 - x0), x0, y0))
            w = math.hypot(x1 - x0, y1 - y0)
            self.light(
                w * 0.5, 0.864, w - 0.027, 1.579, 0.069, WHITE, 2 if j == 1 else 1
            )
            for z, h, d, c in (
                (0.768, 0.119, 0.197, PALE),
                (2.416, 0.098, 0.234, WHITE),
                (2.563, 0.092, 0.367, WHITE),
                (2.701, 0.071, 0.416, INK),
            ):
                self.box(w * 0.5, -0.043, z, w + 0.071, d, h, c)
            if not hood:
                for u in np.arange(0.037, w, 0.093):
                    self.box(u, -0.118, 2.49, 0.054, 0.139, 0.103, FACING)
            self.angles.pop()
        if hood:
            self.box(x, -0.136, 2.601, span + 0.158, 0.792, 0.472, FACING)
            self.box(x, -0.14, 3.017, span + 0.237, 0.828, 0.101, SLATE)
        else:
            self.course(x, -0.043, 3.143, span + 0.431)
            for s in (-1, 1):
                self.box(
                    x + s * (span * 0.5 + 0.158),
                    -0.034,
                    2.811,
                    0.103,
                    0.111,
                    0.444,
                    BROWN,
                    "brick",
                )
        self.course(
            (x - span * 0.5 - 0.181) * 0.5, -0.044, 2.788, x - span * 0.5 - 0.181
        )
        right = x + span * 0.5 + 0.181
        self.course((self.w + right) * 0.5, -0.044, 2.788, self.w - right)
        for s in (-1, 1):
            xx = x + s * 0.422
            self.light(xx, 3.628, 0.736, 1.633, 0.043, WHITE, 1)
            self.box(xx, -0.039, 3.522, 0.917, 0.201, 0.127, PALE, "stone")
        self.box(x, -0.046, 5.278, 1.951, 0.167, 0.233, FACING, "stone")

    def corner(self):
        edge = 8.567
        main = self.plan.intersection(sh.box(-1, 1.39, 7, edge))
        prism(self, main, -0.793, 5.887, CLAY, "brick", roof=None)
        rest = self.plan.intersection(sh.box(-1, edge, 7, 14))
        prism(
            self, rest, -0.741, 7.215, CLAY, "brick", axis=0, ridge=self.w, rise=0.511
        )
        # Four edges of the hip. Only the eastern end of the ridge is folded.
        roof = [
            (-0.102, 1.241, 5.863),
            (5.216, 1.241, 5.863),
            (5.215, 9.197, 5.863),
            (-0.092, 9.197, 5.863),
        ]
        r0 = (3.836, 5.22, self.h)
        r1 = (5.228, 5.22, self.h)
        for pts in (
            [roof[0], roof[1], r1, r0],
            [roof[2], roof[3], r0, r1],
            [roof[3], roof[0], r0],
        ):
            self.poly(pts, NIGHT, "tile")
        self.poly([roof[1], roof[2], r1], CLAY, "brick")
        self.box(0.057, 5.284, 5.718, 0.209, 7.932, 0.144, INK)
        self.box(0.139, 5.316, 5.522, 0.313, 7.939, 0.198, FACING, "stone")
        self.angles.append((-math.pi * 0.5, 0, 9.464))
        self.panel(4.013, 0.049, -0.312, 8.076, 0.643, WHITE)
        self.course(4.016, -0.042, 2.772, 8.017)
        self.door(3.476, WHITE)
        for z in (0.813, 3.678):
            self.light(1.921, z, 0.914, 1.612, 0.072, WHITE, 1)
            self.box(1.921, -0.087, z + 1.584, 1.207, 0.223, 0.222, FACING, "stone")
        self.box(0.862, -0.149, -0.22, 0.086, 0.11, 5.828, CHAR)
        self.angles.pop()
        self.angles.append((0.0, 0.0, 1.39))
        self.bay(2.79, 2.344)
        self.panel(1.213, 0.043, -0.311, 2.384, 0.609, WHITE)
        self.angles.pop()
        self.box(1.247, 0.124, 0.307, 1.564, 0.103, 0.413, WHITE)
        logo(self, "COLLEGE", 1.247, -0.054, 0.588, 1.342, 0.133, CHAR, None)
        logo(self, "STREET", 1.247, -0.054, 0.429, 1.116, 0.112, CHAR, None)
        for x in (0.528, 1.947):
            self.box(x, 0.108, -0.546, 0.053, 0.076, 1.276, CHAR)
        self.box(0.046, 1.369, -0.763, 0.128, 0.089, 6.559, BROWN)
        self.box(1.181, 0.177, -0.784, 2.411, 0.173, 1.046, FACING, "stone")
        # The two small containers in the recess clear the Threefield Lane door.
        for j in range(2):
            self.box(
                0.648 + j * 0.593,
                10.214,
                -0.161,
                0.506,
                0.553,
                1.193,
                (48, 82 + j * 12, 52),
            )
            self.box(0.648 + j * 0.593, 10.197, 1.022, 0.559, 0.601, 0.091, INK)

    def house(self):
        n = self.n
        w = self.w
        x, d, y, back, bay, right = {
            "2319": (3.216, 0.954, 1.391, 8.507, 2.156, False),
            "2322": (1.733, 4.149, 1.298, 8.502, 2.282, True),
            "2326": (3.142, 0.936, 1.264, 8.287, 2.159, False),
            "2329": (1.429, 3.519, 1.198, 8.289, 1.941, True),
            "2331": (3.178, 0.969, 1.146, 8.267, 2.213, False),
        }[n]
        brick = (154, 77, 54) if n in ("2319", "2329") else (148, 84, 63)
        main = self.plan.intersection(sh.box(-1, y, 7, back))
        rear = self.plan.intersection(sh.box(-1, back, 7, 14))
        ridge = 5.142 if n in ("2319", "2322") else 4.937
        prism(
            self,
            main,
            -0.943,
            self.h,
            brick,
            "brick",
            axis=1,
            ridge=ridge,
            rise=0.589,
            roof=NIGHT,
        )
        prism(
            self,
            rear,
            -0.788,
            7.03,
            brick,
            "brick",
            axis=0,
            ridge=w if right else 0.054,
            rise=0.481,
            roof=SLATE,
        )
        self.angles.append((0, 0, y))
        self.bay(x, bay, n == "2322")
        self.door(d, WHITE if n != "2329" else (103, 104, 104))
        self.angles.pop()
        self.box(
            w * 0.5, 0.086, -0.869, w - 0.129, 0.164, 1.043, (119, 86, 65), "brick"
        )
        self.box(
            w * 0.5, 0.088, 0.148, w - 0.117, 0.178, 0.063, (163, 144, 125), "stone"
        )
        self.box(w * 0.5, y / 2, -0.603, w - 0.021, y, 0.638, (118, 111, 98), "stone")
        self.box(x, 0.151, -0.219, bay + 0.468, 0.181, 0.714, BROWN, "brick")
        self.box(x, 0.151, 0.448, bay + 0.503, 0.221, 0.081, PALE, "stone")
        self.box(d, 0.257, -0.584, 1.279, 0.517, 0.682, (129, 118, 104), "stone")
        if right:
            self.box(0.078, y - 0.116, -0.268, 0.091, 0.139, 6.134, SLATE)
        if n == "2319":
            self.box(4.634, 0.818, -0.241, 0.487, 0.494, 1.069, (46, 101, 66))
            self.box(4.634, 0.812, 0.811, 0.528, 0.556, 0.072, (53, 81, 51))
            self.box(3.822, 1.912, 5.214, 0.049, 0.055, 2.619, SLATE)
            self.box(3.822, 1.909, 7.622, 1.409, 0.048, 0.065, SLATE)
            for u in np.linspace(3.22, 4.434, 6):
                self.box(u, 1.911, 7.649, 0.026, 0.396, 0.044, SLATE)
        # Exposed return and chimney above the pair wall.
        if not right:
            self.box(0.283, ridge, 7.474, 0.495, 0.784, 1.514, brick, "brick")
            self.box(0.283, ridge, 8.941, 0.577, 0.898, 0.129, PALE)
        ix = 1 if n in ("2322", "2329") else 3
        width = self.face(ix)
        for z in (0.807, 3.623):
            self.light(width * 0.5, z, min(width * 0.47, 1.169), 1.391, 0.054, WHITE)
        self.angles.pop()

    def build(self):
        if self.n == "2291":
            p = self.plan.intersection(sh.box(-1, -1, 3.582, 8))
            prism(
                self, p, -0.948, self.h, STOCK, "brick", axis=0, ridge=1.573, rise=0.559
            )
            prism(self, self.plan - p, -0.901, 2.589, CLAY, "brick")
            self.door(1.862, INK)
            self.light(1.643, 3.022, 1.192, 1.229, 0.081, PALE)
            self.panel(4.183, 0.037, -0.117, 0.793, 2.149, TEAK)
            return
        if self.n == "2317":
            self.corner()
        else:
            self.house()
        y = {
            "2317": 1.39,
            "2319": 1.391,
            "2322": 1.298,
            "2326": 1.264,
            "2329": 1.198,
            "2331": 1.146,
        }[self.n]
        self.box(
            self.w * 0.5,
            y - 0.083,
            5.663,
            self.w + 0.017,
            0.245,
            0.166,
            FACING,
            "stone",
        )
        self.box(self.w * 0.5, y - 0.121, 5.798, self.w + 0.011, 0.201, 0.106, INK)
        for x in (0.119, self.w - 0.116):
            self.box(x, y - 0.093, 5.461, 0.142, 0.17, 0.231, FACING)


def build(m, key):
    s = College(rows()[key], REGISTER[key])
    s.build()
    for role, parts in s.parts.items():
        m.parts[role].extend(parts)
