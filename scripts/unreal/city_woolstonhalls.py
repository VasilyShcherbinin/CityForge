"""Manor Road South and Crosshouse Hard. Heights relative to v2 ground."""

import json
from functools import cache
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import DARKGREY, IVORY, SLATE, TILE, WHITE, WOOD
from city_swiftplots import Plot as Hall
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/woolstonhalls.json").read_bytes())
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


class Plot(Hall):
    def pipe(self, x, y, h, colour=DARK):
        beam(self, (x, y, -0.628), (x, y, h), 0.056, colour, 7)
        for z in np.arange(0.33, h, 1.782):
            self.box(x, y, z, 0.14, 0.141, 0.051, colour, "paint")

    def bush(self, x, y, r, h):
        z = self.surface(x, y)
        self.box(x, y, z - 0.19, 0.092, 0.095, h * 0.721, WOOD, "paint")
        ring = np.linspace(0, 2 * pi, 9)
        rr = [
            (0.83 * r, 0.19),
            (0.96 * r, 0.474),
            (0.731 * r, 0.829),
            (0.27 * r, 0.991),
        ]
        for i, ((r0, a), (r1, b)) in enumerate(pairwise(rr)):
            for j, (u, v) in enumerate(pairwise(ring)):
                col = (64 + (j % 3) * 3 + i * 4, 84 + i * 6 + (j % 2) * 7, 42 + i * 7)
                self.poly(
                    [
                        (x + radius * cos(t), y + radius * sin(t), z + frac * h)
                        for t, radius, frac in (
                            (u, r0, a),
                            (v, r0, a),
                            (v, r1, b),
                            (u, r1, b),
                        )
                    ],
                    col,
                    "paint",
                )
        self.poly(
            [
                (x + rr[-1][0] * cos(u), y + rr[-1][0] * sin(u), z + 0.991 * h)
                for u in ring[:-1]
            ],
            (85, 111, 65),
            "paint",
        )

    def patrick(self):
        # Existing elevations EXT200 (2026), as distinct from the proposal.
        # The old northern extent is a tree strip, not a longer roof.
        for a, b, ridge, ht, slope in (
            (-12.212, -4.708, 7.413, 4.487, 0.338),
            (-4.708, 10.642, 7.281, 5.069, 0.336),
            (10.642, 20.42, 7.232, 4.373, 0.354),
        ):
            part = self.shape.intersection(sh.box(a, -1, b, 16))
            prism(self, part, -1.813, ht, GREY, "brick", 1, ridge, slope, TILE)
            for x in (max(a, -12.212), min(b, 20.252)):
                front = part.intersection(
                    sh.LineString(
                        [
                            (x + 0.002 if x == a else x - 0.002, -1),
                            (x + 0.002 if x == a else x - 0.002, 16),
                        ]
                    )
                )
                if front.is_empty:
                    continue
                for y in (front.bounds[1], front.bounds[3]):
                    beam(
                        self,
                        (x, ridge, ht + 0.034),
                        (x, y, ht - abs(y - ridge) * slope + 0.034),
                        0.074,
                        WHITE,
                        5,
                    )
        # West entry between the store wall and the lower office return.
        self.box(-6.035, 0.942, 0.019, 1.729, 0.341, 2.146, PINE, "paint")
        for x in (-6.432, -5.637):
            self.box(x, 0.717, -0.171, 0.772, 0.145, 2.221, (131, 44, 38), "paint")
            opening(self, x, -0.623, 1.327, 0.402, 0.544, 1, 1, IVORY)
        self.box(-6.039, 0.702, 1.008, 0.036, 0.124, 0.415, IVORY, "paint")
        porch = sh.box(-7.075, -0.771, -4.991, 0.874)
        prism(self, porch, 2.279, 2.958, WHITE, "paint", 0, -6.033, 0.431, TILE)
        self.box(-6.035, -0.147, 2.231, 0.28, 0.292, 0.052, IVORY, "paint")
        for x in (-6.929, -5.136):
            beam(self, (x, 0.819, 1.673), (x, -0.38, 2.291), 0.05, WHITE, 5)
        self.run(6)
        self.box(0, -0.048, 1.101, 0.765, 0.122, 0.726, BLUE, "paint")
        self.box(0, -0.123, 1.166, 0.651, 0.046, 0.594, WHITE, "paint")
        self.angles.pop()
        self.yard(-6.984, -5.093, -1.971, 0.655)
        self.pipe(-7.261, 0.79, 2.357)
        opening(self, -10.654, -0.831, 1.313, 1.128, 0.812, 2, 1, IVORY)
        self.box(-8.491, 0.765, 2.208, 7.499, 0.292, 0.134, WHITE, "paint")
        self.box(0.003, -0.128, 2.491, 9.512, 0.272, 0.155, WHITE, "paint")
        self.box(7.706, 1.411, 3.03, 5.869, 0.29, 0.137, WHITE, "paint")
        self.box(15.448, 1.429, 2.232, 9.561, 0.28, 0.154, WHITE, "paint")
        for x in (5.541, 8.026):
            opening(self, x, -1.496, 0.269, 0.578, 2.595, 1, 5, IRON)
        for x in (4.981, 6.843, 9.951):
            self.box(x, 1.437, -0.661, 0.394, 0.309, 3.67, GREY, "brick")
        for x in (11.771, 12.963, 14.614, 15.657, 16.701, 17.748, 18.781):
            opening(self, x, -1.478, 1.249, 0.572, 0.871, 1, 2, IRON)
        for x, y, r, h in (
            (5.092, 0.887, 0.365, 1.182),
            (6.191, 1.085, 0.279, 0.958),
            (10.611, 1.013, 0.45, 1.275),
        ):
            self.bush(x, y, r, h)
        # Eastern lights and school-side service door.
        self.run(0)
        for x in (-5.986, -4.947, -3.891, -2.819, -1.739):
            opening(self, x, 0.064, 1.212, 0.529, 0.932, 1, 2, IRON)
        for x in (3.351, 5.833, 7.666):
            opening(self, x, 0.059, 0.281, 0.534, 2.314, 1, 5, IRON)
        self.angles.pop()
        self.run(2)
        opening(self, 3.577, 0.079, 1.135, 0.621, 1.011, 1, 1, IRON)
        self.door(0.093, 0.942, 2.081, PINE, boards=False)
        self.angles.pop()
        self.run(10)
        self.door(0.098, 1.526, 2.113, PINE, boards=False, double=True)
        self.angles.pop()
        self.angles.append((-pi / 2, -12.212, 7.46))
        self.door(-3.295, 0.917, 2.021, PINE, boards=False)
        self.angles.pop()
        self.yard(-18.113, -12.211, 0.951, 14.23, (81, 99, 61), 0.046)
        for y in np.arange(1.311, 14.057, 1.322):
            self.box(-16.73, y, -0.931, 0.076, 0.077, 2.22, DARK, "paint")
        for z in (0.34, 1.151):
            self.box(-16.73, 7.596, z, 0.062, 13.191, 0.063, DARK, "paint")
        for x, y, r, h in (
            (-15.212, 6.882, 2.468, 6.183),
            (-14.903, 4.972, 1.342, 4.836),
            (-17.031, 7.813, 0.913, 3.417),
        ):
            self.bush(x, y, r, h)

    def oculus(self, x, z):
        # Recessed blind oculus and four projecting stone keys.
        for a, b in pairwise(np.linspace(0, 2 * pi, 37)):
            self.poly(
                [
                    (x, -0.089, z),
                    (x + 0.959 * cos(a), -0.089, z + 0.959 * sin(a)),
                    (x + 0.959 * cos(b), -0.089, z + 0.959 * sin(b)),
                ],
                IVORY,
                "stone",
            )
            for ri, ro, y, c in (
                (0.741, 0.952, -0.12, DARK),
                (0.948, 1.078, -0.16, LIME),
                (1.075, 1.246, -0.112, (96, 74, 53)),
                (1.241, 1.354, -0.145, LIME),
            ):
                if a > pi - 0.001 and ri > 1.071:
                    continue
                self.poly(
                    [
                        (x + r * cos(t), y, z + r * sin(t))
                        for t, r in ((a, ri), (a, ro), (b, ro), (b, ri))
                    ],
                    c,
                    "stone",
                )
        for side in (-1, 1):
            self.box(x + side * 0.916, -0.147, z, 0.371, 0.13, 0.104, LIME, "stone")
            self.box(
                x + side * 1.297, -0.1, z - 0.053, 0.215, 0.152, 0.092, LIME, "stone"
            )
        self.box(x, -0.132, z - 1.131, 0.161, 0.166, 0.412, LIME, "stone")
        self.poly(
            [
                (x - 0.093, -0.207, z + 0.701),
                (x + 0.093, -0.207, z + 0.701),
                (x + 0.194, -0.207, z + 1.449),
                (x - 0.194, -0.207, z + 1.449),
            ],
            IVORY,
            "stone",
        )
        self.box(x, -0.147, z + 1.369, 0.454, 0.179, 0.079, IVORY, "stone")

    def tablet(self, x, z):
        for i, (w, h) in enumerate(
            ((1.383, 1.425), (1.098, 1.519), (0.702, 1.606), (0.337, 1.7))
        ):
            self.box(x, -0.058 - i * 0.006, z, w, 0.211, h, LIME, "stone")
        self.box(x, -0.082, z - 0.066, 1.485, 0.343, 0.099, IVORY, "stone")
        logo(self, "CLAUSENTUM", x, 0.235, z + 0.216, 1.194, 0.179, PALE, IVORY)
        self.ring(x, -0.21, z + 0.851, 0.439, 0.503, IVORY, 24)
        # Relief wings are separate sections of stone, not a decal.
        for side in (-1, 1):
            for j in range(4):
                a = (x + side * (0.064 + j * 0.067), -0.203, z + 1.014 + 0.066 * sin(j))
                b = (x + side * (0.168 + j * 0.062), -0.214, z + 0.683 + j * 0.021)
                beam(self, a, b, 0.041, IVORY, 5)
            beam(
                self,
                (x, -0.223, z + 0.874),
                (x + 0.072 * side, -0.219, z + 0.64),
                0.045,
                IVORY,
                5,
            )
        beam(self, (x, -0.222, z + 0.76), (x, -0.222, z + 1.137), 0.092, IVORY, 7)
        self.box(x - 0.06, -0.222, z + 1.071, 0.227, 0.141, 0.08, WHITE, "stone")

    def clausentum(self):
        # Intersect the 4.5 m cross-ridge with the taller northern gable.
        tower = self.shape.intersection(sh.box(-10, -1, -0.235, 15.977))
        prism(
            self, tower, -1.46, self.high, RED, "brick", 0, self.peak, self.pitch, SLATE
        )
        centre = self.shape.intersection(sh.box(-0.235, 1.927, 8.844, 7.429))
        prism(self, centre, -1.474, 7.746, RED, "brick", 1, 4.428, 0.872, SLATE)
        right = sh.box(4.728, 0.032, 8.738, 4.768)
        prism(self, right, -1.499, 6.235, RED, "brick", roof=None)
        self.hip(4.728, 0.032, 8.738, 4.768, 6.235, 7.616, 1, SLATE)
        porch = sh.box(0.871, -0.179, 3.799, 2.224)
        prism(self, porch, -1.452, 4.228, RED, "brick", 0, 2.335, 0.299, SLATE)
        low = self.shape.intersection(sh.box(-10, 0, 15, 21.766)).difference(
            sh.union_all(
                [
                    sh.box(-10, -1, -0.235, 15.977),
                    sh.box(-0.235, 1.927, 8.844, 7.429),
                    right,
                    porch,
                ]
            )
        )
        prism(self, low.simplify(0.0018), -1.479, 3.198, RED, "brick", roof=DARKGREY)
        for x0, x1, peak, y, top, rise in (
            (-1.035, 4.494, 1.977, 21.766, 5.319, 0.537),
            (4.494, 8.891, 6.437, 11.344, 5.295, 0.716),
            (8.891, 12.149, 9.151, 20.333, 3.941, 0.368),
        ):
            p = self.shape.intersection(sh.box(x0, 7.429, x1, y))
            prism(self, p, 2.443, top, RED, "brick", 0, peak, rise, SLATE)
        back = self.shape.intersection(sh.box(-10, 21.766, 15, 33))
        prism(self, back, -1.483, 6.357, RED, "brick", 1, 26.467, 0.526, SLATE)
        for a, b, z in ((-8.731, -0.251, 3.951), (4.751, 8.725, 3.985)):
            for h, c in (
                (0.035, PALE),
                (0.32, RED),
                (0.739, PALE),
                (z, PALE),
                (z + 0.171, (97, 88, 72)),
                (z + 0.284, LIME),
            ):
                self.box((a + b) / 2, -0.074, h, b - a, 0.231, 0.109, c, "stone")
        # Blind roundel, carving and iron finial over the high gable.
        self.oculus(-4.391, 5.693)
        self.tablet(-4.413, 1.296)
        for ex in (-8.736, -0.258):
            beam(
                self,
                (-4.413, -0.06, 7.991),
                (ex, -0.06, 7.991 - abs(ex + 4.413) * self.pitch),
                0.099,
                PALE,
                5,
            )
        self.box(-4.411, 0, 7.71, 0.362, 0.331, 0.505, LIME, "stone")
        self.pole(-4.412, 0, 0.029, 8.208, 9.132, IRON, 7)
        for z, w in ((8.443, 0.211), (8.677, 0.359), (8.954, 0.135)):
            self.box(-4.414, 0.003, z, w, 0.058, 0.042, IRON, "paint")
        # Short centre entrance and upper return set well behind it.
        self.door(2.375, 0.922, 2.618, IVORY, depth=0.23, boards=False)
        self.box(2.375, -0.29, 2.713, 1.154, 0.16, 0.877, WHITE, "paint")
        for side in (-1, 1):
            beam(
                self,
                (2.335, -0.196, 4.221),
                (2.335 + side * 1.49, -0.196, 3.796),
                0.061,
                WHITE,
                5,
            )
        for x in (1.781, 3.957):
            opening(self, x, -1.845, 4.47, 0.691, 1.217, 1, 2, WHITE)
            self.box(x, 1.834, 5.713, 0.977, 0.18, 0.175, LIME, "stone")
        # Pale mullions framed by the darker old brick relieving arch.
        opening(self, 6.603, 0.084, 0.983, 1.583, 2.042, 3, 1, WHITE)
        for z in (2.351, 3.075):
            self.box(6.603, -0.167, z, 1.957, 0.216, 0.149, WHITE, "paint")
        for x in (6.004, 7.221):
            self.box(x, -0.211, 0.882, 0.053, 0.077, 2.228, IVORY, "paint")
        for j in range(-5, 6):
            self.box(
                6.603 + j * 0.146,
                -0.077,
                3.233 - 0.007 * j * j,
                0.139,
                0.154,
                0.276,
                (105, 85, 63),
                "brick",
            )
        opening(self, 6.649, 0.075, 4.558, 1.028, 1.745, 1, 2, WHITE)
        self.gable_panel(6.649, 0.158, 6.386, 1.883, 0.538, IVORY, WHITE)
        for x in (5.912, 7.412):
            self.box(x, -0.122, 5.704, 0.153, 0.22, 0.692, IVORY, "paint")
        self.pipe(0.141, -0.121, 3.657, IRON)
        self.pipe(4.819, -0.117, 4.321, IRON)
        logo(self, "NO PARKING", 5.376, 0.126, 1.901, 0.831, 0.32, WHITE, (156, 73, 53))
        for x in (5.611, 7.933):
            self.bush(x, -0.327, 0.297, 0.864)
        self.run(10)
        for x in (-4.021, -0.891, 2.251):
            opening(self, x, 0.111, 1.148, 1.394, 1.522, 2, 1, IVORY)
        self.angles.pop()
        self.run(9)
        for x in (-1.923, 1.377, 4.811):
            opening(self, x, 0.09, 1.187, 1.11, 1.343, 1, 1, IVORY)
        self.angles.pop()
        # Retain the corner timber screen within the original setback.
        for x in np.arange(8.853, 9.979, 0.148):
            self.box(x, 2.912, -0.65, 0.14, 0.104, 2.509, WOOD, "paint")
        for x in (8.918, 9.609):
            self.box(x, 2.343, -0.099, 0.548, 0.657, 1.084, (69, 97, 68), "paint")
            self.box(x, 2.343, 0.98, 0.609, 0.712, 0.073, (69, 88, 59), "paint")

    def enterprise(self):
        prism(
            self,
            self.shape,
            -1.317,
            self.high,
            IVORY,
            "paint",
            0,
            self.peak,
            self.pitch,
            ZINC,
        )
        for side in (-1, 1):
            end = -7.69 if side < 0 else 7.694
            h = self.high - abs(end - self.peak) * self.pitch
            beam(self, (self.peak, -0.07, self.high), (end, -0.07, h), 0.115, NAVY, 6)
            for y in np.arange(0.202, 7.625 if side < 0 else 12.69, 0.377):
                beam(
                    self,
                    (self.peak, y, self.high + 0.008),
                    (end, y, h + 0.008),
                    0.02,
                    (114, 129, 142),
                    5,
                )
        for x, w in (
            (-6.253, 0.778),
            (-3.462, 1.882),
            (-0.793, 1.573),
            (2.691, 1.267),
            (5.19, 1.295),
        ):
            opening(self, x, 0.076, 1.638, w, 0.924, 2 if w > 1.42 else 1, 1, NAVY)
        self.box(-0.053, -0.078, 4.483, 0.96, 0.192, 0.964, NAVY, "paint")
        for x in np.arange(-0.424, 0.432, 0.125):
            self.box(x, -0.19, 4.525, 0.039, 0.056, 0.886, DARKGREY, "paint")
        logo(self, "SSS", -1.461, 0.148, 3.49, 0.716, 0.257, IVORY, NAVY)
        logo(self, "ENTERPRISE", 0.417, 0.148, 3.49, 2.197, 0.274, IVORY, NAVY)
        for s in (-1, 1):
            beam(
                self,
                (-2.876, -0.109, 3.34),
                (-2.876 + s * 0.268, -0.109, 3.931),
                0.073,
                NAVY,
                5,
            )
            beam(
                self,
                (-2.876 + s * 0.268, -0.109, 3.931),
                (-2.876 + s * 0.301, -0.109, 3.623),
                0.067,
                NAVY,
                5,
            )
        self.box(-2.876, -0.101, 3.146, 0.102, 0.127, 1.107, NAVY, "paint")
        self.run(3)
        for x, w in ((-2.522, 0.52), (-1.495, 0.537), (0.819, 1.823)):
            opening(self, x, 0.072, 1.663, w, 0.725, 1 if w < 1 else 2, 1, NAVY)
        self.box(0, -0.073, 3.323, 7.699, 0.227, 0.319, NAVY, "paint")
        self.pipe(3.628, -0.116, 3.529, NAVY)
        self.angles.pop()
        self.run(5)
        for x in (-3.822, -1.623, 1.232, 4.268):
            opening(self, x, 0.061, 1.539, 1.296, 0.877, 2, 1, NAVY)
        self.box(0, -0.074, 3.154, 12.846, 0.169, 0.215, NAVY, "paint")
        self.angles.pop()
        self.run(0)
        self.door(0.476, 1.837, 2.242, NAVY, double=True)
        opening(self, -2.105, 0.109, 3.47, 1.308, 1.129, 2, 1, NAVY)
        self.angles.pop()
        # Field-side mast and halyard. Keep the street and hard clear.
        mx, my = -8.874, 4.778
        self.pole(mx, my, 0.058, -0.51, 8.029, IVORY, 8)
        beam(self, (mx, my - 1.629, 5.921), (mx, my + 1.631, 5.921), 0.033, IVORY, 5)
        for d in (-1.431, 1.433):
            beam(self, (mx, my + d, 5.931), (mx, my, 0.989), 0.012, DARKGREY, 5)
        self.box(0.019, -1.324, -0.919, 14.918, 0.196, 1.435, RED, "brick")
        for z in (0.847, 1.904):
            self.box(0.019, -1.308, z, 14.927, 0.079, 0.064, NAVY, "paint")
        for i, x in enumerate(np.linspace(-7.401, 7.392, 82)):
            self.box(
                x, -1.303, 0.486, 0.061, 0.055, 1.612 if i % 9 else 1.725, NAVY, "paint"
            )

    def generate(self):
        {"2064": self.patrick, "2191": self.clausentum, "2547": self.enterprise}[
            self.number
        ]()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
