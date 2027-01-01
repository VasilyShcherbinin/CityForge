"""Dukes Keep on Marsh Lane and Threefield House offices.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See dukes.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap, door, lamp, rain
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/dukes.json").read_bytes())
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


MILK = (220, 220, 213)
FINS = (230, 227, 214)
SOFTGLASS = (58, 70, 81)
STAIR = (145, 152, 154)
STEEL = (48, 66, 82)
DEEP = (35, 54, 72)
ALLOY = (158, 170, 177)
SIDING = (163, 164, 163)
LOAM = (143, 74, 49)
FOREST = (78, 97, 40)
HEDGE = (109, 68, 52)


def curtain(m, x, w, z, h, cols, rows, offset=0):
    # One continuous plane per bay with separate transoms and thin coloured blinds.
    trim(m, x, 0.104, z, w, h, SOFTGLASS, 0.142, "glass")
    pitch = w / cols
    for n in range(cols + 1):
        trim(m, x + n * pitch - w / 2, 0.156, z, 0.071, h, SOFT, 0.087)
    for j in range(rows + 1):
        trim(m, x, 0.149, z + h * j / rows, w, 0.052, SOFT, 0.086)
    for j in range(1, rows, 2):
        for n in range(cols):
            idx = offset + 37 * j + 17 * n
            if idx % 7 not in (0, 3):
                continue
            c = (158, 167, 166) if idx % 4 < 2 else (72, 85, 93)
            trim(
                m,
                x + (n - (cols - 1) * 0.5) * pitch,
                0.117,
                z + h * j / rows + 0.027,
                pitch - 0.082,
                h / rows - 0.051,
                c,
                0.036,
            )


def fins(m, left, right, z, top, bays, wing=False):
    pitch = (right - left) / bays
    for j in range(bays + 1):
        x = left + j * pitch
        thickness = 0.944 if wing else 1.212
        trim(m, x, 0.268, z - 0.05, thickness, top - z + 0.12, MILK, 0.303)
        for wing_x in (-0.368, 0.368):
            trim(
                m,
                x + wing_x * thickness,
                0.398,
                z + 0.036,
                0.099,
                top - z - 0.033,
                FINS,
                0.434,
            )
        if not wing:
            for mark in np.arange(12.178, 52.39, 11.342):
                trim(m, x, 0.479, mark, 0.133, 0.266, STEEL, 0.287)
        if j < bays:
            curtain(
                m,
                x + pitch / 2,
                pitch - thickness + 0.081,
                z,
                top - z,
                3,
                6 if wing else 30,
                j,
            )
    trim(
        m, (left + right) / 2, 0.221, z - 0.07, right - left + 0.934, 0.108, INK, 0.283
    )


def tower(m, p, g):
    # The two inset plant courts are bounded by separate 47.0 m and 52.4 m
    # roof plateaux. Defining the intervals explicitly keeps the well walls solid.
    wells = [(-22.083, -14.119, 1.195, 6.967), (6.415, 10.852, 1.312, 4.823)]
    for lo, hi, front, back in wells:
        for start, end, top in [
            (-1, front, 52.442),
            (front, back, 47.029),
            (back, 20, 52.442),
        ]:
            roof(m, slice_plan(p, lo, start, hi, end), g - 0.409, top, MILK, ALLOY)
    for lo, hi in [(-31, wells[0][0]), (wells[0][1], wells[1][0]), (wells[1][1], 28)]:
        roof(m, slice_plan(p, x0=lo, x1=hi), g - 0.414, 52.442, MILK, ALLOY)
    # Main plant spine and the two taller screened service boxes.
    for x, y, w, d, z in [
        (-0.854, 6.94, 12.28, 1.912, 55.062),
        (-5.36, 9.279, 3.413, 2.876, 54.81),
        (2.155, 10.246, 4.956, 2.655, 55.412),
        (-23.735, 5.911, 1.51, 1.747, 54.49),
    ]:
        strip(m, x, y, 52.401, w, d, z - 52.4, STAIR)
        strip(m, x, y, z, w + 0.124, d + 0.187, 0.119, SOFT)
        for y1 in np.arange(52.733, z - 0.109, 0.276):
            strip(m, x, y - d * 0.5, y1, w - 0.244, 0.097, 0.082, INK)


def keep(m, p, q, g):
    # Split along the actual short link. This preserves the v2 site boundary
    # while preventing the tall prism spilling into the oblique wing.
    high = sh.Polygon(q[8:19])
    tower(m, high, g)
    roof(m, p - high, g - 0.387, 12.742, MILK, FELT)
    fins(m, -18.078, 18.753, 4.438, 52.344, 7)
    curtain(m, -19.312, 1.379, 4.444, 47.839, 1, 30)
    trim(m, -0.283, 0.171, g - 0.198, 39.569, 2.112, BLACK, 0.249)
    # High lettering and checked spandrels immediately below the signs.
    sign(m, "DUKES KEEP", -24.515, 0.093, 45.468, 7.334, 1.148, INK)
    for j in range(5):
        for v in range(j, 5, 2):
            trim(
                m,
                -27.731 + v * 0.887,
                0.057,
                42.35 - j * 0.864,
                0.821,
                0.817,
                NEAR,
                0.126,
            )
    for x in (-27.432, -25.417, -23.401):
        trim(m, x, 0.049, 47.979, 0.42, 0.478, NEAR, 0.119)
    for x in (-27.735, -25.461, -23.265, -21.101):
        lamp(m, x, 46.682)
    # Reverse facade and end cores.
    w = frame(m, q[12], q[14])
    fins(m, -22.682, 22.659, 4.441, 52.337, 8)
    trim(m, 0, 0.122, g - 0.217, w, 2.135, INK, 0.169)
    m.angles.pop()
    for a, b in [(9, 10), (10, 11), (11, 12), (14, 15), (15, 16), (16, 17)]:
        w = frame(m, q[a], q[b])
        if a in (11, 16):
            curtain(m, 0.176, 1.383, 3.668, 48.467, 1, 30)
        for j in range(14):
            z = 4.01 + j * 3.417
            trim(m, 0, 0.049, z - 0.758, w + 0.052, 0.042, PALE, 0.122)
            if a == 10 or a == 11 or a == 16:
                x = -3.072 if a in (11, 16) else -1.133
                win(m, x, z, 0.643, 1.263, 1, 1, IRON, 0.113, SOFTGLASS)
        m.angles.pop()
    # Lower three-floor range, with the glazed end strip and narrower fins.
    for a, b in [(1, 2), (2, 3), (5, 6)]:
        w = frame(m, q[a], q[b])
        if a == 2:
            curtain(m, 0.181, 1.495, 3.12, 9.551, 1, 6)
        else:
            fins(
                m,
                -w * 0.5 + 0.482,
                w * 0.5 - 0.471,
                3.249,
                12.689,
                7 if a == 1 else 6,
                True,
            )
            trim(m, 0, 0.146, g - 0.115, w, 0.814, INK, 0.196)
        m.angles.pop()
    # Glazed entrance in the link and a silver deliveries / reception pylon.
    frame(m, q[7], q[8])
    curtain(m, 0, 4.348, g + 0.11, 8.678, 4, 5)
    door(m, -0.595, g, INK)
    door(m, 0.529, g, INK)
    trim(m, 0, 1.241, 5.121, 4.66, 0.216, MILK, 1.373)
    m.angles.pop()
    strip(m, -14.37, -2.673, g - 0.19, 2.163, 0.207, 2.762, PALE)
    for z, text, h in [
        (g + 2.127, "DUKES KEEP", 0.232),
        (g + 1.396, "RECEPTION", 0.136),
        (g + 1.016, "DELIVERIES", 0.136),
    ]:
        sign(m, text, -14.37, 2.792, z, 1.83, h, INK)
        strip(m, -14.37, -2.786, z - 0.197, 2.101, 0.032, 0.047, NEAR)
    # Two clipped hedges below the established map trees.
    for left, right, y, c, bot, h in [
        (-11.63, 5.229, -2.392, FOREST, 2.163, 0.892),
        (7.241, 15.577, -2.392, FOREST, 2.172, 0.882),
        (-10.11, 2.667, -3.665, HEDGE, 2.046, 0.757),
    ]:
        strip(m, (left + right) / 2, y, bot, right - left, 0.773, h, c)
        for j, x in enumerate(np.arange(left + 0.244, right - 0.16, 0.482)):
            strip(
                m,
                x,
                y,
                bot + h - 0.045,
                0.495,
                0.734 + 0.077 * math.sin(j),
                0.088 + 0.044 * math.cos(1.233 * j),
                tuple(v + j % 11 for v in c),
            )


def offices(m, x, w, steps=False, rear=False):
    trim(m, x, 0.138, 6.191, w, 2.351, ALLOY, 0.172)
    for j in range(1, 6):
        trim(m, x + (j / 6 - 0.5) * w, 0.152, 6.216, 0.026, 2.246, IRON, 0.055)
    for z in (4.774, 8.587, 12.165):
        win(m, x, z, w - 0.15, 1.388, 6, 1, STEEL, 0.194, DEEP)
    if steps:
        for j in range(5):
            strip(
                m,
                x - 1.137,
                -0.285 - j * 0.25,
                3.222,
                1.528,
                0.414,
                1.343 - j * 0.195,
                DUST,
            )
        for t in (x - 1.796, x - 0.49):
            rod(m, (t, -0.144, 5.466), (t, -1.562, 4.368), 0.035, IRON)
            for i in range(4):
                z = 4.468 - i * 0.215
                rod(
                    m,
                    (t, -0.147 - i * 0.33, z - 0.238),
                    (t, -0.147 - i * 0.33, z + 1.007),
                    0.024,
                    IRON,
                )
    if not rear:
        trim(m, x, 0.111, 3.105, w, 1.578, GREYBRICK, 0.159)
        trim(m, x, 0.135, 10.049, w, 0.153, GREYBRICK, 0.158)


def entrance(m, x, g):
    # Deep silver three-storey portal and paired entrance doors.
    win(m, x, 3.827, 6.432, 10.243, 4, 5, DEEP, 0.238, (69, 94, 107))
    trim(m, x, 0.289, 6.19, 6.341, 0.079, DEEP, 0.094)
    for side in (-1, 1):
        trim(m, x + side * 3.581, 1.379, g - 0.248, 0.738, 11.724, ALLOY, 1.543)
        trim(m, x + side * 3.918, 1.356, g, 0.049, 11.258, PALE, 1.563)
        for j in range(5):
            trim(
                m,
                x + side * (3.244 + j * 0.16),
                1.403,
                3.642,
                0.027,
                11.22,
                STAIR,
                0.057,
            )
        win(m, x + side * 0.566, 3.881, 0.963, 2.061, 1, 1, STEEL, 0.376, SOFTGLASS)
        trim(m, x + side * 0.176, 0.437, 4.758, 0.051, 0.659, ALLOY, 0.091)
    trim(m, x, 1.428, 14.077, 7.941, 0.978, ALLOY, 1.526)
    for dx in np.arange(-3.681, 3.7, 0.412):
        trim(m, x + dx, 1.457, 14.137, 0.026, 0.879, IRON, 0.113)
    for j in range(3):
        strip(
            m,
            x,
            -0.549 - j * 0.421,
            g - 0.284,
            6.482,
            1.184,
            0.691 - j * 0.131,
            CONCRETE,
        )


def arena(m, p, q, g):
    for a, b, ry, height in [
        (-51, -44.614, 8.23, 16.264),
        (-44.614, -16.127, 8.073, 18.172),
        (-16.127, 8.17, 9.139, 17.634),
        (8.17, 43.76, 7.77, 18.132),
        (43.76, 50, 7.78, 16.306),
    ]:

        def level(x, y, ry=ry, height=height):
            return height - abs(y - ry) * (height - 13.714) / (
                ry if y < ry else 16.922 - ry
            )

        for front, back in [(-1, ry), (ry, 18)]:
            roof(
                m,
                slice_plan(p, a, front, b, back),
                g - 0.464,
                level,
                LOAM,
                SLATE,
                "brick",
            )
        strip(
            m,
            (max(a, -49.25) + min(b, 49.25)) / 2,
            -0.571,
            13.609,
            min(b, 49.25) - max(a, -49.23),
            1.252,
            0.158,
            INK,
        )
    for x in (-22.961, 14.633):
        for side in (-1, 1):
            roof(
                m,
                slice_plan(
                    p, min(x, x + side * 3.449), 3.02, max(x, x + side * 3.449), 12.978
                ),
                14.776,
                lambda i, j, x=x: 18.994 - abs(i - x) * 0.423,
                GREYBRICK,
                TILE,
                "brick",
            )
        entrance(m, x, g)
    for j, x in enumerate(
        (-39.059, -32.395, -13.512, -6.45, 1.705, 7.446, 22.449, 29.473, 36.554, 43.32)
    ):
        w = 6.237 if j not in (4, 5) else 4.766
        offices(m, x, w, j == 3)
        if j in (0, 2, 5, 7, 9):
            rain(m, x - w / 2 - 0.157, g, 13.651, STEEL)
        if j in (0, 1, 2, 3, 6):
            for i in range(7 if j != 3 else 3):
                shrub(
                    m,
                    x + 2.459 - i * 0.782,
                    1.128,
                    3.113,
                    0.547 + 0.089 * math.sin(i),
                    1.13 + 0.205 * math.cos(i),
                )
    trim(m, -1.669, 0.199, g - 0.312, 2.433, 10.542, SIDING, 0.331)
    for z in np.arange(3.652, 13.345, 1.048):
        trim(m, -1.669, 0.221, z, 2.377, 0.039, IRON, 0.074)
    win(m, -45.098, 6.653, 4.715, 6.712, 4, 5, DEEP, 0.172, DARK)
    for x in (-46.897, -45.122, -43.386):
        win(m, x, 4.387, 0.637, 1.681, 1, 1, STEEL, 0.131, DARK)
    frame(m, q[2], q[4])
    for x in np.linspace(-44.85, 44.85, 14):
        offices(m, x, 5.617, rear=True)
    m.angles.pop()
    for a, b in [(1, 2), (4, 0)]:
        frame(m, q[a], q[b])
        for x in (-4.897, 4.721):
            for z in (4.692, 8.595, 12.031):
                win(m, x, z, 4.943, 1.328, 5, 1, DEEP, 0.143, DARK)
        m.angles.pop()


BUILDERS = {"keep": keep, "arena": arena}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
