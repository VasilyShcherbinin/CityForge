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


def driveway(home, width, reach, colour):
    """Tessellate one continuous apron against the terrain on sloping plots."""

    def point(i, j):
        x = (i / 10 - 0.5) * width
        y = -reach * j / 10
        return x, y, home.surface(x, y) + 0.047

    grid = [[point(i, j) for j in range(11)] for i in range(11)]
    for i in range(10):
        for j in range(10):
            a, b = grid[i][j + 1], grid[i + 1][j + 1]
            c, d = grid[i + 1][j], grid[i][j]
            home.poly([a, b, c], colour, "stone")
            home.poly([a, c, d], colour, "stone")
            for edge, u, v in ((i == 0, d, a), (i == 9, b, c), (j == 9, a, b)):
                if edge:
                    home.poly(
                        [(u[0], u[1], u[2] - 0.218), (v[0], v[1], v[2] - 0.218), v, u],
                        colour,
                        "stone",
                    )


class Court(House):
    def __init__(self, row, s):
        p = np.asarray(row["outline"][0])
        i = s["edge"]
        a, b = p[i : i + 2]
        self.width = np.linalg.norm(b - a)
        self.u = (b - a) / self.width
        self.v = np.array([-self.u[1], self.u[0]])
        self.origin = (a + b) / 2
        if s["number"] in (8, 9):
            self.origin -= 0.88 * self.v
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
        if n in (8, 9):
            self.peak = 4.398
            self.high = 19.769 - self.z
            self.eave = 16.104 - self.z
            self.q[self.q[:, 1] < 0.9, 1] = 0
        if n == 21:
            self.frame = FRAME
        elif n == 22:
            self.frame = WINE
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

    def corner(self):
        # The left bay of 8 stands below a short secondary ridge. Only
        # the near block carries two storeys on the 2024 surface.
        b = self.box
        z = self.base
        lo, hi = -4.054, -self.width / 2
        prism(
            self,
            sh.box(lo, 0.006, hi + 0.058, 4.352),
            -1.033,
            17.732 - self.z,
            FACING,
            "brick",
            1,
            1.906,
            0.824,
            SLATE,
        )
        b((lo + hi) / 2, -0.061, self.eave - 0.038, hi - lo, 0.182, 0.142, DARK)
        self.angles.append((-math.pi * 0.5, lo, 1.987))
        self.light(0, 0.072, z + 5.032, 0.852, 0.299, 1)
        self.angles.pop()
        self.light(-3.284, 0.082, z + 0.939, 0.739, 1.229, 1)
        b(-3.273, -0.192, z + 2.43, 0.157, 0.127, 0.273, WINE)
        self.pole(-2.424, -0.137, 0.045, z - 0.396, self.eave, SLATE, 8)

    def street_details(self, dx, x):
        from precinct_north import logo

        n, w, z, b = self.n, self.width, self.base, self.box
        # The lighter soldiers around the circular openings are visible on
        # each side of the small court. Forecourt details follow the terrain.
        if n == 7:
            b(dx + 0.916, -0.204, z + 1.902, 0.142, 0.163, 0.238, DARK)
            logo(self, "7", dx + 0.832, 0.185, z + 1.384, 0.227, 0.148, WHITE, SLATE)
            for j in range(6):
                b(dx - 1.323 + j * 0.501, -0.664, z + 2.394, 0.047, 1.225, 0.113, WHITE)
            return
        if n == 8:
            self.corner()
        for j in range(22):
            a, beta = math.tau * j / 22, math.tau * (j + 0.918) / 22
            self.poly(
                [
                    (dx + r * math.cos(t), -0.075, z + 3.847 + r * math.sin(t))
                    for r, t in [(0.338, a), (0.516, a), (0.516, beta), (0.338, beta)]
                ],
                (202, 184, 157) if j % 3 else (193, 174, 147),
                "brick",
            )
        if n in (9, 11, 21, 22):
            # Recessed entry and tall sidelight behind the bright headers.
            b(dx, -0.049, z - 0.109, 1.713, 0.149, 2.312, (98, 85, 71), "paint")
            b(dx, -0.112, z - 0.127, 1.61, 0.119, 2.291, IVORY)
            leaf = dx + (0.319 if n != 22 else -0.277)
            colour = {
                9: (45, 135, 144),
                11: (40, 61, 47),
                21: (123, 56, 52),
                22: (97, 55, 46),
            }[n]
            b(leaf, -0.194, z + 0.003, 0.883, 0.129, 2.067, colour)
            b(leaf, -0.275, z + 0.807, 0.212, 0.044, 0.061, IVORY)
            if n in (9, 21):
                b(leaf, -0.294, z + 1.094, 0.641, 0.042, 0.822, (65, 78, 80), "glass")
                for j in range(6):
                    b(
                        leaf - 0.289 + 0.115 * j,
                        -0.325,
                        z + 1.098,
                        0.027,
                        0.027,
                        0.818,
                        IVORY,
                    )
            if n == 11:
                for j in (-1, 1):
                    b(
                        leaf + j * 0.163,
                        -0.271,
                        z + 1.211,
                        0.219,
                        0.049,
                        0.583,
                        (83, 91, 80),
                        "glass",
                    )
            side = dx - (0.49 if n != 22 else -0.517)
            b(side, -0.205, z + 1.18, 0.509, 0.083, 0.779, (78, 85, 84), "glass")
            b(dx, -0.129, z + 2.181, 1.754, 0.147, 0.197, FACING, "brick")
            b(dx, -0.314, z - 0.513, 1.674, 0.621, 0.493, (156, 124, 94), "stone")
            logo(
                self,
                str(n),
                dx - self.side * 0.82,
                0.142,
                z + 1.315,
                0.155,
                0.091,
                IVORY,
                SLATE,
            )
        if n in (9, 11):
            edge = (w / 2 - 0.146) * (-1 if n == 9 else 1)
            if n == 9:
                for j in range(19):
                    y = -0.126 - 0.128 * j
                    ground = self.surface(edge, y)
                    b(
                        edge,
                        y,
                        ground - 0.235,
                        0.143,
                        0.125,
                        1.803 if j < 7 else max(1.032, 1.803 - (j - 6) * 0.092),
                        (152 + 4 * (j % 4), 82, 41),
                        "paint",
                    )
                for y, c in [(-0.334, (69, 143, 158)), (-0.812, (176, 121, 45))]:
                    b(edge - 0.113, y, z + 1.014, 0.192, 0.216, 0.244, c)
                    b(edge - 0.142, y, z + 1.251, 0.225, 0.237, 0.142, (75, 106, 48))
            else:
                for j in range(8):
                    y = -0.235 - 0.452 * j
                    g = self.surface(edge, y)
                    b(edge, y, g - 0.41, 0.161, 0.455, 1.302, FACING, "brick")
                    b(edge, y, g + 0.867, 0.212, 0.454, 0.058, IVORY, "stone")
        if n == 21:
            # The pictured blue and green bins belong to the forecourt.
            # Leave the roll shutter accessible.
            b(dx - 0.846, -0.188, z + 1.651, 0.078, 0.207, 0.158, DARK)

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
                self.wall, self.role = FACING, "brick"
                self.single = True
                self.tile = SLATE
                self.bay(x, 2.251, z + 2.399, plinth=self.wall)
            else:
                self.light(x, 0.089, z + 0.809, 1.375, 1.224)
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
            if n not in (9, 11, 21, 22):
                self.entry(dx, 0, 1.319, z, False)
            if n in (8, 18, 19):
                self.light(x, 0.135, z + 0.82, 1.573, 1.247)
            else:
                color = {
                    13: (55, 66, 79),
                    16: (152, 58, 51),
                    20: DARK,
                    9: (42, 140, 154),
                    21: (144, 62, 59),
                    24: BLUE,
                }.get(n, IVORY)
                b(x, -0.042, z - 0.109, 2.472, 0.127, 2.331, DARK)
                for i in range(11):
                    b(x, -0.142, z + i * 0.194, 2.362, 0.121, 0.19, color, "paint")
                b(x, -0.237, z + 1.025, 0.207, 0.086, 0.064, SLATE)
        if n in (7, 8, 9, 11, 21, 22):
            self.street_details(dx, x)
        driveway(
            self,
            w - 0.107,
            4.38 if n == 11 else 5.59,
            (173, 107, 74) if n in (1, 8) else ASH,
        )
        for j in range(10):
            y = -0.285 - 0.559 * j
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
