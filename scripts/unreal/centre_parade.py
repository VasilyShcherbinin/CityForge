"""Above Bar street fronts. Photos and uncertainties in highstreet-research.json."""

import itertools
import math

import numpy as np

GLASS = (61, 89, 108)
WHITE = (224, 223, 211)
LEAD = (53, 60, 64)
BRONZE = (118, 68, 45)
CLAY = (178, 89, 58)
LIGHT = (195, 108, 72)
STRAW = (199, 191, 166)
BLUE = (40, 108, 148)


class Wall:
    """Each local front spans 0..width with positive depth towards the road."""

    def __init__(self, mesh, row, letters):
        self.m = mesh
        self.z = row["ground"]
        self.points = np.array(row["outline"][0])
        self.letters = letters

    def start(self, i, j):
        a, b = self.points[[i, j]]
        u, v = b - a
        self.m.angles.append((math.atan2(v, u), *a))
        return math.hypot(u, v)

    def box(self, x, y, z, w, d, h, color, role="paint"):
        self.m.box(x, -y, self.z + z, w, d, h, color, role)

    def panel(self, pairs, depth, color, role="paint"):
        self.m.poly([(x, -depth, self.z + z) for x, z in pairs], color, role)

    def name(self, text, x, depth, base, w, h):
        self.m.angles.append((0, x, 0))
        self.letters(self.m, text, w, self.z + base, h, depth)
        self.m.angles.pop()

    def window(self, x, y, base, w, h, panes, frame, bar=0.063):
        a, b = x - w / 2, x + w / 2
        self.panel(
            [(a, base), (b, base), (b, base + h), (a, base + h)], y, GLASS, "glass"
        )
        for v in np.linspace(a, b, panes + 1):
            self.box(v, y + 0.018, base, bar, 0.105, h, frame)
        for f in (0, 0.74, 1):
            self.box(x, y + 0.027, base + f * h - bar / 2, w + bar, 0.108, bar, frame)

    def shop(self, x, w, y, base, top, color, text):
        self.box(x, y, base, w, 0.16, top - base, color)
        panes = max(3, round(w / 1.17))
        self.window(
            x,
            y + 0.094,
            base + 0.15,
            w - 0.3,
            top - base - 1.14,
            panes,
            WHITE,
        )
        if text:
            # Pair of entrance doors, with the lower rails and pull bars
            # picked out against dark glazing in the shadow of the fascia.
            pitch = (w - 0.3) / panes
            middle = x + pitch * (panes % 2) * 0.5
            height = max(2.13, (top - base - 1.14) * 0.74 + 0.15)
            for direction in (-1, 1):
                dx = middle + direction * pitch / 2
                self.box(dx, y + 0.169, base, pitch, 0.11, height, color)
                self.window(
                    dx,
                    y + 0.239,
                    base + 0.158,
                    pitch - 0.156,
                    height - 0.248,
                    1,
                    WHITE,
                    0.043,
                )
                self.box(dx, y + 0.277, base + 0.939, pitch - 0.181, 0.06, 0.098, color)
                self.box(
                    middle + direction * 0.19,
                    y + 0.34,
                    base + 0.851,
                    0.047,
                    0.084,
                    0.621,
                    WHITE,
                )
            self.box(
                middle, y + 0.213, base + height, 2 * pitch + 0.145, 0.231, 0.129, color
            )
            self.box(x, y + 0.126, base + 0.257, w - 0.257, 0.152, 0.16, color)
        self.box(x, y + 0.144, top - 0.94, w, 0.23, 0.99, color)
        self.box(x, y + 0.201, top + 0.04, w, 0.24, 0.076, WHITE)
        self.name(text, x, y + 0.276, top - 0.43, w, 0.65)


