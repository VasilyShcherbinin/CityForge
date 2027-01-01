"""Westquay North. Distinct frontages around the mapped concourse and street tunnel."""

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np
from centre_export import glyph, letters
from centre_large import shopping

SILVER = (195, 202, 200)
IVORY = (224, 222, 211)
POST = (130, 144, 145)
INK = (36, 40, 49)
TEAL = (54, 100, 104)
PANEL = (201, 201, 194)
BRICK = (162, 112, 73)
DARK = (47, 56, 63)
SHADE = (92, 108, 115)
NORTH = "way/250756944"


def frame(m, a, b):
    d = np.subtract(b, a)
    m.angles.append((math.atan2(d[1], d[0]), *np.mean([a, b], axis=0)))
    return float(np.linalg.norm(d))


def rod(m, a, b, r, c=SILVER, n=6, role="paint"):
    a, b = np.array(a), np.array(b)
    t = b - a
    t = t / np.linalg.norm(t)
    x = np.cross(t, np.eye(3)[np.argmin(abs(t))])
    x *= r / np.linalg.norm(x)
    y = np.cross(t, x)
    p = np.linspace(0, math.tau, n + 1)
    edge = np.outer(np.cos(p), x) + np.outer(np.sin(p), y)
    for u, v in pairwise(edge):
        m.poly([a + u, a + v, b + v, b + u], c, role)
    m.poly([b + u for u in edge[:-1]], c, role)


def logo(m, text, x, d, z, w, h, c=IVORY, bg=INK):
    if bg is not None:
        m.box(x, -d + 0.048, z - h / 2, w, 0.09, h, bg, "paint")
    # Individual raised letters on a separate face. Preserve the dark M&S lettering.
    shapes = []
    u = 0
    for char in text:
        if char == " ":
            u += 0.41
            continue
        xyz, width = glyph(char)
        shapes.append(xyz + [u, 0])
        u += width + 0.042
    scale = min((w - 0.15) / u, h * 0.74 / 0.72)
    for tri in np.concatenate(shapes):
        p = (tri - [u / 2, 0.35]) * scale
        a, b, e = p
        det = (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])
        if abs(det) > 0.00002:
            m.poly(
                [(x + q, -d - 0.012, z + v) for q, v in (p if det > 0 else p[::-1])],
                c,
                "plain",
            )


def panel(m, x, d, z, w, h, c, role="plain"):
    if h > 0.005:
        m.poly(
            [
                (x - w / 2, -d, z),
                (x + w / 2, -d, z),
                (x + w / 2, -d, z + h),
                (x - w / 2, -d, z + h),
            ],
            c,
            role,
        )


def panes(m, x, d, z, w, h, c=TEAL, step=1.52, rise=2.4):
    if h <= 0.02:
        return
    n = max(1, round(w / step))
    rows = max(1, round(h / rise))
    for j in range(n):
        u = x - w / 2 + j * w / n
        panel(
            m,
            u + w / n / 2,
            d,
            z,
            w / n,
            h,
            tuple(np.array(c) * (0.93 + 0.047 * (j % 4))),
            "jade" if c == (41, 100, 96) else "glass",
        )
        m.box(u, -d - 0.036, z, 0.061, 0.10, h, POST, "paint")
    for k in range(rows + 1):
        m.box(x, -d - 0.038, z + k * h / rows, w, 0.105, 0.056, SILVER, "paint")


