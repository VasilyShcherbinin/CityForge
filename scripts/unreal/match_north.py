"""High Street former bank with street returns, plus the East Street retail row."""

import math
from itertools import pairwise

import numpy as np
import shapely as sh
from old_west import lights
from port_canal import trim
from precinct_north import frame, logo, panel, rod
from west_bugle import zone

BANK = "way/183760329"
STORE = "way/184266756"
PAWN = "way/153484338"
FOOD = "way/153484342"
KEYS = {STORE, BANK, PAWN, FOOD}
REPLACE = {BANK}
BATH = (207, 185, 148)
RIM = (229, 211, 181)
RECESS = (151, 132, 106)
GLASS = (53, 61, 66)
BLACK = (36, 35, 34)
LEAD = (88, 89, 88)
GOLD = (172, 118, 49)
GREEN = (52, 79, 33)
WHITE = (222, 218, 202)


def stone(m, x, d, z, w, h, c=BATH):
    trim(m, x, d, z, w, h, c, d + 0.01, "ashlar")


def arch(m, x, z, r):
    points = [
        (x + r * math.cos(t), -0.12, z + r * math.sin(t))
        for t in np.linspace(0, math.pi, 17)
    ]
    for a, b in pairwise(points):
        m.poly([(x, -0.12, z), a, b], (173, 177, 160), "glass")
        rod(m, a, b, 0.09, BLACK, 6)
    for a, b in pairwise(np.linspace(0, math.pi, 12)):
        for u, v in [(a + 0.006, b - 0.006)]:
            m.poly(
                [
                    (x + s * math.cos(t), -0.19, z + s * math.sin(t))
                    for s, t in [
                        (r + 0.09, u),
                        (r + 0.58, u),
                        (r + 0.58, v),
                        (r + 0.09, v),
                    ]
                ],
                RIM,
                "ashlar",
            )
    stone(m, x, 0.24, z + r, 0.31, 0.45)
    rod(m, (x, -0.23, z + r + 0.05), (x, -0.29, z + r + 0.05), 0.13, RIM, 10, "ashlar")


def pillar(m, x):
    stone(m, x, 0.72, 8.13, 0.91, 2.72, RECESS)
    for z, w, h in [
        (10.85, 0.97, 0.18),
        (11.03, 0.83, 0.17),
        (17.11, 0.77, 0.22),
        (17.33, 0.89, 0.19),
    ]:
        m.box(x, -0.294, z, w, w, h, BATH, "ashlar")
    rod(m, (x, -0.31, 11.2), (x, -0.31, 17.11), 0.345, RIM, 16, "ashlar")


