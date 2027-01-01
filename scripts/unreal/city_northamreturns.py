"""Northam Road, Brintons Road and the two smaller railway-side structures."""

import json
from functools import cache
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, TILE, WHITE, WOOD
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/northamreturns.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RED = (137, 65, 46)
PALE = (166, 157, 133)
GREY = (154, 145, 129)
LIME = (189, 181, 157)
DARK = (52, 48, 43)
PINE = (41, 98, 69)
BLUE = (41, 93, 146)
IRON = (40, 43, 49)
GLASS = (86, 88, 87)
NAVY = (46, 57, 75)
ZINC = (92, 115, 138)


class Plot(Base):
    def light_head(self, x, z, w, depth=0.073, h=1.345):
        opening(self, x, depth, z, w, h, 1, 2, WHITE)
        self.box(
            x, -depth - 0.036, z + h + 0.067, w + 0.287, 0.172, 0.172, IVORY, "stone"
        )
        self.box(x, -depth - 0.109, z - 0.128, w + 0.241, 0.169, 0.086, PALE, "stone")

    def service(self):
        small = self.number == "4003"
        prism(
            self,
            self.shape,
            -1.474,
            self.high,
            GREY if small else (143, 91, 73),
            "paint" if small else "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        if small:
            self.door(-0.861, 1.106, 2.131, IRON, boards=False)
            self.course(2.739, DARK)
            self.pipe(2.101, -0.091, 2.78)
            for x in np.arange(0.441, 1.627, 0.177):
                self.box(x, -0.089, 1.019, 0.067, 0.103, 0.824, (97, 93, 87), "paint")
        else:
            for x in (-7.218, 7.218):
                self.box(x, 2.329, 4.394, 0.328, 3.271, 0.443, BRICK, "brick")
                self.box(x, 2.329, 4.828, 0.423, 3.354, 0.112, GREY, "stone")
            self.course(4.351, IRON)
            for x in np.linspace(-6.881, 6.881, 5):
                self.box(x, -0.07, -0.419, 0.294, 0.168, 4.711, (143, 91, 73), "brick")
            self.door(-1.638, 1.731, 2.572, DARKGREY, double=True)
            for x in (-5.17, 1.749, 5.139):
                self.box(x, -0.049, 2.587, 1.963, 0.152, 0.914, GREY, "stone")
                for z in np.arange(2.695, 3.471, 0.103):
                    self.box(x, -0.121, z, 1.744, 0.07, 0.054, IRON, "paint")
            self.pipe(6.452, -0.12, 4.339)

    def brintons(self):
        # Single outer hip, with the short high ridge beside the party wall.
        corners = self.q[5], self.q[0], self.q[1], (-2.441, 8.3)
        eave = 5.798
        prism(self, sh.Polygon(corners), -1.507, eave, RED, "brick", roof=None)
        a, b, c, d = [(*xy, eave) for xy in corners]
        p = (-2.452, self.peak, self.high)
        r = (-1.244, self.peak, self.high)
        for pts in ((a, b, r, p), (b, c, r), (c, d, p, r)):
            self.poly(pts, TILE, "tile")
        self.poly([d, a, p], RED, "brick")
        for pt in (b, c, p):
            beam(self, pt, r, 0.067, BRICK, 6)
        self.course(eave - 0.085, DARKGREY)
        self.pipe(-2.302, -0.094, eave - 0.096)
        # Secondary pitch falls to the outside, then a low flat return.
        rear = sh.Polygon([self.q[2], self.q[3], self.q[4], (-2.441, 8.3)])
        back = sh.box(-5, 12.891, 2, 20)
        prism(
            self,
            rear.difference(back),
            -1.689,
            5.182,
            RED,
            "brick",
            0,
            -2.445,
            0.337,
            SLATE,
        )
        prism(self, rear.intersection(back), -1.611, 2.476, BRICK, "brick", roof=SLATE)
        self.base = 0.238
        self.arch(-1.56, 0, IVORY)
        self.door(-1.56, 0.887, 2.109, WOOD)
        self.box(-1.56, -0.343, 0.105, 1.233, 0.767, 0.127, GREY, "stone")
        opening(self, 0.732, 0.077, 3.688, 1.011, 1.456, 1, 2, IVORY)
        self.box(0.732, -0.143, 5.208, 1.337, 0.164, 0.113, PALE, "stone")
        # Three-sided bay with pale surround and a thin tiled cap.
        bay = [(-0.543, 0), (-0.114, -0.614), (1.561, -0.614), (1.99, 0)]
        prism(self, sh.Polygon(bay), -1.16, 2.542, IVORY, "paint", roof=SLATE)
        for (x, y), (u, v) in pairwise(bay):
            width = np.hypot(u - x, v - y)
            self.angles.append((np.arctan2(v - y, u - x), (u + x) * 0.5, (v + y) * 0.5))
            opening(
                self,
                0,
                0.042,
                0.847,
                width - 0.206,
                1.55,
                1 if width < 1 else 2,
                1,
                WHITE,
            )
            self.box(0, -0.165, 2.069, width - 0.129, 0.038, 0.052, WHITE, "paint")
            self.angles.pop()
            self.poly(
                [(x, y, 2.542), (u, v, 2.542), (0.743, 0.021, 3.102)], SLATE, "tile"
            )
        self.box(0.774, -2.261, -0.485, 2.984, 0.197, 1.123, RED, "brick")
        self.box(0.774, -2.261, 0.631, 3.033, 0.223, 0.083, DARK, "brick")
        self.bush(1.948, -1.312, 0.541, 1.208)

    def turret(self, ring):
        poly = sh.Polygon(ring)
        prism(self, poly, -1.58, 2.693, IVORY, "paint", roof=None)
        prism(self, poly, 2.693, 11.285, BRICK, "brick", roof=None)
        peak = (-7.176, 2.866, 13.09)
        for i, (a, b) in enumerate(pairwise(np.vstack([ring, ring[0]]))):
            self.poly([(*a, 11.285), (*b, 11.285), peak], SLATE, "tile")
            beam(self, (*a, 11.285), peak, 0.037, IRON, 5)
            if 1 <= i <= 3:
                continue
            self.angles.append((np.arctan2(*(b - a)[::-1]), *((a + b) * 0.5)))
            for z in (2.666, 5.478, 8.298, 11.108):
                self.box(0, -0.046, z, 1.757, 0.173, 0.218, IVORY, "stone")
                self.box(
                    0,
                    -0.119,
                    z + 0.197,
                    1.786,
                    0.107,
                    0.055,
                    IRON if z > 11 else GREY,
                    "paint",
                )
            if i in (0, 6):
                for j in range(4):
                    opening(
                        self, 0, 0.083, 0.757 + j * 2.807, 1.263, 1.312, 1, 2, WHITE
                    )
            if i == 7:
                for j in range(3):
                    x = (-0.261, 0.133, -0.336)[j]
                    z = 3.614 + j * 2.825
                    self.box(x, -0.214, z, 0.052, 0.514, 0.057, IRON, "paint")
                    for a0, b0 in pairwise(np.linspace(0, 2 * pi, 13)):
                        self.poly(
                            [
                                (x, -0.388, z),
                                *(
                                    (
                                        x + 0.257 * cos(t),
                                        -0.504 + 0.146 * sin(t),
                                        z + 0.214 * sin(t),
                                    )
                                    for t in (a0, b0)
                                ),
                            ],
                            DARKGREY,
                            "paint",
                        )
            self.angles.pop()

    def mansard(self, x0, x1, front, height, step, dormers):
        start = height - 2.072
        a, b, c, d = [
            (x, front + y, z)
            for x, y, z in (
                (x0, 0, start),
                (x1, 0, start),
                (x1, step, height),
                (x0, step, height),
            )
        ]
        self.poly([a, b, c, d], SLATE, "tile")
        self.poly([a, d, (x0, front + step, start)], SLATE, "tile")
        self.poly([b, (x1, front + step, start), c], SLATE, "tile")
        self.box(
            (x0 + x1) / 2,
            front - 0.047,
            start - 0.103,
            x1 - x0,
            0.157,
            0.115,
            DARKGREY,
            "paint",
        )
        for x in dormers:
            self.box(
                x,
                front + step * 0.403,
                start + 0.091,
                1.253,
                step * 0.961,
                1.746,
                DARKGREY,
                "tile",
            )
            self.light_head(x, start + 0.217, 0.956, 0.146 - front, 1.372)
            self.box(
                x, front + 0.239, start + 1.841, 1.427, 0.828, 0.077, IVORY, "stone"
            )

    def corner(self):
        row = REGISTER["way/145391833"]
        tower = sh.Polygon(row["local_tower"])
        main = sh.Polygon(row["mass"]).difference(tower)
        # Vertical walls give way to the slate mansards above the second
        # floor on the west, one floor lower to the east.
        split = sh.box(-12, 0, -0.436, 10.181)
        for high, body, y in [
            (11.166, main.intersection(split), 1.141),
            (8.443, main.difference(split), 0.887),
        ]:
            prism(self, body, -1.598, 2.641, IVORY, "paint", roof=None)
            prism(self, body, 2.641, high - 2.072, BRICK, "brick", roof=SLATE)
            crown = body.intersection(sh.box(-14, y + 0.829, 15, 17))
            prism(self, crown, high - 2.072, high, SLATE, "tile", roof=SLATE)
        self.turret(np.asarray(row["local_tower"]))
        self.mansard(-5.551, -0.436, 1.141, 11.166, 0.829, [-4.206, -1.936])
        self.mansard(-0.436, 7.933, 0.887, 8.443, 0.829, [1.104, 3.689, 6.175])
        # West and east street bays have different heights and pane widths.
        for x, width in [
            (-4.146, 0.889),
            (-1.913, 1.164),
            (0.965, 1.134),
            (2.905, 0.358),
            (4.814, 0.924),
            (6.451, 1.015),
        ]:
            front = 1.141 if x < 0 else 0.887
            for i in range(3 if x < 0 else 2):
                if i == 0 and x == 2.905:
                    continue
                self.light_head(x, 0.691 + i * 2.825, width, 0.065 - front)
        self.box(3.11, 0.849, -0.364, 1.08, 0.181, 2.578, WHITE, "paint")
        for x in (2.918, 3.296):
            self.box(x, 0.747, 0.787, 0.146, 0.034, 1.136, IRON, "glass")
        self.box(3.11, 0.688, 0.043, 1.338, 0.613, 0.102, GREY, "stone")
        for x, y, h in [
            (-5.118, 1.047, 8.937),
            (-0.851, 1.047, 8.939),
            (0.086, 0.786, 6.193),
            (7.529, 0.786, 6.149),
        ]:
            self.pipe(x, y, h)
        a, b = np.array(row["mass"][-1]), np.array(row["mass"][0])
        self.angles.append((np.arctan2(*(b - a)[::-1]), *((a + b) * 0.5)))
        for x in (-3.771, -1.746, 0.31, 2.412):
            for j in range(2 if x < -2.382 else 3):
                if j == 0 and x < -1:
                    continue
                self.light_head(x, 0.711 + 2.76 * j, 0.954)
        self.box(-2.447, -0.052, -0.478, 2.773, 0.159, 2.729, DARK, "paint")
        self.box(-2.447, -0.172, 2.187, 2.969, 0.194, 0.209, IVORY, "stone")
        self.pipe(0.928, -0.13, 8.89)
        self.angles.pop()
        for i in (4, 5):
            a, b = np.array(row["mass"][i]), np.array(row["mass"][i + 1])
            self.angles.append((np.arctan2(*(b - a)[::-1]), *((a + b) * 0.5)))
            for x in [-1.611, 1.606] if i == 4 else [-4.231, -1.359, 1.347, 4.237]:
                for j in range(2):
                    self.light_head(x, 0.721 + j * 2.803, 0.966)
            self.angles.pop()

    def generate(self):
        if self.number == "4010":
            self.corner()
        elif self.number == "4178":
            self.brintons()
        else:
            self.service()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
