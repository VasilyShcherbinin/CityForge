"""Observed street faces on v2 geometry, in ENU metres ODN. Sources in west.json."""

import math
from itertools import pairwise

import numpy as np
from precinct_north import frame, logo, panel, rod

DARK = (44, 39, 36)
LEAD = (44, 51, 55)
PALE = (224, 216, 194)
STONE = (183, 169, 142)
WALL = (163, 152, 132)
GOLD = (221, 194, 114)


def surround(m, x, d, z, w, h, c=LEAD, t=0.06):
    for k in (-1, 1):
        m.box(x + k * w / 2, -d, z, t, 0.07, h, c, "paint")
        m.box(x, -d, z + (1 + k) * h / 2 - t / 2, w + t, 0.07, t, c, "paint")


def lights(m, x, d, z, w, h, n, v, c=LEAD):
    panel(m, x, d, z, w, h, (65, 80, 87), "glass")
    surround(m, x, d + 0.03, z, w, h, c, 0.09)
    for u in np.linspace(x - w / 2, x + w / 2, n + 1)[1:-1]:
        m.box(u, -d - 0.034, z, 0.034, 0.036, h, c, "paint")
    for b in np.linspace(z, z + h, v + 1)[1:-1]:
        m.box(x, -d - 0.036, b, w, 0.04, 0.028, c, "paint")


def arch(m, x, d, z, end, curve, t):
    """Jamb blocks and voussoirs fitted outside the existing opening."""
    for s in (-1, 1):
        steps = np.linspace(z, end, 7)
        for i, (u, v) in enumerate(pairwise(steps)):
            m.box(
                x + s * (curve[0][0] + t / 2),
                -d,
                u,
                t,
                0.21,
                v - u - 0.008,
                (STONE, PALE, WALL)[i % 3],
                "ashlar",
            )

        def p(q, y, side=s):
            return x + side * q[0], y, end + q[1]

        for i, (a, b) in enumerate(pairwise(curve)):

            def outer(pt):
                length = math.hypot(*pt)
                return np.array(pt) * (1 + t / length)

            face = [a, outer(a), outer(b), b]
            if s < 0:
                face.reverse()
            m.poly(
                [p(q, -d - 0.107) for q in face],
                (STONE, WALL, PALE, STONE)[i % 4],
                "ashlar",
            )
            for l, r in pairwise(face + [face[0]]):
                m.poly(
                    [
                        p(r, -d - 0.107),
                        p(l, -d - 0.107),
                        p(l, -d + 0.1),
                        p(r, -d + 0.1),
                    ],
                    WALL,
                    "stone",
                )


def gate(m):
    for a, b in (
        ((-1163.94, 385.93), (-1166.12, 381.22)),
        ((-1158.03, 377.5), (-1155.86, 382.23)),
    ):
        frame(m, a, b)
        arch(
            m,
            0,
            0.084,
            3.65,
            6.12,
            [
                (1.55, 0),
                (1.43, 0.36),
                (1.31, 0.72),
                (1.06, 1),
                (0.8, 1.28),
                (0.4, 1.56),
                (0, 1.84),
            ],
            0.39,
        )
        for z in (9.3, 11.5):
            lights(m, 0, 0.064, z, 0.53, 1.25, 3, 7)
            m.box(0, -0.11, z - 0.09, 0.91, 0.27, 0.1, STONE, "ashlar")
            arch(m, 0, 0.085, z, z + 1.15, [(0.28, 0), (0.21, 0.19), (0, 0.38)], 0.12)
        # Alternating short/long dressed stones at the outer angles.
        for i in range(22):
            w = 0.42 if i % 2 else 0.27
            for s in (-1, 1):
                m.box(
                    s * (2.59 - w / 2),
                    -0.027,
                    3.67 + 0.44 * i,
                    w,
                    0.09,
                    0.431,
                    (STONE, WALL)[i % 2],
                    "ashlar",
                )
        m.box(0, -0.48, 3.3, 0.115, 0.115, 1.24, LEAD, "paint")
        m.box(0, -0.48, 4.46, 0.155, 0.155, 0.07, DARK, "paint")
        m.angles.pop()
    # Short section of curtain wall from gate to hall. Do not span the opening.
    w = frame(m, (-1166.12, 381.22), (-1167.49, 378.25))
    m.box(0, 0.34, 3.14, w + 0.18, 1.17, 7.64, WALL, "stone")
    m.box(0, 0.34, 10.78, w + 0.25, 1.26, 0.16, STONE, "ashlar")
    m.angles.pop()


