"""Bugle Street and Merchants Walk. Local x runs along the selected survey edge.

Mayflower Court occupies two records. Their common pitched roof, oval stair
and ground passage use the surveyed western range and the eastern pavement.
Street photographs and park views are itemised in the study register.
"""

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

REGISTER = json.loads(Path("studies/city-pass/buglemews.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
CREAM = (217, 199, 171)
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


class Walk(Row):
    def oriel(self, x, z, w, h, d, wood, inside=False):
        # Glazed returns on the projecting timber boxes.
        self.box(x, -d / 2, z - 0.137, w, d + 0.054, h + 0.228, wood, "paint")
        self.box(x, -d / 2, z + h + 0.058, w + 0.105, d + 0.166, 0.106, BROWN, "paint")
        self.box(x, -d / 2, z - 0.182, w + 0.086, d + 0.137, 0.083, BROWN, "paint")
        self.light(x, z, w - 0.049, h, d + 0.061, wood, 2 if w > 1.523 else 1)
        if inside:
            self.panel(x, d + 0.133, z + h * 0.26, w - 0.097, 0.061, wood)
        for s in (-1, 1):
            self.angles.append((s * math.pi * 0.5, x + s * w * 0.5, -d * 0.5))
            self.light(0, z + 0.032, d - 0.057, h - 0.084, 0.046, wood, 1)
            self.angles.pop()

    def plank(self, x, d, z, w, h, col):
        self.box(x, -d * 0.5, z, w, d + 0.018, h, col, "paint")
        for k in np.arange(z + 0.057, z + h - 0.019, 0.113):
            self.panel(x, d + 0.022, k, w, 0.013, BROWN)

    def oval(self, x, z):
        # Tall stair lights with segmental brickwork at both ends.
        self.panel(x, 0.072, z - 0.472, 0.873, 0.944, (60, 71, 72), "glass")
        for s in (-1, 1):
            self.box(
                x + 0.514 * s, -0.068, z - 0.481, 0.179, 0.102, 0.962, STOCK, "brick"
            )
            self.panel(x + 0.409 * s, 0.129, z - 0.472, 0.061, 0.948, TEAK)
            for a, b in pairwise(np.linspace(0, math.pi, 15)):

                def point(t, r, d, s=s):
                    return (x + math.cos(t) * r, -d, z + s * (0.472 + math.sin(t) * r))

                self.poly(
                    [
                        point(a, 0.449, 0.114),
                        point(a, 0.637, 0.114),
                        point(b - 0.016, 0.637, 0.114),
                        point(b - 0.016, 0.449, 0.114),
                    ][::s],
                    STOCK,
                    "brick",
                )
                self.poly(
                    [
                        point(a, 0.388, 0.133),
                        point(a, 0.454, 0.133),
                        point(b, 0.454, 0.133),
                        point(b, 0.388, 0.133),
                    ][::s],
                    TEAK,
                    "paint",
                )
                self.poly(
                    [
                        (x, -0.076, z + s * 0.472),
                        point(a, 0.392, 0.076),
                        point(b, 0.392, 0.076),
                    ][::s],
                    (61, 74, 76),
                    "glass",
                )
        for t in (-0.524, 0, 0.524):
            self.panel(x, 0.139, z + t, 0.867, 0.047, BROWN)

    def portal(self, x, w, cap, r, d):
        # Flat head and radiused springing on the two corners.
        self.box(x, -d, cap, w - 2 * r, 0.167, 0.233, SAND, "brick")
        for s in (-1, 1):
            centre = x + s * (w * 0.5 - r)
            for a, b in pairwise(np.linspace(0, math.pi * 0.5, 9)):

                def arc(t, rr, y, s=s, centre=centre):
                    return (
                        centre + s * math.cos(t) * rr,
                        y,
                        cap - r + math.sin(t) * rr,
                    )

                self.poly(
                    [
                        arc(a, r, -d - 0.086),
                        arc(a, r + 0.212, -d - 0.086),
                        arc(b - 0.015, r + 0.212, -d - 0.086),
                        arc(b - 0.015, r, -d - 0.086),
                    ][::s],
                    SAND,
                    "brick",
                )
                self.poly(
                    [
                        arc(a, r, -d - 0.086),
                        arc(b, r, -d - 0.086),
                        arc(b, r, -d + 0.279),
                        arc(a, r, -d + 0.279),
                    ][::-s],
                    STOCK,
                    "brick",
                )
                self.poly(
                    [(x + s * w * 0.5, -d, cap), arc(a, r, -d), arc(b, r, -d)][::-s],
                    STOCK,
                    "brick",
                )

    def balcony(self, x, y, z, w):
        self.box(x, y + 0.563, z - 0.154, w, 1.241, 0.184, CREAM, "paint")
        self.panel(x, -y + 0.126, z + 0.033, w - 0.157, 0.964, (138, 150, 148), "glass")
        for t in np.linspace(-0.481, 0.481, max(3, round(w / 1.65) + 1)):
            self.box(x + t * w, y - 0.119, z, 0.041, 0.045, 1.092, BROWN, "paint")
        for u in (0.034, 1.014):
            self.box(x, y - 0.123, z + u, w, 0.057, 0.056, BROWN, "paint")

    def mayflower(self):
        south = self.n == "1743"
        w = 8.109 if south else 7.471
        # Heights meet at the party line despite the street gradient.
        course = 3.032 if south else 2.772
        toprel = 8.244 if south else 7.984
        cap = course - 0.398
        plan = self.plan
        if south:
            slot = sh.box(3.455, -0.11, 5.37, 13.45)
            base = plan - slot
            self.box(
                4.412, 6.536, cap - 0.021, 1.918, 13.048, 0.182, (104, 97, 76), "paint"
            )
            self.portal(4.4125, 1.915, cap, 0.389, 0.057)
            self.angles.append((math.pi, 0, 13.023))
            self.portal(-4.4125, 1.915, cap, 0.337, 0.042)
            self.angles.pop()
            self.light(1.521, 1.448, 1.177, 1.086, 0.116, BROWN, 1)
            self.box(1.527, -0.14, 2.536, 1.371, 0.329, 0.112, BROWN, "paint")
            # Exposed return and short stair link. Shade the recess between fins.
            self.panel(6.926, 0.064, -0.721, 2.278, 7.381, CREAM, "brick")
            self.box(6.926, -0.157, 6.638, 2.399, 0.41, 0.168, BROWN, "paint")
            self.oval(6.926, 2.817)
            self.oval(6.926, 5.241)
            logo(self, "MAYFLOWER COURT", 6.926, 0.169, 4.031, 1.706, 0.161, TEAK, None)
            for x in (5.656, 8.003):
                self.box(x, -0.127, -0.537, 0.277, 0.436, 9.376, STOCK, "brick")
                self.box(x, -0.204, 8.765, 0.299, 0.649, 0.116, SAND, "brick")
                self.pole(x - 0.216, -0.119, 0.046, -0.446, 8.282, INK, 7)
            self.box(5.166, -0.183, 7.287, 0.186, 0.176, 0.193, (152, 47, 34), "paint")
            self.box(0.029, -0.466, -0.615, 0.223, 1.002, 2.819, STOCK, "brick")
            self.box(0.029, -0.471, 2.199, 0.252, 1.035, 0.079, PITCH, "paint")
        else:
            base = plan
            # A shut grille separates the parking deck from the public road.
            self.panel(4.961, 0.073, -0.407, 3.653, cap + 0.409, (46, 42, 38))
            self.portal(4.961, 3.653, cap, 0.478, 0.129)
            for x in np.linspace(3.171, 6.747, 32):
                self.panel(x, 0.142, -0.143, 0.025, cap - 0.099, TEAK)
            for z in (0.418, 1.244, 2.026):
                self.panel(4.961, 0.154, z, 3.577, 0.038, BROWN)
            self.panel(4.964, 0.184, 0, 0.059, cap - 0.041, TEAK)
            self.panel(4.895, 0.141, cap + 0.252, 0.972, 0.184, PALE)
            self.panel(1.922, 0.076, -0.262, 0.836, cap - 0.138, INK)
            self.portal(1.922, 0.836, cap, 0.413, 0.128)
            for x in np.linspace(1.538, 2.317, 8):
                self.panel(x, 0.16, -0.181, 0.023, cap - 0.196, TEAK)
            self.panel(1.922, 0.175, 1.246, 0.552, 0.479, WHITE)
            self.panel(1.922, 0.184, 1.373, 0.234, 0.196, SLATE)
        prism(self, base, -0.74, cap, STOCK, "brick", roof=None)
        prism(self, plan, cap - 0.011, course, STOCK, "brick", roof=None)
        if south:
            stair = plan.intersection(sh.box(5.673, -0.12, 7.964, 5.429))
            prism(
                self,
                stair,
                course - 0.005,
                9.712,
                CREAM,
                "brick",
                axis=1,
                ridge=5.561,
                rise=0.531,
                roof=PITCH,
            )
            plan = plan - stair
        prism(
            self,
            plan,
            course - 0.005,
            self.h,
            CREAM,
            "brick",
            axis=1,
            ridge=7.282 if south else 7.151,
            rise=0.405,
            roof=PITCH,
        )
        left, right = (0.072, 5.537) if south else (0.116, w - 0.155)
        self.box(
            (left + right) / 2,
            -0.082,
            toprel - 0.199,
            right - left,
            0.223,
            0.143,
            BROWN,
            "paint",
        )
        edge = 0.087 if south else w - 0.122
        self.box(edge, -0.143, -0.683, 0.255, 0.459, toprel + 1.046, STOCK, "brick")
        self.pole(
            edge + (0.214 if south else -0.228), -0.127, 0.054, -0.321, toprel, INK, 8
        )
        for x in (1.232, 4.129) if south else (2.307, 5.413):
            self.oriel(x, course + 0.977, 1.401, 1.535, 0.65, TEAK, True)
            self.plank(x, 0.652, course + 2.537, 1.394, 1.124, TEAK)
            self.oriel(x, course + 3.696, 1.411, 1.438, 0.653, TEAK, True)
        self.angles.append((math.pi, w, 12.99))
        if south:
            self.box(6.802, 0.407, 3.801, 2.423, 1.067, 5.068, TEAK, "paint")
            self.light(6.809, 4.362, 2.201, 1.668, 0.221, BROWN)
            self.light(6.809, 6.397, 2.201, 2.011, 0.221, BROWN)
            self.light(1.349, 3.991, 2.54, 1.714, 0.101, BROWN)
            self.light(1.349, 6.318, 2.54, 2.002, 0.101, BROWN)
            self.balcony(1.373, -0.812, 6.238, 2.647)
        else:
            for z in (3.745, 6.172):
                self.light(1.966, z + 0.493, 1.631, 1.449, 0.091, BROWN)
                self.light(5.281, z + 0.021, 3.081, 2.047, 0.091, BROWN)
                self.balcony(3.716, -0.967, z, 7.327)
            self.panel(3.042, 0.059, -0.273, 1.502, 2.588, BROWN)
            for x in np.arange(2.34, 3.776, 0.132):
                self.panel(x, 0.111, -0.12, 0.032, 2.48, INK)
        self.angles.pop()

    def garden(self, x, w, d, high=0.761):
        self.box(x, -d, -0.525, w, 0.237, high + 0.525, STOCK, "brick")
        self.box(x, -d, high, w + 0.023, 0.273, 0.069, BROWN, "paint")
        for t in np.linspace(-0.392, 0.392, max(3, round(w / 0.38))):
            z = self.rng.uniform(0.33, 0.61)
            self.box(
                x + w * t,
                0.309 - d,
                high - 0.238,
                0.376,
                0.441,
                z,
                (78, 96, 49),
                "plain",
            )
            if z > 0.456:
                self.box(
                    x + w * t,
                    0.246 - d,
                    high + z - 0.237,
                    0.115,
                    0.137,
                    0.147,
                    (168, 83, 78),
                    "plain",
                )

    def entrance(self, x, z, colour, d=0.067):
        self.box(x, -d, z - 0.02, 1.202, 0.167, 2.331, BROWN, "paint")
        self.panel(x, d + 0.093, z + 0.066, 1.061, 2.173, colour)
        self.panel(x, d + 0.108, z + 1.989, 1.043, 0.209, GLASS, "glass")
        self.box(x + 0.389, -d - 0.128, z + 0.895, 0.058, 0.057, 0.164, PALE, "paint")
        self.panel(x, d + 0.126, z + 0.653, 0.292, 0.065, SLATE)

    def merchants(self):
        n = self.n
        one = n == "1894"
        three = n == "1903"
        four = n == "1904"
        depth = {"1894": 6.768, "1901": 6.699, "1903": 6.693, "1904": 6.809}[n]
        w = self.w
        base = self.plan
        arm = self.plan.intersection(sh.box(6.68, -0.1, 9, 8)) if one or four else None
        if arm is not None:
            prism(self, arm, -0.727, 5.943, PALE, "paint", roof=SLATE)
            base = base - arm
            self.light(7.262, 4.041, 0.768, 0.935, -1.431, TEAK, 1)
        if not four:
            prism(self, base, -0.667, 2.732, WHITE, roof=None)
        prism(
            self,
            base,
            -0.671 if four else 2.719,
            self.h,
            STOCK,
            "brick",
            axis=1,
            ridge=2.723 if not three else 2.836,
            rise=0.486,
            roof=PITCH,
        )
        eave = self.h - 0.486 * (depth - (2.836 if three else 2.723))
        self.box(
            w * 0.5,
            depth - 0.018,
            eave - 0.116,
            w + 0.061,
            0.134,
            0.148,
            BROWN,
            "paint",
        )
        # Paired timber oriels overlooking the private courts.
        box = 1.743 if three or four else w - 1.642
        spare = w - box
        self.oriel(box, 3.192, 1.924, 2.152, 0.46, TEAK)
        self.oriel(box, 5.973, 1.929, 2.162, 0.46, TEAK)
        self.plank(box, 0.471, 5.396, 1.957, 0.497, BROWN)
        self.light(box, 0.103, 1.947, 2.185, 0.098, TEAK, 2)
        for z in (3.846, 6.641):
            self.light(spare, z, 1.172, 1.196, 0.092, BROWN, 1)
        self.light(spare, 1.239, 0.963, 0.961, 0.092, BROWN, 1)
        self.angles.append((math.pi, w, depth))
        if n == "1901":
            for z in (3.829, 6.231):
                self.oriel(4.743, z, 1.279, 1.369, 0.384, BROWN)
                self.light(1.737, z, 1.157, 1.218, 0.112, BROWN, 1)
            self.box(2.032, -0.649, -0.523, 2.738, 1.369, 2.974, WHITE, "paint")
            self.box(2.032, -0.667, 2.411, 2.938, 1.581, 0.188, PITCH, "tile")
            self.light(2.029, 1.638, 1.964, 0.481, 1.351, TEAK)
            self.light(4.826, 1.049, 0.783, 0.92, 0.082, TEAK, 1)
            self.garden(4.824, 3.68, 2.221, 0.641)
        elif three:
            # CW3-0: low blue entrance and broad cladding between the lights.
            for z in (3.749, 6.498):
                self.light(1.482, z, 1.369, 1.189, 0.117, TEAK, 1)
            self.oriel(4.656, 3.325, 1.483, 1.828, 0.379, BROWN)
            self.oriel(4.656, 5.847, 1.483, 1.678, 0.379, BROWN)
            self.plank(4.656, 0.411, 2.461, 1.514, 0.737, TEAK)
            self.plank(4.656, 0.41, 5.221, 1.514, 0.539, TEAK)
            self.box(0.983, -0.13, 0.063, 2.036, 0.275, 2.388, (83, 71, 61), "paint")
            self.entrance(1.182, 0.223, (93, 127, 156), 0.301)
            self.light(4.653, 1.217, 1.197, 0.912, 0.131, TEAK, 1)
            self.box(1.188, -0.626, -0.25, 1.826, 1.211, 0.528, PALE, "stone")
            self.box(1.192, -1.468, -0.41, 1.856, 0.48, 0.554, PALE, "stone")
            self.garden(4.417, 3.344, 2.192, 0.668)
        else:
            offset = 4.984 if one else 1.894
            self.oriel(offset, 3.484, 1.388, 1.916, 0.414, BROWN)
            self.oriel(offset, 5.918, 1.392, 1.624, 0.414, BROWN)
            self.plank(offset, 0.454, 5.346, 1.408, 0.621, TEAK)
            for z in (3.813, 6.621):
                self.light(w - offset, z, 1.097, 1.081, 0.087, TEAK, 1)
            self.entrance(w - offset, 0.092, TEAK)
            self.light(offset, 1.337, 1.23, 0.699, 0.093, BROWN, 1)
            self.garden(offset, 2.722, 1.947, 0.729)
            if four:
                self.box(2.52, -0.506, -0.377, 3.31, 1.023, 2.629, STOCK, "brick")
                self.box(2.501, -0.512, 2.239, 3.572, 1.229, 0.143, TEAK, "tile")
                self.light(2.57, 1.55, 1.714, 0.435, 1.068, BROWN, 2)
                self.lathe(
                    5.622,
                    -1.852,
                    [(0.094, -0.337), (0.096, 0.275), (0.061, 0.466), (0.043, 3.294)],
                    INK,
                    8,
                )
                self.lathe(
                    5.622, -1.852, [(0.11, 3.188), (0.218, 3.513)], (167, 169, 152), 4
                )
                self.lathe(
                    5.622,
                    -1.852,
                    [(0.249, 3.514), (0.059, 3.682), (0.016, 3.774)],
                    INK,
                    4,
                )
        self.angles.pop()
        if four:
            self.angles.append((-math.pi / 2, 0.001, depth))
            for z in (3.76, 6.533):
                self.light(2.164, z, 1.189, 1.259, 0.117, TEAK)
            self.angles.pop()
        if one:
            self.angles.append((math.pi / 2, 8.412, 1.569))
            self.light(1.426, 4.446, 0.982, 0.818, 0.065, TEAK, 2)
            self.angles.pop()

    def garages(self):
        for a, b, edge, crest, rise, count in (
            (-10.1, 0.045, 0.567, 3.576, 3.61, 4),
            (0.045, 17.751, 0, 3.625, 3.462, 6),
        ):
            p = self.plan.intersection(
                sh.box(a - 0.07 if a < 0 else a, -2, b + 0.087 if b > 1 else b, 9)
            )
            prism(
                self,
                p,
                -0.527,
                crest,
                STOCK,
                "brick",
                axis=1,
                ridge=rise,
                rise=0.493,
                roof=PITCH,
            )
            w = (b - a) / count
            self.box(
                (a + b) / 2,
                edge - 0.043,
                crest - rise * 0.493 - 0.094,
                b - a,
                0.131,
                0.116,
                BROWN,
                "paint",
            )
            for j in range(count):
                x = a + w * (j + 0.5)
                self.panel(x, 0.151 - edge, -0.29, w - 0.236, 2.134, INK)
                self.panel(x, 0.179 - edge, -0.147, w - 0.352, 1.924, (213, 211, 194))
                for z in np.arange(0.026, 1.773, 0.181):
                    self.panel(x, 0.2 - edge, z, w - 0.376, 0.019, (130, 126, 114))
                self.box(x, edge - 0.235, 0.733, 0.121, 0.048, 0.063, BROWN, "paint")
            self.pole(a + 0.067, edge - 0.148, 0.052, -0.189, 1.951, INK)

    def west(self):
        if self.n == "1963":
            body = self.plan.intersection(sh.box(-1, -1, 8, 6.638))
            prism(
                self,
                body,
                -0.746,
                self.h,
                STOCK,
                "brick",
                ridge=3.431,
                rise=0.543,
                roof=PITCH,
            )
            prism(self, self.plan - body, -0.747, 6.097, CREAM, roof=SLATE)
            for x in (2.166, 5.309):
                self.light(x, 0.963, 1.243, 1.176, 0.132, TEAK, 1)
                for t in np.linspace(-0.539, 0.54, 8):
                    self.panel(x + t, 0.188, 0.992, 0.033, 1.168, INK)
            self.oriel(2.538, 3.216, 1.676, 1.933, 0.459, BROWN, True)
            self.oriel(2.538, 5.866, 1.676, 1.988, 0.459, BROWN, True)
            self.plank(2.538, 0.483, 5.212, 1.691, 0.511, TEAK)
            self.angles.append((-math.pi * 0.5, 0.091, 6.677))
            self.oriel(1.674, 3.496, 1.513, 1.872, 0.439, BROWN)
            self.oriel(1.674, 5.913, 1.513, 1.878, 0.439, BROWN)
            self.light(4.908, 0.652, 1.568, 1.798, 0.104, BROWN)
            for z in (3.871, 6.541):
                self.light(4.881, z, 0.927, 1.131, 0.104, BROWN, 1)
            self.angles.pop()
            self.angles.append((math.pi * 0.5, 6.828, 0.028))
            self.entrance(5.323, 0.039, BROWN)
            for z in (3.521, 6.413):
                self.light(3.932, z, 1.439, 1.108, 0.093, BROWN)
            self.angles.pop()
        else:
            prism(
                self,
                self.plan,
                -0.689,
                self.h,
                STOCK,
                "brick",
                axis=1,
                ridge=3.449,
                rise=0.517,
                roof=PITCH,
            )
            self.entrance(1.649, 0.069, TEAK)
            for z in (4.11, 6.783):
                self.light(2.719, z, 1.381, 0.738, 0.113, BROWN, 2)
            self.light(4.524, 0.863, 1.334, 1.298, 0.112, BROWN)
            self.angles.append((math.pi, 6.384, 6.957))
            for z in (3.437, 6.095):
                self.oriel(1.759, z, 1.554, 1.733, 0.433, BROWN)
                self.light(4.745, z + 0.522, 1.074, 1.11, 0.087, BROWN, 1)
            self.light(1.684, 0.073, 1.857, 2.118, 0.114, BROWN)
            self.angles.pop()

    def frontage(self):
        if self.n in ("1743", "1762"):
            self.mayflower()
        elif self.n in ("1963", "1998"):
            self.west()
        elif self.n == "1955":
            self.garages()
        else:
            self.merchants()


def build(m, key):
    site = Walk(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
