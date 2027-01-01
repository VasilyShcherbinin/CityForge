"""Brunswick Square commercial returns and the two corners on Bernard Street."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/brunswick.json").read_bytes())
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


class Brunswick(Row):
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

    def sash(self, x, z, w, h, key=False, arch=False, n=2):
        if arch:
            for a, b in pairwise(np.linspace(0, math.pi, 13)):
                self.poly(
                    [
                        (
                            x + math.cos(t) * 0.5 * w * r,
                            -0.057,
                            z + h + math.sin(t) * 0.5 * w * r,
                        )
                        for t, r in ((a, 0.014), (a, 1.0), (b, 1.0), (b, 0.014))
                    ],
                    WHITE,
                    "paint",
                )
                self.poly(
                    [
                        (
                            x + math.cos(t) * 0.5 * w * r,
                            -0.062,
                            z + h + math.sin(t) * 0.5 * w * r,
                        )
                        for t, r in ((a, 1.0), (a, 1.25), (b, 1.25), (b, 1.0))
                    ],
                    STOCK,
                    "brick",
                )
        elif key:
            self.panel(x, 0.036, z + h, w + 0.169, 0.237, BROWN, "brick")
            self.poly(
                [
                    (x + u, -0.049, z + h + v)
                    for u, v in ((-0.048, 0), (0.048, 0), (0.109, 0.32), (-0.109, 0.32))
                ],
                WHITE,
                "stone",
            )
        self.panel(x, 0.029, z - 0.067, w + 0.133, h + 0.113, BROWN, "paint")
        self.light(x, z, w, h, 0.067, WHITE, n)
        self.panel(x, 0.107, z + 0.442 * h, w - 0.061, 0.031, WHITE)
        self.box(x, -0.096, z - 0.086, w + 0.194, 0.199, 0.099, PALE, "stone")

    def pipe(self, x, h):
        self.box(x, -0.089, -0.591, 0.088, 0.118, h + 0.557, (59, 51, 43), "paint")
        self.box(x, -0.124, h - 0.42, 0.237, 0.233, 0.277, INK, "paint")
        for z in np.arange(0.713, h - 0.221, 2.33):
            self.box(x, -0.1, z, 0.144, 0.169, 0.054, SLATE, "paint")

    def arrow(self):
        low = self.plan.intersection(sh.box(14.504, -1, 18.716, 3.518))
        red = (153, 83, 52)
        blue = (42, 59, 101)
        prism(
            self,
            self.plan - low,
            -1.149,
            self.h,
            red,
            "brick",
            axis=1,
            ridge=2.965,
            rise=0.473,
            roof=PITCH,
        )
        prism(self, low, -1.148, 3.722, PALE)
        for x in (1.143, 8.284):
            self.box(x, 2.903, 10.081, 0.807, 0.866, 1.411, red, "brick")
            self.box(x, 2.903, 11.312, 0.898, 0.954, 0.123, BROWN)
            for t in (-0.213, 0.214):
                self.lathe(x + t, 2.903, [(0.129, 11.421), (0.144, 11.826)], STOCK, 9)
        for i, xs in ((0, (0.924, 2.731, 4.553)), (1, (5.634, 8.669, 11.832, 19.844))):
            w = self.face(i)
            self.box(w / 2, -0.029, -0.992, w, 0.084, 4.463, WHITE, "paint")
            self.box(w / 2, -0.072, 3.377, w + 0.048, 0.193, 0.134, PALE, "paint")
            for x in xs:
                self.sash(x, 3.877, 1.125 if i or x == 2.731 else 0.847, 1.929, True)
                self.sash(x, 6.927, 1.112 if i or x == 2.731 else 0.82, 1.796)
            self.pipe(w - 0.185 if not i else 13.648, 9.127)
            for a, b in [(0.0, w)] if not i else [(0.0, 14.479), (18.772, w)]:
                self.box(
                    (a + b) * 0.5,
                    -0.062,
                    9.048,
                    b - a + 0.083,
                    0.376,
                    0.177,
                    BROWN,
                    "paint",
                )
            if not i:
                self.box(w / 2, 0.035, 9.158, w, 0.198, 0.854, WARM, "stone")
                self.box(w / 2, -0.012, 9.953, w + 0.058, 0.265, 0.117, PALE, "stone")
                self.sign(w / 2, 3.112, w + 0.028, 0.688, blue, "ARROW")
            else:
                self.box(7.278, -0.109, 2.762, 12.181, 0.287, 0.611, blue)
                self.sign(5.696, 3.093, 8.81, 0.387, blue, "ARROW")
                for x in (2.858, 5.836, 8.817):
                    self.panel(x, 0.086, 0.835, 2.511, 1.821, blue)
                    self.box(x, -0.129, 0.798, 2.568, 0.247, 0.11, PALE)
                self.panel(1.027, 0.123, 3.294, 1.733, 0.25, WHITE)
                logo(self, "BRUNSWICK SQ", 1.027, 0.14, 3.423, 1.454, 0.138, INK, None)
                self.panel(19.953, 0.062, -0.195, 1.178, 2.505, BROWN)
                self.light(16.461, 1.548, 1.683, 1.154, 0.069, WHITE, 2)
            centre = 11.934 if i else w * 0.5
            width = 2.578 if i else w - 0.644
            self.panel(centre, 0.079, -0.093, width, 2.896, INK)
            for j in range(24):
                self.panel(centre, 0.094, j * 0.111, width - 0.223, 0.099, (98, 95, 90))
            self.angles.pop()

    def range_house(self):
        red = (137, 77, 58)
        prism(self, self.plan, -1.412, 10.166, red, "brick")
        attic = self.plan.intersection(sh.box(-1, 0.859, 24.769, 13))
        prism(self, attic, 10.15, self.h, SLATE)
        for i in (6, 7):
            w = self.face(i)
            left, right = (0.0, 0.829) if i == 6 else (0.859, 0.0)
            self.poly(
                [
                    (x, y, z)
                    for x, y, z in (
                        (0, 0, 10.154),
                        (w, 0, 10.154),
                        (w - right, 0.859, 12.565),
                        (left, 0.859, 12.565),
                    )
                ],
                (93, 86, 78),
                "tile",
            )
            for z, h in (
                (0.524, 0.113),
                (3.541, 0.139),
                (6.821, 0.105),
                (9.909, 0.222),
            ):
                self.box(
                    w * 0.5, -0.058, z, w + 0.119, 0.182, h, (110, 62, 49), "brick"
                )
            xs = (
                (1.469, 3.874, 6.348, 10.481, 14.126, 18.614, 21.242, 24.046)
                if i == 6
                else (1.023, 2.461, 3.936)
            )
            for j, x in enumerate(xs):
                wide = i == 6 and j == 4
                if i == 6 and j == 3:
                    self.panel(x, 0.027, -0.213, 1.643, 3.164, BROWN)
                    self.panel(x, 0.045, -0.173, 1.136, 2.676, INK)
                    self.light(x, 2.413, 1.148, 0.485, 0.081, PALE)
                else:
                    self.sash(
                        x,
                        0.972,
                        2.7 if wide else 0.982,
                        2.104,
                        False,
                        False,
                        6 if wide else 2,
                    )
                    if i != 7:
                        self.light(
                            x, 0.039, 2.459 if wide else 0.882, 0.357, 0.07, PALE, 5
                        )
                self.sash(
                    x,
                    4.134,
                    1.121 if wide else 1.012,
                    2.021,
                    False,
                    wide or (i == 7 and j == 1),
                )
                self.sash(x, 7.552, 0.977, 1.571)
            for x in (
                (2.063, 4.517, 7.168, 10.362, 13.079, 16.363, 20.016, 23.009)
                if i == 6
                else (1.884, 3.364)
            ):
                self.box(x, 0.436, 10.558, 1.296, 0.891, 1.48, PITCH)
                self.light(x, 10.631, 1.147, 1.381, 0.063, WHITE, 2)
                self.box(x, 0.417, 12.014, 1.376, 1.065, 0.091, PALE)
            self.box(
                (w + left - right) * 0.5,
                0.844,
                12.442,
                w - left - right + 0.139,
                0.199,
                0.151,
                CHAR,
            )
            if i == 6:
                for x in (0.272, 8.063, 17.132, 25.442):
                    self.pipe(x, 10.021)
                self.panel(14.136, 0.111, 3.229, 2.162, 0.271, TURQUOISE)
                logo(
                    self,
                    "BRUNSWICK SQ",
                    14.136,
                    0.132,
                    3.361,
                    1.913,
                    0.147,
                    WHITE,
                    None,
                )
                for z in (6.172, 7.257):
                    self.box(24.937, -0.203, z, 0.083, 0.379, 0.098, CHAR)
                    for a, b in pairwise(np.linspace(0, math.tau, 13)):
                        self.poly(
                            [
                                (
                                    24.93 + t * math.cos(u),
                                    -0.37 - 0.384 * t,
                                    z + t * math.sin(u),
                                )
                                for t, u in (
                                    (0.02, a),
                                    (0.342, a),
                                    (0.342, b),
                                    (0.02, b),
                                )
                            ],
                            SLATE,
                            "paint",
                        )
            self.angles.pop()
        self.poly(
            [(0, y, z) for y, z in ((0, 10.144), (0.859, 12.566), (0.859, 10.144))],
            SLATE,
            "paint",
        )

    def works(self):
        narrow = self.n == "2177"
        strip = self.plan.intersection(sh.box(-1, -1, 30, 3.045 if narrow else 5.116))
        prism(self, strip, -1.092, 6.837 if narrow else self.h, PALE)
        rear = self.plan - strip
        if narrow:
            prism(self, rear, -1.089, self.h, BROWN, "brick")
        else:
            side = rear.intersection(sh.box(-1, 4, 3.566, 30))
            prism(self, side, -1.118, 3.829, CLAY, "brick")
            prism(
                self,
                rear - side,
                -1.132,
                6.871,
                STOCK,
                "brick",
                axis=0,
                ridge=4.58,
                rise=0.281,
            )
        w = self.w
        self.box(w * 0.5, -0.092, 6.732, w, 0.309, 0.166, INK)
        self.box(w * 0.5, -0.072, 3.548, w, 0.197, 0.227, SLATE)
        self.pipe(w - 0.222, 6.819)
        for i in range(2 if narrow else 4):
            x = (i + 0.5) * w / (2 if narrow else 4)
            self.light(x, 4.218, 3.692, 1.782, 0.032, INK, 4)
            if i == 0:
                self.panel(x, 0.043, -0.137, 2.682, 3.224, INK)
                if narrow:
                    self.light(x, 1.078, 2.388, 1.869, 0.072, PALE)
                else:
                    for j in range(27):
                        self.panel(x, 0.083, j * 0.107, 2.478, 0.089, (131, 130, 126))
            else:
                self.light(x, 1.062, 3.096, 1.995, 0.083, INK, 4)
        self.box(
            (w + 3.912) * 0.5, -0.057, -0.617, w - 3.912, 0.133, 1.286, STOCK, "brick"
        )
        self.bollard(0.52, 0.512)
        self.bollard(3.782, 0.512)


def build(m, key):
    site = Brunswick(rows()[key], REGISTER[key])
    if site.n == "2225":
        site.range_house()
    elif site.n == "2231":
        site.arrow()
    else:
        site.works()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
