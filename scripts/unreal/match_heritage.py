"""Rebuild the paired terraces from individual photographed elevations."""

import math

import core_bugle as b
import numpy as np
import shapely as sh
import west_gate as g
from old_holyrood import beam
from old_landmarks import tube
from port_harbour import opening
from precinct_north import logo
from special_sites import Site

BUGLE = {*b.EVENS, b.TERRACE, b.RED_HOUSE, b.GABLE}
KEYS = REPLACE = BUGLE | set(g.NORTH) | set(g.SOUTH) | {g.EAST}
IVORY = (219, 214, 185)
WHITE = (230, 226, 207)
BLACK = (32, 34, 33)
BRASS = (161, 127, 64)
DARK = (58, 54, 50)
ZINC = (84, 84, 80)
SIGN = (-1085.12, 368.54)


def blockers():
    return [(*SIGN, 0.25)] + [
        (x, 360.23 - (x + 1117) * 0.15, 0.238)
        for x in np.linspace(-1120.72, -1109.15, 30)
    ]


def fan(m, x, z, depth, r, bars):
    for a, t in zip(np.linspace(0, math.pi, 17)[:-1], np.linspace(0, math.pi, 17)[1:]):

        def point(u):
            return x + r * math.cos(u), -depth, z + r * math.sin(u)

        m.poly([(x, -depth, z), point(a), point(t)], (46, 51, 46), "glass")
        beam(m, point(a), point(t), 0.046, WHITE)
    if bars:
        for a in np.linspace(0.16, math.pi - 0.16, 7):
            beam(
                m,
                (x, -depth - 0.022, z),
                (x + r * math.cos(a), -depth - 0.022, z + r * math.sin(a)),
                0.016,
                WHITE,
            )


def even(m, key, shape, w):
    i = b.EVENS.index(key)
    # The continuous parapet masks the shallow roof slope on the street.
    g.prism(
        m, b.region(shape, y1=8.88), -1.1, 10.43, IVORY, axis=1, ridge=4.12, rise=0.324
    )
    g.prism(m, b.region(shape, y0=8.88), -1.1, 4.639, IVORY)
    m.box(w / 2, 0.158, 8.793, w, 0.353, 1.054, IVORY)
    for z in (-0.05, 3.09, 6.49, 9.07):
        for h, d, f in [(z, 0.078, 0.101), (z + 0.1, 0.144, 0.056)]:
            m.box(w / 2, -d * 0.48, h, w, d + 0.034, f, IVORY)
    x = w * 0.225
    # The most recent photo hides parts of the middle entrance behind a car.
    c = (BLACK, (100, 104, 84), (48, 54, 50))[i]
    m.box(x, -0.073, -0.202, 1.06, 0.175, 2.232, c)
    fan(m, x, 2.031, 0.165, 0.524, i == 1)
    for u in (x - 0.259, x + 0.259):
        for z, h in [(0.01, 0.689), (0.814, 0.811), (1.742, 0.205)]:
            m.box(u, -0.161, z, 0.399, 0.055, h, tuple(v + 9 for v in c))
    m.box(x, -0.202, 0.765, 0.32, 0.054, 0.077, BRASS)
    m.box(x + 0.361, -0.197, 0.92, 0.056, 0.075, 0.152, BRASS)
    for s in (-1, 1):
        m.box(x + s * 0.649, -0.112, -0.497, 0.211, 0.285, 3.161, WHITE)
        for z in (-0.325, 2.493, 2.618):
            m.box(x + s * 0.649, -0.149, z, 0.299, 0.37, 0.076, WHITE)
    m.box(x, -0.168, 2.684, 1.748, 0.525, 0.232, IVORY)
    m.box(x, -0.201, 2.913, 1.861, 0.583, 0.054, WHITE)
    for j in range(2):
        m.box(
            x, -0.154, -0.75, 1.51, 0.889 - j * 0.23, 0.441 + 0.139 * j, DARK, "stone"
        )
    for z, h, ww in [
        (0.469, 2.074, 1.404),
        (3.855, 2.102, 1.371),
        (6.953, 1.582, 1.013),
    ]:
        opening(m, w * 0.642, 0.043, z, ww, h, 3, 4, WHITE)
        m.box(w * 0.642, -0.182, z + h * 0.481, ww + 0.054, 0.049, 0.083, WHITE)
    if i == 1:
        tube(
            m, w - 0.09, -0.107, [(-0.512, 0.056), (8.866, 0.056), (9, 0.116)], IVORY, 9
        )
    if i != 1:
        m.box(0.466, 4.14, 9.49, 0.748, 1.374, 1.776, b.RED, "brick")
        for y in (3.737, 4.148, 4.572):
            tube(
                m,
                0.431,
                y,
                [(11.231, 0.126), (11.917, 0.132), (11.976, 0.156)],
                b.RED,
                10,
            )
    if i == 0:
        m.box(x + 1.108, -0.11, 1.134, 0.341, 0.245, 0.35, BLACK)
        beam(m, (x + 1.108, -0.241, 1.309), (x + 1.108, -0.278, 1.309), 0.212, ZINC, 18)


