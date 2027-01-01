"""Oxford Street from Bernard Street to Terminus Terrace.

The study uses the photographed entrances and the 2012 conservation area
elevations to distinguish building frontage from tenant and OSM parcel.
Several large buildings occupy more than one parcel and conversely the
large sites at 16, 21 and 22 each contain multiple facade bays.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_bernard import Bernard
from city_bryanston import ASH, HEATH, IVORY, REPORT, SLATE, WHITE
from city_polygon import INK
from precinct_north import logo

REGISTER = json.loads(Path("studies/city-pass/oxford.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
RED = (129, 41, 42)
NAVY = (29, 46, 70)
TILE = (33, 74, 119)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Oxford(Bernard):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        self.sign = spec.get("sign")
        self.base = max(0.098, self.surface(0, -0.414) + 0.155)
        # Register at the street edge itself even where it is several
        # degrees off perpendicular to the longer party walls.
        a, c = max(
            pairwise(self.q),
            key=lambda line: (
                (line[1][0] - line[0][0]) / (1 + max(line[0][1], line[1][1]) ** 2)
            ),
        )
        self.edge = (math.atan2(*(c - a)[::-1]), *(a + c) / 2)
        self.w = math.dist(a, c)
        if self.kind == "tile":
            self.w = np.ptp(self.q[:, 0])
            self.edge = (0, 0, 0)
        self.x = 0
        if self.kind in ("regency", "oriel"):
            self.base += 0.307

    def trim(self, x, w, h):
        b = self.box
        if h > self.eave:
            b(
                x,
                0.077,
                self.eave - 0.172,
                w,
                0.222,
                h - self.eave + 0.117,
                self.wall,
                self.role,
            )
        b(x, -0.083, h - 0.304, w, 0.263, 0.242, IVORY)
        b(x, -0.11, h - 0.056, w, 0.319, 0.107, INK)
        b(x + w / 2 - 0.121, -0.083, -0.338, 0.076, 0.133, h + 0.277, INK)
        b(
            x + w * 0.35,
            self.peak,
            self.high - 0.871,
            0.762,
            0.81,
            1.591,
            HEATH,
            "brick",
        )
        for i in (-1, 1):
            self.pole(
                x + w * 0.35,
                self.peak + i * 0.171,
                0.091,
                self.high + 0.675,
                self.high + 0.994,
                HEATH,
            )

    def ground(self, x, door, screen=True):
        self.portal(door, True)
        self.arched_head(door, self.base + 2.059, 1.121)
        self.sash(x, self.base + 0.537, 1.546, 1.903, 0.11, 3)
        if screen:
            self.rail(x, -1.491, 3.518, self.surface(x, -1.491))
            b = self.box
            for j in range(3):
                b(
                    door,
                    -0.505 - 0.256 * j,
                    self.base - 1.066,
                    1.323,
                    0.379,
                    0.978 - 0.165 * j,
                    ASH,
                    "stone",
                )

    def regent(self, x, w, index):
        b = self.box
        h = max(9.881, self.eave)
        bay = index in ("3", "4")
        door = x + self.hand * (w / 2 - 0.947)
        u = x - self.hand * 0.808
        self.trim(x, w, h)
        if bay:
            b(x, -0.112, 3.086, w, 0.297, 0.251, WHITE)
            self.portal(door, index == "3")
            if index == "4":
                for s in (-1, 1):
                    b(door + 0.715 * s, -0.551, 0.033, 0.153, 0.156, 2.99, IVORY)
                b(door, -0.379, 2.67, 1.755, 0.777, 0.349, IVORY)
            self.rail(x, -0.671, w - 0.245, 3.213)
            for j in range(3):
                self.tripartite(u, 0.094 + 3.162 * j, False)
            self.rail(u, -1.472, w - 1.805, self.surface(u, -1.472))
            if index == "4":
                self.wheelies(x + 0.931, -1.97, 2)
            return
        if index == "6":
            # The photo looking from No 5 separates a small display bay
            # from a residential door and the dark passage under No 7.
            b(x, -0.105, 3.093, w, 0.264, 0.149, IVORY)
            for offset in (-1.23, 1.416):
                self.sash(x + offset, 3.974, 0.929, 1.866, 0.098, 2)
                self.sash(x + offset, 7.513, 0.921, 1.443, 0.099, 2)
            b(x - 1.199, -0.216, 2.669, 2.529, 0.488, 0.392, INK)
            b(x - 1.199, -0.168, 2.509, 2.633, 0.506, 0.169, IVORY)
            self.portal(x - 2.065, False)
            self.portal(x + 0.509, False)
            b(x - 0.808, -0.176, 0.067, 1.376, 0.424, 2.418, IVORY)
            self.light(x - 0.808, 0.447, 0.741, 1.277, 1.592, 2)
            b(x - 0.808, -0.391, 0.617, 1.533, 0.332, 0.124, IVORY)
            b(x + 1.887, -0.024, -0.355, 1.391, 0.153, 3.379, (42, 36, 33))
            for sign in (-1, 1):
                b(x + 1.887 + sign * 0.662, -0.113, -0.24, 0.132, 0.199, 3.264, ASH)
            return
        if index == "8":
            # The solicitors' fascia sits above two short display bays.
            b(x, -0.087, 2.446, w, 0.286, 0.453, NAVY)
            if self.sign:
                logo(self, self.sign, x, 0.246, 2.679, w - 0.76, 0.317, WHITE, None)
            self.portal(x - w * 0.403, False)
            for offset in (-0.666, 1.434):
                b(x + offset, -0.193, 0.261, 1.819, 0.542, 2.091, IVORY)
                self.light(x + offset, 0.493, 0.707, 1.662, 1.361, 2)
                b(x + offset, -0.478, 2.119, 1.892, 0.191, 0.105, IVORY)
        elif index == "9":
            for dx in (-1, 1):
                self.portal(x + dx * 1.95, True)
                self.arched_head(x + dx * 1.95, self.base + 2.061, 1.08)
            self.sash(x, 0.64, 1.728, 1.828, 0.077, 2)
        else:
            self.ground(u, door, index != "2")
        b(x, -0.105, 3.093, w, 0.264, 0.149, IVORY)
        self.sash(u, 3.861, 1.426, 2.336, 0.097, 2)
        self.sash(u, min(h - 2.328, 7.609), 1.426, 1.631, 0.094, 3)
        if index in ("11", "12", "13", "14"):
            b(u, -0.396, 3.653, 1.996, 0.839, 0.183, INK)
            self.rail(u, -0.793, 1.909, 3.781)
            for s in (-1, 1):
                b(u + s * 0.887, -0.418, 3.488, 0.161, 0.545, 0.197, INK)
        if index in ("13", "15", "16", "16a"):
            self.dormer(x, 1.066, h - 0.215, 1.371)
        if index == "11":
            self.lamp(-1.411, -2.389)
        if index == "10":
            b(door + 1.038, -0.153, 1.409, 0.384, 0.063, 0.273, (200, 173, 71))

    def oriel(self, x, w, index):
        b = self.box
        h = max(self.eave, 9.355)
        self.trim(x, w, h)
        shop = self.sign is not None or self.number in ("20-22", "20B")
        u = x if shop else x - self.hand * 0.593
        if self.number in ("20-22", "20B"):
            # Former Cargo. Keep the projecting timber shop cases from
            # the 2022 prospectus but omit the previous operator's sign.
            b(x, -0.436, -0.321, w - 0.118, 1.031, 1.236, IVORY)
            self.light(x, 0.987, 0.937, w - 0.255, 1.917, 4)
            b(x, -1.036, 2.821, w - 0.087, 0.339, 0.667, INK)
            b(x, -1.166, 3.393, w - 0.067, 0.229, 0.113, HEATH)
            for s in (-1, 1):
                b(x + s * (w / 2 - 0.182), -0.991, 0.81, 0.172, 0.232, 2.157, HEATH)
            if index in ("21", "20-22"):
                self.angles.append((0, x - w * 0.309, -1.098))
                self.portal(0, False)
                self.angles.pop()
        elif shop:
            self.shop(x, w, self.sign, INK, index in ("21", "22", "24"))
        else:
            d = x + self.hand * (w / 2 - 0.924)
            self.ground(u, d)
            for i in range(7):
                b(x, -0.044, i * 0.479, w, 0.057, 0.012, ASH)
            if index == "18":
                for s in (-1, 1):
                    b(d + s * 0.881, -1.016, -0.099, 0.327, 0.327, 0.628, INK)
                    self.lathe(
                        d + s * 0.881,
                        -1.016,
                        [
                            (0.042, 0.506),
                            (0.218, 0.681),
                            (0.218, 0.943),
                            (0.012, 1.075),
                        ],
                        (64, 91, 39),
                        9,
                    )
            if index == "19":
                b(u, -0.372, 6.676, 2.837, 0.82, 0.125, INK)
                self.rail(u, -0.773, 2.778, 6.786)
                b(u + 0.239, -0.187, 1.153, 1.416, 0.101, 0.556, NAVY)
                logo(self, "PHYSIO", u + 0.239, 0.249, 1.457, 1.171, 0.234, WHITE, None)
        self.tripartite(u, 3.528, True)
        self.sash(u, 7.238, 2.184 if index in ("18", "19") else 1.393, 1.805, 0.068, 3)
        self.dormer(x, 1.266, h - 0.415, 2.148 if index in ("17", "18") else 1.614)

    def lamp(self, x, y):
        b = self.box
        z = self.surface(x, y)
        self.pole(x, y, 0.063, z - 0.273, z + 5.946, INK)
        self.pole(x, y, 0.123, z - 0.117, z + 0.738, INK)
        b(x + 0.496, y, z + 5.403, 1.104, 0.071, 0.076, INK)
        self.lathe(
            x + 0.99,
            y,
            [
                (0.083, z + 4.914),
                (0.259, z + 5.063),
                (0.258, z + 5.201),
                (0.084, z + 5.327),
            ],
            (194, 184, 148),
            10,
        )
        self.pole(x + 0.99, y, 0.263, z + 5.192, z + 5.294, INK)

    def planter(self, x, y, w):
        b = self.box
        z = self.surface(x, y)
        b(x, y, z - 0.149, w, 0.499, 0.652, INK)
        for i in range(round(w / 0.521)):
            u = x - w / 2 + 0.278 + i * 0.521
            self.lathe(
                u,
                y,
                [
                    (0.141, z + 0.432),
                    (0.299, z + 0.661),
                    (0.269, z + 0.807),
                    (0.057, z + 0.954),
                ],
                (57, 84 + 13 * (i % 3), 38),
                7,
            )

    def pavement(self, x, y):
        b = self.box
        z = self.surface(x, y)
        b(x, y, z + 0.722, 0.812, 0.783, 0.064, HEATH)
        b(x, y, z - 0.128, 0.128, 0.128, 0.87, INK)
        for s in (-1, 1):
            b(x + s * 0.832, y, z + 0.395, 0.435, 0.485, 0.093, HEATH)
            b(x + s * 0.832, y, z - 0.081, 0.352, 0.376, 0.521, INK)
            b(x + s * 1.035, y, z + 0.369, 0.066, 0.468, 0.553, HEATH)

    def shop(self, x, w, name, colour=INK, awning=True):
        b = self.box
        z = self.base
        b(x, -0.132, -0.521, w - 0.054, 0.426, 3.744, colour)
        self.light(x, 0.384, z + 0.311, w - 0.424, 2.232, max(2, round(w / 0.926)))
        door = x + (w * 0.317 * self.hand if w > 4.133 else 0)
        b(door, -0.482, z - 0.114, 1.193, 0.164, 2.496, colour)
        self.light(door, 0.583, z + 0.103, 0.897, 2.006, 1)
        b(x, -0.369, z + 2.61, w - 0.067, 0.606, 0.664, colour)
        b(x, -0.511, z + 3.265, w, 0.711, 0.117, IVORY)
        if name:
            logo(
                self,
                name,
                x,
                0.743,
                z + 2.949,
                min(w - 0.431, len(name) * 0.408),
                0.379,
                WHITE,
                None,
            )
        if awning:
            verts = [
                (x + q * (w / 2 - 0.08), y, z + h)
                for q, y, h in (
                    (-1, -2.145, 2.192),
                    (1, -2.145, 2.192),
                    (1, -0.548, 2.656),
                    (-1, -0.548, 2.656),
                )
            ]
            self.poly(verts, colour, "paint")
            self.poly([(u, v, h - 0.059) for u, v, h in verts[::-1]], colour, "paint")
            b(x, -2.132, z + 2.012, w - 0.115, 0.084, 0.186, colour)
            if name and w > 7:
                logo(
                    self,
                    name,
                    x,
                    2.181,
                    z + 2.111,
                    min(w * 0.571, len(name) * 0.183),
                    0.126,
                    WHITE,
                    None,
                )

    def practice(self):
        # The OSM parcel with the address includes the lower extension.
        # The tall listed house and side bow are on its unnumbered neighbour.
        b = self.box
        w = self.w
        if self.number == "61":
            for s in (-1, 1):
                u = w * 0.239 * s
                self.tripartite(u, -0.241, False)
                for i in (-1, 1):
                    self.sash(u + 0.531 * i, 3.576, 0.869, 1.473, 0.066, 2)
                b(u, -0.321, 2.554, 3.214, 0.881, 0.144, SLATE)
            self.rail(0, -1.811, w - 0.129, self.surface(0, -1.811))
            self.lamp(-2.717, -2.963)
        else:
            self.trim(0, w, 10.113)
            self.tripartite(0, -0.094, False)
            self.sash(0, 3.526, 1.653, 2.376, 0.088, 3)
            self.arched_head(0, 6.103, 1.826)
            # Stucco tympanum, raised wreath at the centre of the arch.
            for a, c in pairwise(np.linspace(0, math.pi, 15)):
                self.poly(
                    [
                        (0, -0.236, 6.101),
                        *(
                            (0.932 * math.cos(t), -0.236, 6.101 + 0.932 * math.sin(t))
                            for t in (a, c)
                        ),
                    ],
                    IVORY,
                    "paint",
                )
            for a, c in pairwise(np.linspace(0, 2 * math.pi, 16)):
                self.poly(
                    [
                        (r * math.cos(t), -0.259, 6.439 + r * math.sin(t))
                        for r, t in ((0.162, a), (0.226, a), (0.226, c), (0.162, c))
                    ],
                    ASH,
                    "ashlar",
                )
            for u in (-0.642, 0, 0.642):
                self.sash(u, 7.776, 0.562, 0.963, 0.067)
                self.arched_head(u, 8.821, 0.584)
            for s in (-1, 1):
                for i in range(16):
                    b(
                        s * (w / 2 - 0.222),
                        -0.078,
                        0.571 * i,
                        0.394,
                        0.171,
                        0.544,
                        IVORY,
                        "ashlar",
                    )
            self.rail(0, -1.728, w - 0.052, self.surface(0, -1.728))
            self.angles.append((-0.039, -w / 2 - 0.812, 0.926))
            self.portal(0, False)
            self.pediment(0, self.base + 2.434)
            self.sash(0, 3.732, 1.217, 1.511, 0.069, 2)
            self.angles.pop()

    def modern(self):
        # Three paired bays. Each side occupies half a curved panel and
        # half the intervening brick pier. Glazed blue tile below the pier.
        b = self.box
        n = self.number
        hand = -1 if n in ("62", "63", "64") else 1
        length = self.w
        u = hand * length * 0.266
        v = -hand * length * 0.234
        b(u, 0.328, -0.386, length * 0.472, 0.82, 9.593, self.wall, self.role)
        b(u, -0.031, -0.386, length * 0.472, 0.218, 3.477, TILE, "paint")
        self.light(u, 0.173, 1.445, 0.721, 0.727, 1)
        for j in (0, 1):
            self.light(u, 0.113, 4.113 + 2.619 * j, 1.013, 1.113, 1)
        b(v, 0.231, -0.244, length * 0.533, 0.548, 3.282, IVORY)
        self.portal(v + hand * 0.428, False)
        self.light(v - hand * 0.682, 0.364, 0.411, 0.764, 1.764, 1)
        b(v, -0.261, 2.947, length * 0.536, 0.662, 0.182, TILE)
        self.angles.append((-0.114 * hand, v, -0.243))
        b(0, 0.222, 3.084, length * 0.537, 0.536, 6.124, IVORY)
        for j in range(2):
            self.light(-hand * 0.083, 0.118, 3.619 + 2.752 * j, 1.094, 1.937, 2)
        b(0, -0.107, 9.171, length * 0.55, 0.554, 0.163, INK)
        self.angles.pop()
        b(0, 1.244, 9.352, length * 0.75, 1.608, 0.867, ASH)
        b(0, 1.244, 10.208, length * 0.781, 1.713, 0.095, INK)
        b(u, -1.227, -0.364, length * 0.475, 0.26, 0.94, HEATH, "brick")
        self.rail(u, -1.227, length * 0.462, 0.566)
        if n in ("65", "63a"):
            self.planter(u, -0.766, 1.781)

    def band(self):
        b = self.box
        n = self.number
        w = self.w
        if n == "37-39":
            b(0, -0.066, 8.428, w, 0.185, 0.438, INK)
            self.shop(0, w, self.sign, INK, False)
            for k in range(4):
                u = (k - 1.5) * w / 4
                for h in (3.978, 6.216):
                    self.light(u, 0.173, h, w / 4 - 0.43, 1.456, 3)
                b(u + w / 8 - 0.056, -0.146, 3.34, 0.161, 0.309, 5.338, ASH)
            for s in (-1, 0, 1):
                self.pole(s * w * 0.362, -2.949, 0.052, -0.216, 1.147, SLATE)
        elif n == "50":
            self.shop(0, w, "MEDBAR", INK)
            for k in range(-1, 2):
                for h in (4.027, 6.822):
                    self.light(k * 2.875, 0.102, h, 1.392, 1.697, 1)
            self.angles.append((-math.pi / 2, -w / 2 - 0.076, 10.213))
            for k in range(-3, 4):
                for h in (4.027, 6.822):
                    self.light(k * 2.81, 0.139, h, 1.342, 1.512, 1)
            for x in (-5.221, 2.517):
                self.light(x, 0.192, 0.715, 4.911, 1.83, 4)
            self.portal(-1.251, False)
            self.angles.pop()
            for k in (-1, 1):
                b(k * 2.365, -2.327, 0.245, 2.997, 0.047, 0.793, INK)
                for i in (-1, 1):
                    self.pole(
                        k * 2.365 + i * 1.508, -2.327, 0.035, -0.255, 1.112, SLATE
                    )
            self.lamp(-3.29, -2.748)
        elif n == "29":
            self.shop(-1.014, w - 2.031, self.sign, (107, 69, 77))
            self.portal(w / 2 - 1.121, True)
            for k in range(-2, 3):
                u = k * 2.122
                if abs(k) != 2:
                    b(u, -0.114, 4.163, 1.792, 0.216, 3.817, IVORY)
                self.light(u, 0.202, 4.514, 1.314, 3.047, 1)
                self.light(u, 0.102, 9.079, 1.346, 2.419, 1)
                b(u, -0.05, 11.468, 1.411, 0.174, 0.174, HEATH, "brick")
            for u in (-3.451, -0.463, 2.611):
                self.pavement(u, -2.875)
            self.planter(-0.151, -4.326, 7.721)
        elif n == "60":
            # Council 18/01095/FUL, site and context para 1.2. This parcel
            # spans both 59 and 60 and the survey shows one shared ridge.
            for k in (-1, 0, 1):
                u = w / 3 * k
                b(u, -0.131, 6.003, 2.867, 0.558, 0.167, IVORY)
                for s in (-1, 1):
                    b(u + s * 1.183, -0.168, 5.763, 0.182, 0.335, 0.286, ASH, "ashlar")
                self.sash(u, 4.098, 2.137, 1.563, 0.093, 3)
                self.sash(u, 6.739, 2.112, 1.612, 0.091, 3)
            b(0.811, 3.85, 9.239, 0.929, 1.354, 2.458, HEATH, "brick")
            for k in range(3):
                self.pole(0.811, 3.427 + k * 0.407, 0.139, 11.631, 12.039, HEATH)
            self.shop(-w * 0.222, w * 0.554, None, INK, False)
            self.portal(w * 0.132, False)
            self.sash(w * 0.329, 0.709, 2.161, 2.067, 0.113, 3)
            b(0, -0.088, 8.798, w, 0.356, 0.247, ASH)
        else:
            self.shop(0, w, self.sign, (63, 73, 75), True)
            for u in (-2.764, 2.764):
                self.sash(u, 4.224, 1.48, 1.762, 0.075, 2)
                self.sash(u, 7.224, 1.455, 1.51, 0.075, 2)
                self.pavement(u, -2.823)
            b(0, -0.077, 9.162, w, 0.27, 0.576, IVORY)
            b(0, -0.107, 9.706, w, 0.31, 0.081, SLATE)

    def small_shop(self):
        b = self.box
        n = self.number
        w = self.w
        self.trim(0, w, self.eave)
        if n == "40":
            self.shop(0, w, self.sign, INK)
            # Vertical blue slats on the open-front bar. A narrow door
            # remains at the left, the long timber benches face the bar.
            blue = (24, 81, 134)
            for j in range(30):
                x = w * (j - 14.5) / 30
                b(x, -0.674, 2.723, 0.132, 0.12, 0.648, blue)
                if x > -0.914:
                    b(x, -0.523, -0.242, 0.132, 0.113, 1.283, blue)
            for i in (-1, 1):
                x = i * 1.189
                for h in (4.191, 7.044, 9.762):
                    self.sash(x, h, 1.366, 1.83, 0.087, 2)
                x = 0.829 + i * 0.881
                z = self.surface(x, -2.161)
                for offset in (-0.521, 0, 0.521):
                    h = 0.774 if not offset else 0.432
                    b(
                        x + offset,
                        -2.207,
                        z + h,
                        0.391 if offset else 0.651,
                        2.023,
                        0.063,
                        (174, 115, 61),
                    )
                    for end in (-1, 1):
                        b(
                            x + offset,
                            -2.207 + end * 0.87,
                            z - 0.113,
                            0.052,
                            0.081,
                            h + 0.132,
                            INK,
                        )
            self.lamp(2.435, -3.944)
            return
        if n == "25":
            self.shop(0, w, self.sign, INK)
            self.angles.append((math.pi / 2, w / 2, 4.663))
            for k in (-1, 1):
                self.sash(k * 2.278, 4.112, 1.393, 1.846, 0.087, 3)
                self.sash(k * 2.278, 7.163, 1.393, 1.539, 0.087, 3)
            self.shop(0, 9.272, None, INK, False)
            self.angles.pop()
        else:
            colour = INK if n in ("46", "47") else (86, 100, 101)
            self.shop(-0.53, w - 1.071, self.sign, colour, n == "44")
            self.portal(w / 2 - 0.684, True)
            self.arched_head(w / 2 - 0.684, self.base + 2.085, 1.069)
            if n == "46":
                for s, c in zip((-1, 0, 1), ((45, 111, 63), WHITE, RED), strict=True):
                    b(-0.53 + s * 0.239, -0.751, 2.827, 0.24, 0.068, 0.094, c)
            if n == "47":
                for k in range(17):
                    b(-2.61 + 0.253 * k, -0.693, 0.053, 0.031, 0.041, 2.561, INK)
        if n == "44":
            self.tripartite(-0.211, 3.397, True)
        else:
            self.sash(0, 4.011, 1.591, 1.948, 0.082, 3)
        self.sash(0, 7.153, 1.523, 1.62, 0.082, 3)
        if n in ("44", "45", "46"):
            self.pavement(0.109, -2.573)
            if n == "44":
                self.pavement(-0.391, -3.937)
        if n in ("46", "47"):
            self.planter(0.172, -4.277, 3.571)

    def post_office(self):
        b = self.box
        w = self.w
        n = self.number
        sand = (210, 184, 136)
        b(0, -0.055, -0.693, w, 0.314, 4.489, sand, "ashlar")
        for j in range(9):
            b(0, -0.215, 0.412 * j, w, 0.027, 0.021, (133, 118, 91))
        for h in (3.474, 3.722, 8.204, 11.218):
            b(0, -0.13, h, w, 0.452, 0.213 if h != 8.204 else 0.126, sand, "ashlar")
        for j in range(3):
            u = (j - 1) * w / 3
            for h, height in ((4.646, 2.436), (8.897, 1.829)):
                b(u, -0.152, h - 0.137, 1.601, 0.312, height + 0.286, sand, "ashlar")
                self.sash(u, h, 1.265, height, 0.36, 2)
            if n == "37a" and j == 1:
                self.pediment(u, 7.314)
            else:
                b(u, -0.183, 7.316, 1.941, 0.377, 0.137, ASH)
                b(u, -0.249, 7.516, 2.13, 0.493, 0.163, IVORY)
            if j != 2 or n == "37a":
                self.dormer(u, 1.389, 11.547, 1.479)
            if (j == 2 and n == "Mail") or (j == 0 and n == "37a"):
                self.angles.append((0, u, -0.239))
                self.portal(0, False)
                self.angles.pop()
            else:
                self.light(u, 0.314, 1.098, 1.487, 1.827, 1)
            self.pavement(u, -2.337)
        for s in (-1, 1):
            b(s * w * 0.45, -0.126, 3.837, 0.104, 0.201, 7.676, INK)
        if n == "Mail":
            logo(
                self,
                "ROYAL MAIL HOUSE",
                w / 2,
                0.376,
                7.862,
                12.452,
                0.481,
                IVORY,
                None,
            )
        b(0, -1.232, 3.193, w - 0.541, 2.047, 0.127, ASH)
        b(0, -2.22, 3.047, w - 0.546, 0.133, 0.218, (128, 127, 121))
        b(0, -3.682, -0.261, w - 1.486, 0.11, 1.324, SLATE)
        logo(self, "MAIL ROOM", 0, 3.758, 0.611, 1.976, 0.286, WHITE, None)

    def oxford_house(self):
        b = self.box
        w = self.w
        # Oxford House has a projecting central stone bay beneath a
        # raised curved crest and striped piers on the two outer corners.
        for s in (-1, 1):
            self.shop(s * 0.282 * w, w * 0.432, "CARNICERO", INK)
            for j in range(5):
                u = s * (2.714 + 1.587 * j)
                self.sash(u, 4.163, 1.127, 2.931, 0.113, 2)
                self.sash(u, 8.488, 1.127, 1.998, 0.113, 2)
                self.pediment(u, 7.193)
            for u in (s * 1.652, s * (w / 2 - 0.376)):
                for j in range(10):
                    b(
                        u,
                        -0.122,
                        3.693 + j * 0.773,
                        0.627,
                        0.311,
                        0.296,
                        IVORY,
                        "ashlar",
                    )
            self.planter(5.268 * s, -4.19, 6.08)
            for j in range(3):
                self.pavement(s * (2.875 + j * 2.874), -2.798)
        for h in (7.849, 10.759, 11.023, 11.307, 12.022):
            b(0, -0.107, h, w, 0.366, 0.153, IVORY, "ashlar")
        for i in range(42):
            b((i - 20.5) * 0.512, -0.221, 10.62, 0.129, 0.312, 0.221, IVORY)
        b(0, -0.197, -0.484, 3.141, 0.451, 4.283, INK)
        b(0, -0.398, 0.059, 1.932, 0.148, 2.48, RED)
        for s in (-1, 1):
            for h in (0.325, 1.319):
                b(s * 0.503, -0.511, h, 0.715, 0.081, 0.862, HEATH)
        self.angles.append((0, 0, -0.39))
        self.arched_head(0, 2.532, 1.952)
        self.angles.pop()
        self.tripartite(0, 4.134, False)
        self.sash(0, 8.097, 1.364, 2.031, 0.117, 2)
        self.arched_head(0, 10.312, 1.394)
        for a, c in pairwise(np.linspace(0, math.pi, 25)):
            self.poly(
                [
                    (r * math.cos(t), -0.427, 11.17 + 0.716 * r * math.sin(t))
                    for r, t in ((1.858, a), (2.229, a), (2.229, c), (1.858, c))
                ],
                IVORY,
                "ashlar",
            )
        for a, c in pairwise(np.linspace(0, 2 * math.pi, 33)):
            self.poly(
                [
                    (r * math.cos(t), -0.493, 11.581 + r * math.sin(t))
                    for r, t in ((0.482, a), (0.65, a), (0.65, c), (0.482, c))
                ],
                ASH,
                "ashlar",
            )

    def frontage(self):
        n = self.number
        if n == "61B":
            # The two-storey bow is mapped in the flank wall.
            for a, c in pairwise(self.q):
                if min(a[0], c[0]) < -2.642 and 6.032 <= min(a[1], c[1]) < 10:
                    self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
                    for h in (3.917, 7.021):
                        self.sash(0, h, math.dist(c, a) - 0.102, 1.849)
                    self.angles.pop()
        if self.kind == "post":
            for a, c in pairwise(self.q):
                if a[1] > 4 or c[1] > 4 or math.dist(c, a) > 6:
                    continue
                self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
                b = self.box
                b(
                    0,
                    -0.055,
                    -0.693,
                    math.dist(c, a),
                    0.314,
                    4.49,
                    (210, 184, 136),
                    "ashlar",
                )
                for h in (3.474, 3.722, 8.204, 11.218):
                    b(0, -0.13, h, math.dist(c, a), 0.452, 0.211, IVORY)
                self.sash(0, 4.648, 1.202, 2.433, 0.141, 2)
                self.sash(0, 8.861, 1.182, 1.87, 0.141, 2)
                self.light(0, 0.301, 1.119, 1.291, 1.821, 1)
                self.angles.pop()
        self.angles.append(self.edge)
        if self.kind == "post":
            self.post_office()
        elif self.kind == "office":
            self.oxford_house()
        elif self.kind == "band":
            self.band()
        elif self.kind == "shop":
            self.small_shop()
        elif self.kind == "tile":
            self.modern()
        elif self.kind == "practice":
            self.practice()
        elif self.kind == "regency":
            if n == "16":
                self.regent(-self.w / 4, self.w / 2, "16")
                self.regent(self.w / 4, self.w / 2, "16a")
            else:
                self.regent(0, self.w, n)
        elif self.kind == "oriel":
            if n == "20B":
                self.oriel(-self.w / 4, self.w / 2, "21")
                self.oriel(self.w / 4, self.w / 2, "22")
            else:
                self.oriel(0, self.w, n)
        self.angles.pop()


def terminus_return(m, r):
    """Carry the south portico courses around the east face of the north wing."""
    from city_terminus import CHAR, FACING, PALE, SLATE as TILE_GREY, Terminus

    t = Terminus(r, dict(unit="1739", front=0, height=13.922))
    for side in (0, 1):
        w = t.face(side)
        u = w * 0.5
        t.box(u, -0.014, -0.72, w, 0.092, 4.192, FACING, "stone")
        t.box(u, -0.086, -0.518, w, 0.191, 0.822, CHAR)
        for j in range(9):
            t.panel(u, 0.068, j * 0.378 + 0.04, w, 0.024, (157, 147, 134))
            for x in np.arange(0.211 + 0.512 * (j % 2), w, 1.023):
                t.panel(x, 0.071, j * 0.378 + 0.051, 0.022, 0.361, (157, 147, 134))
        for z, d, h in [
            (3.333, 0.229, 0.266),
            (3.553, 0.342, 0.138),
            (7.641, 0.172, 0.182),
            (10.418, 0.188, 0.234),
            (10.603, 0.337, 0.138),
        ]:
            t.box(u, -d * 0.5 + 0.012, z, w + 0.047, d + 0.043, h, PALE, "stone")
        # Slate apron on the existing gable. Leave every Oxford Street
        # triangle in place, including the original end ridge and roof.
        profile = (
            [(0, 13.399), (w, 12.291)]
            if side
            else [(0, 11.585), (5.461, 13.922), (w, 13.399)]
        )
        for (x0, z0), (x1, z1) in pairwise(profile):
            t.poly(
                [
                    (x0, -0.292, 10.724),
                    (x1, -0.292, 10.724),
                    (x1, -0.032, z1),
                    (x0, -0.032, z0),
                ],
                TILE_GREY,
                "tile",
            )
        for x in [1.539, 4.873] if not side else [u]:
            t.sash(x, 0.181, 4.258, 1.447, 2.324)
            t.sash(x, 0.121, 8.162, 1.329, 1.748)
            t.box(x, -0.197, 6.647, 1.899, 0.446, 0.226, WHITE, "stone")
            for sign in (-1, 1):
                t.box(
                    x + sign * 0.825, -0.179, 6.362, 0.136, 0.304, 0.359, PALE, "stone"
                )
            if not side:
                t.box(x, 0.318, 10.792, 1.611, 1.341, 1.588, TILE_GREY, "tile")
                t.light(x, 10.913, 1.261, 1.292, 0.393, WHITE)
                t.box(x, 0.311, 12.341, 1.744, 1.504, 0.143, (153, 145, 137))
        # Wider middle window occupies the former carriage arch.
        span = 4.973 if not side else 1.43
        t.light(u, 0.791, span, 1.972, 0.14, WHITE, 3 if not side else 2)
        t.box(u, -0.155, 0.641, span + 0.326, 0.322, 0.168, PALE, "stone")
        t.box(u, -0.14, 2.811, span + 0.519, 0.332, 0.154, PALE, "stone")
        if not side:
            for j in range(4):
                t.box(
                    u - 2.157 + j * 1.441,
                    -0.181,
                    2.962,
                    0.346,
                    0.311,
                    0.316,
                    FACING,
                    "stone",
                )
            t.rail(0.06, w - 0.115, 1.289, -0.022, 4)
        t.angles.pop()
    for role, parts in t.parts.items():
        m.parts[role].extend(parts)


def build(m, key):
    b = Oxford(rows()[key], REGISTER[key])
    b.masonry()
    b.frontage()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
    if key == "way/183440541":
        terminus_return(m, rows()[key])
