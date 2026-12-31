"""Southampton Central Police Station. See studies/west/station.md.

Local x follows the office slab to its glazed entrance end, y points
towards the long window wall. All levels are metres ODN.
"""

import math
from itertools import pairwise

import numpy as np
import shapely as sh
from precinct_north import logo, panel, rod
from precinct_walk import paving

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


def cladding(m, street):
    # Narrow joints between off-white large-format rainscreen panels.
    for j in range(28):
        z = 10.2 + j * 0.9535
        panel(m, 0, 0.013, z, 60.0, 0.936, SHELL)
        for x in np.arange(-28, 30, 2):
            panel(m, x, 0.016, z, 0.017, 0.95, REVEAL)
    if street:
        # Drip edge and narrow recessed lights under the overhang.
        for k in range(30):
            panel(m, -27.4 + 1.8 * k, -0.116, 9.18, 1.73, 0.67, GLASS, "glass")
        m.box(-1, -0.01, 10.13, 56.9, 0.24, 0.104, ALLOY, "paint")
    for j in range(6):
        z = SILL + j * PITCH
        if street:
            # Groups of tall dark panes with offset bronze end panels.
            groups = [3, 3, 1, 3, 1, 1, 3, 1, 3, 3, 1, 3, 1, 3]
            shift = j % 3
            groups = groups[shift:] + groups[:shift]
            pitch = 49.2 / sum(groups)
            x = -24.24
            for i, n in enumerate(groups):
                w = n * pitch - 0.53
                u = x + 0.265
                panel(m, u + w / 2, 0.04, z + 0.09, w, 3.35, (45, 45, 44))
                for v in (u, u + w):
                    m.box(v, -0.085, z + 0.08, 0.082, 0.177, 3.38, SHELL, "plain")
                gap = 0.09
                if n == 3:
                    left = (i + j) % 3 != 0
                    panel(
                        m,
                        u + (0.63 if left else w - 0.63),
                        0.06,
                        z + 0.16,
                        1.19,
                        3.21,
                        BRONZE,
                        "paint",
                    )
                    if left:
                        u += 1.23
                    w -= 1.23
                for k in range(1 if n == 1 else 2):
                    width = w if n == 1 else w / 2
                    panel(
                        m,
                        u + (k + 0.5) * width,
                        0.064,
                        z + 0.18,
                        width - gap,
                        3.15,
                        GLASS,
                        "glass",
                    )
                x += pitch * n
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
        for x, w in [(0.36, 49.32)] if street else [(-14.5, 27)]:
            m.box(
                x, -0.09, z + 0.1 if street else z + 1, w, 0.16, 0.065, ALLOY, "paint"
            )


def screen(m, entrance):
    depth = 4.26 if entrance else 2.64
    for s in (-1, 1):
        panel(m, s * 8.32, depth + 0.01, 10.2, 0.8, 26.7, SHELL)
    # Continuous curtain wall. Five double-width bays, the fins offset
    # by half a bay on alternate storeys and carried on projecting arms.
    for j in range(6):
        z = SILL + j * PITCH
        for i in range(10):
            u = (i - 4.5) * 1.58
            panel(m, u, 0.055, z, 1.57, PITCH, (44, 99, 104), "jade")
            m.box(u - 0.79, -0.08, z, 0.06, 0.094, PITCH, METAL, "paint")
        m.box(0, -0.1, z, 15.81, 0.17, 0.12, METAL, "paint")
        if j == 1:
            panel(m, 0, 0.064, z + 0.18, 15.79, 1.24, (42, 68, 71), "plain")
            for x in [-5.5, -2.2, 1.1, 4.4, 6.2]:
                m.box(x, -0.104, z + 0.25, 0.54, 0.06, 0.62, (136, 57, 43), "paint")
        m.box(0, -0.105, z + 0.44, 15.8, 0.065, 0.05, ALLOY, "paint")
        for k in range(1 + j % 2, 10, 2):
            x = (k - 5) * 1.58
            if entrance and j == 0 and x > -0.8:
                continue
            m.box(x, -0.73, z + 0.16, 0.105, 1.28, 3.49, FIRE, "paint")
            m.box(x - 0.067, -1.47, z + 0.13, 0.165, 0.13, 3.58, BRONZE, "paint")
            for h in [0.14, 3.65]:
                m.box(x, -0.87, z + h, 0.082, 1.6, 0.078, ALLOY, "paint")
                m.box(x - 0.32, -1.46, z + h, 0.7, 0.075, 0.065, METAL, "paint")
            for h in np.arange(0.29, 3.6, 0.165):
                panel(m, x - 0.35, 1.448, z + h, 0.55, 0.048, (84, 102, 109), "paint")
    m.box(0, -0.06, 33.26, 15.8, 0.15, 0.16, ALLOY, "paint")


