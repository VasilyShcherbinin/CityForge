"""Street studies, High Street 130–137 and two opposite restaurant/bank blocks.

V2's walls remain in place. Local X runs left to right, -Y outwards. Datum
and wall endpoints from the v2 report, raised front roof sections from EA cells.
"""

import math
from itertools import pairwise

import numpy as np
from old_high import arch
from port_canal import trim
from precinct_north import frame, logo, panel, rod

# Wall start, end, ground m ODN, clearance above original joinery, study number.
WALLS = {
    "way/183692911": ((-950.48, 461.04), (-950.64, 469.41), 7.40, 0.139, 170),
    "way/183692906": ((-950.64, 469.41), (-950.80, 474.37), 7.26, 0.134, 173),
    "way/183692909": ((-950.80, 474.37), (-950.95, 479.05), 7.18, 0.137, 175),
    "way/183692910": ((-950.95, 479.05), (-951.08, 483.78), 7.31, 0.138, 176),
    "way/183692904": ((-951.92, 483.84), (-952.74, 493.60), 7.61, 0.135, 179),
    "way/183772301": ((-930.82, 497.06), (-928.63, 486.96), 7.07, 0.15, 180),
    "way/183692914": ((-952.74, 493.60), (-953.47, 501.46), 7.80, 0.131, 183),
    "way/211747577": ((-953.47, 501.46), (-953.62, 505.93), 8.03, 0.146, 185),
    "way/183692905": ((-960.71, 505.89), (-962.15, 519.08), 8.23, 0.13, 189),
    "way/183772283": ((-935.64, 547.06), (-935.08, 531.11), 7.88, 1.18, 199),
}
KEYS = set(WALLS)
REPLACE = set()

CREAM = (225, 218, 196)
WHITE = (225, 224, 214)
SAND = (188, 166, 130)
ASH = (160, 149, 130)
GREEN = (35, 69, 48)
GLASS = (65, 83, 93)
BRICK = (135, 98, 71)
BUFF = (160, 129, 97)
TAN = (176, 140, 88)
INK = (35, 38, 42)
BLUE = (40, 55, 71)
STEEL = (97, 102, 105)
WOOD = (81, 57, 52)
GOLD = (205, 172, 106)
HONEY = (197, 168, 119)
RUST = (151, 68, 45)


def win(m, x, z, w, h, cols=2, rows=2, c=WHITE, d=0.13, glass=GLASS):
    trim(m, x, d - 0.03, z - 0.069, w + 0.136, h + 0.141, INK, 0.124)
    panel(m, x, d - 0.021, z - 0.04, w + 0.082, h + 0.085, c)
    panel(m, x, d - 0.013, z, w, h, glass, "glass")
    for i in range(1, cols):
        panel(m, x + w * (i / cols - 0.5), d, z, 0.046, h, c)
    for i in range(1, rows):
        panel(m, x, d + 0.002, z + h * i / rows, w, 0.044, c)
    trim(m, x, d + 0.057, z - 0.12, w + 0.188, 0.08, c, 0.162)


def skin(m, w, h, c, role="brick", depth=0.19):
    trim(m, 0, 0, -0.34, w - 0.018, h + 0.34, c, depth, role)
    trim(m, 0, 0.113, h - 0.099, w, 0.116, INK, 0.186)


def shop(m, w, door, c, sign, text=WHITE, base=0.29):
    trim(m, 0, 0.08, -0.31, w - 0.03, 3.63, c, 0.112)
    trim(m, 0, 0.24, 3.17, w - 0.02, 0.089, INK, 0.27)
    for a, b in ((-w * 0.5 + 0.127, door - 0.64), (door + 0.64, w * 0.5 - 0.127)):
        if b - a > 0.23:
            win(
                m,
                (a + b) / 2,
                base,
                b - a,
                2.16 - base,
                max(1, round((b - a) / 1.64)),
                1,
                c,
                0.169,
            )
    win(m, door, 0.035, 1.039, 2.12, 1, 1, c, 0.173, (49, 58, 61))
    trim(m, door - 0.42, 0.24, 0.72, 0.024, 0.65, SAND, 0.071)
    logo(m, sign, 0, 0.211, 2.70, w - 0.05, 0.80, text, c)
    for i in (-1, 1):
        trim(m, i * (w / 2 - 0.07), 0.196, -0.17, 0.124, 3.30, c, 0.16)