def elevation(m, a, b, top):
    x, y = np.mean([a, b], axis=0)
    w = frame(m, a, b)

    def strip(d, z, h, c=IVORY, th=0.085):
        m.box(0, -d, z, w, th, h, c, "paint")

    def cladding(z, end, tint=PANEL):
        panel(m, 0, 0, z, w, end - z, tint)
        for line in np.arange(z + 1.18, end, 1.18):
            panel(m, 0, 0.014, line, w, 0.024, POST)
        if w > 2:
            for u in np.linspace(-w / 2, w / 2, max(2, round(w / 2.9) + 1))[:-1]:
                panel(m, u, 0.018, z, 0.022, end - z, POST)

    # Two openings for the existing Portland Terrace alignment.
    if (886.75 < y < 890 and -1091 < x < -1074) or (
        938 < y < 941 and -1100 < x < -1083
    ):
        cladding(17.22, top)
        panes(m, 0, 0.08, 17.36, w, 7.1, (86, 119, 130), 2.65, 1.5)
        strip(0.14, 17.15, 0.21)
    elif x > -977 and 929 < y < 955:
        # Eastern arcade is recessed, built separately under the sail.
        pass
    elif x < -1254 and y > 990 and x > -1270 and y < 1015:
        # Curved tower of John Lewis at the northern intersection.
        panel(m, 0, 0, 2.4, w, top - 2.4, DARK)
        panes(m, 0, 0.075, 3.63, w, 4.34, TEAL)
        panes(m, 0, 0.09, 8.65, w, top - 10.42, (41, 100, 96), 1.55, 3.55)
        for h in (8.18, top - 1.95, top - 0.3):
            strip(0.17, h, 0.23)
        strip(0.75, 7.93, 0.24, SILVER, 1.69)
    elif x < -1216 and y < 990 or 777 < y < 808 and -1217 <= x < -1142:
        # Parking decks below the panelised retail fronts.
        panel(m, 0, 0, 2.32, w, 9.56, (54, 58, 60))
        for h in (3.12, 6.12, 9.32):
            strip(0.12, h, 0.47, (169, 163, 146), 0.29)
            for r in (0.08, 0.24, 0.40):
                panel(m, 0, 0.28, h + r, w, 0.024, POST)
        for u in np.linspace(-w / 2, w / 2, max(2, round(w / 5.72) + 1))[:-1]:
            m.box(u, -0.155, 2.42, 0.55, 0.44, 7.33, (174, 166, 153), "stone")
            for k in range(3):
                panel(m, u, 0.39, 3.82 + 2.94 * k, 0.58, 0.46, POST)
        strip(0.23, 9.8, 0.31, IVORY, 0.84)
        cladding(10.12, top)
        for z in (10.32, 13.92, 19.12):
            if z + 1.32 < top:
                panes(m, 0, 0.062, z, w, 1.25, (99, 128, 125), 2.14)
        for h in (4.04, 7.21):
            for v in np.arange(h, h + 1.52, 0.184):
                panel(m, 0, 0.13, v, w, 0.035, POST)
        if top > 30:
            panes(m, 0, 0.07, 26.12, w, top - 27.21, TEAL, 2.3)
            strip(1.51, 25.52, 0.55, SILVER, 3.18)
            for h in np.arange(21.02, 25.42, 0.41):
                strip(0.103, h, 0.105, SHADE)
        else:
            strip(0.87, top - 0.52, 0.37, SILVER, 1.94)
    elif -1124 < x < -1085 and 824 < y < 872:
        # Arundel Circus. A glazed canopy and clerestories sweep around the corner.
        panel(m, 0, 0, 3, w, 7.29, (94, 89, 74))
        panes(m, 0, 0.08, 8.45, w, 5.62, (54, 79, 84))
        cladding(14.08, top)
        if x < -1096:
            for h in (15.19, 19.03):
                panes(m, 0, 0.09, h, w, 2.45)
                strip(0.56, h + 2.45, 0.14, IVORY, 1.21)
        else:
            for h in (16.2, 21.7):
                panes(m, 0, 0.08, h, w, 1.42)
        strip(1.74, 13.84, 0.135, (147, 174, 175), 3.64)
        strip(3.53, 13.7, 0.36, SILVER, 0.15)
        if w > 1.5:
            for u in np.arange(-w / 2, w / 2, 1.78):
                m.box(u, -1.76, 13.97, 0.07, 3.6, 0.07, IVORY, "paint")
    elif (x > -1112 and x < -1062 and y > 864 and y < 965) or x < -1170 and y > 977:
        tone = BRICK if x > -1112 else PANEL
        panel(m, 0, 0, 2.5, w, top - 2.5, tone, "brick" if tone == BRICK else "plain")
        for h in np.arange(11.58, top - 0.21, 3.21):
            strip(0.069, h, 0.125)
        if w > 4:
            for h in np.arange(15.72, top - 1.7, 4.15):
                panes(m, 0, 0.08, h, w * 0.81, 1.33, SHADE, 2.15)
    else:
        panel(m, 0, 0, 2.5, w, top - 2.5, BRICK, "brick")
        if w > 3:
            panes(m, 0, 0.08, 11.55, w, 4.97, (77, 95, 106), 1.66)
            strip(0.44, 16.55, 0.25, IVORY, 1.01)
            for h in np.arange(18.3, top - 2, 3.83):
                panes(m, 0, 0.1, h, w * 0.86, 1.32, SHADE, 2.31)
    if not (x > -977 and 929 < y < 955):
        strip(0.05, top - 0.17, 0.27, IVORY, 0.28)
    m.angles.pop()


