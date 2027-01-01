"""Park elevations at South Front, Cossack Green and Kingsway.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See southfront.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap, door
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/southfront.json").read_bytes())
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


WARM = (130, 76, 60)
BROWN = (71, 43, 39)
CLAY = (183, 78, 45)
DIN = (103, 120, 130)
COBALT = (34, 95, 156)
STOCK = (170, 124, 82)
JADE = (41, 82, 68)


def dormer(m, x):
    strip(m, x, 0.981, 14.21, 1.682, 2.27, 1.821, NEAR)
    strip(m, x, 0.992, 16.022, 1.864, 2.443, 0.137, TILE)
    win(m, x, 14.61, 1.396, 1.19, 2, 1, LIGHT, 0.204, NAVY)
    trim(m, x, 0.219, 14.48, 1.56, 0.106, ICE, 0.152)


def passage(m):
    # The soffit is high enough for a van. Radiused shoulders on
    # each side of the opening carry a shallow fan of cream blocks.
    h = 10.84

    def arc(t):
        return 8 + 2.9 * np.cos(t), 9.44 + 1.28 * np.sin(t)

    for t in np.arange(14):
        a = t * np.pi / 14
        b = (t + 1) * np.pi / 14
        x, z = arc(a)
        u, v = arc(b)
        m.poly([(x, 0, z), (u, 0, v), (u, 0, h), (x, 0, h)], WARM, "brick")
        m.poly(
            [(x, 11.19, z), (u, 11.19, v), (u, 11.19, h), (x, 11.19, h)], WARM, "brick"
        )
        m.poly([(x, 0, z), (x, 11.19, z), (u, 11.19, v), (u, 0, v)], DUST, "paint")
        m.poly(
            [
                (x, -0.151, z),
                (u, -0.151, v),
                (u + 0.21 * np.cos(b), -0.151, v + 0.254 * np.sin(b)),
                (x + 0.21 * np.cos(a), -0.151, z + 0.254 * np.sin(a)),
            ],
            LIGHT if t % 2 else SOFT,
            "paint",
        )
    for x in (5, 11):
        trim(m, x, 0.16, 5.06, 0.238, 4.435, SOFT, 0.253)
    for y in (2.0, 7.7):
        strip(m, 8, y, 10.58, 1.18, 0.23, 0.053, ICE)


def front(m, p, q, g):
    # Keep the gateway physically open and separated from the pedestrian gap.
    # Low paving in the through passage, adjacent path and recessed approach.
    for a, b, c, d, z in [
        (26.53, 29.19, -0.012, 11.09, 5.341),
        (56.32, 68.86, -0.012, 3.914, 4.818),
        (5.1, 10.9, -0.012, 11.57, 5.413),
    ]:
        strip(m, (a + b) * 0.5, (c + d) * 0.5, z - 0.163, b - a, d - c, 0.163, CONCRETE)
    west = p.intersection(sh.box(-70, -1, 26.53, 22))
    east = p.intersection(sh.box(29.19, -1, 70, 26)).difference(
        sh.box(56.32, -1, 70, 3.914)
    )
    for a, b, z in [(-70, 5.1, g - 0.48), (5.1, 10.9, 10.84), (10.9, 26.53, g - 0.48)]:
        for y, t in [(-1, 4.88), (4.88, 11.15)]:
            roof(
                m,
                slice_plan(west, a, y, b, t),
                z,
                lambda x, v: 17.66 - 0.834 * abs(v - 4.88),
                WARM,
                SLATE,
                "brick",
            )
    for c in (-56.0, 20.2):
        for a, b in [(c - 6, c), (c, c + 6)]:
            roof(
                m,
                slice_plan(west, a, 11.15, b, 24),
                g - 0.43,
                lambda x, v, c=c: 17.57 - 0.608 * abs(x - c),
                WARM,
                SLATE,
                "brick",
            )
    for a, b in [(-51.31, 15.08), (-68.86, -60.75), (25.71, 26.53)]:
        roof(m, slice_plan(west, a, 11.15, b, 21), g - 0.44, 12.4, WARM, SLATE, "brick")
    # Top hung attic dormers interrupt the mansard at the same pitch as the
    # alternating pairs of windows in the masonry below.
    for j, x in enumerate(np.linspace(-67.22, 24.95, 32)):
        if j % 4 != 1:
            dormer(m, x)
        if 4.4 < x < 11.658:
            continue
        if j % 4 == 2:
            for d in (-1, 1):
                trim(
                    m,
                    x + d * 1.199,
                    0.104,
                    g - 0.385,
                    0.181,
                    8.383,
                    SOOT,
                    0.16,
                    "brick",
                )
        for level in range(3):
            z = g + 0.46 + level * 2.652
            if not level and j in [2, 10, 18, 30]:
                door(m, x, g - 0.19, BROWN)
                trim(m, x, 0.415, g + 2, 2.12, 0.233, DUST, 0.843)
            else:
                win(m, x, z, 1.508 if j % 2 else 1.346, 1.531, 2, 2, BROWN, 0.141, NAVY)
                trim(m, x, 0.193, z - 0.09, 1.722, 0.107, SOFT, 0.17)
                trim(m, x, 0.086, z + 1.553, 1.692, 0.175, BUFF, 0.14, "brick")
    for a, b in [(-68.82, 5.05), (10.94, 26.5)]:
        trim(m, (a + b) / 2, 0.123, 8.026, b - a, 0.104, BUFF, 0.2)
    trim(m, -21.15, 0.179, 13.512, 95.282, 0.218, BROWN, 0.293)
    passage(m)
    for y, t in [(-1, 5.12), (5.12, 11.08)]:
        roof(
            m,
            slice_plan(east, 29, y, 59.94, t),
            4.67,
            lambda x, v: 16.51 - 0.764 * abs(v - 5.12),
            STOCK,
            TILE,
            "brick",
        )
    for a, b in [(59.94, 64.4), (64.4, 70)]:
        roof(
            m,
            slice_plan(east, a, -1, b, 26),
            4.42,
            lambda x, v: 19.15 - 0.699 * abs(x - 64.4),
            STOCK,
            TILE,
            "brick",
        )
    for x in np.linspace(30.75, 54.95, 9):
        for level in range(3):
            win(m, x, 5.62 + level * 2.682, 1.263, 1.335, 2, 1, BROWN, 0.147, NAVY)
    frame(m, (68.84, 3.914), q[0])
    for j, x in enumerate([-8.18, -6.41, -3.22, 1.22, 3.5, 7.31]):
        for level in range(4):
            bay = level in (1, 2) and j in (2, 5)
            width = 1.838 if j in (2, 5) else 1.091
            z = 5.515 + 2.77 * level
            if bay:
                trim(m, x, 0.325, z - 0.219, width + 0.24, 2.209, BROWN, 0.593)
            win(m, x, z, width, 1.728, 1, 2, BROWN, 0.669 if bay else 0.174, NAVY)
            trim(
                m,
                x,
                0.673 if bay else 0.194,
                z - 0.11,
                width + 0.101,
                0.128,
                STOCK,
                0.188,
            )
    # Shelter on Kingsway with a half-round translucent roof, short side
    # panels and a row of posts. The existing bus route remains clear.
    for x in (-1.63, -0.248, 1.13, 2.508):
        strip(m, x, -1.13, 4.41, 0.073, 0.074, 2.72, JADE)
    for x in (-1.63, 2.508):
        strip(m, x, -2.503, 4.41, 0.067, 0.067, 2.72, JADE)
    m.box(0.439, -1.148, 4.817, 4.139, 0.043, 2.228, (126, 150, 147), "glass")
    for t in range(7):

        def point(x, i):
            return (
                x,
                -1.82 + 0.741 * np.cos(i * math.pi / 7),
                7.09 + 0.416 * np.sin(i * math.pi / 7),
            )

        m.poly(
            [
                point(-1.704, t),
                point(2.569, t),
                point(2.569, t + 1),
                point(-1.704, t + 1),
            ],
            DIN,
            "paint",
        )
        for x in (-1.702, 2.57):
            rod(m, point(x, t), point(x, t + 1), 0.037, JADE)
    for x in np.arange(-9.34, -2.61, 0.72):
        shrub(m, x, 0.952, 4.86, 0.519, 0.847)
    for x in np.arange(-9.65, -2.41, 0.172):
        strip(m, x, -1.74, 4.59, 0.036, 0.037, 1.482, INK)
    strip(m, -6.05, -1.74, 5.986, 7.2, 0.049, 0.049, INK)
    m.angles.pop()
    frame(m, (56.32, 3.914), (68.84, 3.914))
    for x in (-4.88, -1.751, 1.403, 4.48):
        for level in range(3 if x < -3 else 4):
            win(m, x, 5.625 + 2.646 * level, 1.222, 1.318, 2, 1, BROWN, 0.14, DARK)
    m.angles.pop()
    for a, b in [(0, 1), (4, 5), (8, 9), (6, 7)]:
        w = frame(m, q[a], q[b])
        for x in np.linspace(-w / 2 + 1.438, w / 2 - 1.438, round(w / 3)):
            for level in range(3):
                win(m, x, 6 + level * 2.69, 1.4, 1.326, 2, 1, BROWN, 0.159, DARK)
        m.angles.pop()


def veranda(m, x, z, w, d=1.012):
    trim(m, x, d, z, w, 0.146, PALE, d * 2 + 0.051)
    trim(
        m, x, d * 2 - 0.04, z + 0.167, w - 0.079, 0.746, (114, 142, 169), 0.095, "glass"
    )
    for i in (-1, 1):
        strip(m, x + i * (w * 0.5 - 0.067), -d, z + 0.136, 0.073, d * 2, 0.871, DIN)
    for j in np.linspace(x - w * 0.5, x + w * 0.5, 4):
        trim(m, j, d * 2 - 0.028, z + 0.143, 0.059, 0.961, PALE, 0.078)
    trim(m, x, d * 2 - 0.039, z + 1.06, w, 0.055, IRON, 0.088)


def sculpture(m):
    # Interlocking inclined hoops above the terrace plinth.
    for index in range(6):
        phase = index * math.pi / 6

        def axis(phi, phase=phase):
            return np.array(
                [
                    -27.55 + 1.29 * math.cos(phi) * math.cos(phase),
                    15.41 + 1.29 * math.cos(phi) * math.sin(phase),
                    8.46 + 1.29 * math.sin(phi),
                ]
            )

        for j in range(18):
            t = math.tau / 18
            rod(m, axis(t * j), axis(t * (j + 1)), 0.044, IRON)
    strip(m, -27.55, 15.41, 7.146, 1.227, 1.227, 0.17, NEAR)


def park(m, p, q, g):
    # Brick parking podium and open terrace. Divide the upper wings at
    # measured steps and keep the sight line through the inner garden.
    roof(m, p, g - 0.327, 7.166, WARM, CONCRETE, "brick")
    for lo, hi, a, b, top, c in [
        (-31, 2, -1, 1.18, 7.792, WARM),
        (-31, 2, 1.18, 4.61, 18.592, CLAY),
        (-31, -17.32, 4.61, 12.08, 18.592, CLAY),
        (-17.32, 2, 4.61, 12.08, 21.82, ICE),
        (-17.32, -2.42, 12.08, 16.55, 21.442, ICE),
        (-12.29, -2.42, 16.55, 28.73, 21.442, CLAY),
        (-20.64, -12.29, 16.55, 25.118, 15.487, ICE),
        (-12.29, -2.42, 28.73, 39.39, 18.431, CLAY),
        (-12.29, 17.37, 39.39, 45, 15.741, STOCK),
        (3.19, 14.03, 27.8, 39.39, 18.734, STOCK),
        (14.03, 17.31, 27.82, 39.39, 10.421, GREY),
        (2, 30, 1.18, 15.48, 14.222, STOCK),
    ]:
        shape = slice_plan(p, lo, a, hi, b)
        roof(
            m,
            shape,
            7.152,
            top,
            c,
            IRON,
            "brick" if c in [CLAY, WARM, STOCK] else "paint",
        )
    strip(m, -18.51, 15.583, 7.166, 2.56, 2.319, 15.02, COBALT)
    strip(m, -17.47, 14.483, 19.453, 4.13, 3.221, 2.768, ICE)
    strip(m, 14.3, 7.662, 14.214, 2.006, 11.482, 2.465, TILE)
    # East face with a line of cream openings continuing round the corner.
    frame(m, (-29.5, 1.18), (2, 1.18))
    for x in np.linspace(-14.13, 13.87, 10):
        for z in (8.22, 11.08, 13.99, 16.812):
            win(m, x, z, 2.379, 1.327, 3, 1, ICE, 0.14, NAVY)
    trim(m, 0, 0.148, 18.24, 31.6, 0.29, PALE, 0.248)
    m.angles.pop()
    frame(m, (2, 1.18), (29.5, 1.18))
    for x in np.linspace(-12.01, 12.01, 9):
        for z in (8.22, 11.08):
            win(m, x, z, 1.463, 1.387, 2, 1, ICE, 0.132, DARK)
    m.angles.pop()
    # Park corner, blue stack and three projecting decks.
    frame(m, (-29.57, 12.08), (-29.57, 1.18))
    trim(m, 0.421, 0.084, 9.176, 1.563, 9.242, COBALT, 0.26)
    for z in (8.14, 11.05, 13.947, 16.736):
        for x in (-3.52, 3.662):
            win(m, x, z, 3.398, 1.37, 4, 1, ICE, 0.134, DARK)
        if z > 9:
            win(m, -0.58, z - 0.501, 1.24, 1.909, 2, 1, ICE, 0.153, NAVY)
            veranda(m, 0.012, z - 0.999, 4.749, 0.694)
    trim(m, 0, 0.112, 18.332, 10.866, 0.264, PALE, 0.293)
    m.angles.pop()
    # Inner cream front and set-back tower of brick bedrooms.
    frame(m, (-20.64, 25.118), (-20.64, 16.55))
    for i in range(3):
        z = 8.041 + i * 2.64
        win(m, -1.75, z - 0.436, 2.163, 1.818, 2, 1, ICE, 0.141, DARK)
        veranda(m, -1.75, z - 0.602, 2.839, 0.488)
        for x in (1.154, 3.109):
            win(m, x, z, 0.897, 1.173, 1, 1, LIGHT, 0.14, DARK)
    sign(m, "CENTRAL PARK", 1.537, 0.081, 10.101, 3.0, 0.262, INK)
    m.angles.pop()
    frame(m, (-12.29, 28.73), (-12.29, 16.55))
    for z in (8.44, 11.348, 14.27, 17.19, 19.987):
        for x in (-4.789, -2.26, 1.724, 4.294):
            win(m, x, z, 1.248, 1.016, 2, 1, ICE, 0.151, NAVY)
    m.angles.pop()
    frame(m, (-17.32, 13.724), (-17.32, 4.61))
    for z in (19.599,):
        for x in (-2.838, 0.107, 2.838):
            win(m, x, z, 1.27, 1.091, 2, 1, LIGHT, 0.142, NAVY)
    m.angles.pop()
    frame(m, q[13], q[0])
    for x in (-9.23, -4.417, 1.15, 6.024, 10.594):
        trim(m, x, 0.13, g + 0.208, 3.69, 0.709, BLACK, 0.163)
        for delta in np.arange(-1.733, 1.79, 0.173):
            trim(m, x + delta, 0.233, g + 0.208, 0.037, 0.718, NEAR, 0.04)
    for x in np.arange(-13.54, 4, 0.244):
        trim(m, x, 0.131, 7.136, 0.041, 0.971, INK, 0.048)
    trim(m, -4.807, 0.131, 8.074, 17.62, 0.066, INK, 0.067)
    for x in (-11.67, -9.655, -2.445, 1.434, 2.954):
        strip(m, x, 1.281, 7.134, 0.781, 0.79, 0.494, IRON)
        shrub(m, x, -1.281, 7.577, 0.51, 1.0)
    m.angles.pop()
    sculpture(m)
    # Narrow rear wing beyond the terrace.
    frame(m, (-11.86, 42.939), (-11.86, 30.22))
    for level in range(3):
        for x in (-5.26, -2.1, 0.28, 3.921):
            win(m, x, 8.25 + 2.612 * level, 1.49, 1.235, 2, 1, LIGHT, 0.547, NAVY)
    m.angles.pop()
    frame(m, (-12.29, 39.39), (-12.29, 28.73))
    for level in range(4):
        for x in (-3.61, -0.48, 3.779):
            win(m, x, 8.34 + 2.738 * level, 1.15, 1.244, 2, 1, LIGHT, 0.155, NAVY)
        veranda(m, 0.02, 7.985 + 2.719 * level, 2.489, 0.46)
    m.angles.pop()
    frame(m, (-29.6, 12.08), (-17.33, 12.08))
    trim(m, 0, 0.106, 7.192, 12.25, 8.176, ICE, 0.297)
    for z in (8.15, 11.014, 13.782, 16.66):
        for x in (-4.577, -0.56, 3.374):
            win(m, x, z, 2.94 if x < -3 else 1.251, 1.249, 2, 1, LIGHT, 0.226, NAVY)
    m.angles.pop()
    for a, b in [(10, 11)]:
        w = frame(m, q[a], q[b])
        for x in np.linspace(-w / 2 + 1.5, w / 2 - 1.5, max(1, round(w / 3.48))):
            for z in (8.12, 11.06, 13.866):
                win(m, x, z, 1.59, 1.356, 2, 1, ICE, 0.132, DARK)
        m.angles.pop()


BUILDERS = {"front": front, "park": park}


def blockers():
    out = []
    for s in STUDY.values():
        if s["design"]["style"] != "front":
            continue
        _, mid, ax = locality(s["design"])
        for u in (-1.63, -0.248, 1.13, 2.508):
            for v in [1.13, 2.503] if u in (-1.63, 2.508) else [1.13]:
                out.append((*(mid + ax @ np.array([68.84 + v, 14.247 + u])), 0.127))
        for x in np.arange(-9.61, -2.44, 0.238):
            for d in (1.74, 1.01):
                out.append(
                    (
                        *(mid + ax @ np.array([68.84 + d, 14.247 + x])),
                        0.255 if d == 1.74 else 0.462,
                    )
                )
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
