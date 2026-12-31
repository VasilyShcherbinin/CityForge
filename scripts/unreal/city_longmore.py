"""Detached houses of Longmore Avenue in Woolston. Dimensions are metres."""

import json
import math
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    BLUE,
    CLAY,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
    House,
    frame_for,
    roof,
)
from city_inkerman import Plot
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/longmore.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def rows():
    return {
        q["id"]: q
        for q in json.loads(REPORT.read_bytes())["extension"]
        if q["id"] in KEYS
    }


class Longmore(House):
    def __init__(self, r, s):
        self.n = n = s["number"]
        self.number = str(n)
        self.q, self.u, self.v, self.origin = frame_for(
            r, "52" if n == 20 else "63" if n == 36 else "0"
        )
        Site.__init__(self, *self.origin, r["ground"], math.atan2(*self.u[::-1]))
        self.shape = sh.Polygon(self.q)
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "0", self.q, self.v, self.origin
        )
        # A split less than 1 mm from a plan vertex creates an almost
        # zero-width tile. Snap only the fitted ridge, keeping the wall fixed.
        nearest = min(self.q[:, 1], key=lambda t: abs(t - self.peak))
        if abs(nearest - self.peak) < 0.001:
            self.peak = nearest
        self.eave = self.high - self.peak * self.pitch
        self.single = False
        self.role = "paint" if n in (2, 4) else "brick"
        self.wall = IVORY if n in (2, 4) else CLAY
        self.frame = FRAME
        self.tile = (
            TILES
            if n in (2, 3, 4, 7, 9, 11, 13, 15, 17, 19, 21, 26, 33, 35, 41)
            else SLATE
        )
        self.panel = {
            4: SLATE,
            26: HEATH,
            27: HEATH,
            28: (180, 117, 80),
            35: (158, 86, 53),
            43: (147, 113, 86),
        }.get(n, (164, 66, 51))
        self.door = (
            BLUE
            if n in (19, 26, 28)
            else (109, 71, 43)
            if n == 4
            else (117, 53, 47)
            if n == 3
            else WHITE
        )
        self.base = min(0.473, max(-0.288, self.surface(0, -0.72) + 0.126))

    def arch(self, x, y):
        z = self.base + 1.598
        if self.n == 19:
            self.box(x, y - 0.222, z + 0.639, 2.263, 0.71, 0.162, IVORY)
            for side in (-1, 1):
                self.light(
                    x + side * 0.822, 0.146 - y, self.base + 0.532, 0.477, 1.506, 1
                )
            return
        col = (
            WHITE
            if self.n in (31, 33, 43)
            else (182, 109, 70)
            if self.n == 4
            else HEATH
        )
        for i in range(18):
            a, b = i * math.pi / 18, (i + 1) * math.pi / 18
            self.poly(
                [
                    (x + r * math.cos(t), y - 0.281, z + r * math.sin(t))
                    for r, t in [(0.851, a), (1.022, a), (1.022, b), (0.851, b)]
                ],
                col,
                "brick",
            )
        for side in (-1, 1):
            self.box(
                x + side * 0.934,
                y - 0.131,
                z - 1.978,
                0.178,
                0.291,
                1.979,
                col,
                "brick",
            )
        self.box(x, y - 0.199, z + 0.951, 0.219, 0.252, 0.169, IVORY)

    def cross_gable(self, x, width):
        n = self.n
        trim = {19: (46, 95, 112), 33: (172, 80, 72), 41: BLUE}.get(n, DARK)
        height = min(1.742, self.peak * self.pitch + 0.16)
        Plot.gable(self, x, width, self.eave, height, 0.769, IVORY, WHITE)
        if n == 27:
            # Pale diamond at the centre with two outer vertical boards.
            for side in (-1, 1):
                self.box(
                    x + side * 0.914,
                    -0.797,
                    self.eave,
                    0.081,
                    0.084,
                    height * 0.435,
                    SLATE,
                    "paint",
                )
                for z0, z1 in ((0.037, 0.40), (0.829, 0.40)):
                    self.poly(
                        [
                            (x - 0.051, -0.829, self.eave + z0 * height),
                            (x + 0.051, -0.829, self.eave + z0 * height),
                            (x + side * 0.597 + 0.051, -0.829, self.eave + z1 * height),
                            (x + side * 0.597 - 0.051, -0.829, self.eave + z1 * height),
                        ][:: 1 if z0 < z1 else -1],
                        SLATE,
                        "paint",
                    )
            self.box(x, -0.795, self.eave + 0.024, width - 0.22, 0.081, 0.102, SLATE)
        elif n not in (3, 11, 26, 28):
            for i in range(-2, 3):
                dx = i * width * 0.156
                z = self.eave
                top = height * (1 - abs(i) * 0.312) - 0.112
                # The braces fan out over the bay on the pink gable.
                if n in (33, 35) and i:
                    x0 = x + dx * 0.2
                    self.poly(
                        [
                            (x0 - 0.057, -0.804, z),
                            (x0 + 0.057, -0.804, z),
                            (x + dx + 0.057, -0.804, z + top),
                            (x + dx - 0.057, -0.804, z + top),
                        ],
                        trim,
                        "paint",
                    )
                else:
                    self.box(x + dx, -0.792, z, 0.094, 0.063, top, trim, "paint")
            self.box(x, -0.792, self.eave + 0.034, width - 0.19, 0.081, 0.114, trim)

    def generate(self):
        n = self.n
        if n == 22:
            # Flat converted garage beside the principal two-storey body.
            low = self.shape.intersection(sh.box(1.623, -1, 8, 14))
            self.shape = self.shape.intersection(sh.box(-8, -1, 1.623, 18))
            prism(self, low, -1.2, self.base + 2.729, self.wall, "brick", roof=SLATE)
            # The white fascia continues across the glazed porch, alongside the
            # converted garage. The gravel drive falls towards the footway.
            self.box(2.18, 0.599, self.base + 2.507, 6.471, 0.535, 0.237, WHITE)
            for j in range(2):
                self.light(
                    -0.48 + j * 1.286, -0.419, self.base + 0.132, 1.086, 2.068, 1
                )
            self.box(0.153, 0.389, self.base + 0.023, 0.089, 0.093, 2.484, WHITE)
            for j in range(14):
                y = 0.602 - j * 0.439
                for k in range(4):
                    x = -0.328 + k * 1.59
                    self.box(
                        x,
                        y,
                        self.surface(x, y) - 0.259,
                        1.592,
                        0.441,
                        0.296,
                        (178, 146, 109),
                        "stone",
                    )
            for x in (-1.146, 5.303):
                self.box(
                    x,
                    -5.132,
                    self.surface(x, -5.132) - 0.364,
                    0.429,
                    0.419,
                    1.339,
                    HEATH,
                    "brick",
                )
                self.box(
                    x,
                    -5.132,
                    self.surface(x, -5.132) + 0.966,
                    0.471,
                    0.462,
                    0.082,
                    IVORY,
                )
            self.box(
                -3.267,
                -5.133,
                self.surface(-3.267, -5.133) - 0.294,
                4.117,
                0.276,
                1.04,
                HEATH,
                "brick",
            )
            self.light(3.959, -0.659, self.base + 0.911, 1.711, 1.229, 3)
            # The pipe belongs to the annexe. Stop it under that fascia.
            main_eave = self.eave
            self.eave = self.base + 2.638
            self.entry(2.382, 0.792, 1.098, self.base, False)
            self.eave = main_eave
            # The common eave and rear opening generator follows q. The
            # garage has its own roof and therefore cannot share this outline.
            self.q = np.asarray(sh.orient_polygons(self.shape).exterior.coords)
        self.envelope()
        edges = sorted(
            [
                ((a[1] + b[1]) / 2, (a[0] + b[0]) / 2, b[0] - a[0])
                for a, b in pairwise(self.q)
                if b[0] - a[0] > 1.362 and min(a[1], b[1]) < 5
            ]
        )
        y, x, w = edges[0]
        if len(edges) > 1:
            dy, dx, _dw = edges[1]
        else:
            x = -1.416
            w = 3.986
            dy, dx, _dw = 0, 1.611, 2.357
        if n == 22:
            dx = 0.175
        if n == 4:
            x, dx, dy, w = 2.304, -0.577, 0, 4.036
            for level in (0.742, 3.478):
                self.light(-3.124, -1.416, self.base + level, 1.457, 1.236)
        if n == 2:
            x, dx = -1.577, 1.311
        if n == 6:
            # Build on the skewed front edge, not on the perpendicular wing.
            a, b = self.q[6:8]
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
            x, dx, dy, w = -1.354, 1.695, 0, 3.911
        if n == 39:
            self.light(2.807, -1.411, self.base + 0.761, 1.79, 1.205)
        width = min(w - 0.308, 3.593)
        self.bay(x, width, self.eave)
        if n not in (2, 4, 6, 8, 10, 20, 36):
            self.cross_gable(x, width + 0.311)
        if n == 27:
            # Square glazing on both returns of the projected entrance.
            self.box(dx, dy - 0.619, self.base + 2.117, 2.311, 1.403, 0.167, IVORY)
            for side in (-1, 1):
                self.box(
                    dx + side * 1.046,
                    dy - 0.643,
                    self.base - 0.542,
                    0.141,
                    1.283,
                    1.227,
                    HEATH,
                    "brick",
                )
                self.box(
                    dx + side * 1.046,
                    dy - 0.642,
                    self.base + 0.678,
                    0.11,
                    1.229,
                    1.461,
                    (76, 88, 105),
                    "glass",
                )
                self.box(
                    dx + side * 1.046,
                    dy - 1.234,
                    self.base + 0.641,
                    0.133,
                    0.114,
                    1.481,
                    FRAME,
                )
                self.light(
                    dx + side * 0.848, 1.242 - dy, self.base + 0.635, 0.442, 1.422, 1
                )
            self.entry(dx, dy - 1.24, 1.161, self.base, False)
        else:
            self.entry(dx, dy, 1.453, self.base, False)
            self.arch(dx, dy)
        if n in (28, 33, 35, 41):
            self.box(
                dx, dy - 0.203, self.base + 3.079, 1.478, 0.489, 1.633, IVORY, "paint"
            )
            self.light(dx, 0.514 - dy, self.base + 3.234, 1.29, 1.325, 3)
            self.poly(
                [
                    (dx - 0.75, dy - 0.448, self.base + 3.089),
                    (dx, dy - 0.448, self.base + 2.652),
                    (dx + 0.75, dy - 0.448, self.base + 3.089),
                ],
                IVORY,
                "paint",
            )
        else:
            self.light(dx, 0.087 - dy, self.base + 3.312, 1.132, 1.249)
        if n == 6:
            self.angles.pop()
        if n in (27, 29, 31, 33, 41, 43):
            Plot.chimney(self, x + (-1.138 if x < 0 else 1.138))
        if n not in (22, 26):
            y = -3.827 if n != 19 else -4.073
            z = self.surface(x, y)
            self.box(x, y, z - 0.348, width, 0.229, 0.986, HEATH, "brick")
            for xx in [x - width / 2, x + width / 2]:
                self.box(xx, y, z - 0.459, 0.368, 0.364, 1.302, HEATH, "brick")
                self.box(xx, y, z + 0.84, 0.402, 0.395, 0.084, IVORY)
            if n == 19:
                for j in range(13):
                    self.box(
                        x + (j - 6) * 0.252, y, z + 0.619, 0.079, 0.193, 0.188, IVORY
                    )
                self.box(x, y, z + 0.799, width, 0.246, 0.071, IVORY)


def build(m, key):
    b = Longmore(rows()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
