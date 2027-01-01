"""High Street overlays. X right, -Y to street, Z relative to the archived wall base.

The backing is closed against the generated shell. Coach passages use dark reveals,
not holes through the original geometry. References and camera positions in high.json.
"""

import math
from itertools import pairwise

import numpy as np
from precinct_north import frame, logo, panel, rod
from union_castle import Geometry

# V2 report outline endpoints, ODN and clearance over retained generated joinery.
FRONTS = {
    "way/183497597": ((-930.08, 380.08), (-931.09, 374.35), 6.39, 0.15),
    "way/153484852": ((-944.29, 638.90), (-942.90, 615.15), 8.02, 0.33),
    "way/183772281": ((-933.3, 518.65), (-930.82, 497.06), 7.39, 0.965),
    "way/183497601": ((-929.47, 386.34), (-930.08, 380.08), 6.37, 0.14),
    "way/183772279": ((-938.15, 564.30), (-936.9, 549.26), 7.83, 0.10),
}
KEYS = set(FRONTS)

IVORY = (224, 219, 202)
CHALK = (228, 226, 216)
ASH = (189, 177, 154)
INK = (39, 37, 36)
GOLD = (187, 149, 82)
LEAD = (72, 73, 72)
DARK = (28, 31, 35)
BLUE = (28, 44, 75)
OAK = (91, 62, 43)
RED = (131, 65, 48)


def trim(m, x, d, z, w, h, c=IVORY, depth=0.09, role="paint"):
    m.box(x, depth / 2 - d, z, w, depth, h, c, role)


def light(m, x, z, w, h, n=3, rows=4, d=0.07, c=IVORY):
    shade = m.rng.uniform(0.82, 1.12)
    panel(m, x, d - 0.033, z, w, h, np.array((58, 74, 84)) * shade, "glass")
    for j in range(n + 1):
        panel(
            m,
            x - w / 2 + j * w / n,
            d - 0.018,
            z,
            0.067 if j in (0, n) else 0.028,
            h,
            c,
        )
    for j in range(rows + 1):
        panel(
            m,
            x,
            d - 0.01,
            z + h * j / rows - 0.02,
            w,
            0.065 if j * 2 % rows == 0 else 0.028,
            c,
        )
    trim(m, x, d + 0.062, z - 0.095, w + 0.19, 0.085, c)
    trim(m, x, d, z + h, w + 0.09, 0.074, c)


def arch(m, x, z, w, r, d, c, fill, thick=0.14):
    # z is springing. Radial, separately shaded voussoirs.
    for i, (t, u) in enumerate(pairwise(np.linspace(math.pi, 0, 16))):

        def pt(a, extra=0):
            return (
                x + (w / 2 + extra) * math.cos(a),
                -d,
                z + (r + extra) * math.sin(a),
            )

        m.poly([(x, -d + 0.013, z), pt(u), pt(t)], fill, "plain")
        h = thick * (1.47 if i == 7 else 1)
        m.poly(
            [pt(t), pt(u), pt(u, h), pt(t, h)],
            np.array(c) * (0.93 if i % 2 else 1),
            "plain",
        )


def bow(m, x):
    # Radius chosen from the apparent width of the central light and flanking
    # sashes. Bend lettering and rails on the same cylinder as the plaster.
    radius = 2.56
    section = Geometry()
    strip = np.linspace(-2.65, 2.65, 25)
    for i, (l, r) in enumerate(pairwise(strip)):
        mid = (l + r) * 0.5
        for z, h, w, d, c in [
            (4.05, 8.29, r - l, 0, IVORY),
            (3.83, 0.22, r - l, 0.07, CHALK),
            (4.03, 0.11, r - l, 0.115, ASH),
            (5.18, 0.1, r - l, 0.08, CHALK),
            (7.94, 0.10, r - l, 0.05, CHALK),
            (9.69, 0.08, r - l, 0.06, CHALK),
            (11.88, 0.13, r - l, 0.085, CHALK),
            (12.06, 0.24, r - l, 0.16, CHALK),
        ]:
            panel(section, mid, d, z, w, h, c)
        # Sloping underside hides retained shell balcony viewed from the street.
        section.poly(
            [(l, 0.01, 3.85), (l, 1.38, 3.55), (r, 1.38, 3.55), (r, 0.01, 3.85)],
            ASH,
            "plain",
        )
        section.poly(
            [(l, 0, 12.34), (r, 0, 12.34), (r, 1.44, 12.34), (l, 1.44, 12.34)],
            LEAD,
            "plain",
        )
    for u in (-1.72, 0, 1.72):
        light(section, u, 5.38, 1.30, 2.43, 3, 4, d=0.18)
        light(section, u, 9.92, 1.30, 1.78, 3, 4, d=0.18)
    for text, z in [("Dolphin", 8.87), ("Hotel", 4.63)]:
        logo(section, text, 0, 0.065, z, 4.46, 1.22, GOLD, None)
    for role, pieces in section.parts.items():
        for tri, c in pieces:
            a, y, z = tri.T
            theta = a / radius
            m.poly(
                np.column_stack(
                    [
                        x + (radius - y) * np.sin(theta),
                        1.21 - (radius - y) * np.cos(theta),
                        z,
                    ]
                ),
                c,
                role,
            )