def frontage(m, w, count, primary):
    for z, d, h, c in [
        (8.46, 0.27, 2.47, RECESS),
        (10.86, 0.34, 0.22, BATH),
        (17.45, 0.53, 0.22, BATH),
        (17.67, 0.42, 0.78, RIM),
        (18.45, 0.6, 0.12, RECESS),
        (18.57, 0.69, 0.15, BATH),
        (21.94, 0.32, 0.22, RIM),
        (22.16, 0.51, 0.19, BATH),
        (22.35, 0.61, 0.15, RIM),
    ]:
        stone(m, 0, d, z, w + 0.16, h, c)
    for x in np.arange(-w / 2 + 0.1, w / 2, 0.267):
        stone(m, x, 0.44, 21.93, 0.147, 0.16)
    pitch = (w - 0.78) / count
    for j in range(count + 1):
        x = (j - count / 2) * pitch
        pillar(m, x)
        if j == count:
            continue
        x += pitch / 2
        r = min(0.989, pitch * 0.3)
        panel(m, x, 0.115, 10.89, r * 2, 4.68, BLACK, "glass")
        for a in np.linspace(-r + 0.08, r - 0.08, 17):
            panel(m, x + a, 0.125, 11, 0.036, 4.5, (64, 57, 54))
        arch(m, x, 15.57, r)
        trim(m, x, 0.235, 15.45, 2 * r, 0.123, BLACK)
        logo(m, "Shanghai 1814", x, 0.158, 15.934, 1.32, 0.187, BLACK, None)
        stone(m, x, 0.147, 18.75, 1.84, 2.97, RIM)
        lights(m, x, 0.23, 18.97, 1.387, 2.581, 3, 4, WHITE)
        stone(m, x, 0.392, 18.76, 1.72, 0.17, RECESS)
        for s in (-1, 1):
            for i in range(4):
                stone(m, x + s * 0.826, 0.276, 19 + i * 0.693, 0.316, 0.36)
        stone(m, x, 0.355, 21.42, 0.207, 0.47)
        for i in np.linspace(-r, r, 14):
            rod(m, (x + i, -0.737, 8.54), (x + i, -0.737, 10.939), 0.026, BLACK, 5)
            rod(m, (x + i, -0.737, 10.88), (x + i, -0.737, 11.01), 0.047, BLACK, 5)
        for z in [9.02, 10.71]:
            trim(m, x, 0.779, z, r * 2 + 0.1, 0.047, BLACK)
        if not primary:
            m.box(x, 0.6, 22.5, 1.63, 1.58, 1.44, BATH, "ashlar")
            lights(m, x, 0.238, 22.62, 1.235, 1.19, 2, 3, WHITE)
            hood(m, x, 24, 1.05, 0.14)
    logo(
        m,
        "1814",
        w * 0.27 if primary else -w * 0.22,
        0.47,
        18.07,
        2.11,
        0.365,
        WHITE,
        BLACK,
    )


def hood(m, x, z, r, d):
    a = [(x + r * t, -d, z + 0.37 * (1 - t * t)) for t in np.linspace(-1, 1, 13)]
    for u, v in pairwise(a):
        m.poly([(x, -d, z - 0.053), v, u], BATH, "ashlar")
        rod(m, u, v, 0.09, RIM, 5, "ashlar")


def turned(m, x, y, profile, c, n):
    for a, b in pairwise(np.linspace(0, math.tau, n + 1)):
        for p, q in pairwise(profile):
            m.poly(
                [
                    (x + r * math.cos(t), y + r * math.sin(t), z)
                    for (r, z), t in ((p, a), (p, b), (q, b), (q, a))
                ],
                c,
                "ashlar",
            )


def lantern(m, x, y):
    m.box(x, y, 22.46, 1.56, 1.56, 1.27, BATH, "ashlar")
    for u in (-0.61, 0.61):
        for v in (-0.61, 0.61):
            rod(
                m, (x + u, y + v, 23.73), (x + u, y + v, 25.22), 0.127, RIM, 9, "ashlar"
            )
    m.box(x, y, 25.22, 1.739, 1.739, 0.24, BATH, "ashlar")
    turned(
        m,
        x,
        y,
        [(0.84, 25.45), (0.78, 25.62), (0.47, 25.95), (0.109, 26.102), (0.075, 26.51)],
        LEAD,
        12,
    )
    for turn in range(4):
        m.angles.append((turn * math.pi / 2, x, y))
        m.poly(
            [(-0.91, -0.875, 25.39), (0.91, -0.875, 25.39), (0, -0.875, 26.01)],
            RIM,
            "ashlar",
        )
        for s in (-1, 1):
            rod(
                m,
                (s * 0.91, -0.875, 25.39),
                (0, -0.875, 26.01),
                0.098,
                BATH,
                6,
                "ashlar",
            )
        m.angles.pop()


