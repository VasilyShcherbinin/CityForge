"""Emily Davies halls connector, Ogle Road gable and Castle Way restaurant."""

import math
from itertools import pairwise

import numpy as np


def thai(m, r, letters):
    """The former Taste of Thailand at 11 Castle Way, as photographed in 2011."""
    if r["id"] != "way/184065025":
        raise ValueError("11 Castle Way only")
    a, b, c, d = np.asarray(r["outline"][0][:-1])
    z = r["ground"]
    width = math.dist(a, b)
    cream = (199, 193, 174)
    trim = (228, 223, 209)
    red = (151, 79, 51)
    for p, q in ((d, a), (b, c)):
        m.angles.append((math.atan2(*(q - p)[::-1]), *((p + q) / 2)))
        m.box(0, -0.089, z - 0.28, math.dist(p, q), 0.16, 6.28, cream, "plain")
        m.angles.pop()
    m.angles.append((math.atan2(*(b - a)[::-1]), *((a + b) / 2)))

    def bar(x, bottom, w, h, col=trim, depth=0.282, thick=0.047, role="paint"):
        m.box(x, -depth, z + bottom, w, thick, h, col, role)

    def face(pts, depth, col, role):
        m.poly([(x, -depth, z + y) for x, y in pts], col, role)

    bar(0, -0.28, width + 0.33, 6.36, red, 0.108, 0.21, "brick")
    face([(-4.28, 6.04), (4.28, 6.04), (0, 8.27)], 0.205, red, "brick")
    for side in (-1, 1):
        face(
            [(0, 8.27), (side * 4.28, 6.04), (side * 4.28, 6.16), (0, 8.39)][::side],
            0.247,
            (72, 71, 66),
            "plain",
        )
    for i in range(5):
        bar(0, 6.66 + i * 0.109, 0.54 - 0.031 * i, 0.066, (48, 41, 40))

    def pane(x, y, w, h, cols, rows):
        face(
            [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h), (x - w / 2, y + h)],
            0.236,
            (62, 87, 91),
            "glass",
        )
        for dx in np.linspace(-w / 2, w / 2, cols + 1):
            bar(x + dx, y, 0.037, h)
        for dy in np.linspace(0, h, rows + 1):
            bar(x, y + dy - 0.017, w, 0.035)
        bar(x, y - 0.107, w + 0.18, 0.106)

    for x in [-1.27, 1.27]:
        pane(x, 3.93, 1.29, 1.8, 4, 2)
        # Shallow segmental heads above the two upstairs sashes.
        for dx in np.linspace(-0.65, 0.65, 13):
            bar(x + dx, 5.78 - 0.26 * dx**2, 0.104, 0.19, (124, 64, 49), 0.263)
    pane(-1.91, 1.00, 3.98, 1.63, 6, 4)
    bar(1.51, 0.84, 1.52, 1.82)
    for x in np.linspace(0.89, 2.10, 6):
        bar(x, 1.99, 0.105, 0.59, (58, 60, 63), 0.33)
    bar(3.19, -0.05, 0.98, 2.79, (113, 37, 30))
    for dx in (-0.18, 0.18):
        for y in (0.17, 0.83, 1.49, 2.15):
            bar(3.19 + dx, y, 0.27, 0.53, (50, 69, 73), 0.325)
    bar(0, 2.77, 7.98, 0.63, trim, 0.27, 0.18)
    start = len(m.parts["plain"])
    letters(m, "The Taste of Thailand", 7.78, z + 3.10, 0.55, 0.384)
    for i in range(start, len(m.parts["plain"])):
        m.parts["plain"][i] = (m.parts["plain"][i][0], (91, 36, 38))
    m.angles.pop()


def link(m, r):
    ring = np.asarray(r["outline"][0])
    if r["id"] != "way/229167215" or ring.shape != (5, 2):
        raise ValueError("Recheck Emily Davies stair core")
    z, h = r["ground"], r["height"]
    zinc = (77, 75, 71)
    rail = (49, 53, 58)
    flashing = (153, 159, 161)
    pane = (48, 74, 89)
    m.poly([(*p, z + h) for p in ring[:-1]], zinc, "plain")
    for i, (a, b) in enumerate(pairwise(ring)):
        m.poly([(*a, z - 0.6), (*b, z - 0.6), (*b, z + h), (*a, z + h)], zinc, "plain")
        # Both external sides share the treatment. The courtyard face is inferred.
        if i not in (1, 3):
            continue
        width = math.dist(a, b)
        m.angles.append((math.atan2(*(b - a)[::-1]), *((a + b) / 2)))

        def strip(x, depth, sill, w, height, colour, thickness=0.04):
            m.box(x, -depth, z + sill, w, thickness, height, colour, "paint")

        def glass(x, w, sill, height):
            m.poly(
                [
                    (x + u * w, -0.075, z + sill + v * height)
                    for u, v in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))
                ],
                pane,
                "glass",
            )

        strip(0, 0.12, h - 0.18, width, 0.18, flashing, 0.29)
        # Horizontal cladding joints between continuous, dark mullioned strips.
        for level in np.arange(2.92, h - 0.2, 0.255):
            strip(0, 0.02, level, width - 0.1, 0.019, rail, 0.025)
        storey = (h - 3.23) / 4
        for sign in (-1, 1):
            centre = sign * width * 0.274
            strip(sign * (width / 2 - 0.11), 0.10, -0.20, 0.08, h, flashing, 0.10)
            strip(centre, 0.045, 3, 1.50, h - 3.2, rail, 0.04)
            for row in range(4):
                sill = 3.09 + row * storey
                glass(centre, 1.33, sill, storey - 0.19)
                strip(centre, 0.13, sill, 0.073, storey - 0.19, rail, 0.08)
                strip(centre, 0.13, sill + storey * 0.67, 1.35, 0.055, rail, 0.08)
            strip(sign * 1.54, 0.09, -0.19, 0.11, 2.90, rail)
            glass(sign * 1.97, 0.72, 0.04, 2.55)
        strip(0, 0.1, 2.59, 4.82, 0.14, rail, 0.18)
        strip(0, 0.05, -0.19, 2.97, 2.77, (68, 109, 125))
        strip(0, 0.1, 1.21, 3.02, 0.09, rail)
        strip(0, 0.1, -0.19, 0.07, 2.77, rail)
        m.angles.pop()


