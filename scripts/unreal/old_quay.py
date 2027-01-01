"""Old Town waterfront. All dimensions in metres in the source survey frame."""

import math
from itertools import pairwise

import numpy as np
import shapely as sh
from oldtown_front import GOLD, INK, IVORY, SAND, SLATE, arch
from precinct_north import frame, logo, panel, rod
from precinct_walk import paving

STONE = (160, 152, 136)
PALE = (224, 222, 209)
BLUE = (42, 43, 83)
TINT = (71, 88, 94)
RED = (154, 43, 35)


def turn(m, x, y, profile, c, n=20):
    for theta in np.arange(n) * math.tau / n:
        for a, b in pairwise(profile):
            m.poly(
                [
                    (x + r * math.cos(t), y + r * math.sin(t), z)
                    for (r, z), t in [
                        (a, theta),
                        (a, theta + math.tau / n),
                        (b, theta + math.tau / n),
                        (b, theta),
                    ]
                ],
                c,
                "paint",
            )


def body(m, poly, base, height, col, role, cap):
    poly = sh.orient_polygons(poly)
    for a, b in pairwise(poly.exterior.coords):
        m.poly([(*a, base), (*b, base), (*b, height), (*a, height)], col, role)
    for f in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
        m.poly(
            [(*p, height) for p in list(sh.orient_polygons(f).exterior.coords)[:3]],
            cap,
            "plain",
        )


def pier(m, r):
    # Street side is the long NE edge. Rear on the pier is one storey.
    ring = np.array(r["outline"][0])
    a, b = ring[6:8]
    w = frame(m, a, b)
    t = (b - a) / w
    local = (ring - (a + b) / 2) @ np.array([t, t[::-1] * [-1, 1]]).T
    z = r["ground"]
    poly = sh.Polygon(local)
    body(m, poly, z - 0.18, z + 4.25, PALE, "paint", SLATE)
    body(
        m,
        poly.intersection(sh.box(-20, -1, 20, 10.2)),
        z + 4.24,
        z + 7.81,
        PALE,
        "paint",
        SLATE,
    )
    # Quadrant ribs and a gold finial, above the semi-circular glazed centre.
    dome = [
        (4.03, z + 7.74),
        (4.12, z + 8.09),
        (3.82, z + 8.26),
        (3.82, z + 10.2),
        (3.57, z + 10.5),
        (3.25, z + 11.61),
        (2.29, z + 12.8),
        (0.96, z + 13.61),
        (0.24, z + 13.78),
    ]
    turn(m, 0, 3.48, dome, PALE, 32)
    for a in np.arange(12) * math.pi / 6:

        def radial(radius, h, a=a):
            return (
                (radius + 0.04) * math.cos(a),
                3.48 + (radius + 0.04) * math.sin(a),
                h,
            )

        for p, q in pairwise(dome[3:]):
            rod(m, radial(*p), radial(*q), 0.077, IVORY)
    rod(m, (0, 3.48, z + 13.68), (0, 3.48, z + 15.36), 0.083, GOLD)
    turn(m, 0, 3.48, [(0.03, z + 14.2), (0.33, z + 14.7), (0.05, z + 15.4)], GOLD)
    for h, depth in [(3.84, 0.48), (4.18, 0.25), (7.54, 0.19), (7.79, 0.39)]:
        m.box(0, -depth * 0.45, z + h, w + 0.1, depth, 0.18, IVORY, "paint")
    for i in (-1, 1):
        for x in [4.45, 5.18, 6.92, 8.68, 10.41, 11.55]:
            x *= i
            for h in (0.34, 4.54):
                panel(m, x, 0.032, z + h, 1.09, 2.48, BLUE if h < 1 else SAND)
                panel(m, x, 0.055, z + h + 0.12, 0.93, 2.2, TINT, "glass")
                for col in [-0.155, 0.155]:
                    panel(m, x + col, 0.079, z + h + 0.12, 0.039, 2.2, PALE)
                for row in range(1, 6):
                    panel(m, x, 0.081, z + h + 0.12 + row * 0.36, 0.94, 0.042, PALE)
        for x in (3.63, 9.75, 12.35):
            m.box(i * x, -0.112, z, 0.37, 0.4, 7.75, PALE, "paint")
            for y in (0.05, 3.57, 7.21):
                m.box(i * x, -0.16, z + y, 0.61, 0.48, 0.23, IVORY, "paint")
        rod(m, (i * 11.3, 0, z + 7.92), (i * 11.3, 0, z + 10.47), 0.036, SLATE)
    for x in np.linspace(-2.75, 2.75, 7):
        d = 0.86 - 0.065 * x * x
        m.box(x, -d / 2, z, 0.95, d, 7.84, BLUE, "paint")
        for h in (0.31, 4.27):
            panel(m, x, d + 0.019, z + h, 0.83, 3.16, TINT, "glass")
            for k in (0, 1, 2, 3):
                panel(m, x, d + 0.037, z + h + k, 0.84, 0.064, PALE)
        m.box(x - 0.432, -d - 0.05, z, 0.084, 0.15, 7.66, PALE, "paint")
    logo(m, "ROYAL PIER", 0, 1.04, z + 7.84, 7.1, 0.69, IVORY, BLUE)
    m.box(0, -0.66, z + 3.86, 7.26, 1.41, 0.21, PALE, "paint")
    for j in range(31):
        m.box((j - 15) * 0.23, -1.32, z + 4.02, 0.03, 0.042, 0.79, INK, "paint")
    m.box(0, -1.32, z + 4.8, 6.98, 0.055, 0.052, INK, "paint")
    m.angles.pop()
    # Return the window and sill rhythm around the end pavilions.
    for j in (5, 7):
        w = frame(m, ring[j], ring[j + 1])
        for x in np.linspace(-0.31 * w, 0.31 * w, 4):
            for h in (0.48, 4.53):
                panel(m, x, 0.054, z + h, 1.19, 2.34, BLUE)
                panel(m, x, 0.081, z + h + 0.08, 1.05, 2.18, TINT, "glass")
                for dy in (0.54, 1.1, 1.66):
                    panel(m, x, 0.099, z + h + dy, 1.14, 0.047, PALE)
                panel(m, x, 0.106, z + h, 0.055, 2.3, PALE)
        for h in (3.84, 7.58):
            m.box(0, -0.05, z + h, w, 0.28, 0.22, PALE, "paint")
        m.angles.pop()