def corner(m, w):
    stone(m, 0, 0.462, 17.57, w, 0.9)
    stone(m, 0, 0.56, 18.47, w, 0.196, RIM)
    lights(m, 0, 0.234, 18.87, 1.65, 2.7, 3, 4, WHITE)
    for s in [-1, 1]:
        for i in range(5):
            stone(m, s * 1.06, 0.41, 18.83 + i * 0.592, 0.397, 0.37, RIM)
    hood(m, 0, 21.8, 1.31, 0.428)
    stone(m, 0, 0.737, 22.28, w, 0.23)
    panel(m, 0, 0.16, 8.42, 2.35, 4.42, BLACK, "glass")
    for x in [-1.13, -0.06, 0.06, 1.13]:
        trim(m, x, 0.23, 8.46, 0.061, 4.44, GOLD)
    for z in [9.06, 11.43]:
        trim(m, 0, 0.227, z, 2.34, 0.054, GOLD)
    stone(m, 0, 0.671, 12.89, w, 0.22, RIM)
    for s in (-1, 1):
        rod(
            m,
            (s * 1.11, -0.393, 13.22),
            (s * 0.87, -0.393, 14.69),
            0.173,
            RIM,
            8,
            "ashlar",
        )
        rod(m, (s * 1.19, -0.38, 14.52), (0, -0.38, 15.3), 0.157, RIM, 9, "ashlar")
        for z in [13.44, 14.46, 16.13]:
            rod(
                m,
                (s * 1.009, -0.28, z),
                (s * 1.009, -0.59, z),
                0.182,
                BATH,
                10,
                "ashlar",
            )
        m.box(s * 1.3, -0.365, 8.45, 0.65, 0.667, 0.62, LEAD, "paint")
    for z, r, c in [(14.08, 0.833, BLACK), (16.42, 0.73, BATH)]:
        rod(m, (0, -0.311, z), (0, -0.561, z), r + 0.083, RIM, 20, "ashlar")
        rod(m, (0, -0.561, z), (0, -0.589, z), r, c, 20)
    # Paired foliate scrolls and projecting keystone on the chamfer.
    for s in (-1, 1):
        for j in range(5):
            u = s * (0.42 + j * 0.132)
            rod(
                m,
                (u, -0.513, 15.791 + j * 0.094),
                (u + s * 0.121, -0.694, 16.74 - j * 0.052),
                0.107,
                RIM,
                7,
                "ashlar",
            )
        rod(
            m,
            (s * 0.568, -0.59, 16.973),
            (s * 0.821, -0.691, 16.951),
            0.192,
            BATH,
            9,
            "ashlar",
        )
        for z in (13.042, 13.228):
            stone(m, s * 0.942, 0.764, z, 0.572, 0.151, RIM)
    for j in range(10):
        u = j * math.pi / 5
        rod(
            m,
            (0, -0.594, 16.412),
            (0.49 * math.cos(u), -0.646, 16.412 + 0.497 * math.sin(u)),
            0.065,
            RIM,
            5,
            "ashlar",
        )
    rod(m, (0, -0.602, 16.412), (0, -0.788, 16.412), 0.214, BATH, 12, "ashlar")
    stone(m, 0, 0.715, 17.187, 2.897, 0.178, RIM)
    logo(m, "1814", 0, 0.636, 14.05, 1.21, 0.329, WHITE, None)
    for j in range(24):
        a0 = j * math.pi / 12
        a1 = a0 + math.pi / 12
        rod(
            m,
            (0.73 * math.cos(a0), -0.634, 14.08 + 0.73 * math.sin(a0)),
            (0.73 * math.cos(a1), -0.634, 14.08 + 0.73 * math.sin(a1)),
            0.022,
            GOLD,
            4,
        )
    for s in (-1, 1):
        rod(
            m,
            (s * 1.126, -0.733, 13.09),
            (s * 1.126, -1.07, 13.09),
            0.122,
            (249, 213, 128),
            9,
            "lamp",
        )
    rng = np.random.default_rng(1814)
    for x, z in [(s * 1.39, 9.06 + i * 0.32) for i in range(14) for s in (-1, 1)] + [
        (x, 12.75) for x in np.linspace(-1.23, 1.23, 9)
    ]:
        for _ in range(9):
            u = x + rng.uniform(-0.277, 0.277)
            v = rng.uniform(-1.17, -0.45)
            h = z + rng.uniform(-0.122, 0.24)
            rod(
                m,
                (u, v, h),
                (u + 0.041, v - 0.157, h + 0.233),
                rng.uniform(0.163, 0.314),
                rng.choice([GREEN, (74, 92, 34), (46, 59, 26)]).tolist(),
                5,
                "plain",
            )


