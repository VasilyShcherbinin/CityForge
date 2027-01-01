"""Cossack Green. Individually coloured three-storey flat-roofed terraces."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import DARK, REPORT, WHITE
from city_manor import shrub
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/cossack.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
COLOURS = {
    "mint": (160, 201, 179),
    "peach": (220, 158, 112),
    "blue": (160, 181, 211),
    "cream": (221, 212, 187),
    "grey": (201, 196, 183),
    "yellow": (221, 214, 166),
    "white": (224, 221, 209),
}
WOOD = (81, 48, 38)
BRICK = (144, 73, 48)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Green(Terrace):
    def draw(self):
        n, t, b, w = int(self.number), self.side, self.box, self.width
        top = (13.288 if n % 2 else 13.142) - self.z
        z = self.surface(0, -0.624) + 0.112
        wall = COLOURS[REGISTER[self.key]["shade"]]
        if n == 24:
            wall = (225, 205, 162)
        prism(self, self.shape, -1.037, top, wall, "paint", roof=DARK)
        b(0, -0.019, top - 0.052, w + 0.009, 0.197, 0.093, DARK)
        b(0, -0.019, top - 0.115, w + 0.011, 0.139, 0.103, wall)
        x = t * (w / 2 - 0.731)
        low = -t * 0.781
        opening(self, low, 0.047, z + 0.828, 1.926, 1.254, 3, 1, WHITE)
        opening(self, 0, 0.058, z + 3.304, 2.387, 1.441, 3, 1, WHITE)
        for j in (-1, 1):
            opening(
                self,
                j * 1.107,
                0.052,
                top - 1.934,
                1.007,
                1.085,
                2 if n not in (10, 14) else 1,
                1,
                WHITE,
            )
            if n in (10, 12, 6, 8, 26):
                b(j * 1.107, -0.184, top - 1.145, 1.04, 0.051, 0.052, WHITE)
        b(0, -0.178, z + 4.469, 2.409, 0.047, 0.048, WHITE)
        if n in (6, 8, 10, 12, 14):
            b(
                0,
                -0.027,
                top - 2.773,
                w,
                0.062,
                0.233,
                (141, 184, 159) if n == 12 else wall,
            )
        if n in (6, 8):
            b(x, -0.589, z - 0.186, 1.477, 1.186, 1.054, wall)
            b(x, -0.539, z + 0.796, 1.462, 1.094, 1.316, (69, 86, 92), "glass")
            for s in (-1, 1):
                b(x + s * 0.684, -1.126, z, 0.091, 0.109, 2.173, WOOD)
            self.frame = self.door = WOOD
        if n in (24, 30):
            self.door = DARK
        depth = 1.114 if n in (6, 8) else 0.012
        self.entry(x, -depth, 1.047, z, False)
        if n == 12:
            b(x, -0.232, z + 0.248, 0.754, 0.058, 1.719, (55, 71, 68), "glass")
            for j in range(5):
                b(x, -0.273, z + 0.263 + j * 0.414, 0.754, 0.035, 0.026, WHITE)
            for j in (-1, 1):
                b(x + j * 0.125, -0.276, z + 0.249, 0.024, 0.034, 1.723, WHITE)
        b(
            x,
            -0.666,
            z + 2.112,
            1.452,
            1.438,
            0.104,
            WOOD if n in (6, 8, 10) else (159, 154, 136),
        )
        b(t * (w / 2 - 0.043), -0.604, z, 0.068, 1.208, 2.182, wall)
        b(0, 0, z - 0.336, w, 0.104, 0.433, BRICK, "brick")
        for j in range(5):
            y = -0.278 - j * 0.488
            b(
                x,
                y,
                self.surface(x, y) - 0.317,
                1.429,
                0.491,
                0.369,
                (145, 136, 120),
                "stone",
            )
        bed = -t * 0.776
        z0 = self.surface(bed, -2.161)
        b(
            bed,
            -2.099,
            z0 - 0.204,
            3.032,
            0.155,
            0.464,
            BRICK if n not in (26, 32) else wall,
            "brick" if n != 32 else "paint",
        )
        for i in (-1, 1):
            b(bed + i * 1.446, -1.116, z0 - 0.238, 0.126, 1.987, 0.493, BRICK, "brick")
        if n in (8, 10, 12):
            for j in range(4):
                shrub(
                    self,
                    bed - 1.011 + j * 0.689,
                    1.545,
                    z0 + 0.158,
                    0.531,
                    (1.061 if n == 8 else 0.814 if n == 12 else 0.632)
                    + 0.087 * (j % 2),
                )
        if n == 6:
            xx = w / 2 - 0.095
            self.pole(xx, -2.431, 0.065, z0 - 0.25, z0 + 5.53, DARK)
            b(xx, -2.594, z0 + 5.507, 0.198, 0.586, 0.078, DARK)
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        for h in (z + 0.821, z + 3.358, z + 5.88):
            opening(self, 0.881, 0.085, h, 1.493, 1.126, 2, 1, WHITE)
        self.entry(-1.214, -0.081, 1.136, z, False)
        self.angles.pop()


def build(m, key):
    s = REGISTER[key]
    home = Green(
        rows()[key],
        dict(
            s,
            wall="white",
            door="brown" if s["number"] in ("6", "8", "10") else "white",
        ),
    )
    home.key = key
    home.draw()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