def above_bar(m, ring):
    # Front edge 193-197 faces east. The canopy is tied to four masts.
    w = frame(m, ring[193], ring[197])
    z = 13.44
    panel(m, 0, -4, z - 0.75, w, 11.92, DARK)
    panes(m, 0, -3.8, z, w, 10.85, (63, 84, 83), 1.68)
    for sign in [-1, 1]:
        m.box(sign * (w / 2 - 0.03), 1.9, z - 0.3, 0.22, 4.42, 11.29, IVORY, "plain")
        m.box(sign * 8.82, 1.55, z - 0.3, 6.84, 5.08, 10.57, (67, 81, 89), "glass")
        panes(m, sign * 8.82, 1.04, z, 6.84, 8.73)
        m.box(sign * 8.82, -1.19, z + 4.04, 6.92, 0.54, 4.37, PANEL, "plain")
        logo(
            m,
            "METRO BANK" if sign < 0 else "PRET A MANGER",
            sign * 8.84,
            1.51,
            z + 3.75,
            6.77,
            1.11,
            bg=(36, 62, 119) if sign < 0 else (112, 23, 40),
        )
        for i in (-1, 1):
            m.box(
                sign * 8.82 + i * 2.86,
                -1.23,
                z,
                0.37,
                0.38,
                3.26,
                (146, 38, 44),
                "paint",
            )
    for j in range(5):
        x = (j - 2) * 1.92
        panes(m, x, -3.22, z, 1.86, 3.16, (39, 54, 60), 0.89, 3.16)
        for k in (-1, 1):
            m.box(x + k * 0.11, 3.12, z + 1.04, 0.042, 0.055, 0.62, SILVER, "paint")
    for side in (-1, 1):
        m.box(side * 3.57, -0.65, z + 3.82, 0.094, 0.52, 1.21, POST, "paint")
    logo(m, "WESTQUAY", 0, 0.98, z + 4.53, 7.75, 1.13)
    m.box(0, 1.84, z + 10.89, w, 4.26, 0.216, IVORY, "plain")
    for x in (-11.88, -3.96, 3.96, 11.88):
        rod(m, (x, -4.52, z - 0.57), (x, -4.52, z + 9.31), 0.142, IVORY, 14)
        rod(m, (x, -4.52, z + 9.3), (x, -4.52, z + 14.32), 0.048, IVORY)
        for d in (-1.55, 0, 1.55):
            rod(m, (x, -4.52, z + 7.15), (x + d, -7.17, z + 9.49), 0.051, IVORY)
        for y in (-7.17, 1.08):
            rod(m, (x, -4.52, z + 14.25), (x, y, z + 9.88), 0.023, SILVER)
        rod(m, (x, -7.17, z + 9.87), (x, 1.08, z + 9.87), 0.075, IVORY)
    # Ruled fabric panels with scalloped edges and a fan of radial tension seams.
    for x in (-7.92, 0, 7.92):

        def skin(t, u, x=x):
            return (
                x + 3.96 * t,
                -7.17 + 8.25 * u + 0.49 * (1 - t * t) * (1 - u),
                z
                + 9.87
                - (1 - t * t) * (0.36 + 1.65 * u * (1 - u))
                - 0.56 * np.sin(u * np.pi),
            )

        for a, b in pairwise(np.linspace(-1, 1, 15)):
            for u, v in pairwise(np.linspace(0, 1, 11)):
                m.poly(
                    [skin(a, u), skin(b, u), skin(b, v), skin(a, v)],
                    (239, 233, 211),
                    "sail",
                )
            rod(m, skin(a, 0), skin(b, 0), 0.049, IVORY)
        for t in (-1, -0.65, 0, 0.65, 1):
            rod(m, (x, -3.25, z + 7.8), skin(t, 0), 0.021, POST)
    # Advertising totem and stone plinth on the south flank of the street.
    m.box(-5.94, -8.12, z - 0.26, 1.89, 0.39, 5.39, INK, "paint")
    m.box(-6.02, -8.16, z - 0.34, 4.3, 1.44, 0.64, (156, 153, 144), "stone")
    for i in range(11):
        m.box(
            -6.02,
            -8.83 + 0.119 * i,
            z + 0.302,
            4.31,
            0.101,
            0.077,
            (162, 121, 81),
            "plain",
        )
    for side in (-1, 1):
        for j in range(4):
            q = side * (6.6 + 1.49 * j)
            m.box(q, -1.2, z + 5.35, 0.075, 0.33, 3.05, SILVER, "paint")
        panes(m, side * 8.81, 1.25, z + 5.42, 6.74, 3.26, SHADE, 1.1)
    for j in range(9):
        m.box(-4.2 + 1.05 * j, 1.3, z + 3.56, 0.26, 0.26, 0.16, IVORY, "lamp")
    m.box(0, 1.3, z + 3.72, 10.2, 3.95, 0.16, POST, "paint")
    panel(m, -5.94, 8.33, z + 0.8, 1.69, 3.71, (33, 94, 123))
    for j, c in enumerate([(62, 121, 143), (32, 70, 91), (179, 94, 54)]):
        h = z + 1.02 + j * 0.74
        m.poly(
            [
                (-6.78, -8.36, h),
                (-5.1, -8.36, h + 0.88),
                (-5.1, -8.36, h + 1.54),
                (-6.78, -8.36, h + 0.54),
            ],
            c,
            "plain",
        )
    logo(m, "WESTQUAY", -5.94, 8.39, z + 4.8, 1.74, 0.27)
    m.angles.pop()


