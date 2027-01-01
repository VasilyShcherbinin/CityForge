"""Private ancillary yards and partial returns. All heights relative to local ground."""

import json
from functools import cache
from itertools import pairwise
from math import pi
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, FRAME, IVORY, SLATE, TILE, WHITE, WOOD
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/woolstonyards.json").read_bytes())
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
    def pitched(self, axis, part=None, wall=BRICK, cap=SLATE):
        prism(
            self,
            self.shape if part is None else part,
            -1.725,
            self.high,
            wall,
            "brick",
            axis,
            self.peak,
            self.pitch,
            cap,
        )

    def glen_road(self):
        if self.number == "0124":
            a = sh.box(-8, -2, 8, 15.223)
            self.pitched(0, self.shape.intersection(a), RED, TILE)
            prism(
                self,
                self.shape.difference(a),
                -1.763,
                3.173,
                BRICK,
                "brick",
                1,
                15.223,
                0.041,
                SLATE,
            )
            self.door(-1.107, 0.907, 2.114, IVORY)
            opening(self, 0.681, 0.075, 0.911, 1.447, 1.185, 3, 1, WHITE)
            opening(self, -0.18, 0.074, 3.264, 2.134, 1.224, 3, 2, WHITE)
            self.box(-1.103, -0.283, 2.231, 1.42, 0.637, 0.152, SLATE, "paint")
            for x in (-2.116, 2.116):
                z = self.high - abs(x - self.peak) * self.pitch
                beam(
                    self, (x, -0.041, z), (self.peak, -0.041, self.high), 0.071, DARK, 6
                )
            self.run(4)
            self.door(-1.261, 1.818, 2.192, WOOD, double=True)
            for x in (1.17, 3.945):
                opening(self, x, 0.065, 1.337, 1.468, 0.709, 3, 1, IRON)
            self.angles.pop()
            return
        if self.number == "0140":
            # The wing meets the northern hip slightly above its eaves.
            a = sh.box(-8, -2, 8, 9.9)
            corners = [(-3.45, 0), (3.45, 0), (3.45, 9.9), (-3.45, 9.9)]
            prism(self, sh.Polygon(corners), -1.591, 2.55, BRICK, "brick", roof=None)
            top = (self.peak, 5.431, self.high)
            for p, q in pairwise([*corners, corners[0]]):
                self.poly([(*p, 2.55), (*q, 2.55), top], TILE, "tile")
                beam(self, (*p, 2.55), top, 0.062, RED, 6)
                beam(self, (*p, 2.515), (*q, 2.515), 0.082, DARK, 6)
            prism(
                self,
                self.shape.difference(a),
                -1.683,
                3.817,
                BRICK,
                "brick",
                0,
                1.117,
                0.531,
                TILE,
            )
            for x in (-1.714, 1.694):
                opening(self, x, 0.091, 0.837, 1.942, 1.311, 3, 2, WHITE)
                self.box(x, -0.101, 0.752, 2.014, 0.216, 0.091, IVORY, "paint")
            self.run(5)
            self.door(-0.957, 0.94, 2.116, PINE)
            self.box(-0.957, -0.152, 2.204, 1.583, 0.394, 0.162, SLATE, "paint")
            opening(self, 2.772, 0.073, 0.976, 1.332, 1.099, 2, 2, WHITE)
            self.pipe(4.797, -0.084, 2.514)
            self.angles.pop()
            return
        self.pitched(1, wall=PALE)
        self.door(-1.674, 0.893, 2.108, WOOD)
        opening(self, 2.672, 0.067, 0.949, 1.142, 1.074, 2, 1, WHITE)
        self.course(2.371, DARK)
        opening(self, 0.786, 0.067, 0.947, 1.689, 1.086, 3, 2, WHITE)

    def garden(self):
        if self.number == "0406":
            self.pitched(0, wall=GREY)
            self.run(1)
            self.door(-5.717, 1.607, 2.118, WOOD, double=True)
            for x in (-3.14, 0.07, 3.274, 6.474):
                opening(self, x, 0.054, 1.552, 1.804, 0.536, 3, 1, FRAME)
            self.pipe(7.923, -0.101, 2.461)
            self.angles.pop()
            return
        if self.number == "0859":
            a = sh.box(-7, -1, -1.348, 9)
            self.pitched(0, self.shape.intersection(a), RED, TILE)
            prism(
                self,
                self.shape.difference(a),
                -1.623,
                2.336,
                BRICK,
                "brick",
                roof=SLATE,
            )
            self.door(-3.175, 1.711, 2.017, WOOD, double=True)
            self.door(2.244, 3.312, 2.086, (110, 69, 48), double=True)
            self.run(1)
            opening(self, 0.993, 0.072, 1.419, 1.749, 0.519, 3, 1, FRAME)
            self.pipe(-3.345, -0.094, 2.238)
            self.angles.pop()
            return
        if self.number == "1002":
            self.pitched(1, cap=TILE)
            self.door(0.819, 1.136, 2.14, DARKGREY)
            opening(self, -1.382, 0.061, 1.333, 1.248, 0.761, 2, 1, FRAME)
            self.course(2.724, DARK)
            return
        if self.number == "1274":
            self.pitched(1, self.shape.intersection(sh.box(-2, -1, 2, 2.041)), WOOD)
            self.boarded(0, 2.987, 2.267, WOOD)
            self.door(-0.724, 0.854, 2.021, PINE, depth=0.122)
            opening(self, 0.666, 0.118, 1.059, 1.034, 0.859, 2, 1, IVORY)
            self.yard(-1.482, 1.482, 2.046, 4.307, (97, 109, 67))
            return
        if self.number == "1548":
            self.pitched(0, cap=TILE)
            self.door(-0.143, 3.34, 2.284, WOOD, double=True)
            self.run(3)
            for x in (-2.778, 0.047, 2.644):
                opening(self, x, 0.075, 1.514, 1.573, 0.519, 3, 1, IVORY)
            self.pipe(4.51, -0.089, 2.226)
            self.angles.pop()
            return
        if self.number == "2570":
            a = sh.box(-7, -1, 1.47, 12)
            self.pitched(0, self.shape.intersection(a), wall=RED)
            prism(
                self, self.shape.difference(a), -1.639, 1.79, BRICK, "brick", roof=SLATE
            )
            self.shutter(-2.03, 2.939, 2.157, PALE)
            self.box(3.166, -0.059, 1.644, 3.459, 0.171, 0.123, DARKGREY, "paint")
            return
        self.pitched(1, wall=PALE)
        self.door(-1.877, 0.94, 1.751, WOOD)
        for x in (0.537, 2.515):
            opening(self, x, 0.073, 1.127, 1.243, 0.483, 2, 1, FRAME)
        self.course(1.816, IRON)

    def oakbank(self):
        a = sh.box(-7, -1, 0.018, 6)
        self.pitched(1, self.shape.intersection(a), RED, TILE)
        prism(
            self,
            self.shape.difference(a),
            -1.733,
            3.586,
            BRICK,
            "brick",
            1,
            1.18,
            0.52,
            SLATE,
        )
        self.run(2)
        self.box(2.597, -0.031, -1.137, 5.172, 0.097, 5.831, (202, 196, 177), "paint")
        self.box(2.597, -0.072, -1.248, 5.193, 0.116, 1.619, PALE, "stone")
        self.door(4.358, 0.787, 1.964, IVORY, depth=0.105)
        for x, z, col in [(2.601, 4.647, IRON), (-2.624, 1.921, DARK)]:
            self.box(x, -0.072, z, 5.219, 0.184, 0.113, col, "paint")
        self.pipe(0.173, -0.14, 4.673)
        self.angles.pop()
        self.run(3)
        self.box(0, -0.044, -0.929, 4.161, 0.129, 1.823, (124, 66, 45), "brick")
        self.angles.pop()

    def vineyard(self):
        self.pitched(1, wall=BRICK, cap=DARKGREY)
        for edge, count in {
            "2358": [(3, 7)],
            "2375": [(0, 6)],
            "2383": [(0, 5), (2, 5)],
        }[self.number]:
            self.run(edge)
            a, b = self.q[edge : edge + 2]
            span = np.linalg.norm(b - a)
            bay = span / count
            for j in range(count):
                x = (j + 0.5) * bay - span * 0.5
                fall = self.pitch * max(
                    abs(a[1] + (b[1] - a[1]) * f / count - self.peak)
                    for f in (j, j + 1)
                )
                head = self.high - fall - 0.242
                self.shutter(x, bay - 0.402, head, (IVORY, PALE, GREY)[j % 3])
                self.box(x, -0.073, head + 0.143, bay, 0.152, 0.09, DARKGREY, "paint")
            self.angles.pop()

    def ashburnham(self):
        # Retain the original drive exclusion over the raised garden.
        a = sh.box(-6, -1, 0.84, 4)
        self.pitched(1, self.shape.intersection(a), wall=(151, 90, 62))
        for y, z in [(-0.028, 3.011), (3.099, 2.99)]:
            self.box(-1.868, y, z, 5.618, 0.145, 0.134, DARK, "paint")
        self.box(-1.881, -0.036, -0.798, 5.408, 0.102, 1.331, (109, 65, 50), "brick")
        self.angles.append((pi / 2, 0.84, 1.54))
        self.box(0, -0.043, 3.022, 3.212, 0.171, 0.148, DARK, "paint")
        self.box(0, -0.031, 2.657, 2.559, 0.086, 0.268, (223, 214, 189), "stone")
        self.box(0, -0.042, 0.591, 2.359, 0.104, 2.067, (91, 34, 42), "paint")
        for j in range(10):
            self.box(
                0,
                -0.085,
                0.601 + 0.204 * j,
                2.339,
                0.062,
                0.193,
                (132 + 3 * (j % 3), 48, 63),
                "paint",
            )
        self.box(0, -0.118, 2.107, 0.193, 0.035, 0.047, PALE, "paint")
        self.angles.pop()
        self.box(2.704, 1.544, -0.981, 3.722, 3.057, 1.548, (99, 117, 54), "paint")
        self.box(2.697, 0.092, -1.021, 3.712, 0.196, 1.581, IVORY, "stone")
        self.box(2.697, 0.092, 0.56, 3.721, 0.214, 0.042, (136, 94, 64), "brick")
        for y in (0.245, 2.789):
            self.box(0.891, y, 2.249, 0.101, 0.107, 0.231, IRON, "paint")
            self.box(0.944, y, 2.281, 0.031, 0.089, 0.163, IVORY, "paint")

    def generate(self):
        if self.number in ("0124", "0140", "0266"):
            self.glen_road()
        elif self.number == "1976":
            self.oakbank()
        elif self.number in ("2358", "2375", "2383"):
            self.vineyard()
        elif self.number == "3980":
            self.ashburnham()
        else:
            self.garden()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
