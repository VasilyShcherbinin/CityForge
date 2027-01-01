"""Terminus Terrace and the turn onto Oxford Street, south to north."""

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

REGISTER = json.loads(Path("studies/city-pass/terminus.json").read_bytes())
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


class Terminus(Row):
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

    def round_head(self, x, d, z, r, wall, inside=None, thickness=0.174):
        arc = np.linspace(0, math.pi, 17)
        for a, b in pairwise(arc):
            if inside is not None:
                self.poly(
                    [
                        (x, -d, z),
                        (x + math.cos(a) * r, -d, z + math.sin(a) * r),
                        (x + math.cos(b) * r, -d, z + math.sin(b) * r),
                    ],
                    inside,
                    "glass",
                )
            self.poly(
                [
                    (x + math.cos(t) * v, -d, z + math.sin(t) * v)
                    for t, v in ((a, r), (a, r + thickness), (b, r + thickness), (b, r))
                ],
                wall,
                "paint",
            )

    def sash(self, x, d, z, w, h, pediment=False, cols=2):
        self.panel(x, d, z - 0.057, w + 0.161, h + 0.141, (82, 69, 58))
        self.light(x, z, w, h, d + 0.031, WHITE, cols)
        self.panel(x, d + 0.074, z + h * 0.391, w - 0.062, 0.047, WHITE)
        self.box(x, -d - 0.089, z - 0.108, w + 0.384, 0.226, 0.126, PALE, "stone")
        if pediment:
            self.pediment(x, d, z + h + 0.012, w + 0.532, 0.421)

    def pediment(self, x, d, z, w, h):
        for r, c, dy in (
            (0.5, WHITE, 0.187),
            (0.391, (160, 150, 132), 0.199),
            (0.355, FACING, 0.219),
        ):
            self.poly(
                [
                    (x - w * r, -d - dy, z),
                    (x + w * r, -d - dy, z),
                    (x, -d - dy, z + h * r * 2),
                ],
                c,
                "paint",
            )
        self.box(x, -d - 0.037, z - 0.023, w, 0.439, 0.118, PALE, "stone")
        self.box(x, -d - 0.039, z + 0.054, w + 0.147, 0.502, 0.083, WHITE, "stone")
        for s in (-1, 1):
            self.box(
                x + s * (w * 0.5 - 0.198),
                -d - 0.125,
                z - 0.26,
                0.114,
                0.222,
                0.247,
                PALE,
                "stone",
            )

    def rail(self, a, b, d, z, steps, bar=False):
        for dz in (0.17, 0.984):
            self.box((a + b) * 0.5, -d, z + dz, b - a, 0.052, 0.061, INK)
        for x in np.linspace(a, b, steps + 1):
            self.box(x, -d, z - 0.152, 0.071, 0.078, 1.216, CHAR)
        if bar:
            for x in np.arange(a + 0.193, b, 0.171):
                self.panel(x, d + 0.033, z + 0.187, 0.032, 0.808, INK)

    def mail(self):
        centre = self.n == "1717"
        brick = (147, 72, 61) if centre else (115, 57, 49)
        w = self.w
        if centre:
            prism(
                self,
                self.plan,
                -1.321,
                self.h,
                brick,
                "brick",
                axis=1,
                ridge=4.772,
                rise=0.438,
                roof=SLATE,
            )
        else:
            high = self.plan.intersection(sh.box(-1, -1, 23, 12.417))

            # The south roof is fully hipped at both ends (heritage fig. 14).
            for edge, u in ((0, 4.384), (w, w - 4.384)):
                hip = high.intersection(
                    sh.Polygon(
                        [
                            (edge + (0.2 if edge else -0.2), -0.2),
                            (u, 4.384),
                            (edge + (0.2 if edge else -0.2), 8.968),
                        ]
                    )
                )
                prism(
                    self,
                    hip,
                    -1.412,
                    self.h,
                    brick,
                    "brick",
                    axis=0,
                    ridge=u,
                    rise=0.391,
                    roof=SLATE,
                )
                high = high - hip
            prism(
                self,
                high,
                -1.411,
                self.h,
                brick,
                "brick",
                axis=1,
                ridge=4.384,
                rise=0.391,
                roof=SLATE,
            )
            prism(self, self.plan - high, -1.274, 7.136, brick, "brick")
            for x in (4.379, 8.632, 12.902, 17.329):
                self.box(x, 0.661, 10.651, 1.577, 1.621, 1.533, SLATE)
                self.light(x, 10.763, 1.279, 1.382, 0.187, WHITE)
                self.box(x, 0.666, 12.164, 1.732, 1.88, 0.141, (146, 145, 140))
        self.panel(w * 0.5, 0.024, 10.631, w, 1.391 if centre else 0.693, SLATE, "tile")
        self.panel(w * 0.5, 0.044, -0.783, w, 4.21, FACING, "stone")
        for j in range(9):
            self.panel(w * 0.5, 0.053, j * 0.378, w, 0.028, (157, 147, 134))
            for x in np.arange(0.113 + 0.512 * (j % 2), w, 1.023):
                self.panel(x, 0.054, j * 0.378, 0.019, 0.371, (157, 147, 134))
        self.box(w * 0.5, -0.075, -0.508, w, 0.167, 0.792, CHAR)
        for z, d, h, c in (
            (3.293, 0.229, 0.266, PALE),
            (3.513, 0.342, 0.138, WHITE),
            (7.601, 0.172, 0.182, WHITE),
            (10.378, 0.188, 0.234, PALE),
            (10.563, 0.337, 0.138, WHITE),
        ):
            self.box(w * 0.5, -d * 0.5 + 0.012, z, w, d + 0.043, h, c, "stone")
        if centre:
            w = 5.956
            self.box(w * 0.5, -0.028, 3.588, w, 0.091, 7.164, brick, "brick")
        for x in (0.249, w - 0.254) if centre else (0.233,):
            for j in range(14):
                self.box(
                    x,
                    -0.056,
                    3.64 + j * 0.478,
                    0.461 + 0.37 * (j % 2),
                    0.148,
                    0.458,
                    WHITE,
                    "stone",
                )
        xs = (w * 0.5,) if centre else tuple(np.linspace(2.463, 18.492, 5))
        for j, x in enumerate(xs):
            ww = 1.922 if centre else 1.566
            self.sash(x, 0.163, 4.218, ww, 2.324, centre)
            if not centre:
                self.box(x, -0.183, 6.607, ww + 0.512, 0.446, 0.226, WHITE, "stone")
                for s in (-1, 1):
                    self.box(
                        x + s * 0.878, -0.179, 6.332, 0.136, 0.304, 0.359, PALE, "stone"
                    )
            self.sash(x, 0.112, 8.122, ww - 0.072, 1.748)
        if centre:
            self.pediment(w * 0.5, 0.163, 10.812, w - 0.264, 3.559)
            self.round_head(w * 0.5, 0.411, 10.916, 1.347, WHITE, SLATE, 0.186)
            for t in np.linspace(0.174, math.pi - 0.174, 9):
                self.poly(
                    [
                        (
                            w * 0.5 + v * math.cos(t) + q,
                            -0.427,
                            10.916 + v * math.sin(t),
                        )
                        for q, v in (
                            (-0.037, 0.011),
                            (0.037, 0.011),
                            (0.037, 1.316),
                            (-0.037, 1.316),
                        )
                    ],
                    WHITE,
                    "paint",
                )
            self.panel(w * 0.5, 0.398, 10.893, 2.696, 0.088, PALE)
            self.box(w * 0.5, -0.664, 3.242, 5.649, 1.509, 0.418, FACING, "stone")
            self.box(w * 0.5, -0.737, 3.541, 5.758, 1.624, 0.127, WHITE, "stone")
            self.panel(w * 0.5, 0.171, -0.128, 2.133, 3.348, TEAK)
            self.light(w * 0.5, 0.365, 1.659, 2.54, 0.189, CHAR)
            self.box(w * 0.5, -0.717, -0.812, 5.502, 1.434, 1.115, SLATE, "stone")
            for s in (-1, 1):
                x = w * 0.5 + s * 2.179
                self.lathe(
                    x,
                    -1.097,
                    [
                        (0.284, 0.202),
                        (0.299, 0.473),
                        (0.226, 0.552),
                        (0.19, 2.913),
                        (0.302, 3.074),
                        (0.312, 3.299),
                    ],
                    WHITE,
                    12,
                )

            self.sash(8.079, 0.163, 4.218, 1.565, 2.324)
            self.sash(8.079, 0.112, 8.122, 1.445, 1.748)
            self.box(8.079, -0.183, 6.607, 2.087, 0.446, 0.226, WHITE, "stone")
            for s in (-1, 1):
                self.box(
                    8.079 + s * 0.873, -0.17, 6.332, 0.145, 0.308, 0.363, PALE, "stone"
                )
            self.light(8.079, 0.843, 1.412, 1.836, 0.117, INK, 1)
            self.box(8.079, -0.053, 2.729, 1.595, 0.219, 0.183, PALE, "stone")
            self.rail(5.273, 10.088, 1.289, -0.041, 3)
            self.box(8.227, 0.731, 10.661, 1.619, 1.84, 1.663, SLATE)
            self.light(8.227, 10.827, 1.337, 1.377, 0.229, WHITE)
            self.box(8.227, 0.732, 12.259, 1.824, 2.154, 0.116, PALE)
            self.box(5.931, -0.112, -0.219, 0.089, 0.144, 11.122, INK)
            for j, ch in enumerate("HOUSE"):
                logo(
                    self, ch, 7.053 + 0.603 * j, 0.147, 7.221, 0.677, 0.576, WHITE, None
                )
            for q in np.linspace(-2.594, 2.594, 13):
                self.box(w * 0.5 + q, -0.12, 10.743, 0.157, 0.303, 0.162, PALE, "stone")
        else:
            self.panel(2.671, 0.135, -0.107, 1.539, 3.083, BROWN)
            self.panel(2.671, 0.158, 0.038, 1.21, 2.75, (75, 46, 41))
            self.light(10.469, 0.783, 5.461, 2.086, 0.126, INK, 4)
            for x in (6.39, 14.644, 18.496):
                self.sash(x, 0.132, 0.883, 1.161, 1.816)
                self.box(x, -0.178, 2.774, 1.464, 0.263, 0.179, PALE)
            self.rail(3.81, w - 0.115, 1.307, -0.023, 9)
            self.box(3.926, -0.11, -0.198, 0.106, 0.128, 10.751, INK)
            for j, ch in enumerate("ROYAL MAIL"):
                if ch != " ":
                    logo(
                        self,
                        ch,
                        7.739 + 1.064 * j,
                        0.152,
                        7.224,
                        0.769,
                        0.626,
                        WHITE,
                        None,
                    )
            wid = self.face(7)
            self.box(wid * 0.5, -0.042, -0.456, wid, 0.116, 3.918, FACING, "stone")
            self.panel(wid - 4.951, 0.073, 3.103, 9.942, 8.18, FACING, "stone")
            self.box(wid - 4.921, -0.042, 11.237, 9.914, 0.392, 0.223, WHITE, "stone")
            self.rail(0.124, wid - 0.174, 1.044, -0.071, 7)
            for z in (3.334, 7.613):
                self.box(wid - 4.938, -0.046, z, 9.902, 0.277, 0.171, WHITE, "stone")
            for x in (6.395, 10.879):
                self.light(x, 0.892, 1.449, 1.934, 0.154, INK, 1)
                self.box(x, -0.116, 6.46, 1.81, 0.325, 0.183, WHITE, "stone")
                self.sash(x, 0.138, 4.288, 1.258, 2.076)
                self.sash(x, 0.102, 8.174, 1.304, 1.684)
            self.angles.pop()
            for edge in (2, 4):
                width = self.face(edge)
                for z in (4.273, 7.973):
                    for x in (width * 0.239, width * 0.738):
                        self.sash(
                            x, 0.157, z, 1.447, 2.281 if z < 6 else 1.733, False, 3
                        )
                self.angles.pop()
            width = self.face(0)
            self.box(width * 0.5, -0.144, 0.016, width, 0.319, 3.137, FACING, "stone")
            self.angles.pop()

    def casino(self):
        stone = (228, 221, 198)
        shadow = (170, 162, 145)
        top = 15.478
        # The station is four interlocking roof masses and a portico.
        p = self.plan
        left = p.intersection(sh.box(-2, -2, 19.454, 19))
        rear = (p - left).intersection(sh.box(18, 12.957, 38.438, 19))
        tower = p.intersection(sh.box(19.454, 2.492, 38.438, 12.957))
        south = p.intersection(sh.box(38.438, -1, 44, 16))
        prism(self, left, -1.42, 5.875, stone, "stone", roof=SLATE)
        prism(
            self,
            left.intersection(sh.box(0, 1.566, 20, 17)),
            5.843,
            8.321,
            SLATE,
            roof=SLATE,
        )
        self.poly(
            [
                (0, 0.32, 5.872),
                (19.454, 0.32, 5.872),
                (19.454, 1.563, 8.331),
                (0, 1.563, 8.331),
            ],
            SLATE,
            "tile",
        )
        prism(self, rear, -1.379, 8.207, stone, "stone")
        self.box(32.344, 14.367, 8.187, 9.63, 2.655, 1.852, (88, 92, 89))
        prism(self, tower, -1.438, top, stone, "stone", axis=1, ridge=7.763, rise=0.407)
        prism(self, south, -1.371, 5.789, stone, "stone")
        self.box(28.956, 1.269, 5.358, 19.041, 2.699, 0.749, stone, "stone")
        # Cut genuine reveals under five arches. Back wall stays closed.
        span = (38.438 - 19.454) / 5
        r = 1.333
        for j in range(5):
            x = 19.454 + (j + 0.5) * span
            for side in (-1, 1):
                self.box(
                    x + side * (span * 0.25 + r * 0.5),
                    1.141,
                    -1.211,
                    span * 0.5 - r,
                    2.322,
                    6.623,
                    stone,
                    "stone",
                )
            for a, b in pairwise(np.linspace(0, math.pi, 18)):
                ax, bx = x + r * math.cos(a), x + r * math.cos(b)
                az, bz = 3.692 + r * math.sin(a), 3.692 + r * math.sin(b)
                self.poly(
                    [
                        (ax, -0.038, az),
                        (ax, -0.038, 5.398),
                        (bx, -0.038, 5.398),
                        (bx, -0.038, bz),
                    ],
                    stone,
                    "stone",
                )
                self.poly(
                    [
                        (ax, -0.038, az),
                        (bx, -0.038, bz),
                        (bx, 2.531, bz),
                        (ax, 2.531, az),
                    ],
                    shadow,
                    "stone",
                )
            self.round_head(x, 0.07, 3.692, r, WHITE, None, 0.161)
            self.panel(x, -2.454, -0.141, 1.479, 3.347, CHAR)
            self.light(x, 0.131, 1.363, 2.847, -2.427, WHITE, 3)
            self.round_head(x, -2.424, 3.147, 0.727, WHITE, NIGHT, 0.11)
            self.sash(x, -2.372, 6.853, 1.242, 2.142, True, 3)
            self.sash(x, -2.397, 10.861, 1.179, 1.331, False, 3)
            self.box(x, 1.288, 4.219, 0.029, 0.027, 1.209, CHAR)
            self.lathe(
                x,
                1.288,
                [(0.074, 3.843), (0.242, 3.939), (0.201, 4.152), (0.068, 4.229)],
                INK,
                9,
            )
        for j in range(6):
            x = 19.454 + j * span
            self.box(x, 1.076, -0.171, 1.272, 2.442, 0.482, PALE, "stone")
            self.box(x, 1.052, 3.412, 1.283, 2.368, 0.198, WHITE, "stone")
            self.box(x, 0.241, 6.116, 1.021, 0.542, 0.769, stone, "stone")
            self.box(x, 0.239, 6.824, 1.093, 0.608, 0.119, WHITE, "stone")
        self.box(28.95, 0.273, 6.763, 19.109, 0.256, 0.108, WHITE, "stone")
        for x in np.arange(19.647, 38.335, 0.271):
            if abs(x - 28.938) > 3.13:
                self.box(x, 0.271, 6.062, 0.102, 0.123, 0.739, FACING, "stone")
        self.box(28.942, 0.134, 6.013, 5.808, 0.586, 0.98, stone, "stone")
        for r, d, c in (
            (1.068, 0.33, WHITE),
            (0.923, 0.352, SLATE),
            (0.795, 0.377, FACING),
        ):
            for a, b in pairwise(np.linspace(0, math.tau, 31)):
                self.poly(
                    [
                        (28.943, -d, 6.983),
                        (28.943 + r * math.cos(a), -d, 6.983 + r * math.sin(a)),
                        (28.943 + r * math.cos(b), -d, 6.983 + r * math.sin(b)),
                    ],
                    c,
                    "paint",
                )
        for a in np.arange(12) * math.tau / 12:
            self.box(
                28.943 + 0.664 * math.cos(a),
                -0.396,
                6.944 + 0.664 * math.sin(a),
                0.061,
                0.053,
                0.082,
                CHAR,
            )
        self.poly(
            [(28.903, -0.427, 6.948), (28.979, -0.427, 6.981), (28.427, -0.427, 7.338)],
            INK,
            "paint",
        )
        self.box(28.951, -0.429, 6.918, 0.068, 0.038, 0.628, INK)
        self.box(28.947, -0.137, 5.774, 5.86, 0.232, 0.408, stone, "stone")
        logo(self, "GENTING CASINO", 29.336, 0.366, 5.981, 4.781, 0.483, CHAR, None)
        self.box(26.458, -0.273, 5.718, 0.491, 0.242, 0.514, (166, 33, 43))
        self.box(9.622, -0.073, 0.427, 19.264, 0.183, 0.136, PALE, "stone")
        for z in (5.473, 5.731):
            self.box(20.719, -0.067, z, 41.497, 0.172, 0.138, PALE, "stone")
        for d, h, c in (
            (2.321, 12.578, FACING),
            (2.215, 12.916, PALE),
            (2.058, 13.174, WHITE),
        ):
            self.box(28.937, d, h, 19.611, 0.662, 0.226, c, "stone")
        for x in np.arange(19.462, 38.427, 0.316):
            self.box(x, 2.126, 12.65, 0.144, 0.421, 0.278, WHITE, "stone")
        for x in (20.229, 37.581):
            self.box(x, 7.541, 14.437, 0.733, 2.082, 1.764, stone, "stone")
            self.box(x, 7.541, 16.133, 0.891, 2.183, 0.179, PALE, "stone")
            for y in (6.941, 7.601, 8.245):
                self.lathe(x, y, [(0.127, 16.278), (0.129, 16.832)], BROWN, 8)
        for j in range(6):
            x = 1.756 + 3.084 * j
            self.round_head(x, 0.042, 3.738, 1.183, WHITE, None, 0.175)
            self.round_head(x, 0.092, 3.419, 0.679, WHITE, NIGHT, 0.141)
            self.light(x, 1.394, 1.369, 2.073, 0.097, WHITE, 5)
            for z in np.arange(1.763, 3.39, 0.326):
                self.panel(x, 0.141, z, 1.253, 0.033, PALE)
            if j == 5:
                self.panel(x, 0.151, -0.246, 1.745, 2.893, NIGHT)
                self.light(x, 0.127, 1.617, 2.394, 0.16, CHAR)
            self.box(x, 1.118, 5.913, 1.451, 1.343, 1.913, FACING)
            self.light(x, 6.051, 1.043, 1.673, -0.419, PALE)
            self.box(x, 1.126, 7.848, 1.611, 1.486, 0.137, WHITE)
        self.sash(39.964, 0.058, 1.394, 1.141, 1.981, False, 4)
        self.face(0)
        for x in np.linspace(2.371, 13.591, 5):
            self.sash(x, 0.061, 1.384, 1.218, 2.064, False, 4)
        self.angles.pop()
        for j in range(11):
            z = 0.678 + 0.388 * j
            for x in np.arange(0.29, 19.317, 3.084):
                self.panel(x, 0.073, z, 0.681, 0.022, shadow)
            for n in range(6):
                self.panel(19.454 + n * span, 0.134, z, 1.091, 0.024, shadow)
        # Short side fence, entrance standards and top lintel.
        self.rail(0.165, 14.663, 4.114, 0.003, 7, True)
        for x in (15.318, 19.398):
            self.box(x, -4.317, -0.936, 0.222, 0.222, 4.747, CHAR)
            self.lathe(
                x, -4.317, [(0.067, 3.761), (0.179, 3.863), (0.041, 4.09)], INK, 10
            )
            self.lathe(x, -3.416, [(0.193, 0.017), (0.326, 0.793)], WHITE, 10)
            self.lathe(
                x,
                -3.416,
                [(0.068, 0.789), (0.457, 1.264), (0.094, 2.136)],
                (55, 80, 46),
                10,
            )
        self.box(17.358, -4.306, 3.308, 4.318, 0.107, 0.332, INK)
        logo(self, "GENTING CASINO", 17.358, 4.391, 3.483, 3.783, 0.231, WHITE, None)

    def vita(self):
        warm = (208, 196, 168)
        black = (46, 47, 49)
        blue = (77, 87, 92)
        # The Link is shorter than the main shaft and covered by the core.
        t = sh.box(0.013, 0.012, 25.398, 13.723)
        c = sh.box(7.875, 12.9, 19.254, 18.727)
        wing = sh.box(6.552, 17.893, 20.594, 39.109)
        for plan, h in ((t, 36.291), (c, 35.941), (wing, 24.617)):
            prism(self, plan, -1.109, h, black, roof=SLATE)
        self.box(13.563, 12.263, 36.128, 11.379, 12.806, 3.885, SLATE)

        def skin(x, y, a, width, bays, levels):
            self.angles.append((a, x, y))
            step = width / bays
            for j in range(levels):
                z = 6.782 + 2.943 * j
                self.box(
                    width * 0.5,
                    -0.057,
                    z - 0.935,
                    width + 0.342,
                    0.354,
                    0.916,
                    warm,
                    "stone",
                )
                self.panel(width * 0.5, 0.041, z, width, 1.922, black)
                for i in range(bays):
                    xx = (i + 0.5) * step
                    self.panel(
                        xx,
                        0.079,
                        z + 0.132,
                        step - 0.226,
                        1.639,
                        (77 + (j % 2) * 3, 86, 91)
                        if (2 * i + j) % 5
                        else (106, 111, 108),
                        "glass",
                    )
                    self.panel(xx + 0.076, 0.109, z + 0.134, 0.051, 1.637, black)
            self.box(
                width * 0.5,
                -0.061,
                5.858 + 2.943 * levels,
                width + 0.217,
                0.335,
                0.882,
                warm,
                "stone",
            )
            self.panel(width * 0.5, 0.086, 3.431, width, 2.242, (53, 56, 61))
            for i in range(bays):
                xx = (i + 0.5) * step
                self.panel(xx, 0.131, 0.121, step - 0.115, 3.132, blue, "glass")
                self.panel(xx, 0.173, 0.127, 0.069, 3.118, INK)
                self.panel(xx - step * 0.5, 0.147, 0.023, 0.094, 5.712, CHAR)
                if i % 2:
                    self.panel(xx, 0.163, 0.814, step - 0.213, 0.081, PALE)
            self.angles.pop()

        for x, y, a, w, b in (
            (0.013, 0.012, 0, 25.385, 13),
            (25.398, 0.012, math.pi * 0.5, 13.711, 7),
            (0.013, 13.723, -math.pi * 0.5, 13.711, 7),
            (7.875, 13.723, math.pi, 7.862, 4),
            (25.398, 13.723, math.pi, 6.144, 3),
        ):
            skin(x, y, a, w, b, 10)
        for x, y, a, w, b in (
            (6.552, 39.109, -math.pi * 0.5, 21.216, 11),
            (20.594, 17.893, math.pi * 0.5, 21.216, 11),
            (20.594, 39.109, math.pi, 14.042, 7),
        ):
            skin(x, y, a, w, b, 6)
        for j in range(11):
            self.box(13.553, 18.768, 2.923 + j * 2.918, 10.991, 0.397, 0.483, warm)
        self.box(1.041, -0.282, -0.177, 1.62, 0.61, 5.927, CHAR)
        self.box(1.041, -0.604, 2.474, 0.875, 0.206, 0.941, (168, 29, 66))
        logo(self, "VITA", 1.041, 0.717, 3.067, 0.639, 0.226, WHITE, None)
        self.box(12.652, -0.938, 3.127, 4.811, 1.832, 0.239, SLATE)
        self.light(12.656, 0.04, 3.86, 3.072, 0.197, INK, 4)
        for x in (6.123, 19.329):
            self.box(x, -0.786, -0.393, 6.677, 0.971, 0.869, SLATE)
            for i in range(11):
                self.lathe(
                    x + (i - 5) * 0.587,
                    -0.756,
                    [(0.227, 0.414), (0.368, 0.813), (0.065, 1.187 + i % 3 * 0.153)],
                    (69, 87 + i, 48),
                    6,
                )

    def commerce(self):
        west = self.plan.intersection(sh.box(-1, -1, 44, 13.153))
        office = west.intersection(sh.box(-1, -1, 11.877, 14))
        prism(self, office, -0.924, 7.072, (147, 145, 139))
        for part, ridge in ((west - office, 6.632), (self.plan - west, 19.748)):
            prism(
                self,
                part,
                -1.196,
                7.062,
                SLATE,
                axis=1,
                ridge=ridge,
                rise=0.419,
                roof=(193, 193, 184),
            )
            for x in np.arange(13.147, 41.596, 3.214):
                for s in (-1, 1):
                    self.poly(
                        [
                            (a, ridge + d, 7.112 - abs(d) * 0.419)
                            for a, d in (
                                (x - 0.367, 1.264 * s),
                                (x + 0.367, 1.264 * s),
                                (x + 0.367, 4.061 * s),
                                (x - 0.367, 4.061 * s),
                            )
                        ][::s],
                        (175, 190, 188),
                        "glass",
                    )
        for i, n in ((1, 5),):
            w = self.face(i)
            a = 0.13
            step = (w - a) / n
            self.box((w + a) * 0.5, -0.063, 3.994, w - a, 0.19, 1.512, SLATE)
            for j in range(n):
                xx = a + (j + 0.5) * step
                self.panel(xx - 1.15, 0.214, -0.371, 2.934, 4.372, CHAR)
                col = (144, 60, 45) if (j + i) % 2 else (154, 123, 71)
                for z in np.arange(0.053, 3.924, 0.146):
                    self.panel(xx - 1.15, 0.237, z, 2.701, 0.128, col)
                self.light(xx + 1.404, 0.072, 1.824, 3.524, 0.203, INK, 2)
                self.box(xx + step * 0.47, -0.114, -0.612, 0.144, 0.236, 6.181, INK)
                self.box(xx, -0.178, 5.459, step, 0.336, 0.152, CHAR)
            self.angles.pop()
        for x in np.arange(12.017, 42.793, 0.313):
            self.panel(x, 0.057, 0.428, 0.163, 3.546, (107, 111, 108))
        self.box(27.391, -0.087, 4.036, 31.162, 0.194, 1.251, (73, 79, 80))
        for x in np.linspace(12.172, 42.811, 6):
            self.box(x, -0.126, -0.188, 0.131, 0.278, 5.571, CHAR)
        for i in (0, 4):
            w = self.face(i)
            for x in np.arange(0.26, w - 0.098, 0.352):
                self.panel(x, 0.064, 0.553, 0.17, 3.818, (102, 106, 108))
            self.box(w * 0.5, -0.147, 0.269, w, 0.288, 0.448, (113, 101, 85), "brick")
            self.angles.pop()
        for j in range(2):
            for x in (1.852, 5.916, 9.972):
                self.light(x, 0.841 + j * 3.214, 3.407, 2.114, 0.109, INK, 4)
        self.box(5.931, -0.108, 3.212, 11.941, 0.368, 0.316, INK)
        self.box(5.931, -0.181, 6.926, 11.982, 0.451, 0.193, NIGHT)

    def oxford(self):
        red = (145, 71, 47)
        high = self.plan.intersection(sh.box(-1, -1, 11, 8.221))
        side = (self.plan - high).intersection(sh.box(-1, 8.162, 3.899, 14.019))
        low = (self.plan - high - side).intersection(sh.box(3.721, 19.62, 11, 23))
        prism(self, high, -1.212, self.h, red, "brick", axis=1, ridge=3.782, rise=0.393)
        prism(self, side, -1.221, 12.509, red, "brick")
        prism(self, low, -1.148, 3.889, (104, 76, 61), "brick")
        prism(self, self.plan - high - side - low, -1.104, 7.962, red, "brick")
        sandstone = (181, 137, 98)
        for i in (3, 5):
            self.face(i)
            for x in (2.433, 7.285) if i == 3 else (2.433, 6.106):
                w = 4.09 if i == 3 else 3.189
                self.light(x, 0.181, w, 3.052, 0.125, INK, 5)
                for j in range(5):
                    self.panel(x + (j - 2) * w / 5, 0.192, 0.121, 0.063, 3.096, INK)
                self.panel(x, 0.215, 3.122, w, 0.416, INK)

                self.round_head(x, 0.135, 3.109, w * 0.439, (137, 68, 43), CHAR, 0.141)
                logo(self, "XOXO", x, 0.237, 3.488, 0.968, 0.273, WHITE, None)
            n = 3 if i == 3 else 2
            for z in (5.249, 8.297):
                for u in range(n):
                    x = (u + 0.5) * (9.813 if i == 3 else 8.163) / n
                    self.sash(x, 0.143, z, 1.426, 2.029, False, 3)
                    self.box(
                        x, -0.163, z + 2.022, 2.214, 0.347, 0.192, sandstone, "stone"
                    )
                    self.box(
                        x, -0.164, z - 0.189, 1.965, 0.341, 0.168, sandstone, "stone"
                    )
                for j in range(n + 1):
                    x = (9.713 if i == 3 else 8.001) * j / n + 0.087
                    self.box(
                        x, -0.05, z - 0.416, 0.274, 0.222, 2.823, sandstone, "stone"
                    )
            for z in (4.667, 7.801, 10.824):
                width = 9.947 if i == 3 else 8.177
                self.box(
                    width * 0.5, -0.118, z, width, 0.337, 0.228, sandstone, "stone"
                )
            if i == 5:
                for x in (9.787, 12.692, 15.477, 18.171):
                    for z in (0.814, 4.468):
                        self.sash(x, 0.132, z, 1.312, 1.965)
                self.panel(20.842, 0.071, -0.256, 1.264, 2.634, CHAR)
            self.angles.pop()
        width = self.face(4)
        self.box(width * 0.5, -0.183, -0.832, 1.971, 0.628, 5.388, (75, 65, 54))
        self.light(width * 0.5, 0.082, 1.484, 2.913, 0.527, INK, 1)
        self.panel(width * 0.5, 0.546, 3.0, 1.482, 1.193, CHAR)
        logo(self, "XOXO", width * 0.5, 0.572, 3.56, 1.228, 0.277, PALE, None)
        self.box(width * 0.5, -0.523, 4.375, 2.136, 1.631, 0.244, PALE, "stone")
        for s in (-1, 1):
            x = width * 0.5 + s * 0.857
            self.box(x, -0.746, 3.925, 0.244, 0.863, 0.549, SLATE)
            self.lathe(
                x, -1.037, [(0.061, 3.501), (0.152, 3.866), (0.166, 4.333)], INK, 8
            )
            logo(self, "31", x, 0.567, 2.139, 0.162, 0.151, BROWN, None)
        self.angles.pop()
        for x in (1.619, 5.733):
            self.lathe(
                x,
                -1.948,
                [(0.474, -0.388), (0.428, 0.091), (0.041, 0.139), (0.037, 3.107)],
                CHAR,
                8,
            )
            self.lathe(
                x, -1.948, [(0.124, 1.164), (0.358, 2.604), (0.116, 3.798)], BROWN, 9
            )
            self.box(x, -1.322, 0.723, 1.303, 0.659, 0.084, SLATE)
            for seat in (-1, 1):
                self.box(
                    x + 0.963 * seat,
                    -1.371,
                    0.364,
                    0.574,
                    0.613,
                    0.085,
                    (164, 152, 127),
                )
                for y in (-1.61, -1.124):
                    self.box(x + 1.127 * seat, y, -0.231, 0.046, 0.049, 1.134, SLATE)
                for z in (0.614, 0.737, 0.859):
                    self.box(x + 1.127 * seat, -1.367, z, 0.032, 0.556, 0.088, PALE)
            for a in (-0.523, 0.523):
                self.box(x + a, -1.307, -0.429, 0.054, 0.056, 1.203, INK)

    def tavern(self):
        blue = (56, 69, 77)
        red = (152, 79, 56)
        north = self.plan.intersection(sh.box(12.227, -1, 22, 17))
        mid = self.plan.intersection(sh.box(6.251, -1, 12.227, 8.81))
        south = self.plan.intersection(sh.box(-1, -1, 6.251, 7.951))
        prism(self, north, -1.049, 9.369, red, "brick", roof=SLATE)
        prism(
            self,
            north.intersection(sh.box(11.983, 2.739, 22, 16)),
            9.329,
            self.h,
            SLATE,
            axis=0,
            ridge=16.115,
            rise=0.336,
        )
        prism(self, mid, -1.143, 10.151, red, "brick", axis=1, ridge=4.335, rise=0.221)
        prism(self, south, -1.053, 7.354, blue, axis=1, ridge=4.367, rise=0.253)
        prism(self, self.plan - south - north - mid, -1.183, 3.732, STOCK, "brick")
        for x, y, h in (
            (8.183, 6.327, 11.631),
            (12.995, 12.473, 12.269),
            (18.632, 6.376, 11.732),
        ):
            self.box(x, y, 8.131, 0.694, 1.103, h - 8.131, red, "brick")
            for v in (-0.315, 0, 0.315):
                self.lathe(x, y + v, [(0.126, h - 0.045), (0.146, h + 0.494)], BROWN, 8)
        for i in (6, 7, 8, 9):
            w = self.face(i)
            self.panel(w * 0.5, 0.032, -0.373, w, 3.405, blue)
            self.box(w * 0.5, -0.086, 2.913, w + 0.045, 0.217, 0.385, blue)
            self.box(w * 0.5, -0.122, 3.254, w + 0.061, 0.273, 0.156, INK)
            self.box(
                (w + 6.251) * 0.5 if i == 6 else w * 0.5,
                -0.052,
                9.008,
                w - 6.199 if i == 6 else w + 0.113,
                0.199,
                0.369,
                PALE,
            )
            if i in (7, 8):
                self.light(w * 0.5, 0.126, w - 0.051, 2.606, 0.092, INK, 1)
                self.panel(w * 0.5, 0.148, 0.111, w - 0.049, 0.893, blue)
                if i == 8:
                    self.sash(0.644, 0.113, 3.852, 1.262, 2.066, True)
                    self.sash(0.611, 0.098, 7.099, 1.089, 1.37)
            else:
                if i == 6:
                    self.panel(3.167, 0.024, -0.446, 6.191, 6.118, blue)
                    self.box(3.089, -0.068, 6.203, 6.24, 0.182, 0.289, PALE)
                    for x in (1.366, 4.917):
                        self.sash(x, 0.137, 4.106, 1.034, 1.631)
                        self.light(x, 0.769, 1.327, 1.461, 0.106, WHITE, 3)
                        self.round_head(x, 0.125, 2.219, 0.664, WHITE, NIGHT, 0.19)
                    self.panel(3.104, 0.104, 0.053, 1.281, 2.429, CHAR)
                    self.round_head(3.104, 0.127, 2.449, 0.658, INK, CHAR, 0.133)

                    self.panel(10.569, 0.089, -0.196, 1.319, 2.796, INK)
                for x in (7.861, 10.883) if i == 6 else (2.291, 5.617, 9.348, 12.361):
                    self.sash(x, 0.124, 3.743, 1.179, 2.056, True)
                    self.sash(x, 0.112, 7.198, 1.054, 1.312)
                    self.box(x, -0.274, 3.544, 1.639, 0.661, 0.159, SLATE)
                    self.rail(x - 0.817, x + 0.817, 0.574, 3.663, 2, True)
                start, count = (12.473, 5) if i == 6 else (0.077, 3)
                for j in range(count):
                    x = start + j * 1.387 + 0.683
                    self.panel(x, 0.087, 0.518, 1.376, 2.179, WHITE)
                    self.panel(x, 0.124, 0.631, 1.165, 1.321, NIGHT, "glass")
                    self.round_head(x, 0.169, 1.624, 0.554, WHITE, NIGHT, 0.053)
                    self.light(x, 2.24, 1.236, 0.512, 0.129, WHITE, 3)
                    self.panel(x, 0.198, 0.622, 0.037, 1.384, WHITE)
                if i == 6:
                    self.sign(15.927, 4.761, 3.609, 1.219, blue, "TABERNA 13")
                    self.box(12.074, -0.574, 5.972, 0.073, 1.257, 0.079, INK)
                    self.box(12.074, -0.788, 4.651, 0.137, 0.783, 1.249, blue)
                    self.angles.append((math.pi * 0.5, 12.153, -1.174))
                    logo(
                        self,
                        "T",
                        0.387,
                        0.035,
                        5.411,
                        0.594,
                        0.486,
                        (221, 176, 106),
                        None,
                    )
                    logo(
                        self,
                        "TABERNA 13",
                        0.387,
                        0.037,
                        4.864,
                        0.847,
                        0.188,
                        WHITE,
                        None,
                    )
                    self.angles.pop()
                    self.box(16.144, -0.096, 3.411, 1.98, 0.211, 0.197, WHITE)
                    logo(
                        self,
                        "TERMINUS TERRACE",
                        16.144,
                        0.231,
                        3.518,
                        1.764,
                        0.126,
                        INK,
                        None,
                    )
                else:
                    self.box(7.143, -0.31, -0.381, 2.422, 0.823, 3.325, blue)
                    self.light(7.143, 0.631, 2.208, 1.83, 0.747, PALE, 4)
            self.angles.pop()
        for x in (9.134, 18.651):
            self.bollard(x, 1.775)


def build(m, key):
    s = Terminus(rows()[key], REGISTER[key])
    if s.n in ("1644", "1717"):
        s.mail()
    elif s.n == "1750":
        s.casino()
    elif s.n == "1863":
        s.oxford()
    elif s.n == "2106":
        s.tavern()
    elif s.n == "2333":
        s.vita()
    elif s.n == "2458":
        s.commerce()
    for role, parts in s.parts.items():
        m.parts[role].extend(parts)
