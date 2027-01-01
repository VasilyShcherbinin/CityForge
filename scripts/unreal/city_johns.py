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

    def shopface(
        self, a, b, count, *, sill=0.22, lintel=2.682, frame=DARK, sliding=False
    ):
        """Glazing with real lintels and separate mullions along an oblique edge."""
        a, b = np.asarray(a), np.asarray(b)
        self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
        width = np.linalg.norm(b - a)
        put = self.box
        put(0, -0.047, sill, width, 0.118, lintel - sill, frame)
        for i in range(count):
            step = width / count
            split = 2.119 if sliding else lintel - 0.124
            x = (i + 0.5) * step - width / 2
            put(
                x,
                -0.12,
                sill + 0.092,
                step - 0.087,
                0.052,
                split - sill - 0.172,
                (57, 75, 78),
                "glass",
            )
            if sliding:
                put(
                    x,
                    -0.118,
                    split,
                    step - 0.067,
                    0.051,
                    lintel - split - 0.073,
                    (74, 89, 89),
                    "glass",
                )
                put(
                    x, -0.173, sill + 0.951, step - 0.061, 0.043, 0.089, (159, 166, 160)
                )
                if abs(x) < step:
                    put(
                        x - np.sign(x) * step * 0.389,
                        -0.213,
                        sill + 0.726,
                        0.039,
                        0.061,
                        0.523,
                        ASH,
                    )
        self.angles.pop()

    def business(self):
        if self.number == "Brewers":
            self.brewers()
        else:
            self.grocer()

    def brewers(self):
        # Unit 30 comprises the corner shop and pitched ranges down John's Road.
        # The return dies into a much lower roof immediately behind No 28.
        from city_swift import crossing

        b = self.box
        ivory = (226, 217, 192)
        john = (149, 80, 55)
        blue = (29, 48, 87)
        first = self.shape.intersection(sh.box(-19, -1, -3.462, 10))
        rear = self.shape.intersection(sh.box(-3.462, -1, 2.929, 10))
        end = self.shape.intersection(sh.box(2.929, -1, 19, 10))
        prism(self, first, -0.95, 4.525, john, "brick", 1, 3.756, 0.594, SLATE)
        prism(
            self,
            rear.intersection(sh.box(-4, -1, 3, 4.871)),
            -0.976,
            6.773,
            john,
            "brick",
            1,
            2.537,
            0.529,
            SLATE,
        )
        prism(
            self,
            rear.intersection(sh.box(-4, 4.871, 3, 10)),
            -0.944,
            3.128,
            john,
            "brick",
            roof=SLATE,
        )
        # Clipped hip at the chamfered end, with the measured ridge turning
        # behind the shops, not a continuous flat cap over the whole block.
        crossing(
            self,
            end,
            0,
            6.116,
            np.array(
                [
                    [0, 0.498, 6.316],
                    [0, -0.506, 10.065],
                    [0.529, 0, 4.578],
                    [-0.498, 0, 14.956],
                ]
            ),
            np.array([[0.527, 0, 1.611], [-0.506, -0.175, 15.534], [0, 0.481, 6.359]]),
            john,
            SLATE,
            "brick",
        )
        a, c = self.q[5:7]
        self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
        for x in (-4.31, -0.03, 4.297):
            b(x, -0.045, -0.241, 3.723, 0.187, 2.621, DARK)
            for j in range(14):
                b(x, -0.151, -0.121 + j * 0.17, 3.53, 0.081, 0.145, (176, 176, 168))
        self.angles.pop()
        a, c, d = self.q[6:9]
        angle = math.atan2(*(c - a)[::-1])
        self.angles.append((angle, *a))
        for x in (1.791, 4.413, 8.531, 11.553):
            self.light(x, 0.052, 3.639, 1.286, 1.329)
        for x in (2.918, 8.596):
            self.light(x, 0.052, 0.877, 2.349, 1.194, 3)
        b(13.012, -0.047, 0.041, 1.374, 0.185, 2.391, DARK)
        b(13.012, -0.154, 0.091, 1.19, 0.067, 2.17, blue)
        b(12.884, -0.212, 1.035, 0.796, 0.055, 0.811, (66, 88, 88), "glass")
        b(12.724, -0.056, 6.384, 12.789, 0.172, 0.143, DARK)
        self.angles.pop()
        # The blue fascia turns the splayed corner. The street windows
        # correlate across the Yell photo and the independent Foursquare view.
        p = self.q[0]
        t = (p - d) / np.linalg.norm(p - d)
        self.angles.append((math.atan2(*t[::-1]), *d))
        length = np.linalg.norm(p - d)
        b(length / 2, -0.061, 2.866, length, 0.181, 3.669, ivory, "paint")
        b(length / 2, -0.124, 6.493, length, 0.276, 0.133, DARK)
        b(length / 2, -0.141, 3.856, 2.834, 0.088, 0.057, WHITE)
        self.light(length * 0.513, 0.189, 4.133, 2.119, 1.585, 3)
        b(length * 0.502, -0.151, 4.042, 2.266, 0.207, 0.086, ivory, "ashlar")
        b(length / 2, -0.222, 2.948, length + 0.14, 0.557, 0.652, blue, "paint")
        b(length / 2, -0.208, 2.863, length + 0.1, 0.572, 0.084, IVORY)
        b(length / 2, -0.221, 3.59, length + 0.17, 0.567, 0.061, ASH)
        logo(self, "Brewers", length * 0.487, 0.517, 3.274, 1.873, 0.486, WHITE, None)
        for x in (length * 0.133, length * 0.837):
            for z in (3.257, 3.296):
                b(x, -0.531, z, 0.747, 0.035, 0.017, IVORY)
        self.angles.pop()
        self.angles.append((math.atan2(*(d - c)[::-1]), *(d + c) / 2))
        span = np.linalg.norm(d - c)
        b(0, -0.171, 2.954, span + 0.382, 0.55, 0.645, blue, "paint")
        b(0, -0.462, 3.47, 0.392, 0.023, 0.044, (218, 173, 56))
        logo(self, "Brewers", 0, 0.469, 3.27, 1.742, 0.437, WHITE, None)
        b(0, -0.159, 2.862, span + 0.344, 0.54, 0.092, IVORY)
        self.angles.pop()
        mid = d + 2.165 * t
        self.shopface(c, d, 1, sill=0.303, lintel=2.866)
        self.shopface(d, mid, 1, sill=0.302, lintel=2.865)
        self.shopface(
            mid, p, 2, sill=0.158, lintel=2.862, frame=(187, 192, 186), sliding=True
        )
        for xy in (c, d, mid):
            b(*xy, 0.251, 0.236, 0.286, 2.634, ivory, "ashlar")
        self.angles.append((math.atan2(*(d - c)[::-1]), *(c + d) / 2))
        for x, color in [
            (-span * 0.458, (147, 146, 120)),
            (span * 0.458, (154, 93, 87)),
        ]:
            b(x, -0.177, 0.255, 0.221, 0.104, 2.599, color, "paint")
            for j in range(12):
                b(
                    x + 0.048 * math.cos(1.87 * j),
                    -0.239,
                    0.366 + 0.197 * j,
                    0.074,
                    0.017,
                    0.034,
                    (217, 188, 167),
                )
        for row in range(3):
            for j in range(5 - row):
                x = -0.612 + 0.307 * j
                z = 0.345 + row * 0.248
                b(x, -0.154, z, 0.261, 0.046, 0.232, (200, 197, 181))
                b(x, -0.19, z + 0.066, 0.24, 0.021, 0.092, (80, 114, 143))
        self.angles.pop()
        # Paint tins stand on the projecting display ledge behind the glass.
        self.angles.append((math.atan2(*t[::-1]), *d))
        b(1.08, -0.177, 0.203, 2.156, 0.318, 0.126, (88, 61, 51))
        for j in range(6):
            for i in range((1, 3, 2, 2, 3, 1)[j]):
                z = 0.327 + i * 0.206
                x = 0.241 + j * 0.31
                b(x, -0.207, z, 0.225, 0.146, 0.198, (184, 181, 165))
                b(
                    x,
                    -0.292,
                    z + 0.04,
                    0.219,
                    0.034,
                    0.088,
                    (65, 90, 120) if i == 0 else (150, 61, 47),
                )
        self.angles.pop()
        b(3.359, 4.375, 6.562, 0.74, 0.95, 1.316, john, "brick")
        b(3.359, 4.375, 7.831, 0.864, 1.064, 0.164, (98, 88, 79))

    def grocer(self):
        b = self.box
        # May 2024 survey shows a high L above the one-storey podium.
        # Recess the entrance behind the splayed canopy and restore the ATM
        # in the deep right reveal. The rear delivery elevation is inferred.
        shell = self.shop_solid(self.shape)
        putty = (173, 179, 177)
        brick = (135, 84, 63)
        fascia = (59, 65, 75)
        frame = (47, 52, 57)
        prism(self, shell, -1.171, 2.792, brick, "brick", roof=None)
        prism(self, self.shape, 2.784, 3.883, brick, "brick", roof=(103, 106, 104))
        under = self.shape.difference(shell)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(under)):
            if tri.area < 0.0001:
                continue
            self.poly(
                [
                    (*v, 2.787)
                    for v in sh.orient_polygons(tri, exterior_cw=True).exterior.coords[
                        :-1
                    ]
                ],
                (186, 182, 160),
                "paint",
            )
        upper = self.shape.intersection(
            sh.box(-9.739, 4.041, 10.41, 20.862)
        ).difference(sh.box(3.643, 3.7, 11, 8.474))
        prism(self, upper, 3.862, 6.764, putty, "paint", roof=SLATE)
        b(8.831, 15.391, 6.724, 2.564, 2.519, 1.783, ASH, "paint")
        for i in range(70):
            b(-9.65 + i * 0.191, 4.029, 3.891, 0.028, 0.043, 2.849, (149, 154, 153))
        b(-3.06, 4.005, 6.689, 13.456, 0.171, 0.138, SLATE)
        for x, w in ((-6.703, 1.259), (-2.792, 2.118), (1.194, 1.203)):
            self.angles.append((0, x, 4.032))
            self.light(0, 0.029, 4.286, w, 1.512, 1 if w < 2 else 2)
            b(0, -0.063, 5.939, w + 0.223, 0.177, 0.145, IVORY)
            self.angles.pop()
        for j in range(5):
            b(-4.965, 3.757, 4.013 + j * 0.093, 0.66, 0.419, 0.067, ASH)
        b(-4.965, 3.791, 3.893, 0.851, 0.348, 0.658, DARK)
        b(-4.96, 3.891, 4.305, 0.055, 0.059, 1.269, DARK)
        # Upper corridor facing Portsmouth Road with paired box windows.
        self.angles.append((-math.pi / 2, -9.739, 4.052))
        for i in range(77):
            b(-i * 0.216, -0.036, 3.894, 0.031, 0.078, 2.816, (163, 167, 163))
        b(-8.391, -0.081, 6.68, 16.841, 0.165, 0.138, SLATE)
        for x in (-3.281, -11.89):
            b(x, -0.328, 3.9, 2.419, 0.749, 2.578, IVORY, "paint")
            self.light(x, 0.721, 4.261, 2.26, 1.971, 3)
            b(x, -0.344, 6.478, 2.652, 0.902, 0.101, DARK)
        self.angles.pop()
        self.shopface(
            (-10.367, 3.9), (-1.193, 3.9), 7, sill=-0.158, lintel=2.781, sliding=True
        )
        self.shopface((-10.411, 15.433), (-10.411, 4.033), 7, sill=0.297, lintel=2.734)
        for x in (-10.184, -1.329):
            b(x, 3.852, -0.332, 0.308, 0.344, 3.166, frame)
        self.angles.append((-math.pi / 2, -1.198, 2.445))
        b(0, -0.129, -0.298, 1.326, 0.345, 2.34, (45, 89, 122), "paint")
        b(0, -0.341, 1.517, 1.456, 0.481, 0.369, (51, 116, 144), "paint")
        b(0, -0.301, 0.323, 0.945, 0.105, 1.017, frame)
        b(0, -0.383, 0.622, 0.595, 0.034, 0.589, (120, 135, 136), "glass")
        b(0, -0.422, 0.365, 0.498, 0.209, 0.081, ASH)
        self.angles.pop()
        b(4.163, -0.035, 0.699, 1.871, 0.181, 1.429, (73, 132, 158), "paint")
        b(4.163, -0.154, 0.843, 1.664, 0.064, 1.142, IVORY)
        for x in (1.912, 3.431):
            b(x, -0.118, -0.497, 0.061, 0.077, 0.937, DARK)
        b(2.671, -0.189, 0.344, 1.643, 0.066, 0.304, IVORY)
        logo(self, "JOHNS ROAD", 2.671, 0.228, 0.495, 1.481, 0.227, frame, None)
        for a, c in ((self.q[0], self.q[1]), (np.array([-10.421, 25.598]), self.q[0])):
            length = np.linalg.norm(c - a)
            self.angles.append((math.atan2(*(c - a)[::-1]), *(c + a) / 2))
            b(0, -0.132, 2.784, length + 0.221, 0.38, 1.129, fascia, "paint")
            b(0, -0.123, 3.908, length + 0.261, 0.472, 0.079, frame)
            b(0, -0.129, 2.729, length + 0.262, 0.446, 0.055, frame)
            for j in range(round(length / 0.245)):
                b(
                    -length / 2 + j * 0.245,
                    -0.319,
                    2.815,
                    0.018,
                    0.028,
                    1.076,
                    (68, 72, 85),
                )
            for z, label in ((3.555, "co"), (3.133, "op")):
                logo(self, label, -0.083, 0.357, z, 1.26, 0.668, (48, 157, 192), None)
            if length < 16:
                logo(
                    self,
                    "Welcome to Johns Road",
                    3.363,
                    0.354,
                    3.121,
                    5.324,
                    0.237,
                    WHITE,
                    None,
                )
            if length > 16:
                for x in (-8.126, -6.147, -4.147):
                    b(x, -0.055, 0.924, 1.441, 0.123, 1.472, IVORY)
            self.angles.pop()
        # Nested trolley corral, represented only in the photographed recess.
        for j in range(6):
            y = 2.121 + j * 0.193
            for x in (-3.984, -3.423):
                b(x, y, 0.019, 0.028, 0.681, 0.032, ASH)
                b(x, y - 0.317, -0.241, 0.061, 0.104, 0.284, DARK)
                b(x, y + 0.294, -0.212, 0.057, 0.086, 0.279, DARK)
                b(x, y - 0.307, 0.115, 0.025, 0.033, 0.477, ASH)
                b(x, y + 0.316, 0.058, 0.037, 0.054, 0.67, ASH)
                for r in range(4):
                    b(x, y, 0.305 + r * 0.091, 0.024, 0.682, 0.022, ASH)
            b(-3.703, y + 0.345, 0.691, 0.631, 0.081, 0.069, (82, 101, 109))

    @staticmethod
    def shop_solid(shape):
        return shape.difference(sh.box(-12, -1, -1.193, 3.9))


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
