"""Courtyard behind Seafarers Court and the diagonal bays behind Oxford Street."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/oxfordmews.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
TEAK = (84, 52, 44)
BROWN = (60, 46, 40)
PITCH = (72, 65, 59)
GLASS = (103, 125, 132)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class OxfordCourt(Row):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        self.outline = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T

    def face(self, i):
        a, b = self.outline[i : i + 2]
        dx, dy = b - a
        self.angles.append((math.atan2(dy, dx), *a))
        return math.hypot(dx, dy)

    def garage(self):
        w = self.w
        h = self.h
        dark = (57, 55, 51)
        finish = {
            "1981": (160, 164, 160),
            "1987": (141, 149, 143),
            "2031": (198, 199, 188),
            "2045": (178, 179, 170),
            "2073": (187, 188, 177),
        }[self.n]
        prism(self, self.plan, -0.835, h, STOCK, "brick", roof=(96, 93, 89))
        for i in range(4):
            width = self.face(i)
            self.box(width * 0.5, -0.009, h - 0.219, width, 0.093, 0.194, SLATE)
            self.box(width * 0.5, -0.019, h - 0.067, width + 0.048, 0.128, 0.078, dark)
            self.angles.pop()
        door = w - 0.438
        z = 0.066
        self.panel(w * 0.5, 0.029, -0.153, door + 0.131, 2.475, dark)
        self.panel(w * 0.5, 0.048, z, door, 2.132, finish)
        for j in range(19):
            self.panel(
                w * 0.5, 0.064, z + j * 0.11, door - 0.072, 0.014, (102, 102, 99)
            )
        for x in (0.166, w - 0.166):
            self.box(x, -0.043, -0.425, 0.094, 0.126, 2.737, PALE)
        self.box(
            w * 0.5,
            -0.085,
            -0.523,
            door + 0.131,
            0.261,
            0.593,
            (123, 117, 106),
            "stone",
        )
        self.box(w * 0.5, -0.078, 2.299, w + 0.044, 0.216, 0.137, PALE, "stone")
        self.box(w * 0.5, -0.082, 0.919, 0.102, 0.062, 0.164, dark)
        self.box(w * 0.5, -0.119, 0.937, 0.209, 0.061, 0.044, SLATE)
        self.box(w * 0.5, -0.058, 0.068, door, 0.048, 0.066, INK)

    def seafarers(self, spec):
        red = (154, 84, 59)
        main = sh.Polygon(spec["extension"]["main_local"])
        stores = sh.box(-3.463, -3.919, 3.245, 6.576) - main
        yard = sh.box(3.245, -3.919, 12.549, 7) - main
        prism(self, main, -1.051, self.h, red, "brick", roof=SLATE)
        self.box(1.606, 12.241, 19.486, 1.262, 1.917, 1.114, NIGHT)
        self.box(1.606, 12.241, 20.558, 1.389, 2.053, 0.099, SLATE)
        self.angles.append((math.atan2(0.42, 17.504), -3.62, 6.366))
        self.box(8.754, -0.047, 19.329, 17.589, 0.208, 0.199, INK)
        for j in range(6):
            z = 0.781 + j * 3.141
            for x in (1.391, 4.333, 7.265, 10.215, 13.147, 16.106):
                self.panel(x, 0.029, z - 0.069, 1.89, 2.242, TEAK)
                self.light(x, z, 1.751, 2.066, 0.058, INK, 2)
        self.angles.pop()
        self.angles.append((math.pi * 0.5, 13.884, 6.786))
        for x in (0.984, 2.569):
            for j in range(6):
                self.light(x, 0.881 + 3.12 * j, 1.258, 1.84, 0.062, INK, 2)
        self.angles.pop()

        # The narrow joint has low returns. Do not cover the whole court.
        roof = stores.intersection(sh.box(-4, -4, 3.255, 5.878))
        prism(self, roof, -0.951, 3.123, red, "brick", roof=CHAR)
        prism(self, stores - roof, -0.953, 1.184, red, "brick", roof=SLATE)
        self.box(-0.109, 0.979, 2.941, 6.893, 10.021, 0.17, INK)
        self.angles.append((math.pi * 0.5, 3.245, 0.0))
        self.box(0.979, -0.133, 2.905, 10.022, 0.318, 0.162, NIGHT)
        self.box(-3.569, -0.102, -0.418, 0.081, 0.152, 3.398, INK)
        for x, w, label, sign in (
            (-1.497, 1.592, "BIN", -0.334),
            (3.395, 1.136, "BIKE", 2.521),
        ):
            self.panel(x, 0.021, 0.268, w + 0.165, 2.206, INK)
            self.panel(x, 0.053, 0.297, w, 2.113, (70, 72, 73))
            self.panel(x, 0.074, 0.409, w - 0.158, 1.873, (79, 79, 82))
            if x < 2:
                self.panel(x, 0.092, 2.083, w, 0.314, CHAR)
                for t in range(7):
                    self.panel(
                        x + (t - 3) * 0.212, 0.113, 0.312, 0.192, 1.767, (112, 114, 111)
                    )
            else:
                self.box(x, -0.104, 1.276, w - 0.091, 0.078, 0.062, SLATE)
                for z in (0.481, 2.209):
                    self.box(x + 0.531, -0.095, z, 0.055, 0.066, 0.161, BROWN)
            self.box(sign, -0.039, 1.593, 0.382, 0.095, 0.399, WHITE)
            logo(self, label, sign, 0.106, 1.839, 0.272, 0.091, NIGHT, None)
            logo(self, "STORE", sign, 0.106, 1.716, 0.325, 0.077, NIGHT, None)
            self.box(sign, -0.113, 1.964, 0.378, 0.041, 0.029, INK)
        self.angles.pop()
        prism(self, yard, -0.661, 0.263, (136, 132, 122), "stone", roof=(146, 142, 132))
        for j in range(14):
            for t in range(16):
                x, y = 3.573 + j * 0.658, -3.583 + t * 0.658
                self.box(
                    x,
                    y,
                    0.249,
                    0.647,
                    0.647,
                    0.029,
                    (184 + (t * 7 + j * 3) % 8, 182, 173),
                    "stone",
                )
        self.lathe(3.586, 0.781, [(0.593, 0.282), (0.522, 0.313)], BROWN, 15)
        for j in range(13):
            a = math.tau * j / 13
            x, y = 3.634 + 0.189 * math.cos(a), 0.779 + 0.326 * math.sin(a)
            self.lathe(
                x,
                y,
                [(0.053, 0.288), (0.116, 0.438), (0.02, 0.654 + (j % 4) * 0.047)],
                (83 + 5 * (j % 3), 101 + j % 7, 48),
                5,
            )


def build(m, key):
    site = OxfordCourt(rows()[key], REGISTER[key])
    if site.n == "1785":
        site.seafarers(REGISTER[key])
    else:
        site.garage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
