"""Captains Place, behind Queen's Park.

Street coordinates follow the estate parking courts. Several IDs were
initially surveyed from a gable end. Facing is selected independently
on each run, then snapped to the surveyed party-wall direction.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_bryanston import ASH, HEATH, IVORY, REPORT, SLATE, WHITE
from city_latimer import Latimer
from city_polygon import INK

REGISTER = json.loads(Path("studies/city-pass/captains.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
CREAM = (224, 204, 173)
BLUE = (45, 91, 154)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


def face(r, n):
    d = (-0.31, -0.95) if n in ("107", "114") else (0.31, 0.95)
    if n == "g1":
        return r
    return dict(r, eye=np.mean(r["outline"][0], axis=0) + np.array(d) * 8)


class Captains(Latimer):
    def __init__(self, r, spec):
        super().__init__(face(r, spec["unit"]), spec)
        self.w = np.ptp(self.q[:, 0])
        self.k = int(self.number) if self.number.isdigit() else 0

    def cap(self, x, z, w=1.332):
        # Painted fan-shaped tympanum recessed slightly behind the brick rim.
        for a, d in pairwise(np.linspace(0, np.pi, 16)):

            def point(t, r):
                return (x + r * np.cos(t), -0.147, z + r * np.sin(t))

            self.poly(
                [(x, -0.147, z), point(a, w / 2), point(d, w / 2)], CREAM, "paint"
            )
            self.poly(
                [
                    point(a, w / 2),
                    point(a, w / 2 + 0.177),
                    point(d, w / 2 + 0.177),
                    point(d, w / 2),
                ],
                (168, 88, 62),
                "brick",
            )

    def porch(self, x, y, wide, enclosed=False):
        b = self.box
        z = self.base + 2.15
        length = 1.572 if enclosed else 0.773
        if enclosed:
            b(x, y + length / 2, -0.226, wide, length + 0.115, z + 0.34, IVORY)
            self.angles.append((0, x, y - 0.073))
            self.portal(self.hand * 0.268, False)
            self.angles.pop()
        else:
            for s in (-1, 1):
                b(
                    x + s * wide * 0.427,
                    y + length * 0.762,
                    z - 0.562,
                    0.088,
                    0.269,
                    0.649,
                    WHITE,
                )
        for s in (-1, 1):
            u = x + s * wide * 0.5
            self.poly(
                [(u, y - 0.179, z), (u, y + length, z), (u, y + length, z + 0.594)][
                    ::s
                ],
                IVORY,
                "paint",
            )
        self.poly(
            [
                (x + s * (wide / 2 + 0.091), yy, hh)
                for s, yy, hh in (
                    (-1, y - 0.164, z),
                    (1, y - 0.164, z),
                    (1, y + length, z + 0.599),
                    (-1, y + length, z + 0.599),
                )
            ],
            SLATE,
            "tile",
        )
        b(x, y - 0.162, z - 0.114, wide + 0.224, 0.135, 0.129, WHITE)

    def garage(self, x, colour):
        b = self.box
        b(x, -0.097, self.base - 0.128, 2.381, 0.244, 2.117, colour)
        for j in range(11):
            b(x, -0.237, self.base + 0.096 + j * 0.165, 2.262, 0.063, 0.027, colour)
        b(x, -0.266, self.base + 0.751, 0.118, 0.084, 0.063, INK)

    def town(self):
        k = self.k
        h = self.hand
        b = self.box
        z = self.base
        deck = k == 107
        for s in (-1, 1):
            x = s * self.w * 0.251
            if not deck or s != h:
                self.sash(x, z + 6.072, 1.167, 1.211, 0.091, 2)
            self.sash(x, z + 3.315, 1.274, 1.38, 0.088, 2)
            self.cap(x, z + 4.722)
        entry = h * (self.w * 0.287)
        other = -h * self.w * 0.211
        self.portal(entry, False)
        self.sash(h * 0.532, z + 0.978, 0.467, 0.917)
        if deck:
            b(other, -0.482, -0.516, 2.496, 1.146, 3.351, self.wall, "brick")
            self.sash(other, z + 0.682, 1.369, 1.416, 1.092, 2)
        else:
            self.garage(other, BLUE)
        self.porch(entry, -0.766, 1.892)
        if deck:
            cx = other
            b(cx, -0.536, 2.651, 2.411, 1.241, 0.204, ASH)
            for s in (-1, 1):
                b(
                    cx + s * 1.167,
                    -1.045,
                    -0.246,
                    0.104,
                    0.109,
                    3.961,
                    HEATH,
                )
                b(
                    cx + s * 1.167,
                    -0.439,
                    2.733,
                    0.172,
                    1.238,
                    1.036,
                    self.wall,
                    "brick",
                )
            self.rail(cx, -1.053, 2.387, 2.845)
        if deck:
            for s in (-1, 1):
                self.pole(s * 1.724, -2.157, 0.073, -0.296, 0.812, INK)

    def low(self):
        w = self.w
        h = self.hand
        z = self.base
        self.porch(h * w * 0.232, -1.582, 2.366, True)
        u = -h * w * 0.235
        self.sash(u, z + 0.653, 1.321, 1.276, 0.107, 2)
        self.cap(u, z + 1.952)
        for x in (-w * 0.236, w * 0.236):
            self.sash(x, z + 3.252, 1.298, 1.107, 0.122, 2)

    def garden(self):
        """Distribute inferred rear openings only on exposed back walls."""
        for a, c in pairwise(self.q):
            if a[0] - c[0] < 2.24 or min(a[1], c[1]) < self.depth * 0.65:
                continue
            length = math.dist(a, c)
            self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
            count = max(1, round(length / 2.574))
            top = min(
                self.high - self.pitch * abs(self.peak - max(a[1], c[1])), self.eave
            )
            if min(a[1], c[1]) >= self.cut:
                top = self.tail[-1][-1] if self.tail else top
            for j in range(3):
                z = 0.653 + j * 2.695
                if z + 1.323 >= top:
                    break
                for i in range(count):
                    u = length * ((i + 0.5) / count - 0.5)
                    self.sash(u, z, 1.259, 1.241, 0.061, 2)
            self.angles.pop()

    def frontage(self):
        n = self.number
        self.masonry()
        if self.kind in ("town", "low"):
            self.garden()
        if self.kind == "low":
            self.low()
        elif self.kind == "town":
            self.town()
        elif self.kind == "garage":
            for i in (-1, 1):
                self.garage(i * 1.263, INK)
        elif n == "103":
            self.sash(-0.935, 0.713, 1.839, 1.526, 0.079, 3)
            self.hedge(-0.831, -1.89, 1.35)
            self.pole(2.862, -2.457, 0.074, -0.22, 0.853, INK)
        else:
            self.portal(-1.775, False)
            self.porch(-1.775, -0.751, 1.521)
            for i in range(3):
                self.sash(0.688, 0.738 + i * 2.775, 1.335, 1.543, 0.124, 2)


def build(m, key):
    building = Captains(rows()[key], REGISTER[key])
    building.frontage()
    for role, parts in building.parts.items():
        m.parts[role].extend(parts)