def tunnel(m, ring):
    # Local X across street, negative Y points south.
    start, end = ring[175], ring[14]
    angle = math.atan2(start[0] - end[0], end[1] - start[1])
    m.angles.append((angle, *start))
    length = math.dist(start, end)
    m.box(0, length / 2, 17.09, 16.68, length + 0.29, 0.24, (88, 91, 94), "paint")
    # Original terrain and asphalt continue through the arch. Renew the
    # wearing course on the same terrain facets with a small positive bias.
    from precinct_walk import paving

    def deck(x, y):
        u, v = start + [
            x * math.cos(angle) - y * math.sin(angle),
            x * math.sin(angle) + y * math.cos(angle),
        ]
        return (x, y, paving(u, v) + 0.028)

    for a, b in pairwise(np.linspace(0, length, 67)):
        for x, y in pairwise(np.linspace(-7.98, 7.98, 17)):
            m.poly(
                [deck(x, a), deck(y, a), deck(y, b), deck(x, b)], (68, 68, 70), "plain"
            )
        if int(a / 2) % 2 == 0:
            for x in (-3.37, 3.37):
                m.poly(
                    [
                        (u, v, z + 0.012)
                        for u, v, z in [
                            deck(x, a),
                            deck(x + 0.102, a),
                            deck(x + 0.102, b),
                            deck(x, b),
                        ]
                    ],
                    IVORY,
                    "plain",
                )
    for s in (-1, 1):
        m.box(8.12 * s, length / 2, 9.3, 0.24, length + 0.21, 8.1, BRICK, "brick")
        m.box(5.92 * s, length / 2, 10.79, 4.39, length, 0.19, (155, 152, 144), "stone")
        for h in [11.38, 13.8, 16.68]:
            m.box(7.97 * s, length / 2, h, 0.13, length, 0.112, IVORY, "paint")
        for v in np.arange(1.3, length, 4.2):
            m.box(3.9 * s, v, 17.045, 0.22, 2.58, 0.039, IVORY, "lamp")

    for d in (0, length):
        m.angles.append((0 if d == 0 else math.pi, 0, d))
        for x in np.linspace(-8, 8, 7):
            m.box(x, -0.18, 17.04, 0.109, 0.19, 7.38, IVORY, "paint")
        for side in (-1, 1):
            m.box(side * 8.07, -0.17, 17.14, 0.26, 0.45, 10.01, SILVER, "paint")
        for k in range(6):
            x = -8 + 16 * k / 6
            rod(
                m,
                (x, -0.24, 24.51 + 2.6 * (k % 2)),
                (x + 16 / 6, -0.24, 24.51 + 2.6 * (1 - k % 2)),
                0.108,
                IVORY,
            )
        for h in (24.46, 27.16):
            m.box(0, -0.24, h, 16.25, 0.32, 0.21, IVORY, "paint")
        logo(m, "WESTQUAY", 0, 0.5, 26.03, 8.55, 1.42)
        m.angles.pop()
    m.angles.pop()