def hall(m):
    frame(m, (-1167.49, 378.25), (-1176.09, 361.65))
    # The seaward wall is masonry, not a mirror of the framed landward face.
    m.box(0, -0.085, 3.12, 18.78, 0.29, 8.49, WALL, "stone")
    for x in (-7, -3.5, 2.4, 6.7):
        lights(m, x, 0.24, 10.75, 0.48, 0.46, 2, 1)
    m.box(0, -0.15, 11.56, 18.94, 0.37, 0.16, DARK, "paint")
    m.angles.pop()
    frame(m, (-1168.75, 357.86), (-1160.15, 374.46))
    for x in (-5.6, -0.92, 3.75, 8.43):
        for z in (6.9, 9.65):
            lights(m, x, 0.15, z, 0.83, 1.5, 5, 8, DARK)
    for x in (-8.7, -2.7, 2.1, 7.0):
        for s in (-1, 1):
            if abs(x + 1.12 * s) < 9.32:
                rod(m, (x, -0.17, 11.57), (x + s * 1.1, -0.17, 9.18), 0.094, DARK, 6)
    for x in (-9.24, -2.68, 8.98):
        rod(m, (x, -0.18, 3.51), (x, -0.18, 11.64), 0.061, LEAD)
    for x in (0, 6.85):
        panel(m, x, 0.135, 3.65, 1.37, 2.68, DARK, "paint")
        surround(m, x, 0.18, 3.65, 1.37, 2.68, STONE, 0.13)
        for u in np.linspace(x - 0.55, x + 0.55, 7):
            m.box(u, -0.15, 3.73, 0.123, 0.03, 2.52, (86, 71, 57), "paint")
    m.box(0, -0.1, 11.57, 18.92, 0.4, 0.15, DARK, "paint")
    m.angles.pop()


def wool(m):
    frame(m, (-1106.41, 217.19), (-1092.62, 211.94))
    arch(
        m,
        0.13,
        0.525,
        4.57,
        7.33,
        [
            (1.65 * math.cos(t), 1.65 * math.sin(t))
            for t in np.linspace(0, math.pi / 2, 10)
        ],
        0.41,
    )
    panel(m, 0.13, 0.56, 4.44, 3.27, 2.96, DARK, "paint")
    lights(m, 0.13, 0.57, 4.49, 2.06, 2.87, 2, 1, DARK)
    for x in (-4.32, 4.58):
        for z in (6.54, 10.92):
            lights(m, x, 0.28, z, 1.2, 1.51, 6, 1, DARK)
            arch(
                m,
                x,
                0.28,
                z,
                z + 1.5,
                [(0.61, 0), (0.42, 0.11), (0.19, 0.17), (0, 0.19)],
                0.16,
            )
            m.box(x, -0.3, z - 0.14, 1.68, 0.44, 0.14, STONE, "ashlar")
        m.box(x, -0.44, 6.22, 1.31, 0.37, 0.32, (75, 61, 45), "paint")
        for j, u in enumerate(np.linspace(x - 0.51, x + 0.51, 8)):
            m.box(
                u,
                -0.46,
                6.53,
                0.147,
                0.27,
                0.11 + 0.08 * (j % 2),
                (86, 103, 53),
                "plain",
            )
    # Dark hanging panel and a drawn hop motif, without copying brand artwork.
    m.box(0.13, -0.59, 9.88, 2.83, 0.11, 3.99, (41, 54, 65), "paint")
    logo(m, "DANCING MAN", 0.13, 0.661, 11.48, 2.43, 0.33, GOLD, None)
    logo(m, "BREWERY", 0.13, 0.661, 11.1, 1.98, 0.23, GOLD, None)
    for k in (-1, 0, 1):
        points = [
            (0.13, -0.68, 11.93),
            (0.13 + 0.46 * k - 0.28, -0.68, 12.29),
            (0.13 + 0.78 * k, -0.68, 13.07 - 0.44 * abs(k)),
            (0.13 + 0.46 * k + 0.28, -0.68, 12.29),
            (0.13, -0.68, 11.93),
        ]
        for a, b in pairwise(points):
            rod(m, a, b, 0.039, GOLD, 5)
    # Tables flanking the entry on the paved apron.
    for x in (-3.54, 3.76):
        for v in (-2.55, -5.24):
            for y, z, w in ((0, 4.94, 0.73), (-0.68, 4.62, 0.27), (0.68, 4.62, 0.27)):
                m.box(x, v + y, z, 1.91, w, 0.079, (137, 102, 76), "paint")
            for u in (x - 0.72, x + 0.72):
                for s in (-1, 1):
                    rod(
                        m,
                        (u, v + s * 0.57, 3.81),
                        (u, v - s * 0.3, 4.94),
                        0.065,
                        DARK,
                        4,
                    )
                m.box(u, v, 4.52, 0.13, 1.56, 0.11, DARK, "paint")
    m.angles.pop()


