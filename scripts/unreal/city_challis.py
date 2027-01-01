"""Challis Court western annexe, King Street. Heights relative to v2 ground."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import DARKGREY, IVORY, SLATE
from city_swiftplots import Plot as Hall
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/challis.json").read_bytes())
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


class Plot(Hall):
    def pipe(self, x, y, h, colour=DARK):
        beam(self, (x, y, -0.628), (x, y, h), 0.056, colour, 7)
        for z in np.arange(0.33, h, 1.782):
            self.box(x, y, z, 0.14, 0.141, 0.051, colour, "paint")

    def generate(self):
        # The flats on the boundary stand higher than the community room.
        # Intersect the projecting stair with the annexe rather than moving
        # the adjoining housing outline or assigning its height to this room.
        prism(self, self.shape, -1.73, 2.813, PALE, "brick", roof=SLATE)
        for a, b, y, h in (
            (-3.947, 3.972, 1.945, 10.907),
            (3.972, 5.387, 1.914, 5.561),
        ):
            part = self.shape.intersection(sh.box(a, y, b, 4))
            prism(self, part, 2.78, h, GREY, "brick", roof=DARKGREY)
            for z in np.arange(5.465, h + 0.17, 2.68):
                self.box(
                    (a + b) / 2,
                    y - 0.026,
                    z - 0.154,
                    b - a,
                    0.097,
                    0.154,
                    LIME,
                    "stone",
                )
        for z in (3.479, 6.171, 8.939):
            for x in (-2.018, 1.996):
                opening(self, x, -1.893, z, 2.747, 1.409, 3, 1, IVORY)
        self.box(-0.014, -0.054, 2.611, 15.261, 0.141, 0.213, IVORY, "paint")
        for x in (-7.311, 7.287):
            self.pipe(x, -0.142, 2.782)
        for x in (-6.218, -4.309, -2.434, 1.612, 3.602, 5.758):
            opening(self, x, 0.058, 0.883, 1.587, 1.393, 2, 2, IVORY)
        self.door(-0.442, 1.572, 2.214, NAVY, double=True, boards=False)
        self.box(-0.442, -0.251, 2.303, 2.087, 0.592, 0.123, DARKGREY, "paint")
        for x in (-0.837, -0.054):
            opening(self, x, 0.162, 0.861, 0.502, 1.109, 1, 1, NAVY)


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