def cover(m, w, c, reach=1.36):
    m.poly(
        [
            (-w / 2, -reach, 2.16),
            (w / 2, -reach, 2.16),
            (w / 2, -0.21, 2.48),
            (-w / 2, -0.21, 2.48),
        ],
        c,
        "paint",
    )
    trim(m, 0, reach, 2.03, w, 0.14, c, 0.076)
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        rod(m, (x, -0.22, 1.88), (x, -reach, 2.15), 0.022, INK)


def coriander(m, w):
    # Height step near x=-962, behind the restaurant frontage.
    skin(m, w, 8.99, (132, 137, 124), "paint")
    trim(m, 0.09, -0.006, 4.91, w - 0.37, 4.05, (132, 137, 124), 11.1, "paint")
    shop(m, w, 0.03, GREEN, "Coriander")
    cover(m, w - 0.14, GREEN, 1.54)
    logo(m, "LOUNGE", 0, 0.224, 2.33, 2.04, 0.156, WHITE, None)
    for x in (-2.61, 0, 2.61):
        win(m, x, 6.60, 1.07, 1.44, 2, 2, WHITE)
        trim(m, x, 0.185, 8.12, 1.36, 0.088, WHITE, 0.215)
    win(m, 0, 3.56, w - 1.24, 1.63, 8, 2, WHITE)
    trim(m, 0, 0.344, 5.22, w - 1, 0.134, WHITE, 0.38)
    trim(m, 0, 0.121, 5.97, w - 0.93, 0.071, (121, 130, 113), 0.147)
    # Three-part projecting over-window surround and small sculpted medallion.
    for x in (-3.41, 0, 3.41):
        trim(m, x, 0.25, 3.48, 0.125, 1.74, WHITE, 0.25)
    rod(m, (0, -0.13, 5.96), (0, -0.205, 5.96), 0.224, GOLD, 10)
    for x in (-2.55, 0, 2.55):
        trim(m, x, 1.586, 2.07, 0.12, 0.042, WHITE, 0.028)


def narrow(m, w, n):
    if n == 170:
        coriander(m, w)
        return
    skin(m, w, {173: 8.96, 175: 9.51, 176: 10.31}[n], BRICK)
    if n == 173:
        shop(m, w, 1.23, (183, 177, 146), "INDOS", INK)
        for x in (-1.12, 1.12):
            win(m, x, 3.83, 1.14, 1.82, 2, 2, WHITE)
            win(m, x, 6.88, 1.04, 1.18, 2, 1, WHITE)
        trim(m, -0.22, 0.189, 2.36, 2.39, 0.12, RUST, 0.035)
        return
    if n == 175:
        # The white two-height bay with timber black seams is the break between
        # narrow brick frontages in the view looking north from St Michael's.
        shop(m, w, 0.93, (179, 139, 42), "VICTORY", INK)
        trim(m, 0, 0.569, 3.25, 3.54, 5.86, WHITE, 0.599)
        for z in (3.61, 6.64):
            win(m, 0, z, 3.07, 2.18, 4, 2, INK, 0.663)
            for x in (-1.629, 1.629):
                trim(m, x, 0.711, z - 0.23, 0.094, 2.64, INK, 0.162)
        for z in (3.29, 5.98, 6.32, 9.02):
            trim(m, 0, 0.716, z, 3.72, 0.112, INK, 0.727)
        for s in (-1, 1):
            trim(m, s * 1.71, 0.42, 3.39, 0.112, 5.59, INK, 0.50)
        return
    # Shop 134. Offset glazed entrance, three opaque wave bands on the left.
    trim(m, 0, 0.055, -0.18, w - 0.07, 3.52, INK, 0.086)
    win(m, -0.862, 0.07, 2.683, 2.17, 1, 1, INK, 0.119)
    win(m, 1.061, 0.055, 0.917, 2.18, 1, 1, INK, 0.132)
    win(m, 1.946, 0.071, 0.584, 2.155, 1, 1, INK, 0.125)
    for z in (0.18, 0.41, 0.64):
        for a, b in pairwise(np.linspace(-2.19, 0.448, 18)):

            def h(x, z=z):
                return z + 0.135 * math.sin(1.96 * x - 0.51)

            m.poly(
                [
                    (a, -0.146, h(a)),
                    (b, -0.146, h(b)),
                    (b, -0.146, h(b) + 0.18),
                    (a, -0.146, h(a) + 0.18),
                ],
                (169, 181, 181),
                "paint",
            )
    trim(m, 0, 0.212, 2.32, w - 0.024, 0.963, WHITE, 0.16)
    panel(m, 0, 0.232, 2.36, w - 0.106, 0.873, (70, 64, 59))
    logo(m, "Maalu", 0, 0.238, 2.913, 2.21, 0.55, GOLD, None)
    logo(m, "CEYLON BAR AND RESTAURANT", 0, 0.238, 2.506, 3.21, 0.159, GOLD, None)
    logo(m, "134", 1.06, 0.206, 1.14, 0.485, 0.126, WHITE, RUST)
    panel(m, 1.943, 0.154, 1.07, 0.522, 0.721, WHITE)
    for x in (-1.78, 0, 1.78):
        trim(m, x, 0.316, 3.34, 0.053, 0.038, INK, 0.36)
        trim(m, x, 0.374, 3.33, 0.206, 0.094, INK, 0.086)
    for z, h in ((3.99, 2.18), (7.62, 1.27)):
        for x in (-1.064, 1.064):
            win(m, x, z, 1.14, h, 2, 2, WHITE)