def pointed(m, x, d, z, w, h, rise, colour, role):
    panel(m, x, d, z, w, h, colour, role)
    curve = [
        (w * 0.5, 0),
        (w * 0.453, rise * 0.355),
        (w * 0.314, rise * 0.675),
        (0, rise),
    ]
    for s in (-1, 1):
        q = [(x, -d, z + h)] + [(x + s * xx, -d, z + h + zz) for xx, zz in curve]
        m.poly(q if s > 0 else q[::-1], colour, role)
    return curve


def joseph(m):
    # Continue the pale buff brick around the southern gable, blocking out v2 flats.
    frame(m, (-1081.65, 393.45), (-1071.22, 392.5))
    buff = (193, 167, 119)
    m.box(0, -0.075, 8.19, 10.63, 0.24, 10.23, buff, "brick")
    m.angles.pop()
    frame(m, (-1078.56, 427.25), (-1081.65, 393.45))
    m.box(0, -0.073, 8.08, 34.08, 0.23, 10.34, buff, "brick")
    m.box(-2.1, -0.24, 10.1, 29.86, 0.24, 0.18, STONE, "ashlar")
    m.box(-2.1, -0.24, 17.87, 29.86, 0.33, 0.29, STONE, "ashlar")
    for x in np.linspace(-16.72, 12.44, 45):
        m.box(x, -0.25, 17.67, 0.17, 0.25, 0.22, PALE, "ashlar")
    for x in np.linspace(-12.4, 10.34, 7):
        curve = pointed(m, x, 0.209, 10.38, 1.9, 3.97, 1.71, LEAD, "paint")
        arch(m, x, 0.29, 10.36, 14.35, curve, 0.183)
        for s in (-1, 1):
            u = x + s * 0.47
            sub = pointed(m, u, 0.224, 10.38, 0.774, 3.48, 0.75, (52, 62, 61), "glass")
            arch(m, u, 0.272, 10.38, 13.86, sub, 0.089)
            for z in (11.42, 12.57, 13.68):
                panel(m, u, 0.236, z, 0.73, 0.039, (124, 121, 101))
        # Small pierced tracery light below the apex.
        for a, b in pairwise(np.linspace(0, math.tau, 9)):
            rod(
                m,
                *[
                    (x + 0.337 * math.cos(t), -0.335, 14.95 + 0.37 * math.sin(t))
                    for t in (a, b)
                ],
                0.067,
                STONE,
                5,
                "ashlar",
            )
    for x in (-16.77, -14.8, 12.49, 16.91):
        m.box(x, -0.24, 8.15, 0.37, 0.34, 10.22, STONE, "ashlar")
    curve = pointed(m, 14.8, 0.23, 8.27, 2.27, 2.5, 1.66, (68, 48, 39), "paint")
    arch(m, 14.8, 0.32, 8.27, 10.77, curve, 0.387)
    m.box(14.8, -0.42, 13.06, 1.06, 0.82, 0.24, STONE, "ashlar")
    m.box(14.8, -0.47, 13.3, 0.45, 0.33, 1.27, PALE, "ashlar")
    m.box(14.8, -0.47, 14.57, 0.27, 0.26, 0.31, STONE, "ashlar")
    m.angles.pop()