def pool(m, r):
    # A smooth asymmetric diving-hall hump and the lower northern shell.
    # Control heights relative to ground from the EA one-metre profile.
    shape = sh.orient_polygons(sh.Polygon(r["outline"][0]))
    z = r["ground"]

    def roof(x, y):
        a = 9.1 + 2.2 * math.exp(-(((y - 554) / 13) ** 2))
        b = 14.98 - 0.017 * (y - 533) ** 2 - 0.003 * min(0, x + 1210) ** 2
        peak = 5.55 * math.exp(-(((x + 1182) / 13) ** 2) - ((y - 531) / 9) ** 2)
        return z + max(a, b + peak)

    # Constrain every perimeter vertex so the variable-height fascia meets the roof.
    shape = sh.segmentize(shape, 2.9)
    for a, b in pairwise(shape.exterior.coords):
        za, zb = roof(*a), roof(*b)
        m.poly(
            [(*a, z - 0.15), (*b, z - 0.15), (*b, zb - 0.4), (*a, za - 0.4)],
            (135, 83, 58),
            "brick",
        )
        m.poly([(*a, za - 0.4), (*b, zb - 0.4), (*b, zb), (*a, za)], SLATE, "paint")
        w = frame(m, a, b)
        if min(a[1], b[1]) < 550:
            for h in (1.6, 4.27, 6.94):
                panel(m, 0, 0.03, z + h, w - 0.042, 2.51, TINT, "jade")
                m.box(-w / 2, -0.084, z + 0.62, 0.118, 0.155, 8.91, SLATE, "paint")
        else:
            panel(m, 0, 0.035, z + 3.9, w - 0.06, 1.92, TINT, "glass")
        m.angles.pop()
    grid = np.mgrid[-1237:-1160:2.8, 517:592:2.8].reshape(2, -1).T
    sites = sh.multipoints(
        np.vstack((grid[sh.contains_xy(shape, *grid.T)], sh.get_coordinates(shape)))
    )
    for tri in sh.get_parts(sh.delaunay_triangles(sites)):
        cut = tri.intersection(shape)
        if cut.area < 0.0001:
            continue
        for f in sh.get_parts(sh.constrained_delaunay_triangles(cut)):
            m.poly(
                [
                    (*p, roof(*p))
                    for p in list(sh.orient_polygons(f).exterior.coords)[:3]
                ],
                PALE,
                "paint",
            )
    for x in (-1211, -1197, -1183):
        y = 536
        h = roof(x, y)
        rod(m, (x, y, h - 0.22), (x, y, h + 4.9), 0.11, IVORY)
        for dy in (-12, 12):
            rod(m, (x, y, h + 4.86), (x, y + dy, roof(x, y + dy)), 0.04, SLATE)


