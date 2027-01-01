"""College Road, Cheddar Close, Cooper's Lane and Tankerville Road. Heights relative to v2 ground."""

import json
from functools import cache
from math import pi
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, FRAME, IVORY, SLATE, TILE, WHITE
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/eastreturns.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RED = (137, 65, 46)
PALE = (166, 157, 133)
GREY = (154, 145, 129)
LIME = (189, 181, 157)
DARK = (52, 48, 43)
PINE = (41, 98, 69)
BLUE = (41, 93, 146)
IRON = (40, 43, 49)
GLASS = (86, 88, 87)
NAVY = (46, 57, 75)
ZINC = (92, 115, 138)


class Plot(Base):
    def small_pane(self, x, z, w, h, d=0.065, c=WHITE, split=1):
        opening(self, x, d, z, w, h, split, 1, c)
        self.box(x, -d - 0.117, z + h * 0.742, w, 0.037, 0.054, c, "paint")

    def pitch_cap(self, x, y, width, top, rise, d, c=SLATE):
        for sign in (-1, 1):
            a = x + sign * width / 2
            self.poly(
                [
                    (x, y, top),
                    (a, y, top - rise),
                    (a, y + d, top - rise),
                    (x, y + d, top),
                ],
                c,
                "tile",
            )
            beam(self, (a, y, top - rise), (x, y, top), 0.069, WHITE, 5)

    def college(self):
        # Recess the east side door off the passage, as in the rear photograph.
        # Survey returns over the outside 0.8 m of the v2 plan are ground.
        main = self.shape.intersection(sh.box(-4, 0.041, 1.517, 9.988))
        front = main.intersection(sh.box(-4, -1, 4, 2.137))
        prism(self, front, -1.62, 6.662, RED, "brick", 0, -0.528, 0.591, TILE)
        prism(
            self,
            main.difference(front),
            -1.624,
            7.646,
            RED,
            "brick",
            0,
            -2.524,
            0.558,
            TILE,
        )
        back = self.shape.intersection(sh.box(-4, 9.988, 0.806, 14.151))
        prism(self, back, -1.641, 6.932, RED, "brick", 0, -2.369, 0.501, TILE)
        self.yard(1.523, 2.248, 0.039, 10.144)
        self.box(-0.521, -0.08, -1.379, 3.246, 0.27, 6.972, (144, 67, 46), "brick")
        self.poly(
            [(-2.144, -0.215, 5.588), (1.102, -0.215, 5.588), (-0.521, -0.215, 6.631)],
            WHITE,
            "paint",
        )
        self.pitch_cap(-0.521, -0.359, 3.516, 6.738, 1.124, 1.591, TILE)
        for z in (2.908, 3.141):
            self.box(-0.521, -0.219, z, 3.248, 0.039, 0.099, (207, 169, 119), "brick")
        self.box(1.311, -0.014, 2.958, 0.412, 0.082, 0.132, (207, 169, 119), "brick")
        for x in (-1.291, 0.223):
            for z, w, h in ((0.778, 1.053, 1.806), (3.586, 0.99, 1.563)):
                self.small_pane(x, z, w, h, 0.274)
                self.box(
                    x, -0.305, z + h + 0.086, w + 0.267, 0.124, 0.144, IVORY, "stone"
                )
        logo(self, "59", 1.325, 0.088, 1.746, 0.348, 0.191, WHITE, IRON)
        self.angles.append((pi / 2, 1.513, 4.151))
        self.door(0.387, 0.877, 2.142, NAVY, boards=False)
        self.box(0.388, -0.278, 2.331, 1.359, 0.693, 0.079, SLATE, "paint")
        self.angles.pop()
        self.angles.append((pi, -0.724, 14.15))
        self.box(0, -0.036, -0.843, 3.041, 0.112, 3.554, IVORY, "paint")
        self.small_pane(0.128, 1.392, 1.748, 0.773, 0.14, WHITE, 3)
        self.small_pane(-0.269, 3.641, 0.844, 1.337)
        self.pipe(-1.358, -0.182, 5.331)
        self.angles.pop()

    def cheddar(self):
        right = self.number == "2320"
        w = self.width
        # The pair shares a continuous pale eave and a very shallow tiled ridge.
        low = self.shape.intersection(sh.box(-4, 8.111, 4, 14))
        main = self.shape.difference(low)
        brick = (164, 134, 94)
        prism(
            self, main, -1.489, self.high, brick, "brick", 1, 4.421, 0.368, (89, 83, 75)
        )
        if right:
            prism(self, low, -1.434, 2.623, brick, "brick", roof=SLATE)
        else:
            self.yard(-2.813, -1.339, 8.128, 12.726, (147, 124, 94))
        self.course(4.912, WHITE)
        self.box(0, -0.142, 4.913, w - 0.013, 0.18, 0.293, IVORY, "paint")
        self.course(5.227, SLATE, 0.994 * w, 0.155)
        if right:
            for x in (-1.497, 1.673):
                opening(self, x, 0.063, 3.453, 1.293, 1.196, 2, 1, WHITE)
            opening(self, 1.704, 0.065, 0.962, 1.269, 1.248, 2, 1, WHITE)
            self.door(-0.445, 0.866, 2.197, WHITE, boards=False)
            opening(self, -0.445, 0.199, 1.079, 0.612, 0.911, 1, 2, WHITE)
            self.box(-1.969, -0.573, -0.818, 1.901, 1.252, 1.632, brick, "brick")
            self.box(-1.954, -0.55, 0.794, 1.793, 1.136, 1.591, FRAME, "paint")
            self.box(-1.954, -0.604, 2.346, 1.969, 1.319, 0.173, DARKGREY, "paint")
            self.small_pane(-1.951, 0.927, 1.704, 1.249, 1.119, WHITE, 2)
            for s in (-1, 1):
                self.angles.append((s * pi / 2, -1.954 + s * 0.917, -0.539))
                opening(self, 0, 0.068, 0.956, 0.811, 1.206, 1, 2, WHITE)
                self.angles.pop()
            self.yard(-0.72, 0.245, -1.47, -0.122, (161, 142, 118), 0.11)
            logo(self, "21", 0.283, 0.117, 1.773, 0.317, 0.168, WHITE, IRON)
            self.pipe(2.703, -0.189, 5.145)
        else:
            for z in (0.613, 3.254):
                self.box(
                    -1.676,
                    -0.08,
                    z - 0.372,
                    1.49,
                    0.148,
                    0.64,
                    (118, 147, 137),
                    "paint",
                )
                self.small_pane(-1.676, z + 0.222, 1.398, 1.343, 0.137, WHITE, 2)
            self.small_pane(1.267, 3.612, 1.231, 1.017, 0.079, WHITE, 2)
            self.door(0.34, 0.846, 2.204, (42, 80, 137), boards=False)
            opening(self, 0.34, 0.185, 1.157, 0.693, 0.908, 1, 1, WHITE)
            opening(self, 1.796, 0.101, 0.957, 1.757, 1.168, 3, 1, WHITE)
            self.box(1.877, -0.997, -0.611, 1.869, 0.181, 1.291, brick, "brick")
            self.box(1.877, -1.003, 0.68, 1.943, 0.212, 0.074, PALE, "stone")
            for x in (1.419, 2.051):
                self.box(x, -0.546, 0.055, 0.526, 0.551, 1.008, PINE, "paint")
                self.box(x, -0.558, 1.059, 0.562, 0.584, 0.077, PINE, "paint")
                logo(self, "20", x, 0.836, 0.894, 0.379, 0.177, WHITE, None)
            self.pipe(-2.667, -0.148, 5.19)
        self.angles.append((pi, 0.0, 8.111))
        for x in (-1.124, 1.148):
            self.small_pane(x, 3.646, 1.296, 0.924, 0.045, WHITE, 2)
        self.angles.pop()

    def overcliff(self):
        front = self.shape.intersection(sh.box(-4.368, -1, 5, 4.778))
        prism(self, front, -1.678, 6.371, BRICK, "brick", 1, 2.513, 0.442, TILE)
        low = self.shape.intersection(sh.box(-6, 4.778, 6, 8))
        corner = self.shape.intersection(sh.box(-6, -1, -4.368, 4.778))
        prism(self, corner, -1.731, 2.676, WHITE, "paint", roof=DARKGREY)
        prism(self, low, -1.727, 2.676, WHITE, "paint", roof=DARKGREY)
        prism(
            self,
            low.intersection(sh.box(0.022, 4.774, 3.148, 10)),
            2.637,
            5.157,
            BRICK,
            "brick",
            1,
            4.713,
            0.457,
            TILE,
        )
        sage = (165, 189, 171)
        for x in (-2.333, 2.376):
            for z in (0.927, 3.571):
                self.small_pane(x, z, 1.512, 1.196, 0.086, sage, 2)
            self.pipe(x * 1.709, -0.127, 5.247)
        self.course(5.089, IVORY)
        self.box(0.027, -0.467, -1.247, 1.839, 0.986, 3.516, BRICK, "brick")
        self.poly(
            [(-0.893, -0.964, 2.225), (0.947, -0.964, 2.225), (0.027, -0.964, 2.837)],
            BRICK,
            "brick",
        )
        self.pitch_cap(0.027, -1.191, 2.121, 2.932, 0.725, 1.322, TILE)
        self.door(0.029, 0.986, 2.082, (74, 38, 36), depth=1.038, boards=False)
        self.box(0.054, -1.14, 0.765, 0.95, 0.052, 0.039, DARK, "paint")
        self.box(0.084, -1.145, 1.82, 0.131, 0.053, 0.125, PALE, "paint")
        self.box(-2.971, 2.664, 4.457, 0.494, 0.664, 2.965, RED, "brick")
        self.box(-2.971, 2.664, 7.418, 0.59, 0.732, 0.157, PALE, "stone")
        self.angles.append((pi, -0.442, 7.216))
        opening(self, 1.995, 0.09, 0.773, 1.657, 1.362, 2, 1, DARKGREY)
        self.door(-1.039, 0.873, 2.128, (84, 44, 42), boards=False)
        self.small_pane(-1.441, 2.954, 0.812, 0.913, 0.054, DARKGREY)
        self.angles.pop()

    def tankerville(self):
        # Hold the 1960s footprint. The 9 m ODN-relative block at the far east
        # gains a fourth storey over the lower ground. Front faces the road.
        stone = (167, 145, 113)
        cream = (215, 202, 168)
        maroon = (153, 67, 56)
        middle = self.shape.intersection(sh.box(4.37, -3, 43.501, 12))
        west = self.shape.intersection(sh.box(-9, -3, 4.37, 12))
        east = self.shape.intersection(sh.box(43.501, -3, 70, 12))
        gallery = middle.intersection(sh.box(8.88, 9.411, 38.934, 11.142))
        prism(self, middle, -3.231, 2.506, cream, "paint", roof=GREY)
        prism(self, middle.difference(gallery), 2.499, 4.967, cream, "paint", roof=None)
        prism(self, middle, 4.953, 7.936, cream, "paint", roof=DARKGREY)
        prism(self, west, -3.219, 10.942, stone, "brick", roof=DARKGREY)
        # Short stair plant above the joining bay.
        self.box(39.385, 4.768, 7.919, 6.984, 3.934, 2.054, stone, "brick")
        self.box(39.385, 4.768, 9.961, 7.151, 4.058, 0.136, SLATE, "paint")
        deck = east.intersection(sh.box(43.54, 5.605, 56.751, 8))
        prism(self, east, -3.218, 3.589, cream, "paint", roof=GREY)
        prism(self, east.difference(deck), 3.582, 6.001, cream, "paint", roof=None)
        prism(self, east, 5.996, 8.895, cream, "paint", roof=DARKGREY)
        self.angles.append((pi, 52.303, 6.891))
        self.box(0, -0.037, -2.817, 17.57, 0.118, 3.846, maroon, "paint")
        for z in (1.002, 3.541, 5.929):
            self.box(0, -0.107, z, 17.614, 0.271, 0.112, GREY, "stone")
        self.box(0, -0.067, 8.227, 17.607, 0.193, 0.654, stone, "brick")
        for i in range(5):
            x = -8.752 + i * 4.377
            self.box(x, -0.097, -2.624, 0.265, 0.294, 10.945, stone, "brick")
            if i == 4:
                continue
            mid = x + 2.188
            hand = 1 if i % 2 == 0 else -1
            for z in (1.718, 6.481):
                self.small_pane(mid, z, 2.426, 1.119, 0.071, WHITE, 3)
            self.small_pane(mid - hand * 0.587, -0.596, 1.918, 1.011, 0.135, WHITE, 3)
            self.door(
                mid + 1.337 * hand,
                0.837,
                0.722,
                WHITE,
                depth=0.147,
                boards=False,
                z=-1.667,
            )
            opening(self, mid + 1.244 * hand, 0.29, -0.451, 0.281, 0.944, 1, 1, WHITE)
            self.box(
                mid + 1.311 * hand, -0.216, 0.815, 1.294, 0.582, 0.081, cream, "paint"
            )
            if not i:
                self.small_pane(mid, 4.126, 2.372, 1.071, 0.075, WHITE, 3)
                continue
            self.door(
                mid + 0.77, 0.896, 5.618, WHITE, depth=-1.201, boards=False, z=3.591
            )
            opening(self, mid - 0.667, -1.189, 4.38, 1.413, 0.974, 2, 1, WHITE)
            for j in range(3):
                tone = (89, 162, 191) if (i + j) % 2 else (93, 144, 183)
                self.box(
                    mid + (j - 1) * 1.348,
                    -0.141,
                    3.774,
                    1.302,
                    0.069,
                    0.699,
                    tone,
                    "paint",
                )
            for x1 in np.linspace(mid - 2.034, mid + 2.036, 4):
                self.box(x1, -0.152, 3.617, 0.048, 0.065, 0.973, IVORY, "paint")
            for z in (3.697, 4.48, 4.599):
                self.box(mid, -0.152, z, 4.119, 0.066, 0.059, WHITE, "paint")
            if i == 1:
                for j in (-1, 1):
                    self.box(
                        mid - 1.792 + j * 0.219,
                        -0.228,
                        -0.846,
                        0.385,
                        0.271,
                        0.635,
                        WHITE,
                        "paint",
                    )
        self.angles.pop()
        # No. 55 looks east over an enclosed central access gallery.
        self.angles.append((pi, 23.916, 10.586))
        self.box(0, -0.087, -2.058, 39.055, 0.187, 4.518, maroon, "paint")
        self.box(0, -0.071, 7.377, 39.19, 0.242, 0.571, stone, "brick")
        for i in range(9):
            c = (i - 4) * 4.292
            hand = 1 if i % 2 else -1
            x = c + 1.323 * hand
            self.door(x, 0.864, 2.071, WHITE, 0.224, boards=False)
            self.small_pane(c - 0.671 * hand, 0.931, 1.984, 1.166, 0.192, WHITE, 3)
            self.small_pane(c, 5.744, 2.311, 1.141, 0.103, WHITE, 3)
            if 0 < i < 8:
                self.door(x, 0.887, 4.533, WHITE, -1.052, boards=False, z=2.492)
                opening(
                    self, c - 0.631 * hand, -1.052, 3.526, 1.673, 0.891, 2, 1, WHITE
                )
            self.box(c - 2.143, -0.196, -2.217, 0.258, 0.336, 9.642, stone, "brick")
        self.box(0, -0.176, 2.439, 39.034, 0.303, 0.173, GREY, "stone")
        self.box(0, -0.129, 2.581, 39.064, 0.184, 0.951, cream, "paint")
        self.box(0, -0.158, 3.531, 39.073, 0.211, 0.068, PALE, "stone")
        self.box(0, -0.167, 4.947, 39.018, 0.268, 0.118, GREY, "stone")
        for a in (-17.247, 17.198):
            self.small_pane(a, 3.076, 1.731, 1.195, 0.245, WHITE, 2)
        self.angles.pop()
        self.angles.append((0, 22.306, 1.279))
        for x in np.linspace(-15.652, 15.647, 8):
            for z in (0.866, 3.331, 5.81):
                self.small_pane(x, z, 2.286, 1.188, 0.067, WHITE, 3)
        self.angles.pop()
        self.angles.append((pi, 0, 9.072))
        self.box(-0.467, -0.052, -1.414, 7.583, 0.193, 11.791, BRICK, "brick")
        self.box(3.714, -0.216, -0.672, 1.478, 0.478, 9.948, PALE, "stone")
        for z in (4.162, 6.677, 9.343):
            opening(self, -0.522, 0.155, z, 2.664, 0.783, 3, 1, WHITE)
            if z < 9:
                opening(self, 3.737, 0.47, z, 0.986, 1.732, 1, 1, FRAME)
            self.box(-0.633, -0.137, z + 1.119, 7.272, 0.149, 0.077, stone, "brick")
        self.door(-1.167, 1.435, 2.112, BLUE, 0.193, True, False, z=-0.287)
        self.box(-2.931, -0.521, -0.623, 1.363, 0.998, 2.634, (62, 86, 68), "paint")
        for x in np.arange(-3.912, 3.76, 0.178):
            self.box(x, -1.041, -0.711, 0.029, 0.028, 2.504, PINE, "paint")
        for z in (0.452, 1.497, 1.782):
            self.box(-0.08, -1.042, z, 7.713, 0.043, 0.041, PINE, "paint")
        self.angles.pop()
        for i, (x, y, w, b) in enumerate(
            ((0, 0, 8.411, 0.139), (52.19, -1.386, 17.555, -1.548))
        ):
            for u in np.linspace(-w / 2 + 2, w / 2 - 2, 2 + 2 * i):
                for z in (b + 1.003, b + 3.433, b + 5.913, b + 8.366):
                    self.small_pane(x + u, z, 2.297, 1.113, 0.082 - y, WHITE, 3)
        for x in (46.104, 46.822, 47.565, 54.827, 55.641):
            self.bush(x, 7.481, 0.397, 0.742)
        self.angles.append((-pi / 2, -4.341, 4.495))
        for z in (1.872, 4.377, 6.841, 9.376):
            for x in (-1.977, 1.988):
                opening(self, x, 0.076, z, 2.037, 0.844, 3, 1, IVORY)
        self.angles.pop()

    def generate(self):
        {
            "0624": self.college,
            "2316": self.cheddar,
            "2320": self.cheddar,
            "1695": self.overcliff,
            "2572": self.tankerville,
        }[self.number]()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
