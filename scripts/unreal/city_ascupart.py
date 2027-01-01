"""St Mary Street corner and Ascupart Street residential blocks.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See ascupart.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap, door, lamp, panel, rain, shutter
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/ascupart.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in data["buildings"] + data["extension"]
        if r["id"] in KEYS
    }


BRICK = (153, 78, 52)
BUFF = (186, 117, 86)
SOOT = (108, 58, 49)
INK = (45, 48, 53)
BLACK = (28, 34, 40)
GREY = (91, 88, 83)
IRON = (109, 119, 124)
LIGHT = (209, 208, 198)
PALE = (177, 183, 184)
BLUE = (31, 66, 117)
RED = (159, 47, 40)
OCHRE = (210, 159, 63)
DARK = (47, 64, 78)
PINE = (89, 104, 65)
FELT = (108, 99, 94)
TILE = (91, 81, 77)


MOSS = (112, 107, 74)
METAL = (192, 186, 166)
GREEN = (55, 93, 74)
SAGE = (134, 148, 111)
ICE = (213, 216, 212)
NEAR = (83, 90, 96)
DUST = (102, 95, 88)


def slice_plan(p, x0=-65, y0=-65, x1=65, y1=65):
    return p.intersection(sh.box(x0, y0, x1, y1))


def row(m, x, z, w, h, n=3, c=LIGHT):
    win(m, x, z, w, h, n, 1, c, 0.138, DARK)
    trim(m, x, 0.195, z - 0.127, w + 0.177, 0.103, c, 0.247)


def raking(m, level, lo, hi, peak, c):
    cap(m, level, lo, -0.061, peak, -0.061, c, 0.166)
    cap(m, level, peak, -0.061, hi, -0.061, c, 0.166)


REDWALL = (153, 69, 57)
GOLD = (181, 149, 65)
GREYBRICK = (114, 92, 75)
CONCRETE = (177, 174, 160)
ASH = (130, 139, 142)
SLATE = (86, 83, 81)
SOFT = (210, 204, 190)
NAVY = (54, 66, 82)


def hipform(m, lo, hi, front, back, ridge, eave, top, clad=SLATE):
    a = (lo, front, eave)
    b = (hi, front, eave)
    c = (hi, back, eave)
    d = (lo, back, eave)
    u = (lo + ridge - front, ridge, top)
    v = (hi + front - ridge, ridge, top)
    for face in [[a, b, v, u], [b, c, v], [c, d, u, v], [d, a, u]]:
        m.poly(face, clad, "paint")
    for x, y in [(a, u), (b, v), (c, v), (d, u), (u, v)]:
        rod(m, x, y, 0.089, TILE)


def pilaster(m, x, g, z, c, w=0.166, d=0.172):
    trim(m, x, d, g, w, z - g, c, d + 0.035)
    for v in (g, z - 0.187):
        trim(m, x, d + 0.068, v, w + 0.136, 0.184, c, d + 0.104)


TERRA = (171, 90, 67)
CHESTNUT = (132, 83, 60)
CREAM = (222, 212, 186)
LONDON = (164, 154, 128)
COBALT = (29, 94, 157)
LEAD = (77, 74, 71)


def corner(m, p, q, g):
    # Hip over the Cook Street return intersects the slightly broader St Mary range.
    roof(m, p, g - 0.34, 13.245, CHESTNUT, CHESTNUT, "brick")
    hipform(m, -5.614, 5.424, -0.19, 8.291, 4.016, 13.245, 14.981)
    w = frame(m, q[1], q[2])
    hipform(m, -w / 2 - 0.256, w / 2 + 0.101, -0.144, 5.517, 2.698, 13.245, 14.612)
    m.angles.pop()
    for a, b in [(1, 2), (2, 3)]:
        w = frame(m, q[a], q[b])
        front = a == 2
        for z, c, h, t in [
            (6.708, CREAM, 0.108, 0.072),
            (9.882, ASH, 0.127, 0.076),
            (13.067, INK, 0.141, 0.205),
        ]:
            trim(m, 0, t, z, w + 0.119, h, c, t + 0.058)
        for x in (
            (-3.746, -1.722, 1.417, 3.691)
            if front
            else (-7.682, -4.39, -2.285, -0.512, 1.184, 2.881, 5.337, 7.362)
        ):
            span = 1.122 if front or x < -3 or x > 3 else 0.892
            for z, h in [(7.363, 1.809), (10.692, 1.617)]:
                win(m, x, z, span, h, 2, 1, ICE, 0.158, DARK)
                trim(
                    m,
                    x,
                    0.167,
                    z + h + 0.049,
                    span + 0.318,
                    0.159 if z > 10 else 0.254,
                    ICE,
                    0.213,
                )
                trim(m, x, 0.173, z + 0.777 * h, span, 0.066, ICE, 0.066)
                if z < 10:
                    for side in (-1, 1):
                        trim(
                            m,
                            x + side * (span / 2 + 0.105),
                            0.139,
                            z - 0.043,
                            0.125,
                            h + 0.093,
                            ICE,
                            0.179,
                        )
                    trim(m, x, 0.206, z + h + 0.313, span + 0.468, 0.082, ICE, 0.236)
        sx = -0.022 if front else 3.357
        sw = w + 0.425 if front else 11.879
        trim(m, sx, 0.227, 6.031, sw, 0.594, BLACK, 0.315)
        trim(m, sx, 0.291, 6.59, sw + 0.169, 0.104, INK, 0.342)
        sign(
            m, "NOODLE BAR", -2.653 if front else 7.145, 0.246, 6.346, 2.682, 0.27, ICE
        )
        sign(
            m,
            "SUNDAY BUFFET",
            2.488 if front else 4.055,
            0.242,
            6.333,
            2.365,
            0.158,
            ICE,
        )
        for x in (-4.293, -1.326, 1.234, 4.371) if front else (3.01, 5.184, 7.788):
            lamp(m, x, 6.679)
        for x in (-4.915, -0.162, 4.971) if front else (-2.329, 0.127, 2.093, 8.598):
            pilaster(m, x, g - 0.168, 6.19, INK if abs(x) > 3 else ICE, 0.328, 0.218)
        for x in (-2.535, 2.468) if front else (5.239,):
            win(
                m,
                x,
                g + 0.546,
                4.123 if front else 5.909,
                2.319,
                3 if front else 4,
                1,
                BLACK,
                0.143,
                (42, 52, 49),
            )
            trim(m, x, 0.179, 5.971, 4.191 if front else 5.931, 0.107, INK, 0.141)
        if front:
            door(m, -0.972, g, BLACK)
            win(m, -0.972, 3.765, 0.791, 1.834, 1, 1, BLACK, 0.191, DARK)
            rain(m, 4.719, g, 13.124, BLACK)
        else:
            for x in (-7.648, -1.107):
                door(m, x, g, ICE)
            shutter(m, -4.5, g, 2.944, 2.549, PALE, LIGHT)
            panel(m, 1.106, g + 0.925, 0.784, 1.127, BLACK)
            trim(m, -6.559, 0.091, g + 2.523, 1.431, 0.282, ICE, 0.154)
            sign(m, "COOK STREET", -6.559, 0.107, g + 2.665, 1.31, 0.118, INK)
            for x in (-6.891, 2.419):
                rain(m, x, g, 13.103, BLACK)
            strip(m, -3.658, -0.589, g + 0.153, 1.251, 0.754, 0.912, ICE)
            strip(m, -3.658, -0.596, g + 1.035, 1.314, 0.793, 0.161, NAVY)
            for x in (-4.134, -3.171):
                strip(m, x, -0.797, g - 0.067, 0.126, 0.245, 0.244, BLACK)
        m.angles.pop()
    # Angled dark corner post for the sign and lamp box.
    w = frame(m, (-5.354, 0.622), (-4.76, 0))
    trim(m, 0, 0.539, g - 0.152, w, 2.786, BLACK, 0.621)
    trim(m, 0.01, 0.582, 5.751, 0.476, 0.271, CREAM, 0.126)
    trim(m, 0.01, 0.614, 5.788, 0.377, 0.172, INK, 0.068)
    m.angles.pop()


def juliet(m, x, z):
    win(m, x, z, 1.324, 1.882, 2, 1, ICE, 0.156, DARK)
    trim(m, x, 0.181, z + 1.572, 1.33, 0.068, ICE, 0.056)
    for bot in (0.163, 0.982):
        trim(m, x, 0.463, z + bot, 1.626, 0.059, IRON, 0.053)
    for v in np.linspace(x - 0.773, x + 0.773, 14):
        trim(m, v, 0.462, z + 0.173, 0.031, 0.849, IRON, 0.032)
    for side in (-0.771, 0.771):
        trim(m, x + side, 0.483, z + 0.984, 0.078, 0.057, IRON, 0.52)


def flats(m, p, q, g):
    # Individual pitched ranges at measured ridges. Rear low shed and cut roof over west lobby.
    for lo, rx, hi, top, f in [
        (-16.02, -12.711, -7.014, 17.685, 0.957),
        (-7.014, -3.365, 0.179, 17.172, 0.655),
        (0.179, 3.355, 7.314, 17.287, 0.693),
        (7.314, 11.257, 14.258, 16.978, 0.783),
    ]:

        def level(x, y, top=top, rx=rx, f=f):
            return min(
                14.297 + max(y, 0) * 0.936 if rx > 8 else 20,
                top - f * abs(x - rx),
                17.126 - max(y - 9.898, 0) * 0.663,
            )

        for x0, x1 in [(lo, rx), (rx, hi)]:
            for y0, y1 in [(-3, 2.945), (2.945, 9.898), (9.898, 16.76)]:
                slab = slice_plan(p, x0, y0, x1, y1)
                if lo < -10 and y0 > 0:
                    lower = slice_plan(slab, y0=11.97)
                    roof(m, lower, g - 0.186, 8.24, TERRA, FELT, "brick")
                    slab = slice_plan(slab, y1=11.97)
                roof(m, slab, g - 0.164, level, TERRA, SLATE, "brick")
    for a, b in [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11), (11, 12), (12, 13)]:
        w = frame(m, q[a], q[b])
        if a in (4, 8):
            door(m, 0.012, g, INK)
            trim(m, 0, 0.359, 7.434, w, 0.18, LEAD, 0.45)
            for z in (9.263, 12.249):
                win(m, 0.031, z, 0.675, 0.899, 1, 1, ICE, 0.115, DARK)
        else:
            trim(m, 0, 0.065, 8.009, w + 0.047, 0.235, CREAM, 0.127)
            if a == 10:
                trim(m, 0, 0.276, 14.191, w + 0.209, 0.137, INK, 0.316)
            if a == 12:
                trim(m, 0, 0.282, 13.271, w + 0.381, 0.242, INK, 0.316)
            if a == 11:
                trim(m, 0, 0.267, 14.186, w + 0.272, 0.212, INK, 0.35)
            places = {
                0: [0],
                2: [0],
                6: [-4.151, -1.464, 1.463, 4.193],
                10: [0.395],
                11: [-4.981, -0.356, 4.61],
                12: [-8.623, -5.054, -1.835, 2.48, 6.177, 8.395],
            }[a]
            for j, x in enumerate(places):
                row(m, x, 6.262, 1.991 if a not in (2, 12) else 1.501, 1.12, 3, ICE)
                for z in (8.755, 11.553):
                    if a == 10 or a == 6 and j in (0, 3) or a == 0:
                        juliet(m, x, z)
                    else:
                        win(m, x, z + 0.177, 1.195, 1.287, 2, 1, ICE, 0.139, DARK)
                    trim(
                        m,
                        x,
                        0.135,
                        z
                        + (2.005 if a in (0, 10) or a == 6 and j in (0, 3) else 1.533),
                        1.484,
                        0.149,
                        CREAM,
                        0.176,
                    )
            if a in (0, 6, 10, 11):
                rain(m, -w / 2 + 0.21, g, 14.114, INK)
        m.angles.pop()
    # The short folded metal side gate at the entrance to the delivery yard.
    for u in range(14):
        strip(m, 14.246, 11.152 + u * 0.141, g - 0.114, 0.119, 0.086, 2.477, IRON)
    for z in (5.429, 7.439):
        strip(m, 14.194, 12.074, z, 0.113, 1.936, 0.083, INK)


def decks(m, p, q, g):
    # Laser profile changes height behind the galleries. Stairs only reach the top deck.
    for lo, hi in [(-31, -23.71), (-23.71, 42.941)]:
        slab = slice_plan(p, lo, -4, hi, 5.927)
        roof(m, slab, g - 0.337 if lo > -30 else 7.354, 15.245, LONDON, FELT, "brick")
    for x in (-29.612, -26.757, -24.206):
        for y in (0.372, 5.561):
            strip(m, x, y, g - 0.31, 0.37, 0.438, 3.077, SOFT)
    strip(m, -27.042, 2.904, 7.268, 6.619, 6.063, 0.147, CONCRETE)
    stairs = slice_plan(p, y0=7.578)
    roof(m, stairs, g - 0.29, 12.463, (126, 105, 87), FELT, "brick")
    for a, b in [(1, 2), (3, 4), (4, 5), (0, 1)]:
        w = frame(
            m, q[a] if a != 0 else (-30.35, 5.924), q[b] if a != 4 else (42.81, 5.924)
        )
        places = np.linspace(-w / 2 + 1.632, w / 2 - 1.632, round(w / 3.671))
        trim(m, 0, 0.153, 15.134, w + 0.186, 0.164, SOFT, 0.267)
        for j, x in enumerate(places):
            for k in range(4):
                if k == 0 and a == 0 or k == 0 and a == 1 and j < 2:
                    continue
                if a in (0, 4):
                    win(m, x, 5.934 + 2.587 * k, 0.783, 0.583, 1, 1, ICE, 0.119, DARK)
                else:
                    win(m, x, 5.606 + 2.583 * k, 2.06, 1.364, 3, 1, ICE, 0.134, DARK)
        m.angles.pop()
    # North access doors sit behind three levels of painted gallery balustrades.
    frame(m, (42.816, 5.927), (-30.351, 5.927))
    for i in range(4):
        z = 4.701 + i * 2.589
        for j in range(12):
            x = -32.938 + j * 5.951
            if j == 11 and i == 0:
                continue
            door(m, x - 0.955, z + 0.209, INK if j % 3 == 1 else NAVY)
            win(m, x + 1.158, z + 0.889, 1.947, 1.235, 2, 1, LIGHT, 0.136, DARK)
        if i == 0:
            continue
        trim(m, 0.01, 1.541, z - 0.087, 73.182, 0.198, LIGHT, 1.623)
        trim(m, 0.015, 1.61, z + 0.069, 73.174, 0.818, COBALT, 0.136)
        for u in np.linspace(-36.524, 36.524, 37):
            trim(m, u, 1.648, z + 0.079, 0.051, 1.029, PALE, 0.078)
        trim(m, 0.011, 1.664, z + 1.033, 73.27, 0.066, PALE, 0.117)
        for x in (-36.503, 36.482):
            trim(m, x, 1.596, z + 0.093, 0.129, 0.87, COBALT, 1.637)
    m.angles.pop()
    for a, b in [(9, 10), (17, 18)]:
        w = frame(m, q[a], q[b])
        trim(m, 0, 0.063, 12.211, w + 0.149, 0.226, DUST, 0.131)
        trim(m, -0.024, 0.076, g + 1.335, 0.616, 0.224, LIGHT, 0.135)
        rain(m, w * 0.49, g, 12.292, IRON)
        m.angles.pop()
    for a, b in [(8, 9), (16, 17), (10, 11), (18, 19)]:
        w = frame(m, q[a], q[b])
        for z in (5.552, 8.015, 10.525):
            win(m, 0.396, z, 2.167, 1.651, 3, 2, LIGHT, 0.118, DARK)
        m.angles.pop()
    # Keep the hedge just inside the north line of the balconies.
    for j in range(15):
        shrub(
            m, 9.342 + 0.776 * j, -6.783, g - 0.236, 0.542, 1.474 + 0.102 * math.sin(j)
        )
    for j in range(3):
        strip(m, -27.241 + 1.175 * j, 6.432, g - 0.106, 1.019, 0.83, 1.072, GREEN)
        strip(m, -27.241 + 1.175 * j, 6.451, g + 0.964, 1.091, 0.89, 0.148, BLACK)


BUILDERS = {"corner": corner, "flats": flats, "decks": decks}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
