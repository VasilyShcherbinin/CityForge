"""Millbank Street yard replacing a superseded footprint, blocked by a palisade gate."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_stmary import BLACK, DARK, IVORY
from city_stmary import Plot as Terrace

REGISTER = json.loads(Path("studies/city-pass/millbank_yard.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: r
        for r in v["extension"] + v["buildings"]
        if r["id"] in ("way/289405947", "way/289406013")
    }


class Plot(Terrace):
    def surfacing(self, x1, x2, y1, y2, col):
        for x, t in pairwise(np.linspace(x1, x2, round(x2 - x1) + 1)):
            for y, s in pairwise(np.linspace(y1, y2, round(y2 - y1) + 1)):
                self.poly(
                    [
                        (i, j, self.surface(i, j) + 0.049)
                        for i, j in ((x, y), (t, y), (t, s), (x, s))
                    ],
                    col,
                    "stone",
                )

    def fence(self, x1, x2, y1, y2, gate=False):
        steel = (128, 132, 131)
        for t in np.linspace(0.0, 1.0, round((x2 - x1) / 0.154) + 1):
            x = x1 + t * (x2 - x1)
            y = y1 + t * (y2 - y1)
            b = self.surface(x, y)
            self.box(x, y, b + 0.014, 0.048, 0.058, 1.935, steel, "paint")
        for t in np.linspace(0, 1, round((x2 - x1) / 3.16) + 1):
            x = x1 + t * (x2 - x1)
            y = y1 + t * (y2 - y1)
            self.box(
                x,
                y,
                self.surface(x, y) - 0.136,
                0.096,
                0.107,
                2.152,
                DARK if gate else steel,
                "paint",
            )
        for h in (0.344, 1.533):
            for i in (-0.038, 0.038):
                a, b = self.surface(x1, y1) + h, self.surface(x2, y2) + h
                self.poly(
                    [
                        (x1, y1 + i, a),
                        (x2, y2 + i, b),
                        (x2, y2 + i, b + 0.086),
                        (x1, y1 + i, a + 0.086),
                    ],
                    steel,
                    "paint",
                )

    def generate(self):
        self.surfacing(7.114, 19.132, 0.461, 24.762, (96, 92, 86))
        self.surfacing(19.132, 32.105, 1.474, 24.762, (149, 145, 135))
        self.surfacing(21.66, 32.105, 24.762, 30.484, (142, 137, 127))
        self.fence(6.019, 16.964, 0.361, 0.464)
        self.fence(16.964, 19.538, 0.464, 1.542)
        self.fence(19.538, 30.711, 1.542, 1.542, True)
        self.fence(30.711, 32.366, 1.542, 0.431)
        self.box(15.603, 0.364, 0.259, 1.066, 0.045, 0.882, IVORY, "paint")
        self.box(15.603, 0.334, 0.318, 1.012, 0.028, 0.231, BLACK, "paint")


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[s["alignment"]], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