def bank(m):
    p = np.array(
        [
            [-996.65, 667.83],
            [-994.52, 654.65],
            [-981.51, 656.62],
            [-981.63, 657.58],
            [-964.36, 660.4],
            [-966.16, 670.6],
            [-967.51, 671.27],
            [-968.86, 671.94],
            [-987.72, 669.63],
            [-987.6, 669.03],
            [-996.65, 667.83],
        ]
    )
    u = p[5] - p[4]
    u /= np.linalg.norm(u)
    local = (p - p[4]) @ np.stack([u, [-u[1], u[0]]]).T
    poly = sh.Polygon(local)
    m.angles.append((math.atan2(u[1], u[0]), *p[4]))
    # Distinct survey plateaux, including the low service slot on the south.
    for rect, eave, ridge, axis in [
        ((-1, -0.1, 14, 5.96), 22.21, 24.48, 1),
        ((-1, 5.96, 4.29, 17.31), 16.09, 16.84, 0),
        ((4.29, 5.96, 14, 17.31), 21.9, 24.76, 0),
        ((-1, 17.31, 4.29, 24.71), 19.33, 21.15, 1),
        ((4.29, 17.31, 14, 24.71), 21.91, 24.41, 0),
        ((-1, 24.71, 14, 31), 20.68, 20.68, 1),
    ]:
        zone(m, poly, rect, 7.65, eave, ridge, BATH, "ashlar", axis)
    for x, y in [(0.82, 0.79), (10.38, 1.69)]:
        lantern(m, x, y)
    for x, y in [(4.65, 2.57), (9.62, 11.07), (9.62, 20.68)]:
        m.box(x, y, 22.231, 1.337, 1.241, 3.892, BATH, "ashlar")
        m.box(x, y, 26.123, 1.64, 1.5, 0.248, RIM, "ashlar")
    for x in np.linspace(1.551, 9.08, 24):
        turned(
            m,
            x,
            0.14,
            [
                (0.111, 22.49),
                (0.075, 22.61),
                (0.135, 22.78),
                (0.087, 23.13),
                (0.119, 23.24),
            ],
            BATH,
            8,
        )
    m.box(5.254, 0.142, 23.23, 8.73, 0.53, 0.207, RIM, "ashlar")
    for x in [2.93, 5.71, 8.493]:
        m.box(x, 0.142, 22.48, 0.627, 0.671, 0.95, BATH, "ashlar")
        turned(
            m,
            x,
            0.142,
            [
                (0.178, 23.43),
                (0.115, 23.57),
                (0.241, 23.79),
                (0.195, 23.96),
                (0.061, 24.1),
            ],
            RECESS,
            8,
        )
    m.angles.pop()
    w = frame(m, p[4], p[5])
    frontage(m, w, 3, True)
    m.angles.pop()
    w = frame(m, p[5], p[7])
    corner(m, w)
    m.angles.pop()
    w = frame(m, p[7], p[8])
    m.angles.append((0, -w / 2 + 3.468, 0))
    frontage(m, 6.936, 2, False)
    m.angles.pop()
    for x in np.linspace(-w / 2 + 8.54, w / 2 - 1.74, 4):
        for z in [10.56, 14.36, 18.73]:
            lights(m, x, 0.135, z, 1.45, 2.71, 2, 3, WHITE)
    m.angles.pop()


