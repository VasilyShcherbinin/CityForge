"""West Quay Road. Home furnishings store and its separate multistorey deck."""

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

STORE = "way/30914400"
DECK = "relation/3367404"
KEYS = REPLACE = {STORE, DECK}
BLUE = (18, 66, 138)
JOINT = (19, 48, 97)
GOLD = (249, 193, 22)
YELLOW = (255, 200, 24)
GLASS = (70, 98, 112)
SOFFIT = (53, 56, 58)
STEEL = (133, 143, 148)
PALE = (206, 205, 193)
SHADE = (44, 47, 47)
RED = (165, 48, 36)
TIMBER = (166, 135, 103)


def shop_letters(m, x, d, z, w, h):
    """Deep yellow channel letters on the blue cladding."""
    shapes = [
        sh.box(0, 0, 0.626, 1),
        sh.Polygon(
            [
                (0.8, 0),
                (1.277, 0),
                (1.277, 0.348),
                (1.584, 0),
                (2.221, 0),
                (1.732, 0.58),
                (2.172, 1),
                (1.593, 1),
                (1.277, 0.663),
                (1.277, 1),
                (0.8, 1),
            ]
        ),
        sh.Polygon(
            [
                (2.373, 0),
                (3.441, 0),
                (3.441, 0.245),
                (2.883, 0.245),
                (2.883, 0.392),
                (3.299, 0.392),
                (3.299, 0.633),
                (2.883, 0.633),
                (2.883, 0.758),
                (3.429, 0.758),
                (3.429, 1),
                (2.373, 1),
            ]
        ),
        sh.Polygon(
            [
                (3.543, 0),
                (4.011, 0),
                (4.062, 0.137),
                (4.476, 0.137),
                (4.524, 0),
                (5.076, 0),
                (4.639, 1),
                (3.962, 1),
            ],
            holes=[[(4.127, 0.347), (4.267, 0.759), (4.41, 0.347)]],
        ),
    ]

    def pt(a, b, offset=0):
        return (x + w * (a / 5.076 - 0.5), -d + offset, z + h * (b - 0.5))

    for shape in shapes:
        p = sh.orient_polygons(shape)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(p)):
            m.poly(
                [pt(*q) for q in sh.orient_polygons(tri).exterior.coords[:-1]],
                YELLOW,
                "plain",
            )
        for ring in [p.exterior, *p.interiors]:
            for a, b in pairwise(ring.coords):
                m.poly(
                    [pt(*b), pt(*a), pt(*a, 0.197), pt(*b, 0.197)],
                    (197, 143, 27),
                    "paint",
                )


