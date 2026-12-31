"""Laurel Close. Low dormer houses and taller garage houses around a sloping court."""

import json
import math
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, DARK, FRAME, IVORY, REPORT, SLATE, WHITE, House, roof
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/laurel.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BLUE = (96, 151, 184)
WINE = (105, 53, 43)
FACING = (217, 206, 181)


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
        self.number = str(n)
        self.side = s["hand"]
        self.frame = WINE if n in (1, 8, 9, 12, 21) else FRAME
        self.door = {
            1: WINE,
            6: BLUE,
            8: WINE,
            9: BLUE,
            12: (206, 137, 134),
            13: (53, 68, 81),
            18: WINE,
            24: BLUE,
        }.get(n, WHITE)
        self.base = max(-0.448, min(0.281, self.surface(0, -0.41) + 0.087))
        _, self.peak, _, self.high, _ = roof(row, "0", self.q, self.v, self.origin)
        self.peak = self.q[:, 1].max() * 0.497
        self.eave = self.base + (2.741 if n <= 7 else 5.409)
        self.pitch = (self.high - self.eave) / self.peak

    def dormer(self, x):
        z = self.eave + 0.143
        self.box(x, 1.218, z, 1.548, 2.273, 1.319, SLATE, "tile")
        self.box(x, 1.061, z + 1.287, 1.739, 2.356, 0.124, DARK)
        self.light(x, 0.062, z + 0.11, 1.313, 1.029)

    def round_light(self, x, z):
        for i in range(20):
            a, b = i * math.pi / 10, (i + 1) * math.pi / 10

            def point(t, r):
                return (x + r * math.cos(t), -0.097, z + r * math.sin(t))

            self.poly(
                [point(a, 0.338), point(b, 0.338), point(b, 0.263), point(a, 0.263)],
                self.frame,
            )
            self.poly(
                [point(a, 0.263), point(b, 0.263), point(a, 0)], (61, 82, 96), "glass"
            )

    def draw(self):
        n, w, z = self.n, self.width, self.base
        b = self.box
        prism(
            self,
            sh.Polygon(self.q),
            -1.721,
            self.high,
            FACING,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        b(0, -0.079, self.eave - 0.038, w, 0.182, 0.143, DARK)
        dx = self.side * (w / 2 - 0.898)
        x = -self.side * (w / 2 - (1.466 if n >= 8 else 1.342))
        self.dormer(x)
        if n < 8:
            depth = 0.753 if n == 2 else 0.114
            if n == 2:
                b(dx, -0.391, z - 0.414, 1.922, 0.86, 2.867, FACING, "brick")
                b(x, -0.299, z - 0.33, 2.149, 0.663, 2.677, FACING, "brick")
                b(x, -0.316, z + 2.275, 2.33, 0.86, 0.212, SLATE, "tile")
            self.light(
                x,
                0.698 if n == 2 else 0.089,
                z + 0.809,
                1.931 if n == 2 else 1.375,
                1.224,
                3 if n == 2 else 2,
            )
            b(
                dx - self.side * 0.357,
                -0.587,
                z + 2.306,
                2.652,
                1.259,
                0.137,
                SLATE if n == 1 else WHITE,
            )
            self.entry(dx, -depth, 1.316, z, False)
        else:
            self.round_light(dx, z + 3.847)
            depth = 0.073 if n == 19 else 0.413
            b(x, -depth / 2, z + 3.026, 1.722, depth, 1.751, self.frame)
            b(x, -depth / 2, z + 4.722, 1.824, depth + 0.163, 0.092, self.frame)
            self.light(x, depth + 0.01, z + 3.162, 1.507, 1.491)
            self.entry(dx, 0, 1.319, z, False)
            if n in (8, 18, 19):
                self.light(x, 0.135, z + 0.82, 1.573, 1.247)
            else:
                color = {
                    13: (55, 66, 79),
                    16: (152, 58, 51),
                    20: DARK,
                    21: WINE,
                    24: BLUE,
                }.get(n, IVORY)
                b(x, -0.042, z - 0.109, 2.472, 0.127, 2.331, DARK)
                for i in range(11):
                    b(x, -0.142, z + i * 0.194, 2.362, 0.121, 0.19, color, "paint")
                b(x, -0.237, z + 1.025, 0.207, 0.086, 0.064, SLATE)
        for j in range(10):
            y = -0.285 - 0.559 * j
            b(
                0,
                y,
                self.surface(0, y) - 0.396,
                w - 0.107,
                0.561,
                0.434,
                (173, 107, 74) if n == 1 else ASH,
                "stone",
            )
            if n in (1, 8, 12, 13, 17, 19, 20):
                u = self.side * (w / 2 - 0.104)
                b(
                    u,
                    y,
                    self.surface(u, y) - 0.279,
                    0.151,
                    0.561,
                    1.298 if n in (1, 8) else 0.893,
                    WINE if n in (1, 8) else FACING,
                    "paint" if n in (1, 8) else "brick",
                )
        self.angles.append((math.pi, 0, self.q[:, 1].max()))
        self.light(-0.891, 0.126, z + 0.817, 1.472, 1.181)
        if n > 7:
            self.light(-0.891, 0.132, z + 3.299, 1.471, 1.139)
        b(0.968, -0.114, z - 0.3, 0.98, 0.265, 2.42, WHITE)
        self.angles.pop()


def build(m, key):
    h = Court(rows()[key], REGISTER[key])
    h.draw()
    for role, parts in h.parts.items():
        m.parts[role].extend(parts)
