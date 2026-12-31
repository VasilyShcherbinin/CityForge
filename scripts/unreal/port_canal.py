"""Canal Walk street studies, ENU in metres above Ordnance Datum.

Rebuild 74 to its traced footprint and EA roof height. Keep the Elias shell, with
its deeper service rooms, and add the south and east return seen in 2013.
"""

from itertools import pairwise

import numpy as np
import shapely as sh
from precinct_north import frame, logo, panel
from shapely.ops import triangulate

BOND = "way/374165243"
ELIAS = "way/184266761"
KEYS = {BOND, ELIAS}
REPLACE = {BOND}

# Rounded v2 way 374165243, starting at the northwest corner, CCW.
OUTLINE = [
    (-787.74, 645.43),
    (-787.38, 635.55),
    (-785.08, 635.64),
    (-784.45, 618.19),
    (-775.99, 618.49),
    (-776.09, 621.44),
    (-774.98, 621.83),
    (-774.92, 625.26),
    (-776.26, 625.28),
    (-776.17, 631.25),
    (-775.14, 631.24),
    (-775, 640.44),
    (-776.51, 642.91),
    (-779.07, 642.82),
    (-779.17, 645.75),
    (-787.74, 645.43),
]

BUFF = (186, 147, 95)
PURPLE = (79, 69, 66)
SILVER = (153, 161, 162)
INK = (44, 48, 55)
GLASS = (69, 89, 104)
WOOD = (83, 44, 37)
RED = (183, 48, 35)
IVORY = (232, 228, 211)
PAPER = (232, 213, 175)
BLACK = (34, 32, 32)


def trim(m, x, d, z, w, h, c=INK, dep=0.08, role="paint"):
    m.box(x, -d + dep * 0.5, z, w, dep, h, c, role)


def opening(m, x, z, w, h, num=2, d=0.11, col=INK):
    trim(m, x, d, z - 0.055, w + 0.115, h + 0.11, col, 0.13)
    panel(m, x, d + 0.013, z, w, h, GLASS, "glass")
    for j in range(1, num):
        panel(m, x - w * 0.5 + j * w / num, d + 0.026, z, 0.06, h, col)
    if h > 1.25:
        panel(m, x, d + 0.022, z + h * 0.42, w, 0.056, col)
    trim(m, x, d + 0.065, z - 0.12, w + 0.18, 0.082, col, 0.135)


def deck(m, x, z, w):
    # Perforated dark-coated screens read as fine slots across each balcony.
    trim(m, x, 0.96, z, w, 0.115, INK, 1.0)
    trim(m, x, 0.92, z + 0.13, w, 0.91, (108, 117, 122), 0.043)
    for s in (-1, 1):
        trim(m, x + s * (w * 0.5 - 0.04), 0.92, z + 0.1, 0.059, 0.98, SILVER, 0.91)
    for j in np.linspace(-0.45, 0.45, 9):
        panel(m, x + j * w, 0.926, z + 0.15, 0.028, 0.84, (83, 92, 99))
    trim(m, x, 0.967, z + 1.04, w, 0.053, SILVER)


