"""John Street. Distinct three-storey rows and east service garages."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import HEATH, WHITE
from city_maryroad import Plot as Church
from city_northam import ASH, BLACK, DARK, FRAME, SLATE
from city_northam import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/johnstreet.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    round_head = Church.round_head

    def screen(self, x, d, z, w, white=False):
        c = FRAME if white else BLACK
        for p in np.linspace(x - w * 0.5, x + w * 0.5, round(w / 0.121) + 1):
            self.box(p, -d, z, 0.026, 0.029, 1.012, c, "paint")
        for rise in (0.056, 0.891, 1.004):
            self.box(x, -d, z + rise, w + 0.048, 0.063, 0.043, c, "paint")
        for side in (-1, 1):
            p = x + side * w * 0.5
            self.box(p, -d * 0.5, z + 1.013, 0.046, d, 0.056, c, "paint")
            for y in np.arange(-d + 0.119, -0.014, 0.129):
                self.box(p, y, z, 0.024, 0.027, 1.012, c, "paint")

    def shutter(self, x, w, h, z, roller=False):
        self.box(x, -0.046, z - 0.31, w, 0.124, h + 0.328, FRAME, "paint")
        self.box(
            x, -0.109, z - 0.17, w - 0.132, 0.097, h + 0.101, (202, 201, 193), "paint"
        )
        if roller:
            for y in np.arange(0.061, h - 0.064, 0.137):
                self.box(x, -0.161, z + y, w - 0.149, 0.024, 0.021, ASH, "paint")
        else:
            for p in np.arange(-w / 2 + 0.113, w / 2 - 0.079, 0.104):
                self.box(
                    x + p,
                    -0.174,
                    z - 0.15,
                    0.019,
                    0.023,
                    h + 0.026,
                    (174, 175, 171),
                    "paint",
                )
        self.box(x, -0.189, z + 0.863, 0.129, 0.07, 0.067, BLACK, "paint")

    def west(self):
        w = self.width
        b = self.base
        n = int(self.number)
        self.shutter(0.643, min(w - 0.371, 2.899), 2.294, b)
        x = -1.773
        self.box(x, -0.036, b - 0.251, 1.118, 0.143, 2.559, (43, 39, 35))
        self.door_leaf(x, b, FRAME if n in (8, 10) else BLACK)
        self.box(x, -0.319, b - 0.224, 1.182, 0.648, 0.251, ASH, "stone")
        self.box(x + 0.691, -0.201, b + 1.566, 0.246, 0.071, 0.148, BLACK, "paint")
        self.box(0, -0.413, b + 2.321, w, 0.871, 0.167, SLATE, "tile")
        self.box(0, -0.821, b + 2.317, w, 0.125, 0.087, FRAME, "paint")
        for x in (-1.213, 1.213):
            self.round_head(x, 0.114, b + 2.797, 0.597, 1.566, (151, 81, 58))
            for a, c in pairwise(np.linspace(0, np.pi, 15)):
                self.poly(
                    [
                        (x + r * np.cos(v), -0.352, b + 4.363 + r * np.sin(v))
                        for v, r in ((a, 0.539), (a, 0.623), (c, 0.623), (c, 0.539))
                    ],
                    FRAME,
                    "paint",
                )
            self.box(x, -0.308, b + 4.312, 1.277, 0.069, 0.068, FRAME, "paint")
            self.box(x, -0.296, b + 3.616, 1.164, 0.044, 0.056, FRAME, "paint")
            for p in (x - 0.558, x, x + 0.558):
                self.box(
                    p,
                    -0.241,
                    b + 2.786,
                    0.043,
                    0.071,
                    2.158 if p == x else 1.581,
                    FRAME,
                    "paint",
                )
            opening(self, x, 0.094, b + 5.812, 1.034, 1.242, 2, 1, FRAME)
            self.box(x, -0.224, b + 6.664, 1.028, 0.048, 0.042, FRAME, "paint")
        self.screen(0, 0.741, b + 2.459, 4.391, True)
        if n in (11, 12):
            # Compact receiving dish above the garage lintel.
            x = 2.127
            self.box(x, -0.491, b + 2.395, 0.056, 0.776, 0.649, ASH, "paint")
            for a, c in pairwise(np.linspace(0, 2 * np.pi, 15)):
                self.poly(
                    [(x, -0.819, b + 3.011)]
                    + [
                        (
                            x + 0.261 * np.cos(t),
                            -0.913 + 0.09 * np.sin(t),
                            b + 3.011 + 0.247 * np.sin(t),
                        )
                        for t in (a, c)
                    ],
                    FRAME,
                    "paint",
                )
        if n == 10:
            g = self.surface(-1.886, -0.661 + self.back)
            self.box(
                -1.968, -0.681, g - 0.148, 0.591, 0.584, 1.123, (53, 78, 55), "paint"
            )
            self.box(-1.968, -0.681, g + 0.94, 0.618, 0.609, 0.092, DARK, "paint")

    def east(self):
        b = self.base
        n = int(self.number)
        x = -1.163
        self.round_head(x, 0.091, b + 0.021, 0.541, 1.981, (169, 85, 60))
        self.door_leaf(
            x, b, WHITE if n in (19, 20) else BLACK if n == 21 else (100, 59, 36)
        )
        self.box(x, -0.214, b - 0.239, 1.177, 0.456, 0.27, HEATH, "brick")
        self.box(x - 0.852, -0.228, b + 1.963, 0.124, 0.099, 0.223, BLACK, "paint")
        opening(self, 1.043, 0.079, b + 0.761, 1.091, 1.404, 2, 2, FRAME)
        for u in (-1.153, 1.048):
            for z, h in ((b + 3.014, 1.796), (b + 5.921, 1.374)):
                opening(self, u, 0.098, z, 0.841, h, 2, 2, FRAME)
                self.box(
                    u,
                    -0.113,
                    z + h + 0.064,
                    1.122,
                    0.238,
                    0.119,
                    (166, 89, 61),
                    "brick",
                )
            self.box(u, -0.215, b + 2.864, 1.178, 0.517, 0.143, BLACK, "paint")
            self.screen(u, 0.423, b + 2.96, 1.179)
        for p in (-1.071, 1.491):
            g = self.surface(p, -1.971 + self.back)
            self.box(p, -1.971, g - 0.266, 0.079, 0.079, 1.183, BLACK, "paint")
            self.box(p, -1.971, g + 0.832, 0.12, 0.12, 0.087, BLACK, "paint")
        # Slack links observed between pairs of posts on the paved edge.
        if n in (20, 21, 22):
            for u, v in pairwise(np.linspace(0, 1, 13)):

                def point(t, h):
                    x = -1.071 + 2.562 * t
                    return (
                        x,
                        -1.981,
                        self.surface(x, -1.971 + self.back)
                        + 0.794
                        - 1.453 * t * (1 - t)
                        + h,
                    )

                self.poly(
                    [point(u, 0), point(v, 0), point(v, 0.027), point(u, 0.027)],
                    BLACK,
                    "paint",
                )
        if n == 21:
            for i in (-0.361, 0.278):
                g = self.surface(1.621 + i, -0.69 + self.back)
                self.box(
                    1.621 + i,
                    -0.69,
                    g - 0.133,
                    0.564,
                    0.626,
                    1.088,
                    (57, 85, 61),
                    "paint",
                )
                self.box(
                    1.621 + i,
                    -0.69,
                    g + 0.935,
                    0.594,
                    0.678,
                    0.086,
                    (68, 87, 125),
                    "paint",
                )

    def generate(self):
        n = int(self.number)
        w = self.width
        body = self.shape.intersection(sh.box(-20, self.back, 20, self.cut))
        self.wall = (136, 83, 67) if n > 12 else (123, 70, 56)
        prism(
            self,
            body,
            -2.139,
            self.high,
            self.wall,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        self.angles.append((0, 0, self.back))
        eave = self.high - (self.peak - self.back) * self.pitch
        self.box(0, -0.126, eave - 0.192, w, 0.352, 0.205, FRAME, "paint")
        if n > 30:
            self.shutter(0, w - 0.239, 2.179, self.base, n % 2 == 1)
            self.angles.pop()
            return
        if n <= 12:
            self.west()
        else:
            self.east()
        self.box(
            -w / 2 + 0.073,
            -0.13,
            self.base - 0.461,
            0.071,
            0.089,
            eave - self.base + 0.429,
            FRAME,
            "paint",
        )
        self.angles.pop()
        self.paving(
            sh.box(
                -w * 0.5 + 0.03, self.back - 2.142, w * 0.5 - 0.03, self.back + 0.121
            )
        )
        self.angles.append((np.pi, 0, self.cut))
        for x in (-1.096, 1.096):
            if x > 0:
                opening(self, x, 0.101, self.base + 0.932, 1.177, 1.214, 2, 1, FRAME)
            else:
                opening(self, x, 0.169, self.base + 0.023, 1.986, 2.136, 2, 1, FRAME)
            for rise in (3.475, 6.068):
                opening(self, x, 0.119, self.base + rise, 1.283, 1.208, 2, 1, FRAME)
        self.angles.pop()
        x = w * 0.5 - 0.39
        self.box(
            x, self.peak, self.high - 0.296, 0.613, 0.614, 0.979, self.wall, "brick"
        )
        self.box(x, self.peak, self.high + 0.622, 0.741, 0.728, 0.154, ASH, "stone")


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