def dolphin(m, w):
    trim(m, 0, 0, -0.36, w, 4.4, IVORY, 1.02)
    trim(m, 0, 0, 4.04, w, 8.19, RED, 1.02, "brick")
    trim(m, 0, 0, 12.23, w, 0.66, (90, 69, 59), 1.02)
    for z in np.arange(0.44, 4, 0.39):
        panel(m, 0, 0.009, z, w, 0.023, ASH)
    trim(m, 0, 0.035, -0.29, w, 0.71, INK)
    for z, h, d in [(8.3, 0.24, 0.09), (11.77, 0.14, 0.15), (11.91, 0.15, 0.27)]:
        trim(m, 0, d, z, w, h, IVORY, d + 0.02)
    for x in (-8.28, 8.28):
        bow(m, x)
    for x in (-8.28, -4.27, 4.27, 8.28):
        light(m, x, 0.92, 1.14, 2.36)
    # Central pilastered frontispiece, fanlight and broken roof line.
    for x in (-4.25, -1.6, 0, 1.6, 4.25):
        width = 1.14 if x in (-4.25, 0, 4.25) else 0.77
        light(m, x, 4.88, width, 2.28)
        light(m, x, 9.13, width, 1.68)
        if x:
            trim(m, x, 0.11, 7.24, width + 0.19, 0.16, (152, 77, 57), 0.13, "brick")
    arch(m, 0, 7.16, 1.14, 0.55, 0.084, IVORY, DARK, 0.07)
    for x in (-2.54, 2.54):
        trim(m, x, 0.085, 4.18, 0.24, 7.57, (113, 60, 45), 0.1, "brick")
        rod(m, (x, -0.17, 4.07), (x, -0.17, 11.79), 0.058, INK)
    for x in (-7.65, -3.60, 0, 3.60, 7.65):
        trim(m, x, 0.01, 12.12, 1.20, 0.79, IVORY, 0.22)
        light(m, x, 12.25, 1.06, 0.52, 3, 1, 0.10)
    for y, half, z, c in [(-0.34, 2.66, 13.04, IVORY), (-0.35, 2.21, 12.83, RED)]:
        m.poly([(-half, y, 12.03), (half, y, 12.03), (0, y, z)], c, "plain")
    rod(m, (0, 0, 12.96), (0, 0, 15.2), 0.039, IVORY)
    for s in (-1, 1):
        trim(m, s * 9.12, -0.48, 12.64, 1, 1.34, RED, 0.75, "brick")
        trim(m, s * 9.12, -0.41, 13.98, 1.15, 0.10, ASH, 0.9)
        for x in (-0.27, 0.27):
            rod(
                m,
                (s * 9.12 + x, 0.86, 14.08),
                (s * 9.12 + x, 0.86, 14.46),
                0.135,
                RED,
                10,
            )
    # The carriage opening is deliberately closed in deep shadow.
    panel(m, 0, 0.059, -0.03, 3.9, 2.94, (24, 22, 23))
    arch(m, 0, 2.91, 3.9, 0.78, 0.08, ASH, (24, 22, 23), 0.235)
    for s in (-1, 1):
        trim(m, s * 2.08, 0.13, -0.08, 0.22, 3, ASH, 0.15)
        trim(m, s * 2.43, 0.17, 0.84, 0.45, 1.09, INK, 0.19)
        panel(m, s * 2.43, 0.18, 0.94, 0.36, 0.8, IVORY)
        # Pair of flanking street lanterns.
        x = s * 5.12
        rod(m, (x, -1.81, -0.4), (x, -1.81, 3.25), 0.059, INK, 8)
        rod(m, (x, -1.81, -0.4), (x, -1.81, 0.52), 0.128, INK, 8)
        trim(m, x, 2.0, 3.18, 0.38, 0.52, (211, 188, 142), 0.38, "glass")
        for z in (3.15, 3.68):
            trim(m, x, 2.05, z, 0.48, 0.075, INK, 0.48)
        for q in (-1, 1):
            trim(m, x + q * 0.18, 2.02, 3.20, 0.033, 0.49, INK)
    trim(m, 0, 0.87, 4.06, 10.02, 0.18, IVORY, 0.91)
    for z in (4.27, 4.93, 5.04):
        trim(m, 0, 0.83, z, 9.96, 0.048, DARK)
    for x in np.linspace(-4.95, 4.95, 64):
        trim(m, x, 0.815, 4.24, 0.026, 0.80, DARK, 0.031)
    for s in (-1, 1):
        trim(m, s * 4.94, 0.48, 5.04, 0.05, 0.04, DARK, 0.70)


