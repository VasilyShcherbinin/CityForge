"""Southampton Central Police Station. See studies/west/station.md.

Local x follows the office slab to its glazed entrance end, y points
towards the long window wall. All levels are metres ODN.
"""

import math
from itertools import pairwise

import numpy as np
import shapely as sh
from precinct_north import logo, panel, rod
from station_forecourt import ANGLE, ORIGIN
from station_forecourt import build as forecourt

SHELL = (218, 213, 201)
REVEAL = (183, 177, 166)
JOINT = (138, 134, 127)
BRICK = (158, 80, 54)
METAL = (72, 78, 76)
ALLOY = (171, 178, 173)
BRONZE = (104, 61, 48)
FIRE = (145, 67, 44)
GLASS = (70, 105, 119)
ROOF = (95, 95, 92)
PITCH = 3.84
SILL = 10.22


def podium(m):
    # Survey footprint transformed into the slab frame. Separate the lower
    # podium from the taller return, and step back at the street.
    site = sh.Polygon(
        [
            (-19.62, -69.78),
            (-8.36, -73.21),
            (11.16, -74.85),
            (32.55, -70.33),
            (30.95, -12.4),
            (30.96, -11.2),
            (-20.65, -11.2),
        ]
    )
    for shape, top in [
        (site.intersection(sh.box(-22, -62.8, 34, 0)), 7.25),
        (site.intersection(sh.box(-22, -76, 34, -62.8)), 5.35),
        (site.intersection(sh.box(-19.6, -35.9, 32, -11.3)), 11.19),
    ]:
        ring = list(sh.orient_polygons(shape).exterior.coords)
        base = 7.25 if top > 10 else 2.55
        m.poly([(x, y, top) for x, y in ring[:-1]], ROOF, "plain")
        for (a, b), (x, y) in pairwise(ring):
            m.poly(
                [(a, b, base), (x, y, base), (x, y, top), (a, b, top)], BRICK, "brick"
            )
            m.angles.append((math.atan2(y - b, x - a), (x + a) / 2, (y + b) / 2))
            width = math.hypot(x - a, y - b)
            m.box(0, 0, top - 0.05, width, 0.27, 0.12, METAL, "paint")
            if top > 6:
                m.box(0, 0.04, top - 0.02, width, 0.16, 0.24, BRICK, "brick")
                m.box(0, 0.04, top + 0.21, width, 0.21, 0.056, ALLOY, "paint")
            m.angles.pop()
    # Broad changes of height visible on the measured roof, no inferred floor plan.
    for x, y, w, d, h in [
        (-5, -44, 4, 16, 10.7),
        (4, -30, 18, 6, 12.27),
        (0, -24, 10, 5, 12.05),
    ]:
        m.box(
            x,
            y,
            7.25 if y < -40 else 11.19,
            w,
            d,
            h - (7.25 if y < -40 else 11.19),
            JOINT,
            "plain",
        )
        m.box(x, y, h, w + 0.12, d + 0.12, 0.09, ROOF, "plain")
    m.box(-3.55, -2.61, 2.5, 56.9, 17.17, 7.72, BRICK, "brick")
    m.box(-3.55, -2.61, 9.87, 57.1, 17.31, 0.36, METAL, "paint")


def office(m):
    # Use deep cheeks and separate end lintels to leave genuine openings to sky.
    m.box(-3.35, -2.58, 10.2, 53.1, 16.42, 23.21, ROOF, "plain")
    for s in (-1, 1):
        m.box(-2.54, -2.58 + s * 8.32, 10.2, 60.0, 0.8, 26.7, REVEAL, "plain")
        m.box(-2.54, -2.58 + s * 8.32, 36.9, 60.05, 0.86, 0.06, ALLOY, "paint")
    for x, w in [(-31.24, 2.6), (25.58, 3.76)]:
        m.box(x, -2.58, 36.12, w, 15.86, 0.78, SHELL, "plain")
    for x, y, w, d in [(-13, 0.36, 16, 9.37), (-25, -7.88, 8, 5.17)]:
        m.box(x, y, 33.41, w, d, 3.41, REVEAL, "plain")
        m.box(x, y, 36.82, w + 0.11, d + 0.11, 0.1, ALLOY, "paint")
    for angle, y in [(math.pi, 6.14), (0, -11.3)]:
        m.angles.append((angle, -2.54, y))
        cladding(m, angle != 0)
        m.angles.pop()
    for angle, x in [(math.pi / 2, 23.2), (-math.pi / 2, -29.9)]:
        m.angles.append((angle, x, -2.58))
        screen(m, angle > 0)
        m.angles.pop()


