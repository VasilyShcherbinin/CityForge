"""Northam junctions and the three narrow gable halves on the Brintons Road bend."""

import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from port_canal import trim
from precinct_north import frame, rod
from west_high import win
from city_westplots import roof
from city_millworks import pitch

STUDY = json.loads(Path("studies/city-pass/nicholscorners.json").read_bytes())
KEYS = REPLACE = set(STUDY)
PALE = (212, 206, 193)
RED = (146, 68, 51)
RUSSET = (144, 75, 57)
WHITE = (222, 221, 213)
INK = (49, 47, 46)
SLATE = (85, 79, 75)
GREEN = (155, 153, 94)
PLUM = (88, 50, 49)
GREY = (109, 109, 102)


def entry(m, x, z, c=PLUM, d=0.166):
    trim(m, x, d - 0.031, z, 1.172, 2.363, WHITE, 0.202)
    trim(m, x, d, z, 0.964, 2.229, c, 0.062)
    win(m, x, z + 1.276, 0.612, 0.706, 2, 1, WHITE, d + 0.054)
    trim(m, x, d + 0.114, z + 0.882, 0.361, 0.068, INK)
    trim(m, x, d + 0.162, z - 0.127, 1.235, 0.145, SLATE, 0.366)


def pipe(m, x, z, h):
    rod(m, (x, -0.143, z), (x, -0.143, h), 0.054, INK, 7)


def canted(m, x, z):
    trim(m, x, 0.632, z, 1.763, 2.277, PALE, 0.659)
    win(m, x, z + 0.735, 1.433, 1.329, 3, 2, WHITE, 0.699)
    for s in (-1, 1):
        a = (x + s * 1.271, -0.046)
        b = (x + s * 0.872, -0.625)
        frame(m, *((a, b) if s < 0 else (b, a)))
        trim(m, 0, 0.044, z, 0.735, 2.277, PALE, 0.129)
        win(m, 0, z + 0.739, 0.477, 1.312, 1, 2, WHITE, 0.118)
        m.angles.pop()
    trim(m, x, 0.829, z + 2.277, 2.262, 0.139, WHITE, 0.89)
    m.poly(
        [
            (x - 1.139, -0.829, z + 2.416),
            (x + 1.139, -0.829, z + 2.416),
            (x + 1.319, 0, z + 2.917),
            (x - 1.319, 0, z + 2.917),
        ],
        SLATE,
        "paint",
    )


def corners(m, n, q, p):
    w, depth, top, base, low, mid, shade = {
        4304: (7.54, 8.84, 13.037, 4.49, 11.113, 3.643, PALE),
        4540: (6.39, 9.08, 13.291, 5.18, 11.89, 2.55, RED),
        4604: (6.67, 9.14, 13.99, 5.28, 12.177, 3.7, RUSSET),
    }[n]
    eave = {4304: 11.18, 4540: 11.683, 4604: 11.921}[n]

    def levels(x, y):
        cap = min(top, eave + min(y, depth - y) * 0.477)
        return min(cap, eave + 0.083 + 0.443 * (x if n == 4540 else w - x))

    for x0, x1 in [(-1, w * 0.492), (w * 0.492, w + 1)]:
        for y0, y1 in [(-1, depth * 0.503), (depth * 0.503, depth)]:
            roof(
                m,
                p.intersection(sh.box(x0, y0, x1, y1)),
                base - 0.6,
                levels,
                shade,
                SLATE,
                "paint" if n == 4304 else "brick",
            )
    pitch(
        m,
        p.intersection(sh.box(-1, depth, w + 1, 21)),
        base - 0.6,
        mid,
        low,
        0.536,
        RUSSET,
        0,
    )
    trim(m, w * 0.5, 0.219, eave - 0.181, w + 0.149, 0.154, WHITE, 0.306)
    for x in (w * 0.245, w * 0.698):
        win(m, x, base + 4.143, 1.375, 1.637, 2, 2, WHITE)
    if n == 4304:
        trim(m, 2.001, 0.332, base, 2.121, 2.964, PALE, 0.361)
        win(m, 2.001, base + 0.948, 1.549, 1.775, 2, 2, WHITE, 0.387)
        trim(m, 2.001, 0.477, base + 2.938, 2.322, 0.14, SLATE, 0.499)
    else:
        canted(m, w * 0.293, base + 0.127)
    entry(m, w * 0.732, base + 0.167)
    pipe(m, 0.234, base, eave)
    a, b = (q[-2], q[0]) if n == 4540 else (q[1], q[2])
    run = frame(m, a, b)
    m.angles.append((0, -run / 2, 0))
    for u in [2.269, 5.477, 8.543] if run > 10 else [2.048, 5.919]:
        win(m, u, base + 1.024, 0.916, 1.536, 2, 2, WHITE, 0.138)
        if u < depth:
            win(m, u, base + 4.158, 0.933, 1.477, 2, 2, WHITE, 0.141)
    if n == 4604:
        entry(m, 12.478, base + 0.143, INK)
    pipe(m, run - 0.233, base, low - 0.935)
    m.angles.pop()
    m.angles.pop()
    m.box(w * 0.322, 4.312, top - 0.643, 0.93, 0.469, 1.439, RED, "brick")
    m.box(w * 0.322, 4.312, top + 0.796, 1.042, 0.511, 0.096, PALE, "stone")


