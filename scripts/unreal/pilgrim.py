"""Pilgrim House. Survey ENU metres, with local +Y toward Canute Road."""

import math

import numpy as np
from union_castle import Geometry

ORIGIN = np.array([-464.18, 162.2, 3.30])
LENGTH = 21.36
DEPTH = 14.65
STOCK = (177, 146, 94)
DRESS = (193, 166, 114)
SILL = (204, 197, 175)
IRON = (48, 46, 42)
SASH = (193, 186, 162)
SLATE = (48, 55, 64)
BASE = (137, 111, 76)


class House(Geometry):
    def box(self, x, y, z, w, d, h, color, role="plain"):
        super().box(x, y, z, w, d, h, color, role)

    def glazing(self, x, z, width=1.31, height=2.32):
        # Set the opening behind the projecting outer brickwork.
        b = self.box
        b(x, 0.015, z, width + 0.09, 0.06, height + 0.035, (49, 46, 40))
        tint = np.array([72, 82, 83]) * self.rng.uniform(0.72, 1.12)
        b(x, 0.058, z + 0.04, width - 0.075, 0.034, height - 0.085, tint, "glass")
        if self.rng.random() < 0.47:
            drop = self.rng.uniform(0.16, 0.62)
            b(
                x,
                0.083,
                z + height - drop,
                width - 0.11,
                0.012,
                drop - 0.035,
                (126, 124, 112),
                "plain",
            )
        if self.rng.random() < 0.47:
            b(
                x,
                0.079,
                z + 0.04,
                width - 0.11,
                0.008,
                height * 0.44,
                (85, 94, 93),
                "glass",
            )
        for dx in (-width / 2 + 0.033, width / 2 - 0.033):
            b(x + dx, 0.10, z, 0.066, 0.072, height, SASH, "paint")
        for y in (0, 0.49, 0.52, 0.975):
            b(x, 0.112, z + height * y, width, 0.059, 0.053, SASH, "paint")
        b(x, 0.110, z, 0.04, 0.041, height, SASH, "paint")
        for dx in (-width / 2 - 0.055, width / 2 + 0.055):
            b(x + dx, 0.11, z, 0.101, 0.217, height + 0.03, STOCK, "buff")
        b(x, 0.138, z - 0.157, width + 0.34, 0.39, 0.173, SILL, "stone")
        b(x, 0.148, z - 0.183, width + 0.36, 0.42, 0.038, (147, 139, 123))

        # Shallow segmental arch with radial mortar joints.
        def point(t, r):
            return (
                x + (width + 0.25 + r * 0.67) * (t - 0.5),
                0.23,
                z + height + r + 0.08 * (1 - (2 * t - 1) ** 2),
            )

        for i in range(13):
            lo, hi = i / 13, (i + 0.94) / 13
            self.poly(
                [point(lo, 0), point(lo, 0.235), point(hi, 0.235), point(hi, 0)],
                np.array(STOCK) * self.rng.uniform(0.84, 1.08),
                "plain",
            )

    def door(self, x):
        b = self.box
        b(x, 0.13, 0.11, 1.66, 0.26, 3.19, (46, 43, 36))
        b(x, 0.264, 0.31, 1.28, 0.07, 2.87, (60, 56, 44), "paint")
        for u in [-0.32, 0.32]:
            for z, h in [(0.45, 0.84), (1.44, 1.18)]:
                b(x + u, 0.31, z, 0.51, 0.06, h, (80, 75, 60), "paint")
                b(x + u, 0.347, z + 0.06, 0.395, 0.039, h - 0.12, (59, 53, 42), "paint")
            b(x + u, 0.31, 2.74, 0.55, 0.05, 0.36, (53, 68, 74), "glass")
        for side in (-1, 1):
            b(x + side * 0.745, 0.26, 0.26, 0.144, 0.32, 2.98, SILL)
            for i in range(8):
                b(
                    x + side * 1.18,
                    0.276,
                    0.19 + i * 0.421,
                    0.71,
                    0.52,
                    0.386,
                    DRESS,
                    "buff",
                )
            b(x + side * 1.18, 0.256, 0.05, 0.82, 0.59, 0.285, BASE, "buff")
        b(x + 0.11, 0.394, 1.34, 0.065, 0.116, 0.24, (177, 137, 62), "paint")
        for z, w, d, h, c in [
            (3.31, 3.04, 0.58, 0.21, DRESS),
            (3.52, 3.25, 0.71, 0.13, SILL),
            (3.65, 3.48, 0.86, 0.195, SILL),
            (3.85, 3.55, 0.88, 0.049, SLATE),
        ]:
            b(x, d / 2, z, w, d, h, c)
        for step in range(3):
            b(
                x,
                0.63 - 0.117 * step,
                -0.075 + 0.14 * step,
                2.5,
                1.32 - 0.234 * step,
                0.15,
                (155, 149, 137),
            )

    def face(self, width, top, openings, door=None, access=False):
        b = self.box
        # Brick piers and spandrels leave real reveals at both levels.
        b(width / 2, 0.09, -0.44, width, 0.31, 0.87, BASE, "buff")
        b(width / 2, 0.157, 0.41, width, 0.28, 0.098, DRESS)
        for story, z in enumerate([1.27, 5.38]):
            h = (2.4 if not story else 2.31) if top > 8 else 1.88
            if top < 8:
                z -= 0.59
            s = 0.49 if not story else 4.37
            t = 4.37 if not story else top
            b(width / 2, 0.095, s, width, 0.209, z - s, STOCK, "buff")
            b(width / 2, 0.095, z + h, width, 0.209, t - z - h, STOCK, "buff")
            prev = 0
            for x in openings:
                b(
                    (prev + x - 0.686) / 2,
                    0.095,
                    z,
                    x - 0.686 - prev,
                    0.209,
                    h,
                    STOCK,
                    "buff",
                )
                if not story and x == door:
                    self.door(x)
                elif not story and access and x == openings[0]:
                    b(x, 0.218, 0.36, 1.28, 0.094, 3.19, IRON, "paint")
                    b(x, 0.271, 0.57, 0.96, 0.043, 2.69, (67, 62, 54), "paint")
                else:
                    self.glazing(x, z, height=h)
                prev = x + 0.686
            b((prev + width) / 2, 0.095, z, width - prev, 0.209, h, STOCK, "buff")
        for side in [0, width]:
            x = side + (0.41 if not side else -0.41)
            for j in range(round((top - 0.47) / 0.462)):
                b(
                    x,
                    0.161,
                    0.5 + j * 0.462,
                    0.923 if j % 2 else 1.013,
                    0.31,
                    0.45,
                    np.array(DRESS) * self.rng.uniform(0.92, 1.04),
                    "buff",
                )
            b(x, 0.197, -0.15, 1.04, 0.36, 0.637, BASE, "buff")
            u = side + (1.06 if not side else -1.06)
            if side and width > 16:
                b(u, 0.25, 0.26, 0.082, 0.09, top - 0.23, (81, 75, 60), "paint")
                for k in range(1, 6):
                    b(u, 0.263, k * 1.42, 0.112, 0.103, 0.058, IRON, "paint")
        for dz, h, face, colour in [
            (-0.34, 0.097, 0.277, STOCK),
            (-0.24, 0.16, 0.31, DRESS),
            (-0.083, 0.087, 0.353, SILL),
            (0, 0.159, 0.414, SILL),
            (0.153, 0.066, 0.467, SLATE),
        ]:
            b(width / 2, face / 2, top + dz, width + 0.34, face, h, colour)

    def hip(self, x0, x1, depth, z, top, run):
        def band(t):
            x = x0 - 0.452 + t * run
            u = x1 + 0.452 - t * run
            y = 0.452 - t * run
            v = -depth - 0.452 + t * run
            return [(x, y), (x, v), (u, v), (u, y)]

        n = 21
        for j in range(n):
            for k in range(4):
                a, b = j / n, (j + 1) / n
                low, high = band(a), band(b)
                bottom, upper = z + (top - z) * a, z + (top - z) * b
                self.poly(
                    [
                        (*low[k - 1], bottom),
                        (*low[k], bottom),
                        (*high[k], upper + 0.01),
                        (*high[k - 1], upper + 0.01),
                    ],
                    np.array(SLATE) * self.rng.uniform(0.93, 1.075),
                    "tile",
                )
        self.poly([(*p, top) for p in band(1)], SLATE, "tile")
        for k in range(4):
            x, y = band(0)[k]
            u, v = band(1)[k]
            self.poly(
                [
                    (x - 0.06, y, z),
                    (x + 0.06, y, z),
                    (u + 0.07, v, top + 0.035),
                    (u - 0.07, v, top + 0.035),
                ],
                (117, 119, 118),
                "paint",
            )


