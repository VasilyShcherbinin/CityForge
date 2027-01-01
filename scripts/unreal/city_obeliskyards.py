"""Obelisk Road garden buildings, the corner house and residential returns."""

import json
from functools import cache
from pathlib import Path

import shapely as sh
from city_bryanston import REPORT, WHITE
from city_garnock import BRICK, BUFF, DARK, PALE, TILE, Villa
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/obeliskyards.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
ASH = (134, 134, 128)
GREY = (99, 102, 103)
BLUE = (168, 188, 190)
BLACK = (44, 44, 40)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Yard(Villa):
    def carriage(self):
        w, b = self.width, self.box
        z = self.surface(0, -0.249) + 0.055
        prism(
            self, self.shape, -0.937, 3.669, BUFF, "brick", 0, 0, 0.628, (117, 77, 57)
        )
        for sign in [-1, 1]:
            x = 0.683 * sign
            b(x, -0.075, z, 1.358, 0.164, 2.216, BLUE)
            for j in range(1, 10):
                b(
                    x + (j - 5) * 0.136,
                    -0.164,
                    z + 0.008,
                    0.012,
                    0.021,
                    2.195,
                    (138, 162, 163),
                )
            b(sign * 1.407, -0.134, z - 0.136, 0.113, 0.139, 2.427, PALE)
            b(sign * 0.065, -0.212, z + 0.888, 0.043, 0.097, 0.173, BLACK)
        b(0, -0.128, z + 2.195, 2.923, 0.193, 0.113, PALE)
        # Width at each upper corner follows the same pitch as the verge.
        for j in range(10):
            z0 = 2.411 + j * 0.117
            z1 = z0 + 0.107
            lower = (3.631 - z0) * w * 0.526 / 1.228
            upper = (3.631 - z1) * w * 0.526 / 1.228
            if not (0 < upper < lower <= w / 2 + 0.117):
                raise ValueError("Board outside garage gable")
            self.poly(
                [
                    (-lower, -0.148, z0),
                    (lower, -0.148, z0),
                    (upper, -0.148, z1),
                    (-upper, -0.148, z1),
                ],
                (168, 157, 135),
                "paint",
            )
        b(0, -0.154, 2.647, 0.741, 0.106, 0.583, GREY)
        for s in [-1, 1]:
            b(0.396 * s, -0.193, 2.594, 0.062, 0.067, 0.677, DARK)
            # Sloped front verge
            self.poly(
                [
                    (0, -0.179, 3.573),
                    (s * w * 0.526, -0.179, 2.345),
                    (s * w * 0.526, -0.179, 2.491),
                    (0, -0.179, 3.717),
                ],
                DARK,
                "paint",
            )
        b(1.636, -0.272, z - 0.155, 0.396, 0.539, 1.122, (54, 82, 94))
        b(1.636, -0.284, z + 0.962, 0.425, 0.583, 0.078, BLACK)

    def bay(self, n):
        b, w = self.box, self.width
        top, body, door, cap = {
            988: (2.271, ASH, PALE, GREY),
            992: (2.315, PALE, ASH, DARK),
            1037: (2.294, BRICK, ASH, PALE),
            1157: (2.423, BRICK, DARK, GREY),
            1159: (2.397, BUFF, PALE, ASH),
            1188: (2.464, BRICK, GREY, PALE),
            1194: (2.456, ASH, PALE, GREY),
            1263: (2.511, BUFF, ASH, DARK),
        }[n]
        prism(
            self,
            self.shape,
            -1.032,
            top - 0.032,
            body,
            "brick" if body in (BUFF, BRICK) else "paint",
            roof=GREY,
        )
        b(0, -0.063, top - 0.159, w + 0.054, 0.293, 0.176, cap)
        b(0, -0.135, top - 0.039, w + 0.101, 0.271, 0.066, DARK)
        z = min(top - 2.209, self.surface(0, -0.32) + 0.039)
        span = min(w - 0.411, 2.758)
        x = 0
        if n == 1159:
            x, span = -0.539, 0.822
            opening(self, 0.534, 0.098, 1.225, 0.753, 0.577, 2, 1, WHITE)
        b(x, -0.087, z - 0.132, span + 0.125, 0.187, top - z - 0.158, BLACK)
        b(x, -0.141, z - 0.074, span, 0.168, top - z - 0.298, door)
        for j in range(1, 10):
            b(x + (j - 5) * span * 0.099, -0.226, z, 0.019, 0.038, top - z - 0.415, cap)
        for s in [-1, 1]:
            b(
                x + s * (span + 0.059) * 0.5,
                -0.179,
                z - 0.171,
                0.073,
                0.132,
                top - z - 0.119,
                cap,
            )
        b(x, -0.259, z + 0.863, 0.193, 0.064, 0.058, BLACK)
        b(w / 2 - 0.061, -0.154, -0.432, 0.085, 0.09, top + 0.267, DARK)

    def lights(self, x, y, w, z=0.894):
        for f in (z, z + 2.784):
            opening(self, x, 0.129 - y, f, w, 1.356, 3, 2, WHITE)
            self.box(x, y - 0.181, f - 0.088, w + 0.145, 0.218, 0.094, PALE)

    def doorcase(self, x):
        z = self.surface(x, -0.344) + 0.141
        self.box(x, -0.084, z, 1.149, 0.206, 2.365, WHITE)
        self.box(x, -0.192, z, 0.901, 0.147, 2.039, DARK)
        opening(self, x, 0.324, z + 1.173, 0.683, 0.678, 2, 1, WHITE)
        self.box(x, -0.274, z - 0.196, 1.397, 0.623, 0.222, ASH)

    def flats(self):
        projection = self.shape.intersection(sh.box(-3, -1, 3, 3.129))
        prism(self, projection, -1.216, 3.352, WHITE)
        self.hip(
            self.shape.intersection(sh.box(-3, 3.129, 14, 13.937)),
            6.478,
            9.277,
            PALE,
            "paint",
        )
        self.hip(
            self.shape.intersection(sh.box(-3, 13.937, 14, 24)),
            5.443,
            7.787,
            WHITE,
            "paint",
        )
        self.doorcase(0.588)
        opening(self, -1.136, 0.118, 0.902, 1.684, 1.317, 3, 2, WHITE)
        for x in (4.774, 7.461, 10.816):
            self.lights(x, 3.144, 1.688)
        for x in (-1.412, 1.503):
            opening(self, x, -3.009, 4.374, 1.26, 1.539, 2, 2, WHITE)
        self.box(-2.891, 1.535, -0.572, 0.113, 0.134, 3.772, BLACK)
        self.box(-2.917, 4.178, -0.313, 0.121, 0.142, 6.529, BLACK)

    def semi(self):
        prism(self, self.shape, -1.371, 7.927, BRICK, "brick", 1, 5.44, 0.373, TILE)
        self.lights(0.844, 0, 1.858)
        self.doorcase(-1.341)
        opening(self, -1.314, 0.117, 3.851, 0.838, 1.015, 1, 2, WHITE)
        self.box(0, -0.133, 5.719, self.width + 0.046, 0.306, 0.238, WHITE)

    def oak(self):
        prism(self, self.shape, -1.083, 7.161, BUFF, "brick", 1, 2.572, 0.323, TILE)
        for x in (-3.313, -1.563, 3.19):
            self.lights(x, 0, 1.215 if x < 0 else 1.778)
        self.doorcase(0.618)
        opening(self, 0.618, 0.087, 3.926, 0.984, 1.165, 2, 2, WHITE)
        self.box(0, -0.132, 6.159, self.width + 0.026, 0.311, 0.164, DARK)
        for y in (2.412, 6.762):
            self.box(4.903, y, 0.975, 0.126, 1.052, 1.332, WHITE)
            self.box(4.969, y, 1.052, 0.053, 0.893, 1.153, GREY, "glass")


def build(m, key):
    s = REGISTER[key]
    n = int(s["plot"])
    o = Yard(rows()[key], dict(s, door="white", wall="brick"))
    methods = {1185: o.carriage, 1165: o.oak, 1111: o.semi, 1026: o.flats}
    if n in methods:
        methods[n]()
    else:
        o.bay(n)
    for role, parts in o.parts.items():
        m.parts[role].extend(parts)