class Store(Site):
    def edge(self, p, q):
        u = q - p
        self.angles.append((math.atan2(u[1], u[0]), *(p + q) * 0.5))
        return np.linalg.norm(u)

    def restaurant(self):
        # Broad glass ribbon over two shorter runs, large sign between the upper lights.
        b = self.box
        opening(self, -20.987, 0.342, 16.483, 29.138, 2.075, 15, 1, JOINT, GLASS)
        opening(self, 14.099, 0.348, 16.481, 20.982, 2.079, 11, 1, JOINT, GLASS)
        b(-20.991, -0.331, 19.955, 29.553, 0.889, 3.445, JOINT, "paint")
        opening(self, -20.991, 0.795, 20.124, 29.183, 3.071, 15, 1, STEEL, GLASS)
        opening(self, -41.413, 0.247, 6.128, 2.163, 17.574, 2, 7, JOINT, GLASS)
        opening(self, 26.989, 0.259, 20.543, 5.796, 1.755, 4, 1, JOINT, GLASS)
        shop_letters(self, 7.693, 0.315, 22.317, 20.531, 3.897)
        for x in (-35, -20, -4, 10, 24, 37):
            b(x, -0.398, 24.848, 0.108, 0.872, 0.107, STEEL)
            b(x, -0.868, 24.803, 0.445, 0.177, 0.227, SHADE)

    def corner(self, w):
        b = self.box
        x = -w * 0.5
        b(0, -0.069, -0.971, w + 0.119, 0.199, 27.598, GOLD, "paint")
        opening(self, x + 1.932, 0.244, 4.51, 2.131, 17.477, 2, 7, JOINT, GLASS)
        for z in np.arange(1.227, 26.402, 1.239):
            b(0, -0.166, z, w, 0.019, 0.025, (185, 134, 27), "paint")

    def shop(self, p):
        plan = sh.Polygon(p)
        start, end = p[10:12]
        u = (end - start) / np.linalg.norm(end - start)
        n = np.array([-u[1], u[0]])
        inset = 14.145 * n
        canopy = sh.Polygon([start - n, end - n, end + inset, start + inset])
        prism(self, plan, -1.158, 17.936, BLUE, "paint", roof=(148, 144, 141))
        prism(self, plan.difference(canopy), 17.928, 24.923, BLUE, "paint", roof=STEEL)
        b = self.box
        for j, (a, c) in enumerate(pairwise(p)):
            w = self.edge(a, c)
            if j in (3, 4, 5, 6):
                if j == 5:
                    self.corner(w)
                else:
                    b(0, -0.065, -1.109, w + 0.108, 0.192, 27.735, GOLD, "paint")
            elif w > 13:
                b(0, -0.028, 24.897, w, 0.275, 0.266, JOINT, "paint")
                for z in np.arange(6.372, 24.861, 1.231):
                    b(0, -0.017, z, w, 0.044, 0.034, JOINT, "paint")
                for x in np.arange(1.697 - w * 0.5, w * 0.5, 5.697):
                    b(x, -0.026, 5.625, 0.047, 0.064, 19.263, JOINT, "paint")
                if j == 2:
                    self.restaurant()
                if j in (15, 16, 18):
                    shop_letters(self, 0, 0.327, 19.421, min(w * 0.71, 23.241), 4.143)
                if j in (15, 16):
                    for x in (-w * 0.236, w * 0.219):
                        opening(
                            self, x, 0.165, 0.136, 8.551, 4.658, 5, 2, STEEL, SOFFIT
                        )
            self.angles.pop()
        prism(self, sh.Polygon(p[3:8]), 24.891, 26.626, GOLD, "paint", roof=PALE)
        # Raised roof bands follow the common wall over the sheltered access.
        for j, width in ((18, 11.687),):
            a, c = p[j : j + 2]
            u = c - a
            off = np.array([-u[1], u[0]]) / np.linalg.norm(u) * width
            prism(
                self,
                plan.intersection(sh.Polygon([a, c, c + off, a + off])),
                24.876,
                26.738,
                BLUE,
                "paint",
                roof=PALE,
            )
        # Rows of service housings on the central plant roof.
        self.edge(p[10], p[11])
        self.wave()
        for x in (-34, -26, -18, -10, -2, 6, 14, 22, 30):
            for y in range(20, 102, 8):
                if x in (-26, -18, -10) and 30 < y < 82:
                    continue
                b(x, y, 24.937, 6.94, 7.86, 0.147, (66, 70, 76), "paint")
                b(x, y, 25.092, 0.08, 7.853, 0.036, STEEL)
        for x in (-30, -19, -11, 11):
            for y in (41, 72):
                b(x, y, 24.913, 4.218, 8.861, 0.543, PALE, "paint")
                b(x, y, 25.452, 3.895, 7.974, 0.084, SOFFIT, "paint")
                for z in (-2.58, 0, 2.58):
                    b(x, y + z, 25.514, 3.938, 0.163, 0.158, STEEL)
        self.angles.pop()

    def wave(self):
        # 72 by 14 m fabric cover. Arc crests alternate between steel frames.
        def tip(x, y):
            return (
                x,
                y,
                26.624 + (0.871 - 0.111 * y) * math.cos(math.tau * (x + 9.261) / 12.0),
            )

        for x, x1 in pairwise(np.linspace(-36, 36, 145)):
            a, b = tip(x, -0.076), tip(x1, -0.076)
            c, d = tip(x1, 13.924), tip(x, 13.924)
            self.poly([a, b, c, d], (224, 225, 218), "paint")
            self.poly([(u, v, z - 0.057) for u, v, z in (d, c, b, a)], PALE, "paint")
            for f, g in ((a, b), (c, d)):
                self.poly(
                    [f, g, (*g[:2], g[2] - 0.172), (*f[:2], f[2] - 0.172)],
                    STEEL,
                    "paint",
                )
        for x in range(-30, 31, 12):
            a = (x, 1.186, 24.114)
            self.pole(x, 1.186, 0.123, 17.927, 25.278, STEEL)
            for dx in (-5.97, 5.97):
                beam(self, a, tip(x + dx, 0.187), 0.082, SOFFIT)
            beam(self, tip(x, 0.012), tip(x, 13.88), 0.111, SOFFIT)

    def ramp(self, x, sign):
        y = 97.616
        # A rising concrete spiral inside a separate timber screen. The uppermost
        # floor is open to the sky and the steel bands are horizontal.
        for j in range(5):
            for i in range(48):

                def pt(t, r, dz=0, j=j):
                    u = math.tau * t / 48
                    return (
                        x + r * math.sin(u),
                        y - r * math.cos(u),
                        3.433 * (j + (t / 48 if sign > 0 else 1 - t / 48)) + 0.151 + dz,
                    )

                a, b = pt(i, 9.624), pt(i + 1, 9.624)
                self.poly(
                    [a, b, pt(i + 1, 3.674), pt(i, 3.674)], (134, 131, 125), "paint"
                )
                self.poly(
                    [pt(i, 9.624, -0.368), pt(i + 1, 9.624, -0.368), b, a],
                    PALE,
                    "paint",
                )
                self.poly(
                    [a, b, pt(i + 1, 9.624, 0.857), pt(i, 9.624, 0.857)], STEEL, "paint"
                )
        self.lathe(
            x, y, [(3.692, -0.835), (3.692, 15.921), (0.031, 15.921)], SOFFIT, 36
        )
        self.lathe(x, y, [(9.764, -0.781), (9.764, 2.917)], (69, 72, 74), 64)
        for z in (2.932, 6.674, 10.37, 14.212, 18.103):
            self.lathe(x, y, [(9.865, z), (9.865, z + 0.225)], SOFFIT, 64)
        for j in range(108):
            u = math.tau * j / 108
            self.angles.append((u, x, y))
            self.box(9.758, 0, 2.992, 0.137, 0.212, 15.264, TIMBER, "paint")
            if j % 6 == 0:
                self.box(9.831, 0, -0.652, 0.091, 0.134, 18.971, STEEL, "paint")
                for z in (5.062, 9.223, 13.273):
                    self.box(9.948, 0, z, 0.142, 0.769, 1.016, SOFFIT, "paint")
            self.angles.pop()

    def deck(self, p):
        b = self.box
        plan = sh.Polygon(p).intersection(sh.box(-43, -1, 36, 88.713))
        for j in range(1, 6):
            z = j * 3.589
            prism(self, plan, z - 0.433, z, STEEL, "paint", roof=(144, 145, 141))
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(plan)):
                self.poly(
                    [
                        (*a, z - 0.433)
                        for a in sh.orient_polygons(tri).exterior.coords[:-1][::-1]
                    ],
                    SOFFIT,
                    "paint",
                )
        for x in range(-32, 32, 8):
            for y in range(4, 89, 8):
                if plan.contains(sh.Point(x, y)):
                    b(x, y, -1.23, 0.583, 0.607, 19.058, STEEL, "paint")
        for x in (-31, -15, 1, 17):
            for y in np.arange(16, 86, 2.501):
                if plan.contains(sh.Point(x + 4.8, y)):
                    b(x + 2.38, y, 17.95, 4.78, 0.103, 0.016, PALE)
        for i, sign in ((-2, 1), (-21.54, -1)):
            self.ramp(i, sign)
        self.edge(p[1], p[3])
        # Lift wall and glazed stair meet the oversailing yellow entrance marker.
        b(-38.96, -0.032, -0.679, 8.846, 0.502, 21.842, BLUE, "paint")
        opening(self, -34.921, 0.493, 7.792, 6.221, 12.863, 5, 8, STEEL, GLASS)
        b(-37.851, -0.428, -0.813, 10.42, 0.559, 8.148, GOLD, "paint")
        b(-34.362, -0.79, -0.51, 5.901, 0.34, 4.737, SHADE, "paint")
        opening(self, -34.344, 0.985, 0.107, 5.621, 3.928, 5, 1, STEEL, SHADE)
        logo(self, "ENTRANCE", -34.472, 0.824, 5.68, 5.512, 1.079, RED, None)
        logo(self, "P", -40.357, 0.83, 3.976, 1.833, 1.93, SHADE, None)
        # Backlit blue screen. Leave slender horizontal gaps to see the decks.
        for i in range(20):
            x = -29.703 + i * 3.103
            b(x, -0.19, 3.77, 0.112, 0.392, 14.903, JOINT, "paint")
            for j in range(4):
                z = 3.746 + 3.559 * j
                b(x, -0.156, z, 3.119, 0.125, 0.971, BLUE, "paint")
                for dz in np.arange(1.005, 3.46, 0.294):
                    b(x, -0.104, z + dz, 3.098, 0.066, 0.196, (26, 64, 125), "paint")
        b(36.062, 0.168, -0.637, 10.762, 1.813, 22.641, BLUE, "paint")
        for i in range(13):
            x = -29.947 + 4.951 * i
            b(x, 0.92, -0.65, 0.404, 0.686, 5.067, STEEL, "paint")
            b(x, -0.695, 18.075, 0.061, 0.064, 1.198, STEEL, "paint")
        b(0.123, -0.683, 19.267, 60.395, 0.067, 0.065, STEEL, "paint")
        self.angles.pop()
        self.edge(p[47], p[48])
        b(0, -0.16, 3.718, 77.822, 0.411, 15.586, BLUE, "paint")
        shop_letters(self, 13.169, 0.428, 14.958, 17.391, 3.446)
        for x in np.arange(-38, 39, 3.371):
            b(x, -0.39, 3.712, 0.076, 0.172, 15.668, JOINT, "paint")
        self.angles.pop()


def build(m, key):
    data = json.loads(REPORT.read_bytes())
    row = next(r for r in data["extension"] + data["buildings"] if r["id"] == key)
    p = np.asarray(row["outline"][0])
    a, c = p[2:4] if key == STORE else p[:2]
    u = (c - a) / np.linalg.norm(c - a)
    v = np.array([-u[1], u[0]])
    centre = (a + c) * 0.5
    site = Store(*centre, row["ground"], math.atan2(u[1], u[0]))
    local = (p - centre) @ np.stack((u, v)).T
    if key == STORE:
        site.shop(local)
    else:
        site.deck(local)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
