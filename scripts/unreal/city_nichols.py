"""Nichols Road. Independent entrances on each side of the street.
The register distinguishes the five named sales and identified neighbours
from the unconfirmed continuation towards Argyle Road.
"""

import json
from functools import cache
from pathlib import Path

from city_bryanston import CLAY, DARK, HEATH, IVORY, REPORT, SLATE, TILES, WHITE
from city_inkerman import Plot
from city_waverley import Terrace

REGISTER = json.loads(Path("studies/city-pass/nichols.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def rows():
    v = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


class Nichols(Terrace):
    def draw(self):
        n, z, t, w = self.number, self.base, self.side, self.width
        b = self.box
        if n == "7":
            self.wall = (170, 133, 91)
        if n in ("16", "1", "14", "11"):
            self.tile = TILES
        if n == "8":
            self.frame = DARK
        self.envelope()
        x = -t * (w / 2 - 1.56)
        dx = t * (w / 2 - 0.778)
        if n == "7":
            for level in (0.783, 3.284):
                self.light(x, 0.059, z + level, 1.498, 1.359)
        else:
            self.single = True
            self.bay(x, 2.297, z + 2.384)
            self.light(
                x,
                0.081,
                z + 3.229,
                1.482 if n == "1" else 1.159,
                1.388,
                2 if n == "1" else 1,
            )
            b(
                x,
                -0.089,
                z + 4.618,
                1.551,
                0.202,
                0.113,
                (170, 148, 121) if n == "1" else IVORY,
            )
            if n == "10":
                b(x, -0.457, z + 2.346, 2.574, 0.745, 0.111, SLATE)
        cream = (207, 176, 122)
        if n == "1":
            b(0, -0.054, z + 2.871, w, 0.147, 0.226, cream, "brick")
            for j in range(9):
                b(
                    j * 0.57 - w / 2 + 0.16,
                    -0.141,
                    z + 2.923,
                    0.264,
                    0.037,
                    0.117,
                    CLAY,
                    "brick",
                )
        self.entry(dx, 0, 1.057, z, False)
        self.poly(
            [
                (dx, -0.216, z + 2.007),
                (dx + 0.55, -0.216, z + 1.995),
                (dx + 0.48, -0.216, z + 2.277),
                (dx, -0.216, z + 2.525),
            ],
            DARK,
            "paint",
        )
        self.poly(
            [
                (dx, -0.216, z + 2.007),
                (dx, -0.216, z + 2.525),
                (dx - 0.48, -0.216, z + 2.277),
                (dx - 0.55, -0.216, z + 1.995),
            ],
            DARK,
            "paint",
        )
        self.arch_head(dx, z + 2, cream if n in ("1", "10") else WHITE)
        if n in ("11", "9", "16", "10", "18", "14", "1"):
            b(
                -w / 2 + 0.106,
                -0.164,
                z - 0.354,
                0.077,
                0.091,
                self.eave - z + 0.321,
                DARK,
            )
        if n in ("11", "16", "20", "12", "6", "3", "15"):
            Plot.chimney(self, -w / 2 + 0.32)
        for j in range(5):
            y = -0.24 - j * 0.487
            b(
                0,
                y,
                self.surface(0, y) - 0.232,
                w - 0.045,
                0.488,
                0.271,
                (148, 137, 123),
                "stone",
            )
        depth = -2.371
        bottom = self.surface(x, depth)
        col = (170, 161, 147) if n in ("10", "8") else HEATH
        b(x, depth, bottom - 0.39, 3.076, 0.213, 1.266, col, "brick")
        b(x, depth, bottom + 0.851, 3.176, 0.273, 0.082, col)
        if n in ("10", "8"):
            for j in range(9):
                b(
                    x + (j - 4) * 0.336,
                    depth - 0.128,
                    bottom + 0.522,
                    0.189,
                    0.022,
                    0.178,
                    SLATE,
                )
        for side in (-1, 1):
            xx = x + 1.441 * side
            b(xx, depth, bottom - 0.321, 0.296, 0.294, 1.306, col, "brick")
            b(xx, depth, bottom + 0.971, 0.328, 0.331, 0.081, IVORY)
        if n in ("14", "10", "11", "1", "end"):
            xx = x - t * 0.771
            y = -1.445
            level = self.surface(xx, y)
            b(xx, y, level, 0.556, 0.511, 0.892, (52, 75, 65))
            b(xx, y, level + 0.879, 0.594, 0.562, 0.081, (53, 105, 71))
        if n == "18":
            xx = x + 0.678
            level = self.surface(xx, -2.935)
            b(xx, -2.935, level - 0.286, 0.083, 0.076, 3.417, DARK)
            b(xx, -2.984, level + 2.814, 0.481, 0.056, 0.288, WHITE)
            b(xx - 0.126, -3.016, level + 2.924, 0.146, 0.016, 0.132, (32, 71, 131))
            for j in range(3):
                b(xx, -3.016, level + 2.845 + j * 0.037, 0.328, 0.017, 0.019, DARK)


def build(m, key):
    s = REGISTER[key]
    house = Nichols(rows()[key], dict(s, wall="cream") if s["wall"] == "sand" else s)
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