def posts():
    # Leave two wide gaps on the approaches to the glazed doors.
    for y in (825, 827, 829, 831, 835, 837, 839, 844, 846, 848):
        yield -1083.45 - 0.16 * (y - 839), y


def obstacles():
    import shapely as sh

    return [sh.Point(x, y).buffer(0.29) for x, y in posts()]


def circus(m):
    from precinct_walk import paving

    for x, y in posts():
        z = paving(x, y)
        rod(m, (x, y, z - 0.12), (x, y, z + 1.04), 0.147, POST, 12)
        rod(m, (x, y, z + 0.89), (x, y, z + 0.95), 0.151, IVORY, 12)
        rod(m, (x, y, z + 0.18), (x, y, z + 0.22), 0.151, INK, 12)
    # The rounded lightwell window and cylindrical sign rise beyond the roof.
    c = np.array([-1096.3, 844.0])
    for i, (a, b) in enumerate(pairwise(np.linspace(-math.pi, math.pi, 45))):

        def point(t, r):
            return c + r * np.array([math.cos(t), math.sin(t)])

        w = frame(m, point(a, 9.86), point(b, 9.86))
        panel(m, 0, 0, 13.9, w, 15.18, TEAL, "jade")
        for h in [14.35, 17.3, 20.25, 23.16, 25.85, 27.51, 28.92]:
            m.box(0, -0.057, h, w + 0.022, 0.17, 0.115, POST, "paint")
        m.box(-w / 2, -0.093, 14.1, 0.085, 0.15, 14.92, SILVER, "paint")
        if i % 5 == 0:
            m.box(0, -0.17, 14.08, 0.58, 0.48, 9.29, IVORY, "paint")
        for h in np.arange(23.57, 25.85, 0.245):
            m.box(0, -0.19, h, w + 0.06, 0.39, 0.144, SILVER, "paint")
        m.angles.pop()
    rod(m, (*c, 28.86), (*c, 29.12), 9.97, SILVER, 44)
    m.angles.append((0.58, *c))
    logo(m, "WESTQUAY", 0, 10.44, 24.71, 10.76, 1.86)
    m.angles.pop()
    for i in range(8):
        t = -1.41 + 0.245 * i
        x, y = c + 12.95 * np.array([math.cos(t), math.sin(t)])
        rod(m, (x, y, 7.02), (x, y, 13.87), 0.127, IVORY, 10)
    # Marks and Spencer elevation facing the cinema.
    w = frame(m, (-1183.1, 787.8), (-1145.23, 798.23))
    logo(m, "WESTQUAY", 3.88, 0.59, 20.76, 16.2, 2.18)
    logo(m, "M&S", 6.92, 0.28, 17.11, 8.82, 2.63, INK, None)
    for x in (-14.54, -6.3, 11.26):
        m.box(x, -0.31, 10.16, 0.54, 0.72, 12.37, IVORY, "paint")
    m.angles.pop()
    # Front above the junction with the promenade.
    w = frame(m, (-1129.24, 808.74), (-1134.16, 827.9))
    panel(m, 0, 0.95, 5.63, w, 18.94, PANEL)
    for h in np.arange(6.75, 24.5, 1.18):
        panel(m, 0, 0.963, h, w, 0.022, POST)
    for u in np.arange(-w / 2, w / 2, 2.4):
        panel(m, u, 0.971, 5.63, 0.022, 18.94, POST)
    for h in (6.54, 10.28, 14.33, 18.96):
        panes(m, 0, 1.03, h, w, 1.33, (85, 121, 115), 2.42)
    for u in (-w / 2, w / 2):
        m.box(u, -0.57, 5.62, 0.32, 1.29, 19.0, SILVER, "paint")
    logo(m, "WESTQUAY", -3, 1.32, 22.36, 10.73, 1.77)
    logo(m, "M&S", -3.87, 1.28, 17.25, 6.56, 2.55, INK, None)
    m.angles.pop()
    # Secondary flank by the bridge.
    frame(m, (-1224.59, 805.67), (-1223.18, 794.12))
    logo(m, "M&S", 0, 0.42, 17.21, 7.42, 2.52, INK, None)
    m.angles.pop()


