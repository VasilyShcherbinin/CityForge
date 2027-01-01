"""St Mary's Road and the stone sanctuary on the Trinity Road return.

Plot-level OSM edges define the local frames. Distinct roof heights for
cellar terraces, later infill and the aisled church come from EA returns.
The evidence register preserves the conflicting source names of the church
and its neighbour. Only their measured profiles determine which mass rises.
"""

import json
from functools import lru_cache
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    CHARCOAL,
    CLAY,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    SLATE,
    TILES,
    WHITE,
)
from city_northam import BLACK
from city_northam import Plot as Terrace
from city_stmary import GREEN, IRON, WINE
from city_stmary import Plot as Shops
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

STUDY = Path("studies/city-pass/maryroad.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)
STONE = (148, 143, 128)
LIME = (190, 176, 154)
SHADE = (62, 64, 59)
SAND = (163, 144, 121)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    display = Shops.display
    band = Shops.band
    run = Shops.run

    def round_head(self, x, d, z, r, h, c=LIME):
        # Separate masonry arch, recessed fan and dark glazing.
        self.box(x, -d, z, 2 * r, 0.126, h, SHADE, "glass")
        for sign in (-1, 1):
            self.box(
                x + sign * (r + 0.081),
                -d - 0.026,
                z - 0.032,
                0.196,
                0.218,
                h + 0.069,
                c,
                "stone",
            )
            self.box(
                x + sign * (r + 0.105),
                -d - 0.057,
                z + h - 0.126,
                0.277,
                0.317,
                0.146,
                c,
                "stone",
            )
        self.box(x, -d - 0.028, z - 0.162, 2 * r + 0.532, 0.256, 0.174, c, "stone")
        arc = np.linspace(0, pi, 17)
        for a, b in pairwise(arc):
            self.poly(
                [
                    (x + radius * cos(t), -d - 0.226, z + h + radius * sin(t))
                    for t, radius in ((a, r), (a, r + 0.209), (b, r + 0.209), (b, r))
                ],
                c,
                "stone",
            )
            self.poly(
                [
                    (x, -d - 0.078, z + h),
                    (x + r * cos(a), -d - 0.078, z + h + r * sin(a)),
                    (x + r * cos(b), -d - 0.078, z + h + r * sin(b)),
                ],
                SHADE,
                "glass",
            )

    def rose(self, x, d, z):
        self.ring(x, -d, z, 0.717, 0.922, LIME, 32)
        for i in range(8):
            a = i * pi / 4
            b = a + pi / 4

            def pt(t, r, depth):
                return x + cos(t) * r, -depth, z + sin(t) * r

            self.poly(
                [
                    (x, -d + 0.017, z),
                    pt(a, 0.756, d - 0.017),
                    pt((a + b) * 0.5, 0.756, d - 0.017),
                    pt(b, 0.756, d - 0.017),
                ],
                CHARCOAL,
                "glass",
            )
            self.poly(
                [
                    pt(a - 0.174, 0.166, d + 0.01),
                    pt(a - 0.064, 0.736, d + 0.01),
                    pt(a + 0.064, 0.736, d + 0.01),
                    pt(a + 0.174, 0.166, d + 0.01),
                ],
                LIME,
                "stone",
            )
        self.ring(x, -d - 0.023, z, 0.096, 0.217, SAND, 16)

    def sanctuary(self):
        central = sh.box(-4.343, -1, 4.343, 26.708)
        tail = sh.box(-4.52, 26.708, 4.52, 38)
        long = self.shape.intersection(central)
        choir = self.shape.intersection(tail)
        aisles = self.shape.difference(central.union(tail))
        prism(self, long, -2.303, self.high, STONE, "stone", 0, 0, self.pitch, SLATE)
        prism(self, aisles, -2.339, 11.207, STONE, "stone", 0, 0, 0.619, SLATE)
        # Low hipped east end and faceted apse over its original curved outline.
        prism(self, choir, -2.303, 9.232, STONE, "stone", roof=None)
        for face in sh.get_parts(choir):
            path = sh.orient_polygons(face).exterior.coords
            for p, q in pairwise(path):
                if np.linalg.norm(np.subtract(p, q)) < 0.015:
                    continue
                self.poly(
                    [(*p, 9.232), (*q, 9.232), (0, 30.324, self.back)], SLATE, "tile"
                )
        self.box(0, 0, 14.942, 0.235, 0.236, 1.521, STONE, "stone")
        self.box(0, 0, 15.848, 0.907, 0.227, 0.201, STONE, "stone")
        self.rose(0, 0.123, 12.138)
        for sign in (-1, 1):
            self.round_head(sign * 1.106, 0.241, 8.018, 0.514, 2.046)
            self.box(sign * 1.106, -0.372, 8.062, 0.042, 0.076, 2.027, IRON)
            x = sign * 3.824
            self.box(x, -0.193, -0.317, 0.789, 0.638, 11.389, SAND, "stone")
            for z in (1.609, 7.421, 10.66):
                self.box(x, -0.264, z, 0.963, 0.692, 0.181, LIME, "stone")
        self.box(0, -0.261, 6.564, 5.418, 0.701, 0.262, LIME, "stone")
        self.box(0, -0.167, 6.201, 5.285, 0.529, 0.353, SAND, "stone")
        self.box(0, -0.229, 0.642, 4.996, 0.535, 5.594, LIME, "stone")
        self.round_head(0, 0.646, 1.48, 1.206, 2.339, SAND)
        for dx in (-1.63, 1.63):
            self.box(dx, -0.682, 1.398, 0.318, 0.335, 2.733, SAND, "stone")
            self.box(dx, -0.709, 3.717, 0.463, 0.451, 0.279, STONE, "stone")
        self.box(0, -0.729, 1.489, 2.026, 0.184, 2.464, (56, 49, 43), "paint")
        for dx in (-0.462, 0.462):
            opening(self, dx, 0.831, 1.858, 0.696, 1.644, 1, 1, CHARCOAL)
        for sign in (-1, 1):
            self.angles.append((sign * pi / 2, sign * 4.343, 12.766))
            for i in range(5):
                x = (i - 2) * 4.925
                self.round_head(x, 0.106, 8.857, 0.525, 1.447)
                self.box(x, -0.197, 8.941, 0.044, 0.047, 1.557, BLACK)
            for i in range(6):
                x = (i - 2.5) * 4.925
                self.box(x, -0.08, 8.164, 0.418, 0.366, 3.449, SAND, "stone")
                self.box(x, -0.132, 11.165, 0.468, 0.425, 0.424, LIME, "stone")
            self.box(0, -0.091, 11.524, 26.271, 0.231, 0.171, LIME, "stone")
            self.angles.pop()
            # Side aisle arches follow the two slightly divergent side walls.
            w = self.run(1 if sign > 0 else 19)
            for x in np.linspace(-w * 0.462, w * 0.462, 6):
                self.box(x, -0.143, -0.722, 0.457, 0.473, 6.148, SAND, "stone")
                self.box(x, -0.195, 5.277, 0.524, 0.625, 0.217, LIME, "stone")
            for x in np.linspace(-w * 0.371, w * 0.371, 5):
                self.round_head(x, 0.117, 2.574, 0.561, 1.642)
            self.angles.pop()
        # Sloped red walk from the gate. Side rail and dark boundary panels.
        g = self.surface(0, -8.251) + 0.118
        self.poly(
            [
                (-1.556, -8.251, g),
                (1.556, -8.251, g),
                (1.556, -0.635, 1.461),
                (-1.556, -0.635, 1.461),
            ],
            HEATH,
            "brick",
        )
        for s in (-1, 1):
            # Fascia and stone edge support the sloped path above the sloping lawn.
            x = 1.574 * s
            self.poly(
                [
                    (x, -8.251, g),
                    (x, -0.533, 1.469),
                    (x, -0.533, 0.322),
                    (x, -8.251, 0.322),
                ],
                ASH,
                "stone",
            )
            self.poly(
                [
                    (x, -8.251, g + 0.021),
                    (x, -0.533, 1.49),
                    (x - 0.199 * s, -0.533, 1.49),
                    (x - 0.199 * s, -8.251, g + 0.021),
                ],
                LIME,
                "stone",
            )
            for y in np.linspace(-8.23, -0.674, 9):
                top = g + (1.461 - g) * (y + 8.251) / 7.616
                self.box(s * 1.56, y, top - 0.14, 0.066, 0.071, 1.032, IRON, "paint")
            self.poly(
                [
                    (s * 1.56, -8.251, g + 0.882),
                    (s * 1.56, -0.611, 2.338),
                    (s * 1.56, -0.611, 2.414),
                    (s * 1.56, -8.251, g + 0.958),
                ],
                IRON,
                "paint",
            )
            self.rail(3.364 * s, 8.227, g - 0.364, 3.327, 1.554)

    def hall(self):
        w = self.width
        # The long hall has two different flat roofs behind the street range.
        self.box(0, -0.082, self.high - 0.412, w, 0.238, 0.418, ASH, "stone")
        self.box(0, -0.118, self.high - 0.054, w + 0.046, 0.35, 0.092, DARK, "paint")
        for x in np.linspace(-6.426, 6.406, 10):
            opening(self, x, 0.106, 4.122, 0.574, 1.181, 1, 1, FRAME)
            self.box(x, -0.231, 4.744, 0.593, 0.078, 0.057, FRAME, "paint")
        self.box(0, -0.071, 3.097, w, 0.177, 0.283, LIME, "stone")
        self.box(
            -w * 0.5 + 1.396, -0.037, -1, 2.792, 0.131, 4.097, (184, 171, 151), "stone"
        )
        for x in (-6.83, -5.312):
            opening(self, x, 0.157, 1.795, 0.546, 0.779, 1, 1, FRAME)
            self.box(x, -0.297, 2.379, 0.56, 0.059, 0.046, FRAME, "paint")
        for x in (-3.51, -0.918, 1.72, 4.176, 6.372):
            opening(
                self, x, 0.153, 2.621, 1.987 if x < 5 else 1.489, 0.298, 3, 1, WHITE
            )
        # End of the range facing the church court in the institutional view.
        self.run(1)
        opening(self, -0.118, 0.119, 4.217, 0.928, 1.189, 1, 1, FRAME)
        self.box(-0.118, -0.254, 4.859, 0.959, 0.055, 0.054, FRAME, "paint")
        self.angles.pop()
        # Projecting store with a metal shutter and recessed blue door, not a glazed arcade.
        self.box(w / 2 - 1.977, -0.55, -0.683, 3.954, 1.15, 3.805, STONE, "stone")
        self.box(w / 2 - 1.948, -0.537, 3.108, 4.136, 1.482, 0.329, ASH, "stone")
        self.box(w / 2 - 1.949, -0.538, 3.409, 4.161, 1.505, 0.071, CHARCOAL, "tile")
        self.box(w / 2 - 2.596, -1.166, 0.476, 2.364, 0.14, 2.605, CHARCOAL, "paint")
        for z in np.arange(0.774, 3.063, 0.109):
            self.box(w / 2 - 2.596, -1.24, z, 2.319, 0.047, 0.026, IRON, "paint")
        opening(self, w / 2 - 0.764, 1.217, 0.771, 0.969, 2.173, 1, 1, (38, 59, 96))
        self.box(
            w / 2 - 0.764, -1.354, 1.735, 1.004, 0.06, 0.155, (48, 73, 109), "paint"
        )

    def raised_pair(self):
        # Two houses of equal width, sharing a parapet but not a roof pitch.
        old = self.style == "keystone"
        w = self.width
        x, entry = (-0.611, 1.764) if old else (-0.565, 1.727)
        cap = 8.43 if old else 8.14
        self.box(
            0,
            0.093,
            self.eave - 0.17,
            w,
            0.215,
            cap - self.eave + 0.17,
            self.wall,
            "brick",
        )
        self.box(0, 0.067, cap, w, 0.283, 0.074, CHARCOAL, "stone")
        b = self.surface(entry, -1.59)
        door = b + 1.466
        # The same red brick extends down to the pavement only at No.143.
        if old:
            self.box(0, -0.025, b - 0.872, w, 0.09, 2.217, WHITE, "paint")
            self.box(0, -0.093, b + 1.29, w, 0.115, 0.10, IVORY, "stone")
            self.box(
                w * 0.5 - 0.056,
                -0.197,
                b - 0.42,
                0.085,
                0.113,
                cap - b + 0.243,
                WHITE,
                "paint",
            )
        opening(self, x, 0.116, b + 0.361, 1.07 if old else 1.694, 0.641, 1, 1, FRAME)
        # Lower sash taller than upper. Both have splayed flat heads.
        if old:
            for z, h in ((door + 0.616, 1.774), (cap - 2.428, 1.526)):
                opening(self, x, 0.081, z, 1.136, h, 1, 2, FRAME)
                top = z + h + 0.073
                self.poly(
                    [
                        (x + u, -0.174, top + v)
                        for u, v in (
                            (-0.672, 0),
                            (0.672, 0),
                            (0.792, 0.323),
                            (-0.792, 0.323),
                        )
                    ],
                    IVORY,
                    "stone",
                )
            self.base = door
            self.arch(entry, 0, HEATH)
            # White voussoirs above a brick jamb.
            for a, c in pairwise(np.linspace(0, pi, 17)):
                self.poly(
                    [
                        (entry + r * cos(t), -0.24, door + 1.939 + r * sin(t))
                        for t, r in ((a, 0.49), (a, 0.718), (c, 0.718), (c, 0.49))
                    ],
                    IVORY,
                    "stone",
                )
            self.door_leaf(entry, door, (59, 41, 36))
        else:
            for z in (door + 1.135, cap - 2.21):
                opening(self, x, 0.103, z, 1.664, 1.071, 3, 1, FRAME)
                self.box(x, -0.236, z + 0.83, 0.569, 0.061, 0.066, FRAME, "paint")
                self.box(x, -0.059, z + 1.291, 1.928, 0.145, 0.275, HEATH, "brick")
            self.door_leaf(entry, door, WHITE)
            opening(self, entry, 0.122, door + 2.014, 0.885, 0.34, 1, 1, WHITE)
            for a, c in pairwise(np.linspace(0, pi, 5)):
                self.poly(
                    [
                        (entry, -0.234, door + 1.421),
                        (entry + 0.417 * cos(a), -0.234, door + 1.421 + 0.417 * sin(a)),
                        (entry + 0.417 * cos(c), -0.234, door + 1.421 + 0.417 * sin(c)),
                    ],
                    SHADE,
                    "glass",
                )
                self.poly(
                    [
                        (entry + 0.038 * cos(a), -0.249, door + 1.421 + 0.038 * sin(a)),
                        (
                            entry + 0.413 * cos(a - 0.055),
                            -0.249,
                            door + 1.421 + 0.413 * sin(a - 0.055),
                        ),
                        (
                            entry + 0.413 * cos(a + 0.055),
                            -0.249,
                            door + 1.421 + 0.413 * sin(a + 0.055),
                        ),
                    ],
                    WHITE,
                    "paint",
                )
            for j, c in enumerate("143"):
                logo(
                    self,
                    c,
                    entry,
                    0.262,
                    door + 1.204 - 0.163 * j,
                    0.103,
                    0.128,
                    BLACK,
                    None,
                )
        riser = (door - b) / 7
        for i in range(7):
            d = 0.19 + 0.217 * i
            foot = self.surface(entry, -d) - 0.353
            top = door - i * riser
            self.box(
                entry,
                -d,
                foot,
                1.329,
                0.239,
                top - foot,
                ASH if old else (164, 75, 67),
                "stone",
            )
            self.box(entry, -d - 0.09, top - 0.052, 1.355, 0.097, 0.059, LIME, "stone")
            for u in (entry - 0.591, entry + 0.591):
                self.box(u, -d, top - 0.091, 0.032, 0.046, 0.951, IRON, "paint")
        for u in (entry - 0.591, entry + 0.591):
            self.poly(
                [
                    (u, -0.19, door + 0.894),
                    (u, -1.492, b + riser + 0.894),
                    (u, -1.492, b + riser + 0.831),
                    (u, -0.19, door + 0.831),
                ],
                IRON,
                "paint",
            )
        # Low retaining curb, continuous round-top loop panels over the light well.
        left, right = -w / 2 + 0.04, entry - 0.68
        sill = b + 0.168
        self.box(
            (left + right) / 2,
            -1.484,
            sill - 0.634,
            right - left,
            0.194,
            0.634,
            ASH,
            "stone",
        )
        for u in np.linspace(left + 0.081, right - 0.081, 13):
            for dx in (-0.094, 0.094):
                self.box(
                    u + dx, -1.474, sill - 0.037, 0.023, 0.037, 1.179, BLACK, "paint"
                )
            for a, c in pairwise(np.linspace(0, pi, 7)):
                self.poly(
                    [
                        (u + r * cos(t), -1.474, sill + 1.139 + r * sin(t))
                        for t, r in ((a, 0.082), (a, 0.108), (c, 0.108), (c, 0.082))
                    ],
                    BLACK,
                    "paint",
                )
        for z in (0.067, 1.089):
            self.box(
                (left + right) / 2,
                -1.482,
                sill + z,
                right - left,
                0.049,
                0.033,
                BLACK,
                "paint",
            )

    def home(self):
        b = self.base
        n = self.number
        w = self.width
        s = self.style
        entry = self.hand * (w * 0.5 - 0.823)
        x = -self.hand * 0.664
        self.box(0, -0.066, self.eave - 0.112, w, 0.216, 0.173, DARK, "paint")
        self.box(
            -w * 0.5 + 0.069,
            -0.117,
            b - 0.471,
            0.081,
            0.11,
            self.eave - b + 0.496,
            CHARCOAL,
            "paint",
        )
        if s == "canopy":
            for u in (-1.136, 1.136):
                opening(self, u, 0.126, b + 4.269, 1.291, 1.361, 2, 1, FRAME)
            self.box(0, -0.518, b + 2.577, w - 0.092, 1.193, 0.588, IVORY, "paint")
            self.box(0.568, -0.394, b - 0.247, 3.273, 0.828, 2.657, WHITE, "paint")
            opening(self, 0.561, 0.866, b + 0.694, 3.122, 1.599, 3, 1, FRAME)
            self.door_leaf(entry, b, WHITE, True)
            for u in (0.421, 1.022):
                g = self.surface(u, -1.311)
                self.box(
                    u,
                    -1.311,
                    g - 0.169,
                    0.525,
                    0.598,
                    1.114,
                    GREEN if u > 0.7 else WINE,
                    "paint",
                )
                self.box(u, -1.323, g + 0.898, 0.563, 0.649, 0.102, DARK, "paint")
            return
        if s == "modern":
            self.box(
                0, -0.225, b + 2.894, w, 0.557, self.eave - b - 2.895, CLAY, "brick"
            )
            self.box(0, -0.512, b + 2.821, w, 0.173, 0.156, CHARCOAL, "paint")
            opening(self, x, 0.579, b + 3.868, 1.566, 1.654, 1, 1, FRAME)
            self.door_leaf(entry, b, self.sign)
            opening(self, x, 0.109, b + 0.723, 1.49, 1.668, 1, 1, FRAME)
            for j in np.arange(-0.68, 0.74, 0.157):
                self.box(x + j, -0.258, b + 0.623, 0.027, 0.042, 1.915, IRON, "paint")
            if n == "20363":
                self.box(-0.574, -0.443, b - 0.246, 0.546, 0.578, 1.212, GREEN, "paint")
            return
        east = s in ("east", "canted")
        self.base = b + (0.996 if east else 0.769)
        self.arch(entry, 0, IVORY if east else HEATH)
        self.door_leaf(entry, self.base, self.sign, True)
        self.box(x, -0.088, b - 0.354, 1.733, 0.217, 0.841, CHARCOAL)
        if s == "canted":
            self.box(x, -0.552, b + 0.873, 1.641, 1.121, 2.477, IVORY, "paint")
            self.sash(x, self.eave - 2.341, 1.398, 1.656, FRAME, 2, 1)
            self.box(x, -0.157, self.eave - 0.991, 1.359, 0.053, 0.048, FRAME, "paint")
            self.box(x, -1.14, b + 1.283, 1.483, 0.132, 0.101, WHITE, "paint")
            self.box(x, -1.14, b + 3.244, 1.596, 0.134, 0.077, WHITE, "paint")
            self.box(x, -0.593, b - 0.823, 1.626, 1.111, 1.741, ASH, "stone")
            for u in (-0.564, 0.564):
                self.box(
                    entry + u,
                    -0.114,
                    self.base - 0.086,
                    0.146,
                    0.248,
                    2.251,
                    WHITE,
                    "stone",
                )
                self.box(
                    entry + u,
                    -0.133,
                    self.base + 2.037,
                    0.217,
                    0.286,
                    0.127,
                    IVORY,
                    "stone",
                )
            self.box(
                entry, -0.115, self.base + 2.568, 1.638, 0.334, 0.124, WHITE, "stone"
            )
            opening(self, x, 1.163, b + 1.386, 1.339, 1.776, 1, 2, FRAME)
            self.box(x, -0.616, b + 3.377, 1.873, 1.287, 0.173, ASH, "stone")
            for a in (-1, 1):
                self.angles.append((a * 1.074, x + a * 1.104, -0.579))
                self.box(0, 0, b + 0.873, 1.303, 0.123, 2.566, IVORY, "paint")
                opening(self, 0, 0.123, b + 1.391, 0.89, 1.753, 1, 2, FRAME)
                self.angles.pop()
        elif s == "west":
            for h in (b + 1.527, self.eave - 2.319):
                opening(
                    self,
                    x,
                    0.109,
                    h,
                    2.046,
                    1.231,
                    3,
                    1,
                    FRAME if self.sign in (WHITE, IVORY) else HEATH,
                )
                self.box(x, -0.114, h + 1.318, 2.418, 0.177, 0.169, HEATH, "brick")
                self.box(x, -0.221, h + 0.943, 0.704, 0.063, 0.049, DARK)
        else:
            for h in (b + 1.556, self.eave - 2.36):
                self.sash(
                    x,
                    h,
                    1.421,
                    1.798,
                    FRAME,
                    3 if s == "sash" else 1,
                    4 if s == "sash" else 2,
                )
        for i in range(5):
            d = 0.291 + 0.224 * i
            g = self.surface(entry, -d) - 0.194
            self.box(
                entry, -d, g, 1.224, 0.263, self.base - i * 0.184 - g, ASH, "stone"
            )
        if east:
            for a in (-1, 1):
                u = entry + a * 0.566
                for i in range(5):
                    self.box(
                        u,
                        -0.291 - 0.224 * i,
                        self.base - i * 0.184 - 0.061,
                        0.039,
                        0.043,
                        0.975,
                        IRON,
                        "paint",
                    )
                self.poly(
                    [
                        (u, -0.281, self.base + 0.923),
                        (u, -1.218, self.base + 0.153),
                        (u, -1.218, self.base + 0.099),
                        (u, -0.281, self.base + 0.869),
                    ],
                    IRON,
                    "paint",
                )
        self.rail(x, 1.394, b - 0.249, w - 1.719, 1.134)
        self.base = b

    def generate(self):
        if self.style == "church":
            self.sanctuary()
            return
        front = self.shape
        if self.cut:
            mask = sh.box(-37, -2, 37, self.cut)
            tail = front.difference(mask)
            front = front.intersection(mask)
            end = {
                "20355": 12.073,
                "20352": 11.861,
                "20375": 16.277,
                "20385": 17.644,
            }.get(self.number)
            if end:
                back = sh.box(-37, end, 37, 37)
                self.body(tail.intersection(back), 3.054)
                tail = tail.difference(back)
            if self.style == "hall":
                step = sh.box(-37, 23.646, 37, 39)
                self.body(tail.intersection(step), 3.729)
                tail = tail.difference(step)
            self.body(tail, self.back)
        prism(
            self,
            front,
            -1.752,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak if self.pitch else None,
            self.pitch,
            TILES if self.style == "modern" else SLATE,
        )
        if self.style == "hall":
            self.hall()
        elif self.style in ("keystone", "square"):
            self.raised_pair()
        elif self.style == "shop":
            self.display(0, self.width, self.sign, self.label, self.hand)
            self.sash(0, self.base + 3.616, 1.435, 1.156)
        else:
            self.home()


def build(m, key):
    plot = Plot(surveyed()[key], REGISTER[key])
    plot.generate()
    for role, parts in plot.parts.items():
        m.parts[role].extend(parts)