# Read left-to-right from Geograph 2293418. B = bronze, G = glass.
# Top three courses are visible. Repeat their cadence below the tree line.
BAYS = [
    "BGG BGG G BGG G BG BGG G BGG BG BGG G BGG",
    "GGB G GGB BG BGG BGG G BG GGB G GGB BGG BG",
    "BGG BG BGG BGG G GGB BG GGB BG BGG G BGG BG",
]


def ribbon(m, j):
    groups = BAYS[(5 - j) % 3].split()
    # Anchor the first and last jambs to the oblique photograph.
    z = 10.27 + j * 3.815
    pier = 0.60
    module = (47.57 - (len(groups) - 1) * pier) / sum(map(len, groups))
    x = -23.28
    for group in groups:
        w = len(group) * module
        panel(m, x + w / 2, 0.039, z, w, 3.235, (36, 41, 43))
        for edge in (x, x + w):
            m.box(edge, -0.098, z - 0.04, 0.074, 0.18, 3.31, SHELL, "plain")
        m.box(x + w / 2, -0.097, z + 3.234, w, 0.19, 0.06, REVEAL, "plain")
        m.box(x + w / 2, -0.12, z - 0.035, w, 0.237, 0.068, ALLOY, "paint")
        for k, kind in enumerate(group):
            u = x + (k + 0.5) * module
            if kind == "B":
                panel(m, u, 0.074, z + 0.048, module - 0.056, 3.135, BRONZE, "paint")
                for offset in (-0.32, 0, 0.32):
                    panel(m, u + offset, 0.077, z + 0.048, 0.019, 3.135, (69, 42, 34))
            else:
                panel(m, u, 0.066, z + 0.065, module - 0.082, 3.105, GLASS, "glass")
        x += w + pier


def cladding(m, street):
    # Narrow joints between off-white large-format rainscreen panels.
    for j in range(28):
        z = 10.2 + j * 0.9535
        panel(m, 0, 0.013, z, 60.0, 0.936, SHELL)
        for x in np.arange(-28, 30, 2):
            panel(m, x, 0.016, z, 0.017, 0.95, REVEAL)
    if street:
        # Drip edge and narrow recessed lights under the overhang.
        for k in range(10):
            panel(m, -22.0 + 4.96 * k, -0.116, 8.15, 1.53, 0.37, GLASS, "glass")
        for k in range(30):
            panel(m, -27.4 + 1.8 * k, -0.116, 9.68, 1.73, 0.34, GLASS, "glass")
        m.box(-1, -0.01, 10.13, 56.9, 0.24, 0.104, ALLOY, "paint")
    for j in range(6):
        z = SILL + j * PITCH
        if street:
            ribbon(m, j)
        else:
            for start, end, height, offset in [
                (-28, -1, 1.47, 1.02),
                (-27, 0, 0.31, 2.9),
                (21, 25, 0.34, 1.74),
            ]:
                n = round((end - start) / 1.5)
                w = (end - start) / n
                panel(
                    m, (start + end) / 2, 0.04, z + offset, end - start, height, METAL
                )
                for k in range(n):
                    panel(
                        m,
                        start + (k + 0.5) * w,
                        0.06,
                        z + offset + 0.035,
                        w - 0.07,
                        height - 0.07,
                        GLASS,
                        "glass",
                    )
        if not street:
            m.box(-14.5, -0.09, z + 1, 27, 0.16, 0.065, ALLOY, "paint")


