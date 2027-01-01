"""Old Bond Store at Back of the Walls and H&T on East Street.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See bond.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap, lamp, rain
from city_swift import locality
from city_westplots import frame, rod, roof, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/bond.json").read_bytes())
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


CLAY = (164, 76, 47)
BLACKBRICK = (58, 56, 54)
TIMBER = (83, 64, 51)
SILVER = (188, 188, 175)
TAR = (56, 56, 56)
DUSTY = (161, 135, 118)
IVORY = (230, 223, 200)
CERULEAN = (38, 65, 133)
RUBY = (208, 41, 49)
LETTER = (229, 226, 219)
CHALK = (200, 191, 173)


def radial(m, x, z, r, h, t, depth, n=18):
    # Individual projecting voussoirs on the half-round door and window arches.
    for j in range(n):
        a = math.pi * (j + 0.019) / n
        b = math.pi * (j + 0.981) / n

        def point(theta, extra):
            return (
                x + (r + extra) * math.cos(theta),
                -depth,
                z + (h + extra) * math.sin(theta),
            )

        ring = [point(a, 0), point(a, t), point(b, t), point(b, 0)]
        back = [(u, -0.029, v) for u, _, v in ring]
        c = tuple(k + 5 * ((j * 3) % 5) for k in BLACKBRICK)
        m.poly(ring, c, "brick")
        for i in range(4):
            m.poly([back[i - 1], back[i], ring[i], ring[i - 1]], TAR, "brick")
        m.poly([(x, -0.112, z), point(a, 0), point(b, 0)], DARK, "paint")


def arch(m, x, bot, z, r, edge, upper=False):
    radial(m, x, z, r, r, edge, 0.251)
    trim(m, x, 0.117, bot, 2 * r, z - bot + 0.056, TAR, 0.163)
    n = 16
    for j in range(n):
        dx = (j - (n - 1) / 2) * 2 * r / n
        top = z + math.sqrt(r * r - dx * dx)
        c = tuple(t + (j * 7 % 13) for t in (TAR if upper else TIMBER))
        trim(m, x + dx, 0.268, bot, r * 2 / n - 0.012, top - bot, c, 0.114)
    for side in (-1, 1):
        trim(
            m,
            x + side * (r + edge / 2),
            0.248,
            bot,
            edge,
            z - bot,
            BLACKBRICK,
            0.263,
            "brick",
        )
        trim(
            m,
            x + side * (r + edge / 2),
            0.292,
            z - 0.106,
            edge + 0.091,
            0.173,
            NEAR,
            0.323,
        )
        for step in (0.181, min(0.765, z - bot - 0.118)):
            trim(
                m,
                x + side * r * 0.58,
                0.315,
                bot + step,
                0.724 * r,
                0.085,
                BLACK,
                0.105,
            )
            for j in (1, 2, 3):
                trim(
                    m,
                    x + side * r * (0.237 + j * 0.158),
                    0.34,
                    bot + step + 0.012,
                    0.058,
                    0.057,
                    DUST,
                    0.043,
                )
    trim(m, x, 0.298, bot, 0.052, z - bot + r - 0.098, BLACK, 0.095)


def bars(m, x, z, w, h, top):
    win(m, x, z, w, h, 2, 1, ICE, 0.145, INK)
    for dx in np.linspace(-w * 0.45, w * 0.45, 11):
        extra = 0.29 * math.sqrt(max(1 - (dx * 2 / w) ** 2, 0)) if top else 0.044
        trim(m, x + dx, 0.247, z, 0.039, h + extra, ICE, 0.106)
    trim(m, x, 0.263, z + 0.421, w, 0.049, ICE, 0.087)
    trim(m, x, 0.269, z - 0.146, w + 0.193, 0.152, BLACKBRICK, 0.312, "brick")
    if top:
        radial(m, x, z + h, w / 2, 0.291, 0.214, 0.191)
    else:
        trim(m, x, 0.248, z + h, w + 0.231, 0.191, ICE, 0.344)


def bond(m, p, q, g):
    # The obscured rear stair and the tall brick store share an OSM identifier.
    back = slice_plan(p, x1=-3.058, y0=17.648)
    roof(m, back, g - 0.219, 10.159, CLAY, SLATE, "brick")
    main = p - back
    for a, b in [(-8, -0.474), (-0.474, 7)]:
        roof(
            m,
            slice_plan(main, x0=a, x1=b),
            g - 0.354,
            lambda x, y: 13.432 - 0.553 * abs(x + 0.474),
            CLAY,
            TAR,
            "brick",
        )

    # Dark joints in the slate and the white barge boards.
    def level(x):
        return 13.432 - 0.553 * abs(x + 0.474)

    for x in np.arange(-5.357, 5.35, 0.271):
        strip(m, x, 8.867, level(x) + 0.013, 0.051, 17.77, 0.028, NEAR)
    for a, b in [(-5.667, -0.474), (-0.474, 5.721)]:
        rod(
            m, (a, -0.25, level(a) + 0.063), (b, -0.25, level(b) + 0.063), 0.123, ICE, 6
        )
        rod(
            m, (a, -0.26, level(a) + 0.211), (b, -0.26, level(b) + 0.211), 0.052, TAR, 6
        )
    rod(m, (-0.474, -0.283, 13.524), (-0.474, -0.283, 14.071), 0.041, BLACK)
    lamp(m, -0.451, 12.482)
    strip(m, -0.47, -0.351, 12.214, 0.156, 0.125, 0.244, IRON)
    for side in (-1, 1):
        for i in range(14):
            trim(
                m,
                side * 5.204,
                0.082,
                5.891 + i * 0.303,
                0.537 if i % 2 else 0.393,
                0.298,
                BLACKBRICK,
                0.149,
                "brick",
            )
    trim(m, 0, 0.102, 5.467, 10.962, 1.172, BLACKBRICK, 0.178, "brick")
    arch(m, -0.246, 5.997, 6.798, 1.289, 0.333)
    arch(m, -0.291, 8.681, 10.415, 0.938, 0.277, True)
    trim(m, -0.291, 0.291, 8.542, 2.281, 0.134, BLACKBRICK, 0.332)
    for i, ch in enumerate("HARDWICKES"):
        theta = 1.047 - i * 0.232
        sign(
            m,
            ch,
            -0.291 + math.sin(theta) * 1.084,
            0.302,
            10.415 + math.cos(theta) * 1.084,
            0.19,
            0.144,
            ICE,
        )
    trim(m, -0.246, 0.336, 8.016, 0.49, 0.528, BLACK, 0.172)
    for j, word in enumerate(("OLD", "BOND", "STORE")):
        sign(m, word, -0.246, 0.358, 8.443 - 0.146 * j, 0.429, 0.092, ICE)
    bars(m, -3.47, 6.875, 1.384, 1.03, False)
    bars(m, -3.51, 9.462, 1.786, 0.683, True)
    bars(m, 2.894, 9.48, 1.809, 0.68, True)
    frame(m, q[1], q[2])
    trim(m, 0, 0.067, 5.603, 21.143, 0.998, BLACKBRICK, 0.098, "brick")
    trim(m, 0, 0.154, 10.083, 21.167, 0.147, INK, 0.267)
    rain(m, -8.781, g, 10.153, INK)
    bars(m, -5.314, 6.978, 1.375, 1.133, False)
    arch(m, -1.689, 6.015, 8.127, 1.332, 0.094)
    for x in (-7.863, -4.587, 0.274, 4.888, 8.614):
        lamp(m, x, 9.957)
    m.angles.pop()
    # Gate shown half open between the store and the Saxongate return.
    frame(m, (5.421, 0.232), (7.169, 1.111))
    for z in (6.181, 7.648):
        trim(m, 0, 0.061, z, 1.988, 0.058, INK, 0.081)
    for x in np.arange(-0.954, 0.981, 0.142):
        trim(m, x, 0.076, 6.042, 0.037, 1.847, BLACK, 0.06)
        m.poly(
            [
                (x - 0.071, -0.087, 7.835),
                (x + 0.065, -0.087, 7.835),
                (x, -0.087, 8.057),
            ],
            INK,
            "paint",
        )
    m.angles.pop()


def case(m, a, b, g, legend):
    w = frame(m, a, b)
    trim(m, 0, 0.066, g - 0.274, w, 0.733, CHALK, 0.167)
    trim(m, 0, 0.075, g + 0.422, w, 0.352, CERULEAN, 0.166)
    sign(m, legend, 0, 0.098, g + 0.601, w * 0.92, 0.141, LETTER)
    trim(m, 0, 0.076, g + 0.785, w, 1.343, (57, 73, 79), 0.141, "glass")
    trim(m, 0, 0.141, g + 0.778, w, 0.139, IVORY, 0.32)
    trim(m, 0, 0.121, g + 2.143, w, 0.156, IVORY, 0.362)
    count = max(2, round(w / 0.597))
    for i in range(count):
        x = (i - (count - 1) / 2) * w / count
        trim(m, x, 0.151, g + 0.921, 0.493, 0.183, IVORY if i % 2 else INK, 0.119)
        for u in (-0.113, 0, 0.113):
            trim(m, x + u, 0.184, g + 0.971, 0.075, 0.043, GOLD, 0.045)
        if i % 3 != 0:
            trim(m, x, 0.117, g + 1.303, 0.476, 0.536, IVORY, 0.103)
            for j in range(4):
                trim(
                    m,
                    x,
                    0.132,
                    g + 1.353 + j * 0.131,
                    0.396,
                    0.089,
                    GREY if j % 2 else GREYBRICK,
                    0.049,
                )
    m.angles.pop()


def pawn(m, p, q, g):
    # Recess the entire street-level display under the retained-width upper floor.
    roof(m, slice_plan(p, y0=1.186), g - 0.341, 12.262, (127, 94, 72), TILE, "brick")
    roof(m, slice_plan(p, y1=1.186), g + 2.336, 12.262, (127, 94, 72), TILE, "brick")
    for x in (-1.718, 1.718):
        win(m, x, g + 3.84, 2.926, 1.847, 3, 2, LIGHT, 0.294, DARK)
        trim(m, x, 0.359, g + 3.733, 3.087, 0.112, ICE, 0.372)
    trim(m, 0, 0.479, 12.119, 6.896, 0.145, SLATE, 0.509)
    trim(m, 0, 0.534, g + 3.275, 6.886, 0.192, ICE, 0.589)
    strip(m, 0, 0.381, g + 2.293, 6.859, 1.769, 0.135, ICE)
    strip(m, 0, 0.178, g - 0.213, 6.871, 2.033, 0.183, NEAR)
    for x in (-3.328, 3.353):
        trim(m, x, 0.116, g - 0.263, 0.259, 2.865, CERULEAN, 1.473)
    trim(m, 0, 0.443, g + 2.393, 6.891, 0.852, CERULEAN, 0.78)
    sign(m, "H&T Pawnbrokers", 0, 0.474, g + 2.909, 5.419, 0.486, ICE)
    trim(m, 0.576, 0.477, g + 2.591, 4.065, 0.053, RUBY, 0.059)
    trim(m, -2.151, 0.477, g + 2.591, 1.276, 0.054, ICE, 0.059)
    for x in (1.61, 2.437):
        strip(m, x, 0.31, g + 2.281, 0.213, 0.234, 0.121, IVORY)
    case(m, (-3.225, -0.126), (0.61, -0.126), g, "PAYDAY ADVANCES     WE BUY GOLD")
    case(m, (0.61, -0.126), (1.551, 1.172), g, "CHEQUE CASHING")
    win(m, 2.33, g + 0.05, 1.727, 2.172, 2, 1, IRON, -1.064, DARK)
    trim(m, 2.714, -1.011, g + 0.878, 0.066, 0.672, PALE, 0.127)
    strip(m, 3.095, 0.503, g + 0.594, 0.24, 0.685, 1.243, CHALK)
    for j in range(6):
        strip(m, 2.959, 0.52, g + 0.826 + j * 0.126, 0.04, 0.531, 0.043, NEAR)
    strip(m, 2.815, -0.361, g - 0.071, 0.847, 0.32, 1.127, LETTER)
    strip(m, 2.815, -0.358, g - 0.116, 0.912, 0.418, 0.147, INK)
    for j, t in enumerate(("BUSINESS", "LOANS")):
        sign(m, t, 2.816, 0.531, g + 0.896 - 0.127 * j, 0.741, 0.115, RUBY)
    # Retain the projecting old survey placard on both sides.
    for a, b in [
        ((-3.051, -1.32), (-3.051, -0.423)),
        ((-3.051, -0.423), (-3.051, -1.32)),
    ]:
        frame(m, a, b)
        trim(m, 0, 0.062, g + 2.517, 0.901, 0.655, CERULEAN, 0.11)
        sign(m, "H&T", 0, 0.094, g + 2.839, 0.81, 0.293, ICE)
        m.angles.pop()


BUILDERS = {"bond": bond, "pawn": pawn}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
