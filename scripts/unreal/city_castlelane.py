"""Lansdowne House and the distinct two-storey red office. MSH2036 blocks A and C."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/castlelane.json").read_bytes())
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


class Lane(Row):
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

    def porch(self, x):
        from precinct_north import rod

        self.box(x, -0.121, -0.28, 1.792, 0.249, 3.109, CHAR, "paint")
        self.box(x, -0.187, -0.134, 1.386, 0.141, 2.497, (96, 86, 74), "paint")
        for s in (-1, 1):
            for j in range(3):
                self.panel(
                    x + s * 0.301, 0.274, 0.173 + j * 0.706, 0.488, 0.582, (68, 72, 68)
                )
            u = x + s * 0.881
            self.lathe(
                u,
                -0.274,
                [
                    (0.188, 0.051),
                    (0.181, 0.188),
                    (0.139, 0.237),
                    (0.112, 2.813),
                    (0.163, 2.901),
                ],
                PALE,
                12,
            )
            self.box(u, -0.293, -0.307, 0.4, 0.453, 0.511, FACING, "ashlar")
            self.box(u, -0.294, 2.897, 0.415, 0.483, 0.153, FACING, "ashlar")
            rod(
                self,
                (x, -0.37, 3.626),
                (x + s * 1.255, -0.37, 3.163),
                0.094,
                PALE,
                7,
                "ashlar",
            )
        self.box(x, -0.24, 3.011, 2.398, 0.552, 0.175, PALE, "ashlar")
        self.poly(
            [
                (x - 1.102, -0.288, 3.153),
                (x + 1.102, -0.288, 3.153),
                (x, -0.288, 3.572),
            ],
            WHITE,
            "ashlar",
        )
        for a, b in pairwise(np.linspace(0, math.pi, 13)):

            def top(t):
                return (x + 0.657 * math.cos(t), -0.303, 2.379 + 0.511 * math.sin(t))

            self.poly([(x, -0.313, 2.379), top(a), top(b)], GLASS, "glass")
            rod(self, top(a), top(b), 0.056, WHITE, 5, "paint")
        self.box(x, -0.351, 2.251, 1.372, 0.128, 0.108, FACING, "paint")
        self.box(x - 0.139, -0.293, 1.089, 0.374, 0.047, 0.061, WARM, "paint")

    def area(self, a, b):
        from match_castle import rail

        rail(self, a, b, 0.213, 0.755)
        self.box(
            (a + b) / 2, -0.695, -0.645, b - a, 0.424, 0.877, (93, 78, 61), "ashlar"
        )
        for x in np.linspace(a, b, round((b - a) * 6) + 1):
            # The cap is part of the existing spear line.
            self.poly(
                [
                    (x - 0.047, -0.755, 1.167),
                    (x + 0.047, -0.755, 1.167),
                    (x, -0.755, 1.313),
                ],
                CHAR,
                "paint",
            )
        for x in [a, b]:
            self.box(x, -0.755, 0.183, 0.066, 0.069, 1.128, INK, "paint")
            self.box(x, -0.755, 1.296, 0.108, 0.124, 0.075, INK, "paint")

    def lansdowne(self):
        from match_castle import sash

        w = self.w
        p = self.plan
        brick = (127, 68, 55)
        grey = (96, 88, 78)
        # The front setback stays inside the older solid rail envelope.
        prism(
            self,
            p.intersection(sh.box(-1, 0.893, 20, 8.652)),
            -1.142,
            12.783,
            brick,
            "brick",
            axis=1,
            ridge=4.576,
            rise=0.492,
            roof=SLATE,
        )
        prism(
            self,
            p.intersection(sh.box(-1, 8.652, 6.246, 15)),
            -1.365,
            5.849,
            brick,
            "brick",
            roof=PITCH,
        )
        prism(
            self,
            p.intersection(sh.box(6.246, 8.652, 20, 17.915)),
            -1.354,
            8.287,
            brick,
            "brick",
            axis=0,
            ridge=12.375,
            rise=0.329,
            roof=SLATE,
        )
        prism(
            self,
            p.intersection(sh.box(6.246, 17.915, 20, 25)),
            -1.177,
            6.946,
            (143, 86, 58),
            "brick",
            axis=1,
            ridge=20.81,
            rise=0.48,
            roof=SLATE,
        )
        self.angles.append((0, 0, 0.893))
        for z, h, d, c in (
            (0.792, 0.139, 0.197, grey),
            (3.709, 0.172, 0.149, grey),
            (3.902, 0.174, 0.253, grey),
            (7.426, 0.19, 0.124, grey),
            (7.603, 0.074, 0.183, SLATE),
            (10.672, 0.237, 0.183, grey),
            (10.876, 0.107, 0.275, PALE),
            (10.946, 0.45, 0.081, FACING),
            (11.351, 0.095, 0.271, WHITE),
        ):
            self.box(w / 2, -d / 2, z, w, d + 0.044, h, c, "ashlar")
        for i, x in enumerate(np.linspace(1.516, w - 1.413, 6)):
            for j, (z, height) in enumerate(
                [(1.064, 2.106), (4.711, 2.185), (8.404, 1.587)]
            ):
                if i == 2 and j == 0:
                    self.porch(x)
                    self.area(0.21, x - 1.213)
                    self.area(x + 1.222, w - 0.119)
                    continue
                sash(self, x, z, 1.258, height, 0.139, 2, 2)
                self.box(
                    x, -0.103, z + height, 1.573, 0.235, 0.193, (150, 83, 63), "brick"
                )
                for a in (-0.651, 0.651):
                    self.box(
                        x + a,
                        -0.086,
                        z - 0.019,
                        0.082,
                        0.213,
                        height + 0.043,
                        WARM,
                        "ashlar",
                    )
        for x in (0.119, w - 0.221):
            self.box(x, -0.163, -0.345, 0.117, 0.119, 11.097, INK, "paint")
        self.angles.pop()
        width = self.face(2)
        for x in np.linspace(1, width - 1, 3):
            for z in (0.73, 3.644):
                sash(self, x, z, 0.938, 1.181, 0.094, 2, 2)
        self.angles.pop()
        width = self.face(1)
        for x in np.linspace(1, width - 1, 4):
            for z in (0.714, 3.136):
                sash(self, x, z, 0.913, 1.261, 0.114, 2, 2)
        self.angles.pop()

    def office(self):
        from match_castle import sash

        red = (133, 63, 45)
        stone = (148, 132, 111)
        prism(
            self,
            self.plan.intersection(sh.box(-1, -1, 10, 7.338)),
            -1.26,
            7.224,
            red,
            "brick",
        )
        prism(
            self,
            self.plan.intersection(sh.box(-1, 7.338, 10, 12)),
            -1.182,
            6.128,
            (156, 89, 63),
            "brick",
        )
        for i in (5, 0, 1):
            w = self.face(i)
            for z, d, h, c in (
                (0.241, 0.166, 0.15, BROWN),
                (0.915, 0.234, 0.108, PALE),
                (3.506, 0.19, 0.112, TEAK),
                (3.614, 0.222, 0.109, red),
                (3.731, 0.199, 0.438, stone),
                (4.152, 0.235, 0.093, FACING),
                (4.445, 0.218, 0.105, stone),
                (6.96, 0.227, 0.117, BROWN),
                (7.123, 0.168, 0.277, red),
                (7.365, 0.221, 0.102, SLATE),
            ):
                self.box(
                    w / 2,
                    -d / 2,
                    z,
                    w + 0.037,
                    d + 0.043,
                    h,
                    c,
                    "brick" if c == red else "ashlar",
                )
            if i != 0:
                step = w / 3
                for j in range(3):
                    x = (j + 0.5) * step
                    for z, h, c in ((1.047, 2.061, stone), (4.623, 1.853, PALE)):
                        for u in (-1, 1):
                            sash(self, x + 0.474 * u, z, 0.779, h, 0.147, 1, 2)
                        self.box(x, -0.137, z, 0.174, 0.298, h + 0.042, red, "brick")
                        self.box(x, -0.101, z + h, 1.978, 0.251, 0.193, c, "ashlar")
                for x in np.linspace(0.144, w - 0.144, 4):
                    for z, h in ((-0.284, 3.439), (4.236, 2.289)):
                        self.box(x, -0.106, z, 0.266, 0.319, h, red, "brick")
                        self.box(x, -0.184, z + h, 0.345, 0.345, 0.276, stone, "ashlar")
                        self.box(
                            x, -0.191, z + h + 0.25, 0.464, 0.394, 0.077, PALE, "ashlar"
                        )
                for i2 in range(26):
                    self.box(
                        w * (i2 + 0.5) / 26,
                        -0.119,
                        6.738,
                        0.142,
                        0.35,
                        0.226,
                        TEAK,
                        "brick",
                    )
            self.angles.pop()
        w = self.face(2)
        self.box(w * 0.5, -0.056, -0.497, 1.568, 0.138, 2.937, (124, 68, 49), "brick")
        self.box(w * 0.5, -0.139, 2.411, 1.759, 0.301, 0.171, stone, "ashlar")
        self.angles.pop()
        w = self.face(3)
        for x in (1.426, w - 1.289):
            for z in (1.053, 3.951):
                self.light(x, z, 1.147, 1.38, 0.127, PALE, 2)
        self.angles.pop()


def build(m, key):
    site = Lane(rows()[key], REGISTER[key])
    if site.n == "2781":
        site.lansdowne()
    else:
        site.office()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