def approach(m):
    # Face down the steps, with the centre of the east frame at u=0.
    m.angles.append((math.pi / 2, 27.46, -2.58))
    m.box(0, 0.92, 2.8, 17.33, 4.4, 4.35, BRICK, "brick")
    m.box(0, -2.305, 2.95, 17.22, 4.93, 4.02, BRICK, "brick")
    m.box(0, -2.305, 6.97, 17.25, 4.93, 0.08, SHELL, "stone")
    for x, w in [(-4.89, 7.55), (8.08, 1.18)]:
        m.box(x, 1.46, 7.05, w, 3.15, 3.15, BRICK, "brick")
        m.box(x, 1.46, 10.16, w + 0.08, 3.21, 0.1, METAL, "paint")
    # Two nested surrounds, recessed shopfront, and dark door reveals.
    m.box(3.33, 2.72, 7.05, 9.21, 0.72, 7.51, (46, 74, 67), "paint")
    for i in range(6):
        m.box(0.05 + i * 1.31, 1.94, 7.05, 0.11, 0.16, 7.36, (96, 115, 107), "paint")
    m.box(3.33, 1.71, 11.42, 8.87, 1.36, 0.24, ALLOY, "paint")
    for x in (0.8, 2.5, 4.2, 5.9):
        m.box(x, 1.63, 10.96, 0.29, 0.29, 0.09, SHELL, "paint")
        rod(m, (x, 1.63, 11.04), (x, 1.63, 11.45), 0.015)

    for i in range(8):
        for j in range(3):
            panel(
                m,
                -0.57 + i * 1.106,
                -0.99,
                7.09 + 2.39 * j,
                1.06,
                2.33,
                GLASS,
                "pane",
            )
    for x in (-1.06, 7.72):
        m.box(x, 0.29, 7.05, 0.49, 2.42, 7.39, SHELL, "plain")
    m.box(3.33, 0.29, 14.44, 9.27, 2.42, 0.47, SHELL, "plain")
    for x in (1.48, 5.18):
        m.box(x, 0.12, 7.05, 0.25, 2.04, 2.76, SHELL, "plain")
    m.box(3.33, 0.12, 9.81, 3.95, 2.04, 0.29, SHELL, "plain")
    for i in range(4):
        panel(m, 2.085 + i * 0.83, 0.19, 7.09, 0.78, 2.64, GLASS, "glass")
    for x in [3.24, 3.42]:
        rod(m, (x, -0.26, 7.95), (x, -0.26, 8.63), 0.024)
    for i in range(9):
        m.box(-1.12 + i * 1.106, 0.966, 7.05, 0.064, 0.108, 7.31, METAL, "paint")
    for z in (9.46, 11.86, 13.91):
        m.box(3.3, 0.966, z, 8.82, 0.113, 0.089, METAL, "paint")
    m.angles.pop()
    m.angles.append((math.pi / 2, 30.98, -2.58))
    # 18 risers with an intermediate landing. Lowest courses bed into
    # the rising pavement on the right.
    treads = []
    for i in range(18):
        d = 1.25 + i * 0.296 + (0.536 if i >= 9 else 0)
        run = 0.832 if i == 8 else 0.296
        top = 7.05 - (i + 1) * 0.153
        m.box(-0.58, -d - run / 2, 3.35, 15.55, run, top - 3.35, SHELL, "stone")
        m.box(
            -0.58, -d - run + 0.026, top - 0.017, 15.54, 0.061, 0.019, REVEAL, "plain"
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
    for x in [-8.09, -4.13, -0.17, 3.79, 7.02]:
        for i, j in [(0, 8), (9, 17)]:

            def hand(k, x=x):
                d, z = treads[k]
                return (x, -d - 0.14, z + 0.97)

            for k in range(i, j + 1, 2):
                u, v, h = hand(k)
                rod(m, (u, v, h - 1.06), (u, v, h), 0.026)
            rod(m, hand(i), hand(j), 0.033)
        rod(m, hand(8), hand(9), 0.033)
    m.box(-8.83, -2.55, 2.98, 1.04, 12.38, 6.82, BRICK, "brick")
    m.box(-7.83, -8.65, 3.58, 3.04, 0.33, 6.22, BRICK, "brick")
    m.box(-7.83, -8.65, 9.8, 3.13, 0.46, 0.095, METAL, "paint")
    m.box(-7.83, -8.86, 8.34, 2.98, 0.13, 1.02, (32, 46, 90), "paint")
    for text, z, w, h in [
        ("SOUTHAMPTON CENTRAL", 9.04, 2.43, 0.27),
        ("POLICE STATION", 8.65, 2.47, 0.45),
    ]:
        logo(m, text, -7.61, 8.94, z, w, h, (245, 245, 239), None)
    for i in range(8):
        a = i * math.pi / 8
        rod(
            m,
            (-9.02 - 0.197 * math.cos(a), -8.95, 8.86 - 0.25 * math.sin(a)),
            (-9.02 + 0.197 * math.cos(a), -8.95, 8.86 + 0.25 * math.sin(a)),
            0.019,
        )
    # The low brick wall runs to the right of the stair.
    m.box(7.92, -1.76, 3.35, 1.39, 10.75, 3.74, BRICK, "brick")
    m.box(7.92, -1.76, 7.09, 1.43, 10.78, 0.085, ALLOY, "paint")
    for d in np.linspace(-3.55, 7.1, 9):
        rod(m, (7.86, -d, 7.13), (7.86, -d, 8.04), 0.025)
    rod(m, (7.86, 3.55, 8.04), (7.86, -7.1, 8.04), 0.039)
    # Stainless posts on the paved apron, set back from the traffic grid.
    a, x0, y0 = m.angles[1]
    for u in (-5.85, -3.88, -1.91, 0.06, 2.03, 4, 5.97):
        x, y = 39.26 - 0.13 * u, u - 2.58
        z = paving(
            x0 + x * math.cos(a) - y * math.sin(a),
            y0 + x * math.sin(a) + y * math.cos(a),
        )
        v = 30.98 - x
        rod(m, (u, v, z - 0.17), (u, v, z + 0.92), 0.064, ALLOY, 10)
        rod(m, (u, v, z + 0.77), (u, v, z + 0.829), 0.067, METAL, 10)
    m.angles.pop()


def build(m):
    m.angles.append((math.radians(-32.68), -1821.76, 1212.91))
    podium(m)
    office(m)
    approach(m)
    m.angles.pop()