def club(m, w, n):
    clubfront = n == 183
    skin(m, w, 9.83 if clubfront else 10.04, BUFF)
    trim(m, 0, 0.069, -0.45, w - 0.048, 3.71, INK, 0.11)
    for j in range(4):
        x = w * (j - 1.5) / 4
        framecol = WOOD if clubfront else WHITE
        win(m, x, 3.69, 1.01, 2.04, 2, 2, framecol)
        win(m, x, 7.141, 1.14, 1.22, 2 if clubfront else 1, 1, framecol)
        if clubfront:
            # Repeated shallow balcony bars outside the tall first-floor lights.
            trim(m, x, 0.551, 3.41, 1.403, 0.164, WOOD, 0.556)
            trim(m, x, 0.534, 4.284, 1.364, 0.168, WOOD, 0.084)
            for u in np.linspace(-0.59, 0.59, 6):
                trim(m, x + u, 0.522, 3.56, 0.026, 0.79, INK, 0.032)
            for side in (-1, 1):
                trim(m, x + side * 0.64, 0.52, 4.26, 0.043, 0.10, INK, 0.51)
            panel(m, x, 0.046, 6.51, 0.395, 0.312, CREAM)
            for k in range(4):
                panel(m, x, 0.05, 6.544 + k * 0.068, 0.365, 0.035, STEEL)
        if clubfront and j == 3:
            win(m, x, 0.06, 1.23, 2.19, 1, 1, WOOD, 0.162, (36, 33, 34))
        else:
            win(m, x, 0.34, w / 4 - 0.32, 1.946, 2, 1, WOOD, 0.148, (34, 30, 35))
        trim(m, x - w / 8 + 0.041, 0.192, -0.14, 0.135, 2.65, WOOD, 0.183)
    trim(m, 0, 0.259, 2.484, w - 0.051, 0.723, BLUE, 0.211)
    if clubfront:
        logo(m, "FOR YOUR EYES ONLY", -0.37, 0.285, 2.855, w - 1.3, 0.605, CREAM, None)
        for z in (0.44, 1.21):
            trim(m, -0.9, 0.37, z, w - 2.28, 0.053, INK)
        for x in np.linspace(-w / 2 + 0.29, w / 2 - 2.03, 36):
            trim(m, x, 0.369, 0.36, 0.023, 1.028, INK, 0.036)
    else:
        trim(m, -1.47, 0.171, 2.45, 4.01, 0.724, (102, 108, 106), 0.185)
    # Vertical black pier showing the initials on the walk-in elevation.
    x = 0.35 if clubfront else w / 2 - 1.28
    trim(m, x, 0.38, 0.18, 0.56, 2.289, INK, 0.28)
    for j, ch in enumerate("FYEO"):
        logo(m, ch, x, 0.396, 2.122 - 0.54 * j, 0.535, 0.469, CREAM, None)


