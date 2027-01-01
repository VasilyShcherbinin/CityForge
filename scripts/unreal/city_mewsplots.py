"""Garden buildings between Church Road, Church Mews and Longmore Crescent. Heights relative to v2 ground."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, TILE, WHITE, WOOD
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/mewsplots.json").read_bytes())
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

        if self.number == "1070":
            # No. 130. White shiplap facing the lawn, red door on the narrow
            # north face, black drip and a cap of ivy above the side light.
            self.shed(WHITE, DARKGREY, 1)
            self.run(2)
            self.door(-0.284, 0.817, 2.046, (132, 44, 42), boards=True)
            opening(self, -0.284, 0.193, 1.471, 0.571, 0.427, 3, 2, WHITE)
            self.angles.pop()
            self.run(3)
            self.boarded(0, 3.424, 2.348, (208, 206, 196))
            opening(self, 0.07, 0.099, 1.236, 0.99, 0.756, 2, 1, DARKGREY)
            self.angles.pop()
            self.bush(-1.322, 1.352, 0.443, 0.812)
            self.bush(-1.254, 1.962, 0.365, 0.598)
            for i, y in enumerate(np.arange(0.139, 2.963, 0.473)):
                for j in range(2):
                    green = (56 + 8 * j, 68 + 4 * i, 46 + 5 * j)
                    z = 2.151 + 0.063 * ((i + j) % 3)
                    self.box(
                        -1.073 + 0.343 * j,
                        y,
                        z,
                        0.396,
                        0.489,
                        2.512 - z,
                        green,
                        "paint",
                    )
                    if not j:
                        self.box(
                            -1.193,
                            y - 0.031,
                            z - 0.142,
                            0.178,
                            0.368,
                            0.227,
                            green,
                            "paint",
                        )
        elif self.number == "1073":
            self.shed((120, 129, 131), DARKGREY)
            self.door(-0.516, 0.74, 1.742, (74, 89, 102))
            self.boarded(0.68, 1.516, 1.652, (127, 137, 151))
        elif self.number == "1096":
            self.shape = self.shape.intersection(sh.box(-3, -1, 1.991, 4))
            self.width = 3.957
            self.shed(GREY, SLATE, 1)
            self.door(0.38, 1.427, 1.944, DARKGREY, double=True)
        elif self.number == "1047":
            wing = sh.Polygon(self.q[4:8])
            prism(
                self,
                self.shape.difference(wing),
                -1.489,
                self.high,
                BRICK,
                "brick",
                0,
                self.peak,
                self.pitch,
                TILE,
            )
            prism(self, wing, -1.474, 2.788, BRICK, "brick", roof=SLATE)
            for x in (-1.131, 1.134):
                opening(self, x, 0.089, 1.257, 1.438, 0.812, 2, 1, IVORY)
            self.run(5)
            self.door(0.167, 0.881, 2.039, PINE, boards=False)
            self.angles.pop()
        elif self.number == "1029":
            self.setback(0.731, 1.341)
            self.angles.append((0, 0, 0.731))
            self.shed(GREY, DARKGREY)
            self.shutter(0.014, 2.387, 2.063, (57, 64, 68))
            self.angles.pop()
        elif self.number == "1030":
            self.setback(0.721, 1.149)
            self.shed(WOOD, DARKGREY, 1)
            self.angles.append((0, 0, 0.721))
            self.door(-0.523, 0.861, 1.711, WOOD)
            opening(self, 0.613, 0.061, 0.794, 0.731, 0.611, 1, 1, IVORY)
            self.angles.pop()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
