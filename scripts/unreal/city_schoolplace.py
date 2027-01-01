"""School Place court at Seaward Road, Southampton."""

import json
from functools import cache
from pathlib import Path

import shapely as sh
from city_swiftplots import (
    FRAME,
    IVORY,
    SLATE,
    WHITE,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/schoolplace.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


OAK = (97, 61, 49)
CLAY = (148, 86, 64)
COURSE = (181, 116, 79)


def pitched(m, a, b, c, d, z):
    for x in (a, b):
        v = (a + b) * 0.5
        p = [(x, c, z), (v, c, z + 1.151), (v, d, z + 1.151), (x, d, z)]
        m.poly(p if x < v else p[::-1], SLATE, "tile")
        beam(m, p[0], p[1], 0.072, IVORY, 5)


class Plot(Terrace):
    def porch(self, x, depth):
        y = depth - 1.223
        pitched(self, x - 1.077, x + 1.077, y, depth + 0.071, 2.234)
        self.door(x, 0.971, 2.121, OAK, 0.057 - depth, boards=False)
        opening(self, x, 0.205 - depth, 1.064, 0.658, 0.905, 2, 1, FRAME)
        self.box(x, y + 0.071, 2.224, 2.06, 0.114, 0.096, OAK, "paint")
        self.box(x, y + 0.076, 2.237, 0.084, 0.089, 1.119, OAK, "paint")
        for i in (-1, 1):
            self.box(
                x + i * 0.904, y + 0.084, -0.331, 0.113, 0.124, 2.753, OAK, "paint"
            )
            beam(
                self,
                (x, y + 0.073, 2.249),
                (x + i * 0.482, y + 0.073, 2.871),
                0.041,
                OAK,
                5,
            )
        self.yard(x - 0.836, x + 0.866, y - 1.031, depth - 0.054)

    def generate(self):
        h = self.high
        if self.style == "corner":
            for p, axis, z, pos in [
                (self.shape.intersection(sh.box(-2, -1, 4.24, 10)), 1, h, 4.412),
                (self.shape.intersection(sh.box(4.24, -1, 12, 10)), 0, 7.388, 7.681),
            ]:
                prism(self, p, -1.453, z, CLAY, "brick", axis, pos, 0.674, SLATE)
            for x in (0.561, 2.727):
                opening(self, x, 0.12, 1.013, 1.174, 1.213, 2, 2, WHITE)
                opening(self, x, 0.121, 3.386, 1.262, 1.264, 2, 2, WHITE)
            self.run(3)
            opening(self, 0.454, 0.064, 0.914, 1.486, 1.302, 2, 2, WHITE)
            opening(self, 0.454, 0.068, 3.296, 1.422, 1.293, 2, 2, WHITE)
            self.angles.pop()
            return
        g = self.style == "gable"
        d = 0.125 if g else 1.108
        mass = self.shape.intersection(sh.box(-4, d, 4, 11))
        if not g:
            self.yard(
                -self.width * 0.527, self.width * 0.527, -0.034, d + 0.018, h=0.017
            )
        prism(self, mass, -1.769, h, CLAY, "brick", 1, self.peak, self.pitch, SLATE)
        w = self.width
        if g:
            # The steep front slopes meet the measured rear slope at the ridge.
            f = mass.intersection(sh.box(-4, d + 0.019, 4, self.peak))
            # On the lower end gable the underlying roof reaches only
            # 3.626 m above its datum. Keep the cross gable below the eave.
            spring = min(3.712, h - abs(self.peak - d) * self.pitch - 0.124)
            prism(self, f, spring, h - 0.014, CLAY, "brick", 0, -0.008, 1.143, SLATE)
            for side in (-1, 1):
                x = side * (w / 2 + 0.063)
                beam(
                    self,
                    (x, d - 0.091, h - abs(x) * 1.143),
                    (-0.008, d - 0.091, h),
                    0.088,
                    WHITE,
                    6,
                )
            offset = 0.351 if self.number != "3343" else -0.297
            for z in (0.793, 3.496):
                opening(self, offset, 0.062 - d, z, 1.721, 1.265, 3, 2, FRAME)
                self.box(
                    offset, d - 0.041, z + 1.303, 1.922, 0.12, 0.19, COURSE, "brick"
                )
        else:
            side = 1 if self.number in ("3339", "3347") else -1
            self.porch(0.674 * side, d)
            opening(self, -0.936 * side, 0.073 - d, 0.946, 1.136, 1.024, 2, 2, FRAME)
            opening(self, -0.936 * side, 0.072 - d, 3.354, 1.179, 1.164, 2, 2, FRAME)
            opening(self, 0.819 * side, 0.072 - d, 3.484, 0.638, 0.967, 1, 2, FRAME)
            self.box(
                0,
                d - 0.071,
                h - (self.peak - d) * self.pitch - 0.073,
                w + 0.049,
                0.197,
                0.115,
                IVORY,
                "paint",
            )
        for z in (2.354, 2.682):
            self.box(0, d - 0.016, z, w - 0.042, 0.053, 0.091, COURSE, "brick")
        self.run(0)
        self.door(-0.924, 0.876, 2.081, IVORY, boards=False, z=-0.153)
        opening(self, 0.575, 0.084, 1.109, 1.268, 0.983, 2, 1, FRAME)
        for x in (-0.953, 0.791):
            opening(self, x, 0.081, 3.453, 1.048, 1.036, 1, 2, FRAME)
        self.angles.pop()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
