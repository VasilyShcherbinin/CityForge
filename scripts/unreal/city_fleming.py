"""Weston Grove Road flats and Fleming Court."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import (
    BRICK,
    DARKGREY,
    FELT,
    FRAME,
    IVORY,
    PALE,
    SLATE,
    WHITE,
)
from city_swiftplots import Plot as Terrace
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/fleming.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


CLAY = (157, 92, 65)


class Plot(Terrace):
    def court(self):
        central = self.shape.intersection(sh.box(-10, -1, 7.93, 21))
        side = self.shape.difference(central)
        prism(self, central, -1.854, self.high, CLAY, "brick", roof=FELT)
        prism(self, side, -1.851, 2.734, CLAY, "brick", roof=FELT)
        # A cream link between the four-floor brick wings.
        for edge, places, short in [
            (0, (-2.517, 2.471), False),
            (1, (-1.912, 1.526), True),
            (2, (0,), False),
            (4, (-1.533, 1.439), True),
            (5, (0,), False),
            (10, (-6.543, -3.354, -0.471, 2.679, 5.773), False),
            (11, (-1.946, 1.858), True),
            (14, (0,), False),
            (15, (-1.661, 1.831), False),
        ]:
            w = self.run(edge)
            self.box(0, -0.073, 10.104, w + 0.095, 0.216, 0.144, IVORY, "paint")
            self.box(
                -w / 2 + 0.141, -0.059, -0.421, 0.086, 0.107, 10.544, FRAME, "paint"
            )
            for j, x in enumerate(places):
                ribbon = short and j == 1
                for z in (0.864, 3.343, 5.832, 8.314):
                    opening(
                        self,
                        x,
                        0.083,
                        z + 0.45 * ribbon,
                        1.685,
                        0.583 if ribbon else 1.213,
                        3 if ribbon else 2,
                        1,
                        WHITE,
                    )
            if edge == 4:
                for i, text in enumerate(("FLEMING", "COURT")):
                    logo(
                        self,
                        text,
                        0.412 + i * 0.541,
                        0.069,
                        5.359 - i * 0.29,
                        1.944,
                        0.279,
                        IVORY,
                        None,
                    )
            self.angles.pop()
        self.run(3)
        for z in (0, 2.466, 4.952, 7.448):
            self.box(0, -0.079, z, 4.593, 0.185, 1.271, (196, 199, 190), "paint")
            opening(self, 0, 0.163, z + 1.242, 4.488, 1.105, 4, 1, WHITE)
        self.door(-0.411, 1.047, 2.194, FRAME, 0.208, z=-0.237)
        opening(self, -0.411, 0.342, 0.87, 0.881, 1.195, 2, 1, IVORY)
        self.angles.pop()
        self.yard(1.953, 6.513, 8.343, 9.524)
        for x in (9.412, 12.389):
            self.door(x, 2.581, 2.204, IVORY, -16.383, boards=False, z=-0.281)

    def flats(self):
        tall = self.style == "tall"
        x = self.width * 0.5
        y = self.q[2, 1]
        eave = 10.548 if tall else 7.832
        prism(self, self.shape, -1.612, eave, BRICK, "brick", roof=None)
        a, b = (3.78, 3.724) if tall else (4.038, 5.164)

        def layer(t, z):
            return [
                (-x + a * t, b * t, z),
                (x - a * t, b * t, z),
                (x - a * t, y - b * t, z),
                (-x + a * t, y - b * t, z),
            ]

        p = layer(0, eave)
        q = layer(1, self.high)
        for i in range(4):
            self.poly([p[i - 1], p[i], q[i], q[i - 1]], SLATE, "tile")
        self.poly(q, FELT, "paint")
        for edge in range(4):
            width = self.run(edge)
            self.box(
                0, -0.049, eave - 0.104, width + 0.118, 0.242, 0.136, IVORY, "paint"
            )
            bays = 5 if width > 15 else 3
            for j, u in enumerate(
                np.linspace(-width / 2 + 1.928, width / 2 - 1.928, bays)
            ):
                for i in range(4 if tall else 3):
                    if edge == 0 and j == bays // 2 and not i:
                        self.door(u, 1.667, 2.148, DARKGREY, double=True, z=-0.142)
                        self.box(u, -0.57, 2.252, 2.611, 1.354, 0.157, IVORY, "paint")
                    else:
                        z = 0.857 + 2.569 * i
                        opening(self, u, 0.081, z, 1.944, 1.246, 3, 1, FRAME)
                        self.box(u, -0.059, z + 1.286, 2.12, 0.159, 0.11, PALE, "stone")
            self.box(
                -width / 2 + 0.128,
                -0.053,
                -0.367,
                0.091,
                0.088,
                eave + 0.341,
                FRAME,
                "paint",
            )
            self.angles.pop()
        self.yard(-1.616, 1.662, -2.407, -0.073)

    def generate(self):
        if self.style == "court":
            self.court()
        elif self.style == "garage":
            self.small_mass()
            for i, x in enumerate(np.linspace(-11.134, 11.123, 9)):
                self.door(x, 2.532, 2.146, IVORY if i % 2 else PALE, boards=False)
        else:
            self.flats()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