def store(m):
    w = frame(m, (-864.09, 640.61), (-864.62, 657.11))
    trim(m, 0, 0.161, 5.53, w, 7.57, (99, 68, 51), 0.178, "brick")
    trim(m, 0, 0.272, 10.23, w, 0.718, WHITE, 0.24)
    trim(m, 0, 0.283, 12.96, w, 0.146, LEAD, 0.317)
    for x, span in [(-6.4, 1.76), (5.25, 4.81)]:
        trim(m, x, 0.235, 6.05, span + 0.15, 3.91, BLACK)
        panel(m, x, 0.244, 6.09, span, 3.82, (156, 157, 143), "paint")
        for h in np.arange(6.25, 9.9, 0.129):
            panel(m, x, 0.25, h, span, 0.023, LEAD)
    for x in [-7.98, 0.129, 8.06]:
        rod(m, (x, -0.32, 5.88), (x, -0.32, 12.91), 0.061, BLACK, 8)
    logo(
        m,
        "CASH GENERATOR",
        -3.8,
        0.265,
        12.17,
        7.29,
        1.27,
        (25, 44, 120),
        (222, 190, 55),
    )
    m.angles.pop()


def retail(m, k):
    pawn = k == PAWN
    a, b, z, top = (
        ((-861.71, 690.42), (-868.59, 690.42), 6.05, 12.28)
        if pawn
        else ((-868.59, 690.42), (-877.04, 690.44), 6.19, 12.53)
    )
    w = frame(m, a, b)
    col = (24, 53, 95) if pawn else (161, 47, 44)
    trim(m, 0, 0.197, z - 0.4, w, top - z + 0.4, (127, 94, 72), 0.217, "brick")
    for s in [-1, 1]:
        x = w * s * 0.249
        lights(m, x, 0.29, z + 3.84, w * 0.426, 1.854, 3, 2, WHITE)
        trim(m, x, 0.359, z + 3.737, w * 0.45, 0.112, WHITE, 0.26)
    trim(m, 0, 0.48, top - 0.161, w, 0.139, LEAD, 0.531)
    trim(m, 0, 0.563, z + 3.28, w, 0.188, WHITE, 0.581)
    trim(m, 0, 0.412, z - 0.26, w, 3.54, col, 0.298)
    count = 5 if pawn else 6
    pitch = (w - 0.33) / count
    for j in range(count):
        x = (j - (count - 1) / 2) * pitch
        panel(m, x, 0.431, z + 0.071, pitch - 0.076, 2.398, GLASS, "glass")
        if j == 1:
            trim(m, x + pitch * 0.32, 0.532, z + 0.76, 0.045, 0.568, WHITE)
            continue
        trim(m, x, 0.451, z - 0.27, pitch - 0.03, 0.679, col)
        for h in [0.554, 1.04, 1.527]:
            trim(m, x, 0.46, z + h, pitch - 0.056, 0.049, WHITE)
            for t in range(5):
                shade = GOLD if pawn else [RIM, GREEN, WHITE, col][(j + t) % 4]
                trim(
                    m,
                    x + (t - 2) * pitch * 0.159,
                    0.447,
                    z + h + 0.057,
                    pitch * 0.142,
                    0.098 if pawn else 0.287,
                    shade,
                )
    logo(
        m,
        "H&T PAWNBROKERS" if pawn else "EAST STREET SUPERMARKET",
        0,
        0.495,
        z + 2.884,
        w - 0.41,
        0.651,
        WHITE,
        col,
    )
    m.angles.append((math.pi / 2, -w * 0.44, -0.87))
    for _ in range(2):
        logo(m, "H&T" if pawn else "114", 0, 0.054, z + 2.765, 0.891, 0.677, WHITE, col)
        m.angles[-1] = (m.angles[-1][0] + math.pi, -w * 0.44, -0.87)
    m.angles.pop()
    m.angles.pop()


def build(m, key):
    if key == BANK:
        bank(m)
    elif key == STORE:
        store(m)
    else:
        retail(m, key)
