"""Guest houses and adjoining terraces on The Polygon.

Use the unaltered footprint and the local 1 m roof sections. A separate
register identifies photo coverage, including ambiguous neighbouring views.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    COLOURS,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
)
from city_college import College, frame
from city_northbrook import Northbrook
from city_northumberland import Northumberland
from precinct_north import logo
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/polygon.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
INK = (44, 46, 53)
BLUE = (31, 52, 87)
PORT = (134, 56, 47)
PALE = (196, 184, 161)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class PolygonStreet(Northumberland):
    def __init__(self, row, spec):
        self.number = n = spec["unit"]
        self.kind = spec["type"]
        self.origin, self.u, self.v, self.q = frame(row, "Polygon")
        Site.__init__(
            self, *self.origin, row["ground"], math.atan2(self.u[1], self.u[0])
        )
        self.shape = sh.Polygon(self.q)
        self.wall, self.panel, self.door = [COLOURS[c] for c in spec["finish"]]
        if n == "24-26":
            self.wall = (40, 78, 136)
        self.role = (
            "brick"
            if spec["finish"][0] not in ("white", "cream", "pale", "grey", "blue")
            else "paint"
        )
        self.frame = FRAME
        self.tile = TILES if spec["tiles"] == "red" else SLATE
        self.hand = 1 if spec["door"] == "right" else -1
        self.depth = self.shape.bounds[3]
        edge = self.q[self.q[:, 1] < 0.356, 0]
        self.x = (edge.max() + edge.min()) / 2
        self.w = np.ptp(edge)
        self.base = max(0.097, self.surface(self.x, -0.426) + 0.184)
        if n in ("21", "23", "25", "27"):
            self.base += 0.179
        self.high, self.peak, self.pitch, self.cut, *self.extensions = spec["section"]
        self.eave = self.high - self.pitch * self.peak
        self.tail = []
        start = self.cut
        for end, h in self.extensions:
            stop = self.depth if not end else end
            self.tail.append((start, stop, h))
            start = stop

    def shell(self):
        if self.number not in ("26-22", "38-42", "50", "24-26"):
            Northbrook.shell(self)
            return
        head = self.shape.intersection(sh.box(-32, -1, 32, self.cut))
        if self.number == "38-42":
            bridge = head.intersection(sh.box(1.163, -1, 4.371, self.cut))
            prism(
                self,
                bridge,
                3.289,
                self.high,
                self.wall,
                self.role,
                1,
                self.peak,
                self.pitch,
                self.tile,
            )
            head = head.difference(bridge)
            self.box(2.762, 6.163, 3.195, 3.254, 7.947, 0.128, IVORY)
        if self.number == "24-26":
            # Cross ridge over the left gable. The room behind the low
            # white porch has a separate roof parallel to the street.
            gable = head.intersection(sh.box(-7, -1, -1.864, self.cut))
            prism(
                self,
                gable,
                -1.237,
                10.335,
                self.wall,
                self.role,
                0,
                -3.814,
                0.638,
                self.tile,
            )
            head = head.difference(gable)
        if self.number == "26-22":
            # An alley-side two storey wing continues beside the hall roof.
            wide = head.intersection(sh.box(-2, -1, 12, self.cut))
            prism(
                self,
                wide,
                -1.237,
                9.599,
                self.wall,
                self.role,
                1,
                8.513,
                0.583,
                self.tile,
            )
            head = head.difference(wide)
        prism(
            self,
            head,
            -1.237,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        for y, end, h in self.tail:
            part = self.shape.intersection(sh.box(-32, y, 32, end))
            if self.number == "26-22" and y == self.cut:
                wing = part.intersection(sh.box(-16, y, -9.082, end))
                prism(self, wing, -1.23, 7.238, self.wall, self.role, roof=SLATE)
                part = part.difference(wing)
            prism(self, part, -1.237, h, self.wall, self.role, roof=SLATE)
        for a, b in pairwise(self.q):
            if a[0] - b[0] > 2.52 and a[1] > 5.36:
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                self.light(0, 0.041, 0.748, 1.593, 1.379)
                self.angles.pop()

    def sash(self, x, z, w, h, d=0.047, div=1):
        self.light(x, d, z, w, h, div)
        self.box(x, -d - 0.094, z + h * 0.493, w, 0.08, 0.062, self.frame)
        self.box(x, -d - 0.033, z + h + 0.021, w + 0.179, 0.191, 0.119, self.panel)

    def wheelies(self, x, y=-2.483, count=2):
        for i in range(count):
            u = x + (i - 0.5 * (count - 1)) * 0.608
            h = self.surface(u, y)
            self.box(u, y, h + 0.084, 0.493, 0.549, 0.823, (50, 79, 51))
            self.box(
                u,
                y,
                h + 0.92,
                0.541,
                0.621,
                0.065,
                (50, 77, 68) if i % 2 else (54, 83, 129),
            )
            for j in (-1, 1):
                self.box(u + j * 0.218, y + 0.154, h - 0.022, 0.09, 0.169, 0.184, INK)

    def rail(self, x, y, width, z):
        for dx in np.linspace(-width / 2, width / 2, round(width / 0.149)):
            self.box(x + dx, y, z, 0.03, 0.03, 0.85, INK)
        for h in (0.096, 0.74):
            self.box(x, y, z + h, width + 0.06, 0.056, 0.053, INK)

    def hedge(self, x, y, width):
        ground = self.surface(x, y)
        for i in range(7):
            dx = width * (i - 3) / 7
            r = width / 9.54
            self.lathe(
                x + dx,
                y + 0.039 * (i % 2),
                [
                    (r * 0.4, ground - 0.083),
                    (r, ground + 0.156),
                    (r, ground + 0.894 + 0.043 * (i % 3)),
                    (0.05, ground + 1.046 + 0.047 * (i % 3)),
                ],
                (64, 85 + 5 * (i % 4), 45),
                8,
            )

    def regency(self):
        # The three linked facades share pilasters and balconies. The
        # adjacent broader, hipped end has a separate verandah and stair.
        n = self.number
        b = self.box
        x = self.x
        z = self.base
        w = self.w
        self.panel = IVORY
        cap = 9.137 if n == "21" else 10.229
        b(x, -0.13, cap - 0.156, w, 0.291, 1.287, IVORY)
        b(x, -0.204, cap + 1.065, w + 0.018, 0.403, 0.184, WHITE)
        for s in (-1, 1):
            u = x + s * (w / 2 - 0.114)
            b(u, -0.109, z, 0.244, 0.224, cap - z, IVORY)
            for j in range(3):
                b(
                    u,
                    -0.148,
                    cap - 0.45 + j * 0.095,
                    0.269 + 0.117 * j,
                    0.251 + 0.068 * j,
                    0.092,
                    WHITE,
                )
        if n == "21":
            self.portal(x, False)
            for s in (-1, 1):
                self.sash(x + s * 3.014, z + 0.286, 1.292, 2.233, 0.063, 2)
                b(x + s * 1.787, -1.34, -0.268, 0.09, 0.09, z + 3.675, INK)
            for j in (-1, 0, 1):
                self.sash(x + j * 3.014, 5.147, 1.32, 2.474, 0.057, 2)
            self.poly(
                [
                    (x + dx, y, h)
                    for dx, y, h in [
                        (-5.107, -1.704, 3.367),
                        (5.107, -1.704, 3.367),
                        (5.107, 0.176, 4.209),
                        (-5.107, 0.176, 4.209),
                    ]
                ],
                SLATE,
                "tile",
            )
            for j in range(3):
                b(
                    x,
                    -0.456 - 0.345 * j,
                    z - 0.803,
                    1.502,
                    0.409,
                    0.774 - 0.134 * j,
                    ASH,
                    "stone",
                )
            for s in (-1, 1):
                self.hedge(x + s * 2.678, -2.806, 3.214)
            return
        dx = x + 1.754
        u = x - 0.793
        b(x, -0.058, -0.291, w, 0.131, 3.582, IVORY, "ashlar")
        for i in range(7):
            b(x, -0.134, z + 0.213 + 0.409 * i, w, 0.023, 0.018, ASH)
        self.portal(dx, True)
        self.sash(u, z + 0.503, 1.591, 1.806, 0.196, 2)
        self.sash(u, 3.753, 2.743, 2.825, 0.144, 3)
        self.sash(u, 7.953, 1.319, 1.629, 0.071, 2)
        b(u, -0.304, 6.697, 3.306, 0.632, 0.161, WHITE)
        for off in (-1.356, -0.624, 0.624, 1.356):
            b(u + off, -0.351, 3.641, 0.124, 0.154, 3.017, IVORY)
            b(u + off, -0.371, 6.438, 0.195, 0.187, 0.197, WHITE)
        b(u, -0.446, 3.418, 3.318, 0.919, 0.171, ASH, "ashlar")
        self.rail(u, -0.839, 3.103, 3.568)
        self.hedge(u, -3.512, 3.669)
        self.rail(dx - 0.875, -2.107, 1.353, self.surface(dx - 0.875, -2.107))
        if n == "25":
            self.wheelies(u, -1.722, 3)
        if n == "27":
            self.angles.append((math.pi / 2, -2.452, -2.016))
            self.hedge(0, 0, 2.627)
            self.angles.pop()

    def two_storey_bay(self, x, w=2.963, cone=False):
        n = self.number
        b = self.box
        z = self.base
        h = {"2": 6.637, "26-22": 7.042}.get(n, self.eave)
        bay = np.array([(-0.5, 0.032), (-0.288, -0.864), (0.288, -0.864), (0.5, 0.032)])
        bay[:, 0] *= w
        for i, (a, c) in enumerate(pairwise(bay)):
            span = np.linalg.norm(c - a)
            self.angles.append(
                (math.atan2(*(c - a)[::-1]), x + (a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
            )
            b(0, 0.032, -0.632, span + 0.127, 0.172, h + 0.669, self.wall, self.role)
            if n in ("36", "38-42"):
                for side in (-1, 1):
                    b(
                        side * (span / 2 - 0.047),
                        -0.103,
                        0.135,
                        0.132,
                        0.193,
                        h - 0.328,
                        PORT,
                        "paint",
                    )
            for level in (0, 1):
                offset = level * (h - 0.3) * 0.497
                top = h * 0.389 - 0.403
                self.sash(
                    0, z + 0.458 + offset, span - 0.207, top, 0.103, 1 if i != 1 else 2
                )
                b(0, -0.095, z + 0.231 + offset, span + 0.136, 0.299, 0.157, self.panel)
            b(0, -0.138, h - 0.117, span + 0.212, 0.359, 0.159, IVORY)
            if n == "37":
                b(0, -0.114, h * 0.463, span * 0.812, 0.118, 0.415, IVORY)
            if n in ("29", "31"):
                for k in range(4):
                    b(
                        (k - 1.5) * span / 4,
                        -0.131,
                        h - 0.358,
                        0.101,
                        0.219,
                        0.244,
                        PALE,
                    )
            self.angles.pop()
        if cone:
            self.lathe(
                x,
                -0.073,
                [(w * 0.584, h), (w * 0.453, h + 0.747), (0.036, h + 3.337)],
                TILES,
                10,
            )
            self.pole(x, -0.073, 0.044, h + 3.241, h + 3.869, INK)
        else:
            for a, c in pairwise(bay):
                self.poly(
                    [
                        (x + a[0] * 1.066, a[1] - 0.137, h + 0.032),
                        (x + c[0] * 1.066, c[1] - 0.137, h + 0.032),
                        (x, 1.245, h + 0.978),
                    ],
                    self.tile,
                    "tile",
                )

    def dormer(self, x, y, z, w):
        self.box(x, y + 0.873, z - 0.254, w, 1.846, 1.796, self.wall, self.role)
        self.angles.append((0, x, y))
        self.sash(0, z, w - 0.387, 1.237, 0.114, 1)
        self.angles.append((0, 0, 0.745))
        College.gable(self, 0, w + 0.21, z + 1.522, z + 2.195, self.wall, WHITE, -1)
        self.angles.pop()
        self.angles.pop()

    def lodging(self):
        n = self.number
        b = self.box
        x = self.x
        w = self.w
        if n == "8-10":
            green = (28, 80, 68)
            self.portal(-0.607, False)
            for s in (-1, 1):
                u = s * 3.594
                if s < 0:
                    self.two_storey_bay(u, 2.934)
                else:
                    b(u, -0.374, -0.628, 3.146, 0.768, 7.351, WHITE)
                    College.gable(self, u, 3.45, 6.591, 8.796, WHITE, INK, 0)
                for j in range(2):
                    h = 0.762 + 3.267 * j
                    if s > 0:
                        self.sash(u, h, 1.921, 1.843, 0.801, 2)
                    for dx in (-1.132, 1.132):
                        b(u + dx, -0.947, h, 0.249, 0.113, 1.847, green)
                    self.leaded(u, 1.112, h + 0.073, 1.581, 1.661)
                self.sash(s * 1.176, 4.427, 0.681, 1.054)
                b(s * 2.961, -2.172, -0.317, 4.351, 0.246, 1.223, HEATH, "brick")
                for i in range(5):
                    b(
                        s * 2.964 + 0.111 * i,
                        -2.298,
                        0.446 + 0.098 * (2 - abs(i - 2)),
                        0.103,
                        0.037,
                        0.159,
                        PORT,
                    )
            b(0, -0.524, 2.451, 4.263, 1.336, 0.961, green)
            logo(self, "POLYGON VILLAS", 0, 1.217, 3.031, 3.691, 0.41, IVORY, green)
            return
        if n in ("29", "33-35", "37"):
            if n == "37":
                self.door = BLUE
            self.portal(x, False)
            for s in (-1, 1):
                u = x + s * w * 0.299
                self.two_storey_bay(u, 2.911, n == "29" and s == 1)
                if n == "33-35":
                    self.sash(x + s * 0.832, 3.832, 0.779, 1.638)
                if n == "29":
                    self.dormer(x + s * 1.516, 0.242, self.eave + 0.061, 1.305)
            if n == "33-35":
                b(x, -0.529, 2.709, 4.118, 1.293, 0.711, IVORY)
                logo(self, "CLAREMONT", x, 1.185, 3.396, 3.749, 0.643, INK, IVORY)
            elif n == "37":
                self.lathe(
                    x,
                    -0.111,
                    [(0.864, 2.444), (0.864, 2.806), (0.297, 3.122)],
                    BLUE,
                    16,
                )
                logo(self, "ABBEY LODGE", x, 0.997, 2.823, 1.612, 0.347, WHITE, BLUE)
                logo(self, "ABBEY LODGE", x, 0.217, 4.02, 1.684, 0.521, BLUE, WHITE)
            elif n == "29":
                self.sash(x, 4.214, 0.899, 1.736)
                self.wheelies(x + 2.936, -2.281, 3)
                b(x + 2.341, -3.316, -0.418, 5.316, 0.214, 0.896, HEATH, "brick")
            else:
                self.sash(x, 4.246, 1.143, 1.631)
            return
        if n == "31":
            self.two_storey_bay(x + 0.741, 2.959)
            self.portal(x - 1.674, False)
            self.sash(x - 1.639, 4.21, 0.807, 1.684)
            for u in (-0.796, 1.165):
                self.dormer(x + u, 0.388, self.eave + 0.157, 1.552)
            self.wheelies(x, -3.447, 2)
            b(x - 0.821, -3.213, 0.152, 0.113, 0.124, 1.736, HEATH)
            logo(self, "CLAREMONT", x - 0.821, 3.368, 1.803, 1.713, 0.549, IVORY, PORT)
            return
        if n == "4-6":
            for side in (-1, 1):
                u = x + side * 3.583
                b(u, -0.186, -0.411, 2.923, 0.448, 6.856, self.wall, "paint")
                for j in range(2):
                    for k in (-1, 1):
                        self.sash(
                            u + 0.656 * k,
                            self.base + 0.529 + 2.498 * j,
                            0.896,
                            1.426,
                            0.446,
                        )
            self.portal(x - 0.512, False)
            for u in (-1.221, 1.221):
                self.sash(x + u, self.base + 3.081, 0.688, 1.348)
            b(x, -0.664, self.base + 2.301, 4.814, 1.465, 0.414, (112, 153, 136))
            for j in range(32):
                b(
                    x + 0.145 * (j - 15.5),
                    -1.412,
                    self.base + 2.248,
                    0.077,
                    0.075,
                    0.449,
                    (141, 174, 155),
                )
            return
        if n == "2":
            for side in (-1, 1):
                u = 3.957 * side
                self.two_storey_bay(u, 3.302)
                b(u, -0.623, 6.683, 3.573, 1.512, 2.524, WHITE)
                self.sash(u, 6.957, 2.191, 1.836, 1.439, 3)
                for off in (-1.56, 0, 1.56):
                    b(u + off, -1.446, 6.609, 0.168, 0.117, 2.571, INK)
                b(u, -1.497, 6.591, 3.661, 0.239, 0.172, INK)
                self.angles.append((0, 0, -0.571))
                College.gable(self, u, 3.734, 9.211, 11.757, WHITE, INK, 1)
                self.angles.pop()
            self.portal(0, True)
            self.sash(0, 4.181, 1.142, 1.851)
            self.sash(0, 7.161, 1.089, 1.781)
            return

    def gable_house(self):
        x = self.x
        n = self.number
        z = self.base
        b = self.box
        if n == "24-26":
            dx = x - 1.089
            u = x - 3.813
            self.portal(dx, True)
            self.sash(dx, 4.032, 0.994, 1.691)
            b(u, -0.351, -0.452, 3.746, 0.772, 7.396, self.wall, self.role)
            for j in range(2):
                self.sash(u, z + 0.724 + j * 3.079, 2.51, 1.682, 0.771, 3)
            College.gable(self, u, 4.333, 6.921, 10.109, self.wall, WHITE, -1)
            self.sash(u, 7.211, 0.967, 1.241, 0.954)
            b(x + 2.571, -0.177, 0.074, 5.613, 0.474, 3.159, WHITE)
            self.sash(x + 2.601, 0.846, 3.693, 1.519, 0.451, 4)
            b(x + 2.601, -0.326, 3.179, 5.824, 0.997, 0.211, SLATE)
            for s in (-1, 1):
                self.sash(x + 2.573 + 1.419 * s, 4.148, 1.3, 1.346)
                b(u + s * 1.617, -0.814, 0.115, 0.168, 0.17, 6.511, WHITE)
            self.rail(x + 2.78, -2.371, 4.811, self.surface(x + 2.78, -2.371))
            for u in (-1.911, 0.42, 4.72):
                self.lathe(
                    u,
                    -1.103,
                    [(0.183, 0), (0.251, 0.372), (0.391, 0.693), (0.055, 1.617)],
                    (66, 105, 47),
                    9,
                )
            logo(self, "CIRCLE", dx, 0.279, 3.234, 1.144, 0.293, (32, 79, 45), IVORY)
            return
        hand = self.hand
        u = x - hand * 1.014
        dx = x + hand * (self.w / 2 - 0.712)
        self.portal(dx, True)
        self.sash(dx, z + 4.064, 0.776, 1.796)
        shoulder = 7.301 if n == "34" else 6.749
        b(u, -0.352, -0.557, 3.494, 0.841, shoulder + 0.581, self.wall, self.role)
        for j in range(2):
            h = 0.549 + j * (shoulder * 0.49 - 0.071) + z
            for side in (-1, 1):
                a = u + side * 0.672
                self.sash(a, h, 1.149, shoulder * 0.325, 0.813)
                for k in (-1, 0, 1):
                    b(
                        a + k * 0.497,
                        -0.832,
                        h + shoulder * 0.325 + 0.044,
                        0.146,
                        0.116,
                        0.326,
                        IVORY,
                    )
        College.gable(
            self,
            u,
            3.716,
            shoulder,
            self.high + 0.125,
            self.wall,
            WHITE if n == "34" else SLATE,
            -1,
        )
        self.sash(u, shoulder + 0.206, 1.011, 1.349, 0.944, 1)
        for j in range(11):
            b(u + 0.307 * (j - 5), -0.877, shoulder - 0.415, 0.115, 0.184, 0.342, WHITE)
        if n == "34":
            for j in range(7):
                a = math.pi * j / 6
                b(
                    dx + 0.702 * math.cos(a),
                    -0.25,
                    z + 2.032 + 0.714 * math.sin(a),
                    0.151,
                    0.147,
                    0.201,
                    IVORY,
                )
        self.rail(u, -1.663, 3.198, self.surface(u, -1.663))
        self.wheelies(u + hand * 0.808, -2.144, 2)

    def manor(self):
        # Former Maple Leaf. Old address is inconsistent in OSM, photograph
        # and municipal record identify the club beside Circle Guest House.
        b = self.box
        self.angles.append((0.023, 4.496, 3.117))
        self.two_storey_bay(0, 3.424)
        College.gable(self, 0, 5.216, 7.114, 10.351, HEATH, WHITE, -1)
        self.angles.pop()
        b(-0.626, 0.969, -0.312, 3.102, 2.358, 8.462, IVORY)
        self.angles.append((0, -0.617, -0.271))
        self.portal(0, True)
        self.sash(0, 4.914, 0.907, 1.62)
        self.angles.pop()
        for x in (-10.395, -5.631):
            for j in (0, 1):
                for s in (-1, 0, 1):
                    self.sash(x + s * 0.982, 0.846 + j * 3.941, 0.828, 2.216)
                    self.leaded(x + s * 0.982, 0.183, 0.855 + j * 3.941, 0.765, 2.121)
        for h in (3.246, 4.036, 7.34):
            b(-7.411, -0.14, h, 11.632, 0.313, 0.134, PALE)
        b(-2.918, -3.613, -0.532, 19.123, 0.253, 1.214, HEATH, "brick")
        for i in range(9):
            u = -10.715 + i * 2.101
            b(u, -3.611, -0.468, 0.263, 0.302, 1.177, PALE, "brick")
            self.lathe(
                u,
                -3.117,
                [(0.283, 0), (0.291, 0.554), (0.562, 0.956), (0.051, 1.539)],
                (66, 86, 49),
                8,
            )
        self.dormer(-6.797, 1.463, 8.013, 2.033)

    def multiple(self):
        if self.number == "38-42":
            self.angles.append((0.205, -3.837, 0.959))
            for s in (-1, 1):
                self.two_storey_bay(s * 3.271)
                self.sash(s * 1.31, 0.823, 1.214, 1.523, 0.363)
                self.sash(s * 0.835, 3.894, 0.761, 1.741)
                self.leaded(s * 1.31, 0.506, 0.911, 1.07, 1.33)
                for z in (0.856, 4.024):
                    self.leaded(s * 3.271, 1.117, z, 1.423, 1.872)
            self.portal(0, False)
            self.box(0, -0.747, 2.668, 4.142, 1.634, 0.561, PORT)
            logo(
                self, "POLYGON GUEST HOUSE", 0, 1.588, 3.177, 4.092, 0.451, IVORY, PORT
            )
            self.angles.pop()
            logo(self, "CAR PARK", 2.711, -2.068, 3.811, 3.15, 0.511, PORT, IVORY)
            self.angles.append((0, 7.391, 2.091))
            self.portal(-1.799)
            self.window_bay(0.922)
            for s in (-1, 1):
                self.sash(1.01 * s, 3.961, 1.117, 1.726)
            self.angles.pop()
            return
        for s in (-1, 1):
            x = self.x + s * self.w * 0.244
            self.portal(x - s * 1.123, False)
            u = x + s * 0.724
            self.sash(u, 0.981, 1.889, 1.259, 0.06, 2)
            self.sash(u, 3.613, 1.927, 1.415, 0.061, 2)
            self.sash(x - s * 1.179, 3.839, 0.681, 0.913)
        self.hood(self.x, 4.007, 2.463)

    def ordinary(self):
        x = self.x
        n = self.number
        if n == "50":
            self.angles.append((0, 0, 1.029))
            x = 0
            self.w = 5.114
        dx = x + self.hand * (self.w / 2 - 0.827)
        u = x - self.hand * 0.942
        if n in ("48", "50"):
            u = x + 0.701
        self.portal(dx, n != "48")
        if n == "30":
            self.box(u, -0.359, -0.436, 3.654, 0.884, 7.754, IVORY)
            for s in (-1, 1):
                for j in range(2):
                    self.sash(u + 0.726 * s, 0.81 + 3.276 * j, 1.182, 1.848, 0.817)
            College.gable(self, u, 3.876, 7.216, 8.418, IVORY, INK, -1)
            self.sash(u, 7.342, 0.561, 0.359, 0.933)
            self.box(u, -1.196, 2.832, 3.662, 0.777, 0.394, PORT)
            verts = [
                (u + t * 1.831, y, h)
                for t, y, h in (
                    (-1, -1.581, 3.216),
                    (1, -1.581, 3.216),
                    (1, -0.771, 3.807),
                    (-1, -0.771, 3.807),
                )
            ]
            self.poly(verts, PORT, "paint")
            self.poly([(x, y, z - 0.074) for x, y, z in verts[::-1]], PORT, "paint")
            for i in range(14):
                self.box(u + 0.26 * (i - 6.5), -1.568, 2.736, 0.219, 0.071, 0.139, PORT)
            self.box(dx, -0.343, 2.581, 1.312, 0.973, 0.258, PORT)
            logo(self, "MAYVIEW", u, 1.624, 3.046, 3.318, 0.291, WHITE, PORT)
        elif n in ("36", "39", "41", "43", "44", "46", "47", "50", "45", "12"):
            self.two_storey_bay(u)
            if n == "36":
                self.wheelies(u, -2.531, 3)
                self.box(u, -0.789, self.eave - 0.064, 2.061, 0.251, 0.164, PORT)
            if n == "39":
                self.wheelies(u, -2.499, 3)
                for s in (-1, 1):
                    for a, c in pairwise(np.linspace(0, math.pi, 13)):
                        self.poly(
                            [
                                (
                                    u + s * 0.597 + r * math.cos(t),
                                    -1.179,
                                    2.498 + r * math.sin(t),
                                )
                                for r, t in (
                                    (0.431, a),
                                    (0.591, a),
                                    (0.591, c),
                                    (0.431, c),
                                )
                            ],
                            INK,
                            "paint",
                        )
        else:
            self.window_bay(u)
            self.sash(u, self.base + 3.527, 1.768, 1.592, 0.081, 2)
        self.sash(dx, self.base + 3.699, 0.922, 1.441)
        if n == "50":
            self.angles.pop()
        if n in ("28", "30", "36", "41", "45", "47"):
            self.box(
                x + self.hand * 1.958,
                4.634,
                self.high - 1.57,
                0.737,
                0.874,
                2.307,
                HEATH,
                "brick",
            )

    def frontage(self):
        if self.kind == "regency":
            self.regency()
        elif self.kind == "lodging":
            self.lodging()
        elif self.kind == "gable" and self.number != "30":
            self.gable_house()
        elif self.kind == "club":
            self.manor()
        elif self.kind == "pair":
            self.multiple()
        else:
            self.ordinary()


def build(m, key):
    b = PolygonStreet(rows()[key], REGISTER[key])
    b.shell()
    b.frontage()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
