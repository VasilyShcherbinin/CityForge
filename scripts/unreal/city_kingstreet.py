"""King Street housing and the Threefield Lane corner.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See kingstreet.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap, door, lamp, rain
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/kingstreet.json").read_bytes())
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


STOCK = (167, 139, 91)
SAND = (190, 159, 107)
WHITE = (226, 224, 214)
MINT = (131, 188, 164)
LEAF = (47, 103, 69)
WINE = (146, 46, 56)


def deck(m, x, width, z, y, colour, open_rail=False):
    # Guard panels sit behind the painted rails, alternating clear returns.
    trim(m, x, y, z, width, 0.157, WHITE, 0.16)
    trim(m, x, y, z + 1.104, width, 0.047, LIGHT, 0.081)
    count = max(2, round(width / 1.45))
    for j in range(count):
        u = x + width * ((j + 0.5) / count - 0.5)
        if not open_rail or j != count - 1:
            trim(
                m, u, y - 0.038, z + 0.218, width / count - 0.042, 0.651, colour, 0.059
            )
        trim(
            m, u - width / (count * 2), y + 0.024, z + 0.155, 0.038, 0.987, LIGHT, 0.068
        )
    trim(m, x + width / 2, y + 0.024, z + 0.155, 0.038, 0.987, LIGHT, 0.068)


def banding(m, w, base, dz, n, capz):
    for i in range(n):
        trim(m, 0, 0.075, base + i * dz, w + 0.008, 0.162, WHITE, 0.106)
    trim(m, 0, 0.096, capz - 0.948, w + 0.045, 0.933, WHITE, 0.137)
    for x in np.arange(-w / 2 + 1.533, w / 2, 2.912):
        trim(m, x, 0.101, capz - 0.932, 0.031, 0.921, IRON, 0.048)
    trim(m, 0, 0.118, capz - 0.036, w + 0.114, 0.092, INK, 0.248)


def tower(m, p, q, g):
    # Distinct EA plateaux, linked on the eastern stub, with recessed
    # corner loggias rather than balconies added beyond the survey ring.
    low = slice_plan(p, x0=5.516)
    high = slice_plan(p, x1=5.516)
    roof(m, low, 3.515, 14.698, STOCK, FELT, "brick")
    roof(m, high, 3.475, 6.292, STOCK, FELT, "brick")
    for x in (-7.289, 3.241):
        for v, t in [(-0.18, 1.177), (21.509, 22.81)]:
            high = high.difference(sh.box(x - 2.061, v, x + 2.061, t))
    roof(m, high, 6.283, 27.516, STOCK, FELT, "brick")
    strip(m, -2.024, 11.336, 26.615, 15.051, 22.711, 0.89, WHITE)
    strip(m, -2.416, 10.721, 27.469, 5.394, 4.754, 3.404, SOFT)
    strip(m, -2.416, 10.721, 30.841, 5.556, 4.927, 0.087, SLATE)
    for x in (-7.321, 3.343):
        for y in (4.465, 16.232):
            strip(m, x, y, 27.449, 0.631, 1.032, 1.392, WHITE)
            strip(m, x, y, 28.79, 0.784, 1.193, 0.166, TILE)
    strip(m, 15.587, -10.493, 14.586, 3.387, 3.721, 1.987, SOFT)
    strip(m, 15.587, -10.493, 16.534, 3.531, 3.822, 0.128, INK)
    for hand in (-1, 1):
        y = 0 if hand == -1 else 22.68
        w = frame(m, (-2.024 + hand * 7.534, y), (-2.024 - hand * 7.534, y))
        banding(m, w, 6.154, 2.552, 8, 27.516)
        for i in range(8):
            z = 6.191 + i * 2.552
            win(m, 0, z + 1.077, 5.134, 1.224, 4, 1, WHITE, 0.151, DARK)
            for side in (-1, 1):
                d = side * 5.263
                strip(m, d, 0.577, z, 4.214, 1.371, 0.173, LIGHT)
                win(
                    m,
                    d - 0.337 * side,
                    z + 0.412,
                    2.965,
                    1.712,
                    3,
                    1,
                    ICE,
                    -1.037,
                    DARK,
                )
                deck(m, d, 4.169, z, 0.121, PALE if hand < 0 else WINE, i % 3 == 1)
        if hand == -1:
            win(m, 0.24, 4.04, 2.121, 2.033, 2, 2, WHITE, 0.159, BLACK)
            strip(m, 0.2, -0.587, 6.139, 3.713, 1.448, 0.199, PALE)
            lamp(m, 0.29, 6.403)
            strip(m, 0.04, -0.692, 3.612, 4.26, 1.946, 0.366, ASH)
        else:
            door(m, 0, 3.842, BLUE)
        for x in [-5.199, 5.199]:
            win(m, x, 4.852, 2.614, 1.136, 3, 1, WHITE, 0.116, NEAR)
        m.angles.pop()
        x = 5.516 if hand < 0 else -9.56
        w = frame(m, (x, 11.34 + hand * 11.34), (x, 11.34 - hand * 11.34))
        banding(m, w, 6.154, 2.552, 8, 27.516)
        for j in range(9):
            z = 3.65 + j * 2.552
            win(m, -2.763, z + 1.085, 3.623, 1.173, 3, 1, WHITE, 0.138, NEAR)
            win(m, 4.313, z + 1.136, 1.555, 1.139, 2, 1, WHITE, 0.137, NAVY)
            for o in (0.316, 1.636):
                win(m, 1.302, z + o, 2.141, 0.547, 2, 1, WHITE, 0.131, NEAR)
            if j and hand < 0:
                deck(m, 10.124, 2.274, z, 0.158, WINE, j in (6, 8))
                win(m, 10.119, z + 1.267, 1.561, 1.011, 2, 1, WHITE, 0.126, DARK)
        rain(m, -8.251, 3.929, 26.596, IRON)
        m.angles.pop()
    # The drop between the tower and wing includes the lobby return.
    frame(m, (5.513, 0.004), (9.555, 0.004))
    banding(m, 4.034, 3.833, 2.507, 4, 14.698)
    for j in range(1, 4):
        win(m, 0, 4.905 + 2.507 * j, 2.432, 1.209, 3, 1, WHITE, 0.138, DARK)
    win(m, -0.371, 3.929, 1.134, 2.091, 1, 2, ICE, 0.137, NEAR)
    lamp(m, 0.584, 5.983)
    m.angles.pop()
    # Wing has a shorter run of galleries. End screen faces Bernard Street.
    for a, b in [
        ((9.574, -12.804), (24.352, -12.804)),
        (q[4], q[5]),
        (q[5], q[6]),
        (q[2], q[3]),
    ]:
        w = frame(m, a, b)
        banding(m, w, 3.833, 2.507, 4, 14.698)
        for i in range(4):
            z = 3.854 + i * 2.507
            for j, x in enumerate(
                np.linspace(-w / 2 + 2.118, w / 2 - 2.118, round(w / 4.265))
            ):
                if j % 2:
                    if i:
                        trim(m, x, 0.037, z + 0.163, 3.325, 2.364, NEAR, 0.075)
                        win(m, x, z + 0.539, 2.74, 1.789, 3, 1, WHITE, 0.119, DARK)
                        deck(m, x, 3.462, z, 0.533, MINT if j == 1 else WHITE, True)
                        strip(m, x, -0.219, z, 3.509, 0.612, 0.152, LIGHT)
                        strip(m, x, -0.219, z + 2.467, 3.509, 0.612, 0.137, LIGHT)
                    else:
                        door(m, x, 3.821, DARK)
                elif not i and not j:
                    trim(m, x, 0.063, 4.136, 2.922, 1.858, NEAR, 0.129)
                    for t in np.arange(-1.427, 1.46, 0.31):
                        trim(m, x + t, 0.141, 4.154, 0.079, 1.858, WHITE, 0.095)
                    for v in np.arange(4.136, 6.06, 0.317):
                        trim(m, x, 0.149, v, 2.923, 0.049, SOFT, 0.093)
                else:
                    win(m, x, z + 1.114, 2.494, 1.158, 2, 1, WHITE, 0.163, NAVY)
        rain(m, -w * 0.268, 3.883, 13.745)
        m.angles.pop()


def chandos(m, p, q, g):
    roof(m, p, g - 0.35, 14.617, SAND, TILE, "brick")
    a, b, c, d = [
        (x, y, 14.592)
        for x, y in [
            (-4.941, -0.187),
            (4.941, -0.187),
            (4.941, 18.731),
            (-4.941, 18.731),
        ]
    ]
    u = (-0.571, 3.114, 17.91)
    v = (-0.571, 13.982, 17.91)
    for pts in [[a, b, u], [b, c, v, u], [c, d, v], [d, a, u, v]]:
        m.poly(pts, SLATE, "paint")
    for v0, v1 in [(a, u), (b, u), (c, v), (d, v), (u, v)]:
        rod(m, v0, v1, 0.109, TILE)
    for j in range(4):
        w = frame(m, q[j], q[j + 1])
        trim(m, 0, 0.145, 14.416, w + 0.213, 0.173, INK, 0.237)
        trim(m, 0, 0.083, 3.514, w, 0.679, GREYBRICK, 0.166)
        if j in (0, 2):
            for i in range(4):
                z = 4.846 + i * 2.616
                row(m, -1.282 if j == 2 else -0.078, z, 1.891, 1.206, 2)
                if j == 0:
                    row(m, 3.415, z, 0.733, 1.084, 1)
            rain(m, 0.328 if j == 2 else -3.094, g, 14.426, INK)
        else:
            trim(m, 0, 0.069, 4.068, 5.363, 10.324, SOFT, 0.124)
            trim(m, 0, 0.127, 4.013, 1.537, 8.721, NEAR, 0.197)
            for u0, u1 in pairwise(np.linspace(0, math.pi, 13)):
                rod(
                    m,
                    (0.887 * math.cos(u0), -0.149, 12.616 + 0.945 * math.sin(u0)),
                    (0.887 * math.cos(u1), -0.149, 12.616 + 0.945 * math.sin(u1)),
                    0.129,
                    GREYBRICK,
                )
            for i in range(4):
                z = 4.612 + i * 2.598
                for x in [-7.338, -4.418, -1.868, 1.868, 4.418, 7.338]:
                    row(m, x, z, 1.213 if abs(x) < 3 else 1.591, 1.286, 2)
                if i:
                    win(m, 0, z, 1.028, 1.681, 1, 2, LIGHT, 0.222, NEAR)
            door(m, 0, 3.841, NAVY)
            strip(m, 0, -0.428, 6.252, 2.356, 1.029, 0.137, IRON)
            for x in [-2.884, 2.884]:
                rain(m, x, g, 14.364, INK)
        m.angles.pop()
    for j in range(5):
        shrub(m, -5.367, -2.637 - j * 0.702, g - 0.217, 0.659, 1.159 - 0.088 * (j % 2))


def threefield(m, p, q, g):
    roof(m, slice_plan(p, x1=-13.939), g - 0.348, 11.913, SAND, FELT, "brick")
    roof(
        m, slice_plan(p, x0=-13.939, y1=1.201), g - 0.349, 11.757, STOCK, FELT, "brick"
    )
    roof(m, slice_plan(p, x0=-13.939, y0=1.201), g - 0.349, 14.447, SAND, FELT, "brick")
    # Two exposed access decks against the inset brick upper range.
    for i in range(2):
        z = 6.389 + 2.657 * i
        deck(m, 0, 19.008, z, 0.168, MINT if not i else LEAF)
        strip(m, 0, -0.172, z + 0.058, 19.073, 0.379, 0.112, WHITE)
        for x in np.linspace(-9.36, 9.36, 6):
            strip(m, x, -0.076, z, 0.066, 0.125, 2.676, WHITE)
    for i in range(3):
        z = 3.777 + i * 2.659
        for j, x in enumerate([-7.409, -2.644, 2.154, 6.914]):
            door(m, x + 0.887, z + 0.171, NAVY if (i + j) % 3 else LEAF)
            win(m, x - 0.781, z + 1.483, 1.021, 0.779, 2, 1, WHITE, 0.14, DARK)
    strip(m, 0, -0.188, 11.667, 19.086, 0.647, 0.146, WHITE)
    frame(m, (-13.94, 1.201), (9.485, 1.201))
    for x in [-8.616, -2.957, 2.753, 8.219]:
        door(m, x + 0.937, 11.986, WHITE)
        win(m, x - 0.579, 12.633, 1.461, 1.027, 2, 1, WHITE, 0.153, DARK)
    trim(m, 0, 0.146, 13.83, 23.548, 0.584, WHITE, 0.211)
    m.angles.pop()
    frame(m, q[3], q[4])
    trim(m, 0, 0.097, 11.284, 7.783, 0.652, LIGHT, 0.131)
    for z, c in [(6.459, MINT), (9.148, LEAF)]:
        win(m, 2.305, z + 0.169, 2.49, 2.121, 2, 1, WHITE, 0.176, NEAR)
        trim(m, 2.305, 0.209, z + 0.139, 2.498, 1.032, c, 0.105)
        trim(m, 2.294, 0.227, z + 0.134, 0.075, 2.104, WHITE, 0.117)
    win(m, 2.272, 3.924, 2.467, 2.326, 2, 1, PALE, 0.176, DARK)
    strip(m, 2.166, -0.436, 6.19, 2.78, 1.124, 0.158, NEAR)
    board(m, 0.294, 5.279, 1.025, 0.248, WHITE)
    sign(m, "28 TO 50", 0.294, 0.262, 5.409, 0.969, 0.123, INK)
    m.angles.pop()
    frame(m, q[7], q[0])
    trim(m, 0, 0.144, 13.817, 23.654, 0.633, WHITE, 0.193)
    for j in range(4):
        for x in np.linspace(-9.072, 9.072, 4):
            row(m, x, 4.641 + j * 2.592, 2.516, 1.319)
            row(m, x + 2.013, 4.968 + j * 2.592, 0.907, 0.911, 1)
    for x in [-6.214, 5.86]:
        rain(m, x, 3.671, 13.846)
    m.angles.pop()
    # Low masonry boundary and planting. Break at pedestrian approach.
    for lo, hi in [(-15.923, -9.53), (-7.991, 9.261)]:
        m.box((lo + hi) / 2, -7.392, 3.37, hi - lo, 0.168, 1.611, GREYBRICK, "brick")
        for x in np.linspace(lo, hi, 1 + round((hi - lo) / 3.186)):
            m.box(x, -7.443, 3.319, 0.331, 0.314, 1.718, GREYBRICK, "brick")
        strip(m, (lo + hi) / 2, -7.422, 4.952, hi - lo + 0.169, 0.276, 0.082, STOCK)
    m.box(-15.919, -4.868, 3.383, 0.174, 5.152, 1.608, GREYBRICK, "brick")
    trim(m, -14.326, 7.513, 4.531, 1.641, 0.238, LIGHT, 0.143)
    sign(m, "CHANDOS STREET", -14.326, 7.608, 4.65, 1.573, 0.136, BLACK)
    # Dated one-way sign as viewed from Chandos. Blue disc and white arrow.
    x = -13.73
    y = -7.951
    rod(m, (x, y, 3.294), (x, y, 6.982), 0.072, BLACK)
    rod(m, (x, y + 0.069, 6.213), (x, y - 0.063, 6.213), 0.404, BLUE, 22)
    trim(m, x, -y + 0.104, 6.168, 0.528, 0.085, WHITE, 0.082)
    for dy in [-0.18, 0.18]:
        rod(
            m,
            (x + 0.29, y - 0.089, 6.213),
            (x + 0.118, y - 0.089, 6.213 + dy),
            0.053,
            WHITE,
        )
    for idx, x in enumerate(
        [-14.3, -12.7, -11.291, -5.44, -4.12, -1.913, 0.119, 1.833, 3.145, 4.466, 5.884]
    ):
        shrub(m, x, 6.161, 3.558, 0.752 + 0.099 * (idx % 3), 1.266 + 0.437 * (idx % 4))


def garage_bay(m, x, z, w, h, c):
    trim(m, x, 0.072, z - 0.139, w + 0.109, h + 0.202, NEAR, 0.114)
    trim(m, x, 0.102, z - 0.127, w, h + 0.13, c, 0.082)
    for t in np.linspace(0.22, h - 0.183, 8):
        trim(m, x, 0.141, z + t, w - 0.033, 0.017, PALE, 0.034)
    trim(m, x, 0.161, z + 0.973, 0.234, 0.071, INK, 0.059)


def crescent(m, p, q, g):
    roof(m, p, 3.093, 5.979, GREYBRICK, FELT, "brick")
    for j in range(len(q) - 1):
        w = frame(m, q[j], q[j + 1])
        trim(m, 0, 0.082, 5.783, w + 0.036, 0.191, LIGHT, 0.121)
        trim(m, 0, 0.098, 5.952, w + 0.045, 0.066, TILE, 0.166)
        if j < 9:
            n = 4 if j == 8 else 1
            for i in range(n):
                x = w * ((i + 0.5) / n - 0.5)
                garage_bay(
                    m,
                    x,
                    3.59,
                    min(w / n - 0.235, 2.89),
                    2.131,
                    ICE if (i + j) % 4 else PALE,
                )
        elif j == 12:
            board(m, 0.41, 5.27, 1.092, 0.203, LIGHT)
        elif j in (10, 14, 16):
            rain(m, 0.407, 3.601, 5.832)
        m.angles.pop()
    for i, (x, y) in enumerate(
        [
            (21.556, -5.692),
            (20.887, -4.44),
            (3.456, 6.464),
            (5.018, 6.347),
            (6.336, 6.056),
        ]
    ):
        shrub(m, x, -y, 3.311, 0.777, 1.024 + 0.312 * (i % 3))


def four(m, p, q, g):
    roof(m, p, 3.21, 5.739, GREYBRICK, FELT, "brick")
    w = frame(m, q[2], q[3])
    trim(m, 0, 0.112, 5.603, w + 0.136, 0.174, WHITE, 0.159)
    trim(m, 0, 0.13, 5.732, w + 0.156, 0.057, INK, 0.18)
    for i, x in enumerate(np.linspace(-4.322, 4.322, 4)):
        garage_bay(m, x, 3.647, 2.663, 1.913, WHITE if i else LIGHT)
    m.angles.pop()
    for x, y in GARAGE_POSTS:
        rod(m, (x, y, 3.392), (x, y, 4.639), 0.066, INK)
        rod(m, (x, y, 4.567), (x, y, 4.654), 0.074, NEAR)
    shrub(m, -3.274, -10.934, g - 0.272, 0.431, 1.276)


GARAGE_POSTS = [(-3.499, -0.651), (-4.562, -0.681), (-5.623, -0.71)]
BUILDERS = {
    "canute": tower,
    "chandos": chandos,
    "threefield": threefield,
    "crescent": crescent,
    "four": four,
}


def blockers():
    pts = []
    for item in STUDY.values():
        s = item["design"]
        _, mid, ax = locality(s)
        local = []
        if s["style"] == "threefield":
            for lo, hi in [(-15.923, -9.53), (-7.991, 9.261)]:
                local.extend((x, -7.4, 0.369) for x in np.arange(lo, hi + 0.091, 0.372))
            local.extend((-15.919, y, 0.369) for y in np.arange(-7.387, -2.298, 0.37))
            local.append((-13.73, -7.951, 0.306))
        if s["style"] == "four":
            local.extend((x, y, 0.298) for x, y in GARAGE_POSTS)
        pts.extend((*(mid + ax @ np.array([x, y])), r) for x, y, r in local)
    return pts


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
