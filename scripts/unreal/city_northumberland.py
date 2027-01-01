"""Northumberland Road near Northam. Plans retain the original way IDs.

The evidence register uses address ranges on each side of the junctions
as locators. No model depends on a live website or external photograph.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_brintons import Brintons
from city_bryanston import ASH, COLOURS, DARK, HEATH, IVORY, REPORT, SLATE, WHITE
from city_college import College
from city_northbrook import Northbrook
from old_landmarks import tube
from precinct_north import logo

REGISTER = json.loads(Path("studies/city-pass/northumberland.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Northumberland(Brintons):
    def profile(self, row):
        Northbrook.profile(self, row)
        n = self.number
        # The first raised properties differ from the lower cottages
        # beyond. Fit the two-storey rear separately from the kitchen.
        if n in ("8", "10", "12", "14"):
            self.high = {"8": 9.061, "10": 9.535, "12": 9.953, "14": 10.023}[n]
            self.pitch = 0.491
            self.peak = 4.21
        elif n in ("24", "53"):
            self.high = 7.494
            self.peak = 4.866
            self.pitch = 0.146 if n == "24" else 0.051
            self.cut = 9.73 if n == "24" else 9.59
            self.tail = [(self.cut, self.depth, 6.284)]
        elif n == "15":
            self.peak = 4.154
            self.cut = 8.414
            self.high = 7.846
            self.pitch = 0.461
            self.tail = [(self.cut, self.depth, 5.712)]
        elif n == "67":
            self.tail = [(self.cut, 18.281, 5.414), (18.281, self.depth, 2.993)]
        elif n == "28":
            self.tail = [(self.cut, 16.575, 5.811), (16.575, self.depth, 3.246)]
        elif n == "45":
            self.tail = [
                (self.cut, 11.978, 3.286),
                (11.978, 14.186, 5.042),
                (14.186, self.depth, 2.862),
            ]
        self.eave = self.high - self.pitch * self.peak

        if n in ("20", "22", "24", "25", "33", "49", "51"):
            # EA SU4212 last returns measured on each lot. Rear wings
            # retain their own levels and do not extend across back yards.
            high, peak, slope, cut, rear, last = {
                "20": (7.672, 4.323, 0.496, 13.137, 5.091, 2.715),
                "22": (7.755, 4.346, 0.486, 13.341, 5.624, 2.995),
                "24": (7.524, 5.119, 0.218, 17.543, 5.847, 3.027),
                "25": (7.696, 4.211, 0.519, 12.906, 4.876, 2.661),
                "33": (7.452, 4.112, 0.527, 13.115, 4.919, 4.919),
                "49": (7.488, 4.459, 0.508, 13.143, 4.732, 2.901),
                "51": (7.484, 4.332, 0.513, 13.824, 5.029, 2.981),
            }[n]
            self.high, self.peak, self.pitch = high, peak, slope
            self.tail = [(self.cut, min(cut, self.depth), rear)]
            if cut < self.depth - 0.039:
                self.tail.append((cut, self.depth, last))
            self.eave = high - peak * slope
            self.frame = WHITE

    def reception(self, x, z, w, h, hopper=False):
        from port_harbour import opening

        opening(self, x, 0.061, z, w, h, 3, 1, WHITE)
        self.box(x, -0.18, z + h - 0.296, w / 3, 0.066, 0.059, WHITE)
        if hopper:
            # The centre fanlight is tilted out at the foot.
            a = w / 6
            for u in (-a, a):
                self.poly(
                    [
                        (x + u - 0.029, -0.16, z + h),
                        (x + u + 0.029, -0.16, z + h),
                        (x + u + 0.029, -0.327, z + h - 0.247),
                        (x + u - 0.029, -0.327, z + h - 0.247),
                    ][::-1],
                    WHITE,
                    "paint",
                )
            self.poly(
                [
                    (x - a, -0.323, z + h - 0.234),
                    (x + a, -0.323, z + h - 0.234),
                    (x + a, -0.166, z + h),
                    (x - a, -0.166, z + h),
                ],
                (89, 132, 145),
                "glass",
            )
            self.box(x, -0.339, z + h - 0.276, w / 3 + 0.07, 0.062, 0.055, WHITE)

    def dish_at(self, x, z):
        self.box(x, -0.157, z - 0.104, 0.047, 0.318, 0.069, DARK)
        for a, b in pairwise(np.linspace(0, math.tau, 17)):
            self.poly(
                [
                    (x, -0.246, z),
                    (x + 0.289 * math.cos(a), -0.394, z + 0.226 * math.sin(a)),
                    (x + 0.289 * math.cos(b), -0.394, z + 0.226 * math.sin(b)),
                ],
                (81, 85, 89),
                "paint",
            )
        self.box(x + 0.09, -0.416, z - 0.136, 0.047, 0.291, 0.047, ASH)

    def gate(self, x, y, z, w, c, solid=False):
        if solid:
            for i in range(7):
                px = x + (i - 3) * w / 7
                self.box(px, y, z + 0.064, w / 7 - 0.024, 0.068, 0.857, c)
        else:
            for i in range(9):
                px = x + (i - 4) * w / 8
                self.box(px, y, z + 0.04, 0.027, 0.04, 0.787, c)
        for h in (0.136, 0.731):
            self.box(x, y - 0.034, z + h, w, 0.053, 0.045, c)

    def half_glazed(self, x, z):
        tone = (230, 225, 205)
        self.box(x, -0.059, z - 0.311, 1.012, 0.114, 2.723, DARK)
        self.box(x, -0.116, z, 0.926, 0.083, 2.077, tone)
        self.box(x, -0.174, z + 0.917, 0.312, 0.052, 0.059, (188, 148, 67))
        self.box(x + 0.379, -0.177, z + 0.966, 0.047, 0.071, 0.195, (168, 141, 85))
        for j in range(10):
            a, b = math.pi * j / 10, math.pi * (j + 1) / 10
            self.poly(
                [
                    (x, -0.167, z + 1.493),
                    (x + 0.241 * math.cos(a), -0.167, z + 1.493 + 0.164 * math.sin(a)),
                    (x + 0.241 * math.cos(b), -0.167, z + 1.493 + 0.164 * math.sin(b)),
                ],
                (75, 78, 84),
                "glass",
            )
        for q in (-1, 1):
            self.box(x + q * 0.218, -0.167, z + 0.183, 0.301, 0.032, 0.497, IVORY)

    def end_pair(self):
        # No 22 has a white half-moon light, a green bin with a readable
        # number and a shared pitched hood. No 24 starts beyond its bracket.
        from port_harbour import opening

        n = self.number
        z = self.base
        b = self.box
        self.frame = WHITE
        if n == "24":
            b(0, -0.078, 2.946, self.w - 0.069, 0.101, 0.337, WHITE)
            for h in (2.939, 3.301):
                b(0, -0.166, h, self.w, 0.177, 0.044, IVORY)
            b(-self.w * 0.456, -0.116, z - 0.184, 0.088, 0.111, 6.009, WHITE)
            opening(self, -0.127, 0.068, z + 0.751, 2.296, 1.361, 4, 1, WHITE)
            b(-0.127, -0.138, z + 2.219, 2.593, 0.221, 0.09, IVORY)
            b(-0.112, -0.244, 3.71, 1.887, 0.477, 1.573, WHITE)
            # Upper glazing on the projecting face, not inside its backing.
            opening(self, -0.112, 0.462, 3.825, 1.729, 1.303, 3, 1, WHITE)
            b(-0.112, -0.568, 4.918, 0.557, 0.052, 0.047, WHITE)
            for h in (-1, 1):
                b(
                    -0.112 + h * 0.937,
                    -0.234,
                    3.82,
                    0.032,
                    0.345,
                    1.329,
                    (94, 118, 124),
                    "glass",
                )
            b(-2.927, -0.154, z + 0.359, 0.486, 0.185, 0.572, (106, 84, 71))
            self.angles.pop()
            a0, b0 = self.q[6:8]
            self.angles.append((math.atan2(*(b0 - a0)[::-1]), *(a0 + b0) / 2))
            self.portal(-5.946, False)
            self.angles.pop()
            return
        pos = 1 if n == "22" else -1
        x = pos * 0.617
        dx = -pos * (self.w / 2 - 0.84)
        self.hood(0, self.w - 0.009, 2.521)
        b(0, -1.012, 2.389, self.w, 0.131, 0.139, (72, 56, 48))
        self.reception(x, 3.677, 1.665, 1.104)
        opening(self, x, 0.084, z + 0.789, 1.985, 1.302, 1, 1, WHITE)
        b(x, -0.201, z + 1.491, 1.967, 0.059, 0.052, WHITE)
        b(x - 0.302, -0.199, z + 0.808, 0.054, 0.058, 1.292, WHITE)
        if n == "22":
            self.half_glazed(dx, z)
            for q in (-1, 1):
                b(dx + q * 0.548, -0.163, z - 0.147, 0.081, 0.159, 2.469, IVORY)
            b(dx, -0.143, z + 2.276, 1.183, 0.184, 0.092, IVORY)
            self.dish_at(1.928, 5.016)
            b(1.914, -0.142, z - 0.364, 0.067, 0.121, 5.969, WHITE)
            b(-0.617, -0.102, z + 0.365, 0.279, 0.132, 0.339, WHITE)
        else:
            # The adjoining door was boarded at the time of the later sale.
            for i in range(3):
                b(
                    dx,
                    -0.114,
                    z - 0.114 + i * 0.812,
                    1.13,
                    0.148,
                    0.809,
                    (161 + i * 5, 123, 77),
                    "paint",
                )
            self.dish_at(-2.034, 3.347)
            b(-self.w * 0.44, -0.081, z - 0.311, 0.09, 0.174, 5.718, DARK)
            b(dx - 0.989, -0.142, z + 0.128, 0.478, 0.286, 0.382, ASH)
        self.yard(x)
        if n == "22":
            land = self.surface(dx, -2.451)
            for u in (dx - 0.582, dx + 0.59):
                b(u, -2.452, land - 0.339, 0.236, 0.248, 1.163, HEATH, "brick")
            self.gate(dx, -2.445, land, 0.916, WHITE)
            for j, off in enumerate((0.89, 1.532)):
                z0 = self.surface(off, -1.669)
                b(off, -1.663, z0 - 0.103, 0.516, 0.553, 1.016, COLOURS["green"])
                b(
                    off,
                    -1.668,
                    z0 + 0.899,
                    0.546,
                    0.585,
                    0.088,
                    (53, 89, 127) if j == 0 else COLOURS["green"],
                )
                if j == 1:
                    logo(self, "22", off, 1.967, z0 + 0.783, 0.306, 0.145, WHITE, None)

    def numbered(self):
        from port_harbour import opening

        n = self.number
        z = self.base
        b = self.box
        self.frame = WHITE
        if n in ("20", "22", "24"):
            return self.end_pair()
        if n == "25":
            dx = -self.w / 2 + 0.781
            self.half_glazed(dx, z)
            b(dx, -0.142, z + 2.226, 1.169, 0.189, 0.104, IVORY)
            self.hood(0, self.w - 0.148, z + 2.479)
            opening(self, 0.755, 0.061, z + 0.784, 1.932, 1.321, 2, 1, WHITE)
            self.trim(0.755, 3.476, 1.191, 1.492, 1)
            self.yard(0.755)
        elif n == "33":
            dx = -self.w / 2 + 0.783
            self.portal(dx, True)
            opening(self, dx, 0.231, z + 0.984, 0.811, 0.882, 3, 3, self.door)
            b(dx, -0.354, z + 0.909, 0.292, 0.067, 0.062, (178, 146, 74))
            b(dx + 0.674, -0.315, z + 1.552, 0.343, 0.299, 0.215, (142, 95, 48))
            for t in (-0.121, 0, 0.121):
                b(
                    dx + 0.671 + t,
                    -0.314,
                    z + 1.752,
                    0.124,
                    0.226,
                    0.141,
                    (68, 82, 42),
                    "plain",
                )
            self.window_bay(0.799)
            self.trim(0.799, 3.519, 1.123, 1.396, 1)
            self.yard(0.799)
            self.gate(dx, -2.454, self.surface(dx, -2.454), 1.173, (88, 58, 47), True)
            b(
                -2.165,
                -2.455,
                self.surface(dx, -2.454) - 0.271,
                0.262,
                0.276,
                1.478,
                WHITE,
            )
        elif n == "49":
            dx = -self.w / 2 + 0.788
            self.portal(dx, True)
            self.reception(0.715, z + 0.714, 1.771, 1.527, True)
            self.reception(0.715, z + 3.343, 1.737, 1.474)
            b(
                self.w / 2 - 0.089,
                -0.109,
                z - 0.349,
                0.079,
                0.104,
                5.809,
                (134, 135, 133),
            )
            self.yard(0.715)
        else:
            dx = self.w / 2 - 0.787
            self.portal(dx, True)
            x = -0.689
            b(x, -0.257, z - 0.393, 2.187, 0.536, 2.854, (98, 58, 45), "brick")
            self.light(x, 0.577, z + 0.617, 1.945, 1.506, 3)
            self.leaded(x, 0.696, z + 0.639, 1.886, 1.453)
            b(x, -0.317, z + 2.212, 2.459, 0.673, 0.089, WHITE)
            a = (x - 1.269, -0.677, z + 2.293)
            c = (x + 1.269, -0.677, z + 2.293)
            d = (x + 0.412, 0.018, z + 2.819)
            e = (x - 0.412, 0.018, z + 2.819)
            for tri in (
                (a, c, d, e),
                (c, (x + 1.269, 0.018, z + 2.293), d),
                ((x - 1.269, 0.018, z + 2.293), a, e),
            ):
                self.poly(tri, SLATE, "tile")
            opening(self, x, 0.029, z + 3.177, 1.047, 1.694, 1, 2, WHITE)
            b(-1.964, 4.709, 6.504, 0.643, 2.723, 2.116, HEATH, "brick")
            b(-1.964, 4.709, 8.527, 0.696, 2.836, 0.192, HEATH, "brick")
            for shift in (-1.139, -0.763, -0.387, 0.387, 0.763, 1.139):
                tube(
                    self,
                    -1.964,
                    4.709 + shift,
                    [(8.679, 0.129), (9.093, 0.118)],
                    (187, 148, 87),
                    8,
                    "brick",
                )
            self.yard(x)

    def hood(self, x, w, z):
        self.box(x, -0.491, z - 0.119, w, 0.988, 0.134, IVORY)
        self.poly(
            [
                (x - w / 2, -1.02, z),
                (x + w / 2, -1.02, z),
                (x + w / 2, 0.036, z + 0.569),
                (x - w / 2, 0.036, z + 0.569),
            ],
            self.tile,
            "tile",
        )
        for i in range(5):
            self.box(
                x, -0.989 + i * 0.197, z + 0.104 * i, w, 0.084, 0.047, self.tile, "tile"
            )
        for s in (-1, 1):
            u = x + s * (w / 2 - 0.126)
            self.poly(
                [(u, -0.918, z - 0.108), (u, 0, z - 0.728), (u, 0, z - 0.139)],
                HEATH,
                "brick",
            )

    def square_bay(self, x, z, w=2.421, depth=0.481):
        self.box(
            x,
            -depth * 0.5,
            z - 0.627,
            w + 0.197,
            depth + 0.055,
            3.003,
            self.panel,
            "paint",
        )
        self.light(x, depth + 0.058, z + 0.751, w, 1.426, 3)
        self.box(x, -depth * 0.52, z + 2.324, w + 0.313, depth + 0.274, 0.146, IVORY)
        self.box(x, -depth * 0.52, z + 2.438, w + 0.348, depth + 0.286, 0.09, SLATE)

    def front(self):
        if self.number in ("20", "22", "24", "25", "33", "49", "51"):
            return self.numbered()
        n = self.number
        k = self.kind
        z = self.base
        x = self.x - self.hand * self.w * 0.173
        dx = self.x + self.hand * (self.w / 2 - 0.798)
        if n == "23":
            self.box(
                self.x, -0.029, -0.49, self.w, 0.074, 3.532, (199, 126, 113), "paint"
            )
        self.portal(dx, k in ("bay", "point", "square") and n not in ("8", "13", "30"))
        if k == "point":
            self.square_bay(x, z, 2.229, 0.582)
            College.gable(
                self, x, 2.581, z + 2.523, z + 3.282, WHITE, (142, 78, 52), -1
            )
        elif k == "bay":
            self.window_bay(x)
        elif k == "square":
            self.square_bay(x, z)
        elif k == "hood":
            self.light(x, 0.059, z + 0.746, 2.341, 1.392, 3)
            self.hood(self.x, self.w * 0.961, z + 2.446)
        else:
            self.light(x, 0.048, z + 0.782, 2.158, 1.274, 3)
        if n in ("8", "10", "12", "14"):
            self.trim(x, z + 3.573, 1.361, 1.543, 1)
            self.light(dx, 0.041, z + 3.59, 0.815, 1.212, 1)
            if n in ("12", "14"):
                self.light(x, 0.049, z + 5.934, 1.142, 0.878, 1)
        elif n in ("24", "53", "72"):
            for s in (-1, 1):
                self.light(self.x + s * self.w * 0.231, 0.041, 3.63, 1.271, 1.319)
        elif n in ("13", "22", "28", "30", "43", "45", "49", "64", "66", "68", "74"):
            self.light(x, 0.049, 3.584, 1.93, 1.008 if n == "45" else 1.207, 3)
            if n in ("28", "68"):
                self.leaded(x, 0.152, 3.594, 1.911, 1.168)
                self.leaded(x, 0.162, z + 0.757, 2.32, 1.351)
        else:
            self.trim(x, 3.52, 1.271, 1.416, 1)
        tube(
            self,
            self.x - self.hand * (self.w / 2 - 0.061),
            -0.093,
            [(-0.361, 0.053), (self.eave, 0.053)],
            DARK,
            8,
        )
        if n in ("18", "20", "30", "44", "46", "48", "64", "66", "68"):
            px = self.x - self.hand * (self.w * 0.388)
            self.box(px, -0.166, 3.189, 0.054, 0.374, 0.071, DARK)
            for a, b in pairwise(np.linspace(0, math.tau, 13)):
                self.poly(
                    [
                        (px, -0.245, 3.354),
                        *(
                            (
                                px + 0.252 * math.cos(t),
                                -0.355,
                                3.354 + 0.216 * math.sin(t),
                            )
                            for t in (a, b)
                        ),
                    ],
                    (78, 82, 85),
                    "paint",
                )
        self.yard(x)
        if self.skew:
            self.angles.pop()
        if self.hand == 1 and n not in ("24", "53", "28", "64", "66"):
            self.flue(self.x - self.w * 0.408)

    def yard(self, x):
        n = self.number
        w = self.w * 0.614
        y = -2.452
        z = self.surface(x, y)
        c = IVORY if n in ("33", "44", "46", "48") else ASH if n == "18" else HEATH
        role = "brick" if c == HEATH else "stone"
        self.box(x, y, z - 0.367, w, 0.223, 0.932, c, role)
        self.box(x, y, z + 0.528, w, 0.266, 0.106, c, role)
        if n == "46":
            for i in range(10):
                for j in range(2):
                    self.box(
                        x + (i - 4.5) * w / 10,
                        y,
                        z + 0.601 + j * 0.233,
                        0.135,
                        0.172,
                        0.235,
                        WHITE,
                    )
            for h in (0.817, 1.03):
                self.box(x, y, z + h, w, 0.212, 0.049, WHITE)
        if n in ("8", "21", "27", "37", "44", "56", "64", "66"):
            for j in range(15):
                u = x + (j - 7) * w / 16
                self.box(u, y, z + 0.527, 0.029, 0.037, 0.481, DARK)
            self.box(x, y, z + 0.946, w, 0.053, 0.041, DARK)
        if n in ("13", "15", "21", "35", "70"):
            for j in range(5):
                u = x + (j - 2) * 0.417
                h = z + 1.281 + 0.163 * math.cos(j)
                tube(
                    self,
                    u,
                    -1.711,
                    [(z - 0.154, 0.197), (h - 0.48, 0.421), (h, 0.181)],
                    (60 + j * 4, 99, 52),
                    9,
                    "paint",
                )
        if n in ("13", "18", "28", "30", "37", "48", "58", "68", "72", "74"):
            for j in range(2 if n in ("13", "18", "28", "58", "68") else 1):
                u = x + (j - 0.5) * 0.617
                h = self.surface(u, -1.63)
                self.box(u, -1.631, h - 0.088, 0.511, 0.538, 0.967, COLOURS["green"])
                self.box(
                    u,
                    -1.631,
                    h + 0.819,
                    0.559,
                    0.592,
                    0.091,
                    (51, 82, 121) if j else COLOURS["green"],
                )
        if n in ("18", "44", "48", "66"):
            h = self.surface(x, -3.137)
            tube(self, x, -3.137, [(h - 0.191, 0.042), (h + 2.579, 0.042)], DARK, 9)
            self.box(x, -3.151, h + 2.163, 0.415, 0.069, 0.361, IVORY)
            self.box(x - 0.11, -3.195, h + 2.369, 0.124, 0.039, 0.134, (41, 76, 139))
        if n == "64":
            # Street bin sits off the front path, just beyond the name plate.
            px = x + 1.292
            h = self.surface(px, -3.747)
            self.box(px, -3.747, h - 0.096, 0.526, 0.516, 1.058, (36, 58, 87))
            self.box(px, -3.747, h + 0.938, 0.555, 0.537, 0.131, (47, 71, 103))
            self.box(px, -4.012, h + 0.734, 0.396, 0.041, 0.113, DARK)
            for s in (-1, 1):
                self.box(x + s * 0.817, y - 0.291, z - 0.266, 0.089, 0.098, 1.201, DARK)
            self.box(x, y - 0.292, z + 0.601, 1.752, 0.107, 0.326, IVORY)
            logo(
                self,
                "NORTHUMBERLAND RD",
                x,
                -y + 0.37,
                z + 0.831,
                1.61,
                0.131,
                DARK,
                IVORY,
            )


def build(m, key):
    b = Northumberland(rows()[key], REGISTER[key])
    b.shell()
    b.front()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
