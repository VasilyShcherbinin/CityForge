"""Argyle Road. Odd-numbered terrace south of the carriageway."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import REPORT, WHITE
from city_manor import shrub
from city_waverley import Terrace

REGISTER = json.loads(Path("studies/city-pass/argyle.json").read_bytes())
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


class Argyle(Terrace):
    def draw(self):
        n, t, b = int(self.number), self.side, self.box
        self.envelope()
        z = self.base
        w = self.width
        self.door = {
            7: (49, 67, 60),
            9: (31, 43, 67),
            13: WHITE,
            15: (161, 105, 52),
            17: (68, 32, 59),
        }.get(n, (56, 57, 53))
        if n in (5, 21):
            for x in (-w * 0.251, w * 0.251):
                self.light(x, 0.091, z + 0.817, 1.809, 1.361, 3)
                self.light(x, 0.081, z + 3.546, 1.158, 1.391, 1)
            self.entry(0, 0.011, 1.076, z, False)
            self.arch_head(0, z + 1.938, WHITE)
            return
        door = t * (w / 2 - 0.767)
        x = -t * 0.815
        if n == 11:
            for h in (z + 0.772, z + 3.439):
                self.light(x, 0.107, h, 2.175, 1.391, 3)
            b(x, -0.132, z + 2.144, 2.452, 0.194, 0.131, WHITE)
        else:
            self.single = True
            self.bay(x, 2.286, z + 2.531, (55, 51, 53) if n == 17 else WHITE)
            self.light(x, 0.089, z + 3.542, 1.118, 1.491, 1)
        self.entry(door, 0.04, 1.078, z, False)
        self.poly(
            [(door, -0.222, z + 1.931)]
            + [
                (
                    door + 0.551 * math.cos(a * 0.15708),
                    -0.221,
                    z + 1.932 + 0.566 * math.sin(a * 0.15708),
                )
                for a in range(21)
            ],
            (42, 40, 39),
            "glass",
        )
        self.arch_head(door, z + 1.943, WHITE)
        for i in (-1, 1):
            b(door + i * 0.579, -0.171, z + 1.862, 0.227, 0.246, 0.096, WHITE)
        y = -2.814
        floor = self.surface(door, y)
        b(
            door,
            -1.423,
            floor - 0.293,
            1.136,
            2.764,
            0.341,
            (158, 80, 56) if n == 17 else (131, 119, 101),
            "stone",
        )
        if n == 9:
            for j in range(6):
                px = -2.039 + 0.507 * j
                shrub(self, px, 2.488, self.surface(px, -2.488) - 0.259, 0.582, 1.504)
            b(-2.259, y - 0.324, floor - 0.32, 0.058, 0.054, 2.792, DARK)
            b(-2.259, y - 0.335, floor + 2.288, 0.259, 0.092, 0.227, (214, 206, 198))
        elif n in (7, 19):
            for i in range(17):
                px = -t * (i * 0.182 - 0.734)
                b(px, y, floor - 0.249, 0.114, 0.083, 1.188, DARK)
            b(-t * 0.741, y + 0.047, floor + 0.665, 3.063, 0.093, 0.071, DARK)
        else:
            b(-t * 0.717, y, floor - 0.432, w - 1.459, 0.179, 1.12, BRICK, "brick")
            for px in (-t * (w / 2 - 0.165), t * (w / 2 - 1.47)):
                b(px, y, floor - 0.376, 0.292, 0.321, 1.187, BRICK, "brick")
        if t > 0:
            b(w / 2, -1.429, floor - 0.348, 0.132, 2.814, 1.069, BRICK, "brick")
        if n in (11, 15, 17):
            for j in range(2 if n == 17 else 1):
                px = -t * (1.951 - j * 0.534)
                h = self.surface(px, -1.271)
                b(px, -1.271, h, 0.482, 0.542, 0.887, (66, 83, 46))
                b(
                    px,
                    -1.271,
                    h + 0.849,
                    0.512,
                    0.609,
                    0.094,
                    (53, 72, 42) if not j else (59, 95, 117),
                )


def build(m, key):
    s = REGISTER[key]
    n = int(s["number"])
    house = Argyle(
        rows()[key],
        dict(
            s,
            wall="white" if n in (9, 13) else "cream" if n == 19 else "brick",
            door="white",
        ),
    )
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
