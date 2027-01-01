"""Three roofless sites on the southern waterfront. See watergate.md."""

import itertools
import math

import numpy as np
import shapely as sh
from union_castle import Geometry

PALACE = "way/262730631"
TOWER = "way/262730624"
GATE = "way/345043303"
MORTAR = (111, 103, 88)
SAND = np.array((179, 169, 148))
LIME = (207, 198, 178)
IRON = (58, 56, 49)
RUST = (131, 75, 47)


def arch(x, sill, spring, rise, radius):
    return sh.Polygon(
        [(x - radius, sill), (x + radius, sill)]
        + [
            (x + radius * math.cos(a), spring + rise * math.sin(a))
            for a in np.linspace(0, math.pi, 19)
        ]
    )


class Ruin(Geometry):
    def __init__(self, x, y, z, ratio):
        super().__init__()
        self.angles.append((-math.atan(ratio), x, y))
        self.datum = z

    def poly(self, points, color, role="stone"):
        super().poly([(x, y, z + self.datum) for x, y, z in points], color, role)

    def box(self, x, y, z, w, d, h, color, role="stone"):
        super().box(x, y, z, w, d, h, color, role)

    def wall(self, start, end, profile, holes=(), depth=0.84):
        """Local x follows the outer edge. Solid masonry lies to the left."""
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        self.angles[2:] = [(math.atan2(dy, dx), *start)]
        line = [(0, profile[0]), *profile[1:-1], (length, profile[-1])]
        # Small chips make a broken cap line without altering the wall alignment.
        cap = []
        for (x, z), (u, v) in itertools.pairwise(line):
            n = max(1, round((u - x) / 0.27))
            for i in range(n):
                cap.append(
                    (
                        x + (u - x) * i / n,
                        z + (v - z) * i / n + self.rng.uniform(-0.072, 0.072),
                    )
                )
        outline = sh.Polygon([(0, -0.83), *cap, line[-1], (length, -0.83)])
        for void in holes:
            outline = outline.difference(void)
        if not outline.is_valid or outline.geom_type != "Polygon":
            raise ValueError((start, end))
        outline = sh.orient_polygons(outline)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(outline)):
            face = list(sh.orient_polygons(tri).exterior.coords)[:-1]
            self.poly([(x, 0, z) for x, z in face], MORTAR)
            self.poly([(x, depth, z) for x, z in reversed(face)], MORTAR)
        for ring in [outline.exterior, *outline.interiors]:
            for (x, z), (u, v) in itertools.pairwise(ring.coords):
                self.reveal(x, z, u, v, depth)
        sh.prepare(outline)
        # Battered faces on both sides of the wall. Stone edges terminate at
        # the reveals, which are cut into the backing mesh as real openings.
        for side in (-1, 1):
            z = -0.30
            base = 0 if side < 0 else depth
            while z < outline.bounds[3]:
                h = self.rng.uniform(0.18, 0.35)
                x = 0
                while x < length - 0.1:
                    w = min(self.rng.uniform(0.31, 0.74), length - x)
                    if length - x - w < 0.2:
                        w = length - x
                    corners = [
                        (x + 0.008, z + 0.009),
                        (x + w - 0.009, z + 0.009),
                        (x + w - 0.009, z + h - 0.01),
                        (x + 0.008, z + h - 0.01),
                    ]
                    if sh.contains(outline, sh.Polygon(corners)):
                        y = base + side * self.rng.uniform(0.035, 0.105)
                        inset = self.rng.uniform(0.01, 0.036)
                        shade = SAND * self.rng.uniform(0.72, 1.19)
                        if z < 0.55:
                            shade *= np.array([0.79, 0.85, 0.76])
                        front = [
                            (
                                a + inset * (1 if a < x + w / 2 else -1),
                                y,
                                b + inset * (1 if b < z + h / 2 else -1),
                            )
                            for a, b in corners
                        ]
                        self.block(corners, front, side, base, shade)
                    x += w
                z += h

    def reveal(self, x, z, u, v, depth):
        self.poly([(x, 0, z), (x, depth, z), (u, depth, v), (u, 0, v)], SAND)

    def block(self, corners, front, side, base, shade):
        self.poly(front if side < 0 else front[::-1], shade)
        for i in range(4):
            a, b = corners[i - 1]
            c, d = corners[i]
            flank = [(a, base, b), (c, base, d), front[i], front[i - 1]]
            self.poly(flank if side < 0 else flank[::-1], shade * 0.87)

    def hood(self, x, z, r, h, face=0):
        def point(t, delta):
            return (x + (r + delta) * math.cos(t), face, z + (h + delta) * math.sin(t))

        for j in range(13):
            a, b = math.pi * j / 13, math.pi * (j + 0.965) / 13
            self.poly(
                [point(a, 0), point(a, 0.23), point(b, 0.23), point(b, 0)],
                SAND * self.rng.uniform(1, 1.23),
            )


