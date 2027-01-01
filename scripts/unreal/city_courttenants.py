"""Commercial Road shops and a corner return. Levels in metres ODN."""

import json
import math
from pathlib import Path
import numpy as np
import shapely as sh
from city_westplots import roof, INK, GREY, PALE, ZINC
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/courttenants.json").read_bytes())
KEYS = REPLACE = set(STUDY)
CREAM = (205, 195, 181)
LEATHER = (77, 61, 52)
OAK = (177, 128, 78)
COPPER = (164, 94, 45)
RUBY = (158, 48, 37)


def dining(m):
    # Warm seating alcove behind the original tenant's window line.
    m.box(0, 5.998, 7.42, 5.957, 11.941, 0.337, GREY, "stone")
    m.box(0, 5.998, 10.42, 5.957, 11.941, 0.089, PALE, "paint")
    m.box(0, 7.852, 7.625, 5.925, 8.227, 2.835, LEATHER, "paint")
    for i in range(-4, 5):
        m.box(i * 0.61, 1.882, 10.386, 0.018, 3.757, 0.039, GREY, "paint")
    for j in range(7):
        m.box(0, j * 0.611, 10.386, 5.931, 0.017, 0.039, GREY, "paint")
    for side in (-1, 1):
        m.box(side * 2.902, 2, 7.531, 0.128, 4, 2.882, CREAM, "paint")
        m.box(side * 2.514, 2.047, 7.693, 0.641, 3.421, 0.517, LEATHER, "paint")
        for z in (8.28, 8.477, 8.674):
            m.box(side * 2.732, 2.061, z - 0.119, 0.177, 3.433, 0.178, LEATHER, "paint")
        m.box(side * 2.734, 2.061, 8.76, 0.186, 3.445, 0.069, OAK, "paint")
        for y in (0.721, 1.913, 3.081):
            x = side * 1.891
            m.box(x, y, 8.436, 0.957, 0.886, 0.059, OAK, "paint")
            m.box(x, y, 7.755, 0.105, 0.105, 0.682, INK, "paint")
            m.box(x - 0.689 * side, y, 8.076, 0.426, 0.411, 0.064, OAK, "paint")
            m.box(x - 0.887 * side, y, 7.737, 0.063, 0.408, 0.877, OAK, "paint")
            for u, z, size in [(x, 9.677, 0.162), (x - 0.774 * side, 9.899, 0.213)]:
                rod(m, (u, y, z), (u, y, 10.412), 0.012, INK, 4)
                rod(m, (u, y, z - 0.127), (u, y, z + 0.075), size, COPPER, 12)
                rod(
                    m,
                    (u, y, z - 0.146),
                    (u, y, z - 0.126),
                    size * 0.934,
                    (238, 211, 162),
                    12,
                )
    # Leave the shop windows clear between glazing bars. No opaque window card.
    for x in [-2.902, -0.633, 0.633, 2.902]:
        trim(m, x, 0.128, 7.601, 0.093, 2.457, ZINC, 0.172)
    for z in (7.745, 9.866):
        trim(m, 0, 0.134, z, 5.879, 0.129, INK, 0.191)
    for z in np.arange(8.366, 8.693, 0.07):
        trim(m, 0, 0.104, z, 5.777, 0.021, PALE)
    trim(m, 0.436, 0.176, 8.427, 0.047, 0.518, GREY)
    trim(m, 0, 0.165, 9.954, 5.888, 0.507, PALE, 0.222)
    sign(m, "MI RICE", 0, 0.188, 10.218, 2.245, 0.323, INK)


def vapour(m, p, q):
    roof(m, p, 5.551, 10.486, ZINC, GREY)
    for i, j in [(4, 6), (6, 7), (7, 0), (0, 1)]:
        w = frame(m, q[i], q[j])
        g = 6.684 if i < 7 and i > 0 else 6.113
        win(
            m,
            0,
            g + 0.231,
            w - 0.179,
            9.788 - g - 0.231,
            round(w / 1.392),
            1,
            GREY,
            0.133,
            (53, 69, 74),
        )
        trim(m, 0, 0.192, g - 0.672, w, 1.083, ZINC, 0.222)
        trim(m, 0, 0.18, 9.73, w, 0.701, INK, 0.229)
        if i == 4:
            sign(m, "The Nobacconists", 0, 0.202, 10.061, w * 0.793, 0.443, PALE)
            win(m, 2.764, 6.877, 1.269, 2.561, 1, 1, PALE, 0.224)
            trim(m, 3.169, 0.311, 7.899, 0.058, 0.464, GREY)
        m.angles.pop()


def corner(m, p, q):
    for a, b in [(-1, 4.098), (4.098, 9.908)]:
        roof(
            m,
            p.intersection(sh.box(-6, a, 16, b)),
            10.321,
            lambda x, y: 19.65 - abs(y - 4.098) * 0.431,
            CREAM,
            (91, 71, 62),
        )
    roof(
        m,
        p.intersection(sh.box(-6, 9.908, 16, 19)),
        10.521,
        14.942,
        (128, 76, 52),
        ZINC,
        "brick",
    )
    for j in [0, 7, 8]:
        w = frame(m, q[j], q[j + 1])
        n = 3 if j == 0 else 1
        for h in range(n):
            x = w * ((h + 0.5) / n - 0.5)
            win(m, x, 11.941, w / n - 0.186, 2.267, 3, 1, INK, 0.136)
            trim(m, x, 0.152, 10.772, w / n - 0.056, 1.416, ZINC)
            trim(
                m,
                x,
                0.179,
                14.245,
                w / n - 0.026,
                0.533,
                RUBY if j == 0 and h == 2 else INK,
                0.278,
            )
            win(m, x, 15.393, 1.647, 1.651, 2, 2, PALE)
        if j == 0:
            x = w / 2 - 0.381
            for k in range(12):
                rod(
                    m,
                    (x, -0.248, 11.838 + k * 0.195),
                    (x, -0.248, 12.033 + k * 0.195),
                    0.104,
                    [PALE, (48, 74, 97), PALE, RUBY][k % 4],
                    8,
                )
        m.angles.pop()


def build(m, key):
    site = STUDY[key]
    xy = np.asarray(site["outline"])
    i = site["edge"]
    u = xy[i + 1] - xy[i]
    u /= np.linalg.norm(u)
    o = xy[i]
    if site["record"] == 4296:
        o = (xy[3] + xy[4]) / 2
    q = (xy - o) @ np.array([u, [-u[1], u[0]]]).T
    m.angles.append((math.atan2(u[1], u[0]), *o))
    if site["record"] == 4296:
        dining(m)
    elif site["record"] == 4288:
        vapour(m, sh.Polygon(q), q)
    else:
        corner(m, sh.Polygon(q), q)
    m.angles.pop()
