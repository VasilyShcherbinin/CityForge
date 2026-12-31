"""West frontage of High Street, from West Street to the glazed office link.

Coordinates in local metres east and north. Elevations are above Ordnance Datum.
Backs, roof meshes, survey heights and plot boundaries remain in the v2 shell.
"""

import math
from itertools import pairwise

import numpy as np
from port_canal import trim
from precinct_north import frame, logo, panel, rod

# OSM way -> v2 street edge(s), floor datum and study number. The southern
# building steps back between the pale concrete part and the metal entrance.
SITES = {
    "way/183760348": (
        202,
        8.11,
        [(-957.71, 535.85), (-958.37, 544.65), (-959.06, 544.76), (-959.68, 553.32)],
    ),
    "way/183760344": (205, 7.94, [(-959.68, 553.32), (-960.49, 562.53)]),
    "way/183760337": (209, 8.00, [(-959.63, 562.61), (-960.32, 570.64)]),
    "way/183760339": (211, 8.02, [(-960.32, 570.64), (-960.85, 576.41)]),
    "way/183760343": (213, 7.91, [(-960.85, 576.41), (-961.34, 580.82)]),
    "way/183760333": (215, 7.82, [(-961.34, 580.82), (-961.79, 586.92)]),
    "way/183760338": (220, 7.65, [(-961.79, 586.92), (-962.49, 592.81)]),
    "way/183760342": (224, 7.63, [(-962.49, 592.81), (-963.07, 600.63)]),
    "way/183760331": (228, 7.64, [(-963.07, 600.63), (-963.43, 604.75)]),
    "way/183760334": (232, 7.87, [(-963.43, 604.75), (-964.17, 613.58)]),
    "way/183760336": (242, 8.47, [(-965.06, 623.37), (-965.52, 628.23)]),
    "way/183760341": (246, 8.60, [(-965.52, 628.23), (-966.07, 635.24)]),
    "way/183760330": (250, 8.72, [(-966.07, 635.24), (-966.66, 641.50)]),
    "way/183760335": (255, 8.84, [(-966.66, 641.50), (-967.35, 650.09)]),
}
KEYS = set(SITES)
REPLACE = set()

CHALK = (224, 220, 207)
RIM = (182, 181, 170)
DARK = (38, 41, 44)
GREY = (84, 86, 84)
SILVER = (168, 172, 169)
GOLD = (196, 159, 101)
BLUE = (37, 62, 92)
TEAL = (45, 115, 111)
RED = (166, 41, 44)
WOOD = (94, 69, 49)
GLASS = (62, 80, 88)
STEEL = (73, 82, 84)
INK = (29, 32, 34)
GREEN = (39, 71, 58)
HONEY = (189, 158, 109)
# Name, surround, fascia, lettering, door offset as a fraction of plot width.
SHOPS = {
    209: ("Pol-Plan Insurance", RED, RED, CHALK, 0.18),
    211: ("MAIL BOXES ETC.", GREY, INK, CHALK, -0.28),
    213: ("ARMY CAREERS", DARK, INK, CHALK, 0.23),
    215: ("COFFEE 8", WOOD, GREEN, CHALK, -0.1),
    220: ("E BAKEHOUSE", RIM, CHALK, INK, 0.19),
    224: ("", BLUE, BLUE, CHALK, 0.12),
    228: ("", BLUE, BLUE, CHALK, -0.17),
    232: ("LA VITA CAFFE", WOOD, DARK, GOLD, -0.24),
    242: ("JASMINE NAILS", CHALK, TEAL, CHALK, 0.21),
    246: ("BILTONG & BANGERS", GREEN, DARK, CHALK, 0.15),
    250: ("Celly's", CHALK, (104, 151, 52), CHALK, -0.18),
}


def casing(m, x, z, w, h, depth, colour=DARK):
    trim(m, x, depth, z - 0.063, w + 0.124, h + 0.126, colour, 0.125)


