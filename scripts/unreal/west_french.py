"""French Street, ENU metres above ODN. See studies/old-west/french.json."""

import math
from itertools import pairwise

import numpy as np
import shapely as sh
from precinct_north import frame, logo, panel, rod

OFFICE = "way/183691882"
SCHOOL = "way/183691880"
EAGLE = "way/184117660"
FLATS = "way/184117641"
RETURN = "way/183691890"
REPLACE = {OFFICE, SCHOOL, EAGLE, FLATS, RETURN}
KEYS = REPLACE.copy()

RED = (151, 79, 54)
BROWN = (122, 64, 51)
PALE = (222, 213, 192)
SLATE = (78, 79, 80)
IRON = (54, 53, 52)
WHITE = (222, 218, 201)
OCHRE = (167, 137, 92)
STONE = (189, 175, 148)


def blockers():
    return []


def light(m, x, d, z, w, h, n=3, v=3, rise=0, trim=WHITE):
    # Pair of sash rails plus thinner glazing bars and a segmental brick head.
    panel(m, x, d, z, w, h, IRON)
    panel(m, x, d + 0.01, z + 0.052, w - 0.088, h - 0.07, (75, 93, 104), "glass")
    if rise:
        crown = np.linspace(0, math.pi, 13)

        def point(t, o, y):
            return (x + (w / 2 + o) * math.cos(t), -y, z + h + (rise + o) * math.sin(t))

        m.poly([point(t, 0, d + 0.014) for t in crown], (63, 78, 86), "glass")
        for j, (a, b) in enumerate(pairwise(crown)):
            for inside, outside, col in [
                (0, 0.06, trim),
                (0.089, 0.259, RED if j % 2 else BROWN),
            ]:
                m.poly(
                    [
                        point(a, inside, d + 0.052),
                        point(a, outside, d + 0.052),
                        point(b, outside, d + 0.052),
                        point(b, inside, d + 0.052),
                    ],
                    col,
                    "paint",
                )
    for j in range(n + 1):
        extra = rise * math.sqrt(max(0, 1 - (j / n * 2 - 1) ** 2))
        panel(
            m,
            x + w * (j / n - 0.5),
            d + 0.029,
            z,
            0.061 if j in (0, n) or j % 2 == 0 else 0.023,
            h + extra,
            trim,
        )
    for j in range(v + 1):
        panel(
            m,
            x,
            d + 0.036,
            z + j * h / v,
            w,
            0.061 if j in (0, v) or j * 2 == v else 0.025,
            trim,
        )
    m.box(x, -d, z - 0.107, w + 0.236, 0.29, 0.107, STONE, "ashlar")


def mass(m, ring, bottom, top, colour=RED, role="brick"):
    outline = sh.orient_polygons(sh.Polygon(ring))
    for a, b in pairwise(outline.exterior.coords):
        m.poly([(*a, bottom), (*b, bottom), (*b, top), (*a, top)], colour, role)
    for t in sh.constrained_delaunay_triangles(outline).geoms:
        m.poly(
            [(*xy, top) for xy in sh.orient_polygons(t).exterior.coords[:-1]],
            SLATE,
            "plain",
        )


def pitched(m, x, y, w, depth, eave, ridge, colour=RED):
    # Gable parallel to local X with a pale coping and an unbroken slate ridge.
    for s in (-1, 1):
        u = x + s * w / 2
        pts = [
            (x, y - 0.093, ridge),
            (u, y - 0.093, eave),
            (u, y + depth + 0.093, eave),
            (x, y + depth + 0.093, ridge),
        ]
        m.poly(pts[::s], SLATE, "tile")
        rod(m, pts[0], pts[1], 0.094, STONE, 6, "ashlar")
        m.box(u, y + depth / 2, eave - 0.086, 0.178, depth + 0.21, 0.107, IRON, "paint")
    for d, s in ((y, 1), (y + depth, -1)):
        m.poly(
            [(x - w / 2, d, eave), (x + w / 2, d, eave), (x, d, ridge)][::s],
            colour,
            "brick",
        )
    m.box(x, y + depth / 2, ridge - 0.056, 0.16, depth + 0.179, 0.098, SLATE, "tile")


