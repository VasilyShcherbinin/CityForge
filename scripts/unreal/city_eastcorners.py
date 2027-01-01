"""Stepped returns around Woolston. No surveyed housefront is assigned from a neighbouring sale. Heights relative to v2 ground."""

import json
from functools import cache
from math import pi
from pathlib import Path

import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, TILE
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/eastcorners.json").read_bytes())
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
    def manor(self):
        # The corner is nearly twice the height of the south range. Maintain
        # the bevel at the street junction and the surveyed rear division.
        yellow = (166, 130, 96)
        large = self.shape.intersection(sh.box(-15, -1, 3.817, 8))
        low = self.shape.intersection(sh.box(3.817, -1, 14, 8))
        waist = large.intersection(sh.box(-15, -1, 6, 5.68))
        east = large.intersection(sh.box(-15, 5.68, 6, 9))
        h = 6.384
        prism(self, waist, -1.442, h, BRICK, "brick", roof=None)
        # Hip the north return across the chamfer, retaining the ridge on
        # its own side of the neighbouring chimney line.
        a, b, c, f, g = [
            (x, y, h)
            for x, y in (
                (-11.931, 0.024),
                (3.839, 0.023),
                (3.839, 5.706),
                (-11.196, 5.681),
                (-11.951, 4.796),
            )
        ]
        u, v = (-9.151, 2.468, 8.622), (1.699, 2.475, 8.556)
        for face in ((a, b, v, u), (b, c, v), (c, f, u, v), (f, g, a, u)):
            self.poly(face, TILE, "tile")
        for x, y in ((a, u), (b, v), (c, v), (f, u), (u, v)):
            beam(self, x, y, 0.067, DARKGREY, 6)
        prism(self, east, -1.614, 6.333, BRICK, "brick", roof=SLATE)
        bay = large.intersection(sh.box(-6.825, 4.029, -2.814, 7.077))
        prism(self, bay, 6.219, 7.963, BRICK, "brick", 0, -4.826, 0.736, TILE)
        prism(self, low, -1.625, 4.237, yellow, "brick", 1, 2.623, 0.385, SLATE)
        self.run(4)
        self.door(-2.864, 0.914, 2.243, NAVY, boards=False)
        for z in (1.028, 4.025):
            opening(self, 1.092, 0.081, z, 1.821, 1.684, 3, 1, IVORY)
            opening(self, -1.882, 0.081, z, 0.672, 1.628, 1, 1, IVORY)
        self.angles.pop()
        self.run(5)
        for z in (1.098, 4.117):
            opening(self, 0.021, 0.109, z, 1.671, 1.619, 2, 1, IVORY)
        self.angles.pop()
        self.run(6)
        for z in (1.093, 4.119):
            opening(self, -0.141, 0.082, z, 1.717, 1.641, 2, 1, IVORY)
        self.angles.pop()
        self.run(2)
        for x in (-5.291, -2.655, 0.134):
            opening(self, x, 0.079, 1.209, 1.699, 1.315, 2, 1, IVORY)
        self.door(4.931, 0.921, 2.194, NAVY, boards=False)
        opening(self, 4.713, 0.077, 4.273, 1.374, 1.412, 2, 1, IVORY)
        self.angles.pop()
        self.run(1)
        self.shutter(0.063, 3.357, 2.521, DARKGREY)
        self.angles.pop()

    def swift(self):
        # The paired shallow wings on the access side flank the open court.
        body = self.shape.intersection(sh.box(-4, 8.625, 14, 17))
        prism(self, body, -1.421, 7.145, RED, "brick", 1, 11.516, 1.483, SLATE)
        gate = self.shape.intersection(sh.box(2.111, 6.633, 5.947, 8.639))
        prism(self, gate, -1.316, 5.171, RED, "brick", roof=DARKGREY)
        for a, b, s, cap in ((-3, 2.141, -2.113, 3.214), (5.914, 11, 10.351, 3.213)):
            low = self.shape.intersection(sh.box(a, -1, b, 8.627))
            prism(self, low, -1.65, cap, BRICK, "brick", 0, s, 0.151, SLATE)
        self.run(0)
        self.shutter(0.037, 2.856, 2.243, (96, 108, 118))
        self.angles.pop()
        self.run(4)
        self.shutter(-0.015, 2.831, 2.235, (96, 108, 118))
        self.angles.pop()
        self.run(2)
        self.door(0.273, 0.914, 2.215, NAVY, boards=False)
        opening(self, 0.152, 0.056, 3.137, 1.418, 1.271, 2, 1, IVORY)
        self.angles.pop()
        self.run(6)
        for x in (1.441, 4.434):
            opening(self, x, 0.055, 1.028, 1.659, 1.324, 2, 1, IVORY)
        self.angles.pop()
        self.run(5)
        for x in (3.438, 5.127):
            opening(self, x, 0.064, 3.62, 0.983, 1.256, 1, 1, IVORY)
        self.angles.pop()

    def sea(self):
        # The separate two-flat Lodge to the south is not part of this house.
        for a, b, z, axis, peak, slope in (
            (-4, 1.746, 6.397, 0, -0.456, 0.559),
            (1.746, 3.263, 5.744, 1, 4.781, 0.606),
            (3.263, 9.319, 6.327, 1, 6.769, 0.413),
            (9.319, 14, 6.514, 1, 6.923, 0.53),
        ):
            part = self.shape.intersection(sh.box(a, -1, b, 10))
            prism(self, part, -1.392, z, BRICK, "brick", axis, peak, slope, TILE)
        self.run(0)
        self.door(0.785, 0.903, 2.197, PINE, boards=False)
        opening(self, -0.837, 0.068, 0.997, 1.354, 1.272, 2, 1, IVORY)
        opening(self, -0.643, 0.075, 3.694, 1.438, 1.366, 2, 1, IVORY)
        self.angles.pop()
        self.run(2)
        for x in (-1.453, 0.749, 2.669):
            opening(self, x, 0.077, 1.102, 1.277, 1.412, 2, 1, IVORY)
        self.angles.pop()
        self.run(4)
        for z in (1.221, 3.813):
            opening(self, 0.138, 0.079, z, 1.896, 1.108, 3, 1, IVORY)
        self.angles.pop()
        self.run(6)
        for x in (-4.938, -2.183, -0.164, 2.648, 5.945):
            opening(self, x, 0.083, 1.094, 1.433, 1.232, 2, 1, IVORY)
        self.angles.pop()

    def coopers(self):
        # A full-depth court of garage roofs falls to two internal eaves.
        # The last five metres are now open ground.
        front = self.shape.intersection(sh.box(-11, 0.079, 5, 7))
        back = self.shape.intersection(sh.box(-11, -11.473, 5, 0.079))
        prism(self, front, -1.409, 2.796, GREY, "brick", 1, 5.826, 0.063, SLATE)
        prism(self, back, -1.411, 2.796, GREY, "brick", 0, -10.173, 0.063, SLATE)
        self.yard(-9.644, -4.174, -16.721, -11.476)
        self.fence(-9.582, -4.254, -16.561, 1.897)
        for x in (-2.791, -0.063, 2.713):
            self.shutter(x, 2.261, 2.121, DARKGREY)
        self.angles.append((pi / 2, -4.149, -5.717))
        for x in (-4.127, -1.406, 1.313, 4.088):
            self.shutter(x, 2.22, 2.122, (82, 101, 107))
        self.angles.pop()

    def generate(self):
        {
            "2394": self.manor,
            "0257": self.swift,
            "3333": self.sea,
            "1696": self.coopers,
        }[self.number]()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