def flats(m, w, n, top):
    # The Star Hotel photographs show a single line of plaster and broad
    # ribbon openings across separate property units, not columns of sashes.
    trim(m, 0, 0.16, -0.38, w - 0.015, top + 0.35, CHALK, 0.18)
    trim(m, 0, 0.263, top - 0.108, w, 0.095, GREY, 0.246)
    trim(m, 0, 0.258, top - 0.209, w, 0.098, RIM, 0.239)
    trim(m, 0, 0.286, 3.21, w, 0.148, RIM, 0.252)
    trim(m, 0, 0.237, 3.38, w, 0.096, CHALK, 0.16)
    for floor in range(2):
        z = top - 5.61 + floor * 2.824
        span = min(w - 0.81, 5.48)
        columns = max(4, round(span / 0.794))
        pitch = span / columns
        h = 1.345 if floor == 0 else 1.262
        casing(m, 0, z, span, h, 0.217, STEEL)
        for j in range(columns):
            a = -span * 0.5 + pitch * j
            # Office blinds, light curtains and a few drawn sections.
            shade = (j + 3 * n + floor * 2) % 9
            colour = [
                (78, 98, 111),
                (142, 149, 142),
                (83, 98, 99),
                (166, 165, 147),
                (100, 117, 123),
                (69, 86, 91),
                (139, 150, 155),
                (71, 81, 90),
                (107, 124, 130),
            ][shade]
            panel(m, a + pitch * 0.5, 0.228, z, pitch, h, colour, "glass")
            if shade in (3, 6):
                for k in range(4):
                    panel(m, a + pitch * (k + 0.58) / 4, 0.231, z, 0.02, h, RIM)
            elif shade == 8:
                panel(m, a + pitch * 0.5, 0.233, z + h * 0.58, pitch, h * 0.42, RIM)
            if not floor and j % 3 != 2:
                panel(m, a + pitch * 0.5, 0.244, z + h - 0.284, pitch, 0.054, CHALK)
        for j in range(columns + 1):
            panel(
                m,
                -span / 2 + j * pitch,
                0.248,
                z,
                0.074 if j % 3 == 0 else 0.039,
                h,
                CHALK,
            )
        trim(m, 0, 0.287, z - 0.104, span + 0.247, 0.097, RIM, 0.205)
        trim(m, 0, 0.265, z + h, span + 0.15, 0.062, CHALK, 0.107)
        for s in (-1, 1):
            trim(
                m,
                s * (span / 2 + 0.068),
                0.258,
                z - 0.066,
                0.099,
                h + 0.154,
                CHALK,
                0.126,
            )


def display(m, left, right, base, h, col, seed):
    if right - left < 0.12:
        return
    width = right - left
    x = (left + right) * 0.5
    panel(
        m,
        x,
        0.261,
        base,
        width,
        h,
        (49 + seed % 11, 65 + seed % 8, 70 + seed % 12),
        "glass",
    )
    count = math.ceil(width / 1.68)
    for j in range(1, count):
        trim(m, left + j * width / count, 0.296, base, 0.053, h, col, 0.049)
    trim(m, x, 0.291, base + h - 0.343, width, 0.049, col, 0.05)


