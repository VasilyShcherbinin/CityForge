"""Waverley Road, Freemantle. Individual terraces and the lodge along the bend."""

import json
import math
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    CLAY,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
    House,
    roof,
)
from city_inkerman import Plot
from special_sites import Site

REGISTER = json.loads(Path("studies/city-pass/waverley.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
PALETTE = {
    "cream": (226, 214, 190),
    "white": WHITE,
    "grey": (177, 178, 182),
    "brown": (98, 65, 51),
    "red": (158, 43, 38),
    "black": (38, 39, 39),
    "mint": (165, 191, 159),
    "blue": (43, 55, 89),
    "brick": (162, 75, 54),
}


@cache
def rows():
    v = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


class Terrace(House):
    def __init__(self, r, s):
        p = np.array(r["outline"][0])
        a, b = p[s["edge"] : s["edge"] + 2]
        self.width = np.linalg.norm(b - a)
        self.u = (b - a) / self.width
        self.v = np.array([-self.u[1], self.u[0]])
        self.origin = (a + b) / 2
        self.q = (p - self.origin) @ np.stack((self.u, self.v)).T
        Site.__init__(self, *self.origin, r["ground"], math.atan2(*self.u[::-1]))
        self.shape = sh.Polygon(self.q)
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "0", self.q, self.v, self.origin
        )
        self.eave = self.high - self.peak * self.pitch
        self.base = max(
            -0.31,
            min(
                0.549,
                self.surface(0, -0.51)
                + (0.298 if s["number"] in ("29", "27", "24", "30") else 0.158),
            ),
        )
        self.side = s["hand"]
        self.number = s["number"]
        self.frame = PALETTE["brown"] if self.number == "30" else FRAME
        self.wall = PALETTE[s["wall"]]
        self.role = "brick" if s["wall"] in ("brown", "brick") else "paint"
        self.door = PALETTE[s["door"]]
        self.single = False
        self.tile = TILES if self.number in ("23", "21") else SLATE

    def crown(self, x, z, width):
        a, b = width / 2, width / 2 + 0.126
        self.poly(
            [
                (x - a, -0.176, z),
                (x + a, -0.176, z),
                (x + b, -0.176, z + 0.211),
                (x - b, -0.176, z + 0.211),
            ],
            IVORY,
            "paint",
        )
        self.box(x, -0.091, z + 0.194, 2 * b + 0.071, 0.211, 0.063, IVORY)

    def arch_head(self, x, z, color):
        for j in range(18):
            a, b = j * math.pi / 18, (j + 1) * math.pi / 18
            self.poly(
                [
                    (x + r * math.cos(t), -0.262, z + r * math.sin(t))
                    for r, t in [(0.533, a), (0.674, a), (0.674, b), (0.533, b)]
                ],
                color,
                "paint",
            )

    def draw(self):
        self.envelope()
        n, z, w, side = self.number, self.base, self.width, self.side
        b = self.box
        x = -side * (w / 2 - 1.116)
        dx = side * (w / 2 - 0.781)
        if n in ("25", "27"):
            # Paired access recess lies between these homes. Access remains
            # blocked in the driving grid and is not a navigable tunnel.
            dx -= side * 0.635
            b(
                side * (w / 2 - 0.279),
                -0.053,
                z - 0.36,
                0.558,
                0.171,
                2.665,
                (29, 27, 26),
            )
            b(side * (w / 2 - 0.279), -0.172, z - 0.261, 0.551, 0.295, 0.301, SLATE)
            self.light(dx, 0.059, z + 3.162, 0.504, 1.267, 1)
        broad = n in (
            "1",
            "1A",
            "3",
            "9",
            "9A",
            "10",
            "11",
            "25",
            "27",
            "32",
            "Waverley",
        )
        sash = 1.882 if broad else 1.063
        panes = 3 if broad else 1
        self.light(x, 0.081, z + 3.132, sash, 1.207, panes)
        if n == "29":
            self.single = True
            self.bay(x, 2.137, z + 2.378)
        else:
            self.light(x, 0.079, z + 0.756, sash, 1.263, panes)
        if n in ("24", "28"):
            for i in range(-3, 4):
                b(x + i * 0.144, -0.212, z + 2.586, 0.053, 0.091, 0.458, WHITE)
            b(x, -0.178, z + 2.492, 1.199, 0.219, 0.102, WHITE)
        if n in ("1", "1A", "9", "9A", "11"):
            self.light(dx, 0.064, z + 3.674, 0.579, 0.623, 1)
        if n == "Waverley":
            Plot.gable(
                self, 0, w, self.eave, min(1.598, self.high - self.eave), 0.151, WHITE
            )
            self.light(-4.226, -2.13, z + 3.172, 1.347, 1.182)
            self.light(-4.226, -2.13, z + 0.816, 1.347, 1.182)
        self.entry(dx, 0, 1.029, z, False)
        if n in ("4", "6", "8", "21", "23", "29"):
            self.crown(x, z + 4.361, sash)
            if n != "29":
                self.crown(x, z + 2.031, sash)
            self.crown(dx, z + 2.063, 1.029)
        if n in ("7", "15", "28"):
            self.arch_head(dx, z + 1.982, HEATH if n == "7" else WHITE)
        if n in ("24", "26"):
            self.arch_head(side * w / 2, z + 1.526, CLAY)
        if n in ("1", "1A", "3", "9", "9A", "11", "17", "5"):
            for j in range(6):
                b(
                    dx,
                    -1.021 + 0.187 * j,
                    z + 2.119 + 0.051 * j,
                    1.536,
                    0.202,
                    0.083,
                    IVORY if n in ("1", "1A", "3") else TILES,
                    "tile",
                )
        if n in ("2", "4", "8", "15", "19", "21", "24", "28", "29"):
            Plot.chimney(self, w / 2 - 0.292)
        for j in range(8):
            y = -0.326 - 0.572 * j
            b(
                0,
                y,
                self.surface(0, y) - 0.359,
                w - 0.087,
                0.569,
                0.396,
                (148, 128, 115) if n == "23" else (157, 151, 141),
                "stone",
            )
            if n not in ("2", "9", "28", "1A", "3"):
                t = -w / 2 + 0.086
                b(
                    t,
                    y,
                    self.surface(t, y) - 0.233,
                    0.156,
                    0.575,
                    0.813,
                    HEATH if n != "24" else (129, 89, 62),
                    "brick" if n != "24" else "paint",
                )
        if n in ("4", "5", "19", "23", "27", "29"):
            z0 = self.surface(x, -4.631)
            b(
                x,
                -4.631,
                z0 - 0.294,
                1.913,
                0.196,
                0.841,
                IVORY if n == "5" else HEATH,
                "brick",
            )
            b(x, -4.631, z0 + 0.533, 1.943, 0.232, 0.079, IVORY)


def build(m, key):
    house = Terrace(rows()[key], REGISTER[key])
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