def palace(masonry=Ruin):
    m = masonry(-1025.476, 162.358, 3.63, 9.258 / 32.51)
    # West gable. A divided Norman window sits in the arched head.
    m.wall(
        (0, 7.78),
        (0, 0),
        [6.42, (3.85, 10.10), 6.45],
        [arch(3.89, 6.45, 7.56, 0.39, 0.74)],
        0.95,
    )
    for y in (-0.119, 1.08):
        m.hood(3.89, 7.56, 0.74, 0.39, y)
    m.box(3.89, 0.46, 6.45, 0.145, 1, 1.17, LIME)
    for x in (3.48, 4.30):
        for y in (-0.13, 1.09):
            m.hood(x, 7.57, 0.32, 0.27, y)
    # Porters Lane entrance and south wall. The upper bay is open to the sky.
    m.wall(
        (0, 0),
        (33.80, 0),
        [
            6.45,
            (1.05, 6.26),
            (1.28, 1.38),
            (4.6, 1.04),
            (6.9, 0.83),
            (8.35, 2.03),
            (8.56, 4.97),
            (9.02, 5.15),
            (12.45, 4.96),
            (12.66, 2.68),
            (13.66, 1.96),
            (14.5, 2.23),
            (14.68, 5.65),
            (15.21, 5.95),
            (15.41, 2.42),
            (16.8, 1.58),
            (21.6, 1.12),
            (23.7, 0.76),
            (27, 0.68),
            (32.5, 1.39),
            1.8,
        ],
        [arch(12.21, -1, 2.18, 0.14, 0.81), arch(10.6, 2.88, 4.12, 0.51, 0.83)],
        0.86,
    )
    for y in (-0.113, 0.98):
        m.hood(10.60, 4.12, 0.83, 0.51, y)
    for x in (11.31, 13.11):
        m.box(x, 0.43, -0.14, 0.18, 1.045, 2.38, LIME)
    for i in range(3):
        m.box(
            12.21, 1.65 - 0.29 * i, -0.63, 1.7, 0.37, 0.78 + 0.125 * i, (141, 133, 116)
        )
    m.box(12.21, 0.43, 0.25, 1.65, 1.93, 0.15, (131, 124, 108))
    m.box(14.96, 0.53, 5.45, 0.84, 1.07, 0.34, LIME)
    # Looking from the northern side, coordinates run east to west.
    m.wall(
        (33.80, 7.78),
        (0, 7.78),
        [
            1.56,
            (3.1, 1.26),
            (7.85, 0.93),
            (10.1, 0.92),
            (13.6, 1.52),
            (14.3, 3.23),
            (17, 3.42),
            (17.16, 1.87),
            (18.63, 1.73),
            (18.8, 4.93),
            (21.84, 5.52),
            (22.6, 4.70),
            (23.3, 2.37),
            (24.88, 1.84),
            (28, 1.18),
            (30.72, 3.71),
            (32.5, 5.11),
            6.52,
        ],
        [sh.box(15.18, 1.14, 15.92, 2.12), sh.box(20.21, 1.32, 20.99, 2.32)],
        0.93,
    )
    for x in (15.55, 20.6):
        m.box(x, 0.45, 2.31 if x > 18 else 2.11, 1.12, 1.17, 0.139, (113, 104, 92))
    m.wall((33.8, 0), (33.8, 3.2), [1.76, 1.48], depth=0.62)
    m.wall((33.8, 4.55), (33.8, 7.78), [0.92, 1.42], depth=0.62)
    m.wall((15.06, 0.86), (15.06, 3.17), [2.23, 1.62], depth=0.56)
    m.wall((15.06, 4.66), (15.06, 6.9), [0.88, 1.65], depth=0.56)
    return m


