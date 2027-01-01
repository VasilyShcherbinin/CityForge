"""Courtyard houses at Golden Grove and the tiled terraces on Josian Walk."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import REPORT, WHITE
from city_manor import shrub
from city_waverley import Terrace
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/walks.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BRICK = (141, 83, 57)
DARK = (62, 56, 51)
PALE = (214, 207, 187)
TILE = (96, 78, 63)
DASH = (169, 143, 110)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


import shapely as sh


class Walk(Terrace):
    def garden(self, n, x, d):
        b = self.box
        for f in [-1, 1]:
            r = 0.69 if f > 0 else -0.69
            x0, x1 = sorted((x + r, self.shape.bounds[0 if f < 0 else 2]))
            px = (x0 + x1) * 0.5
            z = self.surface(px, -d)
            if n == 3437:
                for j in range(4):
                    shrub(
                        self,
                        x0 + (j + 0.5) * (x1 - x0) / 4,
                        d,
                        z - 0.197,
                        0.827,
                        1.411 + j * 0.149,
                    )
            else:
                b(
                    px,
                    -d,
                    z - 0.43,
                    x1 - x0,
                    0.182,
                    1.049 if n != 3415 else 0.819,
                    BRICK if n != 3492 else PALE,
                    "brick",
                )
                if n != 3415:
                    for j in range(3):
                        x2 = x0 + 0.154 + j * (x1 - x0 - 0.308) * 0.5
                        b(x2, -d, z - 0.37, 0.291, 0.28, 1.42, BRICK, "brick")
                        b(x2, -d, z + 1.049, 0.351, 0.343, 0.084, DARK)
        for j in range(6):
            y = -(j + 0.5) * d / 6
            b(
                x,
                y,
                self.surface(x, y) - 0.342,
                1.095,
                d / 6 + 0.026,
                0.389,
                (148, 143, 126),
                "stone",
            )
        if n == 3492:
            shrub(self, 7.11, 2.146, self.base - 0.271, 1.243, 1.621)

    def court(self, n):
        t, b, z = self.side, self.box, self.base
        ring = list(self.q[:-1])
        start = max(
            range(len(ring)),
            key=lambda j: (
                ring[(j + 1) % len(ring)][0] - ring[j][0] if ring[j][1] < 1.24 else 0
            ),
        )
        a, c = ring[start], ring[(start + 1) % len(ring)]
        split = min(a[0] * t, c[0] * t)
        wing = [(start + j) % len(ring) for j in (range(4) if t > 0 else range(-2, 2))]
        side = sh.Polygon([ring[j] for j in wing])
        spine = sh.Polygon([pt for j, pt in enumerate(ring) if j not in wing[1:3]])
        sand = (188, 166, 125) if n != 3518 else (200, 184, 150)
        prism(self, spine, -1.33, 5.716, sand, "brick", roof=DARK)
        prism(self, side, -1.31, 2.715, sand, "brick", roof=DARK)
        b(0, -0.067, 5.623, self.width + 0.069, 0.243, 0.115, DARK)
        b(
            0,
            -0.052,
            z + 0.631,
            1.592,
            0.146,
            4.937,
            (112, 104, 88) if n == 3437 else WHITE,
        )
        for j in range(26):
            b(0, -0.141, z + 0.71 + j * 0.182, 1.61, 0.043, 0.028, (165, 155, 142))
        for l in [0.717, 3.328]:
            self.light(0, 0.152, z + l, 1.548, 1.405)
        self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
        b(0, -0.082, z + 2.202, 6.16, 0.371, 0.403, WHITE)
        b(0, -0.123, z + 2.606, 6.219, 0.372, 0.079, DARK)
        self.entry(-t * 2.32, 0, 1.32, z, False)
        self.light(-t * 0.182, 0.121, z + 1.061, 1.699, 0.939, 2)
        b(2.075 * t, -0.092, z - 0.051, 1.792, 0.269, 2.267, WHITE)
        for j in range(10):
            b(2.075 * t, -0.234, z + 0.206 * j, 1.803, 0.04, 0.027, (164, 156, 143))
        self.angles.pop()
        self.garden(n, t * (split + 0.747), 3.413 if n != 3437 else 4.039)
        if n in [3518, 3437, 3517, 3436]:
            b(-t * (self.width / 2 + 0.031), 3.176, 4.269, 0.184, 1.71, 0.499, WHITE)
            b(
                -t * (self.width / 2 + 0.131),
                3.176,
                4.349,
                0.087,
                1.57,
                0.331,
                DARK,
                "glass",
            )
        b(0, self.shape.bounds[3] + 0.019, 3.516, 1.761, 0.15, 1.362, WHITE)
        b(0, self.shape.bounds[3] + 0.101, 3.609, 1.595, 0.073, 1.187, DARK, "glass")
        if n == 3437:
            for x in [-2.424, -6.281]:
                b(x, 8.355, z - 0.27, 0.113, 0.116, 2.55, WHITE)
                b(x, 7.124, z + 2.278, 0.116, 2.674, 0.123, WHITE)
            b(-4.368, 8.355, z + 2.291, 4.103, 0.126, 0.139, WHITE)

    def josian(self, n):
        t, b, z, w = self.side, self.box, self.base, self.width
        wall = PALE if n == 3810 else (192, 167, 126)
        front = sh.box(-9, -1, 9, 1.239)
        prism(
            self,
            self.shape.intersection(front),
            -1.218,
            2.671,
            wall,
            "brick",
            roof=DARK,
        )
        prism(
            self,
            self.shape.difference(front),
            -1.319,
            6.174,
            wall,
            "brick",
            1,
            3.947,
            0.389,
            TILE,
        )
        for j in range(14):
            b(
                0,
                1.193,
                2.667 + j * 0.173,
                w,
                0.177,
                0.163,
                (70 + j % 3 * 4, 50, 43),
                "tile",
            )
        b(0, 1.169, 5.017, w, 0.281, 0.146, WHITE)
        self.light(t * 1.311, -1.008, 4.324, 0.713, 0.452, 1)
        self.light(-t * 0.346, -1.021, 3.838, 0.738, 0.893, 1)
        dx = t * 1.514
        b(0, -0.051, 2.346, w, 0.268, 0.303, WHITE)
        dep = 1.175 if n in (3751, 3752) else 0.119
        for f in [-1, 1]:
            b(
                dx + f * 0.987,
                -dep * 0.5,
                z - 0.418,
                0.274,
                dep + 0.257,
                2.892,
                wall,
                "brick",
            )
        b(dx, -dep * 0.5, z + 2.273, 2.296, dep + 0.302, 0.273, WHITE)
        self.entry(dx, -dep, 1.671, z, False)
        if n == 3752 or n == 3751:
            self.light(
                dx,
                dep + 0.239,
                z + (0.209 if n == 3752 else 0.929),
                1.331,
                1.714 if n == 3752 else 1.018,
            )
        self.light(-t * 1.139, 0.082, z + 1.091, 2.934, 1.113, 3)
        if n in (3751, 3750, 3752, 3690):
            for j in range(2):
                x = -t * (1.578 + j * 0.593)
                b(x, -0.574, z - 0.193, 0.51, 0.568, 1.068, (41, 74, 52))
                b(
                    x,
                    -0.574,
                    z + 0.858,
                    0.541,
                    0.599,
                    0.091,
                    (47, 91, 128) if j else (57, 83, 47),
                )
        self.angles.append((math.pi, 0, self.shape.centroid.y * 2))
        self.light(-0.93, 0.107, z + 0.56, 2.614, 1.624, 3)
        self.light(1.173, 0.111, z + 3.467, 1.545, 1.071)
        self.angles.pop()


def build(m, key):
    s = REGISTER[key]
    n = int(s["plot"])
    house = Walk(
        rows()[key], dict(s, wall="brick", door="brown" if n == 3811 else "white")
    )
    if s["family"] == "court":
        house.court(n)
    else:
        house.josian(n)
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
