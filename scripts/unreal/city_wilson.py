"""Survey-led industrial roofs at Wilson Street and Peel Street."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_cable import Plot as Terrace
from city_stmary import DARK, FRAME, IVORY
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/wilson.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}



NAVY = (29, 46, 69)
BLUE = (42, 73, 116)
CLAD = (190, 192, 190)
BRICK = (141, 99, 77)
SEAM = (92, 103, 113)


class Plot(Terrace):
    def gable(self, shape, peak, ridge, grade, wall, roof):
        prism(self, shape, -1.475, peak, wall, "paint", 0, ridge, grade, roof=None)
        for mask in (sh.box(-65, -20, ridge, 60), sh.box(ridge, -20, 65, 60)):
            for tri in sh.get_parts(
                sh.constrained_delaunay_triangles(shape.intersection(mask))
            ):
                if tri.area < 0.0001:
                    continue
                self.poly(
                    [
                        (x, y, peak - abs(x - ridge) * grade)
                        for x, y in sh.orient_polygons(tri).exterior.coords[:-1]
                    ],
                    roof,
                    "paint",
                )

    def take(self, l, b, r, t):
        mask = sh.box(l, b, r, t)
        a = self.leftover.intersection(mask)
        self.leftover = self.leftover.difference(mask)
        return a

    def wilson(self):
        # The openings face one another across the court. The east gables
        # face the through street. Do not merge the older ridges behind.
        silver = (168, 171, 171)
        self.gable(
            self.take(-44, -2, -22.592, 25.791), 6.757, -29.345, 0.106, CLAD, silver
        )
        self.gable(
            self.take(-8.117, -2, 12, 17.412), 6.765, -0.182, 0.113, CLAD, silver
        )
        self.body(self.take(-25.317, 38.882, 9, 55), 7.693)
        self.body(self.take(-32, 38.491, -25.317, 55), 5.731)
        self.body(self.take(-4.33, 26.649, 8, 43), 4.372)
        for right, h, crest, pitch in (
            (-13.647, 5.776, -18.42, 0.368),
            (-4.313, 5.822, -8.989, 0.359),
            (9, 5.799, 0.367, 0.363),
        ):
            self.gable(
                self.take(-42, 0, right, 45),
                h,
                crest,
                pitch,
                (154, 148, 139),
                (150, 147, 141),
            )
        for j in (9, 10, 12, 13):
            w = self.run(j)
            for z in np.arange(0.327, 5.639, 0.333):
                self.box(0, -0.022, z, w, 0.049, 0.023, SEAM, "paint")
            for sign in (-1, 1):
                self.box(
                    sign * (w * 0.5 - 0.062),
                    -0.053,
                    -0.429,
                    0.147,
                    0.157,
                    6.289,
                    NAVY,
                    "paint",
                )
            if j == 10:
                for n, x in [(10, -4.467), (9, 4.469)]:
                    self.entrance(x - 2.265, n)
                    self.light(x - 2.265, 4.183, 1.694, 2)
                    self.goods(x + 1.718, 3.014, 3.849, 2)
            if j == 12:
                self.entrance(-5.976, 8)
                self.light(-5.976, 4.167)
                self.light(-1.716, 4.167)
                self.light(-1.716, 1.142, 1.812, 2, True)
                self.goods(5.556, 3.783, 4.166, 3)
            self.angles.pop()
        # Mark the banks from the original survey frame to follow the slope.
        for x in (-22.833, -12.725):
            for j in range(7):
                y = 0.347 + j * 2.641
                self.poly(
                    [
                        (i, k, self.surface(i, k) + 0.031)
                        for i, k in (
                            (x, y),
                            (x + 4.459, y),
                            (x + 4.459, y + 0.078),
                            (x, y + 0.078),
                        )
                    ],
                    IVORY,
                    "paint",
                )

    def peel(self):
        dirty = (160, 157, 145)
        # Tall shallow roof and solar panel bank on the southern slope.
        self.gable(
            self.take(22.096, -2, 50, 38),
            9.366,
            34.236,
            0.106,
            (122, 113, 99),
            (144, 147, 146),
        )
        for y in np.arange(0.687, 34.237, 1.314):
            for x in np.arange(35.409, 44.311, 2.231):
                for a, b, c in (
                    (0, 0.037, (112, 116, 123)),
                    (0.063, 0.059, (52, 65, 80)),
                ):
                    self.poly(
                        [
                            (i, j, 9.366 - 0.106 * (i - 34.236) + b)
                            for i, j in (
                                (x + a, y + a),
                                (x + 2.188 - a, y + a),
                                (x + 2.188 - a, y + 1.246 - a),
                                (x + a, y + 1.246 - a),
                            )
                        ],
                        c,
                        "paint",
                    )
        # Low apron separating the newer hall from the older buildings.
        self.body(self.take(16.125, 19.72, 24, 27), 3.469)
        self.paving(self.take(16.125, -1.0, 24, 20))
        self.body(self.take(-15.184, -1, 0.232, 4.548), 5.873)
        self.gable(
            self.take(0.443, -1, 6.789, 31), 3.386, 6.789, 0.134, dirty, (140, 137, 132)
        )
        for l, r, h, crest, pitch, colour in (
            (-50, -30.394, 5.615, -38.121, 0.404, (160, 159, 142)),
            (-30.394, -14.228, 8.427, -22.13, 0.514, (182, 181, 171)),
            (-14.228, 0.443, 5.452, -7.133, 0.298, (123, 124, 109)),
            (0.443, 16.125, 5.274, 11.569, 0.405, (144, 138, 130)),
        ):
            self.gable(self.take(l, -2, r, 38), h, crest, pitch, dirty, colour)
            for x in (r,):
                if x <= -48 or -0.196 < x < 0.81:
                    continue
                self.box(x, -0.073, -0.343, 0.094, 0.135, 2.798, SEAM, "paint")
        # Regular narrow translucent lights on the lower sheds.
        for crest, h, pitch in ((-38.121, 5.615, 0.404), (-7.133, 5.452, 0.298)):
            for y in np.linspace(6.774, 25.163, 8):
                self.poly(
                    [
                        (x, j, h - abs(x - crest) * pitch + 0.034)
                        for x, j in (
                            (crest - 4.626, y),
                            (crest - 1.117, y),
                            (crest - 1.117, y + 0.654),
                            (crest - 4.626, y + 0.654),
                        )
                    ],
                    (115, 126, 126),
                    "glass",
                )
        for x in np.linspace(-13.26, -1.675, 5):
            opening(self, x, 0.133, 3.672, 1.548, 1.176, 2, 1, FRAME)
        for x in (-38.125, -22.138, 11.367, 29.491, 39.388):
            high = 4.522 if x > 20 else 3.121
            self.box(x, -0.077, -0.531, 4.732, 0.176, high + 0.636, SEAM, "paint")
            for z in np.arange(0.142, high, 0.276):
                self.box(x, -0.179, z, 4.597, 0.038, 0.022, DARK, "paint")

    def generate(self):
        self.leftover = self.shape
        if self.number == "4456":
            self.wilson()
        else:
            self.peel()
        assert self.leftover.area < 0.01


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