def court(m, w, n):
    if n == 185:
        # Blank perforated masonry end and recessed entrance on the courtyard side.
        skin(m, w, 9.78, BUFF)
        for i in range(6):
            for j in range(4):
                panel(m, (i - 2.5) * 0.493, 0.037, 8.28 + j * 0.31, 0.096, 0.144, INK)
        rod(m, (0, -0.1, 5.64), (0, -0.243, 5.64), 0.59, SAND, 16)
        for k in range(9):
            a = k * math.tau / 9
            rod(
                m,
                (0.34 * math.cos(a), -0.252, 5.64 + 0.34 * math.sin(a)),
                (0.34 * math.cos(a), -0.283, 5.64 + 0.34 * math.sin(a)),
                0.099,
                INK,
            )
        trim(m, 0, 0.104, -0.24, w - 0.084, 3.17, CREAM, 0.138)
        win(m, 0, 0.082, 3.05, 2.13, 3, 1, INK, 0.209)
        trim(m, 0, 0.28, 2.49, w - 0.131, 0.693, (151, 38, 42), 0.19)
        m.angles.pop()
        m.angles.pop()
        w = frame(m, (-953.62, 505.93), (-960.71, 505.89))
        m.angles.append((0, 0, -0.148))
        skin(m, w, 9.87, WHITE, "paint")
        win(m, 0.879, 4.03, 2.125, 2.157, 4, 5, WHITE)
        trim(m, 0, 0.118, 7.24, w - 0.26, 2.23, INK, 0.156)
        for i in range(6):
            for j in range(3):
                x = (i - 2.5) * 0.95
                rod(
                    m,
                    (x, -0.128, 7.69 + 0.496 * j),
                    (x, -0.242, 7.69 + 0.496 * j),
                    0.161,
                    (157, 61, 42) if i % 2 else CREAM,
                )
        logo(m, "SZECHUEN KITCHEN", 0.969, 0.25, 3.22, 3.125, 0.556, GOLD, INK)
        for x in (-0.12, 1.82):
            trim(m, x, 0.156, 1.24, 1.08, 0.61, INK, 0.177)
            panel(m, x, 0.173, 1.31, 0.936, 0.49, GLASS, "glass")
        win(m, -2.11, 0.029, 1.87, 2.27, 2, 1, INK, 0.32)
        logo(m, "SZECHUEN KITCHEN", -2.11, 0.45, 2.63, 2.64, 0.424, CREAM, INK)
        for a, b in pairwise(
            [
                (-3.421, -0.02, 2.851),
                (-3.421, -0.76, 2.851),
                (-0.8, -0.76, 2.851),
                (-0.8, -0.02, 2.851),
            ]
        ):
            m.poly([a, b, (-2.112, -0.03, 4.66)], STEEL, "plain")
            rod(m, a, (-2.112, -0.03, 4.66), 0.035, INK)
        return
    skin(m, w, 10.03, WHITE, "paint")
    trim(m, 0, 0.063, -0.42, w - 0.031, 3.72, (179, 100, 64), 0.146)
    trim(m, 0, 0.137, -0.25, w - 0.02, 0.49, WOOD, 0.161)
    for j in range(4):
        x = (j - 1.5) * w / 4
        win(m, x, 4.075, 2.12, 2.36, 5, 5, WHITE)
        win(m, x, 7.626, 1.544, 1.481, 1, 1, CREAM)
        for s in (-1, 1):
            rod(
                m,
                (x + s * 0.79, -0.188, 6.98),
                (x + s * 0.79, -0.61, 6.857),
                0.032,
                INK,
            )
        trim(m, x, 0.646, 6.837, 2.125, 0.051, WOOD, 0.131)
        win(m, x, 0.48, 2.02, 1.77, 1, 1, WOOD, 0.152)
    win(m, 0, 0.042, 1.83, 2.064, 2, 1, WOOD, 0.21)
    logo(m, "OASIS BAR", 0, 0.254, 2.876, 3.761, 0.62, WHITE, INK)
    cover(m, w - 0.5, INK, 1.26)
    # North return of the bar to West Street.
    m.angles.pop()
    m.angles.pop()
    w = frame(m, (-962.15, 519.08), (-976.27, 517.85))
    m.angles.append((0, 0, -0.155))
    skin(m, w, 10.04, BUFF)
    trim(m, 0, 0.062, -0.26, w - 0.03, 3.52, (168, 89, 61), 0.123)
    for j in range(5):
        x = (j - 2) * w / 5
        win(m, x, 7.626, 1.11, 1.465, 1, 1, WHITE)
        win(m, x, 4.075, 2.28, 2.36, 5, 5, WHITE)
        win(m, x, 1.12, 1.52, 0.89, 1, 1, WOOD)