def gate(m, r):
    # Keep the adjacent v2 tower. A separate gatehouse bridges the east exit.
    ring = np.array(r["outline"][0])
    z = r["ground"]
    body(
        m,
        sh.Polygon([*ring[:9], *ring[13:-1]]).buffer(0),
        z - 0.25,
        z + 9.78,
        STONE,
        "stone",
        SLATE,
    )
    w = frame(m, ring[8], ring[9])
    m.box(0, 4.14, z + 4.58, w, 8.28, 4.95, STONE, "stone")
    centre = -3.92
    for a, b in [(-w / 2, centre - 2.28), (centre + 2.28, w / 2)]:
        m.box((a + b) / 2, 4.14, z - 0.23, b - a, 8.28, 4.82, STONE, "stone")
    for d in (0, 8.28):
        for u, v in pairwise(np.linspace(0, math.pi, 19)):

            def pt(t, r, y):
                return (centre + r * math.cos(t), y, z + 3.06 + 0.71 * r * math.sin(t))

            m.poly(
                [
                    pt(u, 2.28, d),
                    pt(v, 2.28, d),
                    (pt(v, 2.28, d)[0], d, z + 4.72),
                    (pt(u, 2.28, d)[0], d, z + 4.72),
                ],
                STONE,
                "stone",
            )
            if d == 0:
                m.poly(
                    [
                        pt(u, 2.28, 0),
                        pt(u, 2.28, 8.28),
                        pt(v, 2.28, 8.28),
                        pt(v, 2.28, 0),
                    ],
                    SAND,
                    "stone",
                )
                m.poly(
                    [
                        pt(u, 2.28, -0.03),
                        pt(u, 2.6, -0.03),
                        pt(v, 2.6, -0.03),
                        pt(v, 2.28, -0.03),
                    ],
                    SAND,
                    "ashlar",
                )
    for x in (-6.6, -4.32, -2.19, 1.36, 4.13, 6.25):
        panel(m, x, 0.041, z + 6.22, 0.64, 1.26, SLATE)
        arch(m, x, 0.074, z + 7.48, 0.65, 0.36, SAND)
        m.box(x, -0.06, z + 6.13, 0.82, 0.22, 0.107, IVORY, "stone")
    for x in (-7.5, -1, 7.45):
        m.box(x, 4, z - 0.08, 0.58, 8.62, 9.84, STONE, "stone")
    for i in (-1, 1):
        m.poly(
            [
                (i * w / 2, 0, z + 9.49),
                (i * w / 2, 8.28, z + 9.49),
                (i * w / 2, 4.14, z + 11.3),
            ][::i],
            STONE,
            "stone",
        )
        m.poly(
            [
                (-w / 2, 4.14 + i * 4.34, z + 9.54),
                (w / 2, 4.14 + i * 4.34, z + 9.54),
                (w / 2, 4.14, z + 11.3),
                (-w / 2, 4.14, z + 11.3),
            ][::(-i)],
            SLATE,
            "tile",
        )
    m.angles.pop()
    a, b = ring[6:8]
    frame(m, a, b)
    for x in [-1.32, 1.25]:
        panel(m, x, 0.07, z + 5, 0.48, 1.4, INK)
        arch(m, x, 0.091, z + 6.4, 0.48, 0.28, SAND)
    m.angles.pop()


