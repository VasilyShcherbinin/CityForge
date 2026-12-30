"""East face of the Civic Centre, OSM relation 3369797, above SurveyBenchmark04.

Coordinates in the centre_details.guildhall frame. X runs along the front
toward north, positive depth faces Guildhall Square. See portrait-guildhall.md.
"""

import itertools
import math

import numpy as np
from centre_export import glyph

LIME = (203, 196, 179)
LIGHT = (226, 220, 201)
SHADE = (145, 139, 125)
SEAM = (99, 92, 79)
IRON = (47, 42, 36)
BRONZE = (105, 85, 53)
GLASS = (62, 76, 84)
COPPER = (96, 142, 133)
BASE = 16.82


def build(m):
    def box(x, depth, z, w, d, h, col=LIME, role="plain"):
        m.box(x, -depth, BASE + z, w, d, h, col, role)

    def panel(x, depth, z, w, h, col, role="plain"):
        m.poly(
            [
                (x + u, -depth, BASE + z + v)
                for u, v in [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
            ],
            col,
            role,
        )

    def strip(points, depth, colour):
        m.poly([(u, -depth, BASE + v) for u, v in points], colour, "paint")

    def stroke(a, b, depth, width, colour):
        a, b = np.asarray(a), np.asarray(b)
        u, v = b - a
        n = np.array([-v, u]) * 0.5 * width / math.hypot(u, v)
        strip([a - n, b - n, b + n, a + n], depth, colour)

    def window(x, d, z, w, h, bars=1, rows=1):
        # A dark inner liner, individually recessed panes, raised front edge.
        panel(x, d, z, w, h, IRON)
        panel(x, d + 0.018, z + 0.066, w - 0.132, h - 0.13, GLASS, "glass")
        for side in (-1, 1):
            box(
                x + side * (w / 2 + 0.031),
                d + 0.045,
                z - 0.025,
                0.105,
                0.165,
                h + 0.09,
                LIGHT,
            )
        for j in range(1, bars + 1):
            panel(
                x - w / 2 + w * j / (bars + 1),
                d + 0.049,
                z + 0.04,
                0.055,
                h - 0.08,
                LIME,
                "paint",
            )
        for j in range(1, rows + 1):
            panel(x, d + 0.054, z + h * j / (rows + 1), w - 0.04, 0.058, LIME, "paint")
        box(x, d + 0.056, z - 0.11, w + 0.32, 0.26, 0.11, LIGHT)
        box(x, d + 0.05, z + h, w + 0.23, 0.18, 0.087, LIME)

    def arch(x, d, z, half, rise, clipped=False):
        # Elliptical stone rim. The low drive-through is a dark reveal in the
        # original solid wall. No new route through the building is implied.
        for i in range(24):
            a, b = (math.pi * (1 - i / 24), math.pi * (1 - (i + 1) / 24))

            def pt(t, k=0):
                return x + (half + k) * math.cos(t), z + (rise + k) * math.sin(t)

            strip([(x, z), pt(b), pt(a)], d, GLASS if clipped else (25, 24, 24))
            strip(
                [pt(b), pt(b, 0.15), pt(a, 0.15), pt(a)],
                d + 0.05,
                LIGHT if clipped else SHADE,
            )
            if i % 2 == 0:
                stroke(pt(a), pt(a, 0.15), d + 0.056, 0.018, SEAM)
        if clipped:
            for j in range(-3, 4):
                t = j * 0.246
                panel(
                    x + t * half, d + 0.069, z, 0.095, math.sqrt(1 - t * t) * rise, LIME
                )
            panel(x, d + 0.08, z + 0.83, half * 1.81, 0.092, LIME)
            box(x, d + 0.12, z - 0.13, 2 * half + 0.43, 0.38, 0.13, LIGHT)
        else:
            panel(x, d, -1, half * 2, z + 1, (25, 24, 24))
            for sign in (-1, 1):
                box(
                    x + sign * (half + 0.114),
                    d + 0.062,
                    -0.62,
                    0.23,
                    0.23,
                    z + 0.62,
                    SHADE,
                )
                panel(
                    x + sign * (half - 0.21),
                    d + 0.016,
                    -0.55,
                    0.42,
                    z + 0.55,
                    (47, 46, 42),
                )
            panel(x, d + 0.024, -0.44, 2 * half - 0.95, 1.62, (79, 72, 61))
            panel(x, d + 0.048, 0.93, 2 * half - 0.93, 0.12, (34, 35, 35))
            for j in range(-3, 4):
                panel(x + 0.59 * j, d + 0.064, 1.18, 0.45, 0.64, (39, 43, 42))
            box(x, d + 0.13, 0.53, 2 * half + 0.29, 0.12, 0.078, LIGHT, "paint")

    def wing(sign):
        # Original returns at -8.71, the earlier sill tips are at -7.905.
        end = 28.58 if sign < 0 else 30.32
        span = end - 12.3
        middle = sign * (end + 12.3) * 0.5
        box(middle, -8.05, -1.07, span, 0.47, 10.38, LIME, "stone")
        box(middle, -7.76, 9.12, span, 0.276, 0.26, SHADE)
        box(middle, -7.74, 8.86, span, 0.34, 0.27, LIGHT)
        for z in (1.01, 3.62, 7.4, 8.54):
            panel(middle, -7.795, z, span, 0.04, SHADE)
        # Two narrow openings and three vents below the verdigris roof.
        for z in (2.19, 5.3):
            window(sign * 15.23, -7.745, z, 0.81, 1.34)
        for j in range(3):
            panel(sign * (13.62 + j * 1.11), -7.776, 8.54, 0.55, 0.274, IRON)
        box(sign * 15.33, -7.93, 9.38, 6.06, 0.8, 0.57, COPPER, "paint")
        for x in np.arange(12.49, 18.33, 0.48):
            box(sign * x, -7.49, 9.38, 0.042, 0.126, 0.58, (65, 104, 97), "paint")
        width = end - 18.34
        centre = sign * (18.34 + 0.5 * width)
        # Low connecting arch and high half-round windows in the setback.
        box(centre, -7.67, -0.78, width, 0.32, 5.83, (161, 155, 139), "stone")
        box(centre, -7.49, 4.92, width, 0.47, 0.21, SHADE)
        box(centre, -7.48, 5.13, width, 0.56, 0.15, LIGHT)
        for z in (2.92, 3.63, 4.36):
            panel(centre, -7.486, z, width, 0.041, SEAM)
        arch(centre, -7.452, 2.13, 2.86, 0.66)
        for j in (-1, 1):
            panel(centre + j * 3.834, -7.425, -0.6, 1.02, 2.89, (43, 43, 37))
            arch(centre + j * 2.48, -7.74, 5.59, 1.94, 2.38, True)
        box(centre, -7.93, 9.37, width, 0.77, 0.34, COPPER, "paint")
        # Two-storey side windows facing into the square. Preserve the
        # measured jogs at the north and south ends of the courtyard.
        for a, b, out in [
            (-8.65, 6.53, end),
            (6.55, 13.26 if sign < 0 else 13.86, 28.58 if sign < 0 else 29.84),
        ]:
            m.angles.append((-sign * math.pi / 2, sign * out, -(a + b) / 2))
            facade(b - a, 0, 5 if a < 0 else 2)
            m.angles.pop()
        if sign < 0:
            sections = [(28.58, 34.62, 13.33, 2), (34.62, 56.8, 12.78, 7)]
        else:
            sections = [(29.84, 52.02, 13.95, 7)]
        for a, b, offset, bays in sections:
            m.angles.append((0, sign * (a + b) / 2, -offset))
            facade(b - a, 0, bays)
            m.angles.pop()

    def facade(width, d, bays):
        box(0, d + 0.063, -1.15, width, 0.172, 9.47, LIME, "stone")
        box(0, d + 0.084, -0.6, width, 0.274, 1.03, SHADE)
        box(0, d + 0.183, 0.43, width, 0.23, 0.132, LIGHT)
        box(0, d + 0.178, 7.91, width, 0.38, 0.243, LIGHT)
        box(0, d + 0.152, 8.16, width, 0.34, 0.42, SHADE)
        box(0, d + 0.16, 8.59, width, 0.38, 0.085, (118, 116, 108))
        pitch = width / bays
        for j in range(bays):
            x = (j + 0.5) * pitch - width / 2
            box(x, d + 0.155, 0.61, 1.79, 0.10, 6.88, (176, 169, 152))
            for z in (0.64, 4.69):
                window(x, d + 0.25, z, 1.45, 2.32, 2, 2)
            box(x, d + 0.26, 3.46, 1.15, 0.14, 0.69, SHADE)
            panel(x, d + 0.341, 3.59, 0.91, 0.41, SEAM)
            for k in range(-4, 5):
                panel(x + k * 0.09, d + 0.354, 3.62, 0.032, 0.35, SHADE)
            for side in (-1, 1):
                box(
                    x + side * (pitch * 0.5 - 0.23),
                    d + 0.202,
                    0.56,
                    0.39,
                    0.20,
                    7.23,
                    LIGHT,
                )
                box(
                    x + side * (pitch * 0.5 - 0.23),
                    d + 0.228,
                    7.48,
                    0.45,
                    0.31,
                    0.246,
                    LIME,
                )

    def entrance():
        # The principal wall is deeply channelled ashlar. Joints stop behind
        # the existing door and window reveals, which project farther out.
        for j in range(23):
            z = 0.98 + j * 0.454
            panel(0, 0.228, z, 20.14, 0.044, (149, 141, 123))
            for x in np.arange(-9.38 + 0.48 * (j % 2), 9.98, 0.965):
                panel(x, 0.229, z + 0.044, 0.039, 0.41, (155, 148, 130))
        for x in np.linspace(-7.1, 7.1, 5):
            window(x, 0.494, 9, 1.23, 1.44, 3, 3)
        for x in (-7.1, 0, 7.1):
            if x:
                for j in range(-2, 3):
                    stroke(
                        (x + j * 0.404, 4.35), (x + j * 0.625, 5.05), 0.348, 0.045, SEAM
                    )
            else:
                box(0, 0.319, 4.37, 2.42, 0.14, 1.47, SHADE)
                panel(0, 0.412, 4.54, 2.09, 1.15, LIME)
                box(0, 0.398, 5.85, 2.7, 0.426, 0.198, LIGHT)
            for sign in (-1, 1):
                u = x + 0.475 * sign
                panel(u, 0.431, 1.03, 0.72, 2.082, (63, 52, 40))
                panel(u, 0.432, 3.29, 0.71, 0.55, (75, 65, 50))
                for k in range(-2, 3):
                    panel(u + 0.123 * k, 0.457, 3.29, 0.026, 0.55, BRONZE)
                for j in range(6):
                    z = 1.03 + j * 0.342
                    for k in (-1, 1):
                        for i in (0, 0.171):
                            v = u + k * (0.16 if i == 0 else 0.33)
                            stroke(
                                (v, z + i),
                                (u + k * (0.33 if i == 0 else 0.16), z + i + 0.171),
                                0.454,
                                0.036,
                                IRON,
                            )
                    panel(u, 0.456, z, 0.324, 0.035, IRON)
        for j in range(7):
            box(0, 5.12 + j * 0.327, 0.853 - j * 0.173, 22.24, 0.05, 0.054, SHADE)
        # Rails lie over the existing steps.
        for x in (-4.28, -3.43, 3.43, 4.28):
            for out, z in ((5.07, 0.86), (7.07, -0.18)):
                box(x, out, z, 0.048, 0.048, 0.88, (148, 148, 143), "paint")
            m.poly(
                [
                    (x - 0.031, -d, BASE + h)
                    for d, h in [
                        (5.05, 1.698),
                        (7.09, 0.654),
                        (7.09, 0.722),
                        (5.05, 1.765),
                    ]
                ],
                LIGHT,
                "paint",
            )
            m.poly(
                [
                    (x + t, -d, BASE + h)
                    for t, d, h in [
                        (-0.031, 5.05, 1.765),
                        (0.031, 5.05, 1.765),
                        (0.031, 7.09, 0.722),
                        (-0.031, 7.09, 0.722),
                    ]
                ],
                LIGHT,
                "paint",
            )

    def order():
        # Volutes and shadow mouldings seen in the night close-up.
        for centre in np.linspace(-8.9, 8.9, 6):
            for side in (-1, 1):
                x = centre + side * 0.65
                t = np.linspace(0, math.tau * 1.65, 31)
                r = np.linspace(0.239, 0.021, len(t))
                xy = np.c_[x + r * np.sin(t) * side, 11.50 + r * np.cos(t)]
                for a, b in itertools.pairwise(xy):
                    stroke(a, b, 3.789, 0.043, SEAM)
            panel(centre, 3.792, 11.634, 1.235, 0.042, SHADE)
        # Dark weathered parapet, dentils and a low hipped copper roof.
        box(0, 4.384, 13.77, 26.42, 0.298, 0.352, (135, 131, 119), "stone")
        box(0, 4.132, 14.36, 25.48, 0.282, 0.573, (116, 114, 106), "stone")
        box(0, 4.146, 14.927, 25.52, 0.355, 0.113, SHADE)
        box(0, 4.107, 12.367, 25.58, 0.188, 0.072, LIGHT)
        for x in np.arange(-12.4, 12.54, 0.28):
            box(x, 4.12, 13.58, 0.17, 0.205, 0.149, SHADE)
        for sign in (-1, 1):
            stroke((0, 18.54), (sign * 8.23, 15.13), 4.071, 0.187, SHADE)
            for t in np.arange(0.12, 8.21, 0.475):
                box(sign * t, 4.084, 18.157 - t * 0.414, 0.224, 0.21, 0.29, LIGHT)
            for t in np.arange(8.45, 12.38, 0.475):
                box(sign * t, 4.16, 14.999, 0.224, 0.21, 0.25, LIGHT)
            # Vertical venue lettering. The lettering uses Blender's type.
            items = [glyph(c) for c in "O2GUILDHALL"]
            scale = 4.06 / sum(w for _, w in items)
            x = sign * 11.36
            box(x, 3.886, 5.23, 0.168, 0.133, 4.17, SEAM, "paint")
            at = 9.34
            for tri, advance in items:
                for depth, tone, offset in (
                    (3.958, IRON, 0.049),
                    (4.011, (194, 184, 151), 0),
                ):
                    for shape in tri:
                        pts = [
                            (x + (v - 0.33) * scale + offset, at - u * scale - offset)
                            for u, v in shape
                        ]
                        a, b, c = np.array(pts)
                        p, q = b - a
                        if abs(p * (c - a)[1] - q * (c - a)[0]) > 0.000065:
                            strip(pts, depth, tone)
                at -= advance * scale

    m.angles.append((math.pi / 2 - 0.012, -1096.1, 1386.6))
    try:
        entrance()
        order()
        for sign in (-1, 1):
            wing(sign)
    finally:
        m.angles.pop()

    bell_roof(m)


def bell_roof(m):
    """Close the open bell stage at the retained finial height of 68.45 m."""
    # The retained Outer paint FBX fixes the four ledges at 66.56 m,
    # rotated 0.008 radians. Preserve that frame and the tip between them.
    m.angles.append((0.008, -1200.0135, 1387.86))
    try:
        m.box(0, 0, 66.25, 13.28, 11.9, 0.33, (93, 93, 80), "stone")
        m.box(0, 0, 66.58, 13.47, 12.01, 0.123, (51, 99, 93), "paint")
        rim = np.array(
            [
                [-6.73, -6, 66.703],
                [6.73, -6, 66.703],
                [6.73, 6, 66.703],
                [-6.73, 6, 66.703],
            ]
        )
        tip = np.array([0, 0, 68.45])
        for a, b in zip(rim, np.roll(rim, -1, axis=0), strict=True):
            # Long seams parallel to the run of each face.
            along = (b - a) / np.linalg.norm(b - a)
            for j in range(-8, 9):
                lo, hi = (j - 0.5) / 17 + 0.5, (j + 0.5) / 17 + 0.5
                p = a + (b - a) * lo
                q = a + (b - a) * hi
                mid = (p + q) / 2
                s = 0.98 - abs(2 * (lo + hi) / 2 - 1)
                u, v = mid - along * 0.035, mid + along * 0.035
                offset = np.array([0, 0, 0.026])
                tone = np.array([80, 150, 139]) + (j * 17 % 13 - 6)
                m.poly([p, q, tip], tuple(tone), "paint")
                if s > 0.09:
                    m.poly(
                        [
                            u + offset,
                            v + offset,
                            v * (1 - s) + tip * s + offset,
                            u * (1 - s) + tip * s + offset,
                        ],
                        (49, 107, 96),
                        "paint",
                    )
    finally:
        m.angles.pop()
