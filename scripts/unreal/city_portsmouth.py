"""Portsmouth Road, Woolston, and the Itchen Bridge toll plaza.

All source outlines remain in ENU metres. North and south parades use
opposite front edges. Individual rear cuts follow the EA roof returns.
Dated branding is deliberate where only historic signs were identifiable.
"""

import json
from functools import lru_cache
from math import atan2, cos, pi, sin
from pathlib import Path

import shapely as sh
from city_bryanston import ASH, CHARCOAL, CLAY, DARK, FRAME, HEATH, IVORY, SLATE, WHITE
from city_carolyn import Plot as Home
from city_victoria_shops import GOLD, IRON, PALETTE
from city_victoria_shops import Plot as Shop
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

STUDY = Path("studies/city-pass/portsmouth.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)
NAVY = PALETTE["navy"]
RED = PALETTE["scarlet"]


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Shop):
    shrub = Home.shrub
    surface = Home.surface

    def section(self, x1, x2, d1, d2, h, c=None, role=None, axis=0, r=None, s=0):
        shape = self.shape.intersection(sh.box(x1, d1, x2, d2))
        if shape.area > 0.045:
            prism(
                self,
                shape,
                -1.276,
                h,
                c or self.wall,
                role or self.role,
                axis,
                r,
                s,
                SLATE,
            )

    def mass(self):
        n = self.number
        end = self.cut or 51
        ridge = self.peak if self.pitch else None
        self.section(-31, 31, -1, end, self.high, axis=1, r=ridge, s=self.pitch)
        if self.cut:
            end2 = {
                "29594": 13.42,
                "29592": 19.534,
                "29590": 19.49,
                "82175": 13.0,
                "82179": 15.966,
                "26737": 11.72,
                "43891": 27.831,
                "26738": 15.619,
            }.get(n, 51)
            if n == "29582":
                end2 = 20.09
            self.section(-31, 31, end, end2, self.back)
            if end2 < 50:
                if n == "29582":
                    self.paving(self.shape.intersection(sh.box(-31, end2, 31, 31)))
                else:
                    self.section(-31, 31, end2, 51, 3.012)
        if n == "29579":
            self.box(0, 10.106, 2.391, 6.832, 3.876, 0.37, SLATE, "tile")

    def cliff(self):
        # Two distinct villas joined by a recessed stair, then a low west wing.
        self.section(-21, -7.65, 0, 19, 9.748, axis=1, r=8.247, s=0.26)
        self.section(-7.65, -5.901, 0, 19, 7.492)
        self.section(-5.901, 5.902, 0, 19, 8.244)
        self.section(-5.901, 5.902, 1.922, 13, 10.441, axis=1, r=7.153, s=0.322)
        self.section(5.902, 16, 0, 17, 4.482)
        for x, y, w, h in (
            (0, 0, 11.837, 8.246),
            (-12.465, 1.871, 13.172, 7.778),
            (10.159, 1.872, 8.524, 4.482),
        ):
            for a, b, d in (
                (h - 0.16, 0.17, 0.435),
                (h - 0.451, 0.19, 0.185),
                (3.391, 0.299, 0.247),
            ):
                self.box(
                    x,
                    y - 0.067,
                    a,
                    w + 0.055,
                    d,
                    b,
                    IVORY if a > 4 else CHARCOAL,
                    "ashlar",
                )
            self.box(x, y - 0.082, h, w + 0.18, 0.513, 0.165, WHITE, "ashlar")
            self.box(x, y - 0.011, -0.668, w, 0.133, 1.067, DARK, "stone")
            for u in (-0.309, 0, 0.309):
                xp = x + w * u
                if u or x < 0:
                    self.sash(
                        xp,
                        y,
                        0.863 if not x else 0.829,
                        1.414 if not x else 1.079,
                        2.159 if not x else 1.93,
                    )
                if x <= 0:
                    self.sash(
                        xp,
                        y,
                        4.414,
                        1.352 if not x else 1.172,
                        2.212 if not x else 1.673,
                    )
        for x in (6.058, 10.113, 14.26):
            self.box(x, 1.622, -0.239, 0.474, 0.613, 4.077, IVORY, "ashlar")
            self.box(x, 1.611, 3.314, 0.527, 0.671, 0.323, GOLD, "paint")
        self.box(0, -0.189, 3.721, 3.609, 0.473, 4.793, IVORY, "ashlar")
        self.sash(0, -0.427, 4.448, 1.49, 2.17)
        self.box(0, -0.464, 8.22, 4.032, 0.451, 0.153, WHITE, "ashlar")
        self.gable_face(0, 4.01, 8.338, 0.972, 0.653, IVORY)
        for x in (-4.692, 4.694, -1.911):
            self.box(x, 5.076, 8.817, 1.144, 0.918, 2.941, IVORY, "ashlar")
            self.box(x, 5.076, 11.669, 1.363, 1.156, 0.181, IVORY, "ashlar")
            for j in range(4):
                self.box(
                    x + (j - 1.5) * 0.264,
                    5.076,
                    11.84,
                    0.174,
                    0.188,
                    0.411,
                    CLAY,
                    "tile",
                )
        for x in (-2.776, 2.776):
            self.box(x, 2.24, 8.189, 1.396, 1.367, 1.079, IVORY, "ashlar")
            opening(self, x, -1.477, 8.41, 1.011, 0.612, 3, 1, WHITE)
        self.box(0, -0.147, 0.103, 1.519, 0.366, 3.01, DARK, "paint")
        logo(self, "THE CLIFF", 0, 0.571, 3.507, 2.913, 0.526, IVORY, CHARCOAL)
        for j in range(3):
            self.box(
                0,
                -0.409 - j * 0.288,
                -0.387,
                2.085,
                0.692,
                0.884 - j * 0.157,
                ASH,
                "stone",
            )
        for x in (-6.752, -4.55, 2.551, 4.743, 6.934):
            z = self.surface(x, -2.359)
            for u in (-0.947, 0.947):
                self.box(x + u, -2.359, z - 0.226, 0.087, 0.094, 1.127, DARK, "paint")
            self.box(x, -2.359, z + 0.851, 1.968, 0.084, 0.089, DARK, "paint")

    def sash(self, x, y, z, w, h):
        opening(self, x, 0.06 - y, z, w, h, 3, 2, IVORY)
        for j in (1, 3):
            self.box(x, y - 0.19, z + h * j / 4, w, 0.039, 0.039, FRAME, "paint")
        self.box(x, y - 0.131, z - 0.086, w + 0.143, 0.294, 0.095, IVORY, "ashlar")

    def gable_face(self, x, w, z, h, d, c):
        self.poly([(x - w / 2, -d, z), (x + w / 2, -d, z), (x, -d, z + h)], c, "paint")
        for s in (-1, 1):
            a = x + s * w / 2
            self.poly(
                [(a, -d, z), (a, 1.721, z), (x, 1.721, z + h), (x, -d, z + h)][::s],
                SLATE,
                "tile",
            )
            self.poly(
                [
                    (a, -d - 0.039, z),
                    (x, -d - 0.039, z + h),
                    (x, -d - 0.039, z + h - 0.159),
                    (a, -d - 0.039, z - 0.159),
                ][::s],
                WHITE,
                "paint",
            )

    def cinema(self):
        self.section(-9, 9, -1, 8.146, 9.38)
        for a, b, h in ((-9, -3.54, 4.45), (-3.54, 2.317, 10.742), (2.317, 9, 5.32)):
            self.section(a, b, 8.146, 15.146, h)
        self.section(-9, 9, 15.146, 24.147, 12.732, axis=0, r=0, s=0.083)
        self.paving(self.shape.intersection(sh.box(-9, 24.147, 9, 30)))
        for z in (0.222, 3.669, 4.021, 7.787, 9.315):
            self.box(
                0,
                -0.089,
                z,
                16.003,
                0.358,
                0.168,
                CHARCOAL if z < 1 else IVORY,
                "ashlar",
            )
        for x in (-7.641, -3.184, 3.184, 7.641):
            self.box(x, -0.187, -0.177, 0.389, 0.513, 8.006, IVORY, "ashlar")
            for z in (3.412, 7.522):
                self.box(x, -0.217, z, 0.539, 0.633, 0.263, WHITE, "ashlar")
        for x in (-5.531, -1.617, 1.617, 5.531):
            self.box(x, -0.119, 4.325, 1.265, 0.287, 1.992, WHITE, "ashlar")
            for j in range(14):
                self.box(
                    x,
                    -0.277,
                    4.457 + 0.128 * j,
                    1.165,
                    0.072,
                    0.026,
                    (202, 201, 186),
                    "paint",
                )
            self.disc(x, 6.719, 0.538, 0.365)
            if abs(x) > 4:
                self.disc(x, 8.711, 0.39, 0.379)
                self.box(x, -0.143, 1.26, 0.994, 0.163, 1.621, WHITE, "paint")
                self.box(x, -0.235, 1.353, 0.87, 0.101, 1.443, ASH, "paint")
        # Stepped archivolt above the central pair, dentils on the cornice.
        for j in range(32):
            a, b = pi * j / 32, pi * (j + 1) / 32
            for r, d, col in (
                (3.349, 0.279, IVORY),
                (3.16, 0.351, WHITE),
                (3.001, 0.389, self.wall),
            ):
                self.poly(
                    [
                        (0, -d, 7.736),
                        (r * cos(a), -d, 7.736 + r * sin(a)),
                        (r * cos(b), -d, 7.736 + r * sin(b)),
                    ],
                    col,
                    "ashlar",
                )
            self.box(
                2.989 * cos(a),
                -0.384,
                7.686 + 2.991 * sin(a),
                0.119,
                0.171,
                0.127,
                IVORY,
                "ashlar",
            )
        for j in range(57):
            self.box(
                (j - 28) * 0.276, -0.29, 7.587, 0.11, 0.166, 0.171, WHITE, "ashlar"
            )
        for j in range(4):
            self.box(
                0,
                -0.321 - j * 0.298,
                -0.412,
                6.147,
                0.68,
                1.024 - j * 0.158,
                ASH,
                "stone",
            )
        self.box(0, -0.126, 0.59, 5.98, 0.176, 2.62, CHARCOAL, "paint")
        for j in range(25):
            self.box(
                (j - 12) * 0.237, -0.257, 0.592, 0.043, 0.093, 2.618, IRON, "paint"
            )
        for x in (-3.019, 3.019):
            self.box(x, -0.438, -0.189, 0.614, 0.814, 3.944, IVORY, "ashlar")
            self.box(x, -0.471, -0.192, 0.786, 0.914, 0.904, DARK, "paint")
        self.box(0, -0.682, 3.083, 6.871, 1.561, 0.747, NAVY, "paint")
        for x in (-2.141, 2.141):
            logo(self, "BINGO", x, 1.481, 3.463, 2.211, 0.567, RED, NAVY)
        logo(self, "NEW CENTURY", 0, 1.534, 3.979, 2.039, 0.28, GOLD, NAVY)
        self.box(0, -1.473, 3.073, 2.051, 0.13, 0.784, NAVY, "paint")
        logo(self, "BINGO", 0, 1.583, 3.47, 1.913, 0.47, RED, None)
        for x in (-5.081, 4.529, 5.724):
            for y in (-3.122, -2.966):
                self.box(x, y, -0.663, 0.073, 0.074, 1.541, DARK, "paint")
                self.box(x + 0.921, y, -0.663, 0.073, 0.074, 1.541, DARK, "paint")
                self.box(x + 0.46, y, 0.846, 1.009, 0.074, 0.074, DARK, "paint")
        self.angles.append((pi, 0, 24.146))
        for x in (-5.745, -2.543, 2.543, 5.745):
            for i in range(4):
                self.light(x, 0.071, 1.17 + 2.665 * i, 1.613, 1.219)
        self.angles.pop()

    def disc(self, x, z, r, d):
        for k in range(3):
            for j in range(16):
                a, b = pi * j / 8, pi * (j + 1) / 8
                rr = r * (1 - 0.251 * k)
                self.poly(
                    [
                        (x, -d, z),
                        (x + rr * cos(a), -d, z + rr * sin(a)),
                        (x + rr * cos(b), -d, z + rr * sin(b)),
                    ],
                    (IVORY, ASH, WHITE)[k],
                    "ashlar",
                )
            d += 0.059

    def toll(self):
        # Edge 0 covers the southern half of the 29.72 m canopy. The v2 road
        # uses the centre 7.1 m. Preserve its continuous surface and headroom.
        c = 7.448
        h = 6.788
        self.box(c, 5.061, h - 1.176, 29.665, 10.069, 1.176, IRON, "paint")
        self.box(c, 5.06, h - 0.137, 29.883, 10.267, 0.158, ASH, "paint")
        for sign in (-1, 1):
            x = c + sign * 9.206
            self.paving(sh.box(x - 5.321, -2.38, x + 5.321, 12.66))
            for xlocal in (5.741, 10.463, 13.996):
                x = c + sign * xlocal
                for y in (1.825, 8.227):
                    self.box(x, y, -1.867, 0.336, 0.341, 7.624, IRON, "paint")
                if xlocal > 12:
                    continue
                box = self.box
                box(x, 5.019, -1.35, 1.745, 10.576, 1.746, ASH, "stone")
                box(x, 5.033, 0.361, 1.532, 4.71, 3.267, NAVY, "paint")
                for y in (0, 10.111):
                    self.angles.append((0 if y == 0 else pi, x, y))
                    self.box(0, 2.623, 0.471, 1.415, 0.217, 1.24, IVORY, "paint")
                    opening(self, 0, -2.464, 1.796, 1.224, 1.516, 2, 1, FRAME)
                    self.box(0, 0.293, -0.584, 0.181, 0.186, 2.476, GOLD, "paint")
                    self.box(0, 0.195, 1.681, 0.207, 0.239, 0.134, RED, "paint")
                    self.angles.pop()
                for s in (-1, 1):
                    self.angles.append((s * pi / 2, x + s * 0.766, 5.06))
                    opening(self, 0, 0.054, 1.627, 4.316, 1.703, 4, 1, FRAME)
                    self.angles.pop()
        for y in (0, 10.105):
            self.angles.append((0 if not y else pi, c, y))
            self.box(0, -0.067, 5.723, 29.572, 0.16, 0.91, RED, "paint")
            logo(self, "ITCHEN BRIDGE", 0, 0.181, 6.154, 8.711, 0.811, WHITE, RED)
            for x in (-8.073, -2.683, 2.683, 8.073):
                self.box(x, 0.149, 4.896, 0.913, 0.576, 0.753, DARK, "paint")
                for j in range(3):
                    for sign in (-1, 1):
                        self.box(
                            x + sign * 0.106 * j,
                            -0.161,
                            5.074 + j * 0.091,
                            0.117,
                            0.061,
                            0.108,
                            (72, 175, 107),
                            "paint",
                        )
            self.angles.pop()

    def garage(self):
        self.body(self.shape, self.high)
        self.gable_face(-0.511, 6.962, self.high, 0.974, 0.169, self.wall)
        self.box(0, -0.104, -0.838, self.width, 0.274, 1.388, IRON, "paint")
        self.box(1.65, -0.194, -0.146, 3.583, 0.238, 3.771, DARK, "paint")
        self.light(-3.021, 0.103, 1.131, 1.946, 1.1, 3)
        self.light(-0.965, 0.105, 1.132, 0.61, 1.064, 1)
        logo(self, "STATION", -0.773, 0.315, 3.98, 3.031, 0.607, NAVY, WHITE)
        logo(self, "MOTORS", 2.245, 0.316, 3.98, 3.016, 0.607, RED, WHITE)
        logo(self, "MOT", 3.994, 0.198, 3.028, 0.857, 0.659, WHITE, NAVY)

    def residential(self):
        self.mass()
        w = self.width
        door = self.hand * (w / 2 - 0.766)
        self.door = self.sign
        self.entry(door, 0, 1.058, self.base)
        for i in range(self.count):
            x = (i + 0.5 - self.count * 0.5) * w / self.count
            self.light(x, 0.076, 3.254, min(1.944, w * 0.327), 1.207)
            if abs(x - door) > 1.23:
                self.light(x, 0.064, 0.743, 1.672, 1.34)
        if w > 4 and not self.hand:
            # The entry on a centred frontage needs a clear approach.
            self.boundary(-w * 0.276, w * 0.407, HEATH)
            self.shrub(-w * 0.291, -1.779, 0.736, 1.219, int(self.number))
        elif w > 4:
            self.boundary(-self.hand * w * 0.174, w * 0.512, HEATH)
            self.shrub(-self.hand * 0.721, -1.779, 0.736, 1.219, int(self.number))

    def parade(self):
        n = self.number
        s = self.style
        self.mass()
        w = self.width
        z = self.base
        if s == "corner":
            self.box(0, -0.073, -0.839, w, 0.198, 1.337, DARK, "paint")
            for x in (-2.36, 2.109):
                opening(self, x, 0.167, z + 0.648, 3.858, 1.713, 3, 1, DARK)
            logo(
                self,
                "FOOD PLUS",
                0,
                0.216,
                z + 2.777,
                w - 0.074,
                0.737,
                WHITE,
                self.sign,
            )
        elif s == "end":
            self.width = w / 2
            for sign in (-1, 1):
                self.angles.append((0, sign * w * 0.25, 0))
                self.label = "ATHENAS BAZAAR" if sign == -1 else "LISSY HAIR"
                self.sign = IVORY if sign < 0 else PALETTE["blush"]
                self.frontage()
                self.angles.pop()
            self.width = w
        else:
            self.frontage()
        if s in (
            "broad",
            "pub",
            "snack",
            "fast",
            "agent",
            "band",
            "end",
            "row",
            "high",
            "market",
        ):
            h = min(1.439, self.eave - 3.669 - z)
            count = self.count
            if s == "broad":
                self.light(0, 0.081, z + 3.782, w * 0.673, h, 3)
            else:
                for i in range(count):
                    x = (i + 0.5 - count / 2) * w / count
                    width = min(1.434, w / count * 0.61)
                    if s == "fast":
                        width = 1.162
                    if n == "82177":
                        width = 1.703
                    self.light(x, 0.051, z + 3.742, width, h, 1 if width < 1.3 else 2)
                    if s in ("high", "end"):
                        self.light(x, 0.056, z + 6.421, width, 1.417, 1)
            self.box(
                0,
                -0.086,
                self.eave - 0.197,
                w,
                0.24,
                0.176,
                IVORY if s in ("high", "end", "agent") else DARK,
            )
        if n in ("29592", "29593", "71765"):
            logo(
                self,
                self.label,
                0,
                0.322,
                z + 2.903,
                w - 0.051,
                0.741,
                RED if n != "71765" else GOLD,
                self.sign,
            )
        if s == "agent":
            self.gable_face(0, w - 0.071, self.high, 1.429, 0.138, self.wall)
            logo(self, "FIELD PALMER", 0, 0.197, 7.448, 2.539, 0.817, WHITE, self.sign)
            for i in range(7):
                for j in range(3):
                    self.box(
                        (i - 2.315) * 0.512,
                        -0.297,
                        z + 0.546 + j * 0.413,
                        0.43,
                        0.037,
                        0.341,
                        IVORY,
                        "paint",
                    )
            opening(self, w / 2 - 0.626, 0.283, z + 0.031, 1.047, 2.294, 1, 1, WHITE)
        if s == "gable":
            self.box(0, -0.235, 3.29, w * 0.71, 0.784, 2.411, IVORY, "paint")
            self.light(0, 0.698, 3.582, w * 0.66, 1.743, 3)
            self.hood(0, w * 0.767, 5.674, 0.86, SLATE)
            self.box(0, -0.059, 5.953, w, 0.161, self.eave - 5.94, self.wall, self.role)
            self.light(0, 0.173, 6.646, 1.282, 1.545, 1)
            self.gable_face(0, w, self.eave, self.high - self.eave, 0.198, self.wall)
        if s == "corner":
            self.light(-2.638, 0.072, 3.646, 1.151, 1.858, 1)
            self.light(1.146, 0.072, 3.646, 1.151, 1.858, 1)
            a, b = self.q[1:3]
            self.angles.append((atan2(*(b - a)[::-1]), *(a + b) / 2))
            opening(self, 0, 0.193, z + 0.041, 1.378, 2.385, 1, 1, CHARCOAL)
            self.box(0, -0.13, 2.441, 1.874, 0.321, 0.802, self.sign, "paint")
            self.angles.pop()
            a, b = self.q[2:4]
            self.angles.append((atan2(*(b - a)[::-1]), *(a + b) / 2))
            self.box(0, -0.055, -0.557, 13.86, 0.173, 3.635, IVORY, "paint")
            logo(self, "FOOD PLUS", -3.467, 0.15, 2.893, 9.571, 0.71, WHITE, self.sign)
            for x in (-6.158, -3.108, 0.289):
                self.light(x, 0.174, 3.623, 1.104, 1.713, 1)
                opening(self, x, 0.128, 0.645, 2.653, 1.834, 2, 1, DARK)
            for i in range(3):
                x = 4.353 + i * 1.541
                h = self.surface(x, -0.785)
                self.box(x, -0.781, h - 0.087, 1.287, 0.883, 1.107, RED, "paint")
                self.box(x, -0.781, h + 0.983, 1.342, 0.961, 0.135, CHARCOAL, "paint")
            self.angles.pop()
        if s in ("snack", "pub"):
            if s == "pub":
                self.hood(0, w - 0.177, z + 2.331, 0.731, DARK)
                for x in (1.626, 2.134):
                    level = self.surface(x, -0.842)
                    self.lathe(
                        x,
                        -0.842,
                        [
                            (0.21, level - 0.064),
                            (0.243, level + 0.239),
                            (0.217, level + 0.54),
                        ],
                        PALETTE["sky"],
                        12,
                    )
            for x in (-1.493, 0.032) if s == "pub" else (0.453,):
                y = -1.375
                g = self.surface(x, y)
                self.box(x, y, g - 0.246, 0.136, 0.136, 1.011, IRON, "paint")
                self.box(
                    x,
                    y,
                    g + 0.712,
                    0.676,
                    1.011,
                    0.091,
                    HEATH if s == "pub" else RED,
                    "paint",
                )
                for a in (-0.536, 0.536):
                    self.box(x + a, y, g + 0.427, 0.284, 0.953, 0.086, DARK, "paint")
                    for b in (-0.313, 0.313):
                        self.box(
                            x + a, y + b, g - 0.235, 0.094, 0.119, 0.713, IRON, "paint"
                        )
        if s == "mobility":
            for x in (-5.911, 4.929):
                self.light(x, 0.081, z + 3.585, 1.127, 1.618, 1)
            self.box(0.653, -0.21, z + 3.223, 2.861, 0.655, 2.229, NAVY, "paint")
            opening(self, 0.653, 0.569, z + 3.438, 2.634, 1.832, 3, 1, NAVY)
        if n == "26734":
            self.box(-1.734, -1.793, z + 0.376, 0.733, 0.137, 0.783, self.sign, "paint")
            for x in (-2.006, -1.443):
                self.box(x, -1.793, z - 0.421, 0.071, 0.079, 1.593, WHITE)
        if n in ("29592", "29590", "26738"):
            self.box(-w / 2 + 0.327, -0.658, 3.536, 0.119, 1.373, 0.094, DARK, "paint")
            self.box(
                -w / 2 + 0.327, -0.898, 2.867, 0.126, 0.875, 0.676, self.sign, "paint"
            )

    def photographic(self):
        # Parker's occupies 9 and 11. Keep both original party walls and
        # three roof zones. The May 2024 cross sections show two near
        # identical ridge heights, and a narrow high return on each rear.
        west = self.number == "29595"
        split = -0.852 if west else -0.661
        self.section(-5, 5, -1, 5.389, self.high, axis=1, r=self.peak, s=self.pitch)
        self.section(-5, split, 5.389, 9.91, self.high, axis=1, r=self.peak, s=0.618)
        self.section(split, 5, 5.389, 9.91, 8.693, axis=1, r=5.389, s=0.537)
        if west:
            self.section(-5, 5, 9.91, 15.351, 3.39)
            self.section(-5, 5, 15.351, 20, 2.977, axis=1, r=15.351, s=0.095)
        else:
            self.section(-5, 0.754, 9.91, 13.29, 6.073, axis=1, r=9.91, s=0.198)
            self.section(0.754, 5, 9.91, 13.29, 2.661)
            self.section(-5, 5, 13.29, 20, 2.847, axis=0, r=-2.613, s=0.098)
        self.box(0, -0.081, self.eave - 0.107, self.width, 0.246, 0.151, IRON, "paint")
        self.box(
            0,
            -0.077,
            self.eave + 0.044,
            self.width + 0.031,
            0.211,
            0.107,
            IVORY,
            "stone",
        )
        self.box(0, -0.066, 6.296, self.width + 0.017, 0.201, 0.119, IVORY, "stone")
        if west:
            opening(self, 0, 0.087, 3.983, 2.257, 1.894, 4, 2, WHITE)
            opening(self, 0, 0.088, 6.933, 1.167, 1.816, 2, 2, WHITE)
        else:
            self.casement(0.134, 2.441, 3.982, 1.924, 2)
            self.casement(0.134, 1.238, 6.921, 1.811, 1)
            self.box(0, -0.069, 6.512, self.width, 0.213, 0.079, IVORY, "stone")
        self.pole(
            -self.width / 2 + 0.103, -0.091, 0.061, -0.524, self.eave - 0.093, IRON, 8
        )
        # Adjacent display cases and entry. The dark base, broad left
        # display and narrow right door follow the archival photograph.
        z = 6.903 - self.z
        self.box(
            0, -0.084, z - 0.721, self.width - 0.014, 0.204, 3.812, CHARCOAL, "paint"
        )
        c = -0.691
        opening(self, c, 0.237, z + 0.422, 3.443, 2.146, 1, 1, WHITE)
        for row in range(3):
            h = z + 0.594 + row * 0.54
            self.box(c, -0.401, h, 3.283, 0.101, 0.047, IRON, "paint")
            for j in range(6):
                x = c + 0.508 * (j - 2.5)
                shade = (DARK, (68, 86, 97), ASH)[(row + j) % 3]
                self.box(x, -0.413, h + 0.043, 0.341, 0.098, 0.191, shade, "paint")
                self.box(
                    x - 0.066, -0.429, h + 0.227, 0.137, 0.048, 0.069, DARK, "paint"
                )
                self.box(x, -0.494, h + 0.079, 0.124, 0.077, 0.119, IRON, "paint")
                self.box(x, -0.538, h + 0.094, 0.085, 0.037, 0.083, NAVY, "glass")
        ent = 1.794
        self.box(ent, -0.212, z - 0.306, 1.256, 0.133, 2.974, IVORY, "paint")
        opening(self, ent, 0.299, z + 0.636, 0.932, 1.827, 1, 1, WHITE)
        self.box(ent, -0.335, z - 0.093, 0.929, 0.096, 0.648, IRON, "paint")
        self.box(ent, -0.344, z - 0.187, 1.268, 0.691, 0.185, ASH, "stone")
        self.box(
            ent + 0.341,
            -0.424,
            z + 0.852,
            0.049,
            0.051,
            0.377,
            WHITE,
            "paint",
        )
        self.box(0, -0.302, z + 2.761, self.width - 0.009, 0.669, 0.809, NAVY, "paint")
        self.box(0, -0.311, z + 2.605, self.width - 0.009, 0.737, 0.138, IVORY, "paint")
        if not west:
            from precinct_gallery import sign

            self.box(0, -0.664, z + 2.887, self.width - 0.267, 0.078, 0.541, IVORY)
            sign(self, "parkers", -1.297, 0.724, z + 3.18, 1.989, 0.279, NAVY)
            sign(self, "DIGITAL PRINT", 1.061, 0.724, z + 3.21, 2.101, 0.151, NAVY)
            self.box(0, -0.377, z + 2.352, self.width - 0.117, 0.653, 0.231, NAVY)
            sign(self, "PHOTO AND VIDEO", 0, 0.731, z + 2.466, 3.684, 0.157, GOLD)
            self.box(0, -0.311, z + 3.572, self.width - 0.003, 0.761, 0.08, IRON)
            return
        logo(
            self,
            "PARKERS",
            0,
            0.655,
            z + 3.16,
            self.width - 0.295,
            0.566,
            IVORY,
            None,
        )
        self.box(0, -0.311, z + 3.572, self.width - 0.003, 0.761, 0.08, IRON, "paint")

    def board(self, x, w, z, h, colour, depth=0.16):
        self.box(x, -depth + 0.05, z, w, 0.115, h, colour, "paint")

    def casement(self, x, w, z, h, n=3, d=0.081):
        opening(self, x, d, z, w, h, n, 1, WHITE)
        self.box(x, -d - 0.127, z + h * 0.703, w, 0.05, 0.043, WHITE, "paint")

    def fascia(self, text, c, bg, z, h=0.631):
        logo(self, text, 0, 0.212, z, self.width - 0.065, h, c, bg)

    def coffee_house(self):
        self.mass()
        z = self.base
        timber = (204, 162, 110)
        green = (45, 65, 63)
        self.board(0, 4.934, z - 0.601, 3.517, timber, 0.111)
        self.board(0.766, 2.927, z - 0.408, 0.894, CHARCOAL, 0.151)
        opening(self, -1.391, 0.107, z + 0.017, 1.31, 2.162, 1, 1, green)
        opening(self, 0.795, 0.134, z + 0.488, 2.642, 1.691, 1, 1, green)
        for x, w in ((-1.391, 1.31), (0.795, 2.642)):
            opening(self, x, 0.137, z + 2.343, w, 0.251, 2, 1, green, (83, 67, 64))
        self.board(0, 4.898, z + 2.758, 1.018, timber, 0.182)
        for i in range(4):
            self.box(
                0,
                -0.207,
                z + 2.934 + 0.201 * i,
                4.83,
                0.026,
                0.011,
                (155, 120, 82),
                "paint",
            )
        for text, x, w, h in (
            ("COFFEE", -1.183, 1.937, 3.493),
            ("WOOLSTON", -0.809, 2.703, 3.117),
        ):
            logo(self, text, x, 0.221, z + h, w, 0.409, CHARCOAL, None)
        self.box(0, -0.279, z + 2.656, 4.602, 0.431, 0.239, green, "paint")
        self.box(1.876, -0.293, z + 2.885, 0.699, 0.268, 0.153, CHARCOAL, "paint")
        for x in (1.641, 1.847, 2.049):
            self.lathe(
                x,
                -0.293,
                [(0.098, z + 3.002), (0.143, z + 3.112), (0.035, z + 3.203)],
                (89, 109, 55),
                9,
            )
        for i, text in enumerate(("SUPPORT", "YOUR LOCAL", "CAFFEINE", "DEALER")):
            logo(
                self,
                text,
                1.344,
                0.264,
                z + 1.916 - 0.34 * i,
                1.575,
                0.295,
                IVORY,
                None,
            )
        for x in (-1.129, 1.151):
            self.casement(x, 1.514, z + 3.914, 1.249, 2)
        self.box(0, -0.076, self.eave - 0.069, 4.959, 0.24, 0.149, CHARCOAL, "paint")
        # Two narrow tables on the pavement next to the display, clear of entry.
        for x in (-0.021, 1.622):
            y = -1.026
            h = self.surface(x, y)
            for dx in (-0.553, 0, 0.553):
                lift = 0.724 if dx == 0 else 0.436
                self.box(
                    x + dx,
                    y,
                    h + lift,
                    0.584 if dx == 0 else 0.289,
                    1.196,
                    0.082,
                    timber,
                    "paint",
                )
                for dy in (-0.458, 0.458):
                    self.box(
                        x + dx,
                        y + dy,
                        h - 0.137,
                        0.084,
                        0.084,
                        lift + 0.168,
                        DARK,
                        "paint",
                    )

    def clinic(self):
        # January 2026 street study from the planning application next door.
        from precinct_gallery import sign

        self.mass()
        z, w, b = self.base, self.width, self.box
        blue = (78, 144, 159)
        c = (49, 46, 48)
        grey = (83, 125, 134)
        b(0, -0.067, z - 0.428, w - 0.041, 0.182, 4.104, c)
        opening(self, -1.987, 0.112, z + 0.151, 0.856, 2.411, 1, 1, c)
        opening(self, -0.965, 0.113, z + 0.064, 0.908, 2.523, 1, 1, c)
        b(-1.983, -0.228, z + 0.093, 0.792, 0.036, 1.821, (167, 180, 186))
        b(-0.963, -0.229, z + 0.068, 0.816, 0.041, 1.81, (191, 202, 201))
        b(-0.617, -0.277, z + 0.822, 0.054, 0.083, 0.272, IVORY)
        opening(self, 0.993, 0.132, z + 0.36, 2.727, 2.23, 1, 1, c)
        b(0.996, -0.242, z + 0.423, 2.587, 0.064, 1.562, (197, 211, 216))
        for i in range(3):
            b(
                0.181 + 0.814 * i,
                -0.268,
                z + 0.482,
                0.771,
                0.051,
                0.596,
                ((111, 196, 193), (211, 211, 104), (104, 165, 180))[i],
            )
        b(0, -0.109, z + 2.705, w - 0.028, 0.291, 0.993, WHITE)
        for x, t, h in ((-0.587, 0.271, 3.158), (0.966, 0.296, 1.518)):
            sign(self, "Stepwise", x, t, z + h, 1.842, 0.321, blue)
            for j in range(4):
                b(
                    x - 0.976 + j * 0.079,
                    -t,
                    z + h + 0.101 + 0.036 * j,
                    0.057,
                    0.035,
                    0.069,
                    GOLD if j % 2 else grey,
                )
        b(1.589, -0.263, z + 3.098, 1.522, 0.071, 0.041, blue)
        opening(self, 0.037, 0.076, z + 4.099, 2.405, 1.521, 3, 1, WHITE)
        b(0.037, -0.197, z + 4.448, 2.453, 0.065, 0.064, WHITE)
        for x in (-1.479, 1.557):
            b(x, -0.057, z + 3.981, 0.389, 0.157, 1.829, (64, 58, 67))
        b(0, -0.071, self.eave - 0.084, w, 0.269, 0.117, IVORY)
        b(-w * 0.471, -0.096, 3.741, 0.061, 0.143, 2.328, IRON)

    def offices(self):
        from precinct_gallery import sign

        self.mass()
        z, w, b = self.base, self.width, self.box
        white = (233, 226, 208)
        blue = (39, 89, 156)
        b(0, -0.035, z - 0.289, w - 0.04, 0.163, 3.227, white)
        opening(self, -1.632, 0.139, z + 0.067, 0.919, 2.244, 2, 1, WHITE)
        b(-1.629, -0.263, z + 0.053, 0.921, 0.041, 0.352, WHITE)
        opening(self, 0.594, 0.151, z + 0.41, 3.041, 1.918, 3, 1, WHITE)
        b(0, -0.252, z + 1.756, w - 0.416, 0.076, 0.081, WHITE)
        b(0.544, -0.278, z + 1.154, 3.104, 0.031, 0.063, WHITE)
        b(-0.641, -0.289, z + 1.253, 0.326, 0.027, 0.362, (115, 71, 65))
        b(-0.631, -0.307, z + 1.513, 0.291, 0.032, 0.067, IVORY)
        b(0, -0.163, z + 2.472, w - 0.12, 0.386, 0.427, WHITE)
        b(-2.049, -0.367, z + 2.565, 0.261, 0.058, 0.222, blue)
        sign(self, "Walstone", -1.092, 0.394, z + 2.683, 1.464, 0.284, CHARCOAL)
        b(0.231, -0.354, z + 2.609, 1.016, 0.036, 0.159, CHARCOAL)
        b(1.333, -0.364, z + 2.477, 0.934, 0.054, 0.394, blue)
        b(1.666, -0.398, z + 2.477, 0.093, 0.032, 0.394, (155, 188, 207))
        for c in (-2.293, 2.262):
            b(c, -0.091, z + 2.711, 0.101, 0.176, 3.05, DARK)
            b(c, -0.188, z + 3.474, 0.131, 0.197, 0.304, IRON)
        opening(self, 0.139, 0.099, 3.513, 2.146, 1.659, 4, 1, IVORY)
        for c in (-0.66, 0.93):
            b(c, -0.217, 4.692, 0.515, 0.077, 0.048, WHITE)
        b(0, -0.069, self.eave - 0.154, w, 0.217, 0.146, IVORY)
        b(-2.332, 4.347, self.high - 0.813, 0.382, 0.816, 1.661, (126, 81, 57), "brick")
        b(-2.332, 4.347, self.high + 0.807, 0.432, 0.876, 0.12, ASH, "stone")

    def efes(self):
        self.mass()
        z = self.base
        self.board(0, self.width - 0.059, z - 0.499, 3.532, (228, 223, 212), 0.108)
        self.board(-0.623, 9.237, z - 0.431, 2.959, CHARCOAL)
        opening(self, -4.537, 0.215, z + 0.014, 1.122, 2.223, 1, 1, IRON)
        opening(self, 4.702, 0.144, z + 0.042, 0.961, 2.148, 1, 2, IVORY)
        for x, w in ((-1.624, 4.204), (2.151, 2.871)):
            opening(self, x, 0.213, z + 0.446, w, 1.878, 2, 1, CHARCOAL)
            self.board(x, w - 0.147, z + 0.656, 0.531, (105, 50, 32), 0.381)
            self.board(x, w - 0.213, z + 1.174, 0.131, (63, 125, 148), 0.381)
        self.board(-0.614, 9.253, z + 2.559, 0.649, (126, 174, 201), 0.227)
        logo(self, "EFES", -1.167, 0.253, z + 2.903, 3.11, 0.619, RED, None)
        logo(self, "KEBAB AND PIZZA", 1.837, 0.253, z + 2.842, 3.342, 0.288, RED, None)
        for x in (-2.812, 2.517):
            self.casement(x, 2.102, z + 3.633, 1.465, 3)
        self.box(
            0, -0.104, self.eave - 0.087, self.width, 0.29, 0.138, CHARCOAL, "paint"
        )

        self.bus_shelter()

    def bus_shelter(self):
        # May 2024 returns in the footprint of the photographed stop.
        # The road side is open. A shallow, sloping canopy covers the bench.
        lo, hi = -3.193, 0.542
        y = -2.488
        for x in (lo, -1.315, hi):
            self.box(x, y, -0.648, 0.082, 0.106, 2.954, CHARCOAL, "paint")
        self.box(hi, -3.409, -0.646, 0.121, 0.11, 3.031, CHARCOAL, "paint")
        self.box(-1.327, y, 0.123, 3.812, 0.063, 2.131, (101, 125, 131), "glass")
        self.box(-1.327, y - 0.03, 2.189, 3.817, 0.126, 0.128, CHARCOAL, "paint")
        self.box(-1.327, y - 0.03, 0.121, 3.817, 0.124, 0.088, CHARCOAL, "paint")
        self.box(hi, -2.951, 0.015, 0.121, 1.033, 2.341, CHARCOAL, "paint")
        for x in (hi - 0.074, hi + 0.074):
            self.box(x, -2.951, 0.16, 0.04, 0.876, 2.012, (139, 112, 100), "paint")
            self.box(x, -2.951, 1.447, 0.052, 0.736, 0.401, (182, 146, 96), "paint")
        for x in (-2.719, -1.614, -0.509):
            self.box(x, -2.841, -0.516, 0.087, 0.121, 0.816, RED, "paint")
        self.box(-1.614, -2.841, 0.312, 2.303, 0.247, 0.129, RED, "paint")
        self.box(-0.224, -2.564, 1.007, 0.652, 0.086, 0.857, IVORY, "paint")
        self.box(-0.224, -2.631, 1.606, 0.596, 0.058, 0.172, NAVY, "paint")
        for side in (-1, 1):
            self.box(
                -1.299,
                -2.918 + side * 0.691,
                2.344 - side * 0.075,
                4.042,
                0.127,
                0.114,
                ASH,
                "paint",
            )
        self.poly(
            [
                (-3.32, -3.667, 2.501),
                (0.72, -3.667, 2.501),
                (0.72, -2.159, 2.351),
                (-3.32, -2.159, 2.351),
            ],
            ASH,
            "paint",
        )
        for x in (lo, -1.315, hi):
            self.box(x, -2.913, 2.221, 0.122, 1.484, 0.149, IRON, "paint")

    def plaice(self):
        self.mass()
        z = self.base
        self.board(0, self.width - 0.061, z - 0.476, 3.447, ASH, 0.137)
        self.board(-0.212, 4.766, z - 0.318, 3.164, (208, 203, 186), 0.176)
        opening(self, -0.793, 0.236, z + 0.489, 3.349, 1.854, 2, 1, CHARCOAL)
        opening(self, 1.749, 0.241, z + 0.039, 1.132, 2.286, 1, 1, CHARCOAL)
        logo(self, "TASTY PLAICE", -0.108, 0.282, z + 2.723, 5.12, 0.681, IVORY, NAVY)
        self.casement(0.272, 2.411, z + 3.887, 1.704, 3)
        self.box(0, -0.106, self.eave - 0.08, self.width, 0.302, 0.12, IVORY, "paint")
        self.box(
            2.751, -0.161, z - 0.392, 0.089, 0.111, self.eave + 0.351, CHARCOAL, "paint"
        )
        self.box(2.142, -0.58, z + 3.571, 0.109, 1.169, 0.087, CHARCOAL, "paint")
        self.box(2.142, -0.835, z + 3.053, 0.123, 0.718, 0.543, NAVY, "paint")
        for side in (-1, 1):
            self.angles.append((side * pi / 2, 2.142, -0.835))
            self.box(0, -0.071, z + 3.292, 0.449, 0.031, 0.076, GOLD, "paint")
            self.angles.pop()

    def woolston_cafe(self):
        self.mass()
        z = self.base
        wine = (106, 49, 51)
        self.box(0, -0.067, z - 0.561, self.width - 0.048, 0.226, 0.995, CLAY, "brick")
        opening(self, -0.71, 0.183, z + 0.547, 3.918, 1.868, 4, 1, wine)
        self.box(-0.71, -0.286, z + 2.024, 3.901, 0.058, 0.053, wine, "paint")
        opening(self, 2.026, 0.184, z + 0.051, 1.215, 2.381, 1, 1, wine)
        self.box(0, -0.25, z + 2.511, self.width - 0.043, 0.586, 0.924, wine, "paint")
        for i in range(6):
            self.box(
                0,
                -0.548,
                z + 2.576 + 0.15 * i,
                self.width - 0.074,
                0.023,
                0.016,
                (80, 32, 32),
                "paint",
            )
        logo(self, "WOOLSTON CAFE", 0, 0.568, z + 3.091, 5.313, 0.569, IVORY, None)
        for x, text in ((-1.395, "RESTAURANT"), (0.945, "BREAKFAST")):
            logo(self, text, x, 0.569, z + 2.657, 2.021, 0.225, wine, IVORY)
        self.box(-0.209, -0.164, z + 3.48, 2.78, 0.463, 1.881, IVORY, "paint")
        self.casement(-0.209, 2.387, z + 3.738, 1.329, 3, 0.477)
        self.box(-0.209, -0.224, z + 5.219, 2.856, 0.603, 0.144, IRON, "paint")
        self.box(0, -0.07, self.eave - 0.042, self.width, 0.249, 0.101, IVORY, "paint")

    def dragons_den(self):
        from precinct_gallery import sign

        self.section(-12, 12, -1, self.cut, self.high, axis=0, r=0.174, s=0.584)
        self.section(-12, 12, self.cut, 51, self.back)
        z, w, b = self.base, self.width, self.box
        green = (48, 107, 89)
        b(0, -0.079, z - 0.443, w - 0.056, 0.213, 5.918, WHITE)
        for j in range(9):
            b(
                0,
                -0.195,
                z + 3.303 + j * 0.235,
                w - 0.097,
                0.042,
                0.014,
                (167, 171, 164),
            )
        b(0, -0.081, z + 5.412, w - 0.036, 0.37, 0.104, ASH)
        b(0, -0.212, z + 2.333, w - 0.128, 0.222, 0.842, green)
        sign(self, "DRAGONS DEN", 0, 0.349, z + 2.821, 3.744, 0.298, IVORY)
        b(0, -0.318, z + 2.497, 3.343, 0.064, 0.044, IVORY)
        for side in (-1, 1):
            b(side * 2.242, -0.334, z + 2.556, 0.399, 0.067, 0.411, IVORY)
            b(side * 2.242, -0.381, z + 2.674, 0.141, 0.042, 0.197, green)
        opening(self, -0.902, 0.234, z + 0.307, 2.838, 1.697, 2, 1, green)
        opening(self, 0.957, 0.239, z + 0.061, 0.969, 1.967, 1, 1, green)
        opening(self, 1.963, 0.224, z + 0.192, 0.755, 1.836, 1, 1, green)
        for x, width in ((-0.912, 2.896), (1.461, 1.896)):
            b(x, -0.28, z + 2.074, width, 0.268, 0.233, (193, 191, 172))
        for x in (-1.561, -0.526, -0.226):
            b(x, -0.369, z + 1.064, 0.267, 0.038, 0.324, IVORY)
        b(0.972, -0.361, z + 0.871, 0.852, 0.093, 0.064, WHITE)

    def gabled_shops(self):
        self.mass()
        z = self.base
        w = self.width
        if self.number == "29589":
            self.frontage()
            self.board(0, w - 0.114, z + 2.559, 0.709, IVORY, 0.31)
            self.gable_face(0, w, self.eave, self.high - self.eave, 0.175, self.wall)
            for h, sw, ht in ((3.778, 2.059, 1.646), (6.701, 1.694, 1.31)):
                opening(self, 0, 0.107, h, sw, ht, 2, 2, WHITE)
                # Segmental head and white return, kept proud of the brick.
                for j in range(16):
                    a, b = pi * j / 16, pi * (j + 1) / 16
                    for dia, ink, dep, role in (
                        (0, (77, 88, 90), 0.221, "glass"),
                        (1, IVORY, 0.244, "paint"),
                    ):

                        def pt(t, f, sw=sw, dep=dep, z=h + ht):
                            return (0.5 * sw * cos(t) * f, -dep, z + 0.335 * sin(t) * f)

                        if dia:
                            self.poly(
                                [
                                    pt(a, 1.244),
                                    pt(b, 1.244),
                                    pt(b, 0.927),
                                    pt(a, 0.927),
                                ],
                                ink,
                                role,
                            )
                        else:
                            self.poly([pt(a, 1), pt(b, 1), pt(0, 0)], ink, role)
                self.box(0, -0.244, h + ht - 0.014, 0.087, 0.064, 0.327, IVORY, "paint")
            for side in (-1, 1):
                self.box(
                    side * 1.178, -0.139, 3.712, 0.128, 0.231, 1.883, IVORY, "paint"
                )
            return
        # Shorter paired bay in front of a deeper ridge, beside the cafe.
        self.board(0, w - 0.072, z - 0.472, 3.576, (213, 205, 181))
        opening(self, -1.831, 0.183, z + 0.074, 1.105, 2.164, 1, 1, IRON)
        opening(self, 0.687, 0.189, z + 0.419, 3.542, 1.848, 2, 1, IRON)
        self.board(0, w - 0.148, z + 2.506, 0.657, (191, 149, 64), 0.22)
        self.box(0, -0.199, 3.361, 4.162, 0.752, 2.429, IVORY, "paint")
        self.casement(0, 2.688, 3.803, 1.712, 3, 0.609)
        for s in (-1, 1):
            opening(self, s * 1.759, 0.602, 3.812, 0.402, 1.704, 1, 2, WHITE)
        self.gable_face(0, 4.345, 5.77, 1.518, 0.691, IVORY)
        self.gable_face(0, 5.731, 6.091, 2.117, 0.187, (220, 214, 189))
        self.box(0, -0.384, 5.679, 4.343, 0.714, 0.134, IVORY, "paint")

    def rendered_end(self):
        self.parade()
        # A pale blank gable facing the memorial above the lower pizza shop.
        self.angles.append((pi / 2, 5.207, 4.134))
        self.box(0, -0.043, 3.715, 8.183, 0.09, 5.989, IVORY, "paint")
        self.poly(
            [(-4.101, -0.087, 9.662), (4.101, -0.087, 9.662), (0.053, -0.087, 12.029)],
            IVORY,
            "paint",
        )
        self.box(0.208, -0.099, 3.776, 0.077, 0.096, 7.946, (175, 164, 149), "paint")
        self.angles.pop()

    def villa_door(self, x, d, z, fine):
        b = self.box
        c = IVORY if fine else (222, 216, 194)
        # Semicircular fanlight and stepped arch surround.
        spring = z + 2.067
        radius = 0.657 if fine else 0.742
        for side in (-1, 1):
            b(x + side * (radius + 0.095), -d - 0.076, z - 0.14, 0.207, 0.189, 2.211, c)
            b(
                x + side * (radius + 0.11),
                -d - 0.097,
                spring - 0.071,
                0.282,
                0.267,
                0.089,
                c,
            )
        for j in range(22):
            a = pi * j / 22
            b1 = pi * (j + 1) / 22

            def arc(t, r, l):
                return (x + r * cos(t), -d - l, spring + r * sin(t))

            self.poly(
                [
                    arc(a, radius, 0.127),
                    arc(a, radius + 0.194, 0.127),
                    arc(b1, radius + 0.194, 0.127),
                    arc(b1, radius, 0.127),
                ],
                c,
            )
            self.poly(
                [
                    arc(a, radius, 0.015),
                    arc(a, radius, 0.129),
                    arc(b1, radius, 0.129),
                    arc(b1, radius, 0.015),
                ],
                ASH,
            )
            self.poly(
                [
                    arc(a, radius + 0.194, 0.019),
                    arc(a, radius + 0.194, 0.13),
                    arc(b1, radius + 0.194, 0.13),
                    arc(b1, radius + 0.194, 0.019),
                ],
                c,
            )
            self.poly(
                [
                    (x, -d - 0.042, spring),
                    arc(a, radius, 0.043),
                    arc(b1, radius, 0.043),
                ],
                (54, 66, 69),
                "glass",
            )
        b(x, -d - 0.037, z - 0.079, 2 * radius, 0.062, 2.157, c)
        b(x, -d - 0.081, z, 0.993, 0.056, 2.034, (43, 37, 39))
        b(x, -d - 0.104, z + 0.901, 0.318, 0.028, 0.057, (165, 139, 87))
        b(x + 0.372, -d - 0.119, z + 0.963, 0.044, 0.08, 0.141, (177, 146, 101))
        b(x, -d - 0.139, z - 0.156, 1.527, 0.321, 0.172, ASH)
        if fine:
            for angle in (0.773, 1.571, 2.368):
                self.poly(
                    [
                        (x, -d - 0.052, spring),
                        arc(angle - 0.027, radius, 0.052),
                        arc(angle + 0.027, radius, 0.052),
                    ],
                    c,
                )
        else:
            opening(self, x, d + 0.101, z + 3.534, 0.706, 1.559, 1, 2, c)
            for j in range(16):
                a, t = pi * j / 16, pi * (j + 1) / 16

                def upper(t, r):
                    return (x + r * cos(t), -d - 0.165, z + 5.087 + r * sin(t))

                self.poly(
                    [
                        upper(a, 0.369),
                        upper(a, 0.501),
                        upper(t, 0.501),
                        upper(t, 0.369),
                    ],
                    c,
                )
                self.poly(
                    [(x, -d - 0.163, z + 5.087), upper(a, 0.371), upper(t, 0.371)],
                    (69, 77, 82),
                    "glass",
                )

    def villa(self):
        """50 and 52 share a hipped roof. 54 is the detached eastern villa."""
        from itertools import pairwise

        import numpy as np
        from city_victoria_shops import frame

        b = self.box
        east = self.number == "29891"
        joint = self.number == "29892"
        stock = (158, 142, 103) if east else (151, 137, 105)
        framec = IVORY if east else (209, 197, 165)
        slate = (68, 68, 64)
        # Transform the shared parcels to the same tangent before clipping.
        edge = 0
        _, u, v, o, _ = frame(
            surveyed()["way/772929891" if east else "way/772929893"], edge
        )
        vec = np.stack([u, v]).T
        rows = np.stack([self.u, self.v])
        part = sh.Polygon((self.q @ rows + self.origin - o) @ vec)
        axes = rows @ vec
        self.angles.append((atan2(axes[1, 0], axes[0, 0]), *(rows @ (o - self.origin))))
        X, Y = (-5.481, 5.486) if east else (-8.846, 1.818)
        edge = -0.085 if east else -0.323
        rear = 8.812 if east else 11.022
        eve = (28.747 if east else 27.986) - self.z
        crown = (30.887 if east else 30.418) - self.z
        front = part.intersection(sh.box(X, -1, Y, rear))
        rest = part.difference(sh.box(X, -1, Y, rear))
        # Two facets meet a short east-west ridge at 54. The shared roof
        # rises to the longer perpendicular ridge observed at 50 and 52.
        a, b0, c, d = (X, edge), (Y, edge), (Y, rear), (X, rear)
        if east:
            u, v = (-1.228, 4.502), (1.085, 4.502)
            facets = ((a, b0, v, u), (b0, c, v), (c, d, u, v), (d, a, u))
        else:
            u, v = (-3.578, 4.52), (-3.578, 7.229)
            facets = ((a, b0, u), (b0, c, v, u), (c, d, v), (d, a, u, v))

        def height(p):
            return eve + (crown - eve) * min(
                (p[0] - X) / (u[0] - X),
                (Y - p[0]) / (Y - v[0]),
                (p[1] - edge) / (u[1] - edge),
                (rear - p[1]) / (rear - v[1]),
            )

        for facet in facets:
            for face in sh.get_parts(front.intersection(sh.Polygon(facet))):
                if face.area < 0.001:
                    continue
                for tri in sh.get_parts(sh.constrained_delaunay_triangles(face)):
                    self.poly(
                        [
                            (*p, height(p))
                            for p in sh.orient_polygons(tri).exterior.coords[:-1]
                        ],
                        slate,
                        "tile",
                    )
                for p, t in pairwise(sh.orient_polygons(face).exterior.coords):
                    if (
                        np.linalg.norm(np.subtract(t, p)) < 0.001
                        or front.boundary.distance(sh.Point(np.mean([p, t], axis=0)))
                        > 1.0e-6
                    ):
                        continue
                    self.poly(
                        [(*p, -1.864), (*t, -1.864), (*t, height(t)), (*p, height(p))],
                        stock if p[1] + t[1] < 0.4 else (146, 82, 59),
                        "brick",
                    )
        for lower, upper, rise in (
            [(0, 23, 25.953)]
            if east
            else [
                (0, 10.137, 27.982),
                (10.137, 12.672, 28.043),
                (12.672, 15.551, 27.008),
                (15.551, 22, 25.698),
            ]
        ):
            prism(
                self,
                rest.intersection(sh.box(-25, lower, 25, upper)),
                -1.69,
                rise - self.z,
                (149, 85, 57),
                "brick",
                roof=slate,
            )
        self.angles.pop()
        width = self.width
        t0 = 22.856 if east else 22.566
        z = t0 - self.z
        b(0, -0.071, eve - 0.113, width, 0.226, 0.164, slate)
        b(0, -0.146, eve - 0.066, width, 0.398, 0.067, CHARCOAL)
        for x in np.linspace(
            -width / 2 + 0.213, width / 2 - 0.228, round(width / 0.491)
        ):
            b(x, -0.11, eve - 0.233, 0.083, 0.205, 0.172, framec)
        left = -3.265 if east else -1.987
        xset = (left, 3.203) if east else ((left,) if joint else (0.091,))
        for x in xset:
            for i in (0, 1):
                f = z + 0.658 + 2.77 * i
                wide = 1.394 if east else 1.302
                hh = 1.742 if east else 1.597
                b(x, -0.042, f - 0.113, wide + 0.412, 0.125, hh + 0.288, framec)
                opening(
                    self,
                    x,
                    0.111,
                    f,
                    wide,
                    hh,
                    3 if east else 1,
                    4 if east else 2,
                    IVORY,
                )
                b(x, -0.263, f + hh * 0.5, wide + 0.042, 0.057, 0.053, IVORY)
        if east:
            opening(self, 0, 0.109, z + 3.401, 1.304, 1.774, 3, 4, IVORY)
            self.villa_door(0, 0.082, z, True)
            self.paving(sh.box(-1.588, -4.946, 1.561, -0.204))
            for d in (-1, 1):
                for j in range(3):
                    self.shrub(
                        (2.113 + 0.708 * j) * d, -0.945, 0.374, 0.587, 436 + j + 4 * d
                    )
        if joint:
            self.villa_door(1.266, 0.114, z, False)
            self.paving(sh.box(-2.511, -4.639, 3.438, -0.197))
            for j in range(2):
                self.shrub(-3.071, -0.923 - j * 0.515, 0.451, 0.861, 588 + j)
            for x in (-2.702, 2.495):
                b(x, 2.788, 28.35 - self.z, 0.467, 0.946, 2.61, stock, "brick")
                b(x, 2.787, 30.891 - self.z, 0.566, 1.038, 0.152, CHARCOAL)
                for yy in (2.561, 3.018):
                    self.pole(x, yy, 0.121, 31.002 - self.z, 31.389 - self.z, HEATH, 8)
        if not east and not joint:
            # The side return beyond the gate is the west portion of 50.
            self.angles.append((pi / 2, 1.499, 1.832))
            for h in (0.581, 3.462):
                opening(self, 0, 0.061, z + h, 0.953, 1.479, 1, 2, IVORY)
            self.angles.pop()
            b(0.196, 13.035, 25.697 - self.z, 0.694, 0.82, 4.284, stock, "brick")

    def takeaway(self):
        """End pair at 16 and 18, captured before refitting the opposite shops."""
        from precinct_gallery import sign

        wide = self.number == "82182"
        self.mass()
        b = self.box
        w = self.width
        base = self.base
        dark = (32, 31, 33)
        f = (136, 116, 77) if wide else dark
        b(0, -0.121, base + 2.342, w - 0.081, 0.274, 0.764, dark)
        b(0, -0.078, base + 3.089, w - 0.046, 0.158, 0.082, IRON)
        b(0, -0.063, base + 5.41, w - 0.023, 0.19, 0.228, IVORY)
        for i in range(14 if wide else 8):
            b(
                -w * 0.5 + 0.279 + i * 0.543,
                -0.135,
                base + 5.241,
                0.104,
                0.232,
                0.223,
                IVORY,
            )
        if wide:
            for x in (-2.233, 1.826):
                opening(self, x, 0.077, base + 3.341, 1.197, 1.719, 1, 2, IVORY)
            b(-0.111, -0.163, base + 3.354, 0.124, 0.272, 0.934, (170, 151, 122))
            b(-0.11, -0.292, base + 3.373, 0.158, 0.081, 0.897, ASH)
            b(0, -0.258, base + 2.384, 6.407, 0.024, 0.304, (137, 40, 27))
            sign(
                self,
                "KEBAB CENTRE",
                0,
                0.294,
                base + 2.732,
                6.193,
                0.501,
                (232, 197, 128),
            )
            for side in (-1, 1):
                b(
                    side * 3.594,
                    -0.277,
                    base + 2.422,
                    0.636,
                    0.052,
                    0.533,
                    (117, 67, 40),
                )
                b(side * 3.59, -0.31, base + 2.475, 0.466, 0.03, 0.149, (73, 109, 49))
        else:
            opening(
                self, 0.031, 0.088, base + 3.255, 1.779, 1.921, 1, 1, (134, 108, 82)
            )
            for x in (-0.456, 0.518):
                b(x, -0.198, base + 3.264, 0.084, 0.058, 1.924, (132, 108, 81))
            b(0.027, -0.203, base + 4.793, 1.873, 0.054, 0.078, (132, 108, 81))
            sign(self, "OCEAN BLUE", -0.255, 0.281, base + 2.761, 3.122, 0.299, IVORY)
            sign(self, "16", 1.863, 0.281, base + 2.888, 0.22, 0.103, IVORY)
            # Unlit end-blade over the shared pavement.
            b(-2.045, -0.452, base + 2.514, 0.069, 0.698, 0.417, NAVY)
        b(0, -0.075, base - 0.242, w - 0.182, 0.196, 2.619, f)
        off = -0.109 if wide else -0.259
        leaf = 1.582 if wide else 0.847
        opening(
            self,
            off,
            0.154,
            base + 0.071,
            leaf,
            2.135,
            2 if wide else 1,
            1,
            f,
            (63, 76, 76),
        )
        for z in [0.961, 1.988] if wide else [0.966]:
            b(off, -0.301, base + z, leaf + 0.054, 0.045, 0.091, f)
        if wide:
            self.ring(off, -0.328, base + 1.071, 0.183, 0.203, (198, 183, 151), 28)
        for side in (-1, 1):
            inner = off + side * (leaf * 0.5 + 0.196)
            outer = side * (w * 0.5 - 0.226)
            x = (outer + inner) * 0.5
            span = abs(outer - inner)
            heel = 0.53 if wide else 0.276
            opening(
                self, x, 0.153, base + heel, span, 2.219 - heel, 1, 1, f, (61, 83, 86)
            )
            if wide:
                b(x, -0.273, base + 1.96, span, 0.051, 0.064, f)
            else:
                sign(
                    self,
                    "FISH & CHIPS",
                    x,
                    0.271,
                    base + 1.404,
                    span - 0.066,
                    0.108,
                    IVORY,
                )
                for xx in (x - 0.212, x + 0.219):
                    b(xx, -0.254, base + 0.672, 0.293, 0.054, 0.08, (154, 69, 59))
                    for s in (-1, 1):
                        b(
                            xx + s * 0.081,
                            -0.257,
                            base + 0.303,
                            0.029,
                            0.037,
                            0.374,
                            dark,
                        )

    def spitfire(self):
        """Single low, sloping shop with white front by the crossing."""
        from precinct_gallery import sign

        b = self.box
        # EA 2024 falls to the rear. A low return remains within the
        # mapped plot behind the street wall and its narrow timber gate.
        wood = (93, 65, 42)
        whole = self.shape
        main = whole.intersection(sh.box(-4, -1, 1.706, 3.103))
        rear = whole.intersection(sh.box(-4, 3.103, 3, 6))
        prism(
            self,
            main,
            -1.316,
            3.991,
            IVORY,
            "paint",
            axis=1,
            ridge=0,
            rise=0.433,
            roof=(92, 70, 56),
        )
        prism(self, rear, -1.192, 0.691, ASH, "paint", roof=ASH)
        b(2.108, 1.579, -1.207, 0.777, 3.085, 1.556, ASH, "stone")
        for j in range(7):
            b(1.771 + j * 0.116, 0.249, -0.136, 0.104, 0.063, 2.37, (124, 101, 80))
        for h in (0.418, 1.76):
            b(2.113, 0.202, h, 0.801, 0.061, 0.119, wood)
        b(-0.419, -0.051, 3.837, 4.142, 0.176, 0.181, CLAY, "brick")
        b(-0.403, -0.082, 3.989, 4.218, 0.204, 0.054, CHARCOAL)
        # Left-hand doorway and separate little tiled hood.
        opening(self, -1.904, 0.07, 0.229, 0.793, 2.039, 1, 1, wood)
        b(-1.902, -0.215, 0.364, 0.794, 0.034, 0.696, (132, 165, 177))
        b(-1.91, -0.144, 0.107, 1.052, 0.318, 0.127, ASH)
        self.hood(-1.837, 1.395, 2.364, 0.617, (102, 81, 65))
        for t in (-1, 1):
            b(-1.904 + t * 0.466, -0.104, 2.264, 0.087, 0.307, 0.211, wood)
        # Two lights on a pale solid plinth with bright printed boards.
        opening(self, 0.133, 0.085, 0.768, 2.607, 1.591, 2, 1, wood, (67, 82, 78))
        b(0.137, -0.222, 0.647, 2.944, 0.168, 0.089, wood)
        b(0.141, -0.082, 0.082, 2.768, 0.18, 0.573, IVORY)
        sign(self, "FRESH ICE CREAM", 0.125, 0.186, 0.397, 2.184, 0.141, DARK)
        b(0.808, -0.189, 0.827, 1.202, 0.036, 1.236, (203, 138, 57))
        b(0.799, -0.216, 0.854, 1.203, 0.027, 0.368, (160, 59, 59))
        for i, c in enumerate(
            ((116, 150, 90), (220, 157, 71), (196, 80, 98), (155, 191, 145))
        ):
            b(0.376 + 0.284 * i, -0.244, 0.936, 0.164, 0.023, 0.246, c)
        sign(self, "PIZZA", 0.824, 0.238, 1.541, 0.811, 0.139, RED)
        for i in range(5):
            b(0.817, -0.218, 1.737 + i * 0.059, 0.88, 0.021, 0.024, (107, 54, 38))
        sign(self, "ICE CREAM", -0.509, 0.223, 2.123, 0.96, 0.084, (224, 138, 143))
        # Scalloped striped awning, crest board, baskets and cone blade.
        for i in range(24):
            x = -1.275 + i * 0.114
            c = (199, 195, 180) if i % 2 else WHITE
            self.poly(
                [
                    (x, -0.662, 2.37),
                    (x + 0.114, -0.662, 2.37),
                    (x + 0.114, -0.028, 2.637),
                    (x, -0.028, 2.637),
                ],
                c,
                "paint",
            )
            b(x + 0.057, -0.656, 2.257, 0.114, 0.048, 0.122, c)
            self.poly(
                [
                    (x, -0.684, 2.264),
                    (x + 0.057, -0.684, 2.222),
                    (x + 0.114, -0.684, 2.264),
                ],
                c,
                "paint",
            )
        for j, word in enumerate(("SPITFIRE", "PIZZA", "STONE", "BAKED")):
            z = 3.799 - 0.281 * j
            b(
                0.122,
                -0.147,
                z - 0.135,
                1.521,
                0.174,
                0.269,
                (68 + j * 4, 52 + j * 4, 39 + j * 4),
            )
            sign(self, word, 0.117, 0.245, z, 1.342, 0.149, (209, 187, 150))
        for side in (-1, 1):
            x = 0.125 + 1.104 * side
            self.lathe(
                x, -0.224, [(0.083, 2.974), (0.182, 3.113), (0.192, 3.168)], wood, 9
            )
            self.lathe(
                x,
                -0.223,
                [(0.177, 3.131), (0.209, 3.206), (0.104, 3.273), (0.009, 3.322)],
                (69, 91, 64),
                11,
            )
        b(1.544, -0.198, 2.761, 0.042, 0.058, 1.109, CHARCOAL)
        b(1.66, -0.186, 3.198, 0.249, 0.049, 0.036, CHARCOAL)
        self.lathe(
            1.842,
            -0.16,
            [(0.012, 2.983), (0.151, 3.437), (0.141, 3.49)],
            (195, 116, 46),
            12,
        )
        self.lathe(
            1.843,
            -0.158,
            [
                (0.123, 3.448),
                (0.175, 3.531),
                (0.147, 3.651),
                (0.062, 3.704),
                (0.012, 3.734),
            ],
            (199, 92, 125),
            12,
        )

    def barbers(self):
        from precinct_gallery import sign

        self.mass()
        b = self.box
        z = self.base
        dark = (53, 50, 50)
        w = self.width
        b(0, -0.093, z - 0.36, w, 0.224, 3.342, dark)
        b(0, -0.183, z + 2.417, w, 0.381, 0.614, (67, 67, 65))
        opening(self, 0.074, 0.154, z + 0.104, 0.936, 2.205, 1, 1, IVORY)
        b(0.077, -0.274, z + 0.107, 0.929, 0.063, 0.609, dark)
        b(0.077, -0.318, z + 0.711, 1.033, 0.051, 0.047, IVORY)
        for x in (-1.043, 1.135):
            opening(self, x, 0.161, z + 0.422, 1.016, 1.899, 1, 1, IVORY)
        b(0.073, -0.303, z + 1.953, 3.359, 0.043, 0.063, IVORY)
        sign(self, "RALPHS BARBER SHOP", 0, 0.402, z + 2.669, 3.056, 0.196, IVORY)
        for x in (-1.724, 1.724):
            self.ring(x, -0.397, z + 2.661, 0.015, 0.069, IVORY, 16)
        # Barber pole high on the pier between the stair light and casement.
        b(-1.992, -0.607, z + 2.651, 0.092, 0.918, 0.438, dark)
        for h in range(10):
            self.pole(
                -1.114,
                -0.268,
                0.095,
                z + 3.247 + h * 0.061,
                z + 3.31 + h * 0.061,
                [RED, WHITE][h % 2],
                10,
            )
        for h in (3.173, 3.854):
            self.pole(-1.114, -0.266, 0.119, z + h, z + h + 0.087, IRON, 10)
        for x, span, cols in ((-1.743, 0.477, 1), (0.509, 2.402, 3)):
            opening(self, x, 0.082, z + 3.571, span, 1.374, cols, 1, IVORY)
            b(x, -0.215, z + 4.623, span, 0.046, 0.048, IVORY)
        b(0, -0.097, 5.563, w, 0.544, 0.138, ASH)

    def parade_oriel(self, dark):
        from itertools import pairwise
        from math import hypot

        b = self.box
        c = (45, 48, 50) if dark else IVORY
        z = self.base + 3.044
        x = 0.343 if dark else 0.026
        points = [
            (x - 1.126, 0.0),
            (x - 0.681, -0.594),
            (x + 0.693, -0.594),
            (x + 1.124, 0.0),
        ]
        for i, (a, h) in enumerate(pairwise(points)):
            dx, dy = h[0] - a[0], h[1] - a[1]
            span = hypot(dx, dy)
            self.angles.append(
                (atan2(dy, dx), (a[0] + h[0]) * 0.5, (a[1] + h[1]) * 0.5)
            )
            b(0, 0.314, z, span + 0.013, 0.632, 2.283, c)
            opening(
                self,
                0,
                0.019,
                z + 0.373,
                span - 0.184,
                1.683,
                1 if dark or i != 1 else 2,
                2,
                IVORY,
            )
            b(0, -0.023, z + 2.182, span + 0.068, 0.155, 0.158, c)
            b(0, 0.099, z + 2.279, span + 0.184, 0.521, 0.084, CHARCOAL)
            b(0, 0.069, z - 0.048, span + 0.085, 0.283, 0.116, c)
            if dark:
                b(0, -0.123, z + 0.483, span - 0.217, 0.026, 0.295, (117, 154, 161))
            self.angles.pop()
        b(x, -0.268, z + 2.273, 1.643, 0.696, 0.104, CHARCOAL)
        b(x, -0.221, z - 0.07, 1.421, 0.621, 0.127, c)

    def parade_three(self):
        from precinct_gallery import sign

        b = self.box
        w = self.width
        z = self.base
        self.mass()
        dark = (38, 36, 35)
        if self.number == "26732":
            # High weatherboard parapet with two small square windows.
            for j in range(19):
                b(0, -0.089, z + 2.896 + j * 0.179, w, 0.213, 0.165, (151, 153, 154))
            b(0, -0.167, z + 6.218, w + 0.158, 0.422, 0.148, WHITE)
            b(0, -0.188, z + 6.343, w + 0.238, 0.576, 0.064, dark)
            for x in (-1.336, 1.31):
                opening(self, x, 0.243, z + 4.102, 1.271, 1.093, 2, 1, WHITE)
            b(0, -0.09, z - 0.329, w, 0.244, 3.121, dark)
            opening(self, -0.576, 0.19, z + 0.251, 3.181, 2.041, 1, 1, IVORY)
            opening(self, 1.738, 0.181, z + 0.069, 0.976, 2.229, 1, 1, ASH)
            b(-0.578, -0.302, z + 0.294, 3.246, 0.049, 0.851, (166, 171, 167))
            b(-0.578, -0.334, z + 1.091, 3.284, 0.051, 0.053, IVORY)
            b(0, -0.137, z + 2.419, w - 0.073, 0.324, 0.576, (217, 205, 196))
            sign(self, "KT NAILS", -0.196, 0.324, z + 2.721, 3.32, 0.324, (159, 77, 79))
            return
        salon = self.number == "26730"
        self.parade_oriel(salon)
        b(0, -0.063, z - 0.317, w, 0.184, 3.147, dark)
        b(0, -0.149, z + 2.326, w, 0.324, 0.619, dark)
        if salon:
            gold = (219, 194, 137)
            sign(self, "FOCUS 36", -0.491, 0.338, z + 2.628, 3.205, 0.274, gold)
            sign(self, "HAIR SALON", 1.531, 0.338, z + 2.631, 1.113, 0.092, gold)
            opening(
                self, -0.526, 0.172, z + 0.104, 3.283, 2.147, 2, 1, dark, (100, 97, 86)
            )
            opening(self, 1.895, 0.154, z + 0.067, 0.881, 2.177, 1, 1, IVORY)
            b(1.887, -0.298, z + 0.637, 0.732, 0.038, 1.134, (114, 160, 180))
            for x in (-1.688, -0.785, 0.176):
                b(x, -0.283, z + 0.296, 0.364, 0.061, 0.498, (181, 163, 141))
            for x in (-0.926, 1.743):
                b(x, -0.166, z + 3.243, 0.349, 0.219, 0.091, IRON)
                b(x, -0.232, z + 3.287, 0.331, 0.127, 0.056, IVORY)
        else:
            # The 34a listing predates Woolston Eyecare's current identity.
            sign(self, "SEFTON & CO", 0, 0.333, z + 2.642, 2.702, 0.197, IVORY)
            sign(self, "34", 2.032, 0.333, z + 2.673, 0.166, 0.093, WHITE)
            opening(self, -0.964, 0.124, z + 0.548, 2.211, 1.692, 1, 1, (80, 59, 49))
            b(-0.964, -0.23, z + 1.894, 2.198, 0.043, 0.328, (209, 202, 174))
            b(-1.659, -0.12, z + 3.174, 0.285, 0.196, 0.247, (134, 55, 50))
            sign(self, "OPTICIANS", -0.93, 0.251, z + 0.806, 1.288, 0.124, IVORY)
            opening(self, 0.702, 0.171, z + 0.059, 0.803, 2.178, 1, 1, (77, 55, 46))
            b(0.709, -0.286, z + 1.519, 0.443, 0.056, 0.189, NAVY)
            b(1.668, -0.113, z + 0.034, 0.872, 0.232, 2.24, (66, 47, 40))
            b(1.667, -0.248, z + 0.882, 0.314, 0.047, 0.072, IRON)
        b(0, -0.114, self.eave - 0.167, w, 0.271, 0.141, dark)

    def theatre_pair(self):
        # No. 27 lost its street gable between the 2013 and 2018 photographs.
        # The May 2024 roof still carries a broad, flat dormer behind the eaves.
        from precinct_gallery import sign

        if self.number == "29587":
            # Preserve the strip beside the narrower rear return within the
            # private block. Its covered end terminates at a locked entrance.
            self.section(
                -20, 20, -1, 9.019, self.high, axis=1, r=self.peak, s=self.pitch
            )
            self.section(-20, 1.484, 9.019, 31, 9.437, axis=0, r=-2.415, s=0.344)
            self.paving(self.shape.intersection(sh.box(1.484, 9.019, 20, 31)))
        else:
            self.mass()
        b, z, w = self.box, self.base, self.width
        stone = (204, 168, 107)
        dark = (45, 46, 49)
        if self.number == "29587":
            b(0, 2.624, 9.947, 3.419, 1.889, 1.586, (170, 160, 142), "paint")
            b(0, 2.611, 11.532, 3.575, 2.071, 0.115, SLATE, "tile")
            opening(self, 0, -1.635, 10.437, 2.739, 0.834, 3, 1, WHITE)
            for x in (-1.011, 1.011):
                opening(self, x, 0.093, 3.706, 1.107, 1.767, 1, 2, WHITE)
                b(x, -0.114, 3.548, 1.371, 0.257, 0.142, IVORY, "ashlar")
            for h in (3.13, 5.603):
                b(0, -0.053, h, w - 0.023, 0.157, 0.308, stone, "ashlar")
            # A lighter repair extends above the original upper string course.
            b(
                0,
                -0.027,
                6.787,
                w - 0.115,
                0.074,
                self.eave - 6.823,
                (175, 85, 55),
                "brick",
            )
            opening(self, 0, 0.092, 7.142, 1.761, 1.107, 2, 1, WHITE)
            b(0, -0.169, 7.912, 1.799, 0.124, 0.059, WHITE)
            b(0, -0.091, z - 0.229, w - 0.052, 0.204, 3.413, IVORY)
            # The shop is west of the narrow entrance to the private passage.
            opening(self, 1.69, 0.12, z + 0.041, 1.097, 2.371, 1, 1, dark, (47, 49, 47))
            b(1.711, -0.231, z + 0.009, 1.008, 0.046, 1.023, dark)
            b(1.328, -0.264, z + 1.157, 0.046, 0.051, 0.236, IVORY)
            opening(
                self,
                -0.676,
                0.187,
                z + 0.436,
                3.211,
                1.961,
                3,
                1,
                WHITE,
                (106, 109, 108),
            )
            b(-0.669, -0.297, z + 2.014, 3.207, 0.099, 0.061, WHITE)
            b(0, -0.173, z + 2.533, w - 0.109, 0.378, 0.609, dark)
            b(0, -0.372, z + 2.692, 2.422, 0.048, 0.073, (194, 171, 119))
            b(0, -0.378, z + 2.939, 1.248, 0.038, 0.029, (194, 171, 119))
            b(-w * 0.474, -0.132, 3.223, 0.074, 0.122, 5.354, DARK)
        else:
            opening(self, 0, 0.091, 6.791, 2.733, 1.277, 3, 1, IVORY)
            b(0, -0.197, 7.731, 2.803, 0.074, 0.061, IVORY)
            b(0, -0.083, 3.275, w - 0.107, 0.191, 2.621, IVORY)
            for s in (-1, 1):
                for j in range(4):
                    b(
                        (w / 2 - 0.278) * s,
                        -0.176,
                        3.541 + 0.558 * j,
                        0.467,
                        0.121,
                        0.352,
                        self.wall,
                        "brick",
                    )
            opening(self, 0, 0.183, 3.539, 4.491, 2.008, 3, 1, WHITE)
            b(0, -0.306, 4.936, 4.504, 0.057, 0.086, WHITE)
            self.poly(
                [(-1.333, -0.188, 5.836), (1.333, -0.188, 5.836), (0, -0.188, 6.566)],
                IVORY,
                "paint",
            )
            b(0, -0.088, z - 0.314, w - 0.102, 0.233, 3.569, dark)
            opening(self, -1.938, 0.176, z + 0.106, 0.971, 2.264, 1, 1, dark)
            opening(self, -0.049, 0.197, z + 0.473, 2.697, 1.934, 1, 1, IVORY)
            opening(self, 1.937, 0.141, z + 0.072, 0.903, 2.205, 1, 1, WHITE)
            b(1.937, -0.251, z + 0.038, 0.862, 0.033, 0.633, IVORY)
            for j in range(15):
                b(-1.254 + 0.257 * j, -0.329, z + 2.251, 0.118, 0.128, 0.162, dark)
            b(0, -0.203, z + 2.484, w - 0.079, 0.441, 0.649, IVORY)
            # Archive identity at the clearly legible date only.
            sign(self, "THE HAIR EMPORIUM", 0, 0.442, z + 2.815, 4.731, 0.283, dark)
        b(0, -0.109, self.eave - 0.089, w - 0.029, 0.263, 0.129, dark)

    def insurance(self):
        # Red flat-eaved row east of the salon, Tutton 2013 street photograph.
        from precinct_gallery import sign

        self.mass()
        w, z, b = self.width, self.base, self.box
        blue = (40, 51, 91)
        b(0, -0.086, z - 0.329, w - 0.048, 0.199, 3.299, IVORY)
        opening(self, -0.426, 0.158, z + 0.398, 3.018, 1.928, 2, 1, blue)
        opening(self, 1.677, 0.133, z + 0.085, 0.935, 2.264, 1, 1, blue)
        b(1.677, -0.242, z + 0.581, 0.949, 0.073, 0.121, blue)
        b(0, -0.181, z + 2.455, w - 0.048, 0.379, 0.671, blue)
        sign(
            self, "Hyde Insurance Services", 0.492, 0.387, z + 2.79, 3.613, 0.223, IVORY
        )
        for j in range(4):
            b(-2.145 + j * 0.228, -0.388, z + 2.718, 0.135, 0.059, 0.126, IVORY)
        for j in range(4):
            b(
                0,
                -0.081,
                z + 3.247 + j * 0.096,
                w - 0.018,
                0.198,
                0.058,
                (117, 63, 50),
                "brick",
            )
        for hi in (3.667, 5.931):
            for x, width in ((-0.994, 1.619), (1.121, 1.061)):
                opening(self, x, 0.073, hi, width, 1.129, 2, 1, IVORY)
                b(x, -0.091, hi - 0.109, width + 0.181, 0.242, 0.091, ASH, "ashlar")
        b(0, -0.068, self.eave - 0.093, w - 0.017, 0.211, 0.104, IRON)

    def ribbon_shop(self):
        # Existing south elevation, SCC 14/01235/FUL. The first floor
        # is in two unequal recesses below a nearly continuous clerestory.
        from precinct_gallery import sign

        b, z, w = self.box, self.base, self.width
        deep = 0.552
        self.section(-20, 20, deep, 31, self.high, axis=1, r=self.peak, s=self.pitch)
        front = self.shape.intersection(sh.box(-20, -2, 20, deep))
        prism(self, front, -1.276, 3.762, self.wall, "brick")
        prism(
            self,
            front,
            5.322,
            self.high,
            self.wall,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        for x, width in ((-4.733, 0.425), (-1.263, 0.396), (4.754, 0.388)):
            b(x, deep * 0.503, 3.757, width, deep, 1.571, self.wall, "brick")
        for cx, pane, n in ((-3.034, 1.577, 3), (0.207, 1.126, 2), (3.407, 1.088, 2)):
            opening(self, cx, 0.088 - deep, 4.037, pane, 1.167, n, 1, IRON)
        for cx, width in ((-2.994, 3.072), (1.747, 5.614)):
            b(cx, 0.168, 3.721, width, 0.401, 0.246, ASH, "stone")
            b(cx, 0.128, 3.934, width, 0.372, 0.045, IRON)
        opening(self, 0, 0.079, 6.943, w - 0.682, 1.031, 19, 1, CHARCOAL, (52, 59, 60))
        b(0, -0.151, 8.031, w + 0.121, 0.568, 0.186, SLATE, "tile")
        b(0, -0.379, 7.941, w + 0.059, 0.14, 0.163, IRON)
        # Separate private access and service window left of the retail display.
        opening(self, -3.669, 0.092, z + 1.264, 1.681, 1.146, 1, 1, IRON)
        b(-3.669, -0.137, z + 1.158, 1.817, 0.237, 0.117, ASH, "stone")
        b(-2.055, -0.099, z - 0.049, 1.207, 0.214, 2.531, NAVY)
        for x in (-2.321, -1.774):
            for dz in (0.104, 1.297):
                b(x, -0.198, z + dz, 0.421, 0.129, 1.053, (62, 82, 106))
        opening(self, 0.721, 0.147, z + 0.393, 3.548, 2.008, 1, 1, IRON)
        for x in (-0.176, 0.722):
            b(x, -0.259, z + 0.381, 0.047, 0.069, 2.031, IRON)
        b(0.269, -0.267, z + 1.903, 0.937, 0.058, 0.052, IRON)
        opening(self, 3.613, 0.131, z + 0.09, 1.692, 2.342, 2, 1, CHARCOAL)
        b(3.813, -0.244, z + 0.643, 0.059, 0.092, 0.812, IVORY)
        b(1.741, -0.141, z + 3.012, 5.251, 0.258, 0.548, (40, 92, 70))
        # Green board in the May 2011 photograph, name from the shop point.
        sign(self, "GENIO", 1.767, 0.295, z + 3.291, 2.671, 0.31, IVORY)
        b(-2.994, -0.123, z + 2.639, 2.969, 0.262, 0.267, CHARCOAL)

    def court_access(self):
        # Back of the small Oakbank service court, photographed in the
        # February 2016 statement. Western half of the stair has no door.
        self.parade()
        b = self.box
        stair = self.number == "29583"
        x0 = -1.571 if stair else 1.581
        self.angles.append((pi, x0, 14.367))
        dark = (74, 59, 50)
        if stair:
            for h in (3.491, 5.956):
                self.casement(0.072, 0.489, h, 0.989, 1)
            opening(self, 0.109, 0.083, 0.311, 1.009, 1.894, 2, 1, WHITE)
            b(0.109, -0.207, 0.194, 1.076, 0.064, 0.714, IVORY)
            b(0.12, -0.094, 2.611, 0.258, 0.211, 0.141, IRON)
            b(0.543, -0.108, 2.336, 0.397, 0.187, 0.267, ASH)
            b(-0.744, -0.08, 0.012, 0.074, 0.179, 7.618, dark)
        else:
            b(0.741, -0.091, 0.031, 0.083, 0.192, 7.648, dark)
            b(-0.005, -0.068, 2.296, 0.407, 0.132, 0.542, ASH)
            b(-0.004, -0.149, 2.627, 0.306, 0.063, 0.058, CHARCOAL)
            b(-0.421, -0.092, 0.572, 0.052, 0.214, 2.187, dark)
        b(0, -0.063, 7.625, 1.963, 0.198, 0.109, CHARCOAL)
        self.angles.pop()
        # Flank lights at each end of the common stair.
        self.angles.append(
            (pi * 0.5 if stair else -pi * 0.5, -0.584 if stair else 0.58, 11.439)
        )
        for u in (-1.405, 1.299):
            for h in (3.311, 5.762):
                opening(self, u, 0.065, h, 1.267, 1.168, 2, 1, IVORY)
        b(0, -0.068, 7.57, 5.863, 0.152, 0.091, CHARCOAL)
        self.angles.pop()
        self.angles.append((pi, 1.005 if stair else -1.002, 8.482))
        for h in (0.893, 3.326, 5.781):
            opening(self, 0, 0.084, h, 1.552, 1.112, 2, 1, IVORY)
        self.angles.pop()

    def service_wing(self):
        # Retain the surviving high wing. The lower storage range in the
        # 2016 photograph is open ground in the May 2024 survey.
        self.parade()
        self.angles.append((-pi * 0.5, -2.712, 14.995))
        b = self.box
        b(0, -0.035, -0.532, 10.071, 0.153, 6.244, (149, 75, 54), "brick")
        for x in (-3.711, -1.413, 1.727, 3.628):
            self.casement(x, 1.053, 3.682, 1.111, 1, 0.161)
        for x in (-3.719, 1.902):
            opening(self, x, 0.146, 1.184, 1.013, 1.102, 2, 1, WHITE)
            b(x + 0.223, -0.267, 1.607, 0.462, 0.063, 0.052, WHITE)
        for x in (-1.612, 3.552):
            opening(self, x, 0.162, 0.221, 0.841, 2.103, 1, 1, IVORY)
            b(x, -0.235, 2.327, 1.088, 0.324, 0.187, ASH)
            b(x, -0.292, 0.123, 0.841, 0.056, 0.907, WHITE)
        for x in (-2.803, 2.776):
            b(x, -0.183, -0.041, 0.082, 0.184, 5.672, CHARCOAL)
        b(0, -0.122, 2.984, 10.061, 0.184, 0.058, (92, 51, 43))
        b(0, -0.112, 5.553, 10.114, 0.264, 0.132, (92, 51, 43))
        self.angles.pop()
        self.angles.append((pi, 0, 20.071))
        # Patio lights from the approved conversion, their current finish inferred.
        opening(self, -0.741, 0.128, 0.221, 2.386, 2.058, 3, 1, WHITE)
        opening(self, 1.537, 0.123, 1.255, 1.029, 0.957, 2, 1, WHITE)
        b(0, -0.083, 2.581, 5.311, 0.232, 0.187, IRON)
        self.angles.pop()

    def bridgeway(self):
        """The Bridgeway between the old library and station forecourt.

        The shop roofs are mostly level. One set-back hip and rear
        annexe rise above the middle of the parade.
        """
        from precinct_gallery import sign

        b, z = self.box, self.base
        dark = (37, 38, 45)
        blue = (42, 54, 83)
        pale = (231, 222, 190)
        self.section(-20, 20, -2, 8.633, 3.434)
        self.section(-20, 20, 8.633, 31, 2.684)
        self.section(-4.63, -0.71, 7.692, 13.268, 5.668, (192, 170, 138), "paint")
        # Upper hipped volume starts above the projecting shop roofs.
        b(-3.364, 4.174, 3.383, 9.748, 7.106, 2.246, pale)
        b(-3.364, 4.174, 5.547, 10.103, 7.459, 0.156, dark)
        a, d, f, g = (
            (-8.415, 0.443, 5.693),
            (1.687, 0.443, 5.693),
            (1.687, 7.901, 5.693),
            (-8.415, 7.901, 5.693),
        )
        l, r = (-6.024, 3.268, 6.799), (-0.912, 3.268, 6.799)
        for facet in ((a, d, r, l), (d, f, r), (f, g, l, r), (g, a, l)):
            self.poly(facet, SLATE, "tile")
        b(-7.967, 3.387, 5.636, 0.461, 0.827, 1.963, ASH, "stone")
        b(-7.967, 3.387, 7.565, 0.612, 0.876, 0.139, IRON)
        for y in (3.187, 3.572):
            b(-7.955, y, 7.669, 0.226, 0.203, 0.367, CLAY, "tile")
        self.angles.append((0, 0, 0.621))
        for x, width in ((-6.112, 1.07), (-3.421, 0.589), (-1.008, 1.018)):
            opening(self, x, 0.092, 3.703, width, 1.321, 1, 2, WHITE)
            b(x, -0.122, 5.099, width + 0.227, 0.197, 0.104, ASH)
            if width > 1:
                for side in (-1, 1):
                    b(
                        x + side * (width / 2 + 0.318),
                        -0.057,
                        3.609,
                        0.412,
                        0.174,
                        1.492,
                        (204, 165, 88),
                    )
        self.angles.pop()
        # West at the right, beside the former library. The shop divisions
        # follow the site plans for 3 and 4, finishes from the restaurant view.
        for x, width, colour in (
            (-9.113, 3.127, (158, 60, 103)),
            (-5.413, 4.152, (41, 107, 112)),
            (-1.114, 4.292, IVORY),
            (4.282, 6.381, dark),
            (9.099, 3.138, (216, 175, 68)),
        ):
            b(x, -0.091, z + 2.618, width, 0.28, 0.732, colour)
            b(x, -0.077, z + 3.361, width, 0.354, 0.066, CHARCOAL)
        # Shop 5 and the next shop below the eastern end of the hip.
        opening(self, -9.091, 0.092, z + 0.342, 2.768, 2.069, 3, 1, CHARCOAL)
        b(-9.097, -0.164, z + 2.268, 3.023, 0.311, 0.219, (36, 94, 68))
        for x in (-9.814, -9.083, -8.342):
            b(x, -0.252, z + 2.886, 0.501, 0.108, 0.137, (228, 173, 183))
        opening(self, -5.834, 0.125, z + 0.491, 2.773, 1.826, 2, 1, WHITE)
        opening(self, -3.913, 0.117, z + 0.066, 0.83, 2.229, 1, 1, WHITE)
        b(-3.917, -0.208, z + 0.158, 0.777, 0.074, 1.712, (112, 65, 49))
        b(-5.743, -0.263, z + 2.683, 2.841, 0.082, 0.129, (111, 85, 140))
        # Pale news fascia and ticket displays.
        b(-1.112, -0.074, z - 0.417, 4.255, 0.174, 3.006, blue)
        for x in (-2.355, 0.244):
            opening(self, x, 0.129, z + 0.576, 1.04, 1.703, 1, 1, blue)
            b(x, -0.251, z + 0.878, 0.854, 0.063, 0.229, (184, 175, 135))
        opening(self, -1.012, 0.127, z + 0.097, 1.086, 2.249, 1, 1, dark)
        b(-1.132, -0.131, z + 2.43, 4.03, 0.471, 0.086, ASH)
        sign(self, "BRIDGE NEWS", -1.094, 0.252, z + 3.021, 3.287, 0.22, (119, 63, 51))
        # No. 2A. Timber door between dark blue piers and two broad plates.
        b(4.263, -0.083, z - 0.395, 6.366, 0.206, 2.979, blue)
        opening(self, 3.792, 0.164, z + 0.089, 0.884, 1.878, 1, 1, (145, 96, 56))
        b(3.792, -0.251, z + 0.117, 0.767, 0.103, 0.462, (124, 79, 46))
        b(3.827, -0.299, z + 0.802, 0.335, 0.062, 0.071, CHARCOAL)
        for x, width in ((2.237, 1.753), (5.898, 2.694)):
            opening(self, x, 0.114, z + 0.473, width, 1.992, 1, 1, blue, (92, 77, 63))
            for j in range(8):
                b(
                    x,
                    -0.231,
                    z + 1.627 + j * 0.104,
                    width - 0.038,
                    0.053,
                    0.066,
                    (132, 113, 87),
                )
        sign(self, "TANDOORI", 4.271, 0.263, z + 2.991, 3.812, 0.409, IVORY)
        for x in (1.815, 6.731):
            for j in (2.907, 3.016):
                b(x, -0.235, z + j, 0.892, 0.045, 0.031, ASH)
        for j in (2.604, 3.328):
            b(4.276, -0.181, z + j, 6.344, 0.183, 0.046, IVORY)
        opening(self, 9.122, 0.095, z + 0.444, 2.763, 1.924, 3, 1, WHITE)
        b(9.089, -0.121, z + 2.476, 3.133, 0.314, 0.124, WHITE)
        b(9.085, -0.25, z + 2.973, 2.279, 0.095, 0.113, (164, 102, 49))

    def agency(self):
        """Yellow board right of 38A. Deep central gable below a cross ridge."""
        from precinct_gallery import sign

        self.mass()
        z, w, b = self.base, self.width, self.box
        dark = (49, 47, 46)
        blue = (57, 62, 72)
        yellow = (222, 187, 48)
        centre = 0.207
        dormer = sh.box(centre - 1.62, -0.149, centre + 1.62, 4.126)
        prism(self, dormer, 3.486, 8.571, IVORY, "paint", 0, centre, 1.487, SLATE)
        b(0, -0.061, z - 0.331, w - 0.018, 0.172, 3.907, dark)
        opening(self, -0.477, 0.151, z + 0.431, 3.43, 1.997, 1, 1, dark, (94, 101, 101))
        for j in range(4):
            x = -1.75 + j * 0.856
            opening(self, x, 0.168, z + 2.422, 0.748, 0.262, 1, 1, dark)
            for i in range(3):
                h = z + 0.654 + 0.519 * i
                b(x, -0.264, h, 0.459, 0.055, 0.413, IVORY)
                b(x, -0.309, h + 0.089, 0.327, 0.049, 0.035, (87, 100, 122))
                b(
                    x,
                    -0.301,
                    h + 0.176,
                    0.327,
                    0.046,
                    0.176,
                    ((128, 140, 151), (131, 144, 119), (152, 122, 97))[(j + i) % 3],
                )
        opening(self, 1.763, 0.157, z + 0.083, 0.827, 2.605, 1, 1, dark)
        b(1.763, -0.287, z + 1.814, 0.882, 0.073, 0.081, dark)
        b(1.689, -0.262, z + 1.192, 0.219, 0.049, 0.307, IVORY)
        b(0, -0.22, z + 2.816, w - 0.126, 0.449, 0.888, yellow)
        sign(self, "Morris Dibben", 0.764, 0.473, z + 3.279, 2.621, 0.382, dark)
        for x in (-2.285, 2.284):
            b(x, -0.109, z - 0.285, 0.186, 0.343, 3.177, dark)
            b(x, -0.176, z + 3.584, 0.289, 0.346, 0.176, blue)
        b(-1.468, -0.782, z + 2.977, 0.095, 0.877, 0.721, yellow)
        for side in (-1, 1):
            self.angles.append((side * pi / 2, -1.468, -0.783))
            sign(self, "Sales", 0, 0.069, z + 3.482, 0.681, 0.154, dark)
            sign(self, "Lettings", 0, 0.069, z + 3.208, 0.68, 0.119, dark)
            self.angles.pop()
        b(-1.28, -0.223, z + 4.014, 0.218, 0.247, 0.217, yellow)
        b(-1.28, -0.341, z + 4.078, 0.136, 0.091, 0.114, blue)
        for v in range(6):
            b(centre + (v - 2.5) * 0.608, -0.173, z + 3.714, 0.083, 0.179, 0.585, blue)
        opening(self, centre, 0.252, z + 4.357, 2.316, 1.476, 4, 2, blue)
        for i in range(12):
            b(centre + (i - 5.5) * 0.193, -0.351, z + 4.384, 0.014, 0.029, 1.409, blue)
        for row in range(5):
            b(centre, -0.351, z + 4.484 + 0.257 * row, 2.309, 0.028, 0.014, blue)
        for u in (-1.257, 1.257):
            b(centre + u, -0.224, z + 4.204, 0.119, 0.13, 1.923, blue)
        b(centre, -0.232, z + 4.192, 2.712, 0.19, 0.137, blue)
        for side in (-1, 1):
            # Raking boards and paired knee braces on the pale gable.
            for a0, a1, h0, h1 in (
                (0, 1.633, 8.558, 6.112),
                (1.239, 1.639, 5.266, 6.159),
            ):
                x0 = centre + side * a0
                x1 = centre + side * a1
                pts = [
                    (x0, -0.303, h0 - 0.093),
                    (x1, -0.303, h1 - 0.093),
                    (x1, -0.303, h1 + 0.093),
                    (x0, -0.303, h0 + 0.093),
                ]
                self.poly(pts[::side], blue, "paint")
        b(centre, -0.207, 6.092, 0.132, 0.153, 2.319, blue)
        b(centre, -0.209, 6.037, 3.237, 0.158, 0.107, blue)

    def seamshub(self):
        """No.5. Set the doorway just right of centre between unequal display lights."""
        from precinct_gallery import sign

        self.section(-31, 31, -1, 10.186, 12.481, axis=1, r=4.943, s=0.599)
        self.section(-31, 0.542, 10.186, 15.513, 8.824, axis=0, r=-0.954, s=0.533)
        self.section(0.542, 31, 10.186, 15.513, 2.974)
        self.section(-31, 31, 15.513, 17, 3.003)
        z, w, b = self.base, self.width, self.box
        steel = (86, 101, 112)
        dark = (49, 48, 46)
        white = (228, 228, 216)
        orange = (198, 121, 54)
        b(0, -0.086, z - 0.359, w - 0.025, 0.19, 4.303, steel)
        for s in (-1, 1):
            b(2.348 * s, -0.174, z - 0.312, 0.439, 0.249, 2.997, steel)
            b(2.348 * s, -0.193, z - 0.21, 0.457, 0.271, 0.297, dark)
        for x, width in ((-1.206, 1.861), (1.518, 1.271)):
            b(x, -0.187, z - 0.258, width, 0.138, 0.802, white)
            opening(
                self, x, 0.193, z + 0.579, width, 1.505, 1, 1, white, (115, 119, 114)
            )
            opening(self, x, 0.193, z + 2.074, width, 0.493, 1, 1, white)
        opening(self, 0.311, 0.191, z + 0.032, 1.127, 2.076, 1, 1, white, (97, 99, 96))
        b(0.311, -0.298, z + 0.094, 1.066, 0.043, 0.189, white)
        b(0.311, -0.322, z + 0.169, 0.394, 0.036, 0.051, dark)
        b(-0.102, -0.321, z + 1.007, 0.043, 0.055, 0.453, dark)
        opening(self, 0.311, 0.193, z + 2.092, 1.127, 0.478, 1, 1, white)
        sign(self, "5", 1.111, 0.322, z + 1.803, 0.179, 0.235, dark)
        b(0, -0.162, z + 2.631, 4.661, 0.229, 0.332, white)
        b(0, -0.196, z + 3.107, 4.373, 0.211, 0.651, white)
        sign(self, "SEAMS", -1.409, 0.332, z + 3.428, 1.265, 0.318, dark)
        sign(self, "HUB", -0.311, 0.332, z + 3.428, 0.768, 0.318, orange)
        sign(self, "SEWING STUDIO", 1.144, 0.332, z + 3.344, 1.729, 0.138, dark)
        # The photograph crops at the sign. Upper sash spacing follows the row at No.11.
        for h in (3.931, 6.608):
            b(0, -0.074, h, w - 0.032, 0.169, 0.107, WHITE)
            b(0, -0.073, h + 0.137, w - 0.036, 0.167, 0.043, WHITE)
        for h, w0, h0, n in ((4.398, 2.197, 1.549, 3), (7.448, 1.088, 1.472, 1)):
            opening(self, 0.045, 0.062, h, w0, h0, n, 2, WHITE)
            b(0.045, -0.111, h - 0.093, w0 + 0.274, 0.233, 0.091, IVORY)
            b(0.045, -0.059, h + h0, w0 + 0.223, 0.148, 0.117, IVORY)
        b(0, -0.054, 9.391, w - 0.016, 0.213, 0.124, dark)

    def presbytery(self):
        """Surveyed interlocking hipped volumes behind the church drive."""
        b = self.box
        tile = (126, 76, 65)
        brick = (152, 133, 109)
        dark = (73, 64, 55)
        self.section(-31, 31, -1, 31, 5.671, brick, "brick")

        def hip(left, right, front, back, eave, peak, r0, r1, ridge):
            a, c, d, e = (
                (left, front, eave),
                (right, front, eave),
                (right, back, eave),
                (left, back, eave),
            )
            l, r = (r0, ridge, peak), (r1, ridge, peak)
            for pts in ([a, c, r, l], [c, d, r], [d, e, l, r], [e, a, l]):
                self.poly(pts, tile, "tile")
            b(
                (left + right) / 2,
                (front + back) / 2,
                eave - 0.131,
                right - left,
                back - front,
                0.128,
                WHITE,
                "paint",
            )
            b(
                (r0 + r1) / 2,
                ridge,
                peak - 0.052,
                r1 - r0 + 0.067,
                0.109,
                0.107,
                dark,
                "tile",
            )

        hip(-5.177, 5.31, -0.192, 8.899, 5.761, 9.147, -0.801, 0.714, 4.295)
        hip(-7.481, -0.923, 3.246, 8.933, 5.71, 7.727, -4.79, -1.124, 5.952)
        hip(-3.001, 4.253, 5.405, 11.464, 5.682, 7.794, 0.048, 1.106, 7.712)
        b(-0.141, 2.4, 7.069, 0.663, 1.183, 2.698, brick, "brick")
        b(-0.141, 2.4, 9.724, 0.757, 1.284, 0.155, dark)
        # The west side has a red alarm below the white gutter and a darker socket below it.
        b(-5.127, 0.946, 5.049, 0.301, 0.337, 0.346, (162, 48, 42))
        b(-5.277, 0.946, 5.079, 0.027, 0.241, 0.087, WHITE)
        b(-5.082, 2.482, 1.808, 0.197, 0.239, 0.351, dark)
        b(-5.067, 3.11, -0.376, 0.094, 0.101, 5.979, dark)
        # Retain the previous assumed front openings pending a frontage photograph.
        self.door = self.sign
        self.entry(0, 0, 1.058, self.base)
        for x in (-3.377, 0, 3.377):
            self.light(x, 0.076, 3.254, 1.944, 1.207)
            if x:
                self.light(x, 0.064, 0.743, 1.672, 1.34)
        self.boundary(-self.width * 0.276, self.width * 0.407, HEATH)
        self.shrub(-self.width * 0.291, -1.779, 0.736, 1.219, int(self.number))

    def generate(self):
        if self.style == "villa":
            return self.villa()
        if self.style == "takeaway":
            return self.takeaway()
        if self.number == "29581":
            return self.spitfire()
        if self.number in ("26730", "26731", "26732"):
            return self.parade_three()
        special = {
            "82176": self.coffee_house,
            "12280": self.bridgeway,
            "43891": self.agency,
            "29597": self.seamshub,
            "34282": self.presbytery,
            "82178": self.clinic,
            "82179": self.offices,
            "26735": self.barbers,
            "26737": self.efes,
            "26738": self.plaice,
            "26728": self.woolston_cafe,
            "26727": self.dragons_den,
            "29585": self.insurance,
            "29587": self.theatre_pair,
            "29586": self.theatre_pair,
            "29580": self.ribbon_shop,
            "29582": self.service_wing,
            "29583": self.court_access,
            "29584": self.court_access,
            "29589": self.gabled_shops,
            "29579": self.rendered_end,
            "26729": self.gabled_shops,
        }
        if self.number in special:
            special[self.number]()
            return

        if self.style == "photographic":
            self.photographic()
        elif self.style == "cliff":
            self.cliff()
        elif self.style == "cinema":
            self.cinema()
        elif self.style == "garage":
            self.garage()
        elif self.style == "toll":
            self.toll()
        elif self.style in ("home", "house"):
            self.residential()
        else:
            self.parade()


def build(m, key):
    plot = Plot(surveyed()[key], REGISTER[key])
    plot.generate()
    for role, parts in plot.parts.items():
        m.parts[role].extend(parts)