def brintons(m, n, p):
    w, crest, h, slope, z = {
        4313: (5.29, 2.29, 16.15, 0.639, 6.226),
        4385: (6.75, 6.11, 18.906, 0.621, 6.881),
        4387: (6.26, -0.64, 18.906, 0.596, 6.934),
    }[n]
    pitch(m, p, z - 0.574, crest, h, slope, RED, 0)
    bay = w * (0.66 if n != 4387 else 0.34)
    door = w * (0.208 if n != 4387 else 0.792)
    trim(m, door, 0.077, z + 2.37, 1.22, 5.463, GREEN, 0.144)
    entry(m, door, z + 0.168, WHITE)
    trim(m, door, 0.578, z + 2.561, 1.568, 0.141, WHITE, 0.654)
    m.poly(
        [
            (door - 0.834, -0.567, z + 2.677),
            (door + 0.834, -0.567, z + 2.677),
            (door, -0.567, z + 3.199),
        ],
        PALE,
        "paint",
    )
    trim(m, bay, 0.156, z + 0.232, 2.233, 7.982, PALE, 0.201)
    for idx in range(3):
        t = z + 0.823 + 2.693 * idx
        d = 0.258 if idx < 2 else 0.463
        if idx == 2:
            trim(m, bay, d - 0.071, t - 0.234, 2.384, 1.777, WHITE, 0.447)
            trim(m, bay, d + 0.071, t + 1.551, 2.543, 0.106, SLATE, 0.598)
        if idx:
            win(m, door, t + 0.231, 0.882, 1.123, 1, 1, WHITE, 0.168)
        win(m, bay, t, 1.969, 1.419, 3, 1, WHITE, d)
    trim(m, w * 0.5, 0.154, z + 3.114, w, 0.094, PALE, 0.224, "stone")
    pipe(m, 0.197 if n != 4387 else w - 0.168, z, z + 8.072)


def nichols(m, q, p):
    pitch(m, p, 4.19, 4.38, 12.989, 0.552, RED, 0)
    entry(m, 5.708, 4.991, INK)
    for x in [1.562, 3.838]:
        win(m, x, 5.833, 1.283, 1.542, 2, 2, WHITE)
        win(m, x, 8.965, 1.297, 1.462, 2, 2, WHITE)
    pipe(m, 7.871, 4.76, 10.76)
    frame(m, q[3], q[4])
    win(m, 0, 8.989, 1.105, 1.381, 2, 2, WHITE)
    m.angles.pop()


def build(m, key):
    site = STUDY[key]
    n = site["record"]
    xy = np.array(site["outline"])
    o = xy[site["edge"]]
    u = xy[site["edge"] + 1] - o
    u /= np.linalg.norm(u)
    q = (xy - o) @ np.array([u, [-u[1], u[0]]]).T
    p = sh.Polygon(q)
    m.angles.append((math.atan2(u[1], u[0]), *o))
    if n in (4304, 4540, 4604):
        corners(m, n, q, p)
    elif n == 4899:
        nichols(m, q, p)
    else:
        brintons(m, n, p)
    m.angles.pop()
