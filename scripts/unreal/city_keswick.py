"""Unit 1 Keel Road, Woolston clinic and Woodley Road terrace."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swiftplots import (
    DARKGREY,
    FELT,
    FRAME,
    IVORY,
    PALE,
    WHITE,
    WOOD,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/keswick.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


SILVER = (210, 211, 208)
RIB = (155, 159, 162)
BLUE = (25, 66, 131)
NAVY = (27, 48, 72)
FASCIA = (55, 61, 69)
ZINC = (191, 192, 184)
INK = (42, 47, 53)


def ridge(x):
    return 12.339 - 0.00925 * x


def top(x, y):
    return 12.636 - 0.102 * abs(y - ridge(x))


class Plot(Terrace):
    def hangar(self):
        # Match the 2024 ridge and retain the original surveyed OSM wall
        # stations. Moving their collision envelope would affect parking.
        roof = sh.Polygon([(-45, -5), (80, -5), (80, ridge(80)), (-45, ridge(-45))])
        for area in (self.shape.intersection(roof), self.shape.difference(roof)):
            area = sh.orient_polygons(area)
            for p, q in pairwise(area.exterior.coords):
                if abs(p[1] - ridge(p[0])) < 1e-5 and abs(q[1] - ridge(q[0])) < 1e-5:
                    continue
                self.poly(
                    [(*p, -1.2), (*q, -1.2), (*q, 2.14), (*p, 2.14)], FASCIA, "paint"
                )
                self.poly(
                    [(*p, 2.14), (*q, 2.14), (*q, top(*q)), (*p, top(*p))],
                    SILVER,
                    "paint",
                )
                beam(self, (*p, top(*p)), (*q, top(*q)), 0.098, FASCIA, 6)
            for face in sh.get_parts(sh.constrained_delaunay_triangles(area)):
                self.poly(
                    [
                        (*p, top(*p))
                        for p in sh.orient_polygons(face).exterior.coords[:-1]
                    ],
                    ZINC,
                    "paint",
                )
        # Daylight strips and the two small photovoltaic fields at Victoria Road.
        beam(
            self,
            (-40.78, ridge(-40.78), 12.621),
            (74.82, ridge(74.82), 12.621),
            0.087,
            SILVER,
            6,
        )

        def plate(x, y, w, d, col):
            pts = [(x + u * w, y + v * d) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
            self.poly([(*p, top(*p) + 0.046) for p in pts], col, "paint")

        for i, x in enumerate(np.linspace(-35.112, 65, 17)):
            for y in (1.529, 14.157):
                if y < 10 and x > 51:
                    continue
                plate(x, y, 0.883, 8.46, (172, 179, 182))
        for x in [54.33, 55.58, *np.arange(58.26, 73.315, 1.25)]:
            for j in range(1 if x < 57 else 0, 5):
                plate(x, 1.132 + j * 1.706, 1.182, 1.627, NAVY)
        self.box(72.141, 12.93, 11.215, 5.631, 26.372, 1.701, RIB, "paint")
        self.box(72.141, 12.927, 12.916, 5.693, 26.393, 0.09, ZINC, "paint")
        for i in range(7):
            x = 70.021 + 0.693 * i
            self.box(x, -0.088, 1.253, 0.643, 0.211, 9.972, (131, 138, 144), "paint")
        self.box(74.956, 13.083, 3.411, 0.193, 26.123, 9.524, (148, 157, 164), "paint")
        for i in range(7):
            self.box(
                75.071, 2.617 + i * 3.425, 8.807, 0.122, 1.813, 1.096, INK, "paint"
            )
            self.box(
                75.166, 2.619 + i * 3.425, 8.926, 0.103, 1.587, 0.836, NAVY, "glass"
            )
        for z in np.arange(0.112, 11.252, 0.189):
            self.box(
                14.176,
                -0.013,
                z,
                109.467,
                0.052,
                0.036,
                RIB if z > 2.14 else INK,
                "paint",
            )
        for x in (-39.587, -29.7, -21.952, -3.862, 6.482, 19.071, 32.922, 59.47, 69.01):
            self.box(x, -0.057, 0.031, 0.105, 0.115, 11.308, RIB, "paint")
        for x in (-36.029, -22.299, -13.099, -4.267, 5.93, 14.812, 28.17, 61.913):
            self.box(x, -0.279, 5.468, 0.227, 0.518, 0.121, INK, "paint")
            self.box(x, -0.418, 5.41, 0.201, 0.228, 0.044, WHITE, "paint")
        for x in (-17.933, 10.321):
            self.portal(x)
        self.emblem(-3.67, 7.485, 8.378, NAVY)
        # The west gable is slightly skewed relative to the OSM reference axis.
        self.angles.append((-0.5 * np.pi, -40.82, 13.819))
        self.portal(0.804)
        self.emblem(0.804, 10.34, 6.221, WHITE)
        self.angles.pop()
        self.lobby()
        self.forecourt()

    def portal(self, x):
        self.box(x, -0.136, -0.111, 7.833, 0.316, 11.421, INK, "paint")
        self.box(x, -0.304, -0.111, 7.108, 0.088, 8.338, FASCIA, "paint")
        for z in np.arange(8.439, 11.296, 0.131):
            self.box(x, -0.343, z, 7.628, 0.121, 0.031, (85, 91, 93), "paint")
        for u in (-3.824, 3.824):
            self.box(x + u, -0.304, -0.136, 0.184, 0.172, 11.399, DARKGREY, "paint")
        for z in np.arange(0.312, 8.127, 0.309):
            self.box(x, -0.353, z, 7.118, 0.048, 0.018, (49, 54, 61), "paint")

    def emblem(self, x, z, w, col):
        # Independent ribbon quadrilaterals with one interrupted upper loop.
        def pair(t):
            u, v = np.sin(t), np.sin(2 * t) * 0.418
            dx, dy = np.cos(t), 0.836 * np.cos(2 * t)
            a = 0.172 / np.hypot(dx, dy)
            return [
                (
                    x + 0.425 * w * (u + sign * dy * a),
                    -0.496,
                    z + 0.425 * w * (v - sign * dx * a),
                )
                for sign in (-1, 1)
            ]

        curve = [pair(t) for t in np.linspace(0.642, np.pi * 2 + 0.151, 81)]
        for (a, b), (c, d) in pairwise(curve):
            self.poly([a, b, d, c], col, "paint")
            for u, v in ((a, c), (d, b)):
                self.poly(
                    [u, v, (v[0], -0.026, v[2]), (u[0], -0.026, u[2])], col, "paint"
                )
        beam(
            self,
            (x + 0.134 * w, -0.592, z + 0.177 * w),
            (x + 0.134 * w, -0.351, z + 0.177 * w),
            0.051 * w,
            col,
            16,
        )

    def lobby(self):
        c = 37.578
        self.box(c, -0.092, 0, 6.421, 0.232, 11.343, FASCIA, "paint")
        opening(self, c, 0.18, 0.126, 5.931, 7.373, 3, 3, INK)
        logo(self, "OCEAN", c, 0.352, 5.973, 3.973, 0.651, WHITE, None)
        logo(self, "INFINITY", c, 0.352, 5.091, 4.787, 0.64, WHITE, None)
        # Top projects over the revolving door. Side panel joints follow the
        # inclined front. The recessed drum clears an existing parked instance.
        for s in (-1, 1):
            x = c + s * 3.671
            for a, b in pairwise([-0.146, 2.61, 5.573, 7.882]):
                y = -1.093 - 0.209 * a
                v = -1.093 - 0.209 * b
                p, q = x - 0.598, x + 0.598
                self.poly([(p, y, a), (q, y, a), (q, v, b), (p, v, b)], BLUE, "paint")
                for i in (p, q):
                    side = [(i, y, a), (i, v, b), (i, -0.016, b), (i, -0.016, a)]
                    self.poly(side if i == q else side[::-1], BLUE, "paint")
                self.box(x, y - 0.011, a, 1.189, 0.027, 0.035, NAVY, "paint")
        self.box(c, -1.407, 7.88, 8.523, 2.821, 1.071, BLUE, "paint")
        for x in (c - 1.403, c + 1.403):
            self.box(x, -2.818, 7.881, 0.034, 0.018, 1.065, NAVY, "paint")
        for a, b in pairwise(np.linspace(0, np.pi, 17)):
            for low, hi, col, role in (
                (-0.132, 2.33, (59, 82, 90), "glass"),
                (2.33, 2.519, FASCIA, "paint"),
            ):
                self.poly(
                    [
                        (c - 1.318 * np.cos(t), -0.274 - 0.597 * np.sin(t), z)
                        for t, z in ((a, low), (b, low), (b, hi), (a, hi))
                    ],
                    col,
                    role,
                )
        for t in np.linspace(0, np.pi, 5):
            self.box(
                c - 1.313 * np.cos(t),
                -0.276 - 0.597 * np.sin(t),
                -0.121,
                0.059,
                0.067,
                2.563,
                RIB,
                "paint",
            )
        for x, w in (
            (43.774, 1.053),
            (46.778, 2.261),
            (52.819, 1.102),
            (56.167, 1.092),
            (60.773, 2.301),
            (65.363, 1.085),
        ):
            opening(self, x, 0.087, 7.163, w, 0.901, round(w), 1, INK)
        for x in (31.821, 45.018, 50.032, 55.073, 60.038):
            opening(self, x, 0.085, 0.951, 1.751, 1.055, 2, 1, INK)

    def forecourt(self):
        # Retain all existing parked vehicles. No bollards in the parking grid.
        for x in (-36.638, -3.683, 18.964, 28.182, 47.816, 51.083):
            w = 3.414 if x not in (-3.683, 28.182) else 5.361
            d = 1.391
            z = self.surface(x, -d)
            self.box(x, -d, z - 0.241, w, 1.019, 0.786, FASCIA, "paint")
            for i in (-1, 0, 1):
                shrub(
                    self, x + i * 0.301 * w, d, z + 0.41, 0.423, 0.443 if i else 0.737
                )
            if x > 0:
                beam(
                    self, (x, -d, z + 0.352), (x + 0.112, -d, z + 2.523), 0.054, WOOD, 6
                )
                shrub(self, x + 0.152, d, z + 1.982, 0.389, 1.295)

    def clinic(self):
        # The projecting rooflight spans opposite corners, not an axial ridge.
        # Measured falls from the centre to all four sides agree within 0.15m.
        brick = (150, 82, 57)
        red = (153, 80, 59)
        dark = (100, 78, 70)
        prism(self, self.shape, -2.114, 3.173, brick, "brick", roof=dark)
        a = np.array([0, 9.94, 7.191])
        corners = [
            np.array([x, y, 3.159])
            for x, y in (
                (-10.18, -0.162),
                (10.18, -0.162),
                (10.21, 20.05),
                (-10.16, 20.05),
                (-10.18, -0.162),
            )
        ]
        for u, v in pairwise(corners):
            for f, g, col in (
                (0, 0.303, dark),
                (0.303, 0.655, red),
                (0.655, 0.856, dark),
            ):
                self.poly(
                    [
                        u + (a - u) * f,
                        v + (a - v) * f,
                        v + (a - v) * g,
                        u + (a - u) * g,
                    ],
                    col,
                    "tile",
                )
            self.poly([u + (a - u) * 0.856, v + (a - v) * 0.856, a], dark, "tile")
            beam(self, u, v, 0.086, INK, 6)
            beam(self, u, a, 0.062, FELT, 6)
        for i in (0, 2):
            c = corners[i]
            d = (a - c) / 16
            normal = np.array([-d[1], d[0], 0])
            for j in range(16):
                p = c + j * d + [0, 0, 0.174]
                q = p + d
                self.poly(
                    [p - normal, q - normal, q + normal, p + normal],
                    (155, 165, 163),
                    "glass",
                )
                for s in (-1, 1):
                    beam(self, p + s * normal, q + s * normal, 0.057, INK, 5)
                beam(self, p - normal, p + normal, 0.028, FRAME, 5)
        for i in range(4):
            w = self.run(i)
            self.box(0, -0.101, 2.933, w, 0.233, 0.241, FASCIA, "paint")
            for j, x in enumerate(np.linspace(-7.983, 7.976, 6)):
                if i == 3 and j == 0:
                    self.door(
                        x, 1.844, 2.666, FASCIA, double=True, boards=False, z=0.35
                    )
                    opening(self, x, 0.174, 1.177, 1.588, 1.263, 2, 1, FRAME)
                    self.box(x, -0.738, 2.734, 3.128, 1.505, 0.181, INK, "paint")
                elif (
                    (i == 0 and j in (1, 2, 3))
                    or (i == 1 and j in (1, 3, 5))
                    or (i == 2 and j in (2, 4))
                    or (i == 3 and j in (2, 3, 4))
                ):
                    opening(self, x, 0.081, 1.163, 1.755, 1.526, 2, 1, (86, 61, 52))
            self.angles.pop()
        self.yard(-9.807, -6.336, -3.275, -0.156)
        for x in np.arange(-8.024, 5.01, 1.277):
            shrub(self, x, -21.288, self.surface(x, 21.288) - 0.14, 0.799, 1.046)
        for y in np.arange(5.012, 20, 1.614):
            shrub(self, -11.411, -y, self.surface(-11.411, y) - 0.174, 0.924, 1.161)

    def bay(self, x, b, col, skirt):
        # Faceted lower bow under the continuous tiled canopy. The paired
        # side lights share a white transom with the wide front panes.
        pts = np.array(
            [(-1.414, 0.017), (-1.129, -0.739), (1.129, -0.739), (1.414, 0.017)]
        ) + [x, 0]
        for side, (p, q) in enumerate(pairwise(pts)):
            delta = q - p
            w = np.linalg.norm(delta)
            self.angles.append((np.arctan2(delta[1], delta[0]), *((p + q) / 2)))
            self.box(0, 0.054, -0.323, w + 0.017, 0.136, b + 1.224, col, skirt)
            opening(
                self,
                0,
                0.041,
                b + 0.946,
                w - 0.107,
                1.31,
                3 if side == 1 else 1,
                1,
                WHITE,
            )
            self.box(0, -0.171, b + 1.96, w, 0.045, 0.047, WHITE, "paint")
            self.box(0, 0.036, b + 2.321, w + 0.016, 0.143, 0.302, IVORY, "paint")
            self.angles.pop()

    def terrace(self):
        g = self.shape
        # In the original ring the private back courts were covered over.
        # Carry the patio skin through the complete ring. Keep the road and
        # parking masks unchanged since there is no vehicle route to these yards.
        prism(self, g, -1.212, 0.179, (146, 136, 123), "stone", roof=(147, 137, 125))
        render = [
            (167, 139, 108),
            (208, 183, 165),
            (169, 145, 107),
            (181, 143, 105),
            (162, 130, 97),
            (213, 172, 135),
            (172, 145, 112),
            (206, 190, 160),
        ]
        caps = [
            (129, 86, 66),
            (167, 83, 65),
            (141, 91, 64),
            (132, 91, 72),
            (174, 89, 73),
            (134, 89, 66),
            (143, 95, 71),
            (145, 78, 55),
        ]
        main = sh.Polygon(
            [(-19.362, 0.036), (19.39, 0.036), (19.715, 8.22), (-20.118, 9.016)]
        )
        prism(self, main, -0.592, 5.462, render[0], "paint", roof=FELT)
        a = (-19.582, -0.067, 5.469)
        b = (19.569, -0.067, 5.469)
        c = (19.808, 8.414, 5.469)
        d = (-20.204, 9.165, 5.469)
        r = (-15.453, 4.782, 8.716)
        s = (15.416, 4.076, 8.716)
        for face in ((a, b, s, r), (b, c, s), (c, d, r, s), (d, a, r)):
            self.poly(face, caps[3], "tile")
        for p, q in ((a, r), (d, r), (c, s), (b, s), (r, s), (c, d), (b, c), (d, a)):
            beam(self, p, q, 0.067, (112, 80, 66), 6)
        for x, y, w, t in (
            (-14.964, 8.914, 5.163, 13.039),
            (-5.341, 8.52, 5.93, 12.664),
            (4.506, 8.318, 6.172, 12.241),
            (14.203, 8.178, 5.237, 11.941),
        ):
            left = x - w / 2
            right = x + w / 2
            annexe = sh.box(left, y - 0.633, right, t).intersection(g)
            prism(self, annexe, 0.146, 5.349, (181, 152, 118), "paint", roof=FELT)
            self.hip(
                left - 0.021,
                y - 3.08,
                right + 0.022,
                t + 0.059,
                5.384,
                7.702,
                1,
                caps[2],
            )
            self.angles.append((np.pi, x, t))
            for k in (-1, 1):
                opening(self, k * 1.267, 0.054, 3.849, 0.896, 1.157, 1, 1, IVORY)
                self.door(k * 1.213, 0.848, 2.348, IVORY, boards=False, z=0.153)
                opening(self, k * 1.213, 0.177, 1.121, 0.65, 0.937, 1, 1, WHITE)
            self.angles.pop()
        for i in range(8):
            x = -19.39 + (i + 0.5) * 4.8475
            b = -0.044 + 0.042 * i
            h = 1 if i % 2 == 0 else -1
            bay = x - 0.708 * h
            door = x + 1.657 * h
            self.box(x, 0.029, -0.243, 4.8475, 0.11, 5.682, render[i], "paint")
            skirt = (
                (157, 88, 62)
                if i in (0, 4)
                else (195, 191, 177)
                if i == 5
                else render[i]
            )
            self.bay(bay, b, skirt, "brick" if i in (0, 4) else "paint")
            self.door(door, 0.911, b + 2.271, WHITE, boards=False, z=b + 0.048)
            opening(
                self,
                door,
                0.17,
                b + 1.004,
                0.471 if i == 5 else 0.512,
                1.058,
                2 if i == 5 else 1,
                1,
                IVORY,
            )
            opening(self, bay, 0.069, b + 3.719, 2.081, 1.249, 3, 1, WHITE)
            self.box(bay, -0.183, b + 4.668, 2.067, 0.042, 0.041, WHITE, "paint")
            self.box(
                door + h * 0.575, -0.127, b + 1.589, 0.142, 0.086, 0.176, FRAME, "paint"
            )
            self.box(door, -0.251, b - 0.335, 1.123, 0.626, 0.388, PALE, "stone")
            self.box(door, -0.234, b + 0.938, 0.267, 0.074, 0.059, INK, "paint")
            l = x - 2.424
            r = x + 2.424
            self.poly(
                [
                    (l, -1.218, 2.618 + b),
                    (r, -1.218, 2.618 + b),
                    (r, 0.075, 3.312 + b),
                    (l, 0.075, 3.312 + b),
                ],
                caps[i],
                "tile",
            )
            for u in (l, r):
                face = [
                    (u, -1.197, 2.597 + b),
                    (u, 0.054, 2.597 + b),
                    (u, 0.054, 3.301 + b),
                ]
                self.poly(face if u == r else face[::-1], caps[i], "tile")
            self.box(x, -0.564, b + 2.557, 4.848, 1.29, 0.078, IVORY, "paint")
            self.box(x, -1.193, b + 2.525, 4.848, 0.111, 0.091, FASCIA, "paint")
            if i in (2, 6):
                beam(
                    self,
                    (x - 2.353, -0.159, b),
                    (x - 2.353, -0.159, 5.457),
                    0.053,
                    FRAME,
                    6,
                )
            if i in (2, 4, 6):
                # Three party stacks measured in the 2024 cloud.
                cx, cy = {2: (-10.43, 4.68), 4: (-0.31, 4.05), 6: (9.339, 4.511)}[i]
                self.box(cx, cy, 8.107, 0.795, 0.732, 1.453, (149, 99, 68), "brick")
                self.box(cx, cy, 9.546, 0.89, 0.826, 0.103, PALE, "stone")
                for u in (-0.194, 0.183):
                    beam(
                        self,
                        (cx + u, cy, 9.629),
                        (cx + u, cy, 9.97),
                        0.129,
                        (175, 98, 64),
                        9,
                    )
            if i in (1, 5):
                beam(
                    self,
                    (x + 1.954, -0.215, 4.463),
                    (x + 1.985, -0.128, 4.593),
                    0.25,
                    INK,
                    12,
                )
            self.yard(door - 0.557, door + 0.557, -3.714, -0.063)
            if i == 0:
                self.yard(x - 2.388, door - 0.558, -3.711, -0.057, (125, 119, 116))
                shrub(self, bay + 0.638, 1.13, b + 0.123, 0.396, 0.591)
            elif i in (1, 2):
                shrub(self, bay - 0.352, 2.139, b - 0.134, 1.117, 1.449 - i * 0.108)
            else:
                self.box(bay, -3.296, -0.377, 3.222, 0.209, b + 1.047, skirt, "brick")
                self.box(bay, -3.292, b + 0.653, 3.281, 0.254, 0.084, skirt, "stone")
            if i in (4, 5):
                self.box(
                    door,
                    -3.301,
                    b + 0.061,
                    1.167,
                    0.065,
                    0.733,
                    WOOD if i == 4 else FRAME,
                    "paint",
                )
                for p in np.arange(-0.508, 0.553, 0.119):
                    self.box(
                        door + p,
                        -3.359,
                        b + 0.053,
                        0.052,
                        0.064,
                        0.867,
                        WOOD if i == 4 else INK,
                        "paint",
                    )

    def generate(self):
        if self.style == "ocean":
            self.hangar()
        elif self.style == "clinic":
            self.clinic()
        else:
            self.terrace()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