def screen(m, entrance):
    depth = 4.26 if entrance else 2.64
    for s in (-1, 1):
        m.angles.append((s * math.pi / 2, -s * 7.92, 0))
        for h in np.arange(10.2, 36, 0.95):
            panel(m, -s * depth / 2, 0.013, h, depth, 0.936, (206, 194, 172))
        m.angles.pop()
        panel(m, s * 8.32, depth + 0.01, 10.2, 0.8, 26.7, SHELL)
    # Continuous curtain wall. Five double-width bays, the fins offset
    # by half a bay on alternate storeys and carried on projecting arms.
    for j in range(6):
        z = SILL + j * PITCH
        for i in range(10):
            u = (i - 4.5) * 1.58
            panel(m, u, 0.055, z, 1.57, PITCH, (44, 99, 104), "jade")
            panel(m, u, 0.062, z + 0.31, 1.564, 0.078, (116, 131, 129), "paint")
            m.box(u - 0.79, -0.08, z, 0.06, 0.094, PITCH, METAL, "paint")
        m.box(0, -0.1, z, 15.81, 0.17, 0.12, METAL, "paint")
        if j == 1:
            panel(m, 0, 0.064, z + 0.15, 15.79, 1.79, (36, 56, 50), "plain")
            panel(m, 0, 0.069, z + 1.89, 15.79, 0.09, METAL, "paint")
            for x in [-5.5, -2.2, 1.1, 4.4, 6.2]:
                m.box(x, -0.104, z + 0.29, 0.52, 0.06, 0.56, (164, 50, 33), "paint")
            for k in range(11):
                m.box((k - 5) * 1.58, -0.144, z, 0.053, 0.12, 2.1, METAL, "paint")
            panel(m, 0, 0.216, z + 0.2, 15.78, 1.74, GLASS, "pane")
        m.box(0, -0.105, z + 0.44, 15.8, 0.065, 0.05, ALLOY, "paint")
        for k in range(1 + j % 2, 10, 2):
            x = (k - 5) * 1.58
            if entrance and j == 0 and x > -0.8:
                continue
            m.box(x, -0.49, z + 0.16, 0.078, 0.76, 3.49, FIRE, "paint")
            m.box(x - 0.048, -0.94, z + 0.13, 0.097, 0.10, 3.58, BRONZE, "paint")
            m.box(x + 0.042, -0.956, z + 0.08, 0.043, 0.111, 3.74, ALLOY, "paint")
            m.box(x - 0.624, -0.947, z + 0.12, 0.035, 0.048, 3.57, METAL, "paint")
            for h in [0.14, 3.65]:
                m.box(x, -0.56, z + h, 0.062, 1.06, 0.078, ALLOY, "paint")
                m.box(x - 0.32, -0.96, z + h, 0.70, 0.058, 0.044, METAL, "paint")
            for h in np.arange(0.29, 3.6, 0.165):
                panel(m, x - 0.35, 0.937, z + h, 0.55, 0.046, (84, 102, 109), "paint")
    for side in (-1, 1):
        for h in np.arange(11.14, 36.65, 0.95):
            panel(m, side * 8.32, depth + 0.016, h, 0.8, 0.012, REVEAL)
    # Silver roof flashing and narrow glazing cap.
    m.box(0, -0.095, 32.97, 15.83, 0.15, 0.08, REVEAL, "paint")
    m.box(0, -0.06, 33.26, 15.8, 0.15, 0.16, ALLOY, "paint")