def stack(m, x, y, top):
    m.box(x, y, top - 3.3, 0.813, 0.65, 3.3, BROWN, "brick")
    m.box(x, y, top - 0.24, 0.983, 0.81, 0.14, RED, "brick")
    for u in (-0.212, 0.212):
        rod(m, (x + u, y, top), (x + u, y, top + 0.53), 0.141, (159, 95, 64), 8)


def fence(m, start, end, z, height):
    m.box((start + end) / 2, -0.46, z - 0.39, end - start, 0.38, 0.57, BROWN, "brick")
    for x in np.linspace(start, end, int((end - start) * 6.2)):
        m.box(x, -0.48, z + 0.16, 0.034, 0.036, height, IRON, "paint")
    for level in (0.27, height - 0.04):
        m.box(
            (start + end) / 2,
            -0.48,
            z + level,
            end - start,
            0.056,
            0.043,
            IRON,
            "paint",
        )


def eagle(m):
    # Eastern facade looks towards St John's. The south wall carries the
    # large white painted sign, visible up the hill from Town Quay.
    w = frame(m, (-1047.59, 276.76), (-1044.75, 288.61))
    z = 7.93
    ring = [(-6.092, 0), (6.092, 0), (5.88, 13.91), (-6.4, 13.93)]
    mass(m, ring, z - 0.06, 22.68)
    mass(
        m, [(-2.67, 13.84), (1.36, 13.84), (1.36, 20.51), (-2.6, 20.5)], z - 0.03, 23.01
    )
    m.box(0, 0.081, 22.66, w, 0.19, 1.69, RED, "brick")
    # Gable spans the depth of the warehouse. Front elevation is stepped.
    for side, angle, x in [(-1, -math.pi / 2, -6.092), (1, math.pi / 2, 6.092)]:
        m.angles.append((angle, x, 6.96))
        # Account for the skew in the original west corners.
        offset = 0.31 if side < 0 else -0.21
        pts = [
            (-6.96, -offset if side < 0 else 0, 22.67),
            (6.96, 0 if side < 0 else -offset, 22.67),
            (0, -offset / 2, 26.19),
        ]
        m.poly(pts, RED, "brick")
        if side < 0:
            # Exact face plane of painted lettering, no bitmap.
            m.angles.append((math.atan2(0.31, 13.92), 0, -0.155))
            panel(m, 0, 0.047, 20.68, 9.89, 2.91, (211, 208, 193), "paint")
            m.poly(
                [(-4.945, -0.047, 23.59), (4.945, -0.047, 23.59), (0, -0.047, 25.67)],
                (211, 208, 193),
                "paint",
            )
            for word, b, h, width in (
                ("MAY & WADE", 23.49, 1.27, 7.91),
                ("EXPORT GROCERS", 22.21, 0.87, 9.73),
                ("SHIPPING CONTRACTORS", 21.25, 0.74, 9.74),
            ):
                logo(m, word, 0, 0.064, b, width, h, (45, 45, 47), None)
            m.angles.pop()
        m.angles.pop()
    for side in (0, 1):
        a, b = (
            [(-6.092, 0, 22.68), (6.092, 0, 22.68)]
            if side == 0
            else [(-6.4, 13.93, 22.68), (5.88, 13.91, 22.68)]
        )
        m.poly(
            [a, b, (5.985, 6.96, 26.19), (-6.246, 6.96, 26.19)][
                :: 1 if not side else -1
            ],
            SLATE,
            "tile",
        )
    m.box(0, -0.018, z - 0.17, w, 0.18, 1.57, (69, 69, 67), "plain")
    for j, x in enumerate((-3.86, 0, 3.86)):
        if j == 0:
            panel(m, x, 0.136, z - 0.08, 2.91, 3.31, (147, 148, 138), "paint")
            for u in np.linspace(x - 1.37, x + 1.37, 16):
                panel(m, u, 0.154, z, 0.025, 3.1, (95, 92, 84))
            light(m, x, 0.17, 11.16, 2.89, 0.59, 5, 1, 0.53)
        else:
            light(m, x, 0.155, 9.27, 2.79, 2.53, 6, 4, 0.53)
        for t in np.linspace(-1.55, 1.55, 5):
            m.box(
                x + t,
                -0.139,
                11.97 + 0.29 * (1 - (t / 1.55) ** 2),
                0.16,
                0.11,
                0.47,
                STONE,
                "ashlar",
            )
        light(m, x, 0.109, 13.04, 2.984, 2.52, 6, 4)
        light(m, x, 0.11, 17.23, 2.984, 1.79, 6, 2, 0.42)
        light(m, x, 0.127, 20.57, 2.99, 2.32, 6, 4, 0.57 if j == 1 else 0)
        # Three dark embossed panels with the foundry initials.
        m.box(x, -0.103, 15.55, 3.055, 0.185, 1.62, (50, 51, 53), "paint")
        for k in (-1, 0, 1):
            u = x + k * 1.014
            m.box(u, -0.191, 15.63, 0.954, 0.057, 1.46, (64, 66, 68), "paint")
            if k:
                for s in (-1, 1):
                    rod(
                        m,
                        (u, -0.241, 15.84),
                        (u + s * 0.317, -0.241, 16.39),
                        0.046,
                        IRON,
                    )
                    rod(
                        m,
                        (u + s * 0.317, -0.241, 16.39),
                        (u, -0.241, 16.91),
                        0.046,
                        IRON,
                    )
            else:
                for i, letter in enumerate(("W", "&", "M")):
                    logo(
                        m,
                        letter,
                        u,
                        0.231,
                        15.94 + 0.415 * i,
                        0.693,
                        0.392,
                        (91, 92, 94),
                        None,
                    )
        if j != 1:
            m.box(x, -0.14, 23.04, 3.69, 0.447, 0.256, PALE, "ashlar")
    for x in (-5.93, -1.91, 1.91, 5.93):
        m.box(x, -0.106, z, 0.341, 0.314, 15.74, RED, "brick")
        for top in (20.17, 21.27, 22.47, 23.36):
            m.box(x, -0.228, top, 0.46, 0.2, 0.186, STONE, "ashlar")
    for j, width in enumerate((4.12, 2.93, 1.85, 0.83)):
        b = 23.36 + j * 0.47
        m.box(0, -0.105, b, width, 0.44, 0.47, RED, "brick")
        m.box(0, -0.122, b + 0.342, width + 0.137, 0.54, 0.128, STONE, "ashlar")
    # Finial in silhouette.
    for s in (-1, 1):
        rod(m, (0, -0.171, 25.23), (s * 0.442, -0.171, 25.64), 0.079, (146, 120, 77))
    m.box(0, -0.16, 25.14, 0.223, 0.24, 0.675, (170, 148, 103), "ashlar")
    stack(m, -5.49, 3.32, 25.69)
    m.box(-2.09, -0.203, 9.41, 0.68, 0.1, 0.278, PALE, "ashlar")
    logo(m, "1903", -2.09, 0.266, 9.55, 0.65, 0.205, IRON, None)
    # Outer face of a short attached boundary wall south of the warehouse.
    m.box(-13.24, 0.306, 6.69, 14.53, 0.441, 3.31, (139, 86, 61), "brick")
    m.box(-13.24, 0.306, 10, 14.57, 0.55, 0.137, STONE, "ashlar")
    m.angles.pop()