def lion(m, w):
    trim(m, 0, 0, -0.29, w, 3.95, (200, 186, 159), 0.18, "stone")
    trim(m, 0, 0, 3.66, w, 6.36, CHALK, 0.18)
    for z in (0, 0.25, 0.5, 0.75, 0.98):
        panel(m, 0, 0.02, z, 4.08, 0.018, ASH)
    # Paired entrances flanking six leaded lights.
    for i in range(6):
        x = (i - 2.5) * 0.633
        light(m, x, 1.17, 0.49, 1.02, 2, 3, 0.105, OAK)
        light(m, x, 2.38, 0.49, 0.64, 2, 2, 0.105, OAK)
    for s in (-1, 1):
        x = s * 2.45
        trim(m, x, 0.11, -0.23, 0.93, 2.20, DARK, 0.16)
        arch(m, x, 1.97, 0.93, 0.27, 0.13, IVORY, DARK)
        light(m, x, 2.44, 0.83, 0.57, 3, 2, 0.10, OAK)
        for k in (-1, 1):
            trim(m, x + k * 0.52, 0.145, -0.19, 0.13, 3.34, IVORY, 0.18)
    logo(m, "THE  RED  LION", 0, 0.16, 3.43, 3.54, 0.38, OAK, None)
    for z in (3.69, 6.23, 7.20, 9.77, 10.0):
        trim(m, 0, 0.18, z - 0.08, w, 0.16, INK, 0.20)
    for s in (-1, 1):
        x = 1.63 * s
        for z in (4.18, 7.60):
            light(m, x, z, 1.38, 1.85, 3, 3, 0.103, CHALK)
            for k in (-1, 1):
                trim(m, x + k * 0.26, 0.14, z, 0.05, 1.89, CHALK)
        for u in (0.33, 0.83, 2.43, 3.01):
            trim(m, s * u, 0.12, 3.67, 0.122, 6.1, INK, 0.13)
        for u in (1.35, 1.91):
            trim(m, s * u, 0.08, 3.67, 0.11, 0.5, INK)
            trim(m, s * u, 0.08, 6.21, 0.11, 1, INK)
        trim(m, 0.89 * s, 0.083, 6.23, 0.21, 0.97, CHALK)
        for y0, y1 in [(3.83, 5.05), (5.11, 6.18), (7.29, 8.19), (8.61, 9.63)]:
            m.poly(
                [
                    (s * x, -0.145, z)
                    for x, z in (
                        [(2.48, y0), (3, y1 - 0.19), (3, y1), (2.48, y0 + 0.19)]
                        if s == 1
                        else [(2.48, y0 + 0.19), (3, y1), (3, y1 - 0.19), (2.48, y0)]
                    )
                ],
                INK,
                "paint",
            )
        # Cream infills, quatrefoil-like brackets at the top rail.
        for u in (0.56, 2.71):
            for dx in (-0.12, 0.12):
                rod(m, (s * u, -0.12, 9.37), (s * u + dx, -0.12, 9.71), 0.048, INK)
    # Red silhouette on the projecting central sign.
    for x, z, r in [
        (-0.45, 6.91, 0.156),
        (-0.36, 6.78, 0.14),
        (-0.19, 6.75, 0.15),
        (0.00, 6.75, 0.16),
        (0.18, 6.7, 0.14),
    ]:
        rod(m, (x, -0.13, z), (x, -0.22, z), r, (156, 46, 37), 10)
    for a, b in [
        ((0.21, 6.7), (0.42, 6.52)),
        ((0.42, 6.52), (0.28, 6.43)),
        ((-0.22, 6.73), (-0.45, 6.49)),
        ((0.27, 6.69), (0.48, 6.94)),
        ((0.48, 6.94), (0.64, 6.87)),
    ]:
        rod(m, (a[0], -0.19, a[1]), (b[0], -0.19, b[1]), 0.044, (156, 46, 37))
    rod(m, (0, -0.1, 5.49), (0, -1.04, 5.49), 0.04, INK)
    trim(m, 0, -0.05 + 1.04, 4.33, 0.08, 1.12, INK, 0.75)
    for side in (-1, 1):
        m.angles.append((side * math.pi / 2, side * 0.048, -0.61))
        logo(m, "RED", 0, 0.015, 5.05, 0.71, 0.30, IVORY, None)
        logo(m, "LION", 0, 0.015, 4.73, 0.71, 0.30, IVORY, None)
        m.angles.pop()
    # Timber picnic table and benches seen in the contemporary northward view.
    for y, z, width in [(1.27, 0.75, 0.63), (0.59, 0.44, 0.29), (1.95, 0.44, 0.29)]:
        m.box(0.17, -y, z, 1.82, width, 0.07, OAK, "plain")
    for x in (-0.45, 0.79):
        for s in (-1, 1):
            rod(
                m, (x, -1.27 + s * 0.75, -0.05), (x, -1.27 - s * 0.18, 0.77), 0.062, OAK
            )
        m.box(x, -1.27, 0.34, 0.10, 1.51, 0.10, OAK, "plain")


