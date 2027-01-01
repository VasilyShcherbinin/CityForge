"""Shamrock Road and adjoining garden plots at Peartree."""

import json
from functools import cache
from itertools import pairwise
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
    WOOD,
)
from city_swiftplots import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/shamrock.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


HOUSE = REGISTER["way/760026694"]["replacement_outline_enu"]
FENCE = REGISTER["way/760258617"]["replacement_grid"]["line"]
ASH = (124, 121, 116)


class Plot(Terrace):
    def hardstanding(self):
        # The sale photographs look in opposite directions along the same
        # narrow path. The old shed stood on the upper slab. The worn lawn
        # and its two brick risers stop short of the existing lane opening.
        self.yard(-1.592, 1.614, 0.021, 5.064, (158, 152, 143))
        self.yard(-0.422, 0.227, -4.947, 0.025, (154, 143, 127), 0.084)
        for a, b in ((-1.916, -0.422), (0.227, 1.874)):
            for y0, y1 in pairwise(np.linspace(-4.984, 0.026, 9)):
                for x0, x1 in pairwise(np.linspace(a, b, 4)):
                    n = int(abs(11.775 * y0 + 3.074 * x0)) % 5
                    tone = (
                        (116, 116, 64),
                        (123, 122, 66),
                        (112, 121, 61),
                        (139, 132, 77),
                        (118, 122, 59),
                    )[n]
                    self.poly(
                        [
                            (x, y, self.surface(x, y) + 0.112)
                            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
                        ],
                        tone,
                        "paint",
                    )
            for t in (-4.817, -4.439):
                self.box(
                    (a + b) * 0.5,
                    t,
                    self.surface((a + b) * 0.5, t) - 0.165,
                    b - a,
                    0.135,
                    0.325,
                    BRICK,
                    "brick",
                )
            self.box((a + b) * 0.5, 0.022, -0.377, b - a, 0.162, 0.336, BRICK, "brick")
        for i, t in enumerate((-4.871, -4.518)):
            self.box(
                -0.098,
                t,
                -0.881,
                0.639,
                0.351,
                0.257 + i * 0.095,
                (158, 152, 143),
                "stone",
            )
        for x in (-1.916, 1.874):
            for a, b in pairwise(np.linspace(-4.984, 0.039, 11)):
                self.box(
                    x,
                    (a + b) * 0.5,
                    self.surface(x, a) - 0.272,
                    0.049,
                    b - a,
                    0.389,
                    BRICK,
                    "brick",
                )
        q = np.array(FENCE) - self.origin
        lo, hi = q @ self.u
        y = (q @ self.v).mean()
        for x in (lo, hi):
            self.box(x, y, -0.318, 0.109, 0.116, 2.056, WOOD, "paint")
        for j, (a, b) in enumerate(pairwise(np.linspace(lo, hi, 17))):
            self.box(
                (a + b) / 2,
                y,
                -0.038,
                b - a - 0.008,
                0.075,
                1.71,
                (133 + j % 3 * 5, 106, 82),
                "paint",
            )
        for z in (0.141, 1.417):
            self.box((lo + hi) * 0.5, y - 0.051, z, hi - lo, 0.059, 0.08, WOOD, "paint")

    def new_house(self):
        # The 2024 flight saw a building site. Use the successor's later
        # outline. Neither the former roof nor the exposed slab measures it.
        q = np.array(HOUSE) - self.origin
        p = sh.Polygon(np.c_[q @ self.u, q @ self.v])
        l, b, r, t = p.bounds
        prism(self, p, -1.672, 0.389, BRICK, "brick", roof=None)
        prism(self, p, 0.388, 2.799, (192, 184, 163), "paint", roof=None)
        self.hip(l - 0.187, b - 0.159, r + 0.193, t + 0.146, 2.741, 5.846, 0, SLATE)
        for x in (-5.376, -2.67, 2.414):
            opening(self, x, 0.026 - b, 0.814, 1.61, 1.343, 3, 1, WHITE)
            self.box(x, b - 0.036, 2.262, 1.836, 0.171, 0.147, BRICK, "brick")
        self.door(-0.172, 1.076, 2.197, FRAME, 0.035 - b, boards=False, z=0.051)
        self.box(-0.172, b - 0.452, 2.311, 1.616, 1.173, 0.194, DARKGREY, "paint")
        self.yard(-1.032, 0.717, 0.072, b)
        self.angles.append((np.pi, 0, t))
        for x in (-2.636, 0.133, 5.424):
            opening(self, x, 0.062, 0.814, 1.567, 1.29, 3, 1, WHITE)
        opening(self, 2.765, 0.063, 0.232, 2.257, 1.982, 2, 1, WHITE)
        self.angles.pop()
        for x in (l + 0.094, r - 0.113):
            self.box(x, b - 0.054, -0.375, 0.093, 0.107, 3.103, DARKGREY, "paint")
        rise = (5.846 - 2.741) / ((t + 0.146 - b + 0.159) / 2)
        for x in (-3.673, 0.879):
            self.poly(
                [
                    (x + dx, y, 2.763 + (y - b + 0.159) * rise)
                    for dx, y in (
                        (-0.395, 3.471),
                        (0.395, 3.471),
                        (0.395, 4.274),
                        (-0.395, 4.274),
                    )
                ],
                (123, 148, 162),
                "glass",
            )

    def garages(self):
        eave = self.small_mass()
        bays = 7
        step = self.width / bays
        for i in range(bays):
            x = step * (i + 0.5) - self.width / 2
            h = min(self.surface(x, -0.033) + 1.995, self.high + self.peak * x - 0.12)
            col = (136, 143, 141) if i % 3 == 1 else (186, 183, 172)
            self.door(x, step - 0.208, h, col, boards=False)
            for z in np.arange(h - 0.236, h - 1.81, -0.268):
                self.box(x, -0.16, z, step - 0.231, 0.031, 0.018, ASH, "paint")
            self.box(x, -0.178, h - 0.81, 0.223, 0.064, 0.058, FRAME, "paint")
        for x in np.linspace(-self.width / 2 + 0.093, self.width / 2 - 0.089, 4):
            self.box(x, -0.059, -0.677, 0.069, 0.111, eave + 0.677, ASH, "paint")

    def segmented(self):
        # Two clear roof zones with a lower strip between them.
        left = self.shape.intersection(sh.box(-10, -1, -1.812, 7))
        right = self.shape.intersection(sh.box(-0.824, -1, 5, 7))
        prism(self, left, -1.579, 2.812, PALE, "paint", 1, 4.571, 0.268, FELT)
        prism(self, right, -1.582, 2.381, PALE, "paint", 1, 2.183, 0.196, FELT)
        self.yard(-1.794, -0.832, 2.043, 3.714)
        self.door(0.157, 0.912, 1.844, (73, 77, 79))
        opening(self, 1.941, 0.061, 1.063, 0.903, 0.562, 1, 1, IVORY)
        self.run(6)
        self.door(0, 1.425, 1.942, WOOD, double=True, z=-0.074)
        self.angles.pop()

    def generate(self):
        s = self.style
        if s == "hardstanding":
            self.hardstanding()
        elif s == "successor":
            self.new_house()
        elif s == "garages":
            self.garages()
        elif s == "stagger":
            self.segmented()
        elif s == "pair":
            prism(
                self,
                self.shape,
                -1.517,
                self.high,
                PALE,
                "paint",
                0,
                self.peak,
                self.pitch,
                FELT,
            )
            self.run(1)
            for x in (-0.954, 0.971):
                self.door(x, 1.279, 1.843, WOOD, z=-0.072)
            self.angles.pop()
        else:
            self.small_mass()
            if s == "short":
                self.door(-1.192, 0.835, 1.996, WOOD)
                opening(self, 0.636, 0.046, 1.204, 1.138, 0.58, 2, 1, IVORY)
            else:
                opening(self, -0.067, 0.071, 0.956, 0.605, 0.668, 1, 2, IVORY)
                self.run(3)
                self.door(-1.286, 0.885, 1.806, FRAME, z=-0.109)
                self.door(1.418, 0.898, 1.801, IVORY, boards=False, z=-0.094)
                opening(self, 0.046, 0.055, 1.162, 0.94, 0.54, 1, 1, IVORY)
                self.angles.pop()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