HANDLERS = {"way/30914539": pier, "way/30063415": pool, "way/183691392": gate}
REPLACE = set(HANDLERS)


def tower(m, r):
    a, b, c = r["outline"][0][:3]
    z = r["ground"]
    for u, v in [(a, b), (b, c)]:
        w = frame(m, u, v)
        m.box(0, -0.071, z + 1.03, w, 0.161, 11.4, STONE, "stone")
        for h in (1.0, 6.6, 11.9):
            m.box(0, -0.166, z + h, w + 0.07, 0.29, 0.19, SAND, "ashlar")
        for side in (-1, 1):
            for j in range(24):
                m.box(
                    side * (w - 0.65) / 2,
                    -0.19,
                    z + 1 + j * 0.47,
                    0.65 if j % 2 else 0.78,
                    0.17,
                    0.459,
                    SAND,
                    "ashlar",
                )
            for h in (3.99, 8.7):
                x = side * 0.47
                panel(m, x, 0.18, z + h, 0.59, 1.32, INK)
                m.box(x, -0.193, z + h - 0.09, 0.82, 0.205, 0.13, SAND, "ashlar")
                arch(m, x, 0.213, z + h + 1.32, 0.6, 0.21, SAND)
        for j in range(5):
            x = (j - 2) * (w - 0.96) / 4
            m.box(x, 0.09, z + 12.26, 0.96, 0.68, 0.85, STONE, "stone")
        m.angles.pop()


HANDLERS["way/519439070"] = tower
KEYS = set(HANDLERS)


def extra(m, num, wall):
    _, c, t, w, h, z = wall
    m.angles.append((math.atan2(t[1], t[0]), *c))
    if num in (34, 184):
        for x in [-w * 0.277, w * 0.22]:
            wing = w * (0.122 if num == 34 else 0.155)
            apex = z + h + 1.91
            m.poly(
                [
                    (x - wing, -0.145, z + h - 0.05),
                    (x + wing, -0.145, z + h - 0.05),
                    (x, -0.145, apex),
                ],
                (147, 70, 53),
                "brick",
            )
            for side in [-1, 1]:
                rod(
                    m,
                    (x + wing * side, -0.2, z + h),
                    (x, -0.2, apex),
                    0.094,
                    IVORY if num == 184 else SLATE,
                )
                m.poly(
                    [
                        (x + wing * side, -0.14, z + h),
                        (x + wing * side, 3.34, z + h),
                        (x, 3.34, apex),
                        (x, -0.14, apex),
                    ][::side],
                    SLATE,
                    "tile",
                )
            panel(m, x, 0.17, z + h + 0.056, 0.82, 1, TINT, "glass")
        if num == 184:
            x = w / 2 - 0.79
            turn(
                m,
                x,
                0.19,
                [
                    (1.08, z + 3.62),
                    (1.14, z + 3.82),
                    (0.94, z + 4),
                    (0.94, z + h + 0.06),
                    (1.24, z + h + 0.19),
                    (0.06, z + h + 2.55),
                    (0.045, z + h + 3.19),
                ],
                SLATE,
            )
            turn(m, x, 0.19, [(0.97, z + 4), (0.97, z + h - 0.07)], (137, 62, 47))
            m.box(x, -1.07, z + 3.77, 0.96, 0.088, 1.3, INK, "paint")
            panel(m, x, 1.131, z + 3.88, 0.79, 1.08, (121, 70, 42))
            rod(m, (x, -1.1, z + 5), (x, 0, z + 5.29), 0.037, INK)
    if num == 184:
        # Paint and fascia continue round the corner into Upper Bugle Street.
        # The actual two edges differ from a right angle. A square return
        # intersected the retained red-brick shell partway along the fascia.
        original = m.angles.pop()
        frame(m, (-1075.78, 504.41), (-1076.07, 494.74))
        m.box(0, -0.229, z + 0.12, 9.28, 0.36, 3.21, INK, "paint")
        for x in (-3.48, -1.16, 1.16, 3.48):
            panel(m, x, 0.425, z + 0.49, 2.06, 2.43, TINT, "glass")
            panel(m, x, 0.452, z + 2.38, 2.06, 0.069, IVORY)
            panel(m, x, 0.464, z + 0.49, 0.055, 2.43, IVORY)
            m.box(x - 1.09, -0.46, z, 0.16, 0.17, 3.25, INK, "paint")
        logo(m, "THE TITANIC", 0, 0.52, z + 3.38, 9.45, 0.66, IVORY, INK)
        m.box(0, -0.39, z + 3.77, 9.39, 0.39, 0.115, IVORY, "paint")
        m.angles.pop()
        m.angles.append(original)
    if num == 20:
        for side in (-1, 1):
            x = side * (w / 2 - 0.5)
            m.box(x, 0.58, z + h - 0.15, 0.68, 0.82, 0.83, SAND, "brick")
            for k in [-0.2, 0.2]:
                turn(
                    m,
                    x + k,
                    0.58,
                    [
                        (0.142, z + h + 0.61),
                        (0.132, z + h + 1.18),
                        (0.165, z + h + 1.19),
                    ],
                    (153, 92, 62),
                )
    m.angles.pop()