def order(m, w):
    trim(m, 0, 0, -0.26, w, 15.18, (200, 195, 181), 0.19, "ashlar")
    for z in np.arange(0.28, 4.18, 0.41):
        panel(m, 0, 0.01, z, w, 0.017, ASH)
    for z, h, d in [
        (4.02, 0.11, 0.28),
        (4.94, 0.17, 0.28),
        (11.39, 0.15, 0.39),
        (11.57, 0.24, 0.56),
        (14.62, 0.25, 0.18),
    ]:
        trim(m, 0, d, z, w, h, IVORY, d + 0.01)
    for s in (-1, 1):
        x = s * 6.18
        for u in (4.97, 7.30):
            trim(m, s * u, 0.19, 5.08, 0.41, 6.33, IVORY, 0.21)
            trim(m, s * u, 0.28, 10.99, 0.58, 0.38, ASH, 0.29)
        trim(m, x, 0.14, 11.85, 2.55, 3.27, (202, 195, 180), 0.19, "ashlar")
        trim(m, x, 0.24, 14.89, 2.77, 0.22, IVORY, 0.27)
        for z in (5.59, 8.68):
            light(m, x, z, 1.12, 2.01, 2, 3, 0.10)
            light(m, s * 3.48, z, 1.19, 2.01, 2, 3, 0.10)
        for u in (3.47, 6.18):
            light(m, s * u, 12.24, 1.11, 1.78, 2, 2, 0.23)
        # Side doors and radial stonework.
        trim(m, x, 0.116, -0.05, 1.57, 2.63, BLUE, 0.16)
        arch(m, x, 2.58, 1.57, 0.87, 0.14, IVORY, BLUE, 0.31)
        for k in (-1, 1):
            trim(m, x + 0.95 * k, 0.26, -0.26, 0.29, 2.89, IVORY, 0.28)
            for z in (0.33, 1.24):
                trim(m, x + 0.37 * k, 0.17, z, 0.58, 0.73, (33, 50, 85), 0.06)
        light(m, s * 3.31, 0.96, 1.84, 2.94, 3, 3, 0.115, INK)
        for k in (1.99, 4.63):
            trim(m, s * k, 0.46, 3.18, 0.32, 0.52, (228, 201, 142), 0.32, "glass")
            for z in (3.14, 3.68):
                trim(m, s * k, 0.5, z, 0.40, 0.06, INK, 0.40)
    for z in (5.59, 8.68):
        light(m, 0, z, 3.54, 2.01, 3, 3, 0.10)
    for x in (-1.19, 0, 1.19):
        light(m, x, 12.24, 0.95, 1.78, 2, 2, 0.10)
    trim(m, 0, 0.20, -0.11, 3.42, 4.17, BLUE, 0.22)
    for x in (-0.67, 0.67):
        light(m, x, 0.69, 1.09, 1.66, 1, 2, 0.28, BLUE)
    logo(m, "THE STANDING ORDER", 0, 0.32, 4.52, w, 0.82, GOLD, (34, 36, 43))
    for x, text in [(-5.89, "Wetherspoon"), (5.89, "Free House")]:
        logo(m, text, x, 0.32, 4.51, 2.96, 0.43, GOLD, None)


