"""Novotel Southampton. The pitched service roof is set back above five window rows."""

import json
import math

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

KEYS = REPLACE = {"way/59097312"}
CREAM = (215, 185, 145)
RED = (156, 77, 51)
GLASS = (69, 65, 67)
DARK = (56, 53, 52)
BLUE = (25, 54, 107)
PALE = (230, 223, 203)
BROWN = (106, 70, 52)


class Inn(Site):
    def fan(self, x, d, z, w, r, n):
        def p(i, depth=0):
            return (
                x + math.cos(i * math.pi / n) * w * 0.5,
                -d - depth,
                z + r * math.sin(i * math.pi / n),
            )

        for j in range(n):
            self.poly([(x, -d, z), p(j), p(j + 1)], GLASS, "glass")
        for i in range(-1, 2):
            h = r * math.sqrt(1 - (i * 0.493) ** 2)
            self.box(x + i * w * 0.246, -d - 0.017, z, 0.042, 0.048, h, DARK, "paint")

    def rooms(self):
        b = self.box
        for j in range(5):
            z = 5.647 + j * 2.603
            b(0, -0.037, z, 51.703, 0.192, 0.601, RED, "brick")
            b(0, -0.054, z + 0.606, 51.716, 0.197, 0.067, (126, 63, 47), "paint")
            for h in (0.953, 1.459, 1.968):
                b(0, -0.032, z + h, 51.712, 0.082, 0.023, (158, 135, 103), "paint")
            for i in range(7):
                x = (i - 3) * 7.366
                for s in (-1, 1):
                    u = x + s * 1.088
                    opening(
                        self,
                        u,
                        0.152,
                        z + 0.629,
                        1.607,
                        1.153 if j == 4 else 1.546,
                        2,
                        1,
                        DARK,
                        GLASS,
                    )
                    if j == 4:
                        self.fan(u, 0.267, z + 1.782, 1.604, 0.719, 12)
                if j < 4:
                    b(x, -0.125, z + 2.274, 4.684, 0.281, 0.334, RED, "brick")
        b(0, -0.088, 18.641, 51.743, 0.239, 0.126, DARK, "paint")

    def end(self, sign):
        b = self.box
        for j in range(5):
            b(0, -0.037, 5.647 + j * 2.603, 16.806, 0.197, 0.605, RED, "brick")
            opening(
                self, 0.299, 0.154, 6.227 + j * 2.603, 2.241, 2.101, 3, 1, DARK, GLASS
            )
        self.fan(0.299, 0.263, 18.742 - 2.603 + 0.834, 2.24, 1.039, 12)
        if sign > 0:
            for j, letter in enumerate("NOVOTEL"):
                logo(
                    self,
                    letter,
                    -6.286,
                    0.344,
                    16.849 - j * 1.334,
                    1.393,
                    1.369,
                    BLUE,
                    None,
                )

    def plinth(self):
        b = self.box
        # The south-east frontage follows the measured edge rather than global east.
        self.angles.append((-0.0086, -4.585, -15.852))
        for z, h, c in (
            (-0.944, 1.542, RED),
            (1.542, 0.467, RED),
            (4.217, 0.746, RED),
            (5.206, 0.151, DARK),
        ):
            b(0, -0.049, z, 54.68, 0.257, h, c, "brick" if c == RED else "paint")
        for i in range(7):
            x = (i - 3) * 7.733
            opening(self, x, 0.203, 0.449, 4.342, 2.401, 5, 2, DARK, GLASS)
            self.fan(x, 0.308, 2.85, 4.342, 1.022, 14)
            b(x, -0.322, 2.845, 4.444, 0.093, 0.107, DARK, "paint")
        self.angles.pop()
        b(29.208, -4.014, 3.269, 10.919, 10.327, 0.671, PALE)
        for i in range(2):
            x = 25.208 + i * 7.897
            b(x, -8.103, -0.772, 1.214, 1.214, 4.212, CREAM, "brick")
            b(x, -8.103, -0.796, 1.246, 1.246, 1.267, RED, "brick")
            b(x, -8.103, 3.042, 1.692, 1.694, 0.302, PALE)
        self.poly(
            [(27.805, -9.214, 3.936), (30.454, -9.214, 3.936), (29.163, -9.214, 4.892)],
            PALE,
            "paint",
        )
        logo(self, "NOVOTEL", 29.163, 9.282, 3.674, 5.121, 0.902, PALE, BLUE)
        opening(self, 29.313, 3.956, 0.091, 5.837, 3.072, 4, 1, DARK, GLASS)

    def assemble(self, shape):
        b = self.box
        prism(self, shape, -1.188, 5.539, CREAM, "brick", roof=(86, 65, 65))
        b(0, 8.369, 5.481, 51.576, 16.733, 13.161, CREAM, "brick")
        self.rooms()
        self.angles.append((math.pi, 0, 16.737))
        self.rooms()
        self.angles.pop()
        for sign in (-1, 1):
            self.angles.append((sign * math.pi / 2, 25.804 * sign, 8.371))
            self.end(sign)
            self.angles.pop()
        cap = sh.box(-22.035, 3.624, 20.899, 13.636)
        prism(self, cap, 18.592, 24.945, CREAM, "brick", 1, 8.812, 0.533, BROWN)
        b(-0.574, 3.581, 22.115, 43.027, 0.286, 0.144, DARK, "paint")
        logo(self, "NOVOTEL", -0.231, -3.361, 20.945, 8.872, 1.219, BLUE, None)
        self.plinth()


def build(m, key):
    data = json.loads(REPORT.read_bytes())
    row = next(r for r in data["extension"] + data["buildings"] if r["id"] == key)
    p = np.asarray(row["outline"][0])
    a, b = p[7:9]
    u = (a - b) / np.linalg.norm(a - b)
    v = np.array([-u[1], u[0]])
    origin = (a + b) * 0.5 - 19.27 * v
    site = Inn(*origin, row["ground"], math.atan2(u[1], u[0]))
    site.assemble(sh.Polygon((p - origin) @ np.stack((u, v)).T))
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