def fascia(m, w, n):
    label, col, banner, text, door = SHOPS[n]
    door *= w
    trim(m, 0, 0.235, -0.45, w - 0.041, 3.62, col, 0.099)
    trim(m, 0, 0.267, -0.177, w - 0.043, 0.245, GREY, 0.154)
    storebase = 0.34 if n in (209, 211, 213, 224, 228) else 0.125
    display(m, -w / 2 + 0.113, door - 0.63, storebase, 2.39 - storebase, col, n)
    display(m, door + 0.63, w / 2 - 0.113, storebase, 2.39 - storebase, col, n + 3)
    panel(m, door, 0.257, 0.018, 1.081, 2.333, (47, 57, 59), "glass")
    trim(m, door, 0.305, 2.08, 1.084, 0.05, col, 0.091)
    trim(m, door - 0.401, 0.366, 0.792, 0.034, 0.576, SILVER, 0.097)
    for s in (-1, 1):
        trim(m, s * (w / 2 - 0.094), 0.337, -0.14, 0.138, 3.32, CHALK, 0.193)
        trim(m, s * (w / 2 - 0.094), 0.379, 0.04, 0.157, 0.24, RIM, 0.235)
    trim(m, 0, 0.352, 2.418, w - 0.19, 0.739, banner, 0.158)
    trim(m, 0, 0.42, 3.14, w - 0.135, 0.058, GREY, 0.198)
    if label:
        logo(m, label, 0, 0.384, 2.796, w - 0.64, 0.534, text, None)
    # Sign brackets, slim spotlights and applied glass details.
    if n in (209, 211, 232, 246):
        for x in np.linspace(-w * 0.36, w * 0.36, 3):
            trim(m, x, 0.6, 3.241, 0.035, 0.038, INK, 0.449)
            trim(m, x, 0.677, 3.206, 0.193, 0.075, DARK, 0.112)
    if n == 209:
        for x in (-2.546, -1.556, -0.547):
            panel(m, x, 0.29, 0.714, 0.722, 0.99, CHALK)
            panel(m, x, 0.296, 1.358, 0.601, 0.238, RED)
            for k in range(3):
                panel(m, x, 0.301, 0.84 + 0.147 * k, 0.48, 0.038, GREY)
        trim(m, door, 0.294, 1.37, 1.065, 0.125, RED, 0.035)
    if n in (211, 213):
        # Broad sign board and rectangular display panels by the doors.
        s = -1 if door > 0 else 1
        for i in range(2):
            x = door + s * (1.184 + 0.822 * i)
            panel(m, x, 0.305, 0.847, 0.7, 1.04, RIM)
            panel(m, x, 0.315, 0.904, 0.609, 0.904, BLUE if i else CHALK)
            panel(m, x, 0.324, 1.55, 0.515, 0.165, CHALK if i else RED)
    if n in (224, 228):
        # Former bank. Retain the heavy steel-blue framed ground floor but omit
        # the lettering since the lease has changed hands.
        for j in range(round(w / 0.245)):
            panel(
                m, -w / 2 + 0.186 + j * 0.245, 0.37, 2.47, 0.079, 0.613, (49, 77, 106)
            )
        trim(m, 0, 0.526, 3.099, w - 0.091, 0.149, STEEL, 0.365)
        trim(m, 0, 0.312, 0.009, w - 0.156, 0.316, (55, 74, 96), 0.091)
    if n in (215, 220, 232):
        x = w * 0.264 if door < 0 else -w * 0.257
        trim(m, x, 0.309, 0.884, 0.552, 0.897, WOOD, 0.061)
        panel(m, x, 0.32, 0.93, 0.483, 0.806, INK)
        for i in range(5):
            panel(m, x, 0.329, 1.068 + 0.127 * i, 0.36, 0.026, CHALK)
        # Recessed shade and warm interior lamps, no luminous surfaces.
        for u in (-w * 0.302, 0, w * 0.312):
            trim(m, u, 0.321, 1.873, 0.264, 0.081, HONEY, 0.047)
            trim(m, u, 0.315, 1.962, 0.022, 0.349, DARK, 0.021)
    if n == 232:
        # Curved veil over the door and narrow first-floor guard.
        for a, b in pairwise(np.linspace(0, math.pi * 0.5, 7)):

            def edge(x, v):
                return x, -0.358 - 0.644 * math.sin(v), 2.204 + 0.281 * math.cos(v)

            half = w / 2 - 0.208
            m.poly(
                [edge(-half, b), edge(half, b), edge(half, a), edge(-half, a)],
                DARK,
                "paint",
            )
        trim(m, 0, 1.009, 2.142, w - 0.416, 0.092, INK)
        for z in (3.516, 4.191):
            trim(m, 0, 0.441, z, w - 0.394, 0.038, INK)
        for x in np.linspace(-w / 2 + 0.232, w / 2 - 0.232, 43):
            trim(m, x, 0.437, 3.515, 0.021, 0.698, INK, 0.025)
    if n == 242:
        for x in (-1.683, -0.726, 0.206):
            panel(m, x, 0.317, 0.62, 0.737, 1.13, (151, 182, 169))
            panel(m, x, 0.32, 0.697, 0.651, 0.854, CHALK)
            for j in range(3):
                rod(
                    m,
                    (x + (j - 1) * 0.145, -0.327, 1.073),
                    (x + (j - 1) * 0.145, -0.34, 1.073),
                    0.056,
                    (167, 102, 103),
                    7,
                )
    if n == 246:
        # Shop front is dense with small framed notices and low display strips.
        for i in range(2):
            trim(m, -1.46, 0.305, 0.391 + 0.424 * i, 3.11, 0.051, WOOD, 0.064)
            for j in range(8):
                trim(
                    m,
                    -2.85 + 0.374 * j,
                    0.319,
                    0.442 + 0.424 * i,
                    0.247,
                    0.187 + 0.057 * (j % 3),
                    [HONEY, WOOD, GREEN][(j + i) % 3],
                    0.048,
                )
        for s in (-1, 1):
            panel(m, door + s * 0.85, 0.324, 0.812, 0.328, 0.616, RED)
            panel(m, door + s * 0.85, 0.33, 1.16, 0.267, 0.144, CHALK)
    if n == 250:
        for x in (-2.28, 1.803):
            trim(m, x, 0.322, 1.38, 0.675, 0.556, CHALK, 0.06)
            trim(m, x, 0.337, 1.612, 0.579, 0.223, banner, 0.038)
        for z in (0.65, 0.746):
            panel(m, 0, 0.337, z, w - 0.324, 0.033, CHALK)


