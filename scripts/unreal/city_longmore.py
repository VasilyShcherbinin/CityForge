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
    CHARCOAL,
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

    def listed_pair(self):
        # No 2 shares its main hip with the left partner. The right end
        # of the rectangular map outline is only one storey in the scan.
        from city_obelisk import hipped

        z = 0.783
        self.base = z
        b = self.box
        split = 1.504
        front = self.shape.intersection(sh.box(-8, -1, split, 8.767))
        hipped(
            self,
            front,
            (-13.454, -0.069, 1.665, 8.881),
            -1.433,
            5.917,
            8.581,
            IVORY,
            "paint",
        )
        wing = self.shape.intersection(sh.box(split, -1, 8, 8.767))
        prism(self, wing, -1.463, 3.821, IVORY, "paint", 0, split, 0.378, TILES)
        rear = self.shape.intersection(sh.box(-8, 8.767, 8, 14))
        prism(self, rear, -1.433, 3.276, IVORY, "paint", roof=SLATE)
        self.eave = 5.934
        self.bay(-2.914, 2.975, self.eave, plinth=IVORY)
        for j in range(8):
            b(
                -2.914,
                -0.628,
                z + 2.14 + j * 0.142,
                1.972,
                0.041,
                0.039,
                (126, 69, 39),
                "tile",
            )
        self.light(0.044, 0.131, z + 3.248, 1.092, 1.397)
        self.entry(0.041, 0, 1.321, z, False)
        b(0.041, -0.242, z + 1.271, 0.641, 0.041, 0.861, WHITE, "paint")
        oval = [
            (0.041 + 0.194 * math.cos(t), -0.294, z + 1.299 + 0.351 * math.sin(t))
            for t in np.arange(16) * math.tau / 16
        ]
        self.poly(oval, (61, 67, 72), "glass")
        self.arch(0.038, 0.013)
        b(3.046, -0.063, -0.392, 3.008, 0.177, 1.715, CLAY, "brick")
        self.light(3.066, 0.104, z + 0.639, 2.139, 1.132, 3)
        for xp in (-1.103, 1.149):
            b(xp, -0.586, 0.492, 0.342, 0.361, 0.591, (155, 81, 56), "brick")
            b(xp, -0.586, 1.027, 0.378, 0.385, 0.082, CLAY)
            b(xp, -0.586, 1.109, 0.291, 0.296, 0.413, (68, 117, 52))
        self.angles.append((math.pi, 0, 12.037))
        self.light(-1.229, 0.132, 0.954, 1.627, 1.488)
        self.light(1.552, 0.101, 0.391, 1.755, 2.079)
        self.angles.pop()
        self.angles.append((math.pi, 0, 8.773))
        for xp in (0.524, 2.976):
            self.light(xp, 0.104, 3.842, 1.454, 1.268)
        self.angles.pop()

    def garage_corner(self):
        # The low broad crown and short rear deck match the survey at 36.
        z = self.base
        b = self.box
        front = self.shape.intersection(sh.box(-10, -1, 10, 6.894))
        prism(
            self,
            front,
            -1.365,
            5.987,
            (102, 83, 68),
            "brick",
            1,
            3.928,
            0.263,
            (84, 83, 73),
        )
        tail = self.shape.intersection(sh.box(-10, 6.894, 10, 14))
        prism(self, tail, -1.217, 5.421, (102, 83, 68), "brick", roof=SLATE)
        for x, y, w in (
            (-3.989, 0.005, 5.919),
            (1.273, 1.342, 4.876),
            (4.919, 2.541, 2.414),
        ):
            b(x, y - 0.143, 4.892, w + 0.16, 0.242, 0.146, IVORY)
        for i in range(18):
            b(-0.334, -0.043, 2.546 + i * 0.132, 5.198, 0.138, 0.122, (106, 115, 88))
        b(0.408, 0.684, 0.032, 3.011, 1.47, 4.973, (104, 118, 88), "paint")
        for i in range(18):
            b(0.403, -0.097, 0.201 + i * 0.273, 2.979, 0.039, 0.259, (113, 125, 93))
        self.light(-5.498, 0.129, 3.164, 1.742, 1.23)
        self.light(-5.498, 0.142, 0.783, 1.849, 1.321)
        self.light(0.673, 0.134, 0.435, 2.113, 2.151, 2)
        self.light(0.681, 0.126, 2.768, 2.119, 1.983, 2)
        self.light(2.839, -1.195, 2.866, 1.359, 1.791, 2)
        self.entry(-2.652, 0, 1.301, z, False)
        b(-2.614, -0.455, 2.341, 3.057, 1.003, 0.134, DARK)
        b(4.710, 2.409, -0.112, 2.722, 0.199, 2.461, CHARCOAL)
        for i in range(10):
            b(4.712, 2.267, 0.147 + 0.201 * i, 2.619, 0.088, 0.171, (72, 74, 70))
        b(4.622, 2.424, 3.007, 2.607, 0.218, 2.063, (106, 115, 88))
        self.light(4.582, -2.221, 2.992, 2.008, 1.798)
        self.angles.append((math.pi, 4.573, 11.239))
        for u in (-0.836, 1.116):
            self.light(u, 0.159, 4.006, 1.347, 0.693)
        self.angles.pop()
        self.angles.append((math.pi, -2.458, 6.922))
        self.light(0, 0.136, 0.861, 2.127, 1.749, 3)
        self.angles.pop()
        for dx in np.linspace(-6.213, -2.216, 13):
            b(dx, -3.837, -0.722, 0.318, 0.243, 1.065, (122, 116, 98), "stone")
            b(dx, -3.839, 0.34, 0.333, 0.277, 0.082, (107, 95, 86))

    def measured_roof(self):
        from city_gainsford import long_hip

        n = self.n
        high, edge, split, rear = {
            17: (8.08, 5.47, 10.331, 2.962),
            21: (7.958, 5.388, 10.264, 2.941),
            24: (7.411, 5.163, 7.785, 2.822),
            28: (8.113, 5.592, 9.482, 2.493),
            29: (7.934, 5.449, 9.244, 2.631),
        }[n]
        self.eave = edge
        long_hip(
            self,
            -1,
            split,
            3.184 if n == 21 else 3.099,
            edge,
            high,
            self.wall,
            "brick",
            self.tile,
        )
        tail = self.shape.intersection(sh.box(-8, split, 8, 16))
        prism(self, tail, -1.37, rear, self.wall, "brick", roof=SLATE)
        self.angles.append((math.pi, 0, split))
        if n == 28:
            self.light(-1.744, 0.052, 3.383, 1.747, 1.338, 3)
            self.light(1.712, 0.052, 3.514, 1.246, 0.919)
        else:
            self.light(-0.645, 0.086, 3.608, 1.879, 1.198)
        self.angles.pop()
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        self.light(1.705 if n == 24 else -0.46, 0.091, 0.774, 1.479, 1.178)
        self.angles.pop()
        if n == 24:
            # Square grey tile apron and narrow dark trellis in the 26 view.
            x = -1.256
            self.box(x, -0.184, -0.723, 3.721, 0.451, 5.773, CLAY, "brick")
            self.box(x, -0.438, 2.174, 3.728, 0.171, 1.148, (108, 96, 81))
            for i in range(9):
                self.box(
                    x, -0.545, 2.191 + 0.132 * i, 3.668, 0.046, 0.026, (81, 69, 58)
                )
            for z in (0.781, 3.337):
                self.light(x, 0.482, z, 3.394, 1.371, 4)
            for u in (0.73, 0.935):
                self.box(u, -0.179, 0.193, 0.035, 0.076, 3.224, HEATH)
            for j in range(11):
                self.box(0.827, -0.223, 0.213 + j * 0.285, 0.444, 0.056, 0.045, HEATH)
            self.entry(2.036, 0, 1.153, self.base, False)
            self.light(2.048, 0.145, 3.45, 1.258, 1.148)
            Plot.chimney(self, -2.627)
            for t in np.linspace(-2.861, 0.33, 16):
                self.box(
                    t,
                    -3.827,
                    -0.621,
                    0.207,
                    0.239,
                    0.959 + 0.313 * (0.5 + 0.5 * math.cos(t * 1.8)),
                    HEATH,
                    "brick",
                )
            return

    def half_timber(self, x, width):
        n = self.n
        z = self.eave
        h = 1.947
        Plot.gable(self, x, width, z, h, 0.867, IVORY, WHITE)

        if n == 21:
            for i in range(-2, 3):
                dx = i * 0.608
                a = 1 - abs(dx) / (width * 0.5)
                self.box(
                    x + dx,
                    -0.918,
                    z,
                    0.099,
                    0.063,
                    h * a - 0.087,
                    (172, 165, 158),
                    "paint",
                )
        if n == 29:
            # No.27 photo, right edge. A pair of crosspieces in the middle
            # and diagonal braces terminating below the white verge.
            self.box(x, -0.909, z - 0.019, width - 0.103, 0.117, 0.168, CHARCOAL)
            for level in (0.562, 1.142):
                self.box(x, -0.919, z + level, 0.536, 0.061, 0.101, CHARCOAL)
            for side in (-1, 1):
                for off in (0.274, 1.029):
                    self.box(
                        x + side * off,
                        -0.92,
                        z,
                        0.112,
                        0.069,
                        h * (1 - (off + 0.066) / (width * 0.5)) - 0.052,
                        CHARCOAL,
                    )
                self.poly(
                    [
                        (x + side * a, -0.958, z + b)
                        for a, b in (
                            (0.245, 0.089),
                            (0.241, 0.291),
                            (0.882, 0.967),
                            (0.938, 0.876),
                        )
                    ][::-side],
                    CHARCOAL,
                    "paint",
                )
        if n in (21, 28):
            for j in (-1, 1):
                self.box(x + j * 1.568, -0.358, z - 0.488, 0.082, 0.144, 0.492, WHITE)
                self.box(x + j * 1.568, -0.564, z - 0.111, 0.086, 0.598, 0.097, WHITE)
        for i in range(8):
            self.box(
                x,
                -0.641,
                self.base + 2.163 + i * 0.136,
                2.344,
                0.031,
                0.03,
                (118, 67, 52),
            )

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
        if n == 2:
            return self.listed_pair()
        if n == 36:
            return self.garage_corner()
        if n in (17, 21, 24, 28, 29):
            self.measured_roof()
            if n == 24:
                return
        else:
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
        if n in (17, 21, 28, 29):
            self.half_timber(x, width + 0.343)
        elif n not in (2, 4, 6, 8, 10, 20, 36):
            self.cross_gable(x, width + 0.311)
        if n in (17, 29):
            # Keep the threshold inset behind the simulated drive.
            self.entry(dx, dy, 1.453, self.base, False)
            self.box(dx, dy - 0.413, self.base + 2.388, 2.214, 1.082, 0.164, IVORY)
        elif n == 27:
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
        if n == 28:
            for offset in (-1, 1):
                self.box(
                    dx + offset * 0.373,
                    dy - 0.26,
                    self.base + 0.888,
                    0.242,
                    0.076,
                    1.123,
                    (88, 111, 145),
                    "glass",
                )
            for offset in (-0.619, 0, 0.619):
                self.box(
                    x + offset, -0.734, self.base + 0.773, 0.051, 0.056, 1.267, WHITE
                )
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
            if n == 28:
                for i in range(24):
                    a = (i + 0.5) / 24
                    self.box(
                        x + width * (a - 0.5),
                        y,
                        z + 0.579,
                        width / 24 + 0.001,
                        0.236,
                        0.144 + 0.147 * math.cos(math.tau * a) ** 2,
                        HEATH,
                        "brick",
                    )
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
