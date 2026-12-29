"""Harbour Lights Picturehouse, see studies/ocean-village/cinema.md."""

from itertools import pairwise

import numpy as np

from cityforge.scene.details import Assembly, Face

BASE = 2.6
STEEL = (197, 206, 207)
WHITE = (236, 234, 221)
WOOD = (120, 114, 109)
BOARD = (151, 144, 135)
SLATE = (73, 84, 91)
FRAME = (44, 57, 66)
GLASS = (61, 99, 120)
SKY = (105, 149, 168)


def _letters(m):
    f = Face(m, 30.6, 9.46, 90)
    letters = [
        "24040020",
        "1410",
        "00042024",
        "24040020 0222",
        "0004122420",
        "00042420 0222",
    ]
    for i, letter in enumerate(letters):
        x = (i - 2.5) * 0.82
        f.rect(x, 11.85, 0.065, 0.49, 0, 0.055, FRAME)
        for path in letter.split():
            points = [
                (x + 0.25 * (int(a) - 1), 12.2 + 0.24 * int(b))
                for a, b in zip(path[::2], path[1::2])
            ]
            for p, q in pairwise(points):
                f.line(p, q, 0.06, 0.125, WHITE)
                f.line(p, q, 0.115, 0.078, (33, 127, 195))


def _sail(m):
    m.group = "Harbour_Lights_stair"

    # Bowed inclined glazing, steering the stair out towards the marina.
    def point(t, z):
        return np.array(
            [
                30.05 + 4.7 * t + 1.9 * t * (1 - t),
                11.46 - 3.84 * t + 1.6 * t * (1 - t),
                z,
            ]
        )

    def height(t):
        return 11.97 - 1.58 * t

    for i, (a, b) in enumerate(pairwise(np.linspace(0, 1, 9))):
        p, q = point(a, 0.12), point(b, 0.12)
        r, s = point(b, height(b)), point(a, height(a))
        m.put([p, q, r, s], [[0, 2, 1], [0, 3, 2]], SKY if i % 3 else GLASS)
        m.beam(p, s, 0.09, STEEL)
        m.beam(s, r, 0.21, WHITE)
        for j in range(1, 12):
            m.beam(
                point(a, 0.12 + j * (height(a) - 0.12) / 12),
                point(b, 0.12 + j * (height(b) - 0.12) / 12),
                0.052,
                SLATE,
            )
        m.put([s, r, (30.05, 7.61, 11.97)], [[0, 2, 1]], STEEL)
    m.beam(point(1, 0), point(1, height(1)), 0.12, WHITE)
    f = Face(m, 0, 7.61, 0)
    f.shape(
        [(26, 0), (34.75, 0), (34.75, 10.4), (30.05, 11.97), (26, 11.97)],
        0,
        0.04,
        GLASS,
    )
    for x in np.linspace(26, 34.75, 8):
        f.rect(x, 0, 0.08, min(11.97, 10.4 + 0.332 * (34.75 - x)), 0.045, 0.055, STEEL)
    for z in np.arange(0.85, 10.4, 0.85):
        f.rect(30.36, z, 8.76, 0.057, 0.06, 0.09, SLATE)
    m.block(25.5, 30.05, 7.62, 11.46, 0, 11.93, STEEL)
    _letters(m)


