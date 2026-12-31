"""Oxford Mews off Latimer Street and adjoining street corners.

Entrance positions change across the carriageway. A separate street edge
is used for the public houses where the Oxford Street frontage faces the
short end of the parcel.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, HEATH, IVORY, REPORT, SLATE, WHITE
from city_oxford import NAVY, Oxford
from city_polygon import INK
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/latimer.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
GOLD = (227, 174, 46)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Latimer(Oxford):
    def mews(self):
        n = int(self.number)
        b = self.box
        w = self.w
        h = self.eave
        lower = n <= 3 or n >= 18
        self.portal(1.184 if n > 8 else -1.594, False)
        if n > 8:
            self.sash(-1.153, 0.702, 1.12, 1.459, 0.089, 1)
            if n in (15, 16, 18):
                self.wheelies(-1.992, -1.496, 1)
            if n == 16:
                for s in (-1, 1):
                    self.pole(2.313 + s * 0.667, -2.881, 0.063, -0.328, 1.107, INK)
                self.pole(2.792, -2.975, 0.047, -0.366, 2.871, SLATE)
                b(2.792, -3.01, 2.045, 0.324, 0.066, 0.441, WHITE)
        else:
            # Garage face with chevron boarding and central handle.
            x = 0.825
            b(x, -0.183, -0.175, 2.923, 0.551, 2.686, HEATH, "brick")
            b(x, -0.476, -0.051, 2.672, 0.062, 2.305, IVORY)
            if n in (5, 6):
                for i in range(5):
                    b(x, -0.521, 0.389 + i * 0.416, 2.656, 0.024, 0.019, ASH)
            else:
                for k in range(-4, 13):
                    for s in (-1, 1):
                        z = k * 0.227 + 0.919
                        t = max(0, z - 2.202)
                        y = min(1.276, z)
                        if t + 0.1 < y:
                            self.poly(
                                [
                                    (x + s * d, -0.524, z - d + a)
                                    for d, a in ((t, 0), (y, 0), (y, 0.021), (t, 0.021))
                                ],
                                ASH,
                                "paint",
                            )
            b(x, -0.529, 1.219, 0.107, 0.054, 0.064, INK)
            b(-0.617, -0.341, -0.312, 0.297, 0.871, 2.873, HEATH, "brick")
            if n in (4, 8):
                self.wheelies(-0.819, -1.107, 1)
            if n == 8:
                self.lamp(2.474, -1.167)
        b(0, -0.511, 2.473, w, 1.108, 0.203, ASH)
        b(0, -0.585, 2.671, w, 1.252, 0.088, INK)
        for x in np.arange(-w * 0.389, w * 0.394, 0.13):
            b(x, -1.199, 2.751, 0.027, 0.037, 0.918, WHITE)
        for z in (2.811, 3.605):
            b(0, -1.198, z, w * 0.789, 0.057, 0.055, IVORY)
        for s in (-1, 1):
            u = s * 1.137
            self.sash(u, 3.048, 1.218, 1.373, 0.074, 1)
            self.arched_head(u, 4.502, 1.254)
            self.sash(u, 6.139, 1.132, 1.37, 0.118, 1)
            if lower:
                b(u, -0.16, 7.597, 1.419, 0.438, 0.103, IVORY)
                b(u, 0.771, 7.232, 1.261, 1.597, 0.481, HEATH, "brick")
            if n > 8:
                continue
            b(u, -0.139, 5.165, 0.585, 0.187, 0.054, HEATH)
        b(0, -0.073, h - 0.077, w, 0.236, 0.148, IVORY)
        b(-w * 0.48, -0.117, -0.13, 0.088, 0.144, h + 0.081, WHITE)
        b(w * 0.457, self.peak, self.high - 0.973, 0.52, 0.757, 1.922, HEATH, "brick")
        if n in (4, 7, 15):
            b(-1.982, -0.112, 5.68, 0.213, 0.218, 0.224, (148, 48, 44))
        if n == 8:
            for i in (-1, 1):
                b(i * 1.137, -0.229, 3.491, 1.128, 0.426, 0.207, (53, 78, 49))

    def havelock(self):
        b = self.box
        self.frame = INK
        for side in (False, True):
            self.angles.append((-math.pi / 2, -11.9, 12.847) if side else self.edge)
            w = 21.58 if side else self.w
            for z, d, h in (
                (3.852, 0.47, 0.223),
                (4.076, 0.133, 0.774),
                (15.936, 0.742, 0.208),
                (16.081, 0.203, 1.741),
            ):
                b(0, -0.062 - d / 2, z, w, d + 0.132, h, IVORY)
            for t in (-1, 1):
                for x in (w * 0.383, w * 0.487):
                    b(
                        t * x,
                        -0.117,
                        4.915,
                        0.586,
                        0.352,
                        10.969,
                        (109, 81, 67),
                        "brick",
                    )
            for i, x in enumerate(np.linspace(-w * 0.435, w * 0.435, 7)):
                for level in range(3):
                    z = 4.608 + level * 2.909
                    self.sash(x, z, 0.971, 1.863, 0.217, 1)
                    if level != 2:
                        b(x, -0.071, z + 2.314, 0.427, 0.222, 0.267, (141, 119, 82))
                self.sash(
                    x, 13.731, 1.163 if i in (0, 1, 5, 6) else 1.76, 1.232, 0.16, 1
                )
                self.sash(x, 16.447, 1.094, 0.813, 0.302, 1)
            b(0, -0.176, -0.571, w, 0.528, 4.413, (177, 177, 169))
            b(0, -0.317, -0.469, w, 0.381, 1.36, INK)
            if side:
                for sign in (-1, 1):
                    self.light(sign * 4.683, 0.515, 0.879, 5.216, 2.072, 5)
                    b(sign * 9.246, -0.542, -0.197, 1.541, 0.178, 2.77, INK)
                    self.light(sign * 9.246, 0.673, 0.539, 1.121, 1.838, 1)
                    self.poly(
                        [
                            (sign * 4.683 + t * 2.767, y, h)
                            for t, y, h in (
                                (-1, -2.241, 2.183),
                                (1, -2.241, 2.183),
                                (1, -0.468, 3.263),
                                (-1, -0.468, 3.263),
                            )
                        ],
                        IVORY,
                        "paint",
                    )
                b(0, -0.521, -0.098, 1.733, 0.208, 2.526, HEATH)
                b(0, -0.639, 0.274, 0.061, 0.093, 2.122, INK)
                logo(self, "HAVELOCK", 0, 0.489, 3.451, 2.123, 0.248, INK, None)
                logo(self, "CHAMBERS", 0, 0.489, 3.147, 2.083, 0.249, INK, None)
                self.angles.pop()
                continue
            for sign in (-1, 1):
                self.light(sign * 5.829, 0.515, 0.887, 7.572, 1.728, 4)
            b(0, -0.526, -0.188, 2.245, 0.358, 2.793, INK)
            self.light(0, 0.726, 0.388, 1.86, 1.948, 2)
            b(0, -0.865, 2.967, 2.771, 0.471, 1.094, INK)
            logo(self, "PORTERS", 0, 1.13, 3.632, 2.162, 0.316, IVORY, None)
            for x, length in ((-5.61, 7.845), (0, 3.135), (5.61, 7.845)):
                z = 2.29 if not x else 2.634
                for a, d in pairwise(np.linspace(0, math.pi / 2, 7)):
                    self.poly(
                        [
                            (
                                x + t * length * 0.5,
                                -0.762 - 1.073 * math.sin(r),
                                z + 0.782 * math.cos(r),
                            )
                            for t, r in ((-1, d), (1, d), (1, a), (-1, a))
                        ],
                        IVORY,
                        "paint",
                    )
            self.wheelies(6.942, -1.069, 2)
            for t in (-1, 1):
                b(t * 1.128, -1.115, -0.171, 0.436, 0.393, 0.626, IVORY)
                self.pole(t * 1.128, -1.115, 0.123, 0.45, 1.587, (46, 83, 44))
            self.angles.pop()

    def corner_shop(self):
        b = self.box
        # The corner at Oxford Street has a much higher ridge than the
        # flat-roofed sections set back down the Latimer return.
        corner = self.shape.intersection(sh.box(-24, -1, -11.783, 15))
        prism(
            self, corner, -1.37, 12.677, self.wall, self.role, 0, -16.229, 0.444, SLATE
        )
        prism(
            self,
            self.shape.difference(corner),
            -1.37,
            10.399,
            self.wall,
            self.role,
            roof=SLATE,
        )
        # Oxford Street, left edge in the Latimer-facing survey frame.
        self.angles.append((-math.pi / 2, -20.81, 5.896))
        for i in (-1, 1):
            x = i * 2.858
            self.shop(x, 5.89, "RITA" if i < 0 else "BAR COCKTAILS KITCHEN", INK, False)
            self.tripartite(x, 3.669, i > 0)
            if i < 0:
                for offset in (-0.97, 0.97):
                    self.sash(x + offset, 7.535, 1.171, 1.61, 0.079, 2)
            else:
                self.sash(x, 7.535, 1.761, 1.643, 0.092, 3)
                self.rail(x, -1.295, 4.533, 3.659)
            self.planter(x, -2.618, 3.954)
        for x in (-5.522, 0, 5.522):
            for j in range(12):
                b(
                    x,
                    -0.106,
                    3.761 + j * 0.485,
                    0.771 if j % 2 else 0.54,
                    0.263,
                    0.398,
                    IVORY,
                )
        b(0, -0.092, 9.413, 11.844, 0.325, 0.362, IVORY)
        b(0, -0.096, 9.779, 11.848, 0.442, 0.144, ASH)
        self.angles.pop()
        self.angles.append(self.edge)
        self.shop(-16.714, 7.994, None, INK, False)
        self.tripartite(-15.531, 3.66, True)
        self.sash(-15.531, 7.457, 1.547, 1.567, 0.087, 3)
        self.wheelies(-15.671, -1.19, 3)
        b(-10.112, -0.098, -0.179, 4.893, 0.288, 3.417, INK)
        for i in range(16):
            b(-10.112, -0.255, 0.089 + i * 0.197, 4.817, 0.053, 0.046, SLATE)
        for x in (-11.847, -10.114, -8.38):
            self.sash(x, 4.087, 1.13, 1.932, 0.107, 2)
            self.sash(x, 7.415, 1.012, 1.522, 0.132, 2)
        for x in (-6.203, -4.183, -2.162):
            self.sash(x, 4.119, 1.255, 1.714, 0.193, 2)
            self.arched_head(x, 5.924, 1.315)
            self.sash(x, 7.561, 1.222, 1.565, 0.125, 2)
            self.portal(x, True)
        self.arched_head(-4.183, self.base + 2.136, 1.364)
        for z in (3.196, 6.693, 9.233):
            b(-4.183, -0.211, z, 6.281, 0.527, 0.267, IVORY)
        self.shop(5.316, 12.5, "RITA", INK, False)
        for x in np.linspace(0.139, 10.237, 6):
            for z in (4.241, 7.576):
                self.sash(x, z, 0.995, 1.553, 0.089, 2)
        for x in (13.084, 16.211, 19.107):
            for z in (0.72, 4.119, 7.153):
                self.sash(x, z, 1.171, 1.476, 0.098, 1)
        b(-0.032, -0.073, 9.374, self.w, 0.291, 0.21, IVORY)
        self.lamp(-7.384, -1.77)
        self.angles.pop()

        # The same OSM footprint spans the full block. Independent
        # restaurant entrance faces Queen's Park at the south end.
        self.angles.append((1.581, 20.749, 6.746))
        green = (27, 63, 52)
        for j in (-1, 1):
            x = j * 2.659
            b(x, -0.434, -0.593, 4.191, 1.132, 3.419, INK)
            self.light(x, 1.028, 0.493, 3.988, 2.101, 2)
            b(x, -1.061, 0.871, 4.034, 0.069, 0.324, ASH)
            self.tripartite(x, 3.745, False)
            for k in (-1, 0, 1):
                self.sash(x + k * 0.941, 7.341, 0.739, 1.733, 0.109, 1)
            b(x, -0.471, 6.522, 3.44, 1.09, 0.114, INK)
            b(x, -0.073, 9.412, 5.443, 0.319, 0.343, IVORY)
        self.portal(0, False)
        b(0, -0.538, 2.734, 10.894, 1.281, 0.825, green)
        logo(self, "IN THE PARK", 0, 1.202, 3.172, 3.119, 0.368, WHITE, None)
        self.angles.pop()

    def tavern(self):
        b = self.box
        head = self.shape.intersection(sh.box(3.61, -1, 16, 20))
        # The side range drops a floor at a narrow link behind the
        # parapet. The courtyard behind it is lower again.
        link = self.shape.intersection(sh.box(-8.519, -1, -2.287, 16))
        prism(
            self,
            link.intersection(sh.box(-9, -1, -2, 5.76)),
            -1.33,
            6.41,
            (159, 124, 85),
            "brick",
            roof=SLATE,
        )
        prism(
            self,
            link.intersection(sh.box(-9, 5.76, -2, 16)),
            -1.33,
            3.852,
            (159, 124, 85),
            "brick",
            roof=SLATE,
        )
        rear = self.shape.difference(head).difference(link)
        prism(self, head, -1.36, 11.916, self.wall, self.role, 0, 8.76, 0.419, SLATE)
        prism(
            self,
            rear.intersection(sh.box(-15, -1, 3.61, 7.91)),
            -1.34,
            10.181,
            (159, 124, 85),
            self.role,
            1,
            4.216,
            0.394,
            SLATE,
        )
        prism(
            self,
            rear.intersection(sh.box(-15, 7.91, 3.61, 15)),
            -1.33,
            5.13,
            (158, 119, 77),
            self.role,
            roof=SLATE,
        )
        self.angles.append((math.pi / 2, 13.214, 9.843))
        self.frame = NAVY
        for x in (-8.662, 8.662):
            for i in range(15):
                b(
                    x,
                    -0.105,
                    3.604 + i * 0.438,
                    0.526 if i % 2 else 0.364,
                    0.244,
                    0.412,
                    WHITE,
                )
        for x in (-5.826, 0, 5.826):
            self.shop(x, 5.814, None, NAVY, False)
            for sign in (-1, 1):
                u = x + sign * 0.899
                self.sash(u, 4.251, 1.181, 1.946, 0.125, 2)
                self.sash(u, 7.921, 1.173, 1.566, 0.118, 2)
                b(u, -0.072, 9.496, 1.349, 0.224, 0.186, WHITE)
                for j in range(6):
                    b(
                        x + sign * 1.644,
                        -0.107,
                        4.073 + j * 0.351,
                        0.367 if j % 2 else 0.229,
                        0.289,
                        0.302,
                        IVORY,
                    )
            self.pediment(x, 6.195)
            b(x, -0.135, 6.179, 3.658, 0.427, 0.202, WHITE)
            verts = [
                (x + s * 2.368, y, h)
                for s, y, h in (
                    (-1, -2.578, 2.331),
                    (1, -2.578, 2.331),
                    (1, -0.336, 3.761),
                    (-1, -0.336, 3.761),
                )
            ]
            self.poly(verts, GOLD, "paint")
            self.poly([(u, y, h - 0.049) for u, y, h in verts[::-1]], GOLD, "paint")
            b(x, -2.566, 2.183, 4.771, 0.095, 0.164, GOLD)
            self.pavement(x, -1.871)
            for i in (-1, 1):
                self.pole(x + i * 1.319, -3.116, 0.038, -0.169, 1.079, INK)
                self.planter(x + i * 1.908, -3.132, 0.976)
            b(x, -3.124, 0.186, 2.637, 0.065, 0.716, GOLD)
        b(2.916, -0.214, 5.593, 2.382, 0.452, 2.011, NAVY)
        logo(self, "WHITE STAR", 2.916, 0.466, 6.583, 2.17, 0.232, IVORY, None)
        b(0, -0.085, 9.697, 17.846, 0.29, 0.417, IVORY)
        for i in range(40):
            b(-8.473 + i * 0.436, -0.073, 10.046, 0.132, 0.214, 0.367, IVORY)
        b(0, -0.092, 10.393, 17.838, 0.274, 0.136, IVORY)
        self.angles.pop()
        self.angles.append(self.edge)
        b(0, -0.169, -0.874, self.w, 0.486, 4.636, NAVY)
        for x, w, z in (
            (-10.832, 4.56, 9.087),
            (-5.414, 6.272, 6.293),
            (5.374, 15.267, 9.698),
        ):
            b(x, -0.021, 3.681, w, 0.273, z - 3.681, (171, 145, 99), "brick")
            b(x, -0.109, z, w, 0.417, 0.313, WHITE)
        for x in (-11.612, -8.19, -4.901, -1.493, 2.093, 5.342, 8.721):
            self.light(x, 0.437, 0.489, 2.071, 2.425, 3)
            for h in (4.343,) if -8.612 < x < -2.31 else (4.343, 7.167):
                self.sash(x, h, 1.205, 1.685, 0.174, 2)
                b(x, -0.127, h + 1.726, 1.509, 0.311, 0.198, WHITE)
        self.portal(11.217, False)
        self.lamp(9.121, -1.992)
        # Faceted projecting stair window and slate cap.
        edges = [
            (11.258 + 1.312 * math.sin(a), -0.106 - 1.353 * math.cos(a))
            for a in np.linspace(-1.525, 1.525, 5)
        ]
        for a, c in pairwise(edges):
            length = math.dist(a, c)
            self.angles.append(
                (
                    math.atan2(c[1] - a[1], c[0] - a[0]),
                    (a[0] + c[0]) / 2,
                    (a[1] + c[1]) / 2,
                )
            )
            b(0, 0.081, 3.211, length + 0.078, 0.317, 3.91, NAVY)
            self.light(0, 0.091, 4.763, length - 0.102, 2.223, 1)
            self.angles.pop()
            self.poly(
                [(*a, 7.121), (*c, 7.121), (11.258, -0.114, 7.933)], SLATE, "tile"
            )
        self.angles.pop()

    def frontage(self):
        b = self.box
        if self.number == "Star":
            self.tavern()
            return
        if self.number == "Rita":
            self.corner_shop()
            return
        self.masonry()
        if self.number == "Port":
            self.havelock()
        else:
            self.angles.append(self.edge)
            if self.kind == "mews":
                self.mews()
            elif self.number == "Garage":
                for i in (-1, 1):
                    b(i * 1.224, -0.122, -0.157, 2.213, 0.352, 2.271, IVORY)
            elif self.number == "End":
                # In Star5 the final bay above the alley has a dark base,
                # a narrow black door and a broad painted yellow panel.
                w = self.w
                paint = (190, 150, 49)
                b(0, -0.116, -0.723, w, 0.372, 3.679, paint)
                b(0, -0.287, -0.744, w, 0.137, 1.223, INK)
                for z, d, h, col in (
                    (2.839, 0.342, 0.118, paint),
                    (2.945, 0.324, 0.566, INK),
                    (3.468, 0.445, 0.113, INK),
                    (5.116, 0.323, 0.233, IVORY),
                ):
                    b(0, -0.091 - d / 2, z, w, d, h, col)
                for i in (-1, 1):
                    self.sash(self.w * i * 0.239, 3.649, 0.742, 1.212, 0.127, 2)
                b(-1.666, -0.347, 0.041, 0.881, 0.126, 2.736, INK)
                b(-1.429, -0.416, 0.931, 0.088, 0.092, 0.184, ASH)
                for x in (-2.217, -0.809, 2.119):
                    for j in range(7):
                        b(x, -0.327, 0.462 + j * 0.341, 0.434, 0.153, 0.318, paint)
                    b(x, -0.435, 2.218, 0.179, 0.153, 0.201, INK)
                b(0.61, -0.32, 0.517, 2.245, 0.134, 1.691, (160, 128, 48))
                b(0.61, -0.315, 2.205, 2.322, 0.284, 0.111, paint)
                for x in (-0.248, 0.611, 1.473):
                    b(x, -0.351, 2.383, 0.473, 0.113, 0.246, (122, 97, 38))
            else:
                self.shop(0, self.w, None, INK, False)
                for i in (-1, 1):
                    self.sash(i * self.w * 0.258, 3.63, 0.842, 1.239, 0.141, 2)
                    b(
                        i * (self.w * 0.496 - 0.198),
                        -0.523,
                        -0.149,
                        0.428,
                        0.441,
                        2.833,
                        (203, 165, 58),
                    )
                b(0, -0.211, 5.116, self.w, 0.513, 0.233, IVORY)
            self.angles.pop()


def build(m, key):
    building = Latimer(rows()[key], REGISTER[key])
    building.frontage()
    for role, parts in building.parts.items():
        if building.number in ("Star", "Rita") and parts:
            # Splitting the long roof planes at lower links introduces
            # collinear survey points on their perimeter.
            a, b, c = np.asarray([face for face, _ in parts]).transpose(1, 0, 2)
            area = np.linalg.norm(np.cross(a - b, a - c), axis=1)
            parts = [
                part for part, size in zip(parts, area, strict=True) if size > 1e-8
            ]
        m.parts[role].extend(parts)