def ornament(m, w, entrance=False):
    # Ottoman Kitchen. Repeated pilaster intervals and a diagonal pedimented door.
    skin(m, w, 12.52, TAN)
    for z, h, d in [
        (3.91, 0.22, 0.285),
        (4.16, 0.11, 0.386),
        (7.46, 0.114, 0.191),
        (11.31, 0.112, 0.22),
        (11.96, 0.164, 0.292),
        (12.19, 0.16, 0.372),
    ]:
        trim(m, 0, d, z, w, h, SAND, d + 0.06)
    count = 1 if entrance else 4
    pitch = w / count
    for i in range(count):
        x = (i + 0.5) * pitch - w * 0.5
        for z, h in [(4.61, 2.59), (8.14, 2.75)]:
            win(m, x, z, 1.42, h, 1, 2, CREAM)
            for s in (-1, 1):
                trim(m, x + s * 0.813, 0.235, z - 0.121, 0.123, h + 0.294, SAND, 0.282)
            trim(m, x, 0.277, z + h + 0.048, 1.954, 0.14, HONEY, 0.341)
        if entrance:
            trim(m, x, 0.184, -0.32, 1.812, 3.183, WOOD, 0.231)
            win(m, x, 0.035, 1.36, 2.309, 2, 2, WOOD, 0.299)
            arch(m, x, 2.365, 1.399, 0.592, 0.363, SAND, INK, 0.149)
            for s in (-1, 1):
                rod(
                    m,
                    (s * 0.995, -0.359, -0.22),
                    (s * 0.995, -0.359, 3.65),
                    0.147,
                    HONEY,
                    10,
                )
            for y, sz, c in ((-0.441, 1, SAND), (-0.457, 0.78, WOOD)):
                m.poly(
                    [
                        (-1.45 * sz, y, 4.34),
                        (1.45 * sz, y, 4.34),
                        (0, y, 4.34 + 0.75 * sz),
                    ],
                    c,
                    "plain",
                )
            rod(m, (0, -0.463, 4.528), (0, -0.49, 4.528), 0.156, ASH, 12)
        else:
            win(m, x, 0.423, 1.84, 2.722, 1, 3, HONEY, 0.117, (56, 54, 50))
            arch(m, x, 3.14, 1.82, 0.158, 0.16, SAND, INK, 0.104)
            trim(m, x, 0.241, 0.153, 2, 0.216, ASH, 0.299)
        for j in range(4):
            u = x + (j - 1.5) * pitch / 4
            trim(m, u, 0.216, 12.36, 0.13, 0.741, HONEY, 0.142)
            trim(m, u, 0.247, 12.59, 0.184, 0.182, SAND, 0.191)
    for j in range(count + 1):
        x = (w - 0.28) * (j / count - 0.5)
        trim(m, x, 0.213, -0.15, 0.248, 11.591, HONEY, 0.261)
        for z in (0.11, 3.75, 4.39, 7.32, 11.15, 12.31):
            trim(m, x, 0.314, z, 0.387, 0.213, SAND, 0.347)
        trim(m, x, 0.238, 12.374, 0.401, 0.755, HONEY, 0.282)
    trim(m, 0, 0.33, 13.086, w, 0.174, HONEY, 0.386)
    trim(m, 0, 0.219, 3.438, w - 0.111, 0.464, (34, 86, 86), 0.26)
    logo(m, "OTTOMAN KITCHEN", 0, 0.251, 3.661, min(4.3, w - 0.19), 0.305, GOLD, None)
    for x in np.linspace(-w * 0.41, w * 0.41, 3):
        trim(m, x, 0.421, 3.99, 0.132, 0.14, INK, 0.23)