def _hull(m, y0, y1, count, h):
    m.group = "Harbour_Lights_timber"
    # Raked soffits project eastward over the foyer. Box reveals separate
    # the recessed upper windows, with an open steel shade over each bay.
    f = Face(m, 0, y0, 0)
    f.shape(
        [(16, 2.8), (25.4, 6.62), (25.4, h - 0.22), (16, h - 0.22)],
        y0 - y1,
        y1 - y0,
        WOOD,
    )
    for x in np.arange(16, 25.36, 0.25):
        m.box(
            (x, (y0 + y1) / 2, 2.8 + 0.406 * (x - 16)), (0.058, y1 - y0, 0.062), BOARD
        )
    bays = np.linspace(y0 + 0.13, y1 - 0.13, count + 1)
    face = Face(m, 25.4, 0, 90)
    for a, b in pairwise(bays):
        c = (a + b) / 2
        face.rect(c, 6.68, b - a, 2.89, 0, 0.075, WHITE)
        face.rect(c, 7.24, b - a - 0.45, 1.8, 0.08, 0.08, GLASS)
        for y in np.linspace(a + 0.2, b - 0.2, 4):
            face.rect(y, 7.2, 0.075, 1.9, 0.175, 0.06, FRAME)
        for z in (7.2, 8.25, 9.04):
            face.rect(c, z, b - a - 0.34, 0.082, 0.17, 0.055, FRAME)
        for x in np.linspace(26.2, 30.3, 10):
            m.box((x, c, h - 0.52), (0.21, b - a, 0.068), STEEL)
    for y in bays:
        f = Face(m, 0, y, 0)
        outline = [(25.3, 6.55), (31.1, h - 0.24), (31.1, h - 0.08), (25.3, h - 0.08)]
        f.shape(outline, -0.125, 0.25, BOARD)
        f.shape(
            [(25.4, 6.86), (30.74, h - 0.19), (25.4, h - 0.19)], -0.143, 0.286, WHITE
        )
        m.beam((25.37, y, 6.57), (31.08, y, h - 0.23), 0.18, WOOD)
    m.box((31.05, (y0 + y1) / 2, h - 0.11), (0.26, y1 - y0, 0.22), WHITE)


def _foyer(m):
    m.group = "Harbour_Lights_foyer"
    # Tilted curtain wall and first-floor deck.
    m.loft(
        [(21, 2, 0), (25.7, 2, 0), (25.7, 20.95, 0), (21, 20.95, 0)],
        [(21, 2, 6.7), (27.15, 2, 6.7), (27.15, 20.95, 6.7), (21, 20.95, 6.7)],
        GLASS,
    )
    for y in np.linspace(2, 20.95, 13):
        m.beam((25.73, y, 0.011), (27.2, y, 6.74), 0.093, STEEL)
    for z in (1.32, 2.59, 3.23, 4.9, 6.64):
        m.box((25.82 + 0.216 * z, 11.48, z), (0.1, 19, 0.082), STEEL)
    for y in (3.80, 7.47, 11.59, 15.38, 19.18, 22.97):
        m.beam((27.5, y, 0.018), (29.05, y, 8.58), 0.19, FRAME)
    m.block(22, 31.8, 1.25, 8, 0, 2.95, GLASS)
    for y in np.linspace(1.25, 8, 6):
        m.box((31.84, y, 1.42), (0.08, 0.065, 2.84), STEEL)
    for x in np.linspace(22, 31.8, 8):
        m.box((x, 1.2, 1.42), (0.07, 0.06, 2.84), STEEL)
    m.block(21.9, 33.35, 0.38, 8.02, 2.92, 3.13, WHITE)
    for a, b in [((23, 0.72), (32, 0.72)), ((32, 0.72), (32, 7.5))]:
        for x, y in np.linspace(a, b, 8):
            m.box((x, y, 3.65), (0.057, 0.057, 1.04), FRAME)
        for z in (3.4, 3.69, 4.15):
            m.beam((*a, z), (*b, z), 0.063, FRAME)


