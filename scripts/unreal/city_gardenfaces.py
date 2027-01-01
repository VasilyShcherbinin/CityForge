"""Private garden elevations in Woolston and Itchen. No access implied."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import DARKGREY, IVORY, SLATE, TILE, WHITE
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/gardenfaces.json").read_bytes())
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
    def garage21(self):
        # The lane edges meet the mapped gable. Recess the working leaf within the brick head.
        body = self.shape.intersection(sh.box(-10, 0.531, 10, 10))
        prism(
            self,
            body,
            -1.84,
            self.high,
            (135, 77, 53),
            "brick",
            0,
            self.peak,
            self.pitch,
            TILE,
        )
        prism(
            self,
            self.shape.intersection(sh.box(-10, -1, 10, 0.531)),
            2.289,
            self.high,
            (135, 77, 53),
            "brick",
            0,
            self.peak,
            self.pitch,
            TILE,
        )
        for x in (-1.17, 1.17):
            self.box(x, 0.387, -0.72, 0.176, 0.316, 3.015, (135, 77, 53), "brick")
        self.angles.append((0, 0, 0.531))
        self.box(0, -0.021, 2.025, 2.178, 0.088, 0.288, (135, 77, 53), "brick")
        for x in (-0.537, 0.537):
            self.box(x, -0.042, -0.541, 1.057, 0.078, 2.522, (164, 31, 22), "paint")
            for i in np.arange(-0.47, 0.52, 0.118):
                self.box(
                    x + i, -0.081, -0.39, 0.011, 0.015, 2.313, (119, 18, 13), "paint"
                )
            self.box(x, -0.089, 1.959, 1.079, 0.091, 0.092, (172, 35, 22), "paint")
        self.box(0, -0.103, 0.872, 0.267, 0.055, 0.057, IRON, "paint")
        self.box(0.021, -0.137, 0.814, 0.057, 0.034, 0.113, IVORY, "paint")
        self.angles.pop()
        self.box(-0.064, -0.083, 2.37, 0.127, 0.189, 0.193, (215, 161, 66), "paint")
        for x in (-1.246, 1.243):
            end = self.high - abs(x - self.peak) * self.pitch
            self.poly(
                [
                    (x, -0.08, end - 0.107),
                    (self.peak, -0.08, self.high - 0.107),
                    (self.peak, -0.08, self.high + 0.007),
                    (x, -0.08, end + 0.007),
                ],
                (116, 82, 63),
                "paint",
            )
            beam(
                self, (x, -0.014, end), (self.peak, -0.014, self.high), 0.044, SLATE, 7
            )

    def green86(self):
        green = (96, 122, 69)
        prism(
            self,
            self.shape,
            -1.346,
            self.high,
            green,
            "paint",
            0,
            self.peak,
            self.pitch,
            SLATE,
        )
        # The green rear wall stands in front of the ridge.
        self.box(0, -0.056, 2.044, 4.98, 0.156, 0.611, green, "paint")
        self.box(0, -0.072, 2.645, 5.003, 0.172, 0.055, SLATE, "paint")
        for x in np.arange(-2.411, 2.43, 0.097):
            self.box(x, -0.083, 2.706, 0.041, 0.198, 0.021, GREY, "paint")
        self.door(-1.863, 0.844, 2.136, (89, 48, 47), depth=0.138, boards=False)
        self.pipe(2.399, -0.124, 2.646)
        self.run(2)
        opening(self, 0.047, 0.083, 1.062, 1.132, 0.834, 2, 1, WHITE)
        self.angles.pop()

        self.bush(1.341, -0.608, 0.479, 0.627)

    def studio(self):
        # The old map records only the right part of the graphite studio.
        # The 57 returns at 2.64?3.04 m span 5.9 m, and both the patio and
        # interior listing views locate a continuous three-panel slider.
        carbon = (52, 55, 61)
        self.angles.append((-0.088, -1.563, -1.196))
        self.box(0, 1.85, -1.021, 5.78, 3.70, 3.693, carbon, "paint")
        for x in np.arange(-2.845, 2.87, 0.125):
            self.box(x, -0.038, -0.421, 0.031, 0.098, 3.067, (72, 75, 77), "paint")
        # Fell away to the rear of the studio. The 0.319 m rear overhang
        # is high above the neighbouring boundary and carries no supports.
        self.poly(
            [
                (-2.96, -0.415, 2.863),
                (2.96, -0.415, 2.863),
                (2.96, 4.019, 2.768),
                (-2.96, 4.019, 2.768),
            ],
            SLATE,
            "tile",
        )
        self.box(0, 1.799, 2.61, 5.927, 4.437, 0.152, IRON, "paint")
        self.box(0, -0.371, 2.553, 5.942, 0.123, 0.303, IRON, "paint")
        for x in (-2.19, -0.703, 0.703, 2.199):
            self.box(x, -0.267, 2.529, 0.089, 0.088, 0.033, IVORY, "paint")
        for x in (-2.957, 2.957):
            self.box(x, 1.797, 2.646, 0.057, 4.433, 0.148, IRON, "paint")
        opening(self, 0.248, 0.132, 0.338, 3.139, 2.157, 3, 1, IRON)
        self.box(-0.282, -0.222, 1.216, 0.04, 0.047, 0.372, IVORY, "paint")
        for y in np.arange(-0.679, -0.05, 0.137):
            self.box(0.079, y, 0.157, 5.514, 0.13, 0.218, (134, 105, 75), "paint")
        self.angles.pop()

    def garden(self):
        cream = self.number == "0468"
        tint = (192, 189, 146) if cream else (139, 148, 133)
        prism(
            self,
            self.shape,
            -1.09,
            self.high,
            tint,
            "paint",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        for z in np.arange(-0.331, self.high - 0.112, 0.125):
            self.box(
                0,
                -0.028,
                z,
                self.width,
                0.066,
                0.018,
                tuple(c - 45 for c in tint),
                "paint",
            )
        self.box(
            0,
            -0.047,
            self.high - 0.127,
            self.width + 0.05,
            0.205,
            0.113,
            DARKGREY,
            "paint",
        )
        if cream:
            self.door(0.062, 0.843, 2.134, (163, 173, 143), depth=0.095)
            opening(self, 1.089, 0.11, 0.981, 0.737, 0.718, 2, 1, IVORY)
            for x in (-1.463, -0.741, 0.113):
                self.box(x, -0.195, 1.542, 0.092, 0.081, 0.115, PINE, "paint")
            self.yard(-1.636, 1.654, -2.847, 0, (141, 137, 124))
            for x in (-1.253, 1.193):
                self.box(x, -0.322, -0.317, 0.45, 0.443, 0.64, DARKGREY, "paint")
                self.bush(x, -0.409, 0.282, 0.799)
        else:
            self.door(0.013, 2.146, 2.038, tint, depth=0.121, double=True)
            for x in (-0.537, 0.564):
                opening(self, x, 0.232, 1.579, 0.865, 0.27, 1, 1, DARKGREY)

    def generate(self):
        {
            "0468": self.garden,
            "0478": self.garden,
            "0483": self.studio,
            "3822": self.garage21,
            "3839": self.green86,
        }[self.number]()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