def approach(m):
    # Face down the steps, with the centre of the east frame at u=0.
    m.angles.append((math.pi / 2, 27.46, -2.58))
    m.box(0, 0.92, 2.8, 17.33, 4.4, 4.35, BRICK, "brick")
    m.box(0, -2.305, 2.95, 17.22, 4.93, 4.02, BRICK, "brick")
    m.box(0, -2.305, 6.97, 17.25, 4.93, 0.08, SHELL, "stone")
    for x, w in [(-4.39, 8.55), (8.08, 1.18)]:
        m.box(x, 1.46, 7.05, w, 3.15, 3.15, BRICK, "brick")
        m.box(x, 1.46, 10.16, w + 0.08, 3.21, 0.1, METAL, "paint")
    # Two nested surrounds, recessed shopfront, and dark door reveals.
    m.box(3.86, 2.72, 7.05, 8.31, 0.72, 6.29, (46, 74, 67), "paint")
    for i in range(6):
        m.box(0.72 + i * 1.21, 1.94, 7.05, 0.11, 0.16, 6.31, (96, 115, 107), "paint")
    m.box(3.86, 1.71, 11.02, 8.02, 1.36, 0.24, ALLOY, "paint")
    for x in (0.8, 2.5, 4.2, 5.9):
        m.box(x, 1.63, 10.6, 0.29, 0.29, 0.09, SHELL, "paint")
        rod(m, (x, 1.63, 10.69), (x, 1.63, 11.05), 0.015)

    for i in range(8):
        for j in range(3):
            panel(
                m,
                0.48 + i * 0.968,
                -0.99,
                7.09 + 2.04 * j,
                0.94,
                2.0,
                GLASS,
                "pane",
            )
    for x in (-0.19, 7.92):
        m.box(x, 0.29, 7.05, 0.45, 2.42, 6.22, SHELL, "plain")
    m.box(3.865, 0.29, 13.27, 8.56, 2.42, 0.42, SHELL, "plain")
    for x in (2.73, 6.43):
        m.box(x, 0.12, 7.05, 0.25, 2.04, 2.38, SHELL, "plain")
    m.box(4.58, 0.12, 9.43, 3.95, 2.04, 0.29, SHELL, "plain")
    for i in range(4):
        panel(m, 3.335 + i * 0.83, 0.19, 7.09, 0.78, 2.29, GLASS, "glass")
    for k in range(5):
        m.box(2.92 + 0.83 * k, -0.23, 7.06, 0.058, 0.09, 2.4, ALLOY, "paint")
    for k in range(16):
        panel(m, 3.04 + k * 0.204, 0.255, 8.31, 0.069, 0.072, SHELL, "paint")
    for x in (1.18, 7.23):
        m.box(x, 0.87, 7.08, 0.13, 0.16, 5.87, METAL, "paint")
    for x in [4.49, 4.67]:
        rod(m, (x, -0.26, 7.95), (x, -0.26, 8.63), 0.024)
    for i in range(9):
        m.box(-0.004 + i * 0.968, 0.966, 7.05, 0.064, 0.108, 6.18, METAL, "paint")
    for z in (9.12, 11.17, 12.91):
        m.box(3.86, 0.966, z, 7.86, 0.113, 0.089, METAL, "paint")
    m.angles.pop()
    m.angles.append((math.pi / 2, 30.98, -2.58))
    # 18 risers with an intermediate landing. Lowest courses bed into
    # the rising pavement on the right.
    treads = []
    for i in range(18):
        d = 1.25 + i * 0.296 + (0.536 if i >= 9 else 0)
        run = 0.832 if i == 8 else 0.296
        top = 7.05 - (i + 1) * 0.153
        right = min(10.21, 4.83 + 0.318 * i)
        center, width = (right - 8.35) / 2, right + 8.35
        m.box(center, -d - run / 2, 3.35, width, run, top - 3.35, SHELL, "stone")
        m.box(
            center,
            -d - run + 0.026,
            top - 0.017,
            width - 0.012,
            0.061,
            0.019,
            REVEAL,
            "plain",
        )
        treads.append((d, top))
    for i, width in enumerate((12.4, 6.1)):
        m.box(
            -8.31 + width / 2,
            -7.262 - i * 0.296,
            3.35,
            width,
            0.296,
            0.793 - i * 0.153,
            SHELL,
            "stone",
        )
    for x in [-8.09, -4.13, -0.17, 3.58]:
        for i, j in [(0, 8), (9, 17)]:

            def hand(k, x=x):
                d, z = treads[k]
                return (x, -d - 0.14, z + 0.97)

            for k in range(i, j + 1, 2):
                u, v, h = hand(k)
                rod(m, (u, v, h - 1.06), (u, v, h), 0.026)
            rod(m, hand(i), hand(j), 0.033)
        rod(m, hand(8), hand(9), 0.033)
    for side in (-1, 1):
        for row in (0, 1):
            for i in range(13):
                m.box(
                    side * 3.09 + (i - 6) * 0.15,
                    -4.17 - row * 0.17,
                    5.674,
                    0.06,
                    0.068,
                    0.013,
                    (134, 128, 118),
                    "plain",
                )
    for x in (-1.91, 3.95):
        m.box(x, -6.92, 4.29, 0.165, 0.146, 3.42, ALLOY, "paint")
        panel(m, x, 7.004, 4.52, 0.062, 2.98, (78, 86, 88), "paint")
    m.box(-8.83, -2.55, 2.98, 1.04, 12.38, 6.47, BRICK, "brick")
    m.box(-7.46, -8.65, 3.58, 4.58, 0.33, 5.87, BRICK, "brick")
    m.box(-7.46, -8.65, 9.45, 4.64, 0.46, 0.095, METAL, "paint")
    m.box(-6.99, -8.86, 7.99, 3.47, 0.13, 1.02, (21, 31, 64), "paint")
    for text, z, w, h in [
        ("SOUTHAMPTON CENTRAL", 8.69, 2.86, 0.27),
        ("POLICE STATION", 8.30, 2.82, 0.45),
    ]:
        logo(m, text, -6.71, 8.94, z, w, h, (245, 245, 239), None)
    for i in range(8):
        a = i * math.pi / 8
        rod(
            m,
            (-8.36 - 0.197 * math.cos(a), -8.95, 8.51 - 0.25 * math.sin(a)),
            (-8.36 + 0.197 * math.cos(a), -8.95, 8.51 + 0.25 * math.sin(a)),
            0.019,
        )
    m.angles.pop()


def build(m):
    m.angles.append((math.radians(ANGLE), *ORIGIN))
    podium(m)
    office(m)
    approach(m)
    forecourt(m)
    m.angles.pop()