def cinema(m, p, h):
    """Place the hall along the south edge of the mapped footprint."""
    coords = np.asarray(p.exterior.coords)
    a = coords[coords[:, 1].argmin()]
    u = coords[coords[:, 0].argmax()] - a
    u /= np.linalg.norm(u)
    v = np.array([-u[1], u[0]])
    b = Assembly()
    b.group = "Harbour_Lights_auditoria"
    b.block(0.55, 21.1, 0.38, 22.7, 0, 3.05, WHITE)
    b.block(0.15, 19.95, 0.04, 23.05, 2.97, h - 0.23, WOOD)
    for y in (0, 23.07):
        for i, x in enumerate(np.arange(0.19, 20, 0.26)):
            b.box((x, y, 6.26), (0.205, 0.1, 6.52), WOOD if i % 3 else BOARD)
    b.block(0, 25.6, 0, 23.1, h - 0.27, h - 0.07, SLATE)
    for y in (0.08, 23):
        b.box((12.8, y, h - 0.09), (25.8, 0.22, 0.18), STEEL)
    # Raised plant strips and west entrance canopy.
    for x0, x1, y in ((5, 11, 10), (11, 20, 8.7)):
        b.block(x0, x1, y - 0.7, y + 0.75, h - 0.075, 10.24, STEEL)
        b.box(((x0 + x1) / 2, y, 10.28), (x1 - x0 + 0.2, 1.6, 0.1), SLATE)
    f = Face(b, 0, 0, -90)
    f.rect(-10, 0, 6.3, 7.96, -0.55, 0.75, GLASS)
    f.rect(-10, 8.02, 6.6, 0.19, 0, 0.86, WHITE)
    for y in np.linspace(-13.12, -6.88, 6):
        f.rect(y, 0, 0.071, 8, 0.2, 0.075, STEEL)
    for z in (2.4, 3.16, 4.76, 6.26, 7.89):
        f.rect(-10, z, 6.32, 0.09, 0.24, 0.08, STEEL)
    f.rect(-10, 2.87, 7, 0.15, 0, 1.6, WHITE)
    for y in (-3, -5, -15, -17, -19):
        f.rect(y, 0.48, 1.43, 2.14, -0.62, 0.19, FRAME)
        f.rect(y, 0.6, 1.2, 1.92, -0.43, 0.05, SKY)
    _hull(b, 0, 7.6, 2, h)
    _hull(b, 11.46, 23.1, 3, h)
    _foyer(b)
    _sail(b)
    # The north screen falls to grade behind the entrance. The high
    # eastern tip covers the outer end of the three canopy shades.
    b.group = "Harbour_Lights_timber"
    screen = Face(b, 0, 23.18, 180)
    screen.shape(
        [(-31.1, h - 0.08), (-0.12, h - 0.08), (-0.12, 0.12), (-3.15, 0.12)],
        -0.08,
        0.14,
        WOOD,
    )
    for i, x in enumerate(np.arange(0.22, 30.94, 0.13)):
        z = 0.13 + max(0, (x - 3.06) / 27.95) * (h - 0.21)
        screen.rect(
            -x,
            z,
            0.094,
            h - 0.09 - z,
            0.065,
            0.045,
            (BOARD, WOOD, (137, 131, 126), (158, 152, 145))[i % 4],
        )
    screen.rect(-15.61, h - 0.09, 31.12, 0.12, 0.07, 0.13, FRAME)
    b.group = "Harbour_Lights_foyer"
    # Two door leaves framed in aluminium on the angled return.
    doors = Face(b, 23.52, 20.95, 180)
    doors.rect(0, 0, 3.58, 3.02, 0.015, 0.05, FRAME)
    for s in (-1, 1):
        doors.rect(s * 0.81, 0.12, 1.52, 2.43, 0.075, 0.035, GLASS)
        doors.rect(s * 0.18, 1.02, 0.045, 0.63, 0.13, 0.095, STEEL)
        doors.rect(s * 1.64, 0.04, 0.08, 2.68, 0.13, 0.05, STEEL)
    for z in (0.06, 2.54, 2.91):
        doors.rect(0, z, 3.39, 0.075, 0.13, 0.055, STEEL)
    doors.rect(0, 0.05, 0.086, 2.55, 0.13, 0.06, STEEL)
    for x in (21.44, 23.08, 24.72, 26.36):
        doors.rect(23.52 - x, 2.94, 0.08, 3.67, 0.07, 0.085, STEEL)
    for z in (4.36, 5.51, 6.58):
        doors.rect(-0.45, z, 4.86, 0.088, 0.07, 0.09, STEEL)
    for x in (21.62, 25.44):
        b.beam((x, 22.84, 0.01), (x, 22.84, (x - 3.15) * 0.344), 0.158, FRAME)
    matrix = np.array([[*u, 0], [*v, 0], [0, 0, 1]])
    for name, items in b.parts.items():
        for vertices, faces, color in items:
            m.parts[name].append((vertices @ matrix + [*a, BASE], faces, color))
