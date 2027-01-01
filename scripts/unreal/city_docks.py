"""Two different dockside profiles. Long quay-axis dimensions in metres ODN."""

import json
import math
from itertools import pairwise

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

OCEAN = "way/314606884"
CITY = "way/10522950"
KEYS = REPLACE = {CITY, OCEAN}
SILVER = (189, 193, 196)
RIB = (143, 151, 156)
PALE = (216, 218, 215)
DARK = (40, 42, 44)
GLASS = (51, 77, 83)
GREEN = (63, 119, 106)
BRICK = (162, 82, 59)
NAVY = (21, 40, 84)
GOLD = (217, 178, 57)

# Local Ocean y runs inland. The low edge of the arch rolls down the road wall.
CURVE = [
    (-0.178, 14.826),
    (2.1, 15.216),
    (6.023, 15.995),
    (10.137, 16.419),
    (13.917, 16.531),
    (17.914, 16.31),
    (21.937, 15.828),
    (25.842, 14.974),
    (28.627, 13.865),
    (30.49, 12.856),
    (31.763, 11.58),
    (32.543, 10.11),
    (33.079, 8.101),
    (33.142, 5.232),
    (33.152, 2.357),
]


class Ocean(Site):
    def end(self, x, face):
        # Flat end wall with glass over two baggage bays. Clip glazing under the roll.
        b = self.box
        self.angles.append((face * math.pi / 2, x, 0))
        for (p, h), (q, k) in pairwise(CURVE[:11]):
            lo, hi = (p, q) if face > 0 else (-q, -p)
            z, Z = (h, k) if face > 0 else (k, h)
            self.poly(
                [(lo, 0, 2.338), (hi, 0, 2.338), (hi, 0, Z), (lo, 0, z)], RIB, "paint"
            )
            if q < 29:
                self.poly(
                    [
                        (lo, -0.117, 8.238),
                        (hi, -0.117, 8.238),
                        (hi, -0.117, Z - 0.691),
                        (lo, -0.117, z - 0.691),
                    ],
                    GLASS,
                    "glass",
                )
                b(lo, -0.155, 8.133, 0.137, 0.177, z - 8.577, SILVER, "paint")
                b((lo + hi) / 2, -0.169, 8.136, 0.082, 0.107, (z + Z) / 2 - 8.833, RIB)
        b(32.177 * face, 0.195, 2.321, 1.909, 0.417, 7.372, RIB, "paint")
        for u in (8.29, 10.093, 12.092, 13.739):
            b(14.37 * face, -0.163, u, 28.437, 0.139, 0.072, RIB, "paint")
        for i in range(17):
            b(
                15.219 * face,
                -0.093,
                3.376 + i * 0.276,
                30.41,
                0.092,
                0.045,
                SILVER,
                "paint",
            )
        for y in (6.513, 23.103):
            b(y * face, -0.147, 3.419, 7.713, 0.191, 4.219, DARK, "paint")
            for z in np.arange(3.74, 7.58, 0.337):
                b(y * face, -0.252, z, 7.269, 0.103, 0.274, (95, 100, 105), "paint")
        b(face * 14.604, -0.183, 3.713, 2.567, 0.171, 3.511, SILVER, "paint")
        self.angles.pop()

    def generate(self):
        b = self.box
        for (y, z), (Y, Z) in pairwise(CURVE):
            self.poly(
                [(-0.045, y, z), (170.502, y, z), (170.502, Y, Z), (-0.045, Y, Z)],
                SILVER,
                "paint",
            )
            for x in (-0.043, 170.51):
                beam(self, (x, y, z), (x, Y, Z), 0.167, PALE, 6)
        for x in np.linspace(0.594, 170.104, 104):
            for (y, z), (Y, Z) in pairwise(CURVE[7:]):
                self.poly(
                    [
                        (x, y + 0.019, z + 0.011),
                        (x + 0.051, y + 0.019, z + 0.011),
                        (x + 0.051, Y + 0.019, Z + 0.011),
                        (x, Y + 0.019, Z + 0.011),
                    ],
                    RIB,
                    "paint",
                )
        for x in np.arange(9, 162, 15.442):
            self.lathe(
                x,
                15.951,
                [
                    (1.34, 16.137),
                    (1.34, 16.92),
                    (1.58, 16.975),
                    (1.58, 17.142),
                    (0.038, 17.162),
                ],
                PALE,
                24,
            )
        self.end(0, -1)
        self.end(170.492, 1)
        b(85.25, 0.257, 2.117, 170.41, 0.538, 12.717, RIB, "paint")
        opening(self, 85.25, 0.079, 7.971, 169.96, 6.417, 110, 4, DARK, GLASS)
        for x in np.arange(1.173, 170, 6.719):
            b(x, -0.237, 2.738, 0.201, 0.481, 12.115, SILVER, "paint")
        for x in (16.59, 54.246, 95.37, 135.642):
            opening(self, x, 0.372, 3.561, 8.671, 3.772, 5, 2, DARK, GLASS)
        self.angles.append((math.pi, 85.278, 33.179))
        for x in (-70.114, -36.817, 13.861, 48.394, 73.245):
            opening(self, x, 0.178, 3.386, 2.141, 2.474, 2, 1, DARK, RIB)
            b(x, -0.591, 5.944, 3.773, 1.524, 0.229, RIB, "paint")
        for x in (-59.842, -13.814, 37.534):
            opening(self, x, 0.162, 7.268, 18.106, 0.854, 10, 1, SILVER, DARK)
        for x in np.arange(-84, 84, 2.419):
            self.pole(x, -1.541, 0.11, 2.568, 4.569, DARK, 8)
        self.angles.pop()


