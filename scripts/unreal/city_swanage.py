"""Swanage Close. Five terraces with distinct entrance and cladding systems."""

import json
import math
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    BRASS,
    DARK,
    FRAME,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
    House,
    roof,
)
from city_laurel import driveway
from port_harbour import opening
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/swanage.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BUFF = (186, 149, 103)
PALE = (215, 216, 210)
RED = (169, 52, 44)


@cache
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Court(House):
    def __init__(self, row, s):
        p = np.asarray(row["outline"][0])
        i = s["edge"]
        a, b = p[i : i + 2]
        self.width = np.linalg.norm(b - a)
        self.u = (b - a) / self.width
        self.v = np.array([-self.u[1], self.u[0]])
        self.origin = (a + b) / 2
        self.q = (p - self.origin) @ np.stack((self.u, self.v)).T
        Site.__init__(self, *self.origin, row["ground"], math.atan2(*self.u[::-1]))
        self.n = n = s["number"]
        self.side = s["hand"]
        self.frame = FRAME
        self.wall = (
            (108, 82, 74)
            if 9 <= n <= 17
            else (74, 94, 111)
            if n == 23
            else (220, 191, 151)
            if n == 35
            else BUFF
        )
        self.role = "paint" if n in (23, 35) else "brick"
        self.door = {
            7: RED,
            16: (164, 66, 33),
            17: (37, 88, 69),
            23: DARK,
            34: (46, 82, 61),
        }.get(n, WHITE)
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            row, "0", self.q, self.v, self.origin
        )
        self.base = max(-0.37, min(self.surface(0, -0.415) + 0.114, 0.49))

    def facade(self):
        n, z, side, w = self.n, self.base, self.side, self.width
        b = self.box
        eave = self.high - self.pitch * self.peak
        b(0, -0.087, eave - 0.145, w, 0.251, 0.206, IVORY)
        b(0, -0.207, eave + 0.011, w, 0.131, 0.119, DARK)
        if n > 7:
            tint = (
                (87, 70, 59)
                if 18 <= n <= 26
                else (161, 178, 176)
                if n in (27, 28, 30)
                else RED
                if n == 35
                else PALE
            )
            tile = 18 <= n <= 26
            count = 13 if tile else 17
            step = (eave - 0.15 - z - 2.31) / count
            for i in range(count):
                b(
                    0,
                    -0.063,
                    z + 2.31 + i * step,
                    w - 0.058,
                    0.155,
                    step - 0.008,
                    tint,
                    "tile" if tile else "paint",
                )
            b(0, -0.107, z + 2.249, w, 0.145, 0.068, IVORY)
            if tile or n == 34:
                b(
                    side * (w / 2 - 0.114),
                    -0.153,
                    -0.52,
                    0.227,
                    0.391,
                    eave + 0.721,
                    BUFF,
                    "brick",
                )
        x = -side * 1.233
        dx = side * 1.502
        full = n in (1, 3, 5, 9, 10, 13, 15, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34)
        if full:
            b(x, -0.161, z + 2.09, 1.579, 0.091, 0.993, PALE, "paint")
        self.light(
            x,
            0.199,
            z + (0.22 if full and n > 7 else 0.893),
            1.481 if full else 1.365,
            1.843 if full and n > 7 else 1.202,
        )
        self.light(
            x,
            0.188,
            z + (3.012 if full else 3.417),
            1.482 if full else 1.336,
            1.464 if full else 0.974,
        )
        self.light(dx, 0.192, z + 3.681, 1.137, 0.647)
        porch = n == 7
        depth = 0.812 if porch else 0.157
        if porch:
            b(dx, -0.397, z - 0.115, 1.29, 0.818, 2.431, RED, "paint")
            b(dx, -0.44, z + 2.289, 1.336, 0.966, 0.245, RED, "paint")
            b(dx, -0.94, z + 2.324, 1.041, 0.041, 0.127, IVORY)
        if n == 35:
            # A small room on the left steps out under the tiled canopy.
            b(
                -w / 2 + 0.487,
                -0.581,
                z - 0.615,
                0.964,
                1.174,
                2.776,
                self.wall,
                "paint",
            )
            self.light(-w / 2 + 0.485, 1.193, z + 1.062, 0.593, 0.752, 1)
            for i in range(8):
                b(
                    0,
                    -1.28 + 0.167 * i,
                    z + 2.074 + 0.046 * i,
                    w,
                    0.184,
                    0.089,
                    TILES,
                    "tile",
                )
            b(0, -1.365, z + 2.006, w, 0.117, 0.129, IVORY)
        b(dx, -depth, z - 0.104, 1.195, 0.156, 2.243, RED if porch else WHITE, "paint")
        b(dx, -depth - 0.113, z + 0.012, 0.919, 0.134, 2.018, self.door, "paint")
        opening(
            self,
            dx,
            depth + 0.19,
            z + (0.267 if porch else 1.223),
            0.736,
            1.643 if porch else 0.592,
            3 if porch else 2,
            6 if porch else 1,
            self.door,
        )
        b(dx + side * 0.344, -depth - 0.255, z + 0.931, 0.078, 0.066, 0.112, BRASS)
        if not porch:
            b(dx, -depth - 0.231, z + 0.841, 0.266, 0.032, 0.062, BRASS)
        b(dx, -depth - 0.224, z - 0.447, 1.421, 0.614, 0.46, ASH, "stone")
        driveway(
            self,
            w - 0.119,
            5.45,
            (163, 101, 77) if n == 1 else (194, 179, 147) if n == 7 else ASH,
        )
        for i in range(10):
            y = -0.274 - i * 0.545
            if n in (1, 2, 23, 29):
                x0 = -side * (w / 2 - 0.114)
                b(
                    x0,
                    y,
                    self.surface(x0, y) - 0.238,
                    0.198,
                    0.545,
                    0.642,
                    BUFF,
                    "brick",
                )

    def draw(self):
        shape = sh.Polygon(self.q)
        prism(
            self,
            shape.intersection(sh.box(-25, -1, 25, self.cut)),
            -1.79,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        if self.cut < self.q[:, 1].max() - 0.1:
            prism(
                self,
                shape.intersection(sh.box(-25, self.cut, 25, 25)),
                -1.79,
                self.back,
                self.wall,
                self.role,
                roof=SLATE,
            )
        self.facade()
        self.angles.append((math.pi, 0, self.cut))
        self.light(self.side * 1.06, 0.097, 0.922, 1.665, 1.114)
        self.light(self.side * 0.891, 0.085, 3.417, 1.553, 1.102)
        self.angles.pop()


def build(m, key):
    h = Court(rows()[key], REGISTER[key])
    h.draw()
    for role, parts in h.parts.items():
        m.parts[role].extend(parts)
