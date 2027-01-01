"""Former Lankester and Crook store and neighbouring Obelisk Road shopfronts."""

import json
import math
from functools import cache
from pathlib import Path

import shapely as sh
from city_bryanston import REPORT, WHITE
from city_garnock import DARK, Villa
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/roynon.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STONE = (201, 183, 155)
CREAM = (219, 202, 177)
RED = (159, 75, 48)
IRON = (46, 42, 37)
SLATE = (75, 71, 67)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Shop(Villa):
    def dancewear(self):
        b, z, w = self.box, self.surface(0, -0.315) + 0.153, self.width
        cut = sh.box(-15, -1, 15, 7.104)
        prism(
            self,
            self.shape.intersection(cut),
            -1.35,
            5.568,
            CREAM,
            "paint",
            1,
            3.571,
            0.465,
            SLATE,
        )
        prism(
            self,
            self.shape.difference(cut),
            -1.377,
            4.748,
            CREAM,
            "paint",
            0,
            1.135,
            0.228,
            SLATE,
        )
        for x, span, n in [(-3.088, 2.513, 4), (1.939, 4.781, 8)]:
            opening(self, x, 0.086, z + 0.533, span, 1.932, n, 4, WHITE)
            b(x, -0.173, z + 0.442, span + 0.158, 0.178, 0.104, WHITE)
        b(-1.146, -0.09, z - 0.235, 1.116, 0.189, 2.737, DARK)
        b(-1.386, -0.195, z, 0.648, 0.108, 2.066, WHITE)
        opening(self, -1.386, 0.273, z + 0.519, 0.522, 1.463, 2, 3, WHITE)
        opening(self, -1.163, 0.167, z + 2.078, 1.052, 0.417, 2, 1, WHITE)
        b(-1.183, -0.267, z - 0.231, 1.398, 0.584, 0.254, STONE)
        b(0.0, -0.124, z + 2.568, w - 0.046, 0.293, 0.528, CREAM)
        logo(
            self, "ROYNON DANCEWEAR", -0.041, 0.286, z + 2.818, 4.326, 0.293, IRON, None
        )
        b(0, -0.157, z + 3.089, w + 0.066, 0.361, 0.113, IRON)
        b(w / 2 - 0.067, -0.169, z - 0.296, 0.093, 0.125, 3.423, IRON)

    def arch(self, x):
        b = self.box
        opening(self, x, 0.097, 4.919, 1.473, 2.11, 2, 1, WHITE)

        def point(j, r, d):
            t = math.pi * j / 11
            return (x + r * math.cos(t), d, 6.995 + 0.414 * r * math.sin(t))

        for j in range(11):
            self.poly(
                [
                    (x, -0.137, 6.986),
                    point(j, 0.739, -0.137),
                    point(j + 1, 0.739, -0.137),
                ],
                (65, 84, 94),
                "glass",
            )
            for r, s, c, y in [
                (0.711, 0.816, WHITE, -0.192),
                (0.816, 1.002, CREAM if j % 2 else RED, -0.162),
            ]:
                self.poly(
                    [
                        point(j, r, y),
                        point(j, s, y),
                        point(j + 1, s, y),
                        point(j + 1, r, y),
                    ],
                    c,
                    "paint",
                )
        b(x, -0.198, 4.786, 1.782, 0.252, 0.124, STONE)
        b(x, -0.209, 6.656, 1.457, 0.076, 0.084, WHITE)
        for j in range(12):

            def radial(n, r):
                t = math.pi * n / 12
                return (x + math.cos(t) * r, -0.246, 6.645 + math.sin(t) * r)

            self.poly(
                [
                    radial(j, 0.469),
                    radial(j, 0.534),
                    radial(j + 1, 0.534),
                    radial(j + 1, 0.469),
                ],
                WHITE,
                "paint",
            )
        for a in (-1, 1):
            b(x + a * 0.497, -0.218, 4.929, 0.073, 0.066, 1.761, WHITE)

    def store(self):
        b, w = self.box, self.width
        z = self.surface(0, -0.33) + 0.131
        for f, k in [(0, 8.825), (8.825, 16.514), (16.514, 23.123)]:
            prism(
                self,
                self.shape.intersection(sh.box(-15, f - 0.0001, 15, k)),
                -1.354,
                9.962,
                RED,
                "brick",
                1,
                (f + k) * 0.5,
                0.477,
                SLATE,
            )
        prism(
            self,
            self.shape.intersection(sh.box(-15, 23.123, 15, 38)),
            -1.354,
            9.167,
            RED,
            "brick",
            0,
            -2.735,
            0.539,
            SLATE,
        )
        b(0, 0.162, 7.238, w, 0.476, 1.544, RED, "brick")
        for sx in (-3.177, 3.177):
            b(sx, -0.096, z - 0.351, 6.113, 0.226, 3.63, (143, 107, 73))
            for i in range(44):
                b(sx, -0.224, z + 0.075 * i, 5.878, 0.042, 0.021, (94, 71, 51))
            b(sx, -0.158, 4.094, 6.139, 0.346, 0.556, (67, 56, 48))
            b(sx, -0.345, 4.111, 5.672, 0.046, 0.315, STONE)
            if sx > 0:
                logo(self, "ROYNON DANCE", sx, 0.393, 4.278, 2.294, 0.174, IRON, None)
            for off in (-1.974, 0, 1.974):
                self.arch(sx + off)
        for x in (-6.197, 0, 6.197):
            b(x, -0.201, z - 0.374, 0.298, 0.408, 4.188, IRON)
            for h, wid in [(4.056, 0.317), (4.205, 0.423), (4.391, 0.518)]:
                b(x, -0.264, h, wid, 0.528, 0.203, STONE)
        for x in (-6.174, -4.173, -2.203, 0, 2.203, 4.173, 6.174):
            for h in (5.512, 6.329, 6.937):
                b(x, -0.062, h, 0.416, 0.119, 0.127, CREAM)
            b(x, -0.153, 7.667, 0.194, 0.279, 1.048, STONE)
        for h in (5.527, 6.32, 7.315, 8.216):
            b(w / 2 + 0.011, 2.269, h, 0.094, 4.476, 0.149, CREAM)
        for h in (4.628, 7.634, 8.716):
            b(0, -0.134, h, w + 0.06, 0.482, 0.132, STONE)
            b(0, -0.192, h + 0.127, w + 0.117, 0.512, 0.072, DARK)
        for i in range(12):
            b((i - 5.5) * 1.035, -0.104, 7.928, 0.935, 0.134, 0.681, STONE)
        self.poly(
            [(-2.715, -0.243, 8.619), (2.715, -0.243, 8.619), (0, -0.243, 10.473)],
            RED,
            "brick",
        )
        b(0, -0.269, 8.485, 1.633, 0.286, 1.696, STONE)
        b(0, -0.408, 8.912, 0.891, 0.172, 0.983, RED)
        b(0, -0.213, 10.137, 1.975, 0.633, 0.286, STONE)
        b(0, -0.19, 10.385, 0.142, 0.156, 0.528, IRON)
        b(w / 2 - 0.075, -0.176, 4.615, 0.106, 0.116, 3.329, IRON)

    def east(self):
        flat = sh.box(-15, -1, -3.372, 17)
        prism(self, self.shape.intersection(flat), -1.37, 4.134, RED, "brick")
        self.hip(self.shape.difference(flat), 5.922, 7.932, RED, tile=SLATE)
        for x in (-6.228, -0.114, 5.993):
            opening(self, x, 0.132, 0.846, 4.883, 2.016, 5, 2, WHITE)
            self.box(x, -0.138, 2.976, 5.939, 0.324, 0.552, STONE)
            if x > -2:
                for dx in (-1.361, 1.361):
                    opening(self, x + dx, 0.124, 3.961, 1.612, 1.545, 2, 2, WHITE)
            self.box(x + 2.687, -0.131, -0.36, 0.144, 0.197, 3.875, IRON)


def build(m, key):
    s = REGISTER[key]
    obj = Shop(rows()[key], dict(s, door="white", wall="brick"))
    {"18": obj.store, "18A": obj.dancewear, "16": obj.east}[s["number"]]()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