def duke(m):
    white = (224, 220, 213)
    for side, (a, b) in enumerate(
        (
            ((-1083.76, 366.48), (-1086.48, 357.15)),
            ((-1086.48, 357.15), (-1068.29, 352.61)),
        )
    ):
        w = frame(m, a, b)
        m.box(0, -0.088, 7.69, w + 0.19, 0.22, 9.06, white, "paint")
        for z in (8.15, 10.92, 13.6, 16.65):
            m.box(0, -0.233, z, w + 0.39, 0.161, 0.159, DARK, "paint")
        for x in np.linspace(-w / 2, w / 2, 7 if side else 5):
            m.box(x, -0.217, 8.22, 0.146, 0.137, 5.48, DARK, "paint")
        if not side:
            for i, (x, half) in enumerate(((-3, 1.93), (1.91, 3))):
                peak = 16.74 + half * 0.85
                m.poly(
                    [(x - half, -0.2, 16.74), (x + half, -0.2, 16.74), (x, -0.2, peak)],
                    white,
                    "paint",
                )
                m.poly(
                    [(x - half, 7, 16.74), (x, 7, peak), (x + half, 7, 16.74)],
                    white,
                    "paint",
                )
                for s in (-1, 1):
                    a = (x, -0.33, peak)
                    b = (x + s * half, -0.33, 16.74)
                    rod(m, a, b, 0.104, DARK)
                    pts = [a, b, (b[0], 7, 16.74), (x, 7, peak)]
                    m.poly(pts if s > 0 else pts[::-1], (79, 70, 67), "tile")
                lights(m, x, 0.22, 14.83, 1.45, 1.26, 4, 3, DARK)
                for s in (-1, 1):
                    u = x + s * (half - 0.14)
                    rod(
                        m,
                        (u, -0.292, 13.06),
                        (u - s * 0.78, -0.292, 13.62),
                        0.097,
                        DARK,
                    )
            logo(m, "Duke of Wellington", 1.9, 0.23, 14.16, 5.5, 0.62, DARK, None)
        else:
            m.box(-4, 3.36, 16.74, 0.92, 0.8, 3.45, (125, 72, 53), "brick")
            m.box(-4, 3.36, 20.18, 1.13, 1, 0.19, (101, 63, 49), "brick")
        for x in (-6.1, -2.9, 0.4, 3.44, 6.51) if side else (-3.46, -1.14, 1.24, 3.64):
            for z in (8.79, 11.54):
                if z == 8.79 and (x == -1.14 or x == 0.4):
                    panel(m, x, 0.268, 7.91, 1.24, 2.57, DARK, "paint")
                    surround(m, x, 0.31, 7.91, 1.24, 2.57)
                    continue
                lights(m, x, 0.252, z, 1.31, 1.43, 4, 3, DARK)
                m.box(x, -0.408, z - 0.23, 1.57, 0.39, 0.22, DARK, "paint")
                for j in range(10):
                    m.box(
                        x - 0.689 + 0.151 * j,
                        -0.43,
                        z - 0.019,
                        0.146,
                        0.32,
                        0.17 + 0.13 * (j % 2),
                        ((81, 91, 44), (151, 36, 58), (118, 51, 90))[j % 3],
                        "plain",
                    )
        m.angles.pop()


def office(m):
    # 1 m DSM. Retain the mapped outline and foundation, step the low NE return.
    import shapely as sh

    # The high return turns south again behind the two street axes.
    # Prefer the DSM break over an extrusion of the whole cadastral parcel.
    street = (-1096.798, 270.545)
    kinks = [(-1085.6, 269), (-1086.4, 267.5), (-1087.8, 267.8), (-1088.4, 269.6)]
    west = [street, (-1097.94, 260.61), (-1083.51, 257.72), (-1081.81, 268.65), *kinks]
    low = [
        street,
        *reversed(kinks),
        west[3],
        (-1061.39, 263.01),
        (-1059.76, 269.18),
        (-1064.59, 270.39),
        (-1064.79, 269.69),
        (-1067.94, 270.47),
        (-1071.34, 270.29),
        (-1081.16, 272.14),
        (-1090.15, 273.84),
        (-1090.24, 273.08),
        (-1096.35, 274.44),
    ]
    for ring, top, col in ((west, 16.71, (209, 204, 196)), (low, 9.7, (187, 173, 153))):
        poly = sh.Polygon(ring)
        if not poly.is_valid:
            raise ValueError("Roof perimeter")
        for j, (a, b) in enumerate(pairwise(ring + [ring[0]])):
            if ring is low and j < 5:
                continue
            base = 9.7 if ring is west and j >= 3 else 7.04
            m.poly([(*a, base), (*b, base), (*b, top), (*a, top)], col, "paint")
        for tri in sh.constrained_delaunay_triangles(poly).geoms:
            m.poly(
                [(*p, top) for p in sh.orient_polygons(tri).exterior.coords[:-1]],
                (87, 84, 78),
                "plain",
            )
    w = frame(m, west[0], west[1])
    m.box(0, -0.03, 16.61, w + 0.1, 0.25, 0.14, LEAD, "paint")
    for x in (-2.37, 2.37):
        for z, h in ((7.73, 1.97), (10.68, 1.92), (13.97, 1.49)):
            lights(m, x, 0.055, z, 1.52, h, 3, 4, PALE)
            m.box(x, -0.115, z - 0.098, 1.71, 0.235, 0.115, STONE, "ashlar")
    for z in (7.25, 7.97):
        m.box(0, -0.65, z, 9.88, 0.048, 0.054, LEAD, "paint")
    for x in np.linspace(-4.92, 4.92, 45):
        m.box(x, -0.65, 6.92, 0.026, 0.029, 1.21, LEAD, "paint")
    m.angles.pop()