def school(m):
    # Two distinct gables. The southern one is set back behind the entrance.
    frame(m, (-1033.39, 298.45), (-1034.83, 290.97))
    z = 7.08
    mass(
        m,
        [
            (-3.81, 0),
            (3.81, 0),
            (3.79, 2.68),
            (10.48, 2.67),
            (10.75, 18.18),
            (-3.99, 18.21),
        ],
        z - 0.05,
        15.56,
    )
    mass(
        m,
        [
            (-5.14, 8.63),
            (-3.95, 8.5),
            (-3.89, 18.18),
            (25.03, 18.08),
            (25.34, 27.98),
            (2.58, 27.9),
            (2.58, 24.76),
            (-2.44, 24.89),
            (-5.1, 22.39),
        ],
        z - 0.04,
        14.37,
        (160, 106, 77),
    )
    mass(
        m,
        [
            (2.58, 27.89),
            (21.09, 27.89),
            (20.92, 42.45),
            (16.49, 42.59),
            (16.55, 45.27),
            (2.48, 45.4),
        ],
        z - 0.04,
        11.54,
        (161, 114, 85),
    )
    for x, y, w in ((0, 0, 7.62), (7.13, 2.67, 6.68)):
        pitched(m, x, y, w, 18.21 - y, 15.56, 18.8)
        m.angles.append((0, x, y))
        m.box(0, -0.062, z - 0.138, w, 0.212, 1.08, (79, 68, 64), "brick")
        for level in (11.42, 15.13, 16.46, 17.48):
            width = w if level < 15.56 else w * (18.8 - level - 0.18) / 3.24
            m.box(0, -0.077, level, width, 0.192, 0.185, STONE, "ashlar")
        for s in (-1, 1):
            m.box(s * (w / 2 - 0.19), -0.089, z, 0.354, 0.339, 8.535, RED, "brick")
            m.box(
                s * (w / 2 - 0.19), -0.12, 15.43, 0.423, 0.382, 0.164, STONE, "ashlar"
            )
        for u, width in ((-2.22, 0.94), (0, 1.82), (2.22, 0.94)):
            light(m, u, 0.091, 12.49, width, 2.28, 4 if u == 0 else 2, 4, 0.244)
        for u in np.linspace(-w * 0.346, w * 0.346, 4 if y == 0 else 3):
            light(m, u, 0.127, 8.35, 1.22, 2.39, 2, 4)
            for s in (-1, 1):
                m.box(u + s * 0.585, -0.121, 10.85, 0.15, 0.17, 0.42, PALE, "ashlar")
        if y == 0:
            logo(
                m,
                "ST JOHN'S PRIMARY SCHOOL",
                0,
                0.236,
                11.71,
                6.381,
                0.783,
                IRON,
                STONE,
            )
        else:
            fence(m, -2.19, 3.15, 7.16, 1.44)
        m.angles.pop()
    # Recessed link, gated entry and narrow side stair.
    panel(m, 4.72, -2.597, 7.1, 1.63, 2.78, IRON, "paint")
    m.box(4.72, 2.07, 9.78, 2.08, 1.45, 0.24, STONE, "ashlar")
    for u in (4.1, 4.53, 4.96, 5.39):
        m.box(u, 2.47, 7.07, 0.042, 0.063, 2.69, IRON, "paint")
    for x in (-3.21, 9.89):
        stack(m, x, 5.21, 17.62)
    for i in range(19):
        m.box(
            11.15, 12.67 - 0.286 * i, 7.21 + i * 0.21, 1.07, 0.317, 0.104, IRON, "paint"
        )
    rod(m, (11.67, 12.71, 8.32), (11.67, 7.47, 12.11), 0.044, IRON)
    # Open side of school gate on the north pier.
    for x in (-4.03, -5.33):
        m.box(x, 0.071, 6.88, 0.098, 0.105, 2.651, IRON, "paint")
    for x in np.linspace(-5.26, -4.11, 10):
        m.box(x, 0.083, 7.15, 0.032, 0.035, 2.15, IRON, "paint")
    for z in (7.32, 9.22):
        m.box(-4.68, 0.075, z, 1.35, 0.076, 0.065, IRON, "paint")
    m.angles.pop()


