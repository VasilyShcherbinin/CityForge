"""Millbrook Road East. Office conversions, workshops and paired houses.

Retain EA-derived wings in the local frontage frame. Street photography
informs visible elevations only. House numbers in the ledger are locators.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    COLOURS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
)
from city_college import frame
from city_northbrook import Northbrook
from city_northumberland import Northumberland
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/millbrook.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Millbrook(Northumberland):
    def __init__(self, row, spec):
        self.number = n = spec["unit"]
        self.kind = spec["type"]
        self.origin, self.u, self.v, self.q = frame(row, "Millbrook")
        Site.__init__(
            self, *self.origin, row["ground"], math.atan2(self.u[1], self.u[0])
        )
        self.shape = sh.Polygon(self.q)
        self.wall, self.panel, self.door = [COLOURS[c] for c in spec["finish"]]
        self.role = (
            "brick"
            if spec["finish"][0] not in ("white", "cream", "pale", "grey")
            else "paint"
        )
        self.frame = FRAME
        self.tile = TILES if spec["tiles"] == "red" else SLATE
        self.hand = 1 if spec["door"] == "right" else -1
        self.depth = self.shape.bounds[3]
        edge = self.q[self.q[:, 1] < 0.24, 0]
        self.x = (edge.max() + edge.min()) / 2
        self.w = np.ptp(edge)
        self.base = max(0.061, self.surface(self.x, -0.426) + 0.155)
        Northbrook.profile(self, row)
        if n in (
            "66",
            "68",
            "70",
            "72",
            "74",
            "76",
            "78",
            "26",
            "28",
            "30",
            "32",
            "34",
            "36",
            "40",
        ):
            self.cut = min(y for y in self.q[:, 1] if y > 8.35)
            if n == "68":
                self.cut = 9.524
            self.peak = self.cut / 2
            self.pitch = 0.413
            self.high = 8.612 if n == "40" else 7.831 if n in ("76", "78") else 7.681
            self.tail = []
            if self.depth > self.cut + 0.01:
                stop = min(self.depth, self.cut + 5.05)
                self.tail = [(self.cut, stop, 5.92)]
                if self.depth > stop + 0.01:
                    self.tail.append((stop, self.depth, 2.967))
        elif n in ("50", "52", "54", "56", "58", "60", "62", "64"):
            self.high, self.peak, self.pitch = 7.565, 4.438, 0.521
            self.cut, self.tail = self.depth, []
        elif n in ("3", "5", "7", "9"):
            self.high, self.peak, self.pitch = 9.042, 4.739, 0.661
        elif n == "Edith":
            self.high, self.peak, self.pitch = 8.107, 4.767, 0.463
        elif n in (
            "Rise",
            "Garage",
            "1",
            "12",
            "16",
            "18-20",
            "11",
            "Block",
            "48",
            "Anglo",
            "Portman",
            "57-59",
        ):
            self.high, self.peak, self.pitch = {
                "Rise": (19.404, 0, 0),
                # Stable rear roof interval. Tall canopy and near-zero
                # roadside returns give no reliable slope at this scale.
                "Garage": (3.075, 0, 0),
                "1": (11.43, 10.34, 0.301),
                "12": (9.139, 8.49, 0.216),
                "16": (11.82, 0, 0),
                "18-20": (8.837, 0, 0),
                "11": (9.115, 0, 0),
                "Block": (10.546, 7.842, 0.369),
                "48": (7.947, 0, 0.481),
                "Anglo": (12.094, 4.435, 0.746),
                "Portman": (8.879, 6.29, 0.226),
                "57-59": (6.916, 0, 0),
            }[n]
        self.eave = self.high - self.pitch * self.peak

    def region(self, bounds, top, axis=1, peak=None, pitch=0):
        prism(
            self,
            self.shape.intersection(sh.box(*bounds)),
            -1.26,
            top,
            self.wall,
            self.role,
            axis,
            peak,
            pitch,
            self.tile,
        )

    def front_hip(self):
        # Intersect the side and street pitches exactly at both hip lines.
        planes = [(0.481, 0, 7.947), (-0.481, 0, 7.947), (0, 0.413, 6.127)]
        for a, b, c in planes:
            poly = self.shape
            for other in planes:
                if other == (a, b, c):
                    continue
                dx, dy, dz = np.subtract([a, b, c], other)
                normal = np.array([dx, dy])
                origin = -dz * normal / (normal @ normal)
                v = np.array([-dy, dx]) * 140
                u = normal * 140
                poly = poly.intersection(
                    sh.Polygon([origin + v, origin - v, origin - v - u, origin + v - u])
                )

            def top(x, y, a=a, b=b, c=c):
                return a * x + b * y + c

            for face in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
                self.poly(
                    [
                        (x, y, top(x, y))
                        for x, y in list(sh.orient_polygons(face).exterior.coords)[:-1]
                    ],
                    self.tile,
                    "tile",
                )
        for (x, y), (r, t) in pairwise(self.q):
            zs = [0, 1]
            for i, (a, b, c) in enumerate(planes):
                for d, e, f in planes[:i]:
                    delta = (a - d) * (r - x) + (b - e) * (t - y)
                    if abs(delta) < 1e-7:
                        continue
                    u = ((d - a) * x + (e - b) * y + f - c) / delta
                    if 0.001 < u < 0.999:
                        zs.append(u)

            def point(tau, x=x, y=y, t=t, r=r):
                l = x + tau * (r - x)
                p = y + tau * (t - y)
                return l, p, min(a * l + b * p + c for a, b, c in planes)

            for l, h in pairwise(sorted(set(zs))):
                u, v = point(l), point(h)
                self.poly([(*u[:2], -1.26), (*v[:2], -1.26), v, u], self.wall, "brick")

    def forecourt(self, x0, x1, back):
        for a, b in pairwise(np.linspace(back, 0.144, 9)):
            for l, r in pairwise(np.linspace(x0, x1, 5)):
                self.poly(
                    [
                        (x, y, self.surface(x, y) + 0.063)
                        for x, y in [(l, a), (r, a), (r, b), (l, b)]
                    ],
                    (136, 129, 119),
                    "plain",
                )

    def workshop_front(self):
        b = self.box
        self.forecourt(-15.31, 15.39, -5.427)
        # The axial shutter and the left roof rise under a tiled gable,
        # with exposed red brick below the common cladding line.
        tawny = (163, 125, 98)
        self.poly(
            [
                (-15.776, -0.172, 3.137),
                (-2.178, -0.172, 3.137),
                (-2.178, -0.172, 8.742),
                (-15.776, -0.172, 3.551),
            ],
            tawny,
            "tile",
        )
        for j, z in enumerate(np.arange(3.177, 8.709, 0.269)):
            a = max(-15.776, -2.179 - (8.742 - z) / 0.383)
            w = -2.178 - a
            if w < 0.08:
                continue
            b(a + w / 2, -0.191, z, w, 0.048, 0.028, (87, 68, 56))
            for x in np.arange(a + 0.146 + 0.193 * (j % 2), -2.276, 0.409):
                b(x, -0.192, z, 0.014, 0.035, 0.239, (112, 84, 69))
        b(-3.493, -0.232, -0.156, 4.684, 0.508, 5.027, (82, 37, 34))
        b(-3.493, -0.516, -0.108, 4.472, 0.118, 4.861, (118, 44, 44))
        for z in np.arange(0.072, 4.704, 0.101):
            b(-3.491, -0.589, z, 4.442, 0.042, 0.021, (79, 34, 35))
        for x in (-5.953, -1.043):
            b(x, -0.612, -0.139, 0.123, 0.176, 1.277, (174, 57, 51))
        b(7.484, -0.449, 2.918, 16.585, 1.083, 0.731, tawny, "tile")
        for h in (2.918, 3.177, 3.442, 3.642):
            b(7.484, -0.994, h, 16.617, 0.113, 0.039, DARK)
        for j in range(4):
            x = 2.132 + j * 3.401
            self.pane(x, 0.812, 1.956, 1.907)
            for s in (-1, 1):
                b(
                    x + s * 1.152,
                    -0.268,
                    -0.219,
                    0.285,
                    0.629,
                    3.195,
                    self.wall,
                    "brick",
                )
            b(x, -0.242, 0.793, 0.076, 0.115, 1.919, DARK)
        for x, w in [(-12.168, 4.826), (6.381, 16.472)]:
            b(x, -3.077, -1.021, w, 0.309, 1.741, HEATH, "brick")
            b(x, -3.077, 0.711, w + 0.071, 0.388, 0.101, (116, 87, 71))
        b(-2.478, -3.279, -0.223, 0.737, 0.682, 1.128, (53, 62, 52))
        b(-2.478, -3.285, 0.897, 0.796, 0.716, 0.111, DARK)

    def volumes(self):
        n = self.number
        if n == "Rise":
            self.region((-40, -2, -12.44, 40), 14.773, 0, -22.64, 0.359)
            self.region((-12.44, -2, -5.31, 40), 19.434)
            self.region((-5.31, 20.698, 40, 41), 18.516, 1, 30.69, 0.274)
            self.region((-5.31, -2, 40, 20.698), 10.486, 0, 20.931, 0.339)
        elif n == "16":
            self.region((-17, -1, 3.194, 12.64), 11.812, 1, 7.1, 0.736)
            self.region((-17, 12.64, 3.194, 37), 9.266, 0, -8.11, 0.389)
            self.region((3.194, -1, 17, 37), 11.638, 0, 10.22, 0.701)
        elif n == "Anglo":
            self.region((-17, -1, 17, 9.378), self.high, 1, self.peak, self.pitch)
            self.region((-17, 9.378, 17, 28), 10.026)

        elif n == "48":
            self.front_hip()
        elif n == "18-20":
            self.region((-17, -2, -2.17, 31), 8.837, 0, -2.231, 0.384)
            self.region((-2.17, -2, 16, 31), 6.812, 1, 14.69, 0.216)
        else:
            self.region(
                (-23, -2, 23, 38),
                self.high,
                0 if n == "48" else 1,
                self.peak if self.pitch else None,
                self.pitch,
            )

    def pane(self, x, z, w, h, y=0):
        # One sheet against a deep frame per unit of the curtain walls.
        self.box(x, y - 0.071, z, w, 0.141, h, DARK)
        self.box(
            x, y - 0.158, z + 0.069, w - 0.15, 0.06, h - 0.132, (67, 89, 106), "glass"
        )
        self.box(x, y - 0.213, z + h * 0.727, w, 0.05, 0.054, DARK)

    def rise(self):
        for a, b in pairwise(self.q):
            x, y = (a + b) / 2
            w = np.linalg.norm(b - a)
            if w < 3.01:
                continue
            self.angles.append((math.atan2(*(b - a)[::-1]), x, y))
            high, levels = (
                (12.006, 4)
                if x < -12.46
                else (8.441, 2)
                if y < 20 and x > 0
                else (15.97, 5)
            )
            if min(abs(y - i) for i in (3.91, 20.168, 0)) < 0.092 and w > 6:
                # Proud brick service cores with dark inset ocular lights.
                if y > 19:
                    high = 19.41
                self.box(0, 0, high - 0.28, w + 0.994, 1.437, 0.232, SLATE)
                self.box(
                    0, -0.052, 0.03, w - 0.181, 0.142, high - 0.312, self.wall, "brick"
                )
                for r, d, c in ((0.744, -0.148, ASH), (0.578, -0.155, (50, 69, 76))):
                    self.poly(
                        [
                            (
                                r * math.cos(i * 0.314159),
                                d,
                                high - 2.443 + r * math.sin(i * 0.314159),
                            )
                            for i in range(20)
                        ],
                        c,
                        "paint",
                    )
                self.angles.pop()
                continue
            sections = max(1, round(w / 4.364))
            dx = w / sections
            for j in range(sections):
                u = (j + 0.5) * dx - w / 2
                span = dx - 0.566
                self.box(
                    u, -0.089, 0.21, span, 0.18, high - 0.53, (57, 68, 80), "paint"
                )
                for k in range(levels):
                    dh = (high - 0.654) / levels
                    z = k * dh + 0.38
                    for s in (-1, 1):
                        self.box(
                            u + s * span * 0.242,
                            -0.202,
                            z + 0.397,
                            span * 0.467,
                            0.064,
                            dh - 0.551,
                            (69, 91, 107),
                            "glass",
                        )
                    self.box(u, -0.266, z + dh - 0.834, span, 0.065, 0.069, DARK)
                    self.box(
                        u,
                        -0.203,
                        z + 0.024,
                        span,
                        0.051,
                        0.253,
                        (109, 121, 129),
                        "paint",
                    )
            self.box(0, -0.19, high - 0.091, w + 0.43, 0.641, 0.183, SLATE)
            self.angles.pop()
        self.box(-9.24, 19.64, 0.106, 4.823, 1.414, 2.828, DARK)
        self.pane(-9.24, 0.128, 3.751, 2.551, 18.91)
        self.box(-9.24, 19.106, 2.851, 6.514, 3.064, 0.221, SLATE)
        for side in (-1, 1):
            self.box(-9.24 + 2.89 * side, 17.866, -0.258, 0.161, 0.166, 3.132, ASH)
        for j in range(6):
            x = -12.6 + j * 4.542
            self.box(x, 3.94, self.surface(x, 3.94) - 0.033, 0.094, 5.187, 0.042, IVORY)

    def portman(self):
        # The paired openings, central name, quoins and the west-side entrance
        # follow the Peter Facey photograph, corroborated in Basher Eyre's view.
        buff = (174, 143, 93)
        stone = (211, 191, 153)
        dark = (53, 50, 46)
        prism(
            self,
            self.shape.intersection(sh.box(-12, -1, 12, 11.593)),
            -1.539,
            7.126,
            buff,
            "brick",
            roof=None,
        )
        prism(
            self,
            self.shape.intersection(sh.box(-12, 11.593, 12, 17)),
            -1.536,
            9.186,
            buff,
            "brick",
            0,
            -0.831,
            0.594,
            SLATE,
        )
        a, b, c, d = [
            (x, y, 7.119)
            for x, y in (
                (-5.673, -0.182),
                (5.652, -0.182),
                (5.652, 11.768),
                (-5.673, 11.768),
            )
        ]
        e, f, g, h = [
            (x, y, 8.772)
            for x, y in (
                (-2.854, 2.663),
                (2.843, 2.663),
                (2.843, 8.962),
                (-2.854, 8.962),
            )
        ]
        i, j, k, l = [
            (x, y, 7.552)
            for x, y in (
                (-1.312, 4.061),
                (1.298, 4.061),
                (1.298, 7.549),
                (-1.312, 7.549),
            )
        ]
        for face in (
            [a, b, f, e],
            [b, c, g, f],
            [c, d, h, g],
            [d, a, e, h],
            [e, f, j, i],
            [f, g, k, j],
            [g, h, l, k],
            [h, e, i, l],
            [i, j, k, l],
        ):
            self.poly(face, SLATE, "tile")
        for x, y in ((-0.155, 3.082), (-2.352, 7.523)):
            self.box(x, y, 7.571, 1.322, 0.621, 2.277, buff, "brick")
            self.box(x, y, 9.752, 1.431, 0.726, 0.186, stone, "stone")
            for t in (-0.387, 0, 0.387):
                self.box(x + t, y, 9.909, 0.23, 0.251, 0.297, (126, 79, 60), "brick")
        for x in (-5.228, 5.211):
            for j in range(20):
                self.box(
                    x,
                    -0.001,
                    0.194 + j * 0.339,
                    0.491 if j % 2 else 0.706,
                    0.122,
                    0.303,
                    stone,
                    "stone",
                )
        for z, col, w in (
            (0.211, stone, 0.197),
            (3.529, stone, 0.179),
            (6.759, stone, 0.135),
            (6.967, dark, 0.142),
        ):
            self.box(0, -0.022, z, 10.989, 0.219, w, col, "paint")
            self.box(-5.464, 5.799, z, 0.199, 11.739, w, col, "paint")
        for x in (-2.687, 2.687):
            # Two ground-floor lights divided by a stone pier and bracketed cornice.
            for dx in (-0.592, 0.592):
                opening(self, x + dx, 0.119, 0.464, 0.976, 2.093, 1, 1, IVORY)
                self.box(x + dx, -0.276, 2.027, 1.005, 0.047, 0.067, IVORY, "paint")
                self.box(x + dx, -0.087, 2.708, 0.657, 0.135, 0.199, stone, "stone")
            for dx in (-1.269, 0, 1.269):
                self.box(x + dx, -0.102, 0.322, 0.153, 0.304, 2.389, stone, "stone")
                self.box(x + dx, -0.127, 2.652, 0.251, 0.353, 0.229, stone, "stone")
                self.box(x + dx, -0.144, 2.901, 0.298, 0.336, 0.238, stone, "stone")
            self.box(x, -0.176, 3.117, 3.171, 0.477, 0.15, stone, "stone")
            for dx in (-0.504, 0.504):
                opening(self, x + dx, 0.047, 4.537, 0.772, 1.619, 1, 1, IVORY)
                self.box(x + dx, -0.194, 5.692, 0.823, 0.054, 0.051, IVORY, "paint")
                self.box(x + dx, -0.068, 3.884, 0.914, 0.185, 0.428, stone, "stone")
                self.box(x + dx, -0.181, 3.958, 0.682, 0.063, 0.293, buff, "brick")
                self.box(x + dx, -0.072, 6.249, 0.963, 0.208, 0.117, stone, "stone")
                self.box(x + dx, -0.143, 6.218, 0.178, 0.207, 0.206, stone, "stone")
        logo(self, "PORTMAN", 0, 0.084, 5.154, 2.259, 0.356, dark, None)
        logo(self, "HOUSE", 0, 0.084, 4.744, 1.51, 0.348, dark, None)
        self.angles.append((-math.pi / 2, -5.467, 5.82))
        for x in (-3.789, 0.097, 3.514):
            opening(self, x, 0.052, 4.512, 0.993, 1.573, 1, 1, IVORY)
        self.box(0.075, -0.068, -0.66, 1.479, 0.205, 3.104, dark, "paint")
        for x in (-0.732, 0.88):
            self.box(x, -0.092, -0.612, 0.139, 0.198, 2.781, stone, "stone")
        for a, b in pairwise(np.linspace(0, math.pi, 14)):
            self.poly(
                [
                    (0.075 + r * math.cos(t), -0.186, 2.163 + r * math.sin(t))
                    for t, r in ((a, 0.746), (a, 0.884), (b, 0.884), (b, 0.746))
                ],
                stone,
                "stone",
            )
            self.poly(
                [
                    (0.075, -0.15, 2.161),
                    (0.075 + 0.747 * math.cos(a), -0.15, 2.163 + 0.747 * math.sin(a)),
                    (0.075 + 0.747 * math.cos(b), -0.15, 2.163 + 0.747 * math.sin(b)),
                ],
                DARK,
                "paint",
            )
        self.angles.pop()

    def wedderburn(self):
        # The loading door previously modelled here is on the Works rear
        # range behind Portman House. This street elevation faces the apron.
        brick = (128, 72, 55)
        burgundy = (109, 41, 44)
        steel = (111, 125, 124)
        for a, b, h, mid, rate in (
            (-1.0, 7.372, 6.729, None, 0),
            (7.372, 14.147, 5.617, 11.982, 0.542),
            (14.147, 19.94, 5.699, 18.537, 0.543),
            (19.94, 34.0, 6.538, 26.393, 0.113),
        ):
            prism(
                self,
                self.shape.intersection(sh.box(-20, a, 20, b)),
                -1.449,
                h,
                brick,
                "brick",
                1,
                mid,
                rate,
                SLATE,
            )
        self.box(0.601, -0.057, 3.209, 17.912, 0.164, 3.708, brick, "brick")
        self.box(0.601, -0.067, 6.91, 17.965, 0.196, 0.141, DARK, "paint")
        self.box(0.618, -0.192, 2.072, 2.821, 0.397, 4.973, brick, "brick")
        self.box(0.618, -0.315, 2.714, 2.389, 0.33, 4.696, brick, "brick")
        for x in (-6.141, -2.441, 3.719, 7.329):
            for z in (0.777, 4.014):
                opening(self, x, 0.14, z, 2.225, 1.692, 4, 3, steel)
                self.box(
                    x, -0.112, z - 0.211, 2.512, 0.241, 0.159, (105, 61, 52), "brick"
                )
            self.box(x, -0.175, 5.989, 0.232, 0.211, 0.143, DARK, "paint")
        opening(self, 0.618, 0.48, 3.913, 1.043, 1.912, 1, 3, burgundy)
        self.box(0.618, -0.108, -0.538, 1.721, 0.234, 2.746, burgundy, "paint")
        opening(self, 0.618, 0.236, 0.093, 1.326, 1.916, 2, 1, burgundy)
        self.box(0.618, -0.218, 2.127, 1.952, 0.352, 0.266, IVORY, "paint")
        logo(self, "WEDDERBURN", -4.237, 0.172, 3.11, 5.768, 0.639, (166, 39, 37), None)
        logo(self, "SHOPFITTING", 5.577, 0.172, 3.11, 5.523, 0.621, (166, 39, 37), None)
        self.box(0.618, -0.526, 2.796, 1.246, 0.123, 0.356, burgundy, "paint")
        for x in (-8.102, 9.35):
            self.box(x, -0.169, -0.548, 0.076, 0.104, 7.406, IVORY, "paint")
        self.angles.append((-math.pi / 2, -8.338, 3.54))
        for x in (-1.062, 1.953):
            opening(self, x, 0.063, 1.509, 1.378, 0.954, 3, 2, steel)
        self.angles.pop()
        # Rooflight rows match the aerial over the shallow rear span.
        for x in (-4.918, -1.343, 2.328, 5.87, 9.678, 12.419):
            for y in (23.156, 29.873):
                self.poly(
                    [
                        (x + dx, y + dy, 6.57 - abs(y + dy - 26.393) * 0.113)
                        for dx, dy in (
                            (-0.372, -1.55),
                            (0.372, -1.55),
                            (0.372, 1.55),
                            (-0.372, 1.55),
                        )
                    ],
                    (141, 154, 153),
                    "paint",
                )

    def works(self):
        b = self.box
        z = self.base
        b(self.x, -0.071, z, self.w - 0.442, 0.18, 2.29, SLATE)
        for j in range(11):
            b(self.x, -0.179, z + j * 0.212, self.w - 0.506, 0.064, 0.052, ASH)

    def office(self):
        b = self.box
        if self.number == "Anglo":
            for x in (-7.83, -5.63, -2.91, -0.932, 1.871, 3.858):
                for i in range(3):
                    if i == 0 and -4 < x < 0.2:
                        continue
                    self.pane(x, 1.044 + i * 2.873, 1.247, 1.776, 0.036)
            for x in (-10.526, 6.885):
                b(x, -0.282, 0, 3.526, 0.664, 8.82, self.wall, "brick")
                for j in range(3):
                    self.pane(x, 0.893 + j * 2.929, 2.674, 1.884, -0.608)
            self.pane(-1.931, 0.562, 4.276, 2.408)
            for j in range(4):
                b(
                    -1.931,
                    -0.373 - j * 0.359,
                    -0.371,
                    5.641,
                    0.419,
                    0.928 - j * 0.159,
                    ASH,
                    "stone",
                )
            for i in (-1, 1):
                b(-1.931 + i * 2.531, -1.214, 0, 0.114, 0.135, 3.289, DARK)
                self.poly(
                    [
                        (-1.931 + i * 2.905, y, 3.166) if k else (-1.931, y, 3.716)
                        for k, y in [(0, -1.745), (1, -1.745), (1, 0.028), (0, 0.028)]
                    ][::i],
                    SLATE,
                    "tile",
                )
                b(-1.931 + i * 6.876, -1.571, -0.497, 7.421, 0.459, 1.317, ASH, "brick")
                for j in range(6):
                    b(
                        -1.931 + i * (3.901 + j * 1.169),
                        -1.336,
                        0.683,
                        1.192,
                        0.774,
                        0.519 + 0.196 * (j % 3),
                        (70, 91, 47),
                    )
        else:
            self.workshop_front()
            # Street trees already occupy the verge. Do not layer extra
            # proxy crowns over the live planting in front of the shutter.

    def flats(self):
        b = self.box
        n = self.number
        if n == "11":
            self.frame = DARK
            for x, y, w in (
                (-3.08, 1.59, 2.59),
                (1.021, -0.008, 3.411),
                (4.454, 1.619, 1.229),
            ):
                b(x, y - 0.052, 0.142, w, 0.09, 8.351, (182, 179, 171), "paint")
                for j in range(19):
                    b(x, y - 0.111, 0.31 + j * 0.432, w, 0.051, 0.036, ASH)
                for j in range(3):
                    if j == 0 and x > 0:
                        continue
                    self.pane(
                        x if x < 0 or x > 4 else 0.354,
                        0.947 + j * 2.979,
                        min(2.416, w - 0.117),
                        1.528,
                        y - 0.133,
                    )
            self.pane(2.347, 4.119, 0.733, 3.011, -0.161)
            b(1.374, -0.211, 2.857, 5.454, 0.994, 0.191, DARK)
            self.pane(0.112, 0.078, 1.86, 2.672, -0.206)
            b(1.342, -0.151, 8.972, 4.645, 0.479, 0.159, DARK)
            b(-3.171, 0.714, -0.312, 3.719, 0.211, 0.741, self.wall, "brick")
        elif n == "48":
            self.forecourt(-3.521, 3.488, -6.235)
            b(1.096, -0.253, 5.899, 5.257, 0.789, 0.228, IVORY)
            b(1.096, -0.295, 6.109, 5.363, 0.892, 0.147, SLATE)
            b(2.732, 1.781, 6.324, 0.486, 0.827, 0.968, HEATH, "brick")
            b(2.732, 1.781, 7.24, 0.531, 0.878, 0.112, ASH)
            b(-3.143, 1.142, -0.121, 0.137, 0.238, 6.369, DARK)
            b(1.139, -0.16, 0.131, 4.768, 0.374, 0.364, ASH)
            for j in range(6):
                b(1.023, -0.32, 2.443 + j * 0.202, 3.354, 0.079, 0.029, (78, 43, 36))
            for i in (0, 1):
                self.light(-2.342, -1.103, 0.723 + 3.064 * i, 0.811, 1.662, 1)
                self.light(1.023, 0.159, 0.721 + 3.066 * i, 3.198, 1.678, 4)
            b(1.023, -0.118, 2.384, 3.352, 0.341, 1.387, (120, 57, 42), "tile")
            b(1.023, -0.226, 0.441, 3.454, 0.451, 0.156, ASH)
        else:
            for a, b in pairwise(self.q):
                w = np.linalg.norm(b - a)
                if w < 3.29:
                    continue
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                m = round(w / 3.041)
                for j in range(m):
                    for i in range(3):
                        self.pane(
                            ((j + 0.5) / m - 0.5) * w, 0.663 + 2.489 * i, 1.611, 1.286
                        )
                self.angles.pop()
            x, y = {
                "1": (0.565, 0.943),
                "12": (0, 0),
                "16": (-3.08, 3.566),
                "Block": (0, 0.064),
                "Portman": (0.214, 0.021),
            }[n]
            self.angles.append((-0.325 if n == "16" else 0, x, y))
            self.portal(0, False)
            self.hood(0, 2.197, self.base + 2.42)
            self.angles.pop()

    def paired_58(self):
        """In the gap between the No.56 and No.60 photo sequences."""
        from city_manor import shrub

        b, z = self.box, self.base
        self.wall = (161, 79, 46)
        prism(
            self,
            self.shape,
            -1.24,
            7.617,
            self.wall,
            "brick",
            1,
            4.647,
            0.571,
            self.tile,
        )
        # Larger outer and smaller inner casements, pale gutter and brick pier.
        for x, width, height, sill, count in (
            (-0.941, 1.356, 1.067, 3.492, 2),
            (0.731, 0.637, 0.859, 3.723, 1),
            (-0.961, 1.202, 0.997, 0.874, 2),
        ):
            opening(self, x, 0.076, z + sill, width, height, count, 1, WHITE)
        b(-1.268, -0.194, z + 1.615, 0.595, 0.053, 0.059, WHITE)
        b(0.016, -0.056, 4.862, self.w, 0.223, 0.148, IVORY)
        b(0.016, -0.139, 4.957, self.w, 0.161, 0.081, WHITE)
        b(-self.w / 2 + 0.092, -0.137, z - 0.256, 0.078, 0.142, 5.082, WHITE)
        self.portal(0.951, False)
        self.hood(1.026, 1.981, z + 2.343)
        b(1.854, -0.435, z - 0.415, 0.287, 1.044, 2.745, self.wall, "brick")
        b(1.886, -1.073, z - 0.233, 0.084, 0.099, 2.56, IVORY)
        b(0.98, -1.064, z + 2.251, 2.042, 0.128, 0.113, IVORY)
        for j in range(6):
            b(
                0.966,
                -0.931 + 0.163 * j,
                z + 2.414 + 0.087 * j,
                2.031,
                0.19,
                0.078,
                (101, 78, 70),
                "tile",
            )
        # The side photo at 60 identifies both the obscuring shrub and green bin.
        g = self.surface(-0.151, -1.237)
        b(-0.154, -1.148, g - 0.046, 0.588, 0.618, 0.913, (45, 85, 66))
        b(-0.154, -1.148, g + 0.859, 0.641, 0.681, 0.104, (73, 113, 84))
        b(-0.154, -1.471, g + 0.673, 0.202, 0.017, 0.077, IVORY)
        for x, d, r, h in [
            (-1.378, 1.042, 0.529, 1.736),
            (-0.846, 1.486, 0.441, 1.626),
            (-1.219, 2.253, 0.674, 1.55),
            (-0.649, 2.71, 0.527, 1.091),
            (-1.683, 2.857, 0.447, 0.889),
        ]:
            shrub(self, x, d, self.surface(x, -d) - 0.156, r, h)
        for j in range(12):
            x, y = 0.973, -0.231 - j * 0.466
            b(
                x,
                y,
                self.surface(x, y) - 0.243,
                1.149,
                0.46,
                0.294,
                (154, 149, 136),
                "stone",
            )
        # On the left in the garden photograph of No.56: an unextended
        # dark three-pane upper and lower four-light unit behind the fence.
        self.angles.append((np.pi, 0, 9.124))
        opening(
            self,
            0.371,
            0.081,
            z + 3.501,
            1.736,
            0.961,
            3,
            1,
            (146, 138, 119),
            (124, 121, 115),
        )
        opening(
            self,
            0.197,
            0.091,
            z + 0.779,
            2.607,
            1.339,
            4,
            1,
            (142, 134, 119),
            (121, 116, 107),
        )
        b(0, -0.103, 4.885, self.w, 0.184, 0.085, (169, 164, 151))
        self.angles.pop()

    def domestic(self):
        if self.number == "58":
            return self.paired_58()
        Northbrook.shell(self)
        n = self.number
        k = self.kind
        z = self.base
        b = self.box
        if k == "court":
            x = self.x - self.hand * (0.759 if n == "54" else 0.946)
            dx = self.x + self.hand * 0.784
            self.portal(dx, False)
            self.light(x, 0.027, z + 0.838, 1.367, 1.113, 2)
            self.light(x, 0.027, z + 3.361, 1.379 if n == "54" else 1.544, 1.211, 2)
            self.light(dx, 0.027, z + 3.688, 0.661, 0.921, 1)
            self.hood(dx + self.hand * 0.186, 2.202, z + 2.343)
            b(
                self.x + self.hand * (self.w / 2 - 0.1),
                -0.528,
                -0.469,
                0.193,
                1.118,
                z + 2.822,
                self.wall,
                "brick",
            )
            g = self.surface(x, -2.274)
            b(x, -2.274, g - 0.069, 1.942, 3.641, 0.094, (87, 110, 61))
            if n in ("50", "54", "56", "58", "60", "62", "64"):
                for j in range(1 if n in ("58", "54", "60") else 2):
                    u = x - 0.312 + j * 0.614
                    h = self.surface(u, -0.826)
                    self.lathe(
                        u, -0.826, [(0.292, h), (0.344, h + 0.903)], (38, 69, 56), 6
                    )
                    b(
                        u,
                        -0.826,
                        h + 0.881,
                        0.601,
                        0.694,
                        0.086,
                        DARK if j else (38, 69, 56),
                    )
            return
        x = self.x - self.hand * (self.w * 0.165)
        dx = self.x + self.hand * (self.w / 2 - 0.765)
        if k == "gable":
            x = self.x - self.hand * 0.569
        self.portal(dx, k in ("bay", "gable", "arch"))
        if k in ("bay", "gable"):
            self.window_bay(x)
        elif n == "66":
            self.square_bay(x, z, 2.441, 0.387)
            for j in range(16):
                for s in (-1, 1):
                    b(
                        self.x + s * (self.w / 2 - 0.213),
                        -0.043,
                        j * 0.339,
                        0.436 if j % 2 else 0.264,
                        0.16,
                        0.335,
                        (187, 146, 91),
                        "brick",
                    )
        else:
            if n == "28":
                self.square_bay(x, z, 2.224, 0.188)
            else:
                self.light(
                    x, 0.073, z + 0.742, 1.833 if k == "arch" else 2.223, 1.526, 3
                )
        if k == "gable":
            b(x, -0.342, z + 2.501, 2.164, 0.758, 3.243, WHITE)
            self.light(x, 0.751, z + 3.504, 1.918, 1.461, 3)
            b(x, -0.444, z + 5.112, 2.242, 0.984, 0.104, DARK)
            # The two gable slopes meet over the central arch at the party line.
            half = self.w
            centre = self.x + self.hand * half / 2
            lo = centre - self.hand * half
            self.poly(
                [(lo, -0.386, 5.49), (centre, -0.386, 5.49), (centre, -0.386, 8.492)][
                    :: self.hand
                ],
                WHITE,
                "paint",
            )
            self.poly(
                [
                    (lo, -0.529, 5.49),
                    (centre, -0.529, 8.492),
                    (centre, 3.91, 8.492),
                    (lo, 3.91, 5.49),
                ][:: self.hand],
                self.tile,
                "tile",
            )
            self.light(centre - self.hand * 0.466, 0.418, 6.211, 0.592, 1.006, 1)
        elif n in ("68", "70"):
            for sign in (-1, 1):
                self.light(x + sign * 0.551, 0.044, z + 3.481, 0.722, 1.521, 1)
        else:
            self.light(x, 0.065, z + 3.521, 1.423 if k == "bay" else 1.816, 1.395, 2)
        if k == "arch" or n == "40":
            b(
                self.x,
                -0.062,
                2.931,
                self.w,
                0.177,
                0.141,
                SLATE if n == "26" else WHITE,
            )
            self.light(dx, 0.039, z + 3.618, 1.118, 1.351, 2)
        if n == "40":
            self.light(-3.224, 0.053, z + 0.822, 1.224, 1.355)
            self.light(-3.224, 0.053, z + 3.522, 1.218, 1.391)
        if n in ("68", "74"):
            b(x + self.hand * 1.114, 4.773, 6.561, 0.788, 0.661, 2.441, HEATH, "brick")
        if n in ("66", "68", "72", "74", "76", "78"):
            u = self.x - self.hand * (self.w / 2 - 0.061)
            b(u, -2.54, -0.477, 0.115, 4.821, 1.392, HEATH, "brick")


def build(m, key):
    b = Millbrook(rows()[key], REGISTER[key])
    if b.number == "Portman":
        b.portman()
    elif b.number == "57-59":
        b.wedderburn()
    elif b.kind in ("arch", "plain", "court", "bay", "gable", "square"):
        b.domestic()
    else:
        b.volumes()
        {"rise": b.rise, "flats": b.flats, "office": b.office, "works": b.works}[
            b.kind
        ]()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
