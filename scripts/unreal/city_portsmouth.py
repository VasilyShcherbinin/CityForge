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
            for x in (-1.265, 1.258):
                for z in (4.013, 6.971):
                    opening(self, x, 0.082, z, 1.296, 1.691, 2, 2, WHITE)
                    self.box(x, -0.125, z + 1.745, 1.502, 0.228, 0.131, IVORY, "stone")
        self.pole(
            -self.width / 2 + 0.103, -0.091, 0.061, -0.524, self.eave - 0.093, IRON, 8
        )
        # Adjacent display cases and entry. The dark base, broad left
        # display and narrow right door follow the archival photograph.
        z = 6.903 - self.z
        self.box(
            0, -0.084, z - 0.721, self.width - 0.014, 0.204, 3.812, CHARCOAL, "paint"
        )
        c = -0.691 if west else 0.698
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
        ent = 1.794 if west else -1.788
        self.box(ent, -0.212, z - 0.306, 1.256, 0.133, 2.974, IVORY, "paint")
        opening(self, ent, 0.299, z + 0.636, 0.932, 1.827, 1, 1, WHITE)
        self.box(ent, -0.335, z - 0.093, 0.929, 0.096, 0.648, IRON, "paint")
        self.box(ent, -0.344, z - 0.187, 1.268, 0.691, 0.185, ASH, "stone")
        self.box(
            ent + (0.341 if west else -0.341),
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
        logo(
            self,
            "PARKERS" if west else "PHOTOGRAPHIC",
            0,
            0.655,
            z + 3.16,
            self.width - 0.295,
            0.566,
            IVORY,
            None,
        )
        self.box(0, -0.311, z + 3.572, self.width - 0.003, 0.761, 0.08, IRON, "paint")

    def generate(self):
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