def long_pitch(m, plan, base, top, wall, ridge, slope):
    # The east hall starts more than 150 m along the quay. Clip only across it.
    for y, Y in ((-1, ridge), (ridge, 60)):
        part = sh.orient_polygons(plan.intersection(sh.box(-1, y, 280, Y)))

        def h(v):
            return top - slope * abs(v - ridge)

        for p, q in pairwise(part.exterior.coords):
            if p[1] == q[1] == ridge:
                continue
            m.poly(
                [(*p, base), (*q, base), (*q, h(q[1])), (*p, h(p[1]))], wall, "paint"
            )
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            m.poly(
                [(a, b, h(b)) for a, b in sh.orient_polygons(tri).exterior.coords[:-1]],
                PALE,
                "paint",
            )


class City(Site):
    def generate(self, plan):
        b = self.box
        # Separate warehouse spans, curved passenger block and low west return.
        for x, X in ((41.192, 98.343), (159.047, 272.038)):
            face = plan.intersection(sh.box(x, -1, X, 47.619))
            prism(self, face, 2.481, 8.025, BRICK, "brick", roof=None)
            long_pitch(self, face, 8.009, 16.113, SILVER, 23.336, 0.207)
            for i in np.arange(x + 2.61, X - 1, 4.588):
                for lo, hi in [(4.895, 19.514), (27.617, 41.729)]:

                    def point(u, v):
                        return (u, v, 16.157 - 0.207 * abs(v - 23.336))

                    self.poly(
                        [
                            point(i, lo),
                            point(i + 0.731, lo),
                            point(i + 0.731, hi),
                            point(i, hi),
                        ],
                        (172, 182, 188),
                        "paint",
                    )
            for u in np.arange(x + 1, X, 5.674):
                b(u, -0.098, 3.181, 0.245, 0.252, 8.137, RIB, "paint")
            b((X + x) / 2, -0.258, 11.241, X - x, 0.552, 0.241, GREEN, "paint")
        mid = plan.intersection(sh.box(98.343, -1, 159.047, 48.144))
        prism(self, mid, 2.483, 11.615, SILVER, "paint", roof=RIB)
        prism(
            self,
            plan.intersection(sh.box(-1, -1, 41.192, 20)),
            2.48,
            11.487,
            SILVER,
            "paint",
            1,
            8.6,
            0.137,
            PALE,
        )
        for j in range(3, 10):
            a, c = self.ring0[j : j + 2]
            self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) * 0.5))
            width = np.linalg.norm(c - a)
            opening(
                self,
                0,
                0.127,
                3.577,
                width - 0.13,
                6.844,
                max(1, round(width / 1.458)),
                3,
                RIB,
                GLASS,
            )
            b(0, -0.237, 10.619, width + 0.069, 0.559, 0.336, GREEN, "paint")
            self.angles.pop()
        # Quay wall and projecting ship-side passenger gallery.
        b(154.116, -1.266, 8.116, 202.956, 2.884, 3.825, SILVER, "paint")
        opening(self, 154.116, 2.765, 8.517, 202.394, 2.987, 118, 2, DARK, GLASS)
        for i in range(22):
            b(56.147 + 9.351 * i, -2.341, 2.847, 0.338, 0.33, 5.421, RIB, "paint")
        self.angles.append((math.pi / 2, 271.873, 0))
        b(22.19, 0.451, 2.75, 44.391, 1.199, 8.825, BRICK, "brick")
        b(23.25, 0.074, 9.702, 46.364, 0.651, 1.641, PALE, "paint")
        self.poly(
            [(0, -0.342, 11.318), (46.801, -0.342, 11.318), (23.333, -0.342, 16.175)],
            PALE,
            "paint",
        )
        for x in (-0.17, 46.85):
            beam(self, (x, -0.502, 11.384), (23.337, -0.502, 16.26), 0.161, GREEN)
        logo(self, "ABP", 23.386, 0.452, 15.008, 4.911, 1.385, NAVY, None)
        logo(
            self,
            "CITY CRUISE TERMINAL",
            23.317,
            0.454,
            13.283,
            23.615,
            1.461,
            NAVY,
            None,
        )
        b(20, -2.047, 10.264, 40.472, 4.285, 0.239, GREEN, "paint")
        for x in (2, 13.47, 26.133, 38.196):
            b(x, -3.937, 2.784, 0.219, 0.241, 7.503, RIB)
        for x in (10.645, 20.991, 31.117):
            b(x, -0.29, 3.272, 9.351, 0.398, 6.639, DARK, "paint")
            for j in range(10):
                b(x, -0.503, 3.356 + j * 0.636, 9.19, 0.091, 0.58, RIB, "paint")
        self.angles.pop()
        # Narrow screen over the land-side drop-off kerb.
        b(216.367, 48.274, 6.193, 116.832, 6.392, 0.235, PALE, "paint")
        for x in np.arange(158, 274, 6.806):
            b(x, 50.181, 2.693, 0.166, 0.169, 3.542, RIB, "paint")
        self.angles.append((math.pi, 215, 47.867))
        b(0, 1.245, 2.577, 111.793, 2.532, 8.417, BRICK, "brick")
        opening(self, 0, 0.166, 8.071, 110.813, 2.546, 67, 2, RIB, GLASS)
        for i in range(10):
            opening(self, -50 + i * 11, 0.25, 3.341, 8.623, 2.644, 5, 1, SILVER, RIB)
        self.angles.pop()


def build(m, key):
    data = json.loads(REPORT.read_bytes())
    row = next(r for r in data["extension"] if r["id"] == key)
    p = np.array(row["outline"][0])
    i = 16 if key == CITY else 4
    q = p[i + 1] - p[i]
    u = q / np.linalg.norm(q)
    v = np.array([-u[1], u[0]])
    model = (City if key == CITY else Ocean)(*p[i], 0, math.atan2(*u[::-1]))
    if key == CITY:
        model.ring0 = (p - p[i]) @ np.stack((u, v)).T
        model.generate(sh.Polygon(model.ring0))
    else:
        model.generate()
    for role, parts in model.parts.items():
        m.parts[role].extend(parts)
