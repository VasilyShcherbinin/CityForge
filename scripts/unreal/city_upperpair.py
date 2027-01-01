"""The two modern houses over the Undercroft, between Simnel Street and the gabled flats."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/upperpair.json").read_bytes())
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


class Pair(Row):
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

    def casing(self, x, z, w):
        self.panel(x, 0.069, z - 0.063, w + 0.109, 1.311, (115, 77, 57), "brick")
        self.panel(x, 0.092, z, w, 1.186, WHITE)
        self.panel(x, 0.116, z + 0.064, w - 0.12, 1.065, (90, 99, 98), "glass")
        for i in range(1, 6):
            self.panel(
                x + w * (i / 6 - 0.5),
                0.137,
                z + 0.029,
                0.026 if i % 2 else 0.056,
                1.107,
                WHITE,
            )
        for i in range(1, 4):
            self.panel(x, 0.143, z + i * 0.292, w - 0.069, 0.027, WHITE)
        self.box(x, -0.076, z - 0.097, w + 0.111, 0.219, 0.088, BROWN, "paint")
        self.box(x, -0.021, z + 1.16, w + 0.149, 0.142, 0.108, (169, 98, 76), "brick")

    def stone(self, a, b, y, lo, hi, depth=0.373):
        self.box(
            (a + b) / 2, y + depth / 2, lo, b - a, depth, hi - lo, (89, 89, 78), "stone"
        )
        for j, z in enumerate(np.arange(lo, hi - 0.11, 0.242)):
            x = a
            while x < b - 0.054:
                width = min(self.rng.uniform(0.28, 0.851), b - x)
                d = self.rng.uniform(0.032, 0.104)
                v = self.rng.uniform(0.71, 1.203)
                self.box(
                    x + width / 2,
                    y - d / 2,
                    z + 0.009,
                    width - 0.014,
                    d + 0.043,
                    min(0.223, hi - z - 0.015),
                    np.array((154, 149, 127)) * v,
                    "stone",
                )
                x += width
        self.box(
            (a + b) / 2,
            y + depth / 2,
            hi,
            b - a + 0.047,
            depth + 0.158,
            0.122,
            (126, 123, 103),
            "stone",
        )

    def house(self, spec):
        south = self.n == "2462"
        # Work in a single roof frame at number 38's north jamb.
        k = next(k for k, r in REGISTER.items() if r["unit"] == "2462")
        a, b = np.array(rows()[k]["outline"][0][:2])
        u = (b - a) / np.linalg.norm(b - a)
        self.angles[1] = (math.atan2(u[1], u[0]), *a)
        self.z = 0

        def locate(ring):
            return sh.set_precision(
                sh.Polygon((np.array(ring) - a) @ np.array([u, [-u[1], u[0]]]).T), 0.001
            )

        whole = locate(
            rows()[next(k for k, r in REGISTER.items() if r is spec)]["outline"][0]
        )
        main = whole.intersection(sh.box(-3.131, 0, 5, 9.507))
        red = (166, 91, 68)
        prism(self, whole, 6.714, 10.285, (139, 130, 109), "stone")
        prism(self, main, 10.264, 15.689, red, "brick", roof=None)
        # Four roof planes, clipped on the party line. Do not end either
        # roof at a different elevation on the two sides of that line.
        boundary = [(-3.277, -0.215), (4.78, -0.215), (4.78, 9.707), (-3.277, 9.707)]
        north = (0.711, 3.967)
        south_tip = (0.711, 5.526)
        for edges, points in [
            ([0, 1], [north]),
            ([1, 2], [south_tip, north]),
            ([2, 3], [south_tip]),
            ([3, 0], [north, south_tip]),
        ]:
            pts = [(*boundary[i], 15.887) for i in edges] + [
                (*p, 18.809) for p in points
            ]
            p = sh.Polygon([q[:2] for q in pts])
            cut = p.intersection(
                sh.box(-5 if not south else 0, -2, 0 if not south else 6, 11)
            )
            if cut.area < 0.002:
                continue
            normal = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))

            def height(x, y, normal=normal, origin=pts[0]):
                return (
                    origin[2]
                    - np.dot(normal[:2], np.subtract((x, y), origin[:2])) / normal[2]
                )

            self.poly(
                [
                    (x, y, height(x, y))
                    for x, y in sh.orient_polygons(cut).exterior.coords[:-1]
                ],
                (69, 67, 67),
                "tile",
            )
        rear = whole.intersection(sh.box(-6, 9.507, 6, 16))
        prism(
            self, rear, 10.217, 14.445, red, "brick", axis=1, ridge=10.438, rise=0.753
        )
        lo, hi = (0, 4.759) if south else (-3.272, 0)
        x = (lo + hi) * 0.5
        self.box(x, 4.763, 15.64, hi - lo, 9.868, 0.265, WHITE, "paint")
        self.box(x, -0.216, 15.783, hi - lo, 0.094, 0.136, SLATE, "paint")
        for z in (11.084, 14.229):
            self.casing(3.183 if south else -1.412, z, 1.684)
        center = 0.811
        if south:
            self.box(center, -0.119, 12.601, 2.284, 0.239, 0.216, WHITE, "ashlar")
        v = 1.277 if south else 0.313
        self.panel(v, 0.056, 10.304, 0.821, 2.274, TEAK)
        self.light(v, 11.497, 0.698, 0.933, 0.091, BROWN, 2)
        self.panel(v, 0.108, 10.481, 0.651, 0.822, (78, 51, 39))
        self.box(v - 0.311, -0.148, 11.276, 0.043, 0.071, 0.091, BUFF, "paint")
        # Rough wall beside the narrow southern stair. A continuous raised
        # terrace beneath both doors covers the unmodelled interior vault.
        left, right = (0, 2.975) if south else (-3.135, 0)
        self.stone(left, right, -1.86, 7.019, 10.227)
        self.box(
            (left + right) / 2, -0.852, 7.08, right - left, 1.522, 3.261, SLATE, "stone"
        )
        if south:
            self.stone(4.127, 4.502, -1.861, 7.01, 10.203, 1.814)
            for j in range(11):
                self.box(
                    3.559,
                    -1.829 + 0.161 * j,
                    7.37,
                    1.135,
                    0.173,
                    0.794 + 0.209 * j,
                    SLATE,
                    "stone",
                )
            self.box(3.604, 1.906, 16.051, 0.563, 0.838, 2.406, red, "brick")
            self.box(3.604, 1.906, 18.451, 0.699, 0.938, 0.167, BROWN, "brick")
            self.pole(0.768, -0.122, 0.053, 12.627, 15.842, TEAK, 8)
            # View into Simnel Street shows railings along the light well.
            self.angles.append((math.pi * 0.5, 4.558, -1.69))
            for x in np.linspace(0, 9.685, 57):
                self.box(x, -0.036, 7.551, 0.033, 0.031, 1.721, INK, "paint")
            for z in (7.856, 9.142):
                self.box(4.842, -0.043, z, 9.734, 0.06, 0.057, INK, "paint")
            self.angles.pop()
        else:
            for x in np.linspace(-4.229, -3.224, 9):
                self.box(x, 0.098, 7.59, 0.031, 0.043, 2.231, INK, "paint")
            for z in (8.26, 9.673):
                self.box(-3.731, 0.091, z, 1.057, 0.052, 0.045, INK, "paint")
            self.box(-2.9, -0.071, 10.294, 0.347, 0.199, 2.617, red, "brick")
        # Small climbing plants and planter above the stone coping.
        for j in range(17):
            x = self.rng.uniform(left + 0.11, right - 0.11)
            self.box(
                x,
                -1.517,
                10.312,
                0.139,
                0.283,
                self.rng.uniform(0.127, 0.391),
                self.rng.choice([(71, 85, 44), (80, 112, 63), (95, 125, 86)]),
                "plain",
            )


def build(m, key):
    site = Pair(rows()[key], REGISTER[key])
    site.house(REGISTER[key])
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
