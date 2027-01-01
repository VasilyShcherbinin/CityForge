"""Joiners Mews. Alternating courtyard elevations and paired masonry screens."""

import json
from functools import cache
from pathlib import Path

from city_bryanston import REPORT
from city_waverley import Terrace
from port_harbour import opening
from precinct_north import logo

REGISTER = json.loads(Path("studies/city-pass/joiners.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BRICK = (161, 72, 50)
GREY = (78, 85, 89)
SILVER = (161, 162, 154)
BLACK = (31, 32, 33)
WHITE = (226, 218, 202)
PAVING = (169, 161, 148)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Mews(Terrace):
    def draw(self):
        n, t, w, b = int(self.number), self.side, self.width, self.box
        self.cut = self.shape.bounds[3]
        self.high = (
            16.777
            if n in (1, 2, 13, 14, 15, 16)
            else 16.534
            if n in (3, 4, 5, 6, 11, 12)
            else 16.371
        ) - self.z
        self.peak, self.pitch = 4.534, 0.541
        self.eave = self.high - self.peak * self.pitch
        self.wall = BRICK
        self.tile = (70, 68, 67)
        self.envelope()
        z = self.surface(0, -0.642) + 0.098
        x = t * 0.996
        slit = -t * 1.343
        # The party parapets rise over every second dwelling.
        if n % 2 == 0 or n in (1, 9):
            for side in [-1] if n in (1, 9) else [1]:
                xx = side * (w / 2 - 0.075)
                for j in range(32):
                    y = 0.142 + j * 0.283
                    a = self.high - self.pitch * abs(y - self.peak)
                    b(xx, y, a - 0.157, 0.155, 0.29, 0.467, BRICK, "brick")
                    b(xx, y, a + 0.279, 0.226, 0.305, 0.108, SILVER)
        if n in (1, 4, 7, 8, 9, 10, 12, 15):
            b(-t * 0.891, -0.036, z - 0.127, 2.546, 0.159, 2.435, WHITE)
        if n in (1, 2, 5, 6, 7, 11, 14, 16):
            if n in (1, 7):
                b(0, -0.053, z + 2.735, 1.507, 0.188, 2.266, WHITE)
            else:
                for j in range(14):
                    b(
                        0,
                        -0.067,
                        z + 2.714 + j * 0.165,
                        1.564,
                        0.161,
                        0.158,
                        (114, 129, 134),
                    )
        opening(self, -t * 1.029, 0.139, z + 1.126, 0.888, 0.918, 1, 1, GREY)
        opening(self, slit, 0.119, z + 2.834, 0.413, 2.042, 1, 2, GREY)
        opening(
            self, x, 0.117, z + 2.771, 0.882, 2.106, 1, 2 if n in (12, 15) else 1, GREY
        )
        b(-t * 0.246, -0.133, z + 2.596, 2.722, 0.205, 0.222, GREY)
        b(x, -0.126, z - 0.08, 1.047, 0.162, 2.236, GREY)
        b(x, -0.217, z, 0.936, 0.064, 2.091, BLACK)
        b(x, -0.251, z + 1.186, 0.174, 0.027, 0.457, (85, 92, 89), "glass")
        b(x, -0.276, z + 0.775, 0.297, 0.034, 0.043, SILVER)
        logo(self, self.number, x, 0.279, z + 1.741, 0.219, 0.079, WHITE, BLACK)
        b(x - t * 0.689, -0.217, z + 1.823, 0.079, 0.079, 0.253, WHITE)
        b(x, -0.454, z + 2.46, 1.597, 1.018, 0.299, GREY)
        # Keep the narrow guard independent of the full-height glazing.
        if n != 12:
            b(x, -0.911, z + 2.734, 1.396, 0.024, 0.815, (142, 162, 163), "glass")
            b(x, -0.918, z + 3.548, 1.445, 0.038, 0.038, SILVER)
            for side in (-1, 1):
                b(x + side * 0.691, -0.564, z + 3.548, 0.037, 0.733, 0.037, SILVER)
                b(x + side * 0.691, -0.916, z + 2.669, 0.031, 0.031, 0.882, SILVER)
        self.forecourt(n, t, w)

    def forecourt(self, n, t, w):
        b = self.box
        y = -2.093
        z = self.surface(0, y)
        screen = t * (w / 2 - 0.585)
        b(screen, -1.189, z - 0.395, 1.161, 1.744, 1.864, GREY)
        for j in range(5):
            b(
                screen,
                y,
                z - 0.348 if not j else z + 0.383 + (j - 1) * 0.309,
                1.157,
                0.192,
                0.641 if not j else 0.228,
                BRICK,
                "brick",
            )
        for j in range(4):
            for dx, size in ((-0.472, 0.214), (-0.063, 0.341), (0.412, 0.319)):
                b(
                    screen + t * dx,
                    y,
                    z + 0.273 + j * 0.309,
                    size,
                    0.19,
                    0.132,
                    BRICK,
                    "brick",
                )
        b(screen, -1.241, z + 1.484, 1.178, 1.944, 0.089, GREY)
        for j in range(14):
            xx = -t * (0.196 + j * 0.144)
            b(xx, y, z - 0.105, 0.024, 0.029, 1.212, GREY)
        b(-t * 1.14, y, z + 1.041, 1.96, 0.035, 0.038, GREY)
        for j in range(7):
            y = -0.258 - j * 0.48
            dx, w0 = (t * (w / 4 - 0.077), w / 2 + 0.151) if j < 5 else (0, w - 0.023)
            b(dx, y, self.surface(dx, y) - 0.246, w0, 0.472, 0.304, PAVING, "stone")
        if n in (3, 5, 7, 9, 11, 13):
            x = w / 2 + 0.319
            y = -2.731
            base = self.surface(x, y)
            lamp = n != 13
            self.pole(
                x, y, 0.056, base - 0.169, base + (4.251 if lamp else 2.539), SILVER
            )
            if lamp:
                b(x, y, base + 4.169, 0.186, 0.413, 0.117, GREY)
            else:
                b(x, y - 0.086, base + 2.226, 0.579, 0.071, 0.332, WHITE)
                b(x, y - 0.13, base + 2.41, 0.579, 0.021, 0.041, GREY)
        if n == 10:
            x, y = -1.721, -2.609
            base = self.surface(x, y)
            b(x, y, base, 0.478, 0.545, 0.881, (70, 91, 51))
            b(x, y, base + 0.871, 0.506, 0.578, 0.085, (83, 106, 68))


def build(m, key):
    s = REGISTER[key]
    house = Mews(rows()[key], dict(s, wall="brick", door="black"))
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
