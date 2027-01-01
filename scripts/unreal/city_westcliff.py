"""Surveyed Westcliff Mews roof steps and returns. Openings are provisional."""

import json
from functools import cache
from pathlib import Path

import shapely as sh
from city_bryanston import REPORT, WHITE
from city_garnock import BRICK, DARK, PALE, TILE, Villa
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/westcliff.json").read_bytes())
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


class Court(Villa):
    def unit(self, x, w, side, shade, back, shift=0):
        b = self.box
        door = x + side * (w * 0.5 - 0.893)
        main = x - side * 0.776
        z = self.surface(door, -0.42) + 0.169
        b(door, shift - 0.076, z - 0.081, 1.175, 0.193, 2.367, WHITE)
        b(door, shift - 0.172, z, 0.931, 0.113, 2.086, shade)
        opening(self, door, 0.255 - shift, z + 1.201, 0.576, 0.662, 2, 1, WHITE)
        b(door, shift - 0.351, z + 2.317, 1.529, 0.773, 0.163, DARK)
        b(door, shift - 0.274, z - 0.212, 1.284, 0.634, 0.239, ASH)
        for dx in (-0.539, 0.539):
            b(door + dx, shift - 0.195, z + 1.91, 0.071, 0.199, 0.441, WHITE)
        for cx, wide, h in [
            (main, min(2.17, w - 2.28), 0.879),
            (main, 1.512, 3.481),
            (door, 0.816, 3.662),
        ]:
            opening(
                self,
                cx,
                0.106 - shift,
                h,
                wide,
                1.278,
                3 if wide > 1.45 else 2,
                2,
                WHITE,
            )
            b(cx, shift - 0.103, h - 0.102, wide + 0.134, 0.198, 0.105, PALE)
        for h in (0.789, 3.553):
            b(x, back + 0.086, h, 2.136, 0.169, 1.312, WHITE)
            for dx in [-1, 1]:
                b(
                    x + dx * 0.496,
                    back + 0.173,
                    h + 0.079,
                    0.951,
                    0.044,
                    1.149,
                    (83, 98, 104),
                    "glass",
                )

    def end(self, east):
        # Terminate only the free end of the roof. Keep the full-height party edge.
        l, _, r, back = self.shape.bounds
        e = 5.132
        top = 8.524
        prism(self, self.shape, -1.132, e, BRICK, "brick", roof=TILE)
        p, q = (l + 0.012, r - 4.271) if not east else (l + 0.624, r - 0.013)
        a, c, d, g = (
            (l, -0.182, e),
            (r, -0.182, e),
            (r, back + 0.183, e),
            (l, back + 0.183, e),
        )
        p, q = (p, back * 0.5, top), (q, back * 0.5, top)
        if east:
            p = (l + 4.197, back * 0.5, top)
        for plane in [[a, c, q, p], [c, d, q], [d, g, p, q], [g, a, p]]:
            self.poly(plane, TILE, "tile")

    def house(self, n):
        w = self.width
        if n in (10, 16):
            self.end(n == 10)
        else:
            depth = self.shape.bounds[3]
            prism(
                self,
                self.shape,
                -1.253,
                8.487,
                BRICK,
                "brick",
                1,
                depth * 0.5,
                6.72 / depth,
                TILE,
            )
        self.box(0, -0.121, 4.964, w - 0.014, 0.283, 0.192, PALE)
        self.box(0, -0.215, 5.102, w - 0.013, 0.183, 0.078, DARK)
        self.unit(
            0,
            w,
            self.side,
            {12: (55, 78, 80), 14: (41, 62, 83), 15: (120, 64, 52)}.get(n, DARK),
            self.shape.bounds[3],
        )
        self.box(
            self.side * (w * 0.5 - 0.093), -0.142, -0.373, 0.083, 0.087, 5.418, DARK
        )

    def west(self):
        self.hip(self.shape, 5.172, 8.253, BRICK)
        for i, x in enumerate((-2.139, 2.053, 6.263, 10.518)):
            self.unit(
                x, 4.185, -1 if i % 2 == 0 else 1, DARK, 9.165, 0 if i < 2 else 0.137
            )
        self.box(5.186, -0.799, 1.112, 0.976, 0.167, 1.261, WHITE)
        self.box(5.186, -0.907, 1.232, 0.783, 0.084, 1.019, GREY, "glass")

    def court(self):
        wing = sh.box(-16, -1, -0.284, 15)
        self.hip(self.shape.intersection(wing), 7.713, 10.558, BRICK)
        self.hip(self.shape.difference(wing), 7.709, 10.039, BRICK)
        for i, x in enumerate((-8.462, -5.809, -2.274, 1.812, 5.022, 8.487)):
            for f in range(3):
                z = 0.816 + f * 2.497
                if i == 2 and f == 0:
                    opening(self, x, 0.147, 0.102, 2.134, 2.195, 3, 2, DARK)
                    self.box(x, -0.543, 2.317, 2.743, 1.245, 0.179, PALE)
                else:
                    opening(self, x, 0.132, z, 1.773, 1.274, 3, 2, WHITE)
                    self.box(x, -0.137, z - 0.083, 1.924, 0.192, 0.096, PALE)
                back = 13.648 if i < 3 else 8.714
                self.box(x, back + 0.017, z, 1.701, 0.152, 1.203, WHITE)
                self.box(x, back + 0.107, z + 0.077, 1.497, 0.044, 1.042, GREY, "glass")
                for side in (-1, 1):
                    self.box(
                        side * 10.494,
                        3.82 + i * 0.59,
                        z,
                        0.129,
                        0.323,
                        1.119,
                        GREY,
                        "glass",
                    )
        for x in (-10.276, -0.376, 10.219):
            self.box(x, -0.125, -0.424, 0.117, 0.114, 8.019, DARK)


def build(m, key):
    s = REGISTER[key]
    o = Court(rows()[key], dict(s, door="white", wall="brick"))
    if s["plot"] == "1714":
        o.west()
    elif s["plot"] == "1634":
        o.court()
    else:
        o.house(int(s["number"]))
    for role, parts in o.parts.items():
        m.parts[role].extend(parts)