def archaeology(m):
    w = frame(m, (-1050.54, 228.99), (-1053.67, 218.59))
    z = 6.31
    m.box(0, 10.465, z - 0.077, w, 20.93, 5.51, RED, "brick")
    pitched(m, 0, 0, w, 20.93, 11.74, 14.41)
    stack(m, -4.39, 3.46, 14.66)
    stack(m, 4.07, 17.71, 14.23)
    for x in (-4.97, -2.15, 2.15, 4.97):
        m.box(x, -0.123, z - 0.16, 0.45, 0.37, 5.64, BROWN, "brick")
        m.box(x, -0.197, 11.47, 0.6, 0.41, 0.205, STONE, "ashlar")
    for x in (-3.53, 0, 3.53):
        light(m, x, 0.099, 8.42, 2.72 if x == 0 else 1.47, 2.84, 6 if x == 0 else 3, 6)
        m.box(x, -0.174, 7.08, 2.32 if x else 3.64, 0.157, 0.157, BROWN, "brick")
    # Fanlight and shallow curved brick head.
    for a, b in pairwise(np.linspace(0, math.pi, 23)):

        def q(t, o):
            return ((1.76 + o) * math.cos(t), -0.143, 11.53 + (1.25 + o) * math.sin(t))

        m.poly([(0, -0.144, 11.53), q(a, 0), q(b, 0)], (71, 86, 96), "glass")
        m.poly([q(a, 0), q(a, 0.12), q(b, 0.12), q(b, 0)], STONE, "ashlar")
    for x in np.linspace(-1.55, 1.55, 9):
        panel(m, x, 0.159, 11.51, 0.045, 1.25 * math.sqrt(1 - (x / 1.76) ** 2), WHITE)
    m.box(0, -0.124, 11.28, w, 0.413, 0.23, STONE, "ashlar")
    for side in (-1, 1):
        m.angles.append((side * math.pi / 2, side * w / 2, 10.46))
        for x in (-8.68, -5.18, -1.78, 1.78, 5.18, 8.68):
            light(m, x, 0.071, 8.54, 2.16, 2.24, 5, 5, 0.35)
        for x in (-10.29, -6.92, -3.53, 0, 3.53, 6.92, 10.29):
            m.box(x, -0.091, 6.24, 0.343, 0.263, 5.42, BROWN, "brick")
        m.angles.pop()
    m.angles.append((math.pi / 2, w / 2, 10.46))
    m.box(1.78, -0.18, 6.24, 2.92, 0.46, 4.47, RED, "brick")
    panel(m, 1.78, 0.422, 6.29, 1.98, 3.2, (136, 151, 147), "paint")
    light(m, 1.78, 0.435, 8.62, 1.81, 0.72, 6, 2)
    logo(m, "Southampton Archaeology Unit", 1.78, 0.554, 9.68, 2.72, 0.29, IRON, WHITE)
    for x in (0.51, 3.05):
        m.box(x, -0.524, 6.28, 0.268, 0.325, 3.67, WHITE, "paint")
    m.box(1.78, -0.481, 9.87, 3.14, 1.28, 0.142, WHITE, "paint")
    for u, v in pairwise(
        [(0.2, -1.14), (3.36, -1.14), (3.36, 0.16), (0.2, 0.16), (0.2, -1.14)]
    ):
        m.poly([(*u, 10), (*v, 10), (1.78, -0.43, 10.62)], SLATE, "tile")
    fence(m, -9.96, 9.91, 6.22, 1.48)
    m.angles.pop()
    m.angles.pop()