def park(w):
    # Upper brick block seen above a three-bay tiled frontage, 102-108.
    length = w.start(3, 6)
    b = w.box
    b(length / 2, 0.061, 4.28, length, 0.185, 7.02, STRAW, "ashlar")
    step = length / 3
    for i, (text, color) in enumerate(
        [
            ("EUROCHANGE", (54, 145, 125)),
            ("ROYAL BRITISH LEGION", (38, 69, 96)),
            ("102", LEAD),
        ]
    ):
        x = (i + 0.5) * step
        w.shop(x, step - 0.04, 0.1, 0.21, 4.23, color, text)
        for z in [4.92, 8.26]:
            w.window(x, 0.17, z, step - 0.5, 2.15, 4, WHITE)
            b(x, 0.204, z - 0.09, step - 0.44, 0.18, 0.095, LEAD)
        for side in (-1, 1):
            b(x + side * step / 4, -1.564, 11.84, 1.58, 0.22, 1.99, STRAW)
            w.window(x + side * step / 4, -1.439, 11.93, 1.37, 1.78, 2, WHITE)
    for x in np.linspace(0.119, length - 0.119, 4):
        b(x, 0.165, 4.29, 0.27, 0.34, 7.04, WHITE)
    b(length / 2, 0.12, 11.23, length, 0.59, 0.145, STRAW)
    w.m.angles.pop()
    # Step back to the unbroken flank over the corner retail unit.
    short = w.start(1, 2)
    w.shop(short / 2, short, 0.097, 0.27, 4.26, BLUE, "EBB & FLOW")
    # Simplified banner observed against the otherwise blind brick panel.
    b(short / 2, 0.12, 5.46, 6.51, 0.062, 7.04, (229, 218, 197))
    b(short / 2, 0.161, 8.27, 6.48, 0.046, 1.49, (70, 99, 128))
    w.name("UNILIFE", short / 2, 0.212, 9.03, 6.37, 1.09)
    for side, shade in [(-1, (199, 143, 112)), (1, (160, 189, 191))]:
        b(short / 2 + side * 1.61, 0.149, 9.79, 3.19, 0.055, 2.66, shade)
    b(short / 2, 0.16, 6.674, 5.01, 0.044, 0.106, STRAW)
    b(short / 2, 0.16, 6.334, 4.19, 0.044, 0.116, STRAW)
    b(short / 2, 0.116, 14.32, short, 0.31, 0.13, WHITE)
    w.m.angles.pop()
    join = w.start(2, 3)
    b(join / 2, 0.078, 0.25, join, 0.18, 4.02, BLUE)
    b(join / 2, 0.081, 4.27, join, 0.17, 7.05, STRAW, "ashlar")
    w.m.angles.pop()
    north = w.start(12, 1)
    b(north / 2, 0.056, 4.26, north, 0.145, 10.10, (151, 150, 139), "plain")
    step = north / 10
    for i in range(10):
        x = (i + 0.5) * step
        b(x - step / 2, 0.23, 4.27, 0.085, 0.19, 10.15, STRAW)
        for z in (4.9, 8.26, 11.61):
            w.window(x, 0.15, z, step - 0.29, 2.18, 3, WHITE)
    for i in range(3):
        w.shop(north - (i + 0.5) * step, step, 0.091, 0.22, 4.23, BLUE, "")
    b(north / 2, 0.101, 14.32, north, 0.38, 0.12, LEAD)
    w.m.angles.pop()