def watergate():
    m = Ruin(-995.134, 136.713, 3.31, 0.285)
    m.wall(
        (0, 0),
        (5.2, -0.34),
        [9.32, (2.56, 9.62), 10.09],
        [arch(x, 7.29, 8.12, 0.5, 0.39) for x in (1.78, 3.38)],
        1.12,
    )
    for x in (1.78, 3.38):
        m.hood(x, 8.12, 0.39, 0.50, -0.115)
    for x in (0.36, 4.88):
        m.box(x, -0.34, -0.28, 0.59, 0.74, 9.99, SAND, "ashlar")
    for x in (1.22, 2.58, 3.94):
        for i in range(3):
            m.box(
                x, -0.16 - 0.11 * i, 6.76 + i * 0.176, 0.32, 0.44 + 0.20 * i, 0.18, LIME
            )
    m.wall(
        (5.3, 6.22),
        (0, 6.22),
        [4.77, (1.07, 7.35), (2.16, 6.54), (3.5, 7.51), 5.24],
        [arch(2.55, -1, 2.59, 0.69, 0.77), sh.box(1.07, 4.26, 1.78, 5.18)],
        1.11,
    )
    m.hood(2.55, 2.59, 0.77, 0.69, -0.12)
    m.wall((0, 6.22), (0, 0), [5.21, (4.9, 7.6), 9.36], depth=0.83)
    # Surveyed southern drum. Only the stubs of the northern return survive.
    points = [
        (5.19, -0.35),
        (5.33, 1.36),
        (6.57, -0.28),
        (8.41, -1.22),
        (10.46, -1.28),
        (12.35, -0.44),
        (13.68, 1.14),
        (14.19, 3.14),
        (13.79, 5.16),
        (14.37, 11.78),
    ]
    heights = [10.06, 8.24, 9.35, 10.16, 9.13, 8.46, 7.62, 5.26, 1.54, 0.71]
    for i, (a, b) in enumerate(itertools.pairwise(points)):
        openings = [arch(1, 5.46, 6.24, 0.14, 0.33)] if i in (2, 4, 5) else []
        m.wall(a, b, [heights[i], heights[i + 1]], openings, 1.24)
    m.wall(
        (14.37, 11.78),
        (5.34, 11.78),
        [0.71, (5.9, 0.85), (7.91, 1.53), 3.28],
        depth=0.72,
    )
    m.wall(
        (5.34, 11.78), (5.3, 6.22), [3.25, (1.35, 1.26), (3.64, 0.87), 4.8], depth=0.77
    )
    m.angles = m.angles[:2]
    m.box(14.2, 4.96, 0.68, 1.45, 0.098, 0.38, IRON, "paint")
    for x in (13.62, 14.78):
        m.box(x, 4.96, -0.38, 0.051, 0.052, 1.19, IRON, "paint")
    return m


def caisson():
    m = Ruin(-780.667, -297.639, 3.24, 6.92 / 29.808)
    b = m.box
    b(17.72, 3.02, -4.02, 35.44, 6.04, 3.93, (80, 62, 46), "paint")
    b(17.72, 3.02, -0.11, 35.44, 6.04, 0.12, (103, 83, 58), "plain")
    for i, x in enumerate(np.linspace(0.75, 34.69, 24)):
        c = np.array(RUST) * m.rng.uniform(0.69, 1.07)
        b(x, -0.023, -3.73, 1.463, 0.066, 3.64, c, "paint")
        b(x, 0.28, 0.01, 1.435, 0.52, 0.048, c, "paint")
        b(x, 5.55, 0.01, 1.435, 0.66, 0.05, c, "paint")
        if i % 3 == 0:
            b(x, 1.21, 0.01, 0.52, 0.52, 0.16, (112, 94, 70), "paint")
    for y in (0.21, 5.72):
        for x in np.linspace(0.2, 35.24, 27):
            b(x, y, 0.02, 0.06, 0.065, 1.095, (122, 119, 104), "paint")
        for z in (0.50, 1.085):
            b(17.72, y, z, 35.14, 0.052, 0.046, (165, 157, 131), "paint")
        b(17.72, y, 0.033, 35.21, 0.081, 0.12, RUST, "paint")
    for x in (1.67, 33.76):
        for y in np.arange(0.4, 5.7, 0.24):
            b(x, y, 0.035, 0.167, 0.099, 1.03, RUST, "paint")
        for z in (0.15, 0.94):
            b(x, 3.01, z, 0.121, 5.43, 0.115, IRON, "paint")
    return m


def build():
    return {PALACE: palace(), TOWER: watergate(), GATE: caisson()}