def oakley(m, w):
    # The pale faience face stands proud of the retained flat upper shell.
    green = (33, 74, 46)
    moss = (86, 106, 86)
    trim(m, 0, 0, -0.26, w, 16.19, LEAD, 0.25)
    trim(m, 0, 0.12, -0.26, w, 4.75, green, 0.22)
    for x in (-1.92, -0.66, 0.6):
        light(m, x, 0.67, 1.10, 1.76, 1, 1, 0.23, green)
        light(m, x, 2.59, 1.10, 0.64, 1, 1, 0.23, green)
    trim(m, 1.90, 0.21, 0.02, 1.10, 2.39, (53, 84, 54), 0.11)
    light(m, 1.90, 1.19, 0.75, 0.78, 1, 1, 0.31, green)
    for x in (-2.70, 1.23, 2.61):
        trim(m, x, 0.33, -0.23, 0.19, 4.37, green, 0.27)
    logo(m, "Bayleaf Kitchen", 0, 0.39, 3.91, 5.10, 0.70, GOLD, green)
    trim(m, 0, 0.42, 4.38, w, 0.17, moss, 0.41)
    trim(m, 0, 0.09, 4.55, w, 6.07, IVORY, 0.19)
    trim(m, 0, 0.56, 4.55, 2.18, 5.74, IVORY, 0.51)
    for z in (4.65, 7.85):
        for x in (-1.88, 1.88):
            light(m, x, z, 0.88, 2.07, 2, 2, 0.23, ASH)
        light(m, 0, z, 1.19, 2.07, 2, 2, 0.70, ASH)
        for x, d in ((-0.86, 0.67), (0.86, 0.67), (-2.59, 0.26), (2.59, 0.26)):
            trim(m, x, d, z, 0.36, 2.15, CHALK, 0.23, "ashlar")
            for j in range(5):
                trim(m, x, d + 0.025, z + 0.39 * j + 0.19, 0.37, 0.083, moss, 0.08)
    for z in (6.86, 7.63, 10.11, 10.43):
        trim(m, 0, 0.78, z, w, 0.12, ASH, 0.75)
    for x in (-2.03, -1.22, -0.43, 0.43, 1.22, 2.03):
        for r, c, d in ((0.198, moss, 0.61), (0.152, IVORY, 0.64), (0.08, ASH, 0.67)):
            rod(m, (x, -0.12, 7.29), (x, -d, 7.29), r, c, 10)
    # Reverse curves meet a round-headed central plaque.
    pts = [
        (-2.86, 11.71),
        (-2.36, 11.89),
        (-1.92, 12.15),
        (-1.52, 12.55),
        (-1.16, 13.15),
        (-0.88, 14.16),
        (-0.58, 14.44),
        (-0.26, 14.6),
        (0, 14.64),
    ]
    pts += [(-x, z) for x, z in pts[-2::-1]]
    for (x, z), (y, h) in pairwise(pts):
        m.poly(
            [(x, -0.23, 10.55), (y, -0.23, 10.55), (y, -0.23, h), (x, -0.23, z)],
            CHALK,
            "paint",
        )
        rod(m, (x, -0.29, z), (y, -0.29, h), 0.081, ASH)
    light(m, 0, 11.13, 1.34, 1.44, 2, 1, 0.37)
    for x in (-0.89, 0, 0.89):
        h = 14.14 if x else 14.64
        rod(m, (x, -0.30, h), (x, -0.30, h + 0.49), 0.044, ASH)
        rod(m, (x, -0.30, h + 0.45), (x, -0.30, h + 0.55), 0.118, IVORY)
    for r, c, d in (
        (0.57, ASH, 0.32),
        (0.45, (102, 115, 140), 0.34),
        (0.32, CHALK, 0.36),
    ):
        rod(m, (0, -0.24, 13.58), (0, -d, 13.58), r, c, 18)
    for x in (-1.93, 1.93):
        rod(m, (x, -0.23, 11.36), (x, -0.37, 11.36), 0.28, ASH, 10)
        rod(m, (x, -0.37, 11.36), (x, -0.43, 11.36), 0.21, IVORY, 10)


