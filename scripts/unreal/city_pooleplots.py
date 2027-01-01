"""East and west plots on Poole Road and returns along Tranby Road. Heights relative to v2 ground."""

import json
from functools import cache
from math import pi
from pathlib import Path

import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, TILE, WOOD
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/pooleplots.json").read_bytes())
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
    def generate(self):

        if self.number == "3197":
            self.yard(-2.318, 2.306, 0.032, 2.49, (156, 143, 123))
            self.yard(-0.25, 2.313, 2.481, 7.306, (145, 137, 124))
            self.run(5)
            self.fence(-1.161, 1.159, 0.139, 1.62)
            self.angles.pop()
        elif self.number == "3214":
            # 2024 last returns show a short ridge and two distinct end hips.
            prism(self, self.shape, -1.761, 3.461, RED, "brick", roof=None)
            self.hip(-1.822, -0.036, 1.84, 6.191, 3.45, 4.742, 1, TILE)
            self.shutter(-0.044, 2.763, 2.78, PINE)
            self.course(3.278, (50, 89, 61))
            for x in (-1.624, 1.633):
                self.pipe(x, -0.128, 3.431)
        elif self.number == "3236":
            setback = 1.721
            garage = sh.box(-2, setback, 2, 8).intersection(self.shape)
            self.yard(-1.386, 1.402, 0.061, setback)
            prism(self, garage, -1.412, 2.241, BRICK, "brick", roof=SLATE)
            self.run(2)
            self.shutter(0, 2.259, 1.978, IVORY)
            self.angles.pop()
        elif self.number == "3244":
            prism(self, self.shape, -1.509, self.high, GREY, "paint", roof=SLATE)
            self.run(2)
            for x in (-1.291, 1.292):
                self.shutter(x, 2.188, 1.997, (182, 183, 176))
            self.course(2.161, DARKGREY)
            self.angles.pop()
        elif self.number == "3268":
            self.shed(PALE, DARKGREY, 1)
            self.run(2)
            self.door(-1.453, 0.887, 2.146, NAVY, boards=False)
            opening(self, 0.552, 0.054, 1.077, 2.213, 1.115, 3, 1, IVORY)
            self.angles.pop()
        elif self.number == "3181":
            self.shed(WOOD, DARKGREY)
            self.door(-0.46, 1.352, 1.971, PINE, double=True)
            opening(self, 1.136, 0.073, 1.158, 0.916, 0.736, 2, 1, IVORY)
        elif self.number == "3191":
            self.shed(GREY, SLATE, 1)
            self.run(2)
            self.door(0.379, 1.398, 2.109, DARKGREY, double=True)
            for x in (-1.844, 2.187):
                opening(self, x, 0.068, 1.237, 1.271, 0.862, 2, 1, IVORY)
            self.course(2.632, DARKGREY, 6.968)
            self.angles.pop()
        elif self.number == "3204":
            for a, b, h in ((-4.2, -0.389, 3.144), (0.451, 4.117, 2.885)):
                p = self.shape.intersection(sh.box(a, -1, b, 4))
                prism(self, p, -1.34, h, WOOD, "paint", 1, -0.043, 0.25, SLATE)
                self.angles.append((pi, (a + b) * 0.5, 3.292))
                self.door(0.168, 1.199, h - 1.031, DARKGREY, double=True)
                self.angles.pop()
            self.yard(-0.4, 0.46, 0.004, 3.28)
            self.fence(-0.512, 0.519, 2.968, 1.623)
        elif self.number == "3285":
            self.shed(GREY, SLATE, 1)
            self.run(2)
            self.shutter(-0.513, 3.496, 2.763, NAVY)
            self.door(1.947, 0.891, 2.474, DARKGREY)
            self.angles.pop()
        elif self.number == "3304":
            self.shed((148, 146, 132), SLATE, 1)
            self.door(-1.884, 0.914, 2.114, DARKGREY)
            for x in (-0.198, 1.672):
                opening(self, x, 0.064, 1.318, 1.208, 0.868, 2, 1, IVORY)


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
