"""Millbrook Road East. Office conversions, workshops and paired houses.

Retain EA-derived wings in the local frontage frame. Street photography
informs visible elevations only. House numbers in the ledger are locators.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    COLOURS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
)
from city_college import frame
from city_northbrook import Northbrook
from city_northumberland import Northumberland
from precinct_north import logo
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/millbrook.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Millbrook(Northumberland):
    def __init__(self, row, spec):
        self.number = n = spec["unit"]
        self.kind = spec["type"]
        self.origin, self.u, self.v, self.q = frame(row, "Millbrook")
        Site.__init__(
            self, *self.origin, row["ground"], math.atan2(self.u[1], self.u[0])
        )
        self.shape = sh.Polygon(self.q)
        self.wall, self.panel, self.door = [COLOURS[c] for c in spec["finish"]]
        self.role = (
            "brick"
            if spec["finish"][0] not in ("white", "cream", "pale", "grey")
            else "paint"
        )
        self.frame = FRAME
        self.tile = TILES if spec["tiles"] == "red" else SLATE
        self.hand = 1 if spec["door"] == "right" else -1
        self.depth = self.shape.bounds[3]
        edge = self.q[self.q[:, 1] < 0.24, 0]
        self.x = (edge.max() + edge.min()) / 2
        self.w = np.ptp(edge)
        self.base = max(0.061, self.surface(self.x, -0.426) + 0.155)
        Northbrook.profile(self, row)
        if n in (
            "66",
            "68",
            "70",
            "72",
            "74",
            "76",
            "78",
            "26",
            "28",
            "30",
            "32",
            "34",
            "36",
            "40",
        ):
            self.cut = min(y for y in self.q[:, 1] if y > 8.35)
            if n == "68":
                self.cut = 9.524
            self.peak = self.cut / 2
            self.pitch = 0.413
            self.high = 8.612 if n == "40" else 7.831 if n in ("76", "78") else 7.681
            self.tail = []
            if self.depth > self.cut + 0.01:
                stop = min(self.depth, self.cut + 5.05)
                self.tail = [(self.cut, stop, 5.92)]
                if self.depth > stop + 0.01:
                    self.tail.append((stop, self.depth, 2.967))
        elif n in ("50", "52", "54", "56", "58", "60", "62", "64"):
            self.high, self.peak, self.pitch = 7.565, 4.438, 0.521
            self.cut, self.tail = self.depth, []
        elif n in ("3", "5", "7", "9"):
            self.high, self.peak, self.pitch = 9.042, 4.739, 0.661
        elif n == "Edith":
            self.high, self.peak, self.pitch = 8.107, 4.767, 0.463
        elif n in (
            "Rise",
            "Garage",
            "1",
            "12",
            "16",
            "18-20",
            "11",
            "Block",
            "48",
            "Anglo",
            "Portman",
            "57-59",
        ):
            self.high, self.peak, self.pitch = {
                "Rise": (19.404, 0, 0),
                # Stable rear roof interval. Tall canopy and near-zero
                # roadside returns give no reliable slope at this scale.
                "Garage": (3.075, 0, 0),
                "1": (11.43, 10.34, 0.301),
                "12": (9.139, 8.49, 0.216),
                "16": (11.82, 0, 0),
                "18-20": (8.837, 0, 0),
                "11": (9.115, 0, 0),
                "Block": (10.546, 7.842, 0.369),
                "48": (7.947, 0, 0.481),
                "Anglo": (12.094, 4.435, 0.746),
                "Portman": (8.879, 6.29, 0.226),
                "57-59": (6.916, 0, 0),
            }[n]
        self.eave = self.high - self.pitch * self.peak

    def region(self, bounds, top, axis=1, peak=None, pitch=0):
        prism(
            self,
            self.shape.intersection(sh.box(*bounds)),
            -1.26,
            top,
            self.wall,
            self.role,
            axis,
            peak,
            pitch,
            self.tile,
        )

    def volumes(self):
        n = self.number
        if n == "Rise":
            self.region((-40, -2, -12.44, 40), 14.773, 0, -22.64, 0.359)
            self.region((-12.44, -2, -5.31, 40), 19.434)
            self.region((-5.31, 20.698, 40, 41), 18.516, 1, 30.69, 0.274)
            self.region((-5.31, -2, 40, 20.698), 10.486, 0, 20.931, 0.339)
        elif n == "57-59":
            for a, b, h in (
                (-1, 7.31, 6.916),
                (7.31, 13.366, 5.674),
                (13.366, 19.65, 5.622),
                (19.65, 33.391, 6.376),
            ):
                self.region(
                    (-19, a, 19, b),
                    h,
                    1,
                    (a + b) / 2,
                    0.667 if a in (7.31, 13.366) else 0.094,
                )
        elif n == "16":
            self.region((-17, -1, 3.194, 12.64), 11.812, 1, 7.1, 0.736)
            self.region((-17, 12.64, 3.194, 37), 9.266, 0, -8.11, 0.389)
            self.region((3.194, -1, 17, 37), 11.638, 0, 10.22, 0.701)
        elif n == "Anglo":
            self.region((-17, -1, 17, 9.378), self.high, 1, self.peak, self.pitch)
            self.region((-17, 9.378, 17, 28), 10.026)

        elif n == "18-20":
            self.region((-17, -2, -2.17, 31), 8.837, 0, -2.231, 0.384)
            self.region((-2.17, -2, 16, 31), 6.812, 1, 14.69, 0.216)
        else:
            self.region(
                (-23, -2, 23, 38),
                self.high,
                0 if n == "48" else 1,
                self.peak if self.pitch else None,
                self.pitch,
            )

    def pane(self, x, z, w, h, y=0):
        # One sheet against a deep frame per unit of the curtain walls.
        self.box(x, y - 0.071, z, w, 0.141, h, DARK)
        self.box(
            x, y - 0.158, z + 0.069, w - 0.15, 0.06, h - 0.132, (67, 89, 106), "glass"
        )
        self.box(x, y - 0.213, z + h * 0.727, w, 0.05, 0.054, DARK)

    def rise(self):
        for a, b in pairwise(self.q):
            x, y = (a + b) / 2
            w = np.linalg.norm(b - a)
            if w < 3.01:
                continue
            self.angles.append((math.atan2(*(b - a)[::-1]), x, y))
            high, levels = (
                (12.006, 4)
                if x < -12.46
                else (8.441, 2)
                if y < 20 and x > 0
                else (15.97, 5)
            )
            if min(abs(y - i) for i in (3.91, 20.168, 0)) < 0.092 and w > 6:
                # Proud brick service cores with dark inset ocular lights.
                if y > 19:
                    high = 19.41
                self.box(0, 0, high - 0.28, w + 0.994, 1.437, 0.232, SLATE)
                self.box(
                    0, -0.052, 0.03, w - 0.181, 0.142, high - 0.312, self.wall, "brick"
                )
                for r, d, c in ((0.744, -0.148, ASH), (0.578, -0.155, (50, 69, 76))):
                    self.poly(
                        [
                            (
                                r * math.cos(i * 0.314159),
                                d,
                                high - 2.443 + r * math.sin(i * 0.314159),
                            )
                            for i in range(20)
                        ],
                        c,
                        "paint",
                    )
                self.angles.pop()
                continue
            sections = max(1, round(w / 4.364))
            dx = w / sections
            for j in range(sections):
                u = (j + 0.5) * dx - w / 2
                span = dx - 0.566
                self.box(
                    u, -0.089, 0.21, span, 0.18, high - 0.53, (57, 68, 80), "paint"
                )
                for k in range(levels):
                    dh = (high - 0.654) / levels
                    z = k * dh + 0.38
                    for s in (-1, 1):
                        self.box(
                            u + s * span * 0.242,
                            -0.202,
                            z + 0.397,
                            span * 0.467,
                            0.064,
                            dh - 0.551,
                            (69, 91, 107),
                            "glass",
                        )
                    self.box(u, -0.266, z + dh - 0.834, span, 0.065, 0.069, DARK)
                    self.box(
                        u,
                        -0.203,
                        z + 0.024,
                        span,
                        0.051,
                        0.253,
                        (109, 121, 129),
                        "paint",
                    )
            self.box(0, -0.19, high - 0.091, w + 0.43, 0.641, 0.183, SLATE)
            self.angles.pop()
        self.box(-9.24, 19.64, 0.106, 4.823, 1.414, 2.828, DARK)
        self.pane(-9.24, 0.128, 3.751, 2.551, 18.91)
        self.box(-9.24, 19.106, 2.851, 6.514, 3.064, 0.221, SLATE)
        for side in (-1, 1):
            self.box(-9.24 + 2.89 * side, 17.866, -0.258, 0.161, 0.166, 3.132, ASH)
        for j in range(6):
            x = -12.6 + j * 4.542
            self.box(x, 3.94, self.surface(x, 3.94) - 0.033, 0.094, 5.187, 0.042, IVORY)

    def works(self):
        b = self.box
        z = self.base
        if self.number == "57-59":
            b(-2.896, -0.033, z, 4.91, 0.146, 5.026, IVORY, "paint")
            for j in range(9):
                b(-5.05 + j * 0.536, -0.141, z, 0.054, 0.072, 5.026, ASH)
            b(-2.901, -0.198, 5.436, 6.495, 0.353, 1.208, WHITE)
            logo(
                self, "WRIGHTS", -2.901, 0.392, 6.414, 6.231, 0.869, (32, 63, 95), WHITE
            )
            self.entry(-6.574, -0.014, 1.094, z, False)
            self.entry(2.487, -0.014, 1.084, z, False)
            for x, w, h in (
                (4.033, 1.936, 1.102),
                (7.931, 1.794, 1.109),
                (3.633, 1.831, 3.911),
            ):
                self.light(x, 0.072, h, w, 1.095)
            for s in (-1, 1):
                b(
                    -2.91 + s * 3.4,
                    -3.265,
                    self.surface(-2.91 + s * 3.4, -3.265) - 0.003,
                    0.112,
                    6.513,
                    0.048,
                    (232, 189, 84),
                )
        else:
            b(self.x, -0.071, z, self.w - 0.442, 0.18, 2.29, SLATE)
            for j in range(11):
                b(self.x, -0.179, z + j * 0.212, self.w - 0.506, 0.064, 0.052, ASH)

    def office(self):
        b = self.box
        if self.number == "Anglo":
            for x in (-7.83, -5.63, -2.91, -0.932, 1.871, 3.858):
                for i in range(3):
                    if i == 0 and -4 < x < 0.2:
                        continue
                    self.pane(x, 1.044 + i * 2.873, 1.247, 1.776, 0.036)
            for x in (-10.526, 6.885):
                b(x, -0.282, 0, 3.526, 0.664, 8.82, self.wall, "brick")
                for j in range(3):
                    self.pane(x, 0.893 + j * 2.929, 2.674, 1.884, -0.608)
            self.pane(-1.931, 0.562, 4.276, 2.408)
            for j in range(4):
                b(
                    -1.931,
                    -0.373 - j * 0.359,
                    -0.371,
                    5.641,
                    0.419,
                    0.928 - j * 0.159,
                    ASH,
                    "stone",
                )
            for i in (-1, 1):
                b(-1.931 + i * 2.531, -1.214, 0, 0.114, 0.135, 3.289, DARK)
                self.poly(
                    [
                        (-1.931 + i * 2.905, y, 3.166) if k else (-1.931, y, 3.716)
                        for k, y in [(0, -1.745), (1, -1.745), (1, 0.028), (0, 0.028)]
                    ][::i],
                    SLATE,
                    "tile",
                )
                b(-1.931 + i * 6.876, -1.571, -0.497, 7.421, 0.459, 1.317, ASH, "brick")
                for j in range(6):
                    b(
                        -1.931 + i * (3.901 + j * 1.169),
                        -1.336,
                        0.683,
                        1.192,
                        0.774,
                        0.519 + 0.196 * (j % 3),
                        (70, 91, 47),
                    )
        else:
            for j in range(4):
                self.pane(3.176 + j * 2.866, 0.894, 2.044, 1.622)
            b(-2.477, -0.178, 0, 3.294, 0.362, 3.019, (111, 48, 34), "brick")
            self.entry(-2.338, -0.411, 1.264, self.base, False)
            b(6.822, -0.668, 2.721, 14.741, 1.52, 0.272, DARK)
            b(0, -3.077, -1.021, 29.116, 0.309, 1.741, HEATH, "brick")
            for x in (-7.952, 9.285):
                b(x, -2.083, -1.251, 0.339, 0.387, 7.317, (77, 60, 42))
                for i in (-1, 0, 1):
                    self.lathe(
                        x + i * 1.287,
                        -2.113 + 0.551 * i,
                        [
                            (0.07, 3.2 + 0.56 * abs(i)),
                            (1.49, 4.591),
                            (1.768, 5.737 - 0.381 * i),
                            (1.172, 7.193 - 0.511 * abs(i)),
                            (0.068, 7.71 - 0.38 * i),
                        ],
                        (67, 84 + 9 * i, 48),
                        9,
                    )

    def flats(self):
        b = self.box
        n = self.number
        if n == "11":
            self.frame = DARK
            for x, y, w in (
                (-3.08, 1.59, 2.59),
                (1.021, -0.008, 3.411),
                (4.454, 1.619, 1.229),
            ):
                b(x, y - 0.052, 0.142, w, 0.09, 8.351, (182, 179, 171), "paint")
                for j in range(19):
                    b(x, y - 0.111, 0.31 + j * 0.432, w, 0.051, 0.036, ASH)
                for j in range(3):
                    if j == 0 and x > 0:
                        continue
                    self.pane(
                        x if x < 0 or x > 4 else 0.354,
                        0.947 + j * 2.979,
                        min(2.416, w - 0.117),
                        1.528,
                        y - 0.133,
                    )
            self.pane(2.347, 4.119, 0.733, 3.011, -0.161)
            b(1.374, -0.211, 2.857, 5.454, 0.994, 0.191, DARK)
            self.pane(0.112, 0.078, 1.86, 2.672, -0.206)
            b(1.342, -0.151, 8.972, 4.645, 0.479, 0.159, DARK)
            b(-3.171, 0.714, -0.312, 3.719, 0.211, 0.741, self.wall, "brick")
        elif n == "48":
            for i in (0, 1):
                self.light(-2.342, -1.103, 0.723 + 3.064 * i, 0.811, 1.662, 1)
                self.light(1.023, 0.159, 0.721 + 3.066 * i, 3.198, 1.678, 4)
            b(1.023, -0.118, 2.384, 3.352, 0.341, 1.387, (120, 57, 42), "tile")
            b(1.023, -0.226, 0.441, 3.454, 0.451, 0.156, ASH)
        else:
            for a, b in pairwise(self.q):
                w = np.linalg.norm(b - a)
                if w < 3.29:
                    continue
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                m = round(w / 3.041)
                for j in range(m):
                    for i in range(3):
                        self.pane(
                            ((j + 0.5) / m - 0.5) * w, 0.663 + 2.489 * i, 1.611, 1.286
                        )
                self.angles.pop()
            x, y = {
                "1": (0.565, 0.943),
                "12": (0, 0),
                "16": (-3.08, 3.566),
                "Block": (0, 0.064),
                "Portman": (0.214, 0.021),
            }[n]
            self.angles.append((-0.325 if n == "16" else 0, x, y))
            self.portal(0, False)
            self.hood(0, 2.197, self.base + 2.42)
            self.angles.pop()

    def domestic(self):
        Northbrook.shell(self)
        n = self.number
        k = self.kind
        z = self.base
        b = self.box
        if k == "court":
            x = self.x - self.hand * (0.759 if n == "54" else 0.946)
            dx = self.x + self.hand * 0.784
            self.portal(dx, False)
            self.light(x, 0.027, z + 0.838, 1.367, 1.113, 2)
            self.light(x, 0.027, z + 3.361, 1.379 if n == "54" else 1.544, 1.211, 2)
            self.light(dx, 0.027, z + 3.688, 0.661, 0.921, 1)
            self.hood(dx + self.hand * 0.186, 2.202, z + 2.343)
            b(
                self.x + self.hand * (self.w / 2 - 0.1),
                -0.528,
                -0.469,
                0.193,
                1.118,
                z + 2.822,
                self.wall,
                "brick",
            )
            g = self.surface(x, -2.274)
            b(x, -2.274, g - 0.069, 1.942, 3.641, 0.094, (87, 110, 61))
            if n in ("50", "54", "56", "58", "60", "62", "64"):
                for j in range(1 if n in ("58", "54", "60") else 2):
                    u = x - 0.312 + j * 0.614
                    h = self.surface(u, -0.826)
                    self.lathe(
                        u, -0.826, [(0.292, h), (0.344, h + 0.903)], (38, 69, 56), 6
                    )
                    b(
                        u,
                        -0.826,
                        h + 0.881,
                        0.601,
                        0.694,
                        0.086,
                        DARK if j else (38, 69, 56),
                    )
            return
        x = self.x - self.hand * (self.w * 0.165)
        dx = self.x + self.hand * (self.w / 2 - 0.765)
        if k == "gable":
            x = self.x - self.hand * 0.569
        self.portal(dx, k in ("bay", "gable", "arch"))
        if k in ("bay", "gable"):
            self.window_bay(x)
        elif n == "66":
            self.square_bay(x, z, 2.441, 0.387)
            for j in range(16):
                for s in (-1, 1):
                    b(
                        self.x + s * (self.w / 2 - 0.213),
                        -0.043,
                        j * 0.339,
                        0.436 if j % 2 else 0.264,
                        0.16,
                        0.335,
                        (187, 146, 91),
                        "brick",
                    )
        else:
            if n == "28":
                self.square_bay(x, z, 2.224, 0.188)
            else:
                self.light(
                    x, 0.073, z + 0.742, 1.833 if k == "arch" else 2.223, 1.526, 3
                )
        if k == "gable":
            b(x, -0.342, z + 2.501, 2.164, 0.758, 3.243, WHITE)
            self.light(x, 0.751, z + 3.504, 1.918, 1.461, 3)
            b(x, -0.444, z + 5.112, 2.242, 0.984, 0.104, DARK)
            # The two gable slopes meet over the central arch at the party line.
            half = self.w
            centre = self.x + self.hand * half / 2
            lo = centre - self.hand * half
            self.poly(
                [(lo, -0.386, 5.49), (centre, -0.386, 5.49), (centre, -0.386, 8.492)][
                    :: self.hand
                ],
                WHITE,
                "paint",
            )
            self.poly(
                [
                    (lo, -0.529, 5.49),
                    (centre, -0.529, 8.492),
                    (centre, 3.91, 8.492),
                    (lo, 3.91, 5.49),
                ][:: self.hand],
                self.tile,
                "tile",
            )
            self.light(centre - self.hand * 0.466, 0.418, 6.211, 0.592, 1.006, 1)
        elif n in ("68", "70"):
            for sign in (-1, 1):
                self.light(x + sign * 0.551, 0.044, z + 3.481, 0.722, 1.521, 1)
        else:
            self.light(x, 0.065, z + 3.521, 1.423 if k == "bay" else 1.816, 1.395, 2)
        if k == "arch" or n == "40":
            b(
                self.x,
                -0.062,
                2.931,
                self.w,
                0.177,
                0.141,
                SLATE if n == "26" else WHITE,
            )
            self.light(dx, 0.039, z + 3.618, 1.118, 1.351, 2)
        if n == "40":
            self.light(-3.224, 0.053, z + 0.822, 1.224, 1.355)
            self.light(-3.224, 0.053, z + 3.522, 1.218, 1.391)
        if n in ("68", "74"):
            b(x + self.hand * 1.114, 4.773, 6.561, 0.788, 0.661, 2.441, HEATH, "brick")
        if n in ("66", "68", "72", "74", "76", "78"):
            u = self.x - self.hand * (self.w / 2 - 0.061)
            b(u, -2.54, -0.477, 0.115, 4.821, 1.392, HEATH, "brick")


def build(m, key):
    b = Millbrook(rows()[key], REGISTER[key])
    if b.kind in ("arch", "plain", "court", "bay", "gable", "square"):
        b.domestic()
    else:
        b.volumes()
        {"rise": b.rise, "flats": b.flats, "office": b.office, "works": b.works}[
            b.kind
        ]()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