def rail(m, x, d, z, w, glass=False):
    m.box(x, -d, z + 1.067, w, 0.059, 0.058, IRON, "paint")
    if glass:
        panel(m, x, d, z + 0.09, w, 0.91, (105, 136, 142), "glass")
    else:
        for h in (0.18, 0.81):
            m.box(x, -d, z + h, w, 0.04, 0.034, PALE, "paint")
        panel(m, x, d, z + 0.214, w, 0.535, (83, 95, 78), "plain")
    for u in np.linspace(x - w / 2, x + w / 2, 5):
        m.box(u, -d - 0.013, z, 0.039, 0.05, 1.094, IRON, "paint")


def flats(m):
    w = frame(m, (-1049.73, 291.64), (-1042.64, 330.28))
    z = 8.12
    # Keep the street edge at the front of the galleries. The entrance and
    # the glazing behind the galleries lie a full metre back.
    m.box(0, 5.39, z - 0.089, w, 8.59, 12.145, OCHRE, "brick")
    for s in (-1, 1):
        m.box(s * (w / 2 - 0.085), 0.554, z - 0.149, 0.179, 1.19, 11.97, OCHRE, "brick")
        m.angles.append((s * math.pi / 2, s * (w / 2), 4.841))
        for j in range(4):
            m.box(0, -0.01, z + j * 2.813, 9.69, 0.14, 0.217, (89, 92, 78), "paint")
        m.angles.pop()
    for j in range(5):
        x = w * (j / 5 - 0.4)
        m.box(x - 3.77, 0.536, z, 0.265, 1.128, 11.22, OCHRE, "brick")
        for floor in range(4):
            b = z + floor * 2.807
            m.box(x, 0.512, b - 0.044, w / 5, 1.39, 0.157, WHITE, "paint")
            m.box(
                x + 1.87, 0.521, b + 0.036, 3.82, 1.241, 2.741, (155, 161, 138), "paint"
            )
            light(m, x + 1.87, 0.149, b + 0.949, 3.71, 1.64, 4, 1)
            m.box(
                x + 1.87,
                -0.133,
                b + 0.14,
                3.812,
                0.132,
                0.633,
                (160, 166, 145),
                "paint",
            )
            light(m, x - 1.91, -1.032, b + 0.566, 3.18, 1.97, 3, 1)
            if floor:
                rail(m, x - 1.851, 0.182, b + 0.095, 3.46)
                if (j + floor) % 3 == 0:
                    m.box(
                        x - 1.34,
                        -0.26,
                        b + 0.831,
                        0.91,
                        0.23,
                        0.216,
                        (89, 65, 46),
                        "paint",
                    )
                    for k in range(8):
                        m.box(
                            x - 1.76 + 0.116 * k,
                            -0.268,
                            b + 1.04,
                            0.122,
                            0.22,
                            0.133 + 0.08 * (k % 2),
                            [(133, 68, 77), (66, 95, 48)][k % 2],
                            "plain",
                        )
            else:
                panel(
                    m, x - 2.93, -1.014, z + 0.141, 1.067, 2.304, (47, 64, 59), "paint"
                )
            m.angles.append((math.pi, 0, 9.69))
            for u in (-2.21, 1.62):
                light(m, x + u, 0.053, b + 0.735, 2.19, 1.72, 3, 1)
            m.angles.pop()
    m.box(0, 4.83, z + 11.227, w + 0.18, 9.92, 0.844, (85, 90, 81), "plain")
    m.angles.pop()


