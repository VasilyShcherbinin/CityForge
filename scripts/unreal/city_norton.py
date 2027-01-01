"""Stepping panel-clad terraces on the three arms of Norton Close.

The local OSM houses have no door numbers. The study records the UPRN
cross-check and the public listing used for each elevation. Retain all the
surveyed rear returns, even when a neighbour has a longer yard extension.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    CHARCOAL,
    COLOURS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    SLATE,
    WHITE,
    frame_for,
    raster,
)
from city_church import Plot as Church
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/norton.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


def fit(r, origin, v):
    """The rear one-storey return starts roughly 7.9 m behind each door."""
    heights, ground = raster()
    outline = sh.Polygon(r["outline"][0])
    a, b, c, d = outline.bounds
    x, y = np.meshgrid(
        np.arange(np.floor(a), np.ceil(c)) + 0.5,
        np.arange(np.floor(b), np.ceil(d)) + 0.5,
    )
    mask = sh.contains_xy(outline.buffer(-0.421), x, y)
    col = (x[mask] + 2240).astype(int)
    line = (1600 - y[mask]).astype(int)
    h = (heights[line, col] + ground[line, col]) / 100 - r["ground"]
    depth = (np.c_[x[mask], y[mask]] - origin) @ v
    valid = (depth < 7.93) & (heights[line, col] != -32768)
    rear = h[(depth > 9.147) & (h > 1.717) & (h < 3.31)]
    back = float(np.median(rear)) if len(rear) else 2.372
    options = []
    for peak in [3.765, 4.113, 4.45]:
        for pitch in [0.322, 0.385, 0.423]:
            span = h[valid] + np.abs(depth[valid] - peak) * pitch
            high = np.median(span)
            options.append(
                (np.mean(np.minimum(1.28, abs(span - high))), peak, pitch, high)
            )
    _, peak, pitch, high = min(options)
    return peak, pitch, high, back


class Plot(Church):
    def __init__(self, r, s):
        self.n = int(s["plot"])
        self.number = s["plot"]
        self.style = s["style"]
        self.porch = s["porch"]
        self.hand = 1 if s["hand"] == "R" else -1
        self.wall, self.panel, self.door = [COLOURS[c] for c in s["finish"]]
        self.frame = FRAME
        self.q, self.u, self.v, self.origin = frame_for(r, "0")
        # The nearest v2 camera at the inside corner looks into the garden.
        if self.n == 25:
            self.u, self.v = -self.u, -self.v
            self.origin = self.origin - self.v * np.ptp(self.q[:, 1])
            self.q = (np.asarray(r["outline"][0]) - self.origin) @ np.stack(
                (self.u, self.v)
            ).T
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.shape = sh.Polygon(self.q)
        self.width = np.ptp(self.q[:, 0])
        self.peak, self.pitch, self.high, self.back = fit(r, self.origin, self.v)
        self.eave = self.high - self.peak * self.pitch
        self.base = self.surface(0, -0.396) + 0.116

    def body(self):
        front = self.shape.intersection(sh.box(-10, -1, 10, 7.798))
        if self.n in (17, 25, 26, 28):
            # Subtracting a coplanar edge generated a zero-area roof beyond
            # the garden ridge at number 17. Split both clips directly.
            rear = self.shape.intersection(sh.box(-10, 7.798, 10, 18))
        else:
            rear = self.shape.difference(front)
        prism(
            self,
            front,
            -1.59,
            self.high,
            self.wall,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(self, rear, -1.563, self.back, self.wall, "brick", roof=SLATE)
        # A sliding glass door on the unextended side of the garden.
        hand = self.hand
        self.box(0, 7.844, 2.781, 5.742, 0.104, 2.108, self.panel, "paint")
        self.angles.append((math.pi, 0, 7.913))
        self.light(hand * 1.093, 0.091, 3.403, 1.51, 1.108)
        self.light(-hand * 1.382, 0.086, 3.848, 0.913, 0.689, 1)
        if self.n not in (16, 17, 21):
            opening(self, hand * 0.94, 0.075, 0.162, 2.319, 2.051, 2, 1, FRAME)
        else:
            opening(
                self,
                0,
                3.431 if self.n != 21 else 3.698,
                0.168,
                1.683,
                1.974,
                2,
                1,
                FRAME,
            )
        self.angles.pop()

    def panelled(self):
        w = self.width
        n = self.n
        z = self.base
        s = self.hand
        tile = (
            IVORY
            if n == 21
            else (216, 221, 221)
            if n in (20, 22, 27, 18, 23, 11, 10)
            else (189, 196, 197)
        )
        self.box(
            0, -0.058, z + 2.387, w - 0.052, 0.204, self.eave - z - 2.381, tile, "paint"
        )
        if n != 21:
            for h in np.arange(z + 2.432, self.eave - 0.112, 0.158):
                self.box(
                    0, -0.164, h, w - 0.055, 0.026, 0.019, (162, 170, 172), "paint"
                )
        self.box(0, -0.154, self.eave - 0.133, w, 0.211, 0.142, WHITE, "paint")
        self.box(0, -0.239, self.eave - 0.017, w, 0.096, 0.073, CHARCOAL, "paint")
        for side in (-1, 1):
            if side == 1 or n in (8, 10, 12, 14, 16, 18, 20, 22, 25, 27):
                self.box(
                    side * (w * 0.5 - 0.057),
                    -0.184,
                    z - 0.513,
                    0.07,
                    0.082,
                    self.eave - z + 0.423,
                    CHARCOAL if n == 8 and side == 1 else WHITE,
                    "paint",
                )
        # The two lengths of hanging panel alternate with full-height split lights.
        x = -s * 1.152
        if self.style == "tall":
            opening(self, x, 0.207, z + 2.709, 1.263, 2.014, 1, 2, WHITE)
            self.box(x + 0.154, -0.332, z + 3.749, 0.042, 0.052, 0.976, WHITE, "paint")
        elif self.style == "apron":
            self.light(x, 0.21, z + 3.652, 1.325, 0.996, 2)
            self.box(
                x,
                -0.203,
                z + 2.544,
                1.383,
                0.1,
                0.965,
                CHARCOAL if n == 14 else FRAME,
                "paint",
            )
        else:
            self.light(x, 0.209, z + 3.681, 1.101, 0.951)
        self.light(-x, 0.21, z + 3.841, 1.281, 0.837)
        if self.style == "tall":
            opening(self, x, 0.09, z + 0.139, 1.285, 1.939, 1, 2, WHITE)
        else:
            self.light(x, 0.081, z + 0.897, 1.263, 1.125)
            if n != 24:
                self.box(x, -0.07, z + 0.064, 1.359, 0.124, 0.729, WHITE, "paint")

    def door_leaf(self, x, d, colour):
        z = self.base
        self.box(x, -d - 0.11, z - 0.039, 1.109, 0.203, 2.286, FRAME, "paint")
        self.box(x, -d - 0.224, z + 0.031, 0.916, 0.106, 2.005, colour, "paint")
        for side in (-1, 1):
            self.box(
                x + side * 0.182,
                -d - 0.281,
                z + 1.069,
                0.276,
                0.038,
                0.761,
                (79, 89, 96),
                "glass",
            )
            self.box(
                x + side * 0.192,
                -d - 0.28,
                z + 0.144,
                0.268,
                0.056,
                0.547,
                colour,
                "paint",
            )
        self.box(x, -d - 0.305, z + 0.829, 0.309, 0.054, 0.063, ASH, "paint")
        self.box(x + 0.342, -d - 0.315, z + 0.965, 0.06, 0.073, 0.129, ASH, "paint")
        logo(
            self,
            self.number,
            x - 0.122,
            d + 0.305,
            z + 1.946,
            0.271,
            0.104,
            WHITE,
            DARK,
        )
        level = self.surface(x, -d - 0.46)
        self.box(
            x,
            -d - 0.294,
            level - 0.469,
            1.308,
            0.669,
            max(0.051, z - level + 0.473),
            ASH,
            "stone",
        )

    def entrance(self):
        n = self.n
        z = self.base
        side = self.hand
        x = side * 1.221
        trim = self.door if n in (22, 19) else WHITE
        if self.porch == "plain":
            self.box(x, -0.046, z + 0.036, 2.893, 0.149, 2.182, trim, "paint")
            self.door_leaf(x, -0.01, self.door)
            for j in (-1, 1):
                opening(
                    self, x + j * 1.013, 0.157, z + 1.093, 0.728, 0.972, 1, 1, FRAME
                )
                if n in (16, 17, 18, 24) and j == side:
                    opening(
                        self, x + j * 1.013, 0.155, z + 0.166, 0.727, 0.749, 1, 1, FRAME
                    )
            return
        if self.porch == "full":
            self.box(x, -0.626, z - 0.58, 3.201, 1.329, 2.859, self.wall, "brick")
            self.box(x, -0.719, z + 2.217, 3.524, 1.578, 0.122, WHITE, "paint")
            self.door_leaf(x, 1.321, FRAME)
            for t in (-1, 1):
                opening(
                    self, x + t * 1.074, 1.346, z + 0.652, 0.872, 1.445, 1, 1, FRAME
                )
                self.angles.append((t * math.pi / 2, x + t * 1.597, -0.636))
                opening(self, 0, 0.054, z + 0.655, 1.088, 1.438, 2, 1, FRAME)
                self.angles.pop()
            return
        if self.porch in ("hood", "deep"):
            depth = 1.337 if n != 13 else 1.629
            span = 3.212 if n == 13 else self.width - 0.051
            centre = x if n == 13 else 0
            self.box(x, -0.57, z - 0.517, 2.89, 1.211, 2.817, self.wall, "brick")
            self.door_leaf(x - side * 0.507, 1.191, self.door)
            self.light(x + side * 0.746, 1.244, z + 0.844, 1.029, 1.139, 1)
            self.poly(
                [
                    (centre - span / 2, -depth, z + 2.219),
                    (centre + span / 2, -depth, z + 2.219),
                    (centre + span / 2, 0, z + 2.968),
                    (centre - span / 2, 0, z + 2.968),
                ],
                (94, 64, 52),
                "tile",
            )
            self.box(centre, -depth, z + 2.139, span, 0.111, 0.133, IVORY, "paint")
            for t in (-1, 1):
                self.poly(
                    [
                        (centre + t * span / 2, y, h)
                        for y, h in [
                            (0, z + 2.191),
                            (-depth, z + 2.197),
                            (0, z + 2.968),
                        ]
                    ][:: int(-t)],
                    ASH,
                    "paint",
                )
            return
        # Narrow side porches are separate from the flat door recess.
        self.door_leaf(x - side * 0.79, 0.006, self.door)
        bx = side * 1.975
        if n in (10, 11, 19, 23):
            self.box(
                x - side * 0.302,
                -0.099,
                z + 0.033,
                0.331,
                0.216,
                0.914,
                CHARCOAL if n != 11 else WHITE,
                "paint",
            )
        self.box(bx, -0.589, z - 0.53, 1.633, 1.279, 2.8, self.wall, "brick")
        opening(
            self,
            bx,
            1.261,
            z + 0.881,
            1.46,
            1.238,
            4 if n == 19 else 2,
            3 if n == 19 else 1,
            WHITE,
        )
        self.box(
            bx,
            -0.682,
            z + 2.227,
            1.879,
            1.548,
            0.117,
            CHARCOAL if n in (19, 21) else IVORY,
            "paint",
        )
        self.angles.append((-side * math.pi / 2, bx - side * 0.807, -0.596))
        opening(self, 0, 0.055, z + 0.884, 0.984, 1.231, 1, 1, WHITE)
        self.angles.pop()

    def approach(self):
        # Short paved approach on the local street slope.
        n = self.n
        hand = self.hand
        x = hand * (0.455 if self.porch == "porch" else 1.22)
        for j in range(5):
            self.poly(
                [
                    (x + s * 0.696, y, self.surface(x + s * 0.696, y) + 0.033)
                    for s, y in [
                        (-1, -1.23 * (j + 1)),
                        (1, -1.23 * (j + 1)),
                        (1, -1.23 * j),
                        (-1, -1.23 * j),
                    ]
                ],
                ASH,
                "stone",
            )
        if n in (8, 22, 24):
            for j in range(6):
                y = -0.466 - j * 0.903
                z = self.surface(-2.72, y)
                self.box(
                    -2.72, y, z - 0.199, 0.112, 0.907, 1.129, (148, 115, 87), "paint"
                )
                self.box(
                    -2.72,
                    y + 0.37,
                    z - 0.294,
                    0.152,
                    0.145,
                    1.358,
                    (127, 98, 68),
                    "paint",
                )
        if n == 20:
            y = -0.596
            z = self.surface(0.095, y)
            self.box(0.095, y, z - 0.142, 1.393, 0.731, 1.113, (56, 116, 110), "paint")
            self.box(0.095, y, z + 0.938, 1.45, 0.769, 0.087, (42, 92, 89), "paint")
        if n == 11:
            for j in range(9):
                a = j * math.pi / 9
                self.angles.append(
                    (a, 1.784 + 0.937 * math.sin(a), -3.24 - 1.279 * math.cos(a))
                )
                z = self.surface(0, 0)
                self.box(0, 0, z - 0.445, 0.416, 0.179, 1.052, self.wall, "brick")
                self.angles.pop()
            x = 2.31
            y = -3.15
            z = self.surface(x, y)
            self.pole(x, y, 0.046, z - 0.206, z + 2.277, CHARCOAL)
            self.box(x, y, z + 2.17, 0.205, 0.209, 0.287, IVORY)
            self.box(x, y, z + 2.439, 0.247, 0.246, 0.069, DARK)

    def bin(self, x, y):
        z = self.surface(x, y)
        colour = (51, 84, 62)
        self.box(x, y, z + 0.032, 0.477, 0.499, 0.865, colour, "paint")
        self.box(x, y, z + 0.882, 0.526, 0.554, 0.086, (64, 102, 68), "paint")
        self.box(x, y - 0.271, z + 0.846, 0.253, 0.085, 0.064, DARK, "paint")
        for side in (-1, 1):
            self.box(
                x + side * 0.216,
                y + 0.132,
                z - 0.042,
                0.084,
                0.157,
                0.207,
                CHARCOAL,
                "paint",
            )

    def court_details(self):
        n = self.n
        if n in (16, 19, 21):
            x = {16: 2.241, 19: 1.716, 21: -0.514}[n]
            y = -1.689 if n == 19 else -0.577
            self.bin(x, y)
            self.bin(x + 0.581 if n != 21 else x - 0.581, y)
        if n in (8, 10, 13, 18, 19, 20, 22, 24, 27):
            # Courses along the photographed path or driveway. Hold the grass
            # either side of the narrow approach at 18 and 27.
            centre = self.hand * (0.455 if self.porch == "porch" else 1.22)
            left, right = (-2.72, 2.72)
            if n in (18, 27):
                left, right = centre - 0.772, centre + 0.772
            paving = (160, 113, 94) if n in (8, 10, 19, 22) else (179, 170, 150)
            for j in range(5):
                self.poly(
                    [
                        (x, y, self.surface(x, y) + 0.023)
                        for x, y in [
                            (left, -1.226 * (j + 1)),
                            (right, -1.226 * (j + 1)),
                            (right, -1.226 * j),
                            (left, -1.226 * j),
                        ]
                    ],
                    paving,
                    "stone",
                )
        if n == 20:
            for x in (-2.416, -0.311, 1.802, 2.219):
                y = -0.89 if x > 0 else -2.112
                z = self.surface(x, y)
                self.lathe(
                    x,
                    y,
                    [
                        (0.114, z - 0.048),
                        (0.183, z + 0.376),
                        (0.196, z + 0.414),
                        (0.017, z + 0.417),
                    ],
                    (47, 56, 81),
                    10,
                )
                self.lathe(
                    x,
                    y,
                    [
                        (0.04, z + 0.408),
                        (0.183, z + 0.557),
                        (0.155, z + 0.738),
                        (0.051, z + 0.95),
                    ],
                    (95, 115, 68),
                    9,
                )
        if n == 14:
            for h in (0, 0.62):
                self.box(
                    -2.65,
                    -2.955,
                    self.surface(-2.65, -2.955) - 0.225 + h,
                    0.178,
                    3.169,
                    0.501,
                    HEATH,
                    "brick",
                )
            for j in range(11):
                self.box(
                    -2.652,
                    -4.44 + j * 0.296,
                    self.surface(-2.65, -2.955) + 0.256,
                    0.188,
                    0.114,
                    0.182,
                    IVORY,
                    "stone",
                )

    def doorstep(self):
        n = self.n
        z = self.base
        # Upper boarding is above the opening in each returned reference.
        # On 9 the party-line downpipe belongs to 8, so avoid a second one.
        if n in (7, 9, 17, 26):
            door = {7: 0.859, 9: 1.119, 17: 1.617, 26: 1.542}[n]
            self.door_leaf(door, 0.012, WHITE)
            self.box(door, -0.157, z + 2.131, 1.01, 0.172, 0.138, IVORY, "paint")
            if n == 7:
                self.light(-0.002, 0.124, z + 1.107, 0.787, 0.893, 1)
                opening(self, 1.972, 0.109, z + 1.193, 1.091, 0.875, 2, 1, FRAME)
                self.box(1.972, -0.072, z + 0.076, 1.104, 0.134, 1.098, WHITE, "paint")
            elif n == 9:
                opening(self, 0.129, 0.103, z + 1.049, 0.817, 1.046, 1, 2, FRAME)
                opening(self, 2.114, 0.106, z + 1.105, 0.879, 0.984, 1, 2, FRAME)
                self.box(0.132, -0.056, z + 0.028, 0.827, 0.13, 0.979, WHITE, "paint")
                self.box(2.112, -0.058, z + 0.029, 0.892, 0.127, 1.071, WHITE, "paint")
            else:
                # A high vent over exposed brick at 17. The same small
                # window has horizontal dark boarding under it at 26.
                opening(self, 0.373, 0.122, z + 1.236, 1.065, 0.861, 1, 2, FRAME)
                if n == 26:
                    self.box(
                        0.374,
                        -0.082,
                        z + 0.016,
                        1.066,
                        0.218,
                        1.216,
                        (66, 59, 52),
                        "paint",
                    )
                    for j in range(6):
                        self.box(
                            0.376,
                            -0.196,
                            z + 0.074 + j * 0.184,
                            1.076,
                            0.038,
                            0.057,
                            (96, 82, 71),
                            "paint",
                        )
                opening(self, 2.432, 0.125, z + 0.146, 0.596, 1.944, 1, 2, FRAME)
            return
        if n == 15:
            # The broad sloping hood terminates over 14. A smaller flat
            # ledge is tucked behind the boundary hedge of 15.
            self.door_leaf(2.058, 0.076, WHITE)
            self.light(0.583, 0.097, z + 0.922, 1.419, 1.107, 2)
            self.box(1.952, -0.367, z + 2.166, 1.681, 0.793, 0.118, IVORY, "paint")
            return
        if n not in (25, 28):
            self.entrance()
            return
        # Distinct step-outs at opposite ends. The east porch has a deep
        # pitched front and a shallow transom over the opening at left.
        x = -1.287 if n == 25 else 1.346
        w = 3.011 if n == 25 else 2.917
        d = 2.032 if n == 25 else 2.726
        e = 2.496 if n == 25 else 2.162
        h = 2.538 if n == 25 else 2.711
        self.box(x, -d * 0.49, -0.512, w, d * 1.02, e + 0.51, self.wall, "brick")
        for side in (-1, 1):
            self.angles.append((side * math.pi / 2, x + side * w * 0.5, -d * 0.5))
            opening(self, 0, 0.086, 0.735, d - 0.215, e - 0.867, 2, 1, WHITE)
            self.angles.pop()
        self.door_leaf(x - 0.751, d, WHITE)
        self.box(x - 0.741, -d - 0.243, 2.1, 1.03, 0.261, 0.179, WHITE, "paint")
        opening(self, x + 0.668, d + 0.074, 0.756, 1.368, e - 0.87, 2, 1, WHITE)
        self.box(x, -d - 0.078, e - 0.029, w + 0.194, 0.168, 0.112, WHITE, "paint")
        self.poly(
            [
                (x - w / 2 - 0.119, -d - 0.178, e),
                (x + w / 2 + 0.119, -d - 0.178, e),
                (x + w / 2 + 0.119, 0.021, h),
                (x - w / 2 - 0.119, 0.021, h),
            ],
            IVORY,
            "tile",
        )
        for side in (-1, 1):
            self.poly(
                [
                    (x + side * (w / 2 + 0.119), y, q)
                    for y, q in ((-d - 0.178, e), (0.021, e), (0.021, h))
                ][::side],
                WHITE,
                "paint",
            )

    def finish_court(self):
        n = self.n
        if n == 15:
            # The hedge turns back along the property boundary. Do not
            # obscure 16's footpath or alter the existing adjoining planting.
            from city_manor import shrub

            for j in range(6):
                x = -2.603 + 0.719 * j
                y = -3.498
                z = self.surface(x, y)
                shrub(self, x, -y, z - 0.116, 0.534, 1.163 + 0.075 * (j % 3))
            self.box(-0.814, -3.506, -0.375, 4.19, 0.537, 1.159, (56, 83, 42), "plain")
        if n == 12:
            self.box(
                2.618, -2.915, -0.489, 0.231, 5.764, 1.089, (156, 109, 89), "brick"
            )
            self.box(
                2.618, -2.915, 0.583, 0.254, 5.784, 0.081, (169, 132, 103), "brick"
            )
        if n == 17:
            self.bin(2.277, -0.655)
        if n == 7:
            self.bin(2.204, -0.849)
        if n in (25, 15, 17):
            self.approach()
            return
        if n == 28:
            a, b = (-0.059, 2.858)
        else:
            a, b = (-2.85, 2.85)
        c = (163, 117, 96) if n in (7, 9, 26) else (159, 149, 134)
        for y in np.linspace(0, -5.414, 7):
            for x0, x1 in ((a, 0), (0, b)) if a < -0.5 else ((a, b),):
                self.poly(
                    [
                        (x, d, self.surface(x, d) + 0.045)
                        for x, d in ((x0, y - 0.91), (x1, y - 0.91), (x1, y), (x0, y))
                    ],
                    c,
                    "stone",
                )

    def generate(self):
        self.body()
        self.panelled()
        if self.n in (7, 9, 12, 15, 17, 25, 26, 28):
            self.doorstep()
            self.finish_court()
            return
        self.entrance()
        self.approach()
        self.court_details()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
