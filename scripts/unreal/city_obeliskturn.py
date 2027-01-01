"""10 Obelisk Road on the corner of Garnock Road."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import REPORT, WHITE
from port_harbour import opening

REGISTER = json.loads(Path("studies/city-pass/obeliskturn.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BRICK = (141, 83, 57)
DARK = (62, 56, 51)
PALE = (214, 207, 187)
TILE = (96, 78, 63)
DASH = (169, 143, 110)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


import shapely as sh
from city_garnock import Villa

CREAM = (222, 210, 182)


class Corner(Villa):
    def sash(self, x, z, w, h):
        opening(self, x, 0.095, z, w, h, 2, 2, WHITE)
        self.box(x, -0.201, z - 0.089, w + 0.162, 0.206, 0.078, WHITE)
        self.box(x, -0.113, z + h + 0.059, w + 0.182, 0.191, 0.102, WHITE)

    def draw(self):
        b, z, w = self.box, self.base, self.width
        cut = sh.box(-7, -1, 7, 5.336)
        self.hip(self.shape.intersection(cut), 6.228, 7.552, CREAM, "paint")
        self.hip(self.shape.difference(cut), 6.228, 7.552, CREAM, "paint")
        b(0, -0.033, z - 0.613, w, 0.143, 0.809, DARK)
        for f in (-1, 1):
            x = f * 3.671
            self.sash(x, z + 0.762, 1.972, 1.827)
            for t in (-1, 1):
                b(x + t * 0.965, -0.085, z + 3.734, 0.119, 0.185, 1.893, PALE)
                b(x, -0.091, z + 4.675 + t * 0.935, 2.096, 0.202, 0.121, WHITE)
            b(x, -0.071, z + 3.782, 1.813, 0.153, 1.79, (209, 195, 169))
        self.sash(0, z + 3.726, 1.148, 1.896)
        self.entry(0, 0, 1.783, z, False)
        for f in (-1, 1):
            b(f * 1.067, -0.145, z - 0.259, 0.254, 0.343, 2.979, CREAM)
            b(f * 0.858, -0.168, z - 0.291, 0.111, 0.275, 2.786, WHITE)
        b(0, -0.126, z + 2.341, 2.452, 0.428, 0.339, WHITE)
        b(0, -0.244, z + 2.657, 2.559, 0.441, 0.118, PALE)
        b(0, -0.18, z + 2.131, 1.793, 0.153, 0.234, DARK, "glass")
        b(-4.914, -0.15, z - 0.312, 0.104, 0.135, 6.446, DARK)
        self.angles.append((math.pi / 2, w / 2, 5.077))
        b(0, -0.075, z - 0.616, 10.073, 0.139, 0.809, DARK)
        for f in [-1, 1]:
            for l in [z + 0.862, z + 3.719]:
                self.sash(f * 2.362, l, 1.089, 1.699)
        self.angles.pop()
        for left, right in [(-5.915, -0.714), (0.714, 7.83)]:
            cx = (left + right) * 0.5
            b(
                cx,
                -1.976,
                self.surface(cx, -1.976) - 0.58,
                right - left,
                0.219,
                1.462,
                (139, 103, 69),
                "brick",
            )
            for px in [left, right]:
                b(
                    px,
                    -1.976,
                    self.surface(px, -1.976) - 0.493,
                    0.316,
                    0.284,
                    1.551,
                    (133, 95, 62),
                    "brick",
                )
        b(7.819, 3.974, z - 0.633, 0.236, 11.824, 1.456, (139, 103, 69), "brick")
        for px in [4.315, -3.625]:
            g = self.surface(px, -2.273)
            b(px, -2.274, g - 0.237, 0.084, 0.077, 3.077, DARK)
        g = self.surface(4.315, -2.273)
        b(4.315, -2.335, g + 2.104, 0.701, 0.048, 0.779, WHITE)
        b(4.315, -2.363, g + 2.134, 0.647, 0.024, 0.724, (34, 65, 124))
        b(4.315, -2.38, g + 2.182, 0.113, 0.021, 0.446, WHITE)
        b(4.315, -2.393, g + 2.632, 0.472, 0.031, 0.133, (166, 45, 34))
        b(6.743, -2.191, g + 0.464, 1.648, 0.075, 0.325, WHITE)
        for px in (6.116, 7.385):
            b(px, -2.133, g - 0.432, 0.09, 0.094, 1.164, DARK)


def build(m, key):
    obj = Corner(rows()[key], dict(REGISTER[key], wall="cream", door="white"))
    obj.draw()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