def west(m):
    frame(m, (-1254.79, 916.24), (-1237.98, 850.71))
    logo(m, "WESTQUAY", 0, 0.64, 22.8, 21.42, 3.68)
    for x in [-27, -19, 19, 27]:
        panes(m, x, 0.375, 11.1, 3.29, 13.89, (77, 123, 129), 1.67, 2.26)
    m.angles.pop()
    frame(m, (-1271.94, 989.99), (-1253.08, 916.68))
    logo(m, "WESTQUAY", -5, 0.49, 17.07, 15.36, 2.33)
    for x in (-26, 13, 27):
        panes(m, x, 0.47, 10.78, 4.23, 14.21, (82, 131, 137), 1.73)
    m.angles.pop()
    # Tangent to the curved green-glass wall at the north-west corner.
    m.angles.append((math.radians(-122), -1265.1, 1007.52))
    logo(m, "JOHN LEWIS", 0, 0.63, 35.38, 11.3, 1.28, DARK, IVORY)
    logo(m, "JOHN LEWIS", 0, 1.03, 7.21, 8.5, 0.97, IVORY, DARK)
    m.angles.pop()


def promenade(m):
    # Curved raised path from the cinema to the shopping centre.
    def curve(t):
        p = np.array([[-1138, 785], [-1138, 804], [-1103, 782], [-1098, 837]])
        return (
            np.array([(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3])
            @ p
        )

    def deck(t, d, h=0):
        v = curve(t + 0.0001) - curve(t - 0.0001)
        return (
            *curve(t) + v[::-1] * [1, -1] * d / np.linalg.norm(v),
            11.84 - 2.58 * t + h,
        )

    for i, (a, b) in enumerate(pairwise(np.linspace(0, 1, 49))):
        m.poly(
            [deck(a, -3), deck(a, 3), deck(b, 3), deck(b, -3)], (180, 171, 156), "stone"
        )
        m.poly(
            [
                deck(a, -3, -0.47),
                deck(b, -3, -0.47),
                deck(b, 3, -0.47),
                deck(a, 3, -0.47),
            ],
            IVORY,
            "plain",
        )
        for d in (-3, 3):
            m.poly(
                [
                    deck(a, d, -0.47),
                    deck(b, d, -0.47),
                    deck(b, d, 0.092),
                    deck(a, d, 0.092),
                ],
                IVORY,
                "plain",
            )
            if i > 45:
                continue
            m.poly(
                [
                    deck(a, d, 0.14),
                    deck(b, d, 0.14),
                    deck(b, d, 1.09),
                    deck(a, d, 1.09),
                ],
                (105, 147, 165),
                "pane",
            )
            rod(m, deck(a, d), deck(a, d, 1.21), 0.048, POST)
            for h in (0.14, 1.15):
                rod(m, deck(a, d, h), deck(b, d, h), 0.054, SILVER)
        if i % 6 == 3 and i < 45:
            x, y, z = deck(a, 0)
            rod(m, (x, y, 2.36), (x, y, z - 0.42), 0.338, IVORY, 12, "plain")
            rod(m, (x, y, z - 1.32), (x, y, z - 0.43), 0.52, SILVER, 12)


def build(m):
    rows = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
        "extension"
    ]
    r = next(x for x in rows if x["id"] == NORTH)
    ring = np.array(r["outline"][0])
    if ring.shape != (210, 2):
        raise ValueError("North perimeter has changed")
    shopping(m, r, 103, letters, elevation=elevation)
    above_bar(m, ring)
    tunnel(m, ring)
    circus(m)
    west(m)
    promenade(m)