def potted(m, x, y, z):
    tube(
        m,
        x,
        y,
        [(z - 0.34, 0.113), (z + 0.18, 0.191), (z + 0.245, 0.196)],
        (128, 72, 51),
        10,
    )
    for j in range(9):
        a = j * 2.4
        u = x + 0.129 * math.cos(a)
        v = y + 0.116 * math.sin(a)
        h = z + 0.287 + 0.089 * (j % 3)
        b.sphere(m, u, v, h, 0.119, (69 + 4 * j, 89 + 3 * j, 57))
        if j % 2:
            b.sphere(m, u, v, h + 0.099, 0.045, (170, 69, 78))


def bugle(m, key):
    r = b.survey()[key]
    p = np.array(r["outline"][0])
    i = b.START[key]
    x, y = p[i]
    a = math.atan2(*(p[i + 1] - p[i])[::-1])
    c, s = math.cos(a), math.sin(a)
    loc = (p - [x, y]) @ np.array([[c, -s], [s, c]])
    site = Site(x, y, r["ground"], a)
    w = loc[i + 1, 0]
    shape = sh.Polygon(loc)
    if key in b.EVENS:
        even(site, key, shape, w)
        if key == b.EVENS[0]:
            u, v = SIGN
            tube(m, u, v, [(7.66, 0.045), (10.86, 0.045)], BLACK, 9)
            m.box(u, v, 10.367, 0.088, 0.404, 0.746, WHITE, "paint")
            m.box(
                u - 0.049, v + 0.12, 10.702, 0.025, 0.117, 0.129, (43, 80, 125), "paint"
            )
            for z in [10.462, 10.518, 10.574]:
                m.box(u - 0.044, v, z, 0.02, 0.329, 0.015, BLACK, "paint")
    elif key == b.TERRACE:
        b.terrace(site, shape)
        for x in [13.548, 16.381, 19.396]:
            tube(site, x, -0.934, [(-0.4, 0.043), (8.798, 0.043)], BLACK, 7)
    else:
        b.west(site, key, shape, w)
        if key == b.RED_HOUSE:
            # A projecting triangular door hood at the party wall with no. 49.
            dx = w * 0.818
            site.box(dx, -0.172, -0.183, 1.054, 0.06, 2.244, (159, 43, 31))
            for j in (-1, 1):
                for h in (0.201, 0.971, 1.554):
                    site.box(
                        dx + j * 0.235, -0.211, h, 0.367, 0.048, 0.441, (141, 35, 24)
                    )
            site.box(dx, -0.249, 0.811, 0.359, 0.047, 0.071, BLACK)
            site.poly(
                [
                    (dx - 0.911, -0.479, 2.915),
                    (dx + 0.911, -0.479, 2.915),
                    (dx, -0.479, 3.483),
                ],
                WHITE,
                "ashlar",
            )
            for sign in [-1, 1]:
                beam(
                    site,
                    (dx + sign * 0.965, -0.507, 2.906),
                    (dx, -0.507, 3.51),
                    0.07,
                    WHITE,
                )
            for u in np.linspace(0.181, w * 0.663, 14):
                tube(
                    site,
                    u,
                    -0.337,
                    [(0.877, 0.023), (0.966, 0.057), (1.063, 0.012)],
                    BLACK,
                    7,
                )
            for z in [0.193, 0.811]:
                site.box(w * 0.34, -0.334, z, w * 0.67, 0.05, 0.031, BLACK)
        else:
            # Two blind arches and a single glazed centre light above the oriel.
            for x in (0.752, 3.084):
                site.box(x, -0.463, 7.03, 1.025, 0.074, 1.224, (189, 183, 167))
                for sign in (-1, 1):
                    site.box(
                        x + sign * 0.512, -0.515, 6.954, 0.071, 0.096, 1.349, WHITE
                    )
                for a, t in zip(
                    np.linspace(0, math.pi, 17)[:-1], np.linspace(0, math.pi, 17)[1:]
                ):
                    u = (x + 0.513 * math.cos(a), -0.497, 8.25 + 0.501 * math.sin(a))
                    v = (x + 0.513 * math.cos(t), -0.497, 8.25 + 0.501 * math.sin(t))
                    site.poly([(x, -0.497, 8.25), u, v], (189, 183, 167), "paint")
                    beam(site, u, v, 0.042, WHITE)
            site.box(1.937, -0.451, 6.84, 3.734, 0.119, 0.122, WHITE)
            site.box(0.889, -0.448, -0.155, 0.942, 0.046, 2.54, (69, 100, 118))
            for z in (0.06, 1.21):
                site.box(0.889, -0.482, z, 0.794, 0.042, 0.769, (54, 81, 103))
            site.box(0.889, -0.517, 1.017, 0.26, 0.044, 0.051, BLACK)
            for x in (1.995, 3.556):
                potted(site, x, -0.522, -0.14)
            for z in (0.599, 3.91):
                for u in [1.67, 2.723, 3.75] if z < 1 else [0.755, 1.894, 3.028]:
                    opening(
                        site, u, 0.443, z, 0.851 if z > 1 else 0.738, 1.893, 2, 4, WHITE
                    )
                site.box(
                    2.721 if z < 1 else 1.925,
                    -0.436,
                    z + 1.923,
                    3.299 if z < 1 else 3.56,
                    0.192,
                    0.11,
                    WHITE,
                )
            for u in (0.267, 1.513):
                beam(site, (u, -0.716, -0.25), (u, -0.716, 0.791), 0.023, BLACK)
                beam(site, (u, -0.716, 0.791), (u, -0.307, 0.903), 0.026, BLACK)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)


