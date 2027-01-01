"""Individual service ranges between Harbour Parade and the docks."""

import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from city_westplots import roof, GREY, INK, PALE, ZINC
from city_westyards import shutter
from port_canal import trim
from precinct_north import rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/southernroad.json").read_bytes())
KEYS = REPLACE = set(STUDY)
OCHRE = (179, 144, 98)
BUFF = (176, 146, 112)
SLATE = (89, 87, 82)
RUSSET = (125, 76, 53)
SAND = (194, 168, 122)


def pitch(m, p, bottom, crest, top, slope, c, axis=1, role="brick"):
    for a, b in [(-60, crest), (crest, 60)]:
        band = sh.box(-60, a, 60, b) if axis else sh.box(a, -60, b, 60)
        roof(
            m,
            p.intersection(band),
            bottom,
            lambda x, y: top - slope * abs((x, y)[axis] - crest),
            c,
            SLATE,
            role,
        )


def store(m, p):
    pitch(m, p, 3.039, 5.276, 10.064, 0.524, BUFF)
    for x in [4.976, 25.43]:
        shutter(m, x, 0.172, 3.615, 3.933, 3.023, GREY)
    for x in [9.21, 13.357, 17.56, 21.873]:
        win(m, x, 5.34, 2.697, 1.152, 4, 2, PALE)
    trim(m, 15.511, 0.181, 7.003, 31.231, 0.178, ZINC, 0.316)
    for x in [0.21, 15.516, 30.622]:
        rod(m, (x, -0.109, 3.451), (x, -0.109, 7.128), 0.062, ZINC)
    m.angles.append((math.pi, 30.911, 11.302))
    for x in np.arange(2.558, 30, 5.178):
        win(m, x, 5.194, 3.091, 1.258, 3, 2, ZINC)
    m.angles.pop()


def workshop(m, p):
    pitch(m, p, 2.659, 8.911, 9.81, 0.101, PALE, role="paint")
    for a, b in [(0.211, 7.11), (35.277, 42.32)]:
        roof(
            m,
            sh.box(a, 3.126, b, 9.135),
            9.112,
            lambda x, y: 10.676 - 0.097 * y,
            PALE,
            GREY,
        )
    for x in [9.816, 15.89, 26.728, 32.601]:
        m.poly(
            [
                (x + u, y, 9.851 - 0.101 * (8.911 - y))
                for u, y in [
                    (-0.571, 0.631),
                    (0.571, 0.631),
                    (0.571, 8.773),
                    (-0.571, 8.773),
                ]
            ],
            (179, 184, 182),
            "paint",
        )
    trim(m, 21.382, 0.192, 8.652, 42.738, 0.221, ZINC, 0.218)
    trim(m, 21.329, 0.122, 2.831, 42.593, 1.101, (91, 108, 117), 0.259)
    for x in [4.871, 14.317, 24.14, 33.876]:
        shutter(m, x, 0.184, 3.124, 4.408, 4.411, GREY)
        win(m, x + 3.547, 6.312, 1.991, 1.186, 3, 1, INK)
        trim(m, x + 3.593, 0.143, 3.133, 1.233, 2.513, ZINC, 0.219)
    for x in np.linspace(0.214, 42.369, 10):
        trim(m, x, 0.261, 3.113, 0.177, 5.727, (63, 82, 108), 0.317)


def low(m, p, n, w):
    top = {3574: 6.237, 3652: 6.317, 3727: 6.445}[n]
    roof(m, p, 2.485, top, (161, 155, 141), GREY)
    for y in [0, 5.024]:
        m.box(w / 2, y, top - 0.065, w + 0.176, 0.114, 0.128, SLATE, "paint")
    trim(m, w / 2, 0.085, 2.738, w, 0.698, ZINC, 0.147)
    for j in range(1, 4):
        x = (j - 0.5) * w / 3
        if j == 1 or n == 3574 and j == 3:
            trim(m, x, 0.137, 3.062, 1.577, 2.201, GREY, 0.223)
            trim(m, x, 0.178, 3.142, 0.044, 2.175, INK)
        else:
            win(m, x, 4.388, 2.265, 0.895, 3, 1, ZINC)
    if n == 3727:
        m.box(8.902, 7.915, top - 0.012, 5.201, 4.807, 0.118, (157, 154, 143), "paint")


def build(m, key):
    site = STUDY[key]
    xy = np.array(site["outline"])
    i = site["edge"]
    o = xy[i]
    u = xy[i + 1] - o
    w = np.linalg.norm(u)
    u /= w
    q = (xy - o) @ np.array([u, [-u[1], u[0]]]).T
    p = sh.Polygon(q)
    m.angles.append((math.atan2(u[1], u[0]), *o))
    n = site["record"]
    if n == 3250:
        store(m, p)
    elif n == 3458:
        workshop(m, p)
    else:
        low(m, p, n, w)
    m.angles.pop()
