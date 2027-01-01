"""Hazel Road. Riverfront daylit sheds, slipway hangar, houses and workshops.
Measured profiles keep the lower south wing distinct from the main hangar.
All geometry is procedural, with photographs retained as evidence only.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, DARK, FRAME, IVORY, SLATE, TILES, WHITE
from city_northam import Plot as Terrace
from city_stmary import Plot as Street
from city_vosper import Plot as Quay
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/hazel.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
GREY = (151, 154, 151)
BLUE = (44, 80, 130)
NAVY = (52, 68, 86)
STRAW = (195, 181, 144)
RED = (142, 77, 48)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    run = Street.run
    balcony = Quay.balcony

    def shutter(self, x, w, h, c=GREY):
        b = self.base
        self.box(x, -0.192, b - 0.651, w + 0.311, 0.37, h + 0.748, NAVY, "paint")
        self.box(x, -0.333, b - 0.437, w, 0.126, h + 0.403, c, "paint")
        for z in np.arange(0.116, h, 0.186):
            self.box(
                x, -0.408, b + z, w, 0.045, 0.034, ASH if c == GREY else NAVY, "paint"
            )

    def griffon(self):
        # West gable opens directly to the slipway. Stop the infill short of
        # the water and form a deep, partly closed bay instead of a flat wall.
        wing = self.shape.intersection(sh.box(-35, -1, 35, 10.194))
        prism(self, wing, -2.314, 8.348, IVORY, "paint", 1, 9.524, 0.105, SLATE)
        hall = self.shape.difference(wing)
        for low, high in ((10.194, self.peak), (self.peak, 53)):
            roof = sh.orient_polygons(hall.intersection(sh.box(-35, low, 35, high)))

            def h(p):
                return self.high - abs(p[1] - self.peak) * self.pitch

            for a, b in pairwise(roof.exterior.coords):
                if max(a[0], b[0]) < -29 or a[1] == b[1] == self.peak:
                    continue
                self.poly(
                    [(*a, -2.269), (*b, -2.269), (*b, h(b)), (*a, h(a))], IVORY, "paint"
                )
            for t in sh.get_parts(sh.constrained_delaunay_triangles(roof)):
                self.poly(
                    [(*p, h(p)) for p in sh.orient_polygons(t).exterior.coords[:-1]],
                    GREY,
                    "tile",
                )
        self.angles.append((-np.pi / 2, -30.019, self.peak))
        b = self.base - 0.249
        L = self.peak - 50.658
        R = self.peak - 10.194

        def upper(x):
            return self.high - self.pitch * abs(x)

        for a, c in ((L, 0), (0, R)):
            self.poly(
                [(a, 0, 10.882), (c, 0, 10.882), (c, 0, upper(c)), (a, 0, upper(a))],
                WHITE,
                "paint",
            )
            self.poly(
                [
                    (a, -0.161, upper(a)),
                    (c, -0.161, upper(c)),
                    (c, -0.161, upper(c) - 0.221),
                    (a, -0.161, upper(a) - 0.221),
                ],
                FRAME,
                "paint",
            )
        # Outer piers and shadowed interior.
        for a, c in ((L, -16.226), (18.824, R)):
            self.box((a + c) / 2, 0.084, -1.423, c - a, 0.327, 12.356, WHITE, "paint")
        self.box(1.274, 7.266, -1.087, 35.38, 0.212, 12.651, (35, 39, 42), "paint")
        for x in (-16.239, 18.858):
            self.box(x, 3.61, -1.331, 0.232, 7.611, 12.571, NAVY, "paint")
        self.box(0.935, -0.234, 10.791, 36.219, 0.759, 0.478, FRAME, "paint")
        self.box(1.129, 3.682, 10.792, 35.256, 7.628, 0.193, DARK, "paint")
        for x in np.arange(-16.037, -2.977, 1.361):
            self.box(x + 0.494, 0.122, b, 1.359, 0.337, 10.921, IVORY, "paint")
            self.box(x + 0.494, -0.071, b, 1.358, 0.166, 2.741, BLUE, "paint")
            self.box(x - 0.161, -0.119, b, 0.076, 0.166, 10.942, GREY, "paint")
        self.box(
            -17.838, -0.214, b - 0.437, 1.628, 0.225, 2.913, (143, 54, 38), "paint"
        )
        logo(self, "GRIFFON", -4.864, 0.212, 14.285, 6.781, 1.482, NAVY, None)
        logo(self, "HOVERWORK", 3.301, 0.212, 14.285, 9.717, 1.553, BLUE, None)
        self.angles.pop()
        # South service wing. Rhythm of grey shutters flanking a blue door.
        for x, w, c in (
            (-23.019, 4.766, GREY),
            (-14.353, 7.419, BLUE),
            (-6.122, 4.255, GREY),
            (3.727, 5.61, NAVY),
            (16.363, 5.422, GREY),
        ):
            self.shutter(x, w, 4.538 if c == BLUE else 3.437, c)
            opening(self, x, 0.203, 5.233, w, 1.271, 4, 1, NAVY)
        for x in (-28.519, -2.723, 10.225, 22.116):
            self.door_leaf(x, self.base, FRAME)
        for x in np.arange(-29.786, 30, 0.923):
            self.box(x, -0.074, -0.446, 0.058, 0.166, 7.655, GREY, "paint")
        self.box(0, -0.158, 7.031, self.width, 0.383, 0.256, NAVY, "paint")
        self.box(-28.372, -0.814, 3.869, 3.286, 1.968, 0.209, NAVY, "paint")
        for i in range(18):
            self.box(
                -26.612 + i * 0.246,
                -1.114,
                3.721 - i * 0.222,
                0.28,
                1.323,
                0.169,
                NAVY,
                "paint",
            )
        for x in (-29.732, -27.041):
            self.box(x, -1.677, -1.203, 0.155, 0.166, 5.154, NAVY, "paint")

    def industrial(self):
        w = self.width
        b = self.base
        n = self.number
        front = self.shape
        if n == "56430":
            # A low flat shoulder abuts a longitudinal ridge.
            wing = front.intersection(sh.box(-30, -1, -2.224, 35))
            self.body(wing, 3.091)
            prism(
                self,
                front.difference(wing),
                -1.479,
                self.high,
                RED,
                "brick",
                0,
                self.peak,
                self.pitch,
                SLATE,
            )
            self.shutter(-4.238, 3.281, 2.224)
            self.door_leaf(0.156, b, DARK)
            self.sash(3.73, b + 0.801, 1.539, 1.286)
            for x in (0.174, 3.612):
                self.sash(x, b + 3.819, 1.417, 1.315)
            return
        axial = n in ("23885", "23887")
        c = IVORY if n in ("23887", "23888", "23885", "98731") else GREY
        prism(
            self,
            front,
            -2.269,
            self.high,
            c,
            "paint",
            0 if axial else 1,
            self.peak,
            self.pitch,
            SLATE,
        )
        h = self.high - self.pitch * (w * 0.5 if axial else self.peak)
        if n in ("54469", "23891", "23884"):
            count = 1 if w < 10 else 5
            for x in np.linspace(-w / 2, w / 2, 2 * count + 1)[1::2]:
                self.shutter(
                    x, min(w / count - 0.549, 3.329), min(h - b - 0.374, 2.619)
                )
            return
        doors = 1 if w < 17 else 2 if w < 23 else 3 if w < 29 else 4
        for j, x in enumerate(np.linspace(-w / 2, w / 2, 2 * doors + 1)[1::2]):
            wide = w / doors
            self.shutter(
                x - 0.127 * wide,
                min(5.163, wide * 0.521),
                min(h - b - 1.965, 4.232),
                BLUE if j == 1 else GREY,
            )
            self.door_leaf(x + wide * 0.27, b, BLUE if j == 0 else DARK)
            opening(self, x, 0.149, h - 1.486, wide * 0.673, 0.786, 4, 1, NAVY)
        for x in np.arange(-w / 2 + 0.177, w / 2, 0.734):
            self.box(x, -0.081, b - 0.428, 0.038, 0.188, h - b + 0.411, c, "paint")
        self.box(0, -0.164, h - 0.242, w, 0.276, 0.193, NAVY, "paint")
        # Openings and downpipes on long returns.
        for i in (1, 3):
            span = self.run(i)
            if span > 8:
                for x in np.linspace(
                    -span * 0.416, span * 0.416, max(2, round(span / 4.524))
                ):
                    opening(self, x, 0.155, h - 1.644, 2.727, 0.813, 3, 1, NAVY)
                    self.box(
                        x - 1.563, -0.11, -0.516, 0.064, 0.149, h + 0.401, NAVY, "paint"
                    )
            self.angles.pop()

    def pitched(self, x, w, z, depth, c, roof, high):
        l = x - w / 2
        r = x + w / 2
        self.poly([(l, -depth, z), (r, -depth, z), (x, -depth, z + high)], c, "paint")
        for q in (l, r):
            self.poly(
                [
                    (q, -depth, z),
                    (x, -depth, z + high),
                    (x, 2.281, z + high),
                    (q, 2.281, z),
                ],
                roof,
                "tile",
            )
            self.poly(
                [
                    (q, -depth - 0.094, z - 0.087),
                    (x, -depth - 0.094, z + high - 0.087),
                    (x, -depth - 0.094, z + high + 0.064),
                    (q, -depth - 0.094, z + 0.064),
                ],
                FRAME,
                "paint",
            )

    def bungalows(self):
        n = self.number
        h = self.hand
        w = self.width
        b = self.base
        x = -h * 1.489

        self.box(x, 0.867, 3.639, 2.104, 1.894, 1.663, IVORY, "paint")
        opening(self, x, 0.147, 3.823, 1.824, 1.31, 2, 1, DARK)
        self.box(x, 0.853, 5.244, 2.325, 2.101, 0.146, SLATE, "tile")
        if n == "23882":
            self.shutter(x, 2.733, 2.212)
        else:
            opening(self, x, 0.146, b + 1.044, 1.716, 1.173, 2, 1, DARK)
        opening(self, h * 1.259, 0.379, b + 0.013, 2.018, 2.184, 2, 1, DARK)
        self.box(h * 1.519, -0.417, b + 2.247, 3.164, 1.143, 0.135, DARK, "paint")
        if n != "23882":
            for d in (0.226, 0.794):
                self.box(
                    -h * 0.947,
                    -2.873,
                    b + d,
                    w - 0.218 - 1.895,
                    0.115,
                    0.156,
                    (138, 119, 98),
                    "paint",
                )
            for p in (-0.46, -0.17, 0.17):
                self.box(
                    h * w * p,
                    -2.873,
                    b - 0.719,
                    0.087,
                    0.122,
                    1.661,
                    (132, 115, 97),
                    "paint",
                )
        self.box(0, -0.097, 3.461, w, 0.239, 0.133, DARK, "paint")

    def hazel(self):
        n = self.number
        b = self.base
        w = self.width
        if n in ("23894", "23895"):
            h = self.hand
            if n == "23895":
                self.box(0, -0.083, b + 2.437, w, 0.211, 1.977, (138, 90, 65), "tile")
                for z in np.arange(2.477, 4.431, 0.214):
                    self.box(0, -0.208, b + z, w, 0.054, 0.028, (111, 77, 64), "paint")
            opening(self, -h * 0.891, 0.127, b + 0.961, 1.136, 1.106, 1, 1, FRAME)
            opening(self, -h * 0.946, 0.277, b + 3.06, 1.145, 1.199, 2, 1, FRAME)
            self.door_leaf(h * 1.586, b, IVORY, True)
            if n == "23894":
                opening(self, 1.473, 0.131, b + 3.083, 0.686, 1.16, 1, 1, FRAME)
                for j in range(12):
                    a, c = j * np.pi / 6, (j + 1) * np.pi / 6
                    self.poly(
                        [
                            (0.411, -0.125, b + 1.823),
                            (
                                0.411 + 0.122 * np.cos(a),
                                -0.125,
                                b + 1.823 + 0.122 * np.sin(a),
                            ),
                            (
                                0.411 + 0.122 * np.cos(c),
                                -0.125,
                                b + 1.823 + 0.122 * np.sin(c),
                            ),
                        ],
                        DARK,
                        "paint",
                    )
            self.box(0, -0.105, 4.728, w, 0.268, 0.156, FRAME, "paint")
            return
        h = self.hand
        tone = SLATE if h > 0 else ASH
        x = -0.671 * h
        if n == "23896":
            self.box(0, -0.054, b - 0.446, w, 0.176, 3.683, IVORY, "paint")
        for z in (1.084, 4.147):
            opening(
                self,
                x,
                0.183,
                b + z,
                1.574 if z < 2 else 1.317,
                1.719,
                2 if z < 2 else 1,
                2,
                FRAME,
            )
            self.box(x, -0.241, b + z + 1.821, 1.879, 0.221, 0.212, tone, "stone")
            self.box(x, -0.219, b + z - 0.131, 1.718, 0.244, 0.135, tone, "stone")
        self.box(
            x,
            0.332,
            b + 5.886,
            2.841,
            0.819,
            0.483,
            RED if n == "23896" else IVORY,
            self.role,
        )
        self.pitched(
            x, 2.968, b + 6.328, 0.102, RED if n == "23896" else IVORY, TILES, 1.379
        )
        self.box(
            h * (w / 2 - 0.654),
            -0.141,
            b - 0.247,
            1.057,
            0.023,
            2.328,
            IVORY if h > 0 else DARK,
            "paint",
        )
        if n == "23896":
            # Pale panel and short high light read against the cream render.
            entry = h * (w / 2 - 0.654)
            self.box(entry, -0.176, b - 0.206, 1.097, 0.112, 2.454, ASH, "paint")
            self.box(entry, -0.247, b - 0.136, 0.949, 0.094, 2.257, FRAME, "paint")
            opening(self, entry, 0.321, b + 0.926, 0.382, 0.484, 1, 1, FRAME)
            opening(self, entry, 0.321, b + 2.226, 0.848, 0.217, 1, 1, FRAME)
            self.box(
                entry + 0.318, -0.331, b + 0.912, 0.053, 0.085, 0.114, DARK, "paint"
            )
        else:
            self.door_leaf(h * (w / 2 - 0.654), b, DARK, True)
        self.box(
            h * (w / 2 - 0.654), -0.198, b + 2.324, 1.484, 0.161, 0.236, tone, "stone"
        )
        for p in (-0.482, 0.482):
            self.box(w * p, -0.142, b - 0.514, 0.073, 0.105, 6.821, DARK, "paint")

    def modern(self):
        b = self.base + 0.813
        w = self.width
        for x in (-4.543, -0.421, 4.314):
            self.box(x, 1.523, 6.531, 2.453, 2.112, 1.771, FRAME, "paint")
            opening(self, x, -0.387, 6.751, 2.146, 1.314, 3, 1, FRAME)
            if x < 1:
                self.pitched(x, 2.541, 8.276, -0.352, IVORY, TILES, 1.261)
            else:
                self.box(x, 1.427, 8.273, 2.743, 2.472, 0.148, DARK, "paint")
            opening(self, x, 0.136, b + 0.686, 1.381, 1.428, 3, 1, FRAME)
            opening(
                self,
                x,
                0.174,
                b + 2.872,
                2.458 if x < 1 else 1.842,
                2.206,
                4 if x < 1 else 2,
                1,
                FRAME,
            )
            if x < 1:
                self.rail(x, 0.273, b + 2.82, 2.521, 1.091)
            else:
                self.balcony(x - 0.919, b + 2.859, 1.253, True)
                self.balcony(x + 0.566, b + 2.859, 1.253, True)
            self.rail(x, 1.47, self.base - 0.499, 1.926, 1.229)
        for x in (-3.151, -1.949, 2.785):
            self.door_leaf(x, b, FRAME, True)
            for i in range(5):
                self.box(
                    x,
                    -0.328 - i * 0.213,
                    b - 1.374,
                    1.097,
                    0.261,
                    1.402 - i * 0.18,
                    ASH,
                    "stone",
                )
        self.box(0, -0.083, 6.291, w, 0.297, 0.188, DARK, "paint")

    def mould_loft(self):
        # 12 Hazel Road. Spitfire Makers plaque 17, September 2025.
        buff = (195, 153, 107)
        rib = (165, 161, 146)
        panel = (211, 204, 181)
        cap = (70, 78, 81)
        metal = (158, 164, 165)
        iris = (36, 76, 135)
        sill = 2.446
        prism(self, self.shape, -1.472, sill, buff, "brick", roof=cap)
        prism(
            self,
            self.shape,
            sill,
            self.high,
            panel,
            "paint",
            0,
            self.peak,
            self.pitch,
            cap,
        )

        def roof(x):
            return self.high - abs(x - self.peak) * self.pitch

        for x in np.arange(-8.479, 8.525, 0.173):
            self.box(x, -0.031, sill, 0.048, 0.072, 7.033 - sill, rib, "paint")
        for x in (-8.476, 8.465):
            self.box(x, -0.063, -0.952, 0.128, 0.144, 8.268, cap, "paint")
        self.box(0, -0.068, sill - 0.077, 17.181, 0.168, 0.098, NAVY, "paint")
        # Dark gable cap and the ventilation reveal above the high lights.
        left = (-8.553, -0.084, roof(-8.553))
        apex = (self.peak, -0.084, self.high)
        right = (8.551, -0.084, roof(8.551))
        self.poly(
            [(-8.53, -0.078, 7.013), (8.533, -0.078, 7.013), right, apex, left],
            cap,
            "paint",
        )
        for p, q in ((left, apex), (apex, right)):
            beam(self, p, q, 0.087, metal, 6)
        for i, x in enumerate((-5.693, -1.952, 1.922, 5.747)):
            opening(self, x, 0.082, 0.681, 1.721, 1.45, 2, 1, WHITE)
            self.box(x, -0.188, 1.738, 1.722, 0.066, 0.068, WHITE, "paint")
            self.box(x, -0.214, 1.818, 1.632, 0.022, 0.021, (209, 205, 68), "paint")
            if i < 2:
                logo(self, "DOYLE", x - 0.416, 0.216, 1.957, 0.738, 0.122, WHITE, None)
            opening(self, x, 0.106, 4.379, 1.855, 1.802, 2, 1, WHITE)
            self.box(x, -0.217, 5.678, 1.883, 0.057, 0.055, WHITE, "paint")

        # Circular blue plaque to the left of the north-west window.
        def disc(x, z, d, r, c):
            beam(self, (x, -d + 0.058, z), (x, -d, z), r, c, 36)

        x = -7.626
        disc(x, 1.879, 0.124, 0.328, IVORY)
        disc(x, 1.879, 0.149, 0.309, iris)
        logo(self, "THE SPITFIRE MAKERS", x, 0.153, 2.014, 0.587, 0.058, WHITE, None)
        for j in np.linspace(1.748, 1.94, 8):
            self.box(
                x,
                -0.154,
                j,
                0.38 + 0.059 * np.cos(j * 26),
                0.011,
                0.009,
                (141, 170, 200),
                "paint",
            )
        # The upper dark panel carries a round light badge. No invented wording.
        self.box(-5.388, -0.153, 2.621, 2.758, 0.146, 1.433, (58, 62, 73), "paint")
        disc(-5.386, 3.343, 0.277, 0.571, IVORY)
        disc(-5.386, 3.343, 0.295, 0.542, cap)
        # Raised yellow sail above the DOYLE name between the centre lights.
        x = -0.03
        self.box(x, -0.189, 0.922, 1.638, 0.193, 2.133, (37, 44, 59), "paint")
        self.box(x, -0.327, 1.073, 1.433, 0.044, 0.462, IVORY, "paint")
        logo(self, "DOYLE", x, 0.358, 1.299, 1.44, 0.296, NAVY, None)
        disc(x, 2.253, 0.335, 0.634, WHITE)
        disc(x, 2.253, 0.354, 0.575, (222, 196, 38))
        self.poly(
            [
                (x - 0.496, -0.381, 1.743),
                (x + 0.318, -0.381, 1.743),
                (x + 0.281, -0.381, 3.042),
            ],
            WHITE,
            "paint",
        )
        self.poly(
            [
                (x - 0.314, -0.389, 1.801),
                (x + 0.221, -0.389, 1.801),
                (x + 0.203, -0.389, 2.748),
            ],
            NAVY,
            "paint",
        )
        # Side entrance off the rowing-club court and high level daylighting.
        for edge in (1, 3):
            w = self.run(edge)
            self.box(0, -0.052, sill - 0.081, w, 0.129, 0.123, cap, "paint")
            self.box(0, -0.061, 7.351, w, 0.185, 0.148, NAVY, "paint")
            for x in np.arange(-18.619, 18.691, 0.236):
                self.box(x, -0.015, sill, 0.046, 0.054, 4.929, rib, "paint")
            for x in (-15.138, -10.462, -4.731, 1.152, 7.772, 14.663):
                opening(self, x, 0.075, 4.638, 1.997, 1.786, 2, 2, IVORY)
            if edge == 3:
                self.box(14.708, -0.071, -0.831, 2.103, 0.211, 2.989, IVORY, "paint")
                opening(self, 14.708, 0.198, 0.161, 1.867, 1.881, 2, 2, WHITE)
                self.box(14.708, -0.265, 2.228, 2.367, 0.595, 0.132, NAVY, "paint")
                opening(self, 16.825, 0.069, 0.641, 1.462, 1.457, 2, 2, IVORY)
            self.angles.pop()
        self.run(2)
        for x in (-5.261, 0, 5.271):
            opening(self, x, 0.091, 4.565, 1.958, 1.683, 2, 2, IVORY)
        self.angles.pop()

    def generate(self):
        n = self.number
        if n == "23885":
            self.mould_loft()
            return
        if n == "23895":
            self.wall = (219, 186, 100)
        if n == "23894":
            self.wall = (169, 194, 153)
        if self.style == "bungalow":
            self.wall = (201, 181, 147)
        if self.style == "hangar":
            self.griffon()
            return
        if self.style == "shed":
            self.industrial()
            return
        mask = sh.box(-40, self.back, 40, self.cut)
        body = self.shape.intersection(mask)
        # Side and rear steps under the ridge. A thin apron follows the low
        # returns beyond the modern block, rather than extruding them to eaves.
        if n == "23898":
            cornercut = sh.box(4.159, 7.912, 35, 18.98)
            body = body.difference(cornercut)
        tail = self.shape.difference(body).intersection(
            sh.box(-40, self.cut - 0.002, 40, 40)
        )
        if n == "23896":
            # The east return shares a nearly collinear boundary with the
            # front body. A direct cut avoids retracing its two-millimetre lip.
            tail = self.shape.intersection(sh.box(-40, self.cut, 40, 40))
        if tail.area > 0.04:
            low = {
                "23894": 2.974,
                "23895": 2.786,
                "23896": 6.509,
                "23897": 2.762,
                "23898": 0.657,
            }.get(n)
            if low:
                self.body(tail, low)
        if n == "23898":
            paved = self.shape.intersection(cornercut).intersection(
                sh.box(-40, 0, 40, self.cut)
            )
            self.body(paved, 0.927)
        prism(
            self,
            body,
            -1.712,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            TILES if n.startswith("2389") else SLATE,
        )
        self.angles.append((0, 0, self.back))
        self.base = self.surface(0, -0.063 + self.back) + 0.121
        if self.style == "modern":
            self.modern()
        elif self.style == "bungalow":
            self.bungalows()
        elif self.style == "cottage":
            self.hazel()
        else:
            self.door_leaf(0, self.base, DARK, True)
            for p in (-5.312, -2.277, 2.274, 5.312):
                opening(self, p, 0.128, self.base + 0.918, 1.579, 1.617, 2, 1, FRAME)
                opening(self, p, 0.122, self.base + 3.919, 1.565, 1.529, 2, 1, FRAME)
        self.angles.pop()
        if self.style == "modern":
            self.paving(sh.box(-5.756, -1.579, 5.636, 0.031))


def build(m, key):
    if REGISTER[key].get("record") == 3080:
        from city_merlin import place

        place(m, REGISTER[key], surveyed()[key]["outline"][0])
        return
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
