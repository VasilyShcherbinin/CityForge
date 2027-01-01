"""Northbrook Road terraces on the original OSM and EA site datums.

The source outlines have no door numbers. Site keys alone control replacement.
Cross-street breaks and projected address points give the approximate ordering
in northbrook.json. Never mark the inferred numbers on the houses themselves.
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
    raster,
)
from city_college import College, frame
from city_glen import STONE, Glen
from old_landmarks import tube
from port_harbour import opening
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/northbrook.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Northbrook(Glen):
    def __init__(self, r, spec):
        self.number = n = spec["unit"]
        self.kind = spec["type"]
        self.hand = 1 if spec["door"] == "right" else -1
        # No College Road corner overrides. Fit each run using its approach.
        self.origin, self.u, self.v, self.q = frame(r, "Northbrook")
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.shape = sh.Polygon(self.q)
        self.wall, self.panel, self.door = (COLOURS[c] for c in spec["finish"])
        self.tile = TILES if spec["tiles"] == "red" else SLATE
        self.role = (
            "brick" if spec["finish"][0] in ("red", "coral", "brown") else "paint"
        )
        self.frame = FRAME
        self.single = False
        edge = self.q[self.q[:, 1] < 0.193, 0]
        self.x = (edge.max() + edge.min()) / 2
        self.w = np.ptp(edge)
        self.depth = self.shape.bounds[3]
        self.base = max(
            0.052, self.surface(self.x, -0.41) + (0.22 if n == "7" else 0.118)
        )
        if n == "SE18":
            self.wall = (185, 161, 126)
        self.profile(r)

    def profile(self, row):
        hh, gg = raster()
        poly = sh.Polygon(row["outline"][0])
        a, b, c, d = poly.bounds
        x, y = np.meshgrid(
            np.arange(np.floor(a), np.ceil(c)) + 0.5,
            np.arange(np.floor(b), np.ceil(d)) + 0.5,
        )
        mask = sh.contains_xy(poly.buffer(-0.58), x, y)
        i, j = (1600 - y[mask]).astype(int), (2240 + x[mask]).astype(int)
        valid = hh[i, j] != -32768
        samples = (np.c_[x[mask], y[mask]][valid] - self.origin) @ np.array(
            [self.u, self.v]
        ).T
        h = (hh[i, j][valid] + gg[i, j][valid]) / 100 - self.z
        _xx, yy = samples.T
        # Rear wings start at the short party return. Low lean-tos are
        # distinguished from full-height kitchens by separate EA sections.
        n = self.number
        breaks = [y for _, y in self.q if 7.6 < y < 9.4]
        self.cut = min(breaks) if breaks else self.depth
        if n == "Wide":
            self.cut = 11.72
        self.peak = self.cut * 0.5
        if n == "Block":
            self.high, self.pitch = 11.812, 0.587
        elif n == "Corner":
            self.high, self.pitch = 8.23, 0.394
        elif n == "Wide":
            self.high, self.pitch = 9.112, 0.196
        else:
            main = yy <= self.cut

            def proposal(p, r):
                heights = h[main] + abs(yy[main] - r) * p
                high = np.clip(np.median(heights), 5.21 + p * r, 6.336 + p * r)
                return np.mean(abs(heights - high)) + 0.108 * abs(p - 0.47), high, p, r

            _, self.high, self.pitch, self.peak = min(
                proposal(p, self.cut * k)
                for p in (0.29, 0.39, 0.465, 0.54, 0.635)
                for k in (0.464, 0.5, 0.536)
            )
        self.eave = self.high - self.peak * self.pitch
        self.rear = min(self.depth, self.cut + 4.97)
        self.tail = []
        for a, b in ((self.cut, self.rear), (self.rear, self.depth)):
            if b <= a + 0.015:
                continue
            samples = h[(yy > a) & (yy <= b)]
            self.tail.append(
                (
                    a,
                    b,
                    np.clip(np.median(samples) if len(samples) else 2.74, 1.832, 5.92),
                )
            )

    def shell(self):
        main = self.shape.intersection(sh.box(-40, -1, 40, self.cut))
        if self.number == "Wide":
            # At the rear the short eastern aisle drops to 4.4 m before
            # the western one. Keep the shallow shelf above the lower roof.
            shelf = main.intersection(sh.box(-40, 11.24, 0, self.cut))
            main = main.difference(shelf)
            prism(self, shelf, -1.24, 4.419, self.wall, self.role, roof=SLATE)
        prism(
            self,
            main,
            -1.24,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        for y, end, top in self.tail:
            low = self.shape.intersection(sh.box(-40, y, 40, end))
            prism(self, low, -1.24, top, self.wall, self.role, roof=SLATE)
        self.box(self.x, -0.066, self.eave - 0.104, self.w, 0.219, 0.127, IVORY)
        self.box(self.x, -0.132, self.eave + 0.011, self.w, 0.215, 0.093, DARK)
        for a, b in pairwise(self.q):
            if a[0] - b[0] < 1.22 or a[1] < 2:
                continue
            w = np.linalg.norm(a - b)
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
            self.light(0, 0.042, 0.719, min(1.384, w - 0.36), 1.119)
            top = next(
                (h for y, e, h in self.tail if y + 0.013 < a[1] <= e + 0.014), self.eave
            )
            if top > 4.79:
                self.light(0, 0.039, 3.249, min(1.32, w - 0.42), 1.218)
            self.angles.pop()

    def portal(self, x, arched=True):
        z = self.base
        b = self.box
        b(x, -0.041, z - 0.14, 1.225, 0.135, 2.272, DARK)
        b(x, -0.114, z, 1.091, 0.058, 2.026, self.door, "paint")
        for s in (-1, 1):
            b(x + s * 0.243, -0.15, z + 0.171, 0.372, 0.042, 0.62, self.door)
            b(
                x + s * 0.239,
                -0.15,
                z + 1.074,
                0.364,
                0.042,
                0.796,
                (72, 82, 86),
                "glass",
            )
            b(x + s * 0.507, -0.169, z, 0.072, 0.066, 2.045, WHITE)
        b(x, -0.177, z + 0.868, 0.326, 0.047, 0.078, ASH)
        b(x + 0.355, -0.211, z + 0.934, 0.069, 0.088, 0.156, STONE)
        if arched:
            College.arch_trim(
                self, x, self.panel if self.number == "8" else IVORY, 0.765
            )
        else:
            self.box(x, -0.124, z + 2.074, 1.38, 0.31, 0.182, IVORY)
        b(x, -0.249, z - 0.368, 1.266, 0.586, 0.36, ASH, "stone")
        land = self.surface(x, -0.686)
        b(
            x,
            -0.633,
            land - 0.625,
            1.316,
            0.335,
            max(0.2, z - land + 0.503),
            STONE,
            "stone",
        )

    def window_bay(self, x):
        z = self.base
        k = self.kind
        if k in ("square", "hood", "flat"):
            depth = 0.383 if k == "square" else 0.036
            self.box(
                x,
                -depth / 2,
                z - 0.617,
                2.636,
                depth + 0.018,
                3.105,
                self.wall,
                self.role,
            )
            self.light(x, depth + 0.061, z + 0.786, 2.44, 1.387, 3)
            if k != "flat":
                span = self.w * 0.49 if k == "hood" else 1.447
                at = self.x if k == "hood" else x
                self.poly(
                    [
                        (at - span, -0.773, z + 2.33),
                        (at + span, -0.773, z + 2.33),
                        (at + span, 0.011, z + 2.844),
                        (at - span, 0.011, z + 2.844),
                    ],
                    self.tile,
                    "tile",
                )
                self.box(at, -0.729, z + 2.257, span * 2, 0.176, 0.131, WHITE)
            return
        # The pale projecting stone apron and three glazed faces sit
        # below a hipped tile cap with narrow overhanging eaves.
        points = [(-1.316, 0.028), (-0.799, -0.677), (0.799, -0.677), (1.316, 0.028)]
        for i, (a, b) in enumerate(pairwise(points)):
            dx, dy = np.subtract(b, a)
            w = math.hypot(dx, dy)
            self.angles.append(
                (math.atan2(dy, dx), x + (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            )
            self.box(0, 0.082, -0.55, w + 0.078, 0.215, z + 3.103, WHITE, "paint")
            self.box(0, -0.051, z + 0.01, w + 0.018, 0.091, 0.694, self.panel, "paint")
            self.light(0, 0.076, z + 0.803, w - 0.156, 1.497, 2 if i == 1 else 1)
            for y, h, d, colour in (
                (2.319, 0.137, 0.262, IVORY),
                (2.455, 0.104, 0.311, WHITE),
                (2.552, 0.081, 0.367, SLATE),
            ):
                self.box(0, -0.065, z + y, w + 0.11, d, h, colour)
            self.angles.pop()
            self.poly(
                [
                    (x + 1.068 * a[0], a[1] - 0.237, z + 2.626),
                    (x + 1.068 * b[0], b[1] - 0.237, z + 2.626),
                    (x, 0.054, z + 3.161),
                ],
                self.tile,
                "tile",
            )

    def boundary(self, x):
        n = self.number
        y = -2.724
        z = self.surface(x, y)
        w = min(2.56, self.w * 0.541)
        painted = n in ("19", "28", "69")
        colour = WHITE if painted else HEATH
        role = "paint" if painted else "brick"
        if n == "73":
            self.box(x, y, z - 0.231, w, 0.214, 0.869, HEATH, "brick")
            self.box(x, y, z + 0.628, w + 0.029, 0.252, 0.09, (129, 78, 63), "brick")
            for i, shade in enumerate((COLOURS["green"], (48, 81, 139))):
                u = x - 1.146 + 0.706 * i
                h = self.surface(u, -1.846)
                self.box(u, -1.846, h - 0.053, 0.568, 0.566, 1.056, (54, 66, 59))
                self.box(u, -1.846, h + 0.984, 0.626, 0.617, 0.097, shade)
            return
        self.box(x, y, z - 0.242, w, 0.216, 0.685, colour, role)
        if n in ("7", "8", "19", "28", "36", "40", "45", "47", "67", "71"):
            for s in (-1, 1):
                self.box(
                    x + s * w * 0.475, y, z - 0.291, 0.26, 0.327, 1.059, colour, role
                )
            for j in range(9):
                self.box(
                    x + (j - 4) * w / 10,
                    y,
                    z + 0.424,
                    0.173,
                    0.203,
                    0.169,
                    colour,
                    role,
                )
            self.box(x, y, z + 0.582, w, 0.249, 0.121, colour, role)
        if n in ("7", "24", "71"):
            for i in range(2 if n in ("7", "71") else 1):
                u = x - 0.499 + i * 0.667
                h = self.surface(u, -1.793)
                self.box(
                    u,
                    -1.793,
                    h - 0.066,
                    0.517,
                    0.574,
                    0.955,
                    COLOURS["green"] if i else DARK,
                )
                self.box(u, -1.793, h + 0.874, 0.564, 0.62, 0.072, COLOURS["green"])
        if n in ("24", "67"):
            for j in range(6):
                u = x + (j - 2.5) * 0.391
                h = self.surface(u, -2.222)
                tube(
                    self,
                    u,
                    -2.222,
                    [
                        (h, 0.194),
                        (h + 0.66, 0.31),
                        (h + 1.05 + 0.161 * math.cos(j), 0.131),
                    ],
                    (71 + j * 3, 103 + j, 56),
                    8,
                    "paint",
                )

    def last_pair(self, x, dx):
        # Full street elevation from the third photograph in the 32B
        # archive. Both leaves sit well behind their white arched heads.
        z = self.base
        self.window_bay(x)
        self.box(dx, -0.066, z - 0.145, 1.217, 0.144, 2.273, DARK, "paint")
        self.box(dx, -0.145, z, 0.931, 0.046, 2.053, WHITE, "paint")
        self.box(dx, -0.181, z + 0.721, 0.127, 0.031, 1.069, (62, 69, 73), "glass")
        self.box(dx + 0.216, -0.213, z + 0.911, 0.079, 0.048, 0.208, ASH, "paint")
        self.box(dx, -0.231, z - 0.272, 1.124, 0.512, 0.285, STONE, "stone")
        College.arch_trim(self, dx, IVORY, 0.765)
        if self.number == "SE17":
            self.trim(x, 3.498, 1.236, 1.461, 1)
            self.box(x, -0.103, 5.019, 1.556, 0.222, 0.183, IVORY, "paint")
            self.box(dx - 0.696, -0.123, z + 1.594, 0.244, 0.156, 0.173, DARK, "paint")
            self.flue(self.x - self.w * 0.396)
        else:
            for side in (-1, 1):
                u = self.x + side * 1.163
                opening(self, u, 0.054, 3.714, 1.092, 1.174, 2, 1, WHITE)
                self.box(
                    u + 0.274 * side, -0.159, 4.529, 0.553, 0.044, 0.063, WHITE, "paint"
                )
            self.box(dx + 0.787, -0.169, z + 0.61, 0.411, 0.238, 0.581, WHITE, "paint")
            self.box(
                dx + 0.91, -1.721, z - 0.117, 0.565, 0.603, 0.967, (66, 76, 69), "paint"
            )
            self.box(
                dx + 0.91, -1.726, z + 0.839, 0.595, 0.619, 0.108, (59, 94, 72), "paint"
            )
            # Shallow X screens with genuine voids above the low brick wall.
            y = -2.724
            v = self.surface(x, y)
            self.box(x, y, v - 0.39, 2.839, 0.19, 0.786, HEATH, "brick")
            for h in (0.383, 0.718):
                self.box(x, y, v + h, 2.853, 0.166, 0.051, IVORY, "stone")
            for i in range(8):
                a = x + (i - 3.5) * 0.351
                self.box(a - 0.17, y, v + 0.392, 0.021, 0.125, 0.354, IVORY, "stone")
                for side in (-1, 1):
                    self.poly(
                        [
                            (a - 0.167, y - 0.063, v + 0.538 - 0.15 * side),
                            (a + 0.167, y - 0.063, v + 0.538 + 0.15 * side),
                            (a + 0.167, y - 0.063, v + 0.59 + 0.15 * side),
                            (a - 0.167, y - 0.063, v + 0.59 - 0.15 * side),
                        ],
                        IVORY,
                        "stone",
                    )
        tube(
            self,
            self.x - self.hand * (self.w / 2 - 0.071),
            -0.094,
            [(-0.4, 0.058), (self.eave, 0.058)],
            DARK,
            8,
        )

    def front(self):
        n = self.number
        x = self.x - self.hand * self.w * 0.178
        dx = self.x + self.hand * (self.w * 0.5 - 0.806)
        if n in ("SE17", "SE18"):
            self.last_pair(x, dx)
            return
        self.portal(dx, self.kind != "flat" and n != "60")
        self.window_bay(x)
        if self.kind == "flat" or n in ("8", "64", "67"):
            self.light(x, 0.043, 3.557, 2.143, 1.308, 3)
        else:
            self.trim(x, 3.52, 1.226, 1.489, 1)
        if n in ("8", "60"):
            for z in (2.992, self.eave - 0.348):
                self.box(
                    self.x,
                    -0.051,
                    z,
                    self.w,
                    0.154,
                    0.143,
                    COLOURS["buffbrick"],
                    "brick",
                )
        if n == "60":
            self.pointed(dx, 0, self.base + 2.288, 1.508, 0.759)
            for i in range(-2, 3):
                for s in (-1, 1):
                    self.box(
                        dx + i * 0.137,
                        -0.111,
                        4.258 + s * (2 - abs(i)) * 0.121,
                        0.136,
                        0.092,
                        0.106,
                        STONE,
                        "brick",
                    )
        if n == "73":
            for offset in (-1.323, 1.191):
                u = x + offset
                self.box(u, -0.182, 3.149, 0.063, 0.448, 0.084, DARK)
                for a, b in pairwise(np.linspace(0, math.tau, 17)):
                    self.poly(
                        [(u, -0.357, 3.334)]
                        + [
                            (
                                u + 0.197 * math.cos(t),
                                -0.424 + 0.098 * math.cos(t),
                                3.334 + 0.239 * math.sin(t),
                            )
                            for t in (a, b)
                        ],
                        (77, 81, 85),
                        "paint",
                    )
            for s in (-1, 1):
                self.box(
                    dx + s * 0.24, -0.182, self.base + 0.992, 0.407, 0.061, 0.907, IVORY
                )
                self.box(
                    dx + s * 0.24, -0.218, self.base + 1.046, 0.349, 0.036, 0.777, WHITE
                )
        if n in ("7", "21", "45", "47", "71"):
            self.box(x + 1.157, -0.179, 3.342, 0.054, 0.382, 0.072, DARK)
            for a, b in pairwise(np.linspace(0, math.tau, 14)):
                self.poly(
                    [
                        (x + 1.157, -0.302, 3.446),
                        (
                            x + 1.157 + 0.265 * math.cos(a),
                            -0.367,
                            3.446 + 0.219 * math.sin(a),
                        ),
                        (
                            x + 1.157 + 0.265 * math.cos(b),
                            -0.367,
                            3.446 + 0.219 * math.sin(b),
                        ),
                    ],
                    ASH,
                    "paint",
                )
        if self.hand > 0:
            self.flue(self.x - self.w * 0.396)
        tube(
            self,
            self.x - self.hand * (self.w / 2 - 0.071),
            -0.094,
            [(-0.4, 0.058), (self.eave, 0.058)],
            DARK,
            8,
        )
        self.boundary(x)

    def larger(self):
        floors = 3 if self.number in ("Block", "Wide") else 2
        count = 9 if self.number == "Block" else 4
        for j in range(count):
            x = self.x + (j + 0.5 - count / 2) * self.w / count
            if j == count // 2:
                self.portal(x, False)
            for i in range(int(j == count // 2), floors):
                self.light(x, 0.047, 0.761 + 2.575 * i, 1.291, 1.312)
        if self.number == "Block":
            for x in (-8.72, 0, 8.72):
                self.box(x, -0.121, -0.112, 0.398, 0.315, 7.813, HEATH, "brick")
            self.box(0, -0.093, 2.606, self.w, 0.203, 0.13, STONE)
            self.box(self.w / 9, -0.578, 2.354, 2.229, 1.399, 0.124, DARK)


def build(m, key):
    b = Northbrook(rows()[key], REGISTER[key])
    b.shell()
    if b.kind in ("block", "wide", "corner"):
        b.larger()
    else:
        b.front()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