def bond(m):
    base = 5.51
    top = base + 14.49
    footprint = sh.Polygon(OUTLINE)
    for tri in triangulate(footprint):
        if footprint.covers(tri):
            m.poly(
                [
                    (x, y, top)
                    for x, y in sh.geometry.polygon.orient(tri).exterior.coords[:-1]
                ],
                INK,
                "plain",
            )
    for i, (a, b) in enumerate(pairwise(OUTLINE)):
        w = frame(m, a, b)
        # Logically continuous plinth and flat dark metal cap return at all piers.
        panel(m, 0, 0, base - 0.49, w, 3.14, PURPLE, "brick")
        panel(
            m,
            0,
            0,
            base + 2.65,
            w,
            11.84,
            BUFF if i not in (1, 8, 13) else PURPLE,
            "brick",
        )
        trim(m, 0, 0.31, top - 0.21, w + 0.04, 0.24, INK, 0.38)
        if i == 11:
            # Entrance directly under the rounded dark window stack. Build the
            # curved face as a series of narrow glazed chords with shared ends.
            trim(m, 0, 0.039, base, w, 2.66, PURPLE, 0.1, "brick")
            opening(m, 0, base + 0.13, 1.96, 2.29, 3)
            trim(m, 0, 0.33, base + 2.54, 2.53, 0.11, SILVER, 0.35)
            panel(m, 1.22, 0.078, base + 1.48, 0.33, 0.24, IVORY)
            panel(m, -1.25, 0.081, base + 2.02, 0.19, 0.19, PAPER)
            nodes = [
                (u * w, -0.09 - 0.35 * (1 - 4 * u * u))
                for u in np.linspace(-0.5, 0.5, 7)
            ]
            for j, (left, right) in enumerate(pairwise(nodes)):
                span = frame(m, left, right)
                panel(m, 0, 0, base + 2.7, span, 11.78, INK)
                for k in range(4):
                    z = base + 2.99 + k * 2.90
                    panel(
                        m,
                        0,
                        0.009,
                        z,
                        span - 0.068,
                        2.01,
                        (75 + j * 3, 89 + j * 3, 101 + j * 3),
                        "glass",
                    )
                    panel(m, 0, 0.016, z + 0.87, span, 0.06, INK)
                m.angles.pop()
            for end in (-w * 0.5, w * 0.5):
                trim(m, end, 0.105, base + 2.66, 0.085, 11.7, INK, 0.12)
        elif w > 2.85:
            columns = max(1, round(w / 2.77))
            pitch = w / columns
            for j in range(columns):
                x = (j + 0.5) * pitch - w * 0.5
                balcony = (i, j) in ((14, 1), (10, 0), (8, 0), (2, 3), (0, 0), (6, 0))
                narrow = (i, j) in ((14, 0), (10, 1), (2, 1), (2, 4))
                if narrow:
                    trim(
                        m,
                        x,
                        0.032,
                        base + 2.65,
                        pitch - 0.19,
                        11.6,
                        PURPLE,
                        0.063,
                        "brick",
                    )
                opening(m, x, base + 1.02, min(1.21, pitch * 0.54), 1.07, 2, 0.072)
                for k in range(4):
                    z = base + 2.66 + k * 2.90
                    if balcony:
                        opening(m, x, z + 0.15, pitch * 0.72, 2.16)
                        deck(m, x, z, pitch - 0.07)
                    elif narrow:
                        opening(m, x, z + 0.63, 0.89, 1.44, 1)
                    else:
                        opening(m, x, z + 0.38, min(pitch * 0.58, 1.79), 1.86)
                if balcony:
                    for sign in (-1, 1):
                        trim(
                            m,
                            x + sign * (pitch / 2 - 0.09),
                            0.947,
                            base + 2.66,
                            0.061,
                            11.61,
                            SILVER,
                            0.066,
                        )
            if w > 8:
                trim(m, w / 2 - 0.27, 0.11, base, 0.08, 14.32, INK, 0.12)
        elif i == 12:
            for k in range(4):
                opening(m, 0, base + 3.02 + 2.9 * k, 1.49, 1.81)
        m.angles.pop()


