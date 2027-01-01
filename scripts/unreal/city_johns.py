"""John's Road on the Woolston survey datum. See johns.json for evidence.

The address list uses OSM punctuation. Sold house records use 'Johns Road'.
Joined plot labels describe one mapped volume even when divided into flats.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, COLOURS, DARK, HEATH, IVORY, REPORT, SLATE, WHITE
from city_college import College
from city_glen import STONE
from city_northbrook import Northbrook
from old_landmarks import tube
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/johns.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


PINK = (181, 134, 128)
COOP = (41, 142, 160)
NAVY = (46, 67, 95)


class Johns(Northbrook):
    def profile(self, row):
        n = self.number
        if n not in ("Brewers", "Coop", "S1", "S2"):
            super().profile(row)
            # Both early terrace wings descend continuously behind short
            # front pitches. At 16 the survey shows a separate low roof.
            if n in ("13", "15", "16", "34"):
                self.peak, self.high, self.pitch, self.cut = {
                    "13": (4.273, 7.286, 0.479, self.depth),
                    "15": (4.037, 7.77, 0.504, self.depth),
                    "16": (4.238, 7.159, 0.393, 8.806),
                    "34": (3.459, 7.894, 0.587, 6.994),
                }[n]
                self.eave = self.high - self.peak * self.pitch
                self.tail = (
                    []
                    if self.cut == self.depth
                    else [(self.cut, self.depth, 3.169 if n == "16" else 2.287)]
                )
            if n == "49":
                self.wall = PINK
            if n == "8":
                self.frame = DARK
            if n == "24":
                self.frame = (157, 172, 143)
            if n in ("25", "41"):
                self.door = {"25": (164, 193, 199), "41": (167, 201, 184)}[n]
            return
        self.cut = self.depth
        self.peak = self.cut / 2
        self.high = {"S1": 2.65, "S2": 2.58, "Brewers": 7.748, "Coop": 6.716}[n]
        self.eave = self.high - 0.081

    def numbered_pairs(self):
        from city_swift import crossing

        n = self.number
        b = self.box
        z = self.base
        if n == "15":
            self.shell()
        else:
            axis, height, slope, gradient, datum = {
                "12": (4.235, 7.593, 0.478, 0.531, 6.618),
                "10": (4.235, 7.643, 0.478, -0.504, 7.237),
                "5,5a": (4.263, 7.623, 0.481, 0.524, 7.007),
                "13": (4.039, 7.557, 0.527, 0.53, 6.93),
            }[n]
            self.eave = height - axis * slope
            shape = self.shape
            if n != "13":
                # Follow the party line back to the mapped neck so the
                # longitudinal return cannot overlap its neighbour.
                q = self.q
                idx = 3 if n == "10" else 1 if n == "12" else 2
                a, b0 = (q[0], q[5]) if n == "12" else (q[0], q[1])
                t = (q[idx + 1, 1] - a[1]) / (b0[1] - a[1])
                seam = a + (b0 - a) * t
                if n == "12":
                    shape = sh.Polygon([seam, *q[2:6]])
                    rear = sh.Polygon([seam, *q[:3]])
                    prism(
                        self,
                        rear,
                        -1.125,
                        6.948,
                        self.wall,
                        self.role,
                        0,
                        2.757,
                        0.565,
                        SLATE,
                    )
                elif n == "10":
                    shape = sh.Polygon([seam, *q[1:5]])
                    rear = sh.Polygon([seam, *q[4:]])
                    prism(
                        self,
                        rear,
                        -1.125,
                        6.998,
                        self.wall,
                        self.role,
                        0,
                        -2.739,
                        0.472,
                        SLATE,
                    )
                else:
                    shape = sh.Polygon([seam, *q[3:]])
                    rear = sh.Polygon([seam, *q[1:4]])
                    prism(
                        self,
                        rear,
                        -1.125,
                        6.894,
                        self.wall,
                        self.role,
                        0,
                        2.843,
                        0.53,
                        SLATE,
                    )
            if n == "12":
                # Constrain the end slope to the bottom of the measured
                # main pitch over the blue door, retaining the shared crest.
                gradient = (self.eave + self.q[4, 1] * slope - datum) / self.q[4, 0]
            planes = np.array(
                [
                    (0, slope, height - axis * slope),
                    (0, -slope, height + axis * slope),
                    (gradient, 0, datum),
                ]
            )
            crossing(
                self,
                shape,
                0,
                3.134 if n == "13" else 5.113,
                planes,
                np.array([(0, 0, 2.876)]),
                self.wall,
                SLATE,
                self.role,
            )
            b(self.x, -0.061, self.eave - 0.115, self.w, 0.191, 0.141, WHITE)
            b(self.x, -0.123, self.eave + 0.029, self.w, 0.179, 0.077, DARK)
            for a, a1 in pairwise(self.q):
                if a[0] - a1[0] < 1.546 or min(a[1], a1[1]) < 7:
                    continue
                self.angles.append((math.atan2(*(a1 - a)[::-1]), *(a + a1) * 0.5))
                self.light(0, 0.064, 0.781, 1.12, 1.107)
                if n != "13":
                    self.light(0, 0.052, 3.461, 1.135, 1.181)
                self.angles.pop()
        if n == "12":
            self.door = (83, 76, 135)
            self.portal(1.874, False)
            self.light(-0.954, 0.044, z + 0.813, 1.987, 1.411, 3)
            b(-0.954, -0.116, z + 2.301, 2.248, 0.236, 0.152, IVORY)
            self.light(-0.923, 0.053, z + 3.537, 0.986, 1.344, 1)
            self.light(1.793, 0.051, z + 3.537, 0.644, 1.344, 1)
            for u, span, level in ((-0.923, 1.213, 4.972), (1.866, 1.577, 2.316)):
                b(u, -0.129, z + level, span, 0.219, 0.127, (206, 165, 92), "brick")
            logo(self, "12", 1.874, 0.317, z + 2.21, 0.423, 0.16, DARK, (206, 165, 92))
            b(2.756, -1.408, -0.423, 0.183, 2.604, 1.07, HEATH, "brick")
            b(2.756, -1.408, 0.638, 0.212, 2.634, 0.09, (181, 112, 74), "brick")
            return
        if n == "10":
            # The small bracketed hood belongs to 10, on the viewer's
            # left when standing in front of its three-part light.
            self.portal(-1.823, False)
            self.canopy(-1.792, 1.463, z + 2.291)
            self.light(0.899, 0.043, z + 0.813, 1.893, 1.411, 3)
            b(0.899, -0.114, z + 2.301, 2.196, 0.241, 0.156, IVORY)
            self.light(0.912, 0.053, z + 3.537, 0.983, 1.344, 1)
            b(0.912, -0.129, z + 4.972, 1.157, 0.219, 0.118, (206, 165, 92), "brick")
            b(0.912, -0.145, z + 4.844, 1.015, 0.165, 0.072, WHITE)
            tube(self, 2.564, -0.084, [(-0.488, 0.054), (self.eave, 0.054)], IVORY, 8)
            return
        hand = self.hand
        dx = hand * (self.w / 2 - 0.83)
        x = -hand * (0.733 if n == "13" else 1.058)
        self.portal(dx, True)
        if n == "13":
            self.arch_band(dx, z)
            self.flue(1.634)
            # White parapet at the drive with a gap on the left.
            y = -2.227
            h = self.surface(0.715, y)
            b(0.793, y, h - 0.226, 3.061, 0.211, 0.994, WHITE, "paint")
            b(0.793, y, h + 0.757, 3.074, 0.238, 0.071, IVORY)
            b(-0.137, -0.147, z + 1.468, 0.324, 0.108, 0.116, DARK)
        for level in (0.795, 3.468):
            w = 1.211 if n != "5,5a" else 1.113
            self.light(x, 0.074, z + level, w, 1.464, 1)
            colour = (87, 89, 96) if n == "13" else IVORY
            b(x, -0.199, z + level - 0.124, w + 0.256, 0.164, 0.083, colour)
            b(x, -0.13, z + level + 1.536, w + 0.209, 0.148, 0.178, colour)
            if n == "13":
                for i in (-1, 1):
                    b(x + i * 0.198, -0.231, z + level, 0.025, 0.028, 1.471, WHITE)
                for j in (0.36, 0.733, 1.102):
                    b(x, -0.232, z + level + j, w, 0.029, 0.025, WHITE)
        if n == "5,5a":
            # The front marker is behind a rounded shrub, not a rigid wall.
            h = self.surface(x, -1.482)
            for j in (-1, 0, 1):
                tube(
                    self,
                    x + 0.317 * j,
                    -1.45,
                    [
                        (h - 0.166, 0.19),
                        (h + 0.822, 0.641),
                        (h + 1.535, 0.448),
                        (h + 1.834, 0.238),
                    ],
                    (70 + 9 * j, 98, 52),
                    8,
                    "paint",
                )
        tube(
            self,
            2.227 if n == "13" else self.x + self.w / 2 - 0.143,
            -0.073,
            [(-0.548, 0.056), (self.eave, 0.055)],
            DARK,
            8,
        )

    def home(self):
        n = self.number
        k = self.kind
        s = self.hand
        z = self.base
        w = self.w
        x = self.x - w * s * 0.153
        dx = self.x + s * (w * 0.5 - 0.862)
        if w < 4:
            dx = self.x + s * 0.892
            x = self.x - s * 0.746
        if n == "2c,2d":
            x = self.x - 0.213
            # Narrow hall light under the hood immediately beside 2b.
            # The neighbouring entrance is concealed by a shrub.
            self.light(dx, 0.046, 1.021, 0.829, 0.911)
            self.portal(self.x - w * 0.346, False)
            for j in range(6):
                xh = self.x - w * 0.411 + j * 0.423
                h = self.surface(xh, -1.349)
                tube(
                    self,
                    xh,
                    -1.349,
                    [
                        (h - 0.138, 0.167),
                        (h + 1.417, 0.638),
                        (h + 2.163 + math.sin(j) * 0.252, 0.265),
                    ],
                    (72 + 4 * j, 94 + 2 * j, 59),
                    8,
                    "paint",
                )
        else:
            self.portal(
                dx,
                k in ("bay", "plain", "bow") or n in ("1", "3a", "6", "43", "47", "51"),
            )
        if n == "47":
            # The yellow repair runs up the outer jamb of the brick arch.
            self.box(
                dx + 0.729,
                -0.116,
                z - 0.181,
                0.148,
                0.113,
                2.265,
                (192, 155, 87),
                "brick",
            )
            for a, b in pairwise(np.linspace(0, math.pi * 0.533, 14)):
                self.poly(
                    [
                        (dx + r * math.cos(t), -0.176, z + 1.984 + r * math.sin(t))
                        for t, r in ((a, 0.697), (a, 0.781), (b, 0.781), (b, 0.697))
                    ],
                    (193, 161, 105),
                    "brick",
                )
        if n == "45a":
            self.box(dx - 0.874, -0.143, z + 2.153, 0.064, 0.319, 0.067, DARK)
            self.box(dx - 0.874, -0.247, z + 1.868, 0.204, 0.188, 0.316, IVORY)
            self.box(dx - 0.874, -0.247, z + 1.838, 0.236, 0.204, 0.063, DARK)
            self.box(dx - 0.874, -0.247, z + 2.15, 0.261, 0.218, 0.062, DARK)
        if k == "bow":
            self.bow(x)
        elif k == "bay":
            self.window_bay(x)
        elif k in ("flat", "plain"):
            self.sash_window(x, z + 0.669, min(1.253, w * 0.299))
        elif k == "box":
            self.box(x, -0.221, -0.533, 2.567, 0.461, 3.021, self.wall, self.role)
            self.light(x, 0.495, z + 0.757, 2.394, 1.451, 3)
            self.canopy(x, 2.833, z + 2.409)
        else:
            self.light(x, 0.038, z + 0.831, min(2.398, w * 0.44), 1.227, 3)
        if k != "bow":
            width = (
                min(2.121, w * 0.381)
                if k in ("modern", "wide", "box")
                and n not in ("1", "6", "43", "47", "51")
                else min(1.204, w * 0.297)
            )
            self.light(x, 0.044, z + 3.414, width, 1.404, 2 if width > 1.44 else 1)
            self.box(x, -0.104, z + 4.826, width + 0.182, 0.138, 0.094, IVORY)
        if k in ("bow", "modern") or n in (
            "1",
            "10",
            "12",
            "14",
            "16",
            "37",
            "32",
            "34",
            "36",
        ):
            self.light(
                dx,
                0.043,
                z + 3.524,
                0.775 if n != "1" else 0.631,
                1.214 if n != "1" else 0.986,
                1,
            )
        if k in ("flat", "modern", "porch"):
            if k == "flat":
                self.lintel(dx, z + 2.018, 1.285)
            else:
                self.canopy(
                    dx - s * 0.141 if k == "modern" else dx,
                    2.018 if k == "modern" else 1.697,
                    z + 2.324,
                )
        if n == "28":
            self.pointed(x, 0, self.eave - 0.188, 2.485, 0.338)
        if k == "modern":
            self.box(self.x, -0.031, 2.892, w, 0.141, 0.228, self.panel, "brick")
        if n == "57":
            self.arch_band(dx, z)
        if n in ("7,7a", "14"):
            for j in range(11):
                self.box(
                    self.x + w / 2 - 0.141,
                    -0.064,
                    z + 0.241 + 0.413 * j,
                    0.25,
                    0.176,
                    0.196,
                    STONE,
                    "ashlar",
                )
        if n in (
            "1",
            "7,7a",
            "11",
            "14",
            "21",
            "25",
            "31",
            "39",
            "43",
            "45",
            "49",
            "53",
            "57",
            "6",
        ):
            self.flue(self.x + s * w * 0.365)
        tube(
            self,
            self.x - s * (w * 0.5 - 0.092),
            -0.094,
            [(-0.479, 0.047), (self.eave, 0.044)],
            DARK,
            8,
        )
        self.boundary_detail(x)

    def sash_window(self, x, z, w):
        self.light(x, 0.055, z, w, 1.423, 1)
        self.lintel(x, z + 1.436, w)

    def lintel(self, x, z, w):
        self.poly(
            [
                (x - w * 0.491, -0.164, z),
                (x + w * 0.491, -0.164, z),
                (x + w * 0.651, -0.164, z + 0.255),
                (x - w * 0.651, -0.164, z + 0.255),
            ],
            DARK if self.number == "57" else WHITE,
            "ashlar",
        )

    def arch_band(self, x, z):
        for a, b in pairwise(np.linspace(0, math.pi, 18)):

            def p(t, r):
                return x + r * math.cos(t), -0.187, z + 1.992 + math.sin(t) * r

            self.poly([p(a, 0.62), p(a, 0.788), p(b, 0.788), p(b, 0.62)], DARK, "paint")

    def canopy(self, x, w, z):
        self.box(x, -0.373, z - 0.099, w, 0.825, 0.122, WHITE)
        self.poly(
            [
                (x - w / 2, -0.826, z),
                (x + w / 2, -0.826, z),
                (x + w / 2, 0.021, z + 0.422),
                (x - w / 2, 0.021, z + 0.422),
            ],
            self.tile,
            "tile",
        )
        for j in range(4):
            self.box(x, -0.811 + j * 0.191, z + 0.094 * j, w, 0.081, 0.073, SLATE)

    def bow(self, x):
        # Curved ground and upper casements below the timbered gable
        # at 24 and 26. Each pane is tangent to the bow.
        z = self.base
        radius = 2.083

        def point(t):
            return np.array([x + radius * math.sin(t), 1.352 - radius * math.cos(t)])

        for a, b in pairwise(np.linspace(-0.866, 0.866, 8)):
            u, v = point(a), point(b)
            self.angles.append(((a + b) * 0.5, *(u + v) / 2))
            w = np.linalg.norm(v - u)
            self.box(0, 0.051, -0.69, w + 0.065, 0.164, 6.053, self.wall, self.role)
            for h in (0.748, 3.426):
                self.light(0, 0.057, z + h, w - 0.068, 1.426, 1)
                self.box(0, -0.048, z + h - 0.119, w + 0.068, 0.196, 0.096, self.frame)
            self.box(0, -0.054, 5.224, w + 0.121, 0.264, 0.151, WHITE)
            self.angles.pop()
        College.gable(self, x, 3.211, 5.327, 6.651, (76, 91, 75), self.frame, 1)

    def boundary_detail(self, x):
        n = self.number
        w = min(2.673, self.w * 0.526)
        if n in ("8", "4", "6", "10", "12", "14", "16", "20", "2b", "2c,2d"):
            return
        y = -2.226
        base = self.surface(x, y)
        colour = self.wall if n in ("49", "57") else HEATH
        self.box(x, y, base - 0.172, w, 0.211, 0.731, colour, "brick")
        self.box(x, y, base + 0.558, w + 0.057, 0.237, 0.089, ASH)
        for tip in (-1, 1):
            t = x + tip * w * 0.472
            self.box(t, y, base - 0.071, 0.254, 0.296, 1.026, colour, "brick")
            self.box(t, y, base + 0.912, 0.317, 0.361, 0.105, STONE)
        if n in ("25", "27"):
            centre = self.x + self.hand * (self.w / 2 - 0.892)
            for i in range(9):
                self.box(
                    centre + (i - 4) * 0.112,
                    y,
                    base - 0.064,
                    0.103,
                    0.091,
                    0.876,
                    (101, 73, 59),
                    "paint",
                )
            for h in (0.14, 0.669):
                self.box(
                    centre,
                    y - 0.06,
                    base + h,
                    1.041,
                    0.052,
                    0.097,
                    (91, 67, 54),
                    "paint",
                )
            for i in range(9):
                self.box(
                    x + (i - 4) * 0.243,
                    y,
                    base + 0.628,
                    0.145,
                    0.187,
                    0.131,
                    HEATH,
                    "brick",
                )
            self.box(x, y, base + 0.737, w, 0.216, 0.092, HEATH, "brick")
        if n == "29":
            # Horizontal rails and slanted, weathered timber boards.
            for h in (0.598, 0.997):
                self.box(x, y, base + h, w, 0.063, 0.087, (109, 92, 77), "paint")
            for u in np.linspace(x - w * 0.406, x + w * 0.406, 12):
                self.poly(
                    [
                        (u - 0.14, y - 0.069, base + 0.54),
                        (u - 0.049, y - 0.069, base + 0.54),
                        (u + 0.14, y - 0.069, base + 1.136),
                        (u + 0.049, y - 0.069, base + 1.136),
                    ],
                    (106, 98, 79),
                    "paint",
                )
        if n in ("35", "45a", "47", "51"):
            for u in np.linspace(x - w * 0.424, x + w * 0.424, 12):
                self.box(u, y, base + 0.579, 0.034, 0.037, 0.642, DARK)
            self.box(x, y, base + 1.118, w, 0.047, 0.046, DARK)
        if n in ("7,7a", "9", "21", "23", "24", "37", "43"):
            for i in range(7):
                t = x + (i - 3) * 0.334
                h = base + 0.941 + 0.21 * math.sin(i * 0.64)
                tube(
                    self,
                    t,
                    -1.728,
                    [(base - 0.144, 0.177), (h - 0.316, 0.317), (h, 0.141)],
                    (76 + i * 4, 103 + i * 3, 57),
                    7,
                    "paint",
                )
        if n in ("23", "29", "53", "55"):
            self.box(x, -1.166, base - 0.075, 0.53, 0.572, 1.024, COLOURS["green"])
            self.box(x, -1.166, base + 0.929, 0.572, 0.607, 0.071, DARK)

    def business(self):
        if self.number == "Brewers":
            ranges = ((-20, -3.539, 3.797), (-3.539, 3.124, 5.922), (3.124, 20, 7.748))
            for start, end, top in ranges:
                q = self.shape.intersection(sh.box(start, -1, end, 34))
                prism(
                    self,
                    q,
                    -1.366,
                    top,
                    self.wall,
                    self.role,
                    1,
                    3.379,
                    0.113 if start < 0 else 0.325,
                    SLATE,
                )
            self.angles.append((0.006, -0.136, 0.142))
            self.box(0, -0.081, 2.717, 30.3, 0.245, 0.693, NAVY, "paint")
            for x in (-13, -9.14, -5.28):
                self.box(x, -0.103, -0.061, 3.48, 0.182, 2.594, DARK)
                for j in range(14):
                    self.box(x, -0.245, 0.032 + j * 0.173, 3.397, 0.121, 0.146, IVORY)
            logo(self, "BREWERS", 7.053, 0.259, 3.305, 5.371, 0.519, WHITE, NAVY)
            for x in (-1.456, 1.876, 5.208, 8.54, 11.872):
                self.light(x, 0.091, 0.545, 2.987, 1.93, 3)
                self.light(x, 0.091, 3.852, 1.446, 1.308, 2)
            self.portal(14.617, False)
            self.angles.pop()
            self.angles.append((1.84, 16.119, 4.143))
            self.box(0, -0.113, 2.733, 4.68, 0.254, 0.71, NAVY)
            logo(self, "BREWERS", 0, 0.326, 3.354, 4.315, 0.558, WHITE, NAVY)
            self.light(0, 0.07, 0.697, 3.763, 1.762, 4)
            self.angles.pop()
        else:
            for start, end, top in (
                (-1, 4.686, 4.317),
                (4.686, 20.84, 6.716),
                (20.84, 30, 3.688),
            ):
                q = self.shape.intersection(sh.box(-30, start, 30, end))
                prism(self, q, -1.445, top, self.wall, self.role, roof=SLATE)
            for i, (a, b) in enumerate(pairwise(self.q[:3])):
                width = np.linalg.norm(b - a)
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                self.box(0, -0.11, 3.031, width, 0.349, 0.895, COOP, "paint")
                for u in (-1, 1):
                    self.light(u * width * 0.288, 0.051, 0.458, width * 0.381, 2.196, 3)
                if not i:
                    self.portal(0, False)
                    logo(self, "CO OP", 0, 0.361, 3.832, 3.329, 0.698, WHITE, COOP)
                self.angles.pop()


def build(m, key):
    b = Johns(rows()[key], REGISTER[key])
    if b.number in ("10", "12", "5,5a", "13", "15"):
        b.numbered_pairs()
    elif b.kind == "shed":
        prism(b, b.shape, -0.847, b.high, b.wall, b.role, 1, b.peak, 0.119, SLATE)
        College.shutters(b)
    elif b.kind in ("paintshop", "grocer"):
        b.business()
    else:
        b.shell()
        b.home()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