TREE = (-1057.4, 456.4)
LAMP = (-1065.1, 450.6)
KIOSK = (-995.14, 132.22)


def square(m):
    # A raised iron lantern and tree grille on St Michael's Square.
    x, y = LAMP
    z = paving(x, y)
    turn(
        m,
        x,
        y,
        [
            (0.51, z - 0.12),
            (0.51, z + 0.15),
            (0.41, z + 0.29),
            (0.21, z + 0.31),
            (0.19, z + 1.09),
            (0.115, z + 1.31),
            (0.072, z + 3.42),
            (0.21, z + 3.53),
            (0.15, z + 3.63),
        ],
        INK,
    )
    m.box(x, y, z + 3.56, 0.39, 0.39, 0.58, (216, 213, 189), "paint")
    for i in (-0.19, 0.19):
        for j in (-0.19, 0.19):
            m.box(x + i, y + j, z + 3.52, 0.04, 0.04, 0.68, INK, "paint")
    turn(m, x, y, [(0.408, z + 4.15), (0.09, z + 4.42), (0.03, z + 4.65)], INK, 8)
    x, y = TREE
    z = paving(x, y)
    for j in range(13):
        m.box(x + (j - 6) * 0.117, y, z - 0.029, 0.091, 1.54, 0.052, SLATE, "paint")
    for x in np.arange(-1074.7, -1053, 3.1):
        y = 442.23
        z = paving(x, y)
        turn(
            m,
            x,
            y,
            [
                (0.094, z - 0.06),
                (0.076, z + 0.23),
                (0.059, z + 0.85),
                (0.083, z + 0.88),
                (0.025, z + 0.97),
            ],
            INK,
            8,
        )
    # Historic kiosk immediately east of the pale front on Town Quay.
    x, y = KIOSK
    z = paving(x, y)
    m.angles.append((-0.285, x, y))
    m.box(0, 0, z - 0.08, 0.91, 0.91, 2.39, RED, "paint")
    for j in range(4):
        m.angles.append((j * math.pi / 2, 0, 0))
        for u in (-0.23, 0, 0.23):
            for v in range(8):
                panel(m, u, 0.47, z + 0.28 + v * 0.215, 0.195, 0.181, TINT, "pane")
        logo(m, "TELEPHONE", 0, 0.497, z + 2.14, 0.8, 0.172, INK, IVORY)
        m.angles.pop()
    m.box(0, 0, z + 2.31, 0.99, 0.99, 0.084, RED, "paint")
    turn(m, 0, 0, [(0.49, z + 2.39), (0.26, z + 2.52), (0.03, z + 2.54)], RED)
    m.angles.pop()


def blockers():
    return [
        [*TREE, 0.51],
        [*LAMP, 0.38],
        [*KIOSK, 0.61],
        *[[x, 442.23, 0.31] for x in np.arange(-1074.7, -1053, 3.1)],
    ]