def prudential(w):
    length = w.start(13, 0)
    b, face = w.box, w.panel
    c = length / 2
    # Terracotta mouldings flank paired central openings. The base of the
    # photographed arched entrance continues below the projecting left bay.
    b(c, 0.048, -0.18, length, 0.178, 16.04, CLAY, "brick")
    for h in (4.77, 8.01, 11.58, 15.67):
        b(c, 0.197, h, length, 0.231, 0.187, LIGHT)
    for x in (c - 2.07, c + 2.07):
        for z, h in ((5.24, 2.61), (8.79, 2.44), (12.21, 2.16)):
            w.window(x, 0.177, z, 3.13, h, 4, CLAY, 0.13)
            b(x, 0.256, z - 0.18, 3.34, 0.35, 0.15, LIGHT)
        for offset in np.linspace(-1.64, 1.64, 10):
            b(x + offset, 0.262, 11.42, 0.148, 0.153, 0.211, CLAY)
    b(c, 0.192, 8.19, 8.21, 0.23, 0.48, BRONZE)
    w.name("PRUDENTIAL ASSURANCE BUILDINGS", c, 0.329, 8.436, 8.39, 0.48)
    for x in (2.19, length - 2.19):
        for side in (-1, 1):
            b(x + side * 1.91, 0.161, 4.84, 0.276, 0.24, 9.54, LIGHT)
        w.window(x, 0.18, 8.76, 2.31, 2.44, 3, CLAY, 0.145)
        # Two angled cheeks and a flat central pane with transoms.
        profile = [(-1.44, 0.154), (-0.56, 0.91), (0.56, 0.91), (1.44, 0.154)]
        for (a, d), (u, v) in itertools.pairwise(profile):
            w.m.angles.append((math.atan2(d - v, u - a), x + (a + u) / 2, -(d + v) / 2))
            width = math.hypot(u - a, v - d)
            b(0, 0.045, 4.79, width + 0.074, 0.244, 3.59, CLAY)
            w.window(0, 0.185, 5.19, width - 0.169, 2.71, 1, CLAY, 0.117)
            for level, depth, height in [
                (4.79, 0.31, 0.18),
                (5.0, 0.38, 0.136),
                (8.066, 0.29, 0.29),
                (8.36, 0.405, 0.15),
            ]:
                b(0, 0.128, level, width + 0.11, depth, height, LIGHT)
            for dx in (-0.27, 0, 0.27):
                b(dx, 0.293, 8.125, 0.114, 0.104, 0.158, BRONZE)
            w.m.angles.pop()
        for a, d in profile:
            b(x + a, d + 0.133, 5.04, 0.213, 0.225, 3.17, LIGHT)
            b(x + a * 0.81, d * 0.73, 4.54, 0.314, 0.41, 0.37, CLAY)
        b(x, 0.53, 8.382, 2.43, 1.168, 0.117, LIGHT)
        b(x, 0.489, 4.834, 2.19, 1.098, 0.12, LIGHT)
        # Twin steep pointed surrounds. Layer the triangular reveals and
        # edge mouldings above each bay around the attic lights.
        for radius, top, depth, col in [
            (2.08, 16.53, 0.263, LIGHT),
            (1.83, 16.02, 0.294, BRONZE),
            (1.61, 15.62, 0.324, CLAY),
        ]:
            face([(x - radius, 11.74), (x + radius, 11.74), (x, top)], depth, col)
        for side in (-1, 1):
            for k in range(8):
                b(
                    x + side * (1.91 - 0.238 * k),
                    0.314,
                    11.87 + 0.562 * k,
                    0.18,
                    0.224,
                    0.189,
                    LIGHT,
                )
        w.window(x, 0.35, 12.13, 1.74, 1.96, 3, LIGHT, 0.117)
        b(x, 0.25, 11.675, 4.2, 0.465, 0.208, LIGHT)
    for x, color, text in (
        (c - 1.72, (107, 159, 184), "KANOO"),
        (c + 5.36, (36, 116, 161), "GREGGS"),
    ):
        w.shop(x, 7.018, 0.225, -0.16, 4.41, color, text)
    # Pointed arch flanked by colonnettes under the oriel.
    x = 2.013
    b(x, 0.203, -0.18, 2.26, 0.124, 2.89, (48, 36, 31))
    for side in (-1, 1):
        for k in range(3):
            b(
                x + side * (1.16 + 0.18 * k),
                0.291,
                0.05,
                0.162,
                0.412,
                2.64,
                CLAY if k == 1 else LIGHT,
            )
        b(x + side * 1.34, 0.365, 2.51, 0.68, 0.398, 0.193, LIGHT)
        b(x + side * 1.34, 0.365, -0.12, 0.68, 0.398, 0.54, BRONZE)
        b(x + side * 0.469, 0.29, 0, 0.881, 0.116, 2.643, (83, 49, 31))
    for k in range(24):
        a = k * math.pi / 24
        t = a + math.pi / 24

        def point(radius, angle, x=x):
            return (
                x + math.cos(angle) * radius,
                2.69 + math.sin(angle) * radius * 1.26,
            )

        face([(x, 2.69), point(1.149, a), point(1.149, t)], 0.283, (48, 36, 31))
        for inner, outer, depth, color in [
            (1.11, 1.28, 0.435, LIGHT),
            (1.28, 1.41, 0.371, BRONZE),
            (1.41, 1.57, 0.468, CLAY),
        ]:
            face(
                [point(inner, a), point(outer, a), point(outer, t), point(inner, t)],
                depth,
                color,
            )
    w.m.angles.pop()


def parade(m, r, j, letters):
    if j not in (170, 176):
        raise ValueError(j)
    (park if j == 170 else prudential)(Wall(m, r, letters))