def office(m, w, top):
    # The building at 163 steps up to a dark first floor and narrow clerestory,
    # unlike the painted shop row immediately south of it.
    trim(m, 0, 0.153, -0.432, w - 0.034, top + 0.43, (185, 175, 157), 0.189, "ashlar")
    for z, h, c in [(3.52, 2.881, (48, 55, 59)), (7.46, 1.458, (99, 121, 127))]:
        casing(m, 0, z, w - 0.86, h, 0.189, INK)
        panel(m, 0, 0.212, z, w - 0.86, h, c, "glass")
        for x in np.linspace(0.43 - w / 2, w / 2 - 0.43, 10):
            trim(m, x, 0.262, z, 0.052, h, INK, 0.102)
        panel(m, 0, 0.271, z + h * 0.66, w - 0.82, 0.049, DARK)
    trim(m, 0, 0.242, top - 0.092, w, 0.108, INK, 0.132)
    trim(m, 0, 0.224, -0.24, w - 0.5, 3.56, (31, 59, 72), 0.071)
    for j in range(5):
        x = w * (j - 2) * 0.182
        panel(m, x, 0.254, 0.26, 1.434, 2.317, (75, 98, 105), "glass")
        if j in (0, 1, 4):
            panel(m, x, 0.277, 0.62, 1.195, 1.63, CHALK)
            panel(m, x, 0.286, 1.88, 1.141, 0.339, TEAL)
            for k in range(5):
                panel(m, x, 0.296, 0.79 + 0.172 * k, 0.881, 0.039, STEEL)
    logo(m, "Howden", 0, 0.363, 2.924, w - 0.422, 0.72, CHALK, (26, 57, 80))
    trim(m, 0, 0.411, 3.294, w - 0.304, 0.106, GREY, 0.284)


