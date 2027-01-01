"""Carnival House at Harbour Parade, with raised entrance and screened curtain walls."""

import json
import math
from itertools import pairwise

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from precinct_north import logo
from special_sites import Site
from west_gate import prism

KEYS = REPLACE = {"way/30914416"}
STONE = (200, 192, 169)
SLATE = (54, 61, 65)
SILVER = (162, 169, 169)
WHITE = (224, 222, 209)
TINT = (59, 88, 96)
STEEL = (79, 86, 88)
BLUE = (45, 73, 103)


class HQ(Site):
    def curtain(self, centre, w, entry=False):
        b = self.box
        n = round(w / (2.06 if entry else 1.762))
        for i in range(n):
            x = centre + w * ((i + 0.5) / n - 0.5)
            tint = [TINT, (60, 83, 91), (67, 95, 106), (69, 99, 109)][i % 4]
            self.poly(
                [
                    (x + dx, -0.116, h)
                    for dx, h in [
                        (-w / (2 * n), 1.037),
                        (w / (2 * n), 1.037),
                        (w / (2 * n), 20.836),
                        (-w / (2 * n), 20.836),
                    ]
                ],
                tint,
                "glass",
            )
        for x in np.linspace(centre - w / 2, centre + w / 2, n + 1):
            b(x, -0.162, 0.987, 0.071, 0.137, 19.907, SLATE, "paint")
        for j in range(5):
            z = 1.168 + j * 3.958
            if not entry or j > 2:
                b(centre, -0.143, z + 2.944, w, 0.168, 0.944, SLATE, "paint")
                b(centre, -0.328, z + 2.817, w + 0.116, 0.899, 0.131, STEEL, "paint")
                b(centre, -0.362, z + 3.727, w + 0.146, 0.904, 0.129, STEEL, "paint")
                for k in range(3):
                    b(
                        centre,
                        -0.774,
                        z + 3.035 + 0.244 * k,
                        w + 0.176,
                        0.091,
                        0.068,
                        SILVER,
                        "paint",
                    )
                for x in np.linspace(
                    centre - w * 0.479, centre + w * 0.479, max(2, int(w / 3.62))
                ):
                    b(x, -0.746, z + 2.781, 0.076, 0.145, 1.052, SLATE, "paint")
            else:
                for k in (1.723, 3.583):
                    b(centre, -0.268, z + k, w, 0.386, 0.109, SLATE, "paint")
            b(centre, -0.164, z + 0.717, w, 0.107, 0.051, STEEL, "paint")

    def entrance(self):
        b = self.box
        for s in (-1, 1):
            self.curtain(20.778 * s, 8.137)
            x = s * 13.645
            b(x, -0.124, 0.983, 6.139, 0.26, 19.936, STONE, "stone")
            for j in range(19):
                z = 1.311 + j * 1.014
                depth = 0.274 + 0.046 * math.sin(j * 0.745)
                b(
                    x,
                    -depth,
                    z,
                    6.034,
                    0.086,
                    0.958,
                    (194 + j % 3 * 4, 187 + j % 3 * 4, 165 + j % 3 * 3),
                    "stone",
                )
                b(x, -depth - 0.049, z, 0.041, 0.076, 0.958, (150, 146, 133), "paint")
            b(14.265 * s, -0.448, 1.045, 0.896, 0.107, 2.04, TINT, "glass")
        self.curtain(0, 21.095, True)
        for x in [-8.759, -4.421, 0.049, 4.421, 8.759]:
            self.pole(x, -1.574, 0.236, -0.323, 21.398, STEEL, 14)

        # Cantilever depth varies along the entrance face.
        def rim(x, h):
            return x, -1.423 - 2.811 * (1 - (x / 24.84) ** 2), h

        for x, y in pairwise(np.linspace(-24.84, 24.84, 25)):
            self.poly(
                [rim(x, 21.244), rim(y, 21.244), rim(y, 21.667), rim(x, 21.667)],
                SILVER,
                "paint",
            )
            for z, col in [(21.244, STEEL), (21.667, SILVER)]:
                quad = [rim(x, z), rim(y, z), (y, 0.157, z), (x, 0.157, z)]
                self.poly(quad if z > 21.5 else quad[::-1], col, "paint")
        logo(self, "CARNIVAL UK", 0, 1.936, 16.976, 13.34, 1.371, WHITE, None)
        b(0, -1.902, 17.842, 1.217, 0.112, 1.469, BLUE)
        b(0, -1.973, 18.037, 0.694, 0.084, 1.103, (171, 63, 47))
        for x in [-3.236, -1.078, 1.078, 3.236]:
            b(x, -0.384, 0.981, 2.115, 0.092, 2.683, STEEL)
            for s in (-1, 1):
                b(
                    x + s * 0.513,
                    -0.445,
                    1.139,
                    0.947,
                    0.087,
                    2.356,
                    (73, 82, 80),
                    "glass",
                )
                b(x + s * 0.113, -0.516, 1.817, 0.044, 0.069, 0.623, SILVER)
        b(0.022, -0.922, 3.937, 10.309, 1.823, 0.152, STEEL)
        for i in range(7):
            b(
                0,
                -1.539 + i * 0.267,
                -0.723,
                12.373,
                3.16 - i * 0.293,
                0.827 + i * 0.148,
                STONE,
                "stone",
            )
        for x in (-6.207, 6.207):
            for j in (0, 1, 2):
                self.pole(
                    x, -0.474 - j * 1.18, 0.037, 0.136, 1.884 - 0.434 * j, SILVER, 8
                )
            b(x, -0.434, 1.861, 0.058, 0.83, 0.063, SILVER)
        for i in range(3):
            x = -23.448
            y = 5.238 + i * 3.023
            self.pole(x - 3.493, y, 0.064, -0.161, 11.854, SILVER, 9)
            b(
                x - 3.489,
                y + 0.386,
                9.17,
                0.04,
                0.74,
                2.565,
                [WHITE, BLUE, (151, 49, 49)][i],
            )

    def atrium(self):
        # The glass roof transmits some survey rays to the floor.
        b = self.box
        for i in range(7):
            y = 27.366 + i * 3.061
            b(-0.856, y, 21.187, 22.915, 3.034, 0.317, (106, 127, 132), "glass")
            b(-0.856, y - 1.484, 21.495, 22.957, 0.125, 0.301, SILVER)
        for i in range(3):
            b(-4.877 + i * 4.248, 65.667, 21.123, 3.852, 7.682, 3.861, STEEL)
            for j in range(7):
                b(
                    -4.877 + i * 4.248,
                    65.667 + (j - 3) * 1.071,
                    25.01,
                    3.917,
                    0.097,
                    0.094,
                    SILVER,
                )

    def assemble(self, q):
        prism(self, sh.Polygon(q), -1.164, 1.044, STONE, "stone")
        prism(self, sh.Polygon(q), 1.021, 21.141, SLATE, "paint", roof=SILVER)
        for j, (a, b) in enumerate(pairwise(q)):
            if j == 1:
                continue
            c = (a + b) / 2
            self.angles.append((math.atan2(*(b - a)[::-1]), *c))
            self.curtain(0, np.linalg.norm(a - b))
            self.angles.pop()
        self.entrance()
        self.atrium()


def build(m, key):
    data = json.loads(REPORT.read_bytes())
    row = next(r for r in data["extension"] + data["buildings"] if r["id"] == key)
    p = np.asarray(row["outline"][0])
    a, b = p[1:3]
    u = (b - a) / np.linalg.norm(a - b)
    v = np.array([-u[1], u[0]])
    origin = (a + b) * 0.5
    site = HQ(*origin, row["ground"], math.atan2(u[1], u[0]))
    site.assemble((p - origin) @ np.stack((u, v)).T)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
