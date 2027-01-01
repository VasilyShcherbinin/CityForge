"""Andersons Road, Ted Bates Road and the west and south sides of City Annexe.

The named street in the audit is retained. Shared facades span OSM joins.
Local XY pairs below follow each distinct outline frame in the v2 export.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_albert import Albert
from city_bryanston import ASH, HEATH, IVORY, REPORT, SLATE, WHITE
from city_glen import orient
from city_polygon import INK
from precinct_north import logo
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/andersons.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
WOOD = (127, 79, 48)
GREY = (85, 95, 104)
BASE = (66, 61, 64)
HALF_PI = math.pi / 2


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


class Anderson(Albert):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        # The long direction in the EA section is the plot depth even
        # for the Ted Bates and Chantry blocks viewed from their sides.
        self.q, self.origin, self.u, self.v = orient(r, "1")
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.shape = sh.set_precision(sh.Polygon(self.q), 0.001)
        self.depth = self.shape.bounds[3]
        a, c = max(
            pairwise(self.q),
            key=lambda pair: (
                (pair[1][0] - pair[0][0]) / (1 + max(pair[0][1], pair[1][1]) ** 2)
            ),
        )
        self.edge = (math.atan2(*(c - a)[::-1]), *(a + c) / 2)
        self.w = math.dist(a, c)
        self.base = max(0.092, self.surface(0, -0.421) + 0.126)

    def mass(self):
        # Gross parcels include parts of footway and entrance hardstand.
        n = self.number
        p = self.shape
        main = p
        if n == "2376":
            main = p.intersection(sh.box(-3.217, -1, 10, 28))
            self.split(main, sh.box(-8, -1, 7, 9.112), self.high, 12.052)
        elif n == "2386":
            self.split(p, sh.box(-10, 3.01, 8, 21), self.high, 12.072)
        elif n == "2443":
            main = p.intersection(sh.box(-2.882, 0.919, 10, 38))
            prism(self, main, -1.367, self.high, self.wall, self.role, roof=SLATE)
        elif n == "2420":
            # Inside edge includes the taller return of the tower.
            a = p.intersection(sh.box(-3, -1, -0.914, 9))
            prism(self, a, -1.342, 11.83, self.wall, self.role, roof=SLATE)
            self.split(
                sh.set_precision(p.difference(a), 0.001),
                sh.box(-4, -1, 4, 5.809),
                self.high,
                5.738,
            )
        elif n in ("2485", "2562"):
            main = p.intersection(sh.box(-9, -1, 5.743 if n == "2485" else 5.118, 46))
            prism(self, main, -1.373, self.high, self.wall, self.role, roof=SLATE)
        elif n == "2637":
            main = p.intersection(
                sh.box(-13, 7.053, 11.138, 46).union(sh.box(-3.17, 4.329, 11.138, 9))
            )
            prism(self, main, -1.336, self.high, self.wall, self.role, roof=SLATE)
        elif n == "2639":
            main = p.intersection(sh.box(-4, -1, 0.467, 35))
            prism(self, main, -1.369, self.high, self.wall, self.role, roof=SLATE)
        elif n == "2628":
            high = p.intersection(sh.box(1.773, -1, 9, 24.821))
            lower = p.intersection(sh.box(-2, -1, 1.773, 24.821))
            for area, height in (
                (high, self.high),
                (lower, 5.961),
                (p.difference(high.union(lower)), 3.193),
            ):
                prism(self, area, -1.414, height, self.wall, self.role, roof=SLATE)
        elif n == "2324":
            self.split(p, sh.box(-4.595, -1, 10, 16), self.high, 3.733)
        else:
            self.masonry()
        if main is not p:
            prism(
                self,
                sh.set_precision(p.difference(main), 0.001),
                -0.985,
                0.091,
                ASH,
                "stone",
                roof=ASH,
            )

    def split(self, p, cut, h1, h2):
        for geo, h in ((p.intersection(cut), h1), (p.difference(cut), h2)):
            prism(self, geo, -1.412, h, self.wall, self.role, roof=SLATE)

    def window(self, x, z, w=3.422, h=1.575, flip=False):
        b = self.box
        self.curtain(x, 0.078, z, w, h, 2, 1)
        t = x + (-1 if flip else 1) * w * 0.191
        b(t, -0.164, z + 0.063, w * 0.357, 0.154, h - 0.121, WOOD)
        for k in range(6):
            b(
                t,
                -0.254,
                z + 0.117 + (h - 0.171) * k / 6,
                w * 0.359,
                0.048,
                0.022,
                HEATH,
            )

    def riser(self, x, top, base):
        b = self.box
        b(x, -0.251, base, 1.151, 0.608, top - base + 0.126, GREY)
        b(x, -0.589, base + 0.127, 0.997, 0.081, top - base - 0.163, (108, 119, 126))
        b(x, -0.511, top - 0.133, 1.273, 0.738, 0.306, SLATE)
        b(x, -0.387, base, 0.044, 0.574, top - base, BASE)

    def houses(self, count, w, start=0):
        b = self.box
        for i in range(count):
            x = start + w * (i - (count - 1) / 2)
            b(x, -0.041, -0.873, w - 0.031, 0.161, 3.512, BASE, "brick")
            b(x, -0.045, 5.722, w - 0.046, 0.169, 2.926, GREY, "brick")
            b(x, -0.053, 8.212, w - 0.071, 0.216, 0.569, SLATE)
            b(x, -0.092, 8.707, w, 0.411, 0.133, ASH)
            self.window(x - 0.781, 1.041, w * 0.504, 1.226)
            self.window(x - 0.605, 3.407, w * 0.539, 1.648)
            self.window(x - 0.771, 6.398, w * 0.5, 1.411, True)
            self.riser(x + w * 0.326, 8.933, 5.29)
            self.portal(x + w * 0.263, False)
            b(x + w * 0.263, -0.607, 2.443, 1.964, 1.413, 0.151, INK)
            for s in (-1, 1):
                b(x + w * 0.326 + s * 0.425, -0.411, 4.182, 0.119, 0.146, 1.339, GREY)
            b(x + w * 0.271, -2.941, -1.542, w * 0.443, 0.231, 1.732, WHITE)
            b(x - w * 0.296, -2.941, -1.393, w * 0.418, 0.261, 1.619, WHITE)
            self.rail(x, -2.941, w - 0.064, 0.23)

    def flank(self, w, count, levels, start=0, balconies=()):
        b = self.box
        b(start, -0.043, -0.891, w, 0.177, 3.617, BASE, "brick")
        b(start, -0.249, levels * 2.958 - 0.074, w + 0.323, 0.813, 0.292, SLATE)
        for i in range(count):
            x = start + w / count * (i - (count - 1) / 2)
            for j in range(levels):
                z = 0.446 + j * 2.951
                deck = i in balconies and j
                self.window(
                    x,
                    z if deck else z + 0.342,
                    min(3.595, w / count - 0.478),
                    2.181 if deck else 1.224,
                    i % 2,
                )
                if deck:
                    self.deck(x, z - 0.088, min(3.338, w / count - 0.357))

    def gateway(self):
        b = self.box
        if self.number == "2376":
            # South wall continues into 108 on the same alignment.
            self.angles.append((-0.473, -0.379, 1.445))
            self.flank(6.328, 2, 5, 0, (0,))
            self.angles.pop()
            self.angles.append((-HALF_PI, -3.202, 14.667))
            self.flank(23.256, 4, 4, 0, (2, 3))
            self.riser(-0.711, 12.218, 7.274)
            self.portal(-0.708, False)
            b(-0.738, -0.586, 2.517, 2.141, 1.297, 0.172, SLATE)
            self.hedge(4.322, -2.373, 5.373)
            self.angles.pop()
        else:
            self.angles.append((-2.604, -2.289, 16.376))
            self.flank(10.673, 2, 5, 0, (1,))
            b(-4.427, -0.091, 0.079, 2.213, 0.191, 13.566, WOOD)
            self.curtain(-4.469, 0.231, 0.324, 1.543, 12.624, 1, 8)
            self.riser(-4.457, 15.931, 10.482)
            self.portal(-4.462, False)
            b(-4.466, -0.947, 2.537, 3.868, 2.056, 0.244, SLATE)
            self.hedge(2.318, -2.562, 4.27)
            self.angles.pop()
            self.angles.append((-HALF_PI, -6.869, 8.318))
            self.flank(10.421, 2, 5)
            self.angles.pop()
            self.angles.append((-HALF_PI, -6.863, 1.476))
            self.flank(3.204, 1, 4, 0, (0,))
            self.angles.pop()

    def ted(self):
        b = self.box
        south = self.number == "2485"
        self.angles.append(
            (HALF_PI, 5.72 if south else 5.137, 22.417 if south else 21.537)
        )
        spacing = 14.482 if south else 13.896
        for i in (-1, 0, 1):
            x = i * spacing
            b(x, -0.072, -0.681, spacing, 0.246, 3.527, BASE, "brick")
            b(x, -0.297, 8.781, spacing - 0.157, 1.329, 0.259, GREY)
            self.curtain(x, 0.093, 0.326, 1.584, 7.74, 1, 4)
            self.riser(x, 9.223, 4.734)
            self.portal(x, False)
            b(x, -0.496, 2.589, 2.017, 1.327, 0.149, INK)
            for s in (-1, 1):
                u = x + s * 3.677
                for j in range(3):
                    z = 0.296 + 2.886 * j
                    self.window(u, z, 3.291, 2.184, s < 0)
                    if j:
                        self.deck(u, z - 0.167, 3.616)
                self.rail(u, -1.917, 4.413, 0.182)
            for t in (-1, 1):
                u = x + 1.864 + t * 0.631
                for sign in (-1, 1):
                    self.pole(u + sign * 0.291, -2.381, 0.036, -0.723, 0.784, SLATE)
                b(u, -2.381, 0.738, 0.624, 0.076, 0.077, SLATE)
        self.lamp(-15.212, -2.591)
        if not south:
            self.hedge(-18.93, -2.055, 4.256)
            for x in (-21.226, -19.377):
                self.pole(x, -2.734, 0.032, -0.557, 0.956, INK)
            logo(
                self, "TED BATES ROAD", -20.307, 2.798, 0.846, 2.194, 0.254, INK, WHITE
            )
        self.angles.pop()
        self.angles.append(self.edge)
        # End canopy stops where the inset longer elevation starts.
        inset = self.w * 0.5 - (5.743 if south else 5.118)
        self.flank(self.w - inset, 2, 3, -inset * 0.5)
        self.angles.pop()

    def school(self):
        # The white bands, two raised parapets and articulated gate
        # distinguish the west elevation of the former school.
        b = self.box
        self.frame = IVORY
        self.angles.append((HALF_PI, 11.118, 24.421))
        b(0, -0.069, -0.917, 40.316, 0.217, 2.758, BASE, "brick")
        for z, d, h, c in (
            (11.178, 0.142, 0.157, IVORY),
            (15.693, 0.261, 0.444, ASH),
            (16.125, 0.578, 0.233, ASH),
            (16.361, 0.401, 0.567, BASE),
        ):
            b(0, -0.054 - d * 0.5, z, 40.573, d + 0.162, h, c)
        for k in range(14):
            x = (k - 6.5) * 2.787
            proj = k in (2, 3, 10, 11)
            if proj:
                b(x, -0.182, 1.587, 2.792, 0.461, 14.71, self.wall, "brick")
            for j in range(3):
                z = 1.747 + j * 4.741
                d = 0.448 if proj else 0.156
                self.sash(x, z, 1.717, 2.739, d, 2)
                b(x, -d + 0.061, z + 2.756, 1.934, 0.209, 0.236, (139, 66, 42), "brick")
                if proj or not j:
                    b(x, -d - 0.083, z + 2.785, 0.172, 0.237, 0.391, ASH)
        for s in (-1, 1):
            x = s * 11.151
            b(x, -0.223, 15.686, 5.771, 0.771, 1.857, self.wall, "brick")
            b(x, -0.348, 17.434, 5.956, 0.948, 0.156, ASH)
            for a, t in pairwise(np.linspace(-1.264, 1.264, 17)):
                self.poly(
                    [
                        (x + 2.459 * math.sin(u), -0.674, 14.166 + r * math.cos(u))
                        for u, r in ((a, 2.59), (t, 2.59), (t, 2.829), (a, 2.829))
                    ],
                    ASH,
                    "ashlar",
                )
            for offset in (-2.678, 2.678):
                b(x + offset, -0.449, 15.228, 0.206, 0.425, 0.891, ASH)
            for u in (8.327, 13.991):
                self.pole(u * s, -0.418, 0.076, -0.213, 15.776, INK)
        # Courtyard entrance beside the school, facing Andersons Road.
        b(22.637, -0.087, 3.021, 5.384, 0.571, 0.778, IVORY)
        b(22.637, -0.087, 3.796, 5.384, 0.571, 0.437, HEATH, "brick")
        for u in (20.416, 24.975):
            b(u, -0.094, -0.531, 0.719, 0.673, 4.819, self.wall, "brick")
            b(u, -0.111, -0.684, 0.764, 0.701, 2.364, BASE, "brick")
        for u in np.linspace(20.773, 24.661, 25):
            b(u, -0.173, 0.074, 0.055, 0.061, 2.461, INK)
        for z in (0.311, 1.352, 2.321):
            b(22.69, -0.166, z, 3.854, 0.091, 0.079, INK)
        for a, t in pairwise(np.linspace(-1.443, 1.443, 17)):
            self.poly(
                [
                    (22.673 + 2.372 * math.sin(u), -0.424, 3.486 + r * math.cos(u))
                    for u, r in ((a, 0.758), (t, 0.758), (t, 0.955), (a, 0.955))
                ],
                ASH,
                "ashlar",
            )
        self.lamp(-13.433, -1.93)
        self.angles.pop()
        self.angles.append((math.pi, 6.218, 44.573))
        b(0, -0.094, -0.895, 9.313, 0.263, 2.741, BASE, "brick")
        b(0, -0.167, 11.19, 9.525, 0.371, 0.164, IVORY)
        for j in range(3):
            self.sash(2.328, 2.213 + j * 4.738, 1.018, 2.362, 0.153, 2)
        self.angles.pop()
        for i, j in ((7, 14.761), (14.761, 28.88), (28.88, 39.562)):
            x = -10.947 if i == 7 else -9.354 if i < 15 else -7.49
            self.angles.append((-HALF_PI, x, (j + i) / 2))
            for u in np.arange(i + 1.227, j - 0.725, 2.585):
                for z in (2.139, 6.883, 11.578):
                    self.sash(u - (i + j) / 2, z, 1.366, 2.351, 0.129, 2)
            self.angles.pop()

    def cafe(self):
        b = self.box
        for p, q in pairwise(self.q[1:7]):
            width = math.dist(p, q)
            self.angles.append((math.atan2(*(q - p)[::-1]), *(p + q) * 0.5))
            b(0, -0.104, 2.857, width, 0.331, 0.548, WHITE)
            self.curtain(
                0, 0.158, 0.109, width - 0.399, 2.681, max(2, round(width / 1.137)), 2
            )
            for x in (-width * 0.452, width * 0.452):
                b(x, -0.163, -0.377, 0.416, 0.369, 3.384, (181, 94, 55), "brick")
            for z in (3.409, 6.142):
                ledge = 0.979 if z < 4 else 1.689
                b(0, -ledge * 0.5, z, width + ledge * 0.61, ledge + 0.172, 0.224, IVORY)
                b(0, -ledge, z + 0.199, width + ledge * 0.78, 0.083, 0.078, GREY)
            for z in (4.719, 5.845):
                b(0, -0.058, z, width, 0.149, 0.028, ASH)
            for x in (-width * 0.224, width * 0.224) if width > 5.139 else (0,):
                self.curtain(x, 0.127, 3.897, 0.913, 1.566, 1, 1)
            logo(
                self,
                "THE LUNCH LOUNGE",
                0,
                0.316,
                3.122,
                min(4.557, width * 0.792),
                0.267,
                INK,
                None,
            )
            self.angles.pop()
        self.pavement(5.967, -0.696)
        self.pavement(8.37, 1.737)
        self.pole(9.797, -0.427, 0.086, -0.429, 1.138, INK)

    def units(self):
        # Basepoint, E, 55-64. Seen from the inner car park.
        b = self.box
        self.angles.append((-HALF_PI, -5.603, 33.854))
        for i in range(10):
            x = (i - 4.5) * 5.287
            b(x, -0.193, 3.539, 5.291, 0.568, 0.834, GREY)
            b(x, -0.65, 4.146, 5.324, 1.463, 0.164, ASH)
            b(x + 2.382, -0.514, -0.574, 0.294, 1.229, 4.733, HEATH, "brick")
            self.curtain(x, 0.151, 0.089, 3.139, 2.694, 3, 2)
            b(x, -0.274, 0.487, 3.376, 0.194, 0.359, ASH)
            logo(self, str(55 + i), x, 0.481, 3.892, 0.438, 0.259, IVORY, None)
        self.angles.pop()
        self.angles.append((HALF_PI, 5.186, 30.671))
        for u in np.linspace(-23.318, 23.318, 9):
            b(u, -0.063, 2.158, 3.483, 0.398, 1.176, BASE)
            self.curtain(u, 0.278, 2.36, 3.417, 0.831, 3, 1)
        self.angles.pop()

    def frontage(self):
        self.mass()
        self.frame = INK
        n = self.number
        if n == "2637":
            self.school()
        elif n == "2324":
            self.cafe()
        elif n == "2422":
            self.units()
        elif n in ("2376", "2386"):
            self.gateway()
        elif n in ("2485", "2562"):
            self.ted()
        elif n == "2443":
            self.angles.append((HALF_PI, 2.178, 23.343))
            self.flank(28.446, 6, 4, 0, (1, 4))
            self.angles.pop()
            self.angles.append((-HALF_PI, -2.879, 19.672))
            self.flank(28.443, 6, 4, 0, (0, 1, 4, 5))
            self.angles.pop()
        elif n in ("2628", "2639"):
            self.angles.append(
                (HALF_PI, 7.987, 12.441) if n == "2628" else (HALF_PI, 0.476, 16.998)
            )
            self.houses(4 if n == "2628" else 6, 6.172 if n == "2628" else 5.596)
            self.angles.pop()
        else:
            self.houses(1, self.w - 0.023)


def build(m, key):
    building = Anderson(rows()[key], REGISTER[key])
    building.frontage()
    for role, parts in building.parts.items():
        m.parts[role].extend(parts)
