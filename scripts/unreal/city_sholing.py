"""Houses at the west end of Sholing Road opposite Peartree Green."""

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
    WHITE,
    WOOD,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/sholing.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RUF = (133, 126, 115)
TILE = (104, 65, 54)
CAP = (105, 91, 79)
IRON = (49, 49, 47)
STONE = (169, 165, 147)


class Plot(Terrace):
    def bay(self, x, width, d, eave, base, col):
        self.box(x, -d * 0.5, -0.843, width, d + 0.049, eave + 0.845, col, "paint")
        for z in (base + 0.735, eave - 1.663):
            opening(self, x, d + 0.024, z, width - 0.209, 1.434, 3, 1, WHITE)
            self.box(
                x, -d - 0.143, z + 1.115, width - 0.224, 0.042, 0.048, FRAME, "paint"
            )
            for s in (-1, 1):
                self.angles.append((s * np.pi / 2, x + s * width / 2, -d * 0.5))
                opening(self, 0, 0.058, z, d - 0.127, 1.408, 1, 1, FRAME)
                self.angles.pop()
        if self.style in ("navan", "partner", "wynd"):
            z = base + 2.317
            self.box(
                x, -d - 0.051, z, width + 0.008, 0.112, eave - z - 1.816, TILE, "tile"
            )
            for i in np.arange(z + 0.142, eave - 1.812, 0.127):
                self.box(
                    x, -d - 0.118, i, width + 0.021, 0.038, 0.028, (119, 69, 54), "tile"
                )
        ridge = eave + width * 0.389
        prism(
            self,
            sh.box(x - width * 0.5, -d - 0.021, x + width * 0.5, 2.29),
            eave - 0.031,
            ridge,
            col,
            "paint",
            0,
            x,
            0.778,
            CAP,
        )
        for dx in (-width * 0.535, width * 0.535):
            beam(
                self,
                (x + dx, -d - 0.074, eave - 0.027),
                (x, -d - 0.074, ridge + 0.056),
                0.092,
                IVORY,
                6,
            )

    def semi(self):
        # Continue the ridge to the shared wall. The outer face alone returns.
        n = self.number
        sign = 1 if n in ("3461", "3493") else -1
        w = self.width * 0.5
        cut = {"3461": 9.039, "3466": 9.086, "3493": 7.858, "3497": 7.96}[n]
        main = self.shape.intersection(sh.box(-4, -1, 4, cut))
        out = self.shape.difference(main)
        wall = {"3461": RUF, "3466": IVORY, "3493": (172, 156, 135), "3497": PALE}[n]
        eave = {"3461": 6.168, "3466": 5.886, "3493": 5.977, "3497": 5.749}[n]
        prism(self, main, -1.841, 1.056, BRICK, "brick", roof=None)
        prism(self, main, 1.049, eave, wall, "paint", roof=None)
        a, b, c, d = [
            (x, y, eave)
            for x, y in (
                (-w - 0.103, -0.157),
                (w + 0.103, -0.157),
                (w + 0.142, cut + 0.059),
                (-w - 0.112, cut + 0.059),
            )
        ]
        p = (-w - 0.056 if sign > 0 else 0.319, self.peak, self.high)
        q = (-0.376 if sign > 0 else w + 0.081, self.peak, self.high)
        for pts in ((a, b, q, p), (b, c, q), (c, d, p, q), (a, p, d)):
            self.poly(pts, CAP, "tile")
        beam(self, p, q, 0.091, CAP, 6)
        self.box(0, -0.117, eave - 0.127, w * 2 + 0.187, 0.169, 0.137, IRON, "paint")
        self.box(
            sign * (w - 0.106),
            -0.138,
            -0.352,
            0.086,
            0.091,
            eave + 0.324,
            IRON,
            "paint",
        )
        higher = 3.376 if n.startswith("349") else 2.738
        prism(self, out, -1.698, higher, BRICK, "brick", roof=FELT)

        self.angles.append((np.pi, 0, cut))
        for x in (-1.487, 1.369):
            opening(self, x, 0.094, 3.619, 1.492, 1.206, 2, 1, FRAME)
        self.angles.pop()
        x = 1.694 * sign
        self.bay(
            -1.061 * sign,
            3.062,
            0.736,
            eave - 0.308,
            0.263 if sign > 0 else 0.134,
            wall,
        )
        opening(self, x, 0.058, 4.077, 0.973, 1.215, 1, 1, WHITE)
        if self.style == "navan":
            self.box(x, -0.411, -0.428, 2.041, 0.875, 3.508, wall, "paint")
            self.door(x - 0.311, 1.017, 2.791, WHITE, 0.912, z=0.683)
            opening(self, x - 0.311, 1.044, 1.738, 0.755, 0.967, 2, 1, FRAME)
            opening(self, x + 0.539, 0.921, 1.369, 0.815, 1.259, 1, 1, FRAME)
            self.box(x, -0.538, 2.986, 2.272, 1.163, 0.124, CAP, "tile")
            for j in range(4):
                self.box(
                    x - 0.147,
                    -1.107 - 0.294 * j,
                    -0.617,
                    1.994,
                    0.319,
                    1.312 - j * 0.162,
                    BRICK,
                    "brick",
                )
                self.box(
                    x - 0.147,
                    -1.134 - 0.294 * j,
                    0.677 - j * 0.162,
                    2.001,
                    0.361,
                    0.042,
                    STONE,
                    "stone",
                )
            self.yard(-2.834, 2.809, -4.189, -0.769)
            self.run(0)
            for xx in (-0.837, 0.791):
                opening(self, xx, 0.037, 4.379, 0.756, 0.812, 1, 1, FRAME)
            self.angles.pop()
        else:
            self.door(x, 1.026, 2.438, IVORY)
            if self.style == "partner":
                for a, b in pairwise(np.linspace(0, np.pi, 15)):
                    self.poly(
                        [
                            (x + r * np.cos(t), -0.218, 2.176 + r * np.sin(t))
                            for t, r in ((a, 0.61), (a, 0.726), (b, 0.726), (b, 0.61))
                        ],
                        IRON,
                        "paint",
                    )
                for dx in (-0.67, 0.67):
                    self.box(x + dx, -0.184, -0.318, 0.104, 0.068, 2.506, IRON, "paint")
                for m in np.arange(-2.73, -1.016, 0.167):
                    self.box(m, -2.309, -0.419, 0.161, 0.061, 1.931, WOOD, "paint")
            else:
                self.box(x, -0.281, 2.573, 1.518, 0.674, 0.109, CAP, "tile")
                self.box(
                    -1.015 * sign, -2.843, -0.37, 3.568, 0.167, 1.129, BRICK, "brick"
                )
                self.yard(x - 0.639, x + 0.681, -2.997, -0.04)

    def wyndcroft(self):
        main = self.shape.intersection(sh.box(-3, -1, 6, 10.679))
        wing = self.shape.difference(main)
        prism(self, main, -1.671, 5.987, BRICK, "brick", roof=None)
        self.hip(-2.749, -0.146, 5.394, 10.732, 5.959, 8.754, 1, CAP)
        prism(self, wing, -1.675, 7.521, BRICK, "brick", 0, 1.592, 0.711, CAP)
        self.bay(0.016, 3.453, 0.69, 5.941, 0.188, BRICK)
        self.run(2)
        self.door(0, 1.147, 2.352, PALE, z=0.109)
        opening(self, 0, 0.079, 3.544, 1.079, 1.376, 2, 1, FRAME)
        self.angles.pop()
        self.run(3)
        for x in (-2.871, 2.837):
            opening(self, x, 0.063, 3.718, 1.076, 1.417, 1, 2, IVORY)
            opening(self, x, 0.063, 1.121, 1.009, 1.153, 1, 1, IVORY)
        self.angles.pop()
        self.box(-2.324, 4.926, 5.752, 0.787, 0.678, 2.781, BRICK, "brick")

    def generate(self):
        if self.style == "wynd":
            self.wyndcroft()
        elif self.style == "bend":
            prism(self, self.shape, -1.645, 3.697, BRICK, "brick", roof=None)
            self.hip(-5.231, -0.169, 5.248, 8.253, 3.635, self.high, 0, CAP)
            for x in (-3.144, 2.649):
                opening(self, x, 0.057, 1.13, 2.091, 1.316, 3, 1, WHITE)
            self.door(-0.165, 1.091, 2.366, IVORY)
            self.box(-0.165, -0.414, 2.497, 1.95, 0.977, 0.126, CAP, "tile")
            self.run(1)
            opening(self, 0.329, 0.06, 0.976, 1.775, 1.361, 2, 1, IVORY)
            self.angles.pop()
        elif self.style == "back":
            prism(
                self,
                self.shape.intersection(sh.box(-3, -1, 0.321, 7)),
                -1.611,
                2.127,
                WOOD,
                "paint",
                roof=FELT,
            )
            prism(
                self,
                self.shape.intersection(sh.box(0.321, -1, 3, 4.142)),
                -1.613,
                2.416,
                PALE,
                "paint",
                roof=FELT,
            )
            self.yard(0.316, 2.759, 4.124, 6.29)
            self.door(-1.234, 1.461, 1.976, WOOD, double=True)
            self.door(1.53, 1.049, 2.127, DARKGREY)
        else:
            self.semi()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
