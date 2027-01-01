"""Engineers Arms. Reconstruct the corner and two street elevations."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import WHITE
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/engineers.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


from math import atan2, cos, sin, tan

from precinct_north import logo

CREAM = (218, 206, 183)
STONE = (160, 150, 129)
INK = (34, 32, 38)
BLUE = (59, 69, 89)
OAK = (62, 40, 37)
WINE = (130, 40, 41)
GOLD = (227, 211, 151)
TILES = (97, 84, 76)
GLASS = (48, 48, 58)


class Plot(Terrace):
    def mass(self):
        # Round the two short chords at the tip between the surveyed tangents.
        # Retain all other points, including the narrow store at the north end.
        a, b = self.q[3:5]
        angle = atan2(*(b - a)[::-1])
        nose = a[0] - a[1] / tan(angle)
        radius = 1.369
        ox = nose - radius * tan(angle / 2)
        arc = [
            (ox + radius * sin(t), radius * (1 - cos(t)))
            for t in np.linspace(0, angle, 19)
        ]
        self.arc, self.ox, self.angle = arc, ox, angle
        plan = sh.Polygon([self.q[0], *arc, *self.q[4:]])
        main = plan.intersection(sh.box(5.044, -1, 15, 6.465))
        left = plan.difference(main).intersection(sh.box(-16, -1, 5.044, 6.465))
        rest = plan.difference(left).difference(main)
        prism(self, main, -1.34, self.high, CREAM, "paint", roof=TILES)
        prism(self, main, self.high, 6.558, CREAM, "brick", roof=STONE)
        prism(self, left, -1.297, 2.883, CREAM, "paint", roof=TILES)
        upper = left.intersection(sh.box(-3.718, 1.524, 5.044, 6.465))
        prism(
            self, upper, 2.862, 6.773, CREAM, "paint", 1, self.peak, self.pitch, TILES
        )
        # Hip on the Wilson Street rear range. Retain the EA shift of the crest
        # from the centre of the service wing.
        center = sh.Point(-0.488, 10.183)
        for geom in sh.get_parts(rest):
            if geom.area < 0.024:
                continue
            if geom.area < 23:
                prism(self, geom, -1.361, 2.87, CREAM, "paint", roof=TILES)
                continue
            prism(self, geom, -1.334, 5.589, CREAM, "paint", roof=None)
            for a, b in pairwise(sh.orient_polygons(geom).exterior.coords):
                self.poly(
                    [(*a, 5.589), (*b, 5.589), (center.x, center.y, 7.215)],
                    TILES,
                    "tile",
                )

    def panel(self, x, d, z, w, h, c):
        self.poly(
            [
                (x + a * w, -d, z + b * h)
                for a, b in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))
            ],
            c,
            "paint",
        )

    def sash(self, x, z, w, h, d=0.12, trim=False):
        opening(self, x, d, z, w, h, 1, 2, OAK, GLASS)
        if not trim:
            return
        for c in (-1, 1):
            self.box(
                x + c * (w * 0.5 + 0.104),
                -d,
                z - 0.044,
                0.118,
                0.198,
                h + 0.108,
                CREAM,
                "stone",
            )
            for p in (z - 0.196, z + h - 0.072):
                self.box(
                    x + c * (w * 0.49 + 0.142),
                    -d - 0.069,
                    p,
                    0.072,
                    0.231,
                    0.24,
                    BLUE,
                    "paint",
                )
        for p in (z - 0.104, z + h + 0.083):
            self.box(x, -d - 0.069, p, w + 0.532, 0.29, 0.104, BLUE, "paint")
            self.box(x, -d - 0.071, p + 0.114, w + 0.613, 0.365, 0.056, BLUE, "paint")

    def band(self, x, w):
        self.box(x, -0.087, -0.472, w, 0.207, 0.603, INK, "paint")
        self.box(x, -0.116, 2.564, w, 0.239, 0.594, INK, "paint")
        self.box(x, -0.107, 3.159, w, 0.336, 0.089, INK, "paint")

    def bar(self, x, w):
        opening(self, x, 0.109, 0.834, w, 1.454, 1, 1, OAK, GLASS)
        self.box(x, -0.117, 0.269, w + 0.042, 0.245, 0.366, OAK, "paint")
        self.panel(x, 0.25, 0.313, w - 0.053, 0.272, STONE)
        self.panel(x, 0.263, 0.346, w - 0.117, 0.198, BLUE)
        self.box(x, -0.232, 2.315, w + 0.112, 0.148, 0.22, INK, "paint")

    def frontage(self):
        end = self.ox
        self.band((end + 1.256) / 2, end - 1.256)
        for j, x in enumerate((1.476, 4.112, 6.016, 7.459, 9.277)):
            self.box(x, -0.164, -0.365, 0.421, 0.339, 2.829, CREAM, "paint")
            self.box(x, -0.177, 2.374, 0.548, 0.389, 0.225, STONE, "stone")
            if j in (0, 1, 4):
                self.box(x, -0.213, 2.612, 0.414, 0.242, 0.388, CREAM, "stone")
                self.box(x, -0.354, 2.702, 0.221, 0.071, 0.212, INK, "paint")
                self.panel(x, 0.348, 0.258, 0.262, 1.986, INK)
        for x, w in ((5.071, 1.237), (6.762, 0.893), (8.364, 1.21)):
            self.bar(x, w)
        self.box(2.764, -0.142, -0.427, 1.782, 0.345, 2.877, INK, "paint")
        logo(self, "NOW OPEN", 2.761, 0.361, 1.968, 1.493, 0.214, CREAM, None)
        logo(
            self,
            "FAMILY FRIENDS  FUN  FOOD",
            6.703,
            0.251,
            2.874,
            4.594,
            0.26,
            STONE,
            None,
        )
        self.sash(6.861, 3.672, 1.166, 1.635, 0.129, True)
        for x, w in [(-2.179, 1.126), (0.441, 0.773), (2.911, 1.077)]:
            self.sash(x, 3.505, w, 1.369, -1.395)
        self.box(-3.652, 1.407, 2.872, 0.091, 0.129, 2.751, BLUE, "paint")
        self.box(4.664, 1.407, 2.872, 0.091, 0.129, 2.751, BLUE, "paint")
        self.box(-1.302, -0.413, 2.318, 5.161, 0.953, 0.079, INK, "paint")
        self.box(-1.302, -0.917, 2.247, 5.183, 0.08, 0.114, WHITE, "paint")
        self.box(-1.071, -0.097, -0.544, 1.112, 0.216, 2.793, INK, "paint")
        self.bar(0.461, 0.832)
        self.box(-6.974, -0.051, -0.604, 5.832, 0.152, 3.431, STONE, "stone")
        for x in (-2.174, 0.749):
            z = self.surface(x, -0.468)
            self.box(x, -0.486, z - 0.161, 0.417, 0.416, 0.572, OAK, "paint")
            self.box(x, -0.281, z + 0.337, 0.409, 0.055, 0.418, WINE, "paint")

    def corner(self):
        for a, b in pairwise(self.arc):
            d = np.subtract(b, a)
            self.angles.append((atan2(*d[::-1]), *np.mean([a, b], axis=0)))
            span = np.linalg.norm(d)
            for z, h, depth, col in (
                (-0.396, 0.555, 0.166, INK),
                (2.558, 0.596, 0.204, WINE),
                (3.159, 0.078, 0.273, INK),
                (3.589, 0.082, 0.252, BLUE),
                (5.509, 0.083, 0.232, BLUE),
            ):
                self.box(0, -depth / 2, z, span + 0.053, depth, h, col, "paint")
            self.angles.pop()
        for t, ch in zip(
            np.linspace(0.087, self.angle - 0.087, len(self.label)), self.label
        ):
            if ch == " ":
                continue
            self.angles.append((t, self.ox + 1.369 * sin(t), 1.369 * (1 - cos(t))))
            logo(self, ch, 0, 0.248, 2.881, 0.334, 0.365, GOLD, None)
            self.angles.pop()
        t = self.angle / 2
        self.angles.append((t, self.ox + 1.369 * sin(t), 1.369 * (1 - cos(t))))
        self.box(0, -0.027, -0.355, 1.132, 0.398, 2.917, INK, "paint")
        self.panel(0, 0.241, 2.121, 0.942, 0.356, WHITE)
        self.panel(0, 0.241, 0.907, 0.846, 0.971, GOLD)
        self.panel(0, 0.252, 0.948, 0.772, 0.897, OAK)
        for h in np.linspace(1.16, 1.71, 6):
            self.panel(0, 0.265, h, 0.437, 0.021, STONE)
        for s in (-1, 1):
            self.sash(0.281 * s, 3.753, 0.484, 1.577, 0.112)
        self.angles.pop()

    def wilson(self):
        width = self.run(3)
        left = -width / 2
        self.band(left + 2.612, 3.196)
        self.sash(left + 2.806, 3.724, 0.943, 1.573, 0.11, True)
        self.bar(left + 2.859, 1.024)
        logo(self, "DRINKS", left + 2.602, 0.293, 2.868, 1.739, 0.227, STONE, None)
        for x in (left + 5.966, left + 9.003, left + 12.412, left + 15.677):
            self.sash(x, 3.318, 0.714, 1.313)
            self.sash(x, 0.927, 0.641, 1.152)
        self.box(left + 5.318, -0.312, 2.141, 1.126, 0.642, 0.771, STONE, "paint")
        for z in np.arange(2.219, 2.881, 0.093):
            self.box(left + 5.318, -0.643, z, 0.899, 0.043, 0.043, INK, "paint")
        self.angles.pop()

    def generate(self):
        self.mass()
        self.corner()
        self.frontage()
        self.wilson()


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