def bank(m, w, palette, side=False):
    # The Bank spans three materials. The white corner grid turns down West
    # Street, where the photo shows a narrow dark entrance between shop bays.
    cream = palette == 0
    top = 15.46 if cream else 14.266
    tone = [(205, 198, 177), (85, 82, 76), (181, 146, 102)][palette]
    role = "brick" if palette == 2 else "paint"
    trim(m, 0, 0.137, -0.46, w - 0.012, 15.95, tone, 0.184, role)
    if not cream:
        trim(m, 0, 0.194, top, w, 15.573 - top, DARK, 0.176)
        trim(m, 0, 0.261, top, w, 0.126, SILVER, 0.175)
        trim(m, 0, 0.311, 15.459, w, 0.091, INK, 0.373)
    else:
        trim(m, 0, 0.213, top - 0.125, w, 0.157, GREY, 0.323)
    spans = 7 if side else (3 if cream else 4)
    pitch = w / spans
    for i in range(spans):
        x = w * ((i + 0.5) / spans - 0.5)
        # Tall retail glazing. The end section of West Street has a recessed lobby.
        entrance = i == 2 if side else i == 1
        trim(m, x, 0.205, -0.41, pitch - 0.112, 4.07, DARK, 0.089)
        trade = pitch - (0.57 if cream else 0.43)
        panel(
            m,
            x,
            0.226,
            0.037 if entrance else 0.237,
            trade,
            2.872 if entrance else 2.672,
            GLASS,
            "glass",
        )
        trim(m, x, 0.265, 0.211, trade, 0.064, INK, 0.087)
        if entrance:
            trim(m, x, 0.257, 0.083, 0.048, 2.781, INK, 0.05)
            for s in (-1, 1):
                trim(m, x + s * 0.129, 0.316, 0.716, 0.035, 0.807, SILVER, 0.087)
        if side and i == 2:
            trim(m, x, 0.338, -0.21, trade, 3.074, INK, 0.136)
            panel(m, x, 0.351, 0.059, trade - 0.31, 2.361, (61, 66, 67), "glass")
        for floor in range(4):
            dz = (top - 3.72) / 4
            z = 3.72 + floor * dz
            width = pitch * (0.61 if cream else 0.50)
            h = dz - 0.49
            casing(m, x, z, width, h, 0.18, INK)
            panel(
                m,
                x,
                0.199,
                z,
                width,
                h,
                (62 + 6 * ((i + floor) % 4), 80 + 4 * (i % 3), 89 + 4 * floor),
                "glass",
            )
            if cream:
                trim(m, x - 0.108, 0.228, z, 0.069, h, INK, 0.058)
                panel(
                    m,
                    x - width * 0.25 - 0.06,
                    0.235,
                    z + h * 0.473,
                    width * 0.5 - 0.128,
                    0.062,
                    INK,
                )
            else:
                panel(m, x, 0.235, z + h * 0.442, width, 0.069, INK)
            if (i + floor) % 3 == 0:
                panel(
                    m,
                    x + width * 0.20,
                    0.214,
                    z + 0.063,
                    width * 0.327,
                    h - 0.12,
                    (135, 144, 145),
                )
            # Pale projecting fins and deeper square jambs give the grid its relief.
            if cream:
                trim(
                    m,
                    x + width * 0.5 + 0.22,
                    0.295,
                    z - 0.048,
                    0.365,
                    h + 0.165,
                    (154, 149, 136),
                    0.209,
                )
                trim(m, x, 0.354, z - 0.356, pitch, 0.286, tone, 0.225)
            elif palette == 2:
                trim(
                    m,
                    x - width * 0.5 - 0.17,
                    0.292,
                    z - 0.097,
                    0.226,
                    h + 0.184,
                    (132, 105, 74),
                    0.164,
                    "brick",
                )
        if cream or palette == 2:
            xedge = (i + 1) * pitch - w / 2 - 0.078
            trim(m, xedge, 0.429, 3.61, 0.11, top - 3.67, CHALK, 0.316)
        else:
            trim(m, x + 0.454 * pitch, 0.206, 3.69, 0.022, top - 3.73, DARK, 0.084)
        if not cream:
            panel(
                m, x, 0.218, top + 0.324, pitch - 0.39, 0.481, (91, 110, 121), "glass"
            )
    if side:
        return
    if cream:
        logo(
            m,
            "HEAVENLY DESSERTS",
            0,
            0.294,
            3.28,
            w - 0.18,
            0.643,
            (216, 188, 135),
            DARK,
        )
    elif palette == 1:
        logo(m, "THE BANK", 0, 0.296, 3.255, 4.25, 0.517, CHALK, DARK)
        trim(m, 0, 0.581, 3.616, w - 0.14, 0.111, DARK, 0.493)
    else:
        logo(m, "Uoffer Global", 0, 0.271, 3.283, w - 0.318, 0.662, CHALK, DARK)


def build(m, key):
    n, datum, points = SITES[key]
    start = {k: len(t) for k, t in m.parts.items()}
    depth = len(m.angles)
    try:
        if n in (202, 205):
            if n == 202:
                width = frame(m, (-978.92, 533.82), points[0])
                bank(m, width, 0, True)
                m.angles.pop()
            for i, (a, b) in enumerate(pairwise(points)):
                width = frame(m, a, b)
                if width < 1:
                    trim(m, 0, 0.183, -0.369, width, 15.86, GREY, 0.192)
                else:
                    bank(m, width, 2 if n == 205 else (0 if i == 0 else 1))
                m.angles.pop()
        else:
            w = frame(m, *points)
            # Local relief follows each plot's floor but aligns the roof edge.
            top = 18.48 - datum
            if n == 255:
                office(m, w, top)
            else:
                flats(m, w, n, top)
                fascia(m, w, n)
        for role, parts in m.parts.items():
            for tri, _ in parts[start.get(role, 0) :]:
                tri[:, 2] += datum
    finally:
        del m.angles[depth:]