def build():
    m = House()
    b = m.box
    # Backing volumes behind the detailed elevations.
    b(LENGTH / 2, -DEPTH / 2, -0.35, LENGTH, DEPTH, 8.99, STOCK, "buff")
    m.face(LENGTH, 8.49, [2.65, 6.65, 10.68, 14.71, 18.71], door=10.68)
    m.angles = [0, (math.pi / 2, 0, -DEPTH)]
    m.face(DEPTH, 8.49, [3.95, 7.43, 10.91], access=True)
    # Secondary entrance occupies the southernmost opening on the west return.
    b(3.95, 0.289, 0.37, 1.49, 0.126, 3.27, (51, 47, 40), "paint")
    for x in (3.64, 4.26):
        b(x, 0.359, 0.39, 0.59, 0.048, 3.04, (70, 67, 55), "paint")
        for z in (0.51, 1.47):
            b(x, 0.392, z, 0.472, 0.04, 0.83 if z < 1 else 1.84, (52, 51, 45), "paint")
    b(3.84, 0.438, 1.49, 0.09, 0.093, 0.183, (170, 148, 88), "paint")
    b(3.95, 0.229, 3.615, 1.56, 0.424, 0.142, SILL, "stone")
    for side in (0.59, 1.92):
        b(7.1, side, 1.16, 8.32, 0.045, 0.051, IRON, "paint")
        for x in np.linspace(2.97, 11.23, 10):
            b(x, side, 0.05, 0.041, 0.045, 1.15, IRON, "paint")
    b(7.1, 1.25, 0.08, 8.35, 1.4, 0.25, BASE, "stone")
    for x in (1.29, 13.36):
        b(x, 0.216, 4.46, 0.178, 0.086, 0.16, SILL, "stone")
    b(13.95, 0.355, 4.54, 0.74, 0.061, 0.302, (66, 60, 50), "paint")
    for x in np.linspace(13.685, 14.215, 7):
        b(x, 0.39, 4.645, 0.041, 0.016, 0.096, SILL, "paint")
    m.angles = [0, (math.pi, LENGTH, -DEPTH)]
    m.face(LENGTH, 8.49, [2.69, 6.67, 10.68, 14.7, 18.68])
    m.angles = [0]
    # One lower bay to the east. Its street edge sits nearly a metre back.
    b(23.65, -7.25, -0.4, 4.52, 12.66, 8.0, STOCK, "buff")
    m.angles = [0, (0, LENGTH, -0.84)]
    m.face(4.55, 7.64, [2.32], door=2.32)
    m.angles = [0, (-math.pi / 2, 25.91, -0.84)]
    m.face(12.66, 7.64, [2.19, 6.33, 10.48])
    m.angles = [0, (0, LENGTH, -0.84)]
    m.hip(0, 4.55, 12.66, 7.86, 9.53, 2.48)
    m.angles = [0]
    m.hip(0, LENGTH, DEPTH, 8.708, 11.10, 4.93)
    for z, h, w, d, c in [
        (9.55, 2.5, 1.04, 0.83, STOCK),
        (12.05, 0.184, 1.27, 1.01, SILL),
        (12.25, 0.097, 1.16, 0.95, SLATE),
        (12.35, 0.85, 0.43, 0.42, DRESS),
    ]:
        b(17.55, -4.46, z, w, d, h, c, "buff")
    for x in np.linspace(1.67, 8.8, 6):
        b(x, 0.93, -0.12, 0.26, 0.26, 0.61, IRON, "paint")
        b(x, 0.93, 0.49, 0.32, 0.32, 0.055, (39, 36, 34), "paint")
    for role, parts in m.parts.items():
        yaw = -0.00465
        c, s = math.cos(yaw), math.sin(yaw)
        m.parts[role] = [
            (p @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + ORIGIN, rgb)
            for p, rgb in parts
        ]
    return m
