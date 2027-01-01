"""Upton Close, Woolston. Two eight-home terraces. Heights relative to v2 ground."""

import json
from functools import cache
from pathlib import Path

import numpy as np
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, IVORY, WHITE
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/upton.json").read_bytes())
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
    def utilities(self, x):
        # Double bin store. Alternating brick piers and open slots in the back screen.
        z = self.surface(x, -1.775)
        self.box(x, -1.787, z - 0.22, 2.163, 1.301, 1.667, (62, 70, 77), "paint")
        for i in range(5):
            self.box(
                x, -2.46, z + 0.059 + i * 0.273, 2.162, 0.086, 0.158, BRICK, "brick"
            )
            for dx in (-0.979, -0.543, 0, 0.543, 0.979):
                self.box(
                    x + dx,
                    -2.469,
                    z + 0.205 + i * 0.273,
                    0.172 if abs(dx) > 0.901 else 0.339,
                    0.072,
                    0.141,
                    BRICK,
                    "brick",
                )
        self.box(x, -1.793, z + 1.447, 2.217, 1.437, 0.131, IRON, "paint")
        self.box(x, -2.59, z - 0.322, 0.085, 0.093, 7.629, (141, 144, 146), "paint")
        self.box(x, -2.678, z + 7.214, 0.246, 0.441, 0.131, DARK, "paint")
        self.box(x, -2.714, z + 7.18, 0.176, 0.303, 0.041, IVORY, "paint")

    def balcony(self, x, z):
        self.box(x, -0.42, z + 2.366, 1.894, 0.906, 0.182, (89, 95, 103), "paint")
        self.box(x, -0.803, z + 2.501, 1.789, 0.073, 1.077, (134, 158, 169), "glass")
        self.box(x, -0.803, z + 3.566, 1.883, 0.083, 0.047, (163, 157, 147), "paint")
        for hand in (-1, 1):
            self.box(
                x + hand * 0.879,
                -0.418,
                z + 2.501,
                0.054,
                0.779,
                1.064,
                (145, 158, 168),
                "glass",
            )
            self.box(
                x + hand * 0.879, -0.418, z + 3.566, 0.068, 0.786, 0.048, GREY, "paint"
            )
            for j in (2.664, 3.341):
                self.box(
                    x + hand * 0.746, -0.844, z + j, 0.052, 0.048, 0.052, IVORY, "paint"
                )

    def low_fence(self, x):
        z = self.surface(x, -1.126)
        for q in np.linspace(x - 1.067, x + 1.067, 10):
            self.box(q, -1.526, z - 0.241, 0.022, 0.023, 1.152, DARK, "paint")
        for h in (0.206, 0.677, 0.878):
            self.box(x, -1.526, z + h, 2.195, 0.031, 0.025, DARK, "paint")
        for q in (-0.51, 0.049, 0.601):
            self.bush(x + q, -0.826, 0.379, 0.951)

    def generate(self):
        prism(
            self,
            self.shape,
            -1.592,
            self.high,
            (161, 86, 61),
            "brick",
            1,
            self.peak,
            self.pitch,
            (79, 76, 74),
        )
        self.course(self.eave - 0.047, DARK)
        pitch = self.width / 8
        for j in range(8):
            x = (j - 3.5) * pitch
            z = self.surface(x, -0.135) + 0.065
            hand = 1 if j % 2 == 0 else -1
            entry = x + hand * 0.864
            light = x - hand * 0.941
            if (j + (0 if self.number == "0470" else 8)) in (0, 2, 5, 7, 8, 10, 13, 15):
                self.box(
                    x - hand * 0.176,
                    -0.034,
                    z + 0.064,
                    1.635,
                    0.107,
                    2.13,
                    (196, 191, 173),
                    "paint",
                )
                for i in range(13):
                    self.box(
                        x - hand * 0.245,
                        -0.041,
                        z + 2.756 + 0.161 * i,
                        1.327,
                        0.121,
                        0.155,
                        (186, 187, 183),
                        "paint",
                    )
            self.door(entry, 0.923, z + 2.108, DARKGREY, boards=False, z=z - 0.169)
            opening(self, entry, 0.163, z + 1.22, 0.138, 0.605, 1, 1, DARK)
            self.box(
                entry, -0.187, z + 0.907, 0.342, 0.053, 0.054, (159, 166, 168), "paint"
            )
            opening(self, light, 0.069, z + 1.047, 1.022, 1.071, 1, 1, IRON)
            opening(self, entry, 0.076, z + 2.796, 0.902, 1.952, 1, 1, IRON)
            opening(self, x - hand * 1.344, 0.071, z + 2.796, 0.456, 1.952, 1, 2, IRON)
            self.balcony(entry, z)
            self.low_fence(light)
            if j % 2 == 0:
                self.utilities(x + pitch * 0.5)
                self.pipe(x + pitch * 0.5, -0.166, self.eave)
        for x in np.linspace(-self.width / 2, self.width / 2, 5):
            self.box(x, -0.047, self.eave - 0.203, 0.219, 0.216, 0.692, BRICK, "brick")
            for a, b in ((-0.061, self.peak), (self.peak, 10.171)):
                for s in (-1, 1):
                    self.poly(
                        [
                            (
                                x + s * 0.103,
                                y,
                                self.high - abs(y - self.peak) * self.pitch + z,
                            )
                            for y, z in (
                                (a, -0.047),
                                (b, -0.047),
                                (b, 0.341),
                                (a, 0.341),
                            )
                        ][::s],
                        IVORY,
                        "paint",
                    )
                beam(
                    self,
                    (x, a, self.high - abs(a - self.peak) * self.pitch + 0.344),
                    (x, b, self.high - abs(b - self.peak) * self.pitch + 0.344),
                    0.083,
                    WHITE,
                    6,
                )
        self.yard(-self.width / 2, self.width / 2, -4.238, -0.047, (178, 170, 151))
        for x in np.arange(-self.width / 2 + 0.421, self.width / 2 - 0.2, 0.642):
            self.yard(x, x + 0.014, -4.236, -0.049, (116, 109, 98), 0.051)
        self.run(3 if self.edge == 1 else 1)
        for x in np.arange(-15.8, 16.2, 4.48):
            opening(self, x, 0.047, 0.467, 2.331, 1.809, 3, 1, DARKGREY)
            opening(self, x, 0.044, 3.193, 1.594, 1.131, 2, 1, DARKGREY)
        self.angles.pop()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
