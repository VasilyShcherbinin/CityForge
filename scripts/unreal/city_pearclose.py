"""Peartree Close. Side-entry flats in pairs under common hips."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import REPORT, WHITE
from city_manor import shrub
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/pearclose.json").read_bytes())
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


class Close(Terrace):
    def draw(self):
        n, t, b = int(self.number), self.side, self.box
        if n == 0:
            self.envelope()
            for h in (0.876, 3.613):
                self.light(-1.93, 0.073, h, 1.648, 1.304, 3)
                self.light(1.88, 0.073, h, 1.661, 1.287, 3)
            self.entry(0, 0, 1.043, self.base, False)
            return
        top = {
            2: 28.212,
            4: 28.212,
            6: 26.902,
            8: 26.902,
            10: 25.842,
            12: 25.842,
            15: 26.156,
            17: 26.156,
        }[n] - self.z
        eave = top - 2.209
        w = self.width
        z = self.surface(0, -0.441) + 0.159
        col = {
            2: (238, 220, 162),
            6: (230, 209, 165),
            8: (195, 196, 185),
            12: (222, 214, 196),
        }.get(n, (225, 215, 199))
        prism(self, self.shape, -1.551, eave, col, "paint", roof=TILE)
        tint = (63, 56, 50) if n in (6, 8) else (100, 78, 62)
        outer = t * (w / 2 + 0.211)
        party = -t * (w / 2 + 0.057)
        a = (outer, -0.214, eave)
        c = (outer, 8.881, eave)
        d = (party, 8.881, eave)
        e = (party, -0.214, eave)
        p = (outer - t * 4.543, 4.334, top)
        q = (party, 4.334, top)
        for f in ([a, c, p], [c, d, q, p], [e, a, p, q]):
            self.poly(f if t > 0 else f[::-1], tint, "tile")
        b(0, -0.166, eave - 0.134, w + 0.214, 0.172, 0.174, WHITE)
        b(0, -0.201, eave - 0.032, w + 0.234, 0.118, 0.097, DARK)
        b(0, -0.015, z - 1.184, w, 0.067, 1.314, BRICK, "brick")
        for h in (z + 0.821, eave - 1.601):
            opening(self, t * 1.947, 0.076, h, 1.046, 1.261, 2, 1, WHITE)
            opening(
                self, -t * 1.447, 0.076, h, 2.258, 1.322, 3, 2 if n == 10 else 1, WHITE
            )
        if t < 0:
            self.pole(w / 2 - 0.077, -0.12, 0.052, z - 0.418, eave, DARK)
        # Side entrances and stepped stair cheeks on the outer flanks only.
        self.angles.append((math.pi * t / 2, t * w * 0.5, 4.336))
        b(0, -0.059, z - 1.264, 8.655, 0.181, 1.38, BRICK, "brick")
        b(0, -0.13, eave - 0.107, 8.827, 0.194, 0.096, DARK)
        self.entry(-0.122 * t, -0.168, 1.023, z, False)
        b(t * 1.131, -0.086, z + 2.604, 1.028, 0.176, 1.982, WHITE)
        opening(self, t * 1.131, 0.194, z + 3.532, 0.69, 0.914, 2, 1, WHITE)
        for j in range(15):
            y = (4.023 - j * 0.171) * t
            h = (j + 1) * 0.174
            b(y, -0.792, z - 1.153, 0.172, 1.274, h + 1.154, PALE, "paint")
            b(y, -1.383, z + h - 0.154, 0.173, 0.134, 1.121, col, "paint")
        b(1.125 * t, -0.785, z + 2.439, 1.101, 1.314, 0.171, PALE)
        for h in (z + 0.956, eave - 1.53):
            opening(self, -1.218 * t, 0.166, h, 0.983, 1.066, 2, 1, WHITE)
        self.angles.pop()
        self.angles.append((math.pi, 0, 8.713))
        for h in (z + 0.833, eave - 1.677):
            for x in (-1.751, 1.751):
                opening(self, x, 0.138, h, 1.575, 1.245, 2, 1, WHITE)
        self.angles.pop()
        if n in (2, 6, 12):
            for x, y, r in (
                (-0.74, -1.71, 0.797),
                (1.863, -3.516, 0.537),
                (-2.164, -4.982, 0.633),
            ):
                shrub(self, x * t, -y, self.surface(x * t, y) - 0.162, r, r * 1.675)
        if n == 4:
            y = -4.511
            b(0, y, self.surface(0, y) - 0.549, 5.969, 0.201, 0.852, BRICK, "brick")
            for i in range(-1, 2):
                x = 2.954 * i
                b(x, y, self.surface(x, y) - 0.46, 0.314, 0.322, 1.626, BRICK, "brick")
            for j in range(-15, 16):
                x = j * 0.178
                b(x, y, self.surface(x, y) + 0.236, 0.032, 0.048, 0.645, DARK)
            b(0, y, self.surface(0, y) + 0.805, 5.974, 0.064, 0.04, DARK)
        if n == 12:
            self.lathe(
                3.125,
                -0.237,
                [(0.217, z + 2.367), (0.295, z + 2.564), (0.032, z + 2.681)],
                DARK,
                10,
            )


def build(m, key):
    s = REGISTER[key]
    house = Close(rows()[key], dict(s, wall="brick", door="white"))
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