def bank(m, w):
    # Former nightclub, restored banking hall. Keep the retained upper shell.
    skin(m, w, 10.17, (204, 196, 178), "ashlar", 1.25)
    for z, h, d in (
        (0.41, 0.14, 0.18),
        (5.235, 0.117, 0.19),
        (6.36, 0.13, 0.244),
        (9.78, 0.185, 0.258),
    ):
        trim(m, 0, d, z, w, h, CREAM, d + 0.034)
    for x in (-3.85, -1.28, 1.28, 3.85):
        win(m, x, 6.88, 1.167, 1.824, 3, 4, INK)
    for x in (-6.361, 6.361):
        trim(m, x, 0.132, -0.271, 3.08, 10.77, (211, 203, 185), 0.172, "ashlar")
        trim(m, x, 0.354, 9.82, 3.29, 0.29, CREAM, 0.374)
        for y, sz, c in ((-0.441, 1, ASH), (-0.457, 0.78, CREAM)):
            m.poly(
                [
                    (x - 1.618 * sz, y, 5.62),
                    (x + 1.618 * sz, y, 5.62),
                    (x, y, 5.62 + 0.601 * sz),
                ],
                c,
                "paint",
            )
        win(m, x, 6.88, 1.22, 1.824, 3, 4, INK, 0.253)
    for x in (-6.34, 0):
        trim(m, x, 0.292, -0.19, 2.464, 4.061, CREAM, 0.308)
        win(m, x, 0.076, 1.966, 3.411, 2, 2, INK, 0.336, (44, 43, 39))
    arch(m, 0, 3.85, 2.316, 0.87, 0.282, ASH, CREAM, 0.16)
    for x in (-2.219, 2.219, 6.361):
        win(m, x, 1.24, 1.142, 2.91, 3, 5, INK, 0.251)
    logo(m, "Unilife", -6.32, 0.422, 3.23, 1.904, 0.408, CREAM, INK)


def build(m, key):
    a, b, z, d, n = WALLS[key]
    start = {role: len(t) for role, t in m.parts.items()}
    initial = len(m.angles)
    w = frame(m, a, b)
    m.angles.append((0, 0, -d))
    try:
        if n in (170, 173, 175, 176):
            narrow(m, w, n)
        elif n in (179, 183):
            club(m, w, n)
        elif n in (185, 189):
            court(m, w, n)
        elif n == 180:
            ornament(m, w)
            del m.angles[initial:]
            # The roof steps down near X=-918. Follow the clipped corner in
            # ENU, avoiding a rectangular overshoot into the adjacent Dolphin.
            ring = [
                a,
                b,
                (-926.56, 485.43),
                (-922.14, 486.02),
                (-918.44, 486.09),
                (-918.44, 497.31),
                a,
            ]
            for p, q in pairwise(ring):
                m.poly([(*p, 6.21), (*q, 6.21), (*q, 12.45), (*p, 12.45)], TAN, "brick")
            m.poly([(*p, 12.45) for p in ring[:-1]], STEEL, "plain")
            w = frame(m, b, (-926.56, 485.43))
            m.angles.append((0, 0, -d))
            ornament(m, w, True)
            del m.angles[initial:]
            w = frame(m, (-921.94, 484.46), (-903.77, 484.18))
            m.angles.append((0, 0, -0.153))
            skin(m, w, 10.85, TAN)
            for x in np.linspace(-7.68, 7.68, 6):
                for h in (1.22, 4.41, 7.94):
                    win(m, x, h, 1.184, 2.12)
            for x in (-5.32, -1.63):
                trim(m, x, -1.47, 6.28, 0.702, 8.03, TAN, 0.74, "brick")
                trim(m, x, -1.393, 14.26, 0.886, 0.183, HONEY, 0.902)
        else:
            bank(m, w)
        for role, parts in m.parts.items():
            for tri, _ in parts[start.get(role, 0) :]:
                tri[:, 2] += z
    finally:
        del m.angles[initial:]