def castle_house(m):
    # North access galleries interrupted by the vertical circulation spine.
    frame(m, (-1020.95, 582.47), (-1065.74, 583.39))
    m.box(-5.52, -0.58, 10.25, 5.42, 2.61, 39.75, (147, 141, 126), "plain")
    m.box(-5.52, -0.58, 50, 5.67, 2.91, 0.24, (93, 94, 90), "plain")
    for z in np.linspace(15.89, 45.44, 11):
        m.box(-5.52, -1.91, z, 5.56, 0.12, 0.159, (71, 78, 79), "paint")
        lights(m, -8.74, 0.98, z - 0.28, 0.86, 2.44, 2, 3)
    m.angles.pop()
    # Hamtun has a retaining wall and a stepped colourful frieze. Approximate
    # ceramic blocks only. No recreation of the figurative mural.
    frame(m, (-1066, 570.95), (-1021.21, 570.03))
    m.box(0, -0.05, 7.61, 44.8, 0.31, 5.22, (119, 75, 62), "brick")
    for j in range(-6, 7):
        z = 10.62 - 0.065 * j
        h = 0.67 + (6 - abs(j)) * 0.25
        m.box(1.47 * j, -0.29, z - h / 2, 1.48, 0.24, h, PALE, "paint")
        for i in range(4):
            colour = [
                (108, 125, 133),
                (122, 93, 65),
                (65, 99, 124),
                (142, 115, 71),
                (108, 60, 48),
            ][(i + j) % 5]
            m.box(
                1.47 * j,
                -0.43,
                z - h / 2 + 0.09 + i * (h - 0.18) / 4,
                1.44,
                0.08,
                (h - 0.18) / 4 - 0.014,
                colour,
                "plain",
            )
    m.angles.pop()


def juniper(m):
    frame(m, (-1083.87, 625.56), (-1110.09, 623.63))
    logo(m, "JUNIPER BERRY", 0, 0.384, 12.99, 5.27, 0.523, GOLD, DARK)
    for x in (-10.23, -7.38, -1.49, 1.49, 7.38, 10.23):
        rod(m, (x, -0.24, 13.22), (x, -0.92, 13.22), 0.042, LEAD)
        for d in (-0.62, -0.94):
            rod(m, (x, -0.78, 13.22), (x, d, 12.71), 0.016, LEAD)
        m.box(x, -0.78, 12.49, 0.39, 0.41, 0.21, (67, 57, 49), "paint")
        for j in range(9):
            t = j * math.tau / 9
            m.box(
                x + 0.231 * math.sin(t),
                -0.78 + 0.23 * math.cos(t),
                12.55 - 0.08 * (j % 3),
                0.181,
                0.18,
                0.27,
                [(78, 101, 42), (160, 51, 66), (166, 80, 117)][j % 3],
                "plain",
            )
    m.angles.pop()