def opposite(m):
    # White rendered upper storeys over a brick podium, glass corner galleries.
    w = frame(m, (-1026.51, 332.25), (-1030.88, 305.55))
    z = 7.32
    # A rear cross-wing climbs to 14–16 m on the height raster. Use the v2
    # survey corners, split at the inside elbow to keep the courtyard clear.
    mass(
        m,
        [
            (-13.53, 0),
            (13.53, 0),
            (13.81, 13.4),
            (-5.19, 14.59),
            (-5.06, 16.61),
            (-12.88, 16.58),
        ],
        z - 0.061,
        17.14,
        (209, 207, 200),
        "paint",
    )
    mass(
        m,
        [(-15.03, 16.52), (-5.19, 14.59), (-4.04, 38.51), (-14.47, 39.09)],
        z - 0.078,
        21.96,
        (158, 99, 78),
    )
    for a, b, n, k in [
        ((-12.88, 16.58), (-13.53, 0), 4, 3),
        ((13.53, 0), (13.81, 13.4), 3, 3),
        ((-14.47, 39.09), (-15.03, 16.52), 6, 4),
        ((-5.19, 14.59), (-4.04, 38.51), 6, 4),
        ((-4.04, 38.51), (-14.47, 39.09), 3, 4),
    ]:
        length = frame(m, a, b)
        for j in range(k):
            for x in np.linspace(-length * 0.35, length * 0.35, n):
                light(
                    m, x, 0.075, z + 0.91 + j * (3.4 if k == 4 else 3), 1.66, 1.79, 2, 1
                )
        m.angles.pop()
    m.box(0, -0.164, z - 0.18, w, 0.47, 3.61, (145, 88, 68), "brick")
    m.box(0, -0.205, z + 3.355, w, 0.51, 6.41, (208, 206, 196), "paint")
    for x in (-10.98, -6.75, -2.23, 2.23, 6.75, 10.98):
        light(m, x, 0.506, z + 0.782, 2.28, 1.98, 2, 1)
        for floor in (0, 1):
            b = z + 3.48 + floor * 3.036
            light(m, x, 0.531, b + 0.437, 2.27, 2.153, 3, 1)
            if abs(x) > 10:
                m.box(x, -0.954, b, 4.64, 1.391, 0.213, STONE, "plain")
                rail(m, x, 1.61, b + 0.212, 4.49, True)
                for s in (-1, 1):
                    u = x + s * 2.241
                    m.box(u, -0.965, b + 0.993, 0.068, 1.344, 0.05, SLATE, "paint")
                    m.poly(
                        [
                            (u, -1.6, b + 0.196),
                            (u, -0.464, b + 0.196),
                            (u, -0.464, b + 1.08),
                            (u, -1.6, b + 1.08),
                        ][::s],
                        (101, 132, 149),
                        "glass",
                    )
        if abs(x) > 10:
            for u in (x - 1.92, x + 1.92):
                rod(
                    m,
                    (u, -1.312, z - 0.366),
                    (u, -1.312, z + 3.584),
                    0.163,
                    (203, 202, 191),
                    10,
                    "plain",
                )
    m.box(0, -0.249, z + 9.67, w, 0.78, 0.189, (123, 126, 127), "paint")
    m.angles.pop()


def build(m, key):
    {OFFICE: archaeology, SCHOOL: school, EAGLE: eagle, FLATS: flats, RETURN: opposite}[
        key
    ](m)