def elias(m):
    # OSM southeast bevel places the photographed chamfered entrance. Core EA
    # samples show a ~6 m street bar, with ~3.5 m service roofs behind it.
    a = (-787.66, 654.73)
    b = (-778.45, 654.45)
    c = (-776.73, 655.8)
    d = (-777.26, 664.16)
    base = 5.29
    e = (-779.68, 664.02)
    f = (-779.48, 660.36)
    g = (-787.15, 660.55)
    upper = [a, b, c, d, e, f, g, a]
    for tri in triangulate(sh.Polygon(upper)):
        if sh.Polygon(upper).covers(tri):
            m.poly(
                [
                    (x, y, base + 6.14)
                    for x, y in sh.geometry.polygon.orient(tri).exterior.coords[:-1]
                ],
                INK,
                "plain",
            )
    for i, (u, v) in enumerate(pairwise(upper)):
        w = frame(m, u, v)
        trim(m, 0, 0.016, base + 3.60, w, 2.54, (132, 65, 47), 0.13, "brick")
        trim(m, 0, 0.28, base + 6.03, w, 0.136, WOOD, 0.32)
        if i > 2:
            m.angles.pop()
            continue
        trim(m, 0, 0.14, base - 0.35, w, 3.98, IVORY, 0.22)
        trim(m, 0, 0.18, base - 0.18, w, 0.34, WOOD, 0.10)
        trim(m, 0, 0.248, base + 2.83, w, 0.145, WOOD, 0.22)
        trim(m, 0, 0.31, base + 3.03, w - 0.07, 0.87, IVORY, 0.24)
        trim(m, 0, 0.34, base + 3.067, w - 0.14, 0.796, RED, 0.063)
        if i == 1:
            # White mosaic reveal around dark wood half-glazed corner door.
            trim(m, 0, 0.19, base, 0.98, 2.48, WOOD, 0.18)
            for z, h in ((0.31, 0.54), (0.91, 1.10), (2.08, 0.29)):
                panel(m, 0, 0.211, base + z, 0.84, h, GLASS, "glass")
            for j in range(9):
                width = 0.054 * (0.86 if j % 2 == 0 else 1.05)
                x = (j - 4) * 0.085
                pts = [
                    (x - width, -0.226, base + 2.0),
                    (x + width, -0.226, base + 2.0),
                    (x * 0.21 + width * 0.35, -0.226, base + 1.25),
                    (x * 0.21 - width * 0.35, -0.226, base + 1.25),
                ]
                m.poly(pts[::-1], IVORY if j % 2 else PAPER, "plain")
            trim(m, 0.39, 0.269, base + 0.83, 0.033, 0.33, PAPER)
            for j, text in enumerate(
                ("ELIAS RESTAURANT", "GREEK AND ENGLISH", "SPECIALITIES")
            ):
                logo(
                    m,
                    text,
                    0,
                    0.361,
                    base + 3.699 - j * 0.217,
                    w - 0.13,
                    0.196,
                    BLACK,
                    None,
                )
            for s in (-1, 1):
                trim(m, s * 0.83, 0.218, base + 2.12, 0.20, 0.109, BLACK)
            opening(m, 0, base + 4.22, 1.07, 1.47, 2, 0.075, WOOD)
        else:
            logo(
                m,
                "ELIAS RESTAURANT",
                0,
                0.365,
                base + 3.44,
                w - 0.43,
                0.64,
                BLACK,
                None,
            )
            for j in (-1, 0, 1):
                x = j * w / 3
                opening(m, x, base + 4.23, 1.16, 1.41, 2, 0.08, WOOD)
                # Lower shop lights under a stained timber lintel.
                trim(m, x, 0.205, base + 0.7, w * 0.282, 1.82, WOOD, 0.12)
                panel(m, x, 0.215, base + 0.79, w * 0.265, 1.61, (59, 55, 50), "glass")
                panel(m, x, 0.225, base + 1.90, w * 0.264, 0.045, WOOD)
                panel(m, x, 0.228, base + 0.79, 0.052, 1.60, WOOD)
                for side in (-1, 1):
                    panel(
                        m,
                        x + side * w * 0.063,
                        0.23,
                        base + 1.96,
                        0.114,
                        0.14,
                        (241, 177, 84),
                    )
                if (i == 0 and j == 1) or (i == 2 and j == -1):
                    for q in range(2):
                        px = x + 0.31 + q * 0.416
                        panel(m, px, 0.24, base + 0.932, 0.37, 0.714, IVORY)
                        for k in range(6):
                            panel(
                                m, px, 0.25, base + 1.54 - k * 0.089, 0.29, 0.019, WOOD
                            )
                trim(m, x, 0.236, base + 0.639, w * 0.293, 0.079, WOOD, 0.14)
        m.angles.pop()


def build(m, key):
    {BOND: bond, ELIAS: elias}[key](m)