def old_court(m):
    # The v2 eaves are at 15.22. Keep the pitched rear roof behind a raised parapet.
    w = frame(m, (-1050.79, 638.74), (-1025.34, 646.78))
    cream = (220, 212, 193)
    m.box(0, -0.09, 9.56, w, 0.38, 6.38, (156, 135, 98), "brick")
    m.box(0, -0.36, 15.88, w + 0.28, 0.54, 0.29, cream, "ashlar")
    m.box(0, -0.35, 15.53, w + 0.15, 0.32, 0.174, cream, "ashlar")
    m.box(0, -0.35, 10.25, w, 0.34, 0.73, STONE, "ashlar")
    for x in (-9, 0, 9):
        height = 8.65 if x == 0 else 5.83
        m.box(x, -0.41, 10.36, 4.89, 0.49, height, (155, 134, 96), "brick")
        m.box(x, -0.49, 10.36 + height, 5.23, 0.75, 0.29, cream, "ashlar")
        m.box(x, -0.56, 10 + height, 5.07, 0.54, 0.19, cream, "ashlar")
        if x == 0:
            pointed(m, x, 0.697, 14.39, 2.16, 1.75, 1.21, (68, 77, 79), "glass")
            arch(
                m,
                x,
                0.772,
                14.39,
                16.14,
                [
                    (1.08 * math.cos(t), 1.21 * math.sin(t))
                    for t in np.linspace(0, math.pi / 2, 9)
                ],
                0.32,
            )
        else:
            logo(m, "PUBLIC ENTRANCE", x, 0.844, 15.84, 3.6, 0.4, DARK, cream)
        panel(m, x, 0.692, 10.49, 1.77, 2.94, DARK, "paint")
        curve = [
            (0.887 * math.cos(t), 0.887 * math.sin(t))
            for t in np.linspace(0, math.pi / 2, 10)
        ]
        arch(m, x, 0.782, 10.49, 13.43, curve, 0.38)
        m.poly(
            [(x + u, -0.694, 13.43 + v) for u, v in curve]
            + [(x - u, -0.694, 13.43 + v) for u, v in curve[-2::-1]],
            DARK,
            "paint",
        )
    for x in (-12.4, -5.54, -3.58, 3.58, 5.54, 12.4):
        lights(m, x, 0.312, 11.31, 1.15, 2.98, 2, 2, PALE)
        surround(m, x, 0.415, 11.31, 1.42, 3.23, cream, 0.205)
        m.box(x, -0.418, 14.48, 1.77, 0.36, 0.175, cream, "ashlar")
    for x in (-13.06, -11.13, -6.88, -2.14, 2.14, 6.88, 11.13, 13.06):
        for j in range(23 if abs(x) < 3 else 15):
            m.box(
                x,
                -0.48,
                10.47 + j * 0.35,
                0.61 if j % 2 else 0.76,
                0.47,
                0.338,
                cream,
                "ashlar",
            )
    m.angles.pop()
    # OSM way 204732379. No cuts to the v2 wall or new traversable routes.
    for a, b, count in (
        ((-1025.49, 650.11), (-1033.47, 657.57), 3),
        ((-1033.47, 657.57), (-1043.16, 666.34), 3),
        ((-1043.16, 666.34), (-1050.4, 671.2), 2),
    ):
        width = frame(m, a, b)
        for x in np.linspace(-width / 2, width / 2, count * 2 + 1)[1::2]:
            r = min(1.52, width / count * 0.37)
            curve = pointed(m, x, 0.955, 9.58, 2 * r, 2.36, 1.37, (70, 64, 57), "stone")
            arch(m, x, 1.047, 9.58, 11.94, curve, 0.305)
            m.box(x, -0.965, 10.08, 2 * r, 0.073, 0.27, (113, 105, 88), "stone")
        m.angles.pop()
    # Short pointed gateway visible directly along Maddison Street.
    frame(m, (-1074.76, 683.07), (-1061.73, 676.72))
    curve = pointed(m, -1.24, 0.965, 10.29, 1.94, 2.28, 0.94, (64, 58, 51), "stone")
    arch(m, -1.24, 1.034, 10.29, 12.57, curve, 0.29)
    m.angles.pop()


HANDLERS = {
    "way/184117987": castle_house,
    "way/184120200": juniper,
    "way/184118518": old_court,
    "way/27341565": gate,
    "way/27341611": hall,
    "way/88272970": wool,
    "way/184117628": joseph,
    "way/184117625": duke,
    "way/184117635": office,
}
KEYS = set(HANDLERS)
REPLACE = {"way/184117635"}


def build(m, key):
    HANDLERS[key](m)