def ogle(m, r):
    """North elevation beside the exchange, from David Hillas's 2010 view."""
    if r["id"] != "way/398543873":
        raise ValueError("Ogle House only")
    a, b = np.asarray(r["outline"][0][2:4])
    m.angles.append((math.atan2(*(b - a)[::-1]), *((a + b) / 2)))
    z = r["ground"]
    width = math.dist(a, b)
    red, pale, slate = (143, 66, 47), (210, 204, 183), (69, 71, 70)

    def bar(x, bottom, w, h, colour=pale, depth=0.263, role="paint", thick=0.055):
        m.box(x, -depth, z + bottom, w, thick, h, colour, role)

    def face(points, depth, tint, role):
        m.poly([(x, -depth, z + y) for x, y in points], tint, role)

    def sash(x, y, w, h, arched=False):
        tint = (57, 78, 88)
        face(
            [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h), (x - w / 2, y + h)],
            0.244,
            tint,
            "glass",
        )
        for side in (-1, 0, 1):
            bar(x + side * w / 2, y, 0.049, h)
        bar(x, y + h - 0.43, w, 0.053)
        bar(x, y - 0.08, w + 0.17, 0.09, depth=0.276, thick=0.115)
        if y > 3:
            for offset in (-0.33, -0.17, 0.17, 0.33):
                bar(x + w * offset, y + h - 0.415, 0.023, 0.415)
            bar(x, y + h - 0.21, w, 0.026)
        if not arched:
            bar(x, y + h, w + 0.18, 0.13)
            return
        for j in range(16):
            angle = j * math.pi / 16

            def p(radius, angle=angle):
                return x + radius * math.cos(angle), y + h + radius * math.sin(angle)

            end = angle + math.pi / 16
            face([(x, y + h), p(w / 2), p(w / 2, end)], 0.244, tint, "glass")
            for inner, outer in ((w / 2, w / 2 + 0.05), (0.79, 0.84)):
                face(
                    [p(outer), p(outer, end), p(inner, end), p(inner)],
                    0.302,
                    pale,
                    "paint",
                )
            if j in (7, 8):
                face(
                    [p(0.79), p(0.79, end), p(w / 2, end), p(w / 2)],
                    0.297,
                    pale,
                    "paint",
                )
        for side in (-1, 1):
            bar(x + side * 0.675, y + h - 0.09, 0.34, 0.12, depth=0.305)

    bar(0, -0.55, width, 10.02, red, 0.115, "brick", 0.22)
    bar(0, -0.23, 5.13, 2.99, pale, 0.229, thick=0.016)
    bar(0, -0.19, 0.89, 2.91, slate, 0.255)
    bar(0, 0.03, 0.76, 1.92, pale, 0.303)
    for x in (-1.47, 1.47):
        sash(x, 0.86, 1.91, 1.81)
    for h in (3.0, 3.52, 6.7, 8.09, 9.16):
        bar(0, h - 0.065, width, 0.13)
    bar(0, 2.8, width - 0.27, 0.32, depth=0.32, thick=0.15)
    for x in (-1.71, 0, 1.71):
        sash(x, 3.66, 1.065, 1.81, True)
        sash(x, 7.04, 1.03, 1.66)
    # Rounded, shouldered parapet masks the release mesh's triangular gable.
    for side in (-1, 1):
        for j in range(12):

            def contour(i, offset, side=side):
                a = i * math.pi / 24
                return side * (
                    0.44 + (width / 2 - 0.46) * math.sin(a)
                ), 9.45 + 1.79 * math.cos(a) + offset

            p, q = contour(j, 0), contour(j + 1, 0)
            for poly, colour, role, d in (
                ([(p[0], 9.42), (q[0], 9.42), q, p], red, "brick", 0.221),
                (
                    [p, q, contour(j + 1, 0.083), contour(j, 0.083)],
                    slate,
                    "paint",
                    0.27,
                ),
            ):
                face(poly if side == 1 else poly[::-1], d, colour, role)
    bar(0, 9.39, 0.89, 2.05, red, 0.115, "brick", 0.19)
    bar(0, 11.44, 1.08, 0.10, slate)
    bar(0, 9.72, 2.5, 0.77, pale)
    for y in (9.76, 10.42):
        bar(0, y, 2.39, 0.045, slate, 0.318)
    m.angles.pop()