def leisure(m, w):
    # Nine window axes. The central balcony spans a circular stair light.
    honey = (193, 165, 120)
    sand = (219, 195, 153)
    trim(m, 0, 0, -0.25, w, 11.45, honey, 0.45, "ashlar")
    for z, h, d in (
        (0.05, 0.25, 0.18),
        (3.24, 0.17, 0.26),
        (3.43, 0.10, 0.31),
        (10.25, 0.23, 0.38),
        (10.52, 0.14, 0.52),
    ):
        trim(m, 0, d, z, w, h, sand, d + 0.035)
    for i in range(9):
        x = (i - 4) * w / 9
        if i == 4:
            trim(m, 0, 0.12, -0.18, 1.54, 3.25, OAK, 0.16)
            arch(m, 0, 3.07, 1.54, 0.30, 0.14, sand, OAK, 0.20)
            for radius, c, d in (
                (0.91, ASH, 0.15),
                (0.74, sand, 0.23),
                (0.59, LEAD, 0.31),
            ):
                rod(m, (0, -0.02, 4.96), (0, -d, 4.96), radius, c, 24)
            for u in range(4):
                a = math.pi * u / 4
                v = np.array((math.cos(a), 0, math.sin(a))) * 0.6
                centre = np.array((0, -0.34, 4.96))
                rod(m, centre - v, centre + v, 0.023, sand)
        else:
            if i == 0:
                trim(m, x, 0.15, -0.17, 1.28, 3.21, OAK, 0.2)
            else:
                light(m, x, 0.76, 1.23, 2.01, 4, 5, 0.13, sand)
            light(m, x, 4.03, 1.23, 2.15, 4, 5, 0.13, sand)
            trim(m, x, 0.18, 6.26, 1.59, 0.14, sand, 0.19)
            trim(m, x, 0.21, 6.36, 0.24, 0.28, sand, 0.24)
        light(m, x, 7.40, 1.23, 1.74, 4, 4, 0.13, sand)
        arch(m, x, 9.14, 1.23, 0.64, 0.15, sand, LEAD, 0.145)
        for k in range(1, 6):
            a = k * math.pi / 6
            rod(
                m,
                (x, -0.187, 9.14),
                (x + 0.61 * math.cos(a), -0.187, 9.14 + 0.62 * math.sin(a)),
                0.021,
                sand,
            )
        for k in (-1, 1):
            px = x + k * (w / 18 - 0.18)
            trim(m, px, 0.185, 0.2, 0.24, 10.04, honey, 0.22, "ashlar")
            trim(m, px, 0.24, 9.94, 0.33, 0.28, sand, 0.27)
        trim(m, x, 0.18, 10.73, 2, 0.45, (97, 86, 68), 0.21)
        for j in range(8):
            px = x + (j - 3.5) * 0.24
            rod(m, (px, -0.21, 10.69), (px, -0.21, 11.19), 0.066, sand)
    trim(m, 0, 0.26, 11.18, w, 0.17, sand, 0.35)
    trim(m, 0, 0.82, 6.98, 2.5, 0.23, sand, 0.89)
    trim(m, 0, 0.83, 8.0, 2.43, 0.07, INK)
    for x in np.linspace(-1.19, 1.19, 13):
        trim(m, x, 0.8, 7.21, 0.036, 0.82, INK, 0.052)
    for s in (-1, 1):
        trim(m, s * 1.07, 0.43, -0.13, 0.37, 3.85, sand, 0.49)
        trim(m, s * 1.19, 0.82, 8.0, 0.06, 0.07, INK, 0.78)
        logo(m, "Leo Leisure", s * 6.50, 0.37, 3.35, 3.55, 0.49, BLUE, None)


def build(m, key):
    a, b, ground, d = FRONTS[key]
    w = frame(m, a, b)
    m.angles.append((0, 0, -d))
    # union_castle.Geometry angles affect the horizontal plane only.
    start = {name: len(parts) for name, parts in m.parts.items()}
    try:
        {
            "way/183772281": dolphin,
            "way/183497601": lion,
            "way/183772279": order,
            "way/183497597": oakley,
            "way/153484852": leisure,
        }[key](m, w)
        for name, parts in m.parts.items():
            for tri, _ in parts[start.get(name, 0) :]:
                tri[:, 2] += ground
    finally:
        del m.angles[-2:]
