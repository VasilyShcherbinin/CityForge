"""Enfield Grove. Brick semis with gabled bays and nearby sheds."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import REPORT, WHITE
from city_inkerman import Plot
from city_manor import shrub
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/enfield.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BRICK = (141, 83, 57)
DARK = (62, 56, 51)
PALE = (214, 207, 187)
TILE = (96, 78, 63)
DASH = (169, 143, 110)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Grove(Terrace):
    def draw(self):
        n, t, b = int(self.number), self.side, self.box
        if not n:
            h = self.actual
            prism(
                self, self.shape, -1.326, h, (154, 124, 98), "brick", roof=(74, 71, 66)
            )
            w = min(self.width - 0.187, 4.68)
            b(0, -0.093, h - 0.157, self.width + 0.148, 0.254, 0.151, DARK)
            for j in range(10):
                b(
                    0,
                    -0.061,
                    h - 0.35 - (j + 1) * 0.179,
                    w,
                    0.131,
                    0.164,
                    (164, 157, 135),
                    "paint",
                )
            return
        self.wall = (130, 64, 49) if n < 3 else (156, 78, 57)
        self.panel = self.wall
        self.tile = (78, 71, 67)
        self.cut = min(self.cut, 8.712)
        self.envelope()
        z = self.base
        x = 0.164 * t
        dx = 3.107 * t
        self.bay(x, 2.747, self.eave, self.wall)
        Plot.gable(self, x, 2.952, self.eave - 0.047, 1.264, 0.731, WHITE)
        b(x, -0.573, self.eave - 0.149, 2.878, 0.36, 0.183, WHITE)
        b(1.187 * t, 0.263, z + 2.807, 6.114, 0.312, 0.144, (161, 120, 92), "brick")
        self.entry(dx, 0.246, 1.137, z, False)
        b(dx, 0.063, z + 2.141, 1.478, 0.162, 0.268, WHITE)
        b(dx, 0.027, z + 1.932, 0.926, 0.108, 0.172, (83, 86, 77), "glass")
        self.pole(1.784 * t, -0.037, 0.065, z - 0.325, self.eave, DARK)
        self.angles.append((math.pi * t / 2, t * 4.639, 0.406))
        opening(self, 1.13 * t, 0.092, z + 4.212, 0.748, 0.845, 1, 1, WHITE)
        opening(self, 6.961 * t, 0.143, z + 1.053, 0.686, 1.186, 1, 1, WHITE)
        b(4.173 * t, -0.077, z + 2.784, 8.236, 0.168, 0.154, (161, 120, 92), "brick")
        self.angles.pop()
        if t < 0:
            b(-1.456, 4.011, self.high - 0.564, 0.649, 0.865, 1.468, BRICK, "brick")
            for j in range(2):
                self.pole(
                    -1.453,
                    3.825 + j * 0.384,
                    0.094,
                    self.high + 0.891,
                    self.high + 1.176,
                    DARK,
                )
        y = -3.164
        floor = self.surface(x, y) - 0.452
        b(x, y, floor, 3.231, 0.179, 0.829, (155, 133, 107), "brick")
        b(x, y, floor + 0.824, 3.246, 0.202, 0.101, (155, 133, 107), "brick")
        for i in range(-7, 8):
            b(x + i * 0.214, y, floor + 0.822, 0.063, 0.167, 0.157, (155, 133, 107))
        b(x, y, floor + 0.934, 3.276, 0.236, 0.062, (181, 161, 144))
        if n == 1:
            b(-1.837, -0.363, z - 0.181, 0.467, 0.563, 1.013, (62, 89, 54))
            b(-1.837, -0.363, z + 0.821, 0.507, 0.588, 0.094, (62, 89, 54))
        elif n == 2:
            for px in (0.906, 1.596, 2.263):
                shrub(self, px, 2.392, self.surface(px, -2.392) - 0.263, 0.821, 1.758)


def build(m, key):
    s = REGISTER[key]
    r = rows()[key]
    house = Grove(r, dict(s, wall="brick", door="white"))
    house.actual = r["height"]
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
