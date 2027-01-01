"""Rear range of 123 St Mary Street and service doors on Ascupart Street.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See ascupartyard.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap
from city_swift import locality
from city_westplots import frame, rod, roof, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/ascupartyard.json").read_bytes())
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


OXIDE = (152, 75, 51)
MAROON = (126, 65, 51)
BOARD = (162, 136, 119)
YELLOW = (223, 171, 56)
WASTE = (53, 97, 69)
GUARDS = (-5.773, -3.692, -1.79, 0.295, 2.386, 4.442, 6.478)
BINS = (3.975, 4.743, 5.541, 6.354, 7.135, 7.964)


def dish(m, x, z, r):
    rod(m, (x, -0.087, z - 0.201), (x, -0.456, z), 0.067, INK)
    a = np.linspace(0, math.tau, 13)
    for u, v in pairwise(a):
        m.poly(
            [
                (x, -0.39, z),
                (x + math.cos(u) * r, -0.47, z + math.sin(u) * r),
                (x + math.cos(v) * r, -0.47, z + math.sin(v) * r),
            ],
            GREY,
            "paint",
        )
    rod(m, (x, -0.471, z - r * 0.89), (x - 0.035, -0.682, z - 0.099), 0.038, INK)


def wheelie(m, x, d, g):
    strip(m, x, -d, g + 0.065, 0.591, 0.691, 0.931, WASTE)
    strip(m, x, -d, g + 0.968, 0.644, 0.749, 0.083, (74, 105, 71))
    strip(m, x, -d - 0.328, g + 0.898, 0.271, 0.057, 0.069, INK)
    for sign_ in (-1, 1):
        strip(m, x + sign_ * 0.267, -d + 0.268, g - 0.058, 0.106, 0.176, 0.205, BLACK)
    trim(m, x, d + 0.352, g + 0.654, 0.174, 0.081, LIGHT, 0.026)


def guard(m, x):
    a = (x - 0.743, -0.471, 5.075)
    b = (x - 0.743, -0.471, 5.817)
    c = (x - 0.63, -0.471, 5.939)
    d = (x + 0.63, -0.471, 5.939)
    e = (x + 0.743, -0.471, 5.817)
    f = (x + 0.743, -0.471, 5.075)
    for pt, nxt in zip((a, b, c, d, e), (b, c, d, e, f)):
        rod(m, pt, nxt, 0.053, YELLOW)


def court(m, p, q, g):
    roof(m, p, 4.79, 11.064, OXIDE, TILE, "brick")
    roof(m, slice_plan(p, x1=-6.9, y1=5.071), 11.064, 12.468, MAROON, TILE, "brick")
    # Boarded pediment over a former garage with remnants of painted artwork.
    trim(m, -9.814, 0.063, 11.044, 5.781, 1.407, MAROON, 0.114, "brick")
    trim(m, -9.798, 0.111, 12.359, 5.817, 0.115, INK, 0.178)
    for x, w in [(-10.515, 2.279), (-7.865, 0.978)]:
        trim(m, x, 0.111, 11.157, w, 1.057, BOARD, 0.118)
        win(m, x, 9.279, w, 0.903, 3 if w > 1.1 else 2, 1, LIGHT, 0.135, DARK)
    trim(m, -10.643, 0.176, 7.766, 3.873, 0.821, BOARD, 0.255)
    trim(m, -10.641, 0.243, 8.573, 4.015, 0.186, PALE, 0.348)
    trim(m, -11.173, 0.094, 4.99, 2.582, 2.767, (112, 83, 78), 0.128)
    for j in range(15):
        trim(m, -12.356 + 0.169 * j, 0.137, 5.188, 0.026, 2.498, SOOT, 0.065)
    for j in range(9):
        trim(
            m,
            -11.194 + 0.382 * math.cos(0.67 * j),
            0.151,
            6.023 + 0.283 * math.sin(0.67 * j),
            0.279,
            0.48,
            PALE if j % 2 else IRON,
            0.063,
        )
    trim(m, -9.378, 0.073, 4.969, 0.85, 2.823, BLACK, 0.079)
    trim(m, -7.597, 0.14, 5.162, 0.953, 2.428, LIGHT, 0.154)
    trim(m, -7.425, 0.171, 5.223, 0.562, 2.269, BOARD, 0.08)
    trim(m, -7.909, 0.171, 5.582, 0.257, 1.931, DARK, 0.075)
    dish(m, -8.96, 9.68, 0.208)
    dish(m, -6.708, 8.351, 0.349)
    # Lower return and six upper openings, measured relative to the door ends.
    trim(m, 2.87, 0.141, 10.353, 19.543, 0.665, LIGHT, 0.189)
    trim(m, 2.874, 0.168, 10.969, 19.576, 0.116, INK, 0.233)
    for x in (-3.711, -1.942, 1.667, 4.638, 7.779, 9.272):
        win(m, x, 8.963, 1.318, 1.384, 2, 1, ICE, 0.119, DARK)
        trim(m, x - 0.291, 0.176, 9.928, 0.662, 0.044, LIGHT, 0.113)
        trim(m, x, 0.169, 8.899, 1.401, 0.071, PALE, 0.163)
    for x, w in [
        (-5.756, 1.053),
        (-2.847, 2.199),
        (1.687, 1.271),
        (4.666, 1.349),
        (7.847, 1.312),
    ]:
        win(m, x, 6.27, w, 1.355, 3 if w > 2 else 2, 1, ICE, 0.114, DARK)
        trim(m, x, 0.156, 6.194, w + 0.129, 0.086, PALE, 0.187)
    strip(m, 0.846, -0.105, 7.878, 15.637, 0.047, 0.041, SOOT)
    dish(m, -2.56, 8.477, 0.25)
    trim(m, 9.041, 0.178, 7.98, 0.261, 0.154, LIGHT, 0.182)
    trim(m, 11.119, 0.152, 5.118, 0.261, 2.782, DUST, 0.177)
    for x in (10.89, 11.349):
        trim(m, x, 0.148, 5.148, 0.115, 2.083, CONCRETE, 0.164)
    for x in GUARDS:
        guard(m, x)
    for x in BINS:
        wheelie(m, x, 1.518, 5.136)
    strip(m, 6.369, -0.61, 5.067, 0.064, 0.072, 2.795, IRON)
    trim(m, 6.369, 0.702, 7.456, 0.792, 0.424, LIGHT, 0.143)
    trim(m, 6.147, 0.746, 7.513, 0.211, 0.269, BLUE, 0.071)
    sign(m, "P", 6.147, 0.772, 7.651, 0.142, 0.198, ICE)
    # Disabled bays end at the edge of the service lane.
    for x in np.arange(-8.8, 10.69, 2.752):
        for j in range(10):
            d = 0.498 + j * 0.49
            strip(m, x, -d, 5.155 - d * 0.018 - 0.0011 * x, 0.059, 0.496, 0.024, LIGHT)
    for j in range(6):
        strip(
            m, -7.13, -0.713 - j * 0.688, 5.159 - j * 0.017, 1.929, 0.059, 0.023, YELLOW
        )
    frame(m, q[1], q[2])
    trim(m, 0, 0.121, 10.354, 4.584, 0.673, LIGHT, 0.179)
    trim(m, 0, 0.143, 10.976, 4.572, 0.098, INK, 0.183)
    trim(m, -0.968, 0.119, 5.214, 0.964, 2.394, LIGHT, 0.151)
    trim(m, -0.968, 0.144, 5.297, 0.819, 2.218, (182, 180, 180), 0.092)
    sign(m, "2F", -0.73, 0.171, 7.387, 0.289, 0.134, NAVY)
    trim(m, -0.969, 0.199, 6.403, 0.249, 0.057, PALE, 0.089)
    trim(m, -0.973, 0.373, 5.043, 1.263, 0.171, CONCRETE, 0.453)
    win(m, -1.173, 9.013, 1.347, 1.341, 2, 1, LIGHT, 0.124, DARK)
    trim(m, 0.333, 0.127, 8.572, 0.229, 0.344, IRON, 0.172)
    trim(m, 0.429, 0.121, 7.975, 3.681, 0.034, INK, 0.062)
    m.angles.pop()


def shutterbay(m, p, q, g):
    roof(m, p, 4.862, 10.974, MAROON, TILE, "brick")
    trim(m, 0, 0.107, 10.908, 7.369, 0.082, SLATE, 0.142)
    for x in (-2.328, -0.429, 1.483, 2.872):
        w = 1.365 if x < 2 else 0.837
        win(m, x, 8.471, w, 1.336, 2, 1, LIGHT, 0.093, DARK)
        trim(m, x, 0.154, 9.352, w, 0.073, LIGHT, 0.108)
        trim(m, x, 0.149, 8.373, w + 0.078, 0.092, PALE, 0.177)
        trim(m, x, 0.055, 9.851, w + 0.139, 0.241, SOOT, 0.087, "brick")
    for x in (-1.975, 1.018, 2.655):
        win(m, x, 6.707, 1.12, 1.048, 1, 1, ICE, 0.115, DARK)
        trim(m, x, 0.138, 6.765, 1.081, 0.638, PALE, 0.062)
        trim(m, x, 0.152, 6.64, 1.198, 0.086, SLATE, 0.191)
    trim(m, -0.473, 0.16, 5.068, 1.326, 2.725, INK, 0.199)
    trim(m, -0.471, 0.197, 5.114, 1.219, 2.487, GREY, 0.096)
    for i in range(26):
        trim(m, -0.47, 0.222, 5.226 + 0.092 * i, 1.179, 0.043, IRON, 0.058)
    trim(m, -0.47, 0.327, 7.639, 1.663, 0.276, SLATE, 0.384)
    trim(m, -3.464, 0.167, 5.047, 0.089, 5.418, BLACK, 0.184)
    trim(m, -3.322, 0.128, 9.931, 0.043, 0.613, ICE, 0.145)
    trim(m, -3.328, 0.218, 10.261, 0.191, 0.224, SLATE, 0.258)
    trim(m, -0.163, 0.071, 8.063, 6.612, 0.041, SOOT, 0.112)
    strip(m, -3.045, 1.038, 10.808, 0.139, 0.142, 1.015, IRON)
    strip(m, -3.048, 1.021, 11.764, 0.284, 0.29, 0.09, INK)
    for x in (-2.83, 0.272):
        trim(m, x, 0.098, 5.218, 0.115, 0.306, MOSS, 0.16)
    frame(m, q[0], q[1])
    trim(m, 5.183, 0.103, 5.042, 1.013, 2.263, GREY, 0.119)
    m.angles.pop()


BUILDERS = {"court": court, "shutter": shutterbay}


def blockers():
    s = next(it["design"] for it in STUDY.values() if it["design"]["style"] == "court")
    _, mid, ax = locality(s)
    rail = [
        (x + offset, 0.484, 0.19)
        for x in GUARDS
        for offset in np.linspace(-0.741, 0.741, 7)
    ]
    bins = [(x, 1.518, 0.427) for x in BINS]
    return [
        (*map(float, mid + ax @ [x, -d]), r)
        for x, d, r in rail + bins + [(6.369, 0.61, 0.197)]
    ]


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