def gate(m, key):
    site, shape, w = g.frame(key)
    if key in g.NORTH:
        g.north(site, key, shape, w)
        i = g.NORTH.index(key)
        x = 3.248 if i == 1 else 1.956 if i < 4 else 1.828
        c = (192, 151, 45) if i == 3 else WHITE
        # The photographs show two large vertical panes with a low transom.
        opening(site, x, 0.939, 2.994, 2.75, 2.005, 2, 1, c)
        site.box(x, -1.057, 3.711, 2.814, 0.049, 0.057, c)
        for k in [-1, 1]:
            site.box(x + k * 1.428, -0.97, 2.886, 0.086, 0.226, 2.259, c)
        if i < 4:
            door = 0.804 if i == 1 else w - 0.793
            site.box(door, -0.178, 2.132, 1.458, 0.443, 0.128, g.BROWN, "brick")
            site.box(door - 0.397, -0.219, 1.48, 0.105, 0.046, 0.183, BLACK)
            for s in (-1, 1):
                site.box(x + s * 0.553, -0.147, 6.068, 0.11, 0.222, 1.592, c)
        else:
            site.box(w - 0.913, -0.164, 1.331, 0.127, 0.04, 0.162, BRASS)
            for z in np.linspace(0.09, 0.46, 3):
                site.box(
                    w - 1.119, -0.237, z, 1.881, 0.422, 0.054, (159, 127, 94), "brick"
                )
    elif key == g.EAST:
        g.east(site, shape, w)
        logo(
            site,
            "WESTGATE STREET",
            2.01,
            0.153,
            1.938,
            2.245,
            0.242,
            WHITE,
            (57, 61, 58),
        )
        site.box(5.236, -0.074, 5.861, 0.53, 0.173, 2.203, DARK)
        for u in np.linspace(5, 5.45, 9):
            site.box(u, -0.18, 5.881, 0.021, 0.054, 2.162, BLACK)
    else:
        g.south(site, key, shape, w)
        i = g.SOUTH.index(key)
        if i in (0, 2):
            # Short rail on the brick frontage, clear of the mouth of the garage.
            for x in np.linspace(0.15, w - 0.15, 6):
                tube(
                    site,
                    x,
                    -0.72,
                    [(-0.69, 0.024), (0.84, 0.024), (0.911, 0.029)],
                    BLACK,
                    6,
                )
            for z in [0.29, 0.839]:
                site.box(w / 2, -0.72, z, w - 0.29, 0.035, 0.043, BLACK)
            for x in [1.128, w * 0.532] if i == 0 else [w * 0.532]:
                site.box(x, -0.721, 4.568, 1.8, 0.197, 0.124, DARK)
            site.box(w / 2, -0.045, 5.592, w, 0.16, 0.108, ZINC)
        if i == 1:
            for x in (1.49, 3.57, 5.65):
                site.box(x, -0.179, 2.631, 2.066, 0.366, 0.139, DARK)
                site.box(x, 1.532, 1.31, 0.143, 0.046, 0.057, BLACK)
        if i == 3:
            for x in (1.192, 4.891):
                site.box(x, -0.189, 5.763, 1.332, 0.443, 0.144, BLACK)
            site.box(w - 0.831, -0.238, 1.464, 0.13, 0.078, 0.084, BRASS)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)


def build(m, key):
    if key in BUGLE:
        bugle(m, key)
    else:
        gate(m, key)
