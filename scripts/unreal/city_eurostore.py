"""Euro Store at 114 East Street, June 2025 closed-shutter survey.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See eurostore.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap
from city_swift import locality
from city_westplots import frame, rod, roof, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/eurostore.json").read_bytes())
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


YELLOW = (240, 201, 51)
BROWN = (113, 86, 70)


def euro(m, p, q, g):
    # The west stair returns 4.6 m further than the upper shop.
    roof(m, p, g - 0.449, 9.54, BROWN, FELT, "brick")
    roof(m, slice_plan(p, y1=11.308), 9.54, 12.616, BROWN, TILE, "brick")
    roof(
        m,
        slice_plan(p, x0=0.041, y0=11.308, y1=15.95),
        9.54,
        12.568,
        BROWN,
        TILE,
        "brick",
    )
    roof(
        m,
        slice_plan(p, x1=0.041, y0=11.308, y1=17.794),
        9.54,
        9.894,
        BROWN,
        FELT,
        "brick",
    )
    trim(m, 0, 0.217, g - 0.28, 8.439, 6.545, BROWN, 0.254, "brick")
    trim(m, 0, 0.424, 12.185, 8.45, 0.389, CONCRETE, 0.448)
    trim(m, 0, 0.486, 12.493, 8.452, 0.14, SLATE, 0.499)
    trim(m, 0, 0.563, 9.129, 8.446, 0.39, LIGHT, 0.589)
    # The west side of the four-light window is masked on the oblique photo.
    x = 0.163
    win(m, x, 9.601, 4.71, 2.493, 4, 1, ICE, 0.334, (64, 80, 95))
    for j in range(4):
        u = x + (j - 1.5) * 1.1775
        trim(m, u, 0.356, 9.711, 1.086, 0.934, (124, 136, 148), 0.106)
    for z in (10.606, 11.73):
        trim(m, x, 0.41, z, 4.721, 0.068, ICE, 0.115)
    trim(m, x, 0.415, 9.532, 4.831, 0.089, IRON, 0.263)
    trim(m, -2.787, 0.391, 10.995, 0.196, 0.286, YELLOW, 0.219)
    for y in (-3.17, -3.635):
        trim(m, y, 0.388, 10.342, 0.051, 1.1, IRON, 0.188)
    for z in (10.452, 11.357):
        trim(m, -3.402, 0.344, z, 0.438, 0.05, IRON, 0.166)
    # Closed security shutter below a projecting steel housing.
    trim(m, -0.614, 0.341, 5.889, 7.153, 2.703, INK, 0.374)
    trim(m, -0.614, 0.397, 5.954, 6.899, 2.487, NEAR, 0.137)
    for i in range(28):
        trim(m, -0.614, 0.424, 6.064 + 0.083 * i, 6.887, 0.023, (100, 106, 110), 0.052)
    trim(m, -0.614, 0.444, 5.933, 6.903, 0.117, INK, 0.165)
    for u in (-4.115, 2.893):
        trim(m, u, 0.471, 5.897, 0.128, 2.695, BLACK, 0.339)
    # Narrow exposed right display, white panel and side blade.
    win(m, 3.584, 6.705, 1.075, 1.808, 1, 1, BLACK, 0.419, DARK)
    trim(m, 3.579, 0.452, 5.884, 1.085, 0.831, ICE, 0.54)
    trim(m, 3.59, 0.485, 5.939, 0.053, 0.771, NEAR, 0.085)
    trim(m, 3.583, 0.476, 6.707, 1.152, 0.072, INK, 0.143)
    trim(m, 0, 0.583, 8.439, 8.392, 0.67, YELLOW, 0.646)
    sign(m, "EURO STORE", 0.041, 0.608, 8.781, 3.577, 0.362, INK)
    sign(m, "114", -3.522, 0.609, 8.778, 0.64, 0.231, INK)
    for u in (-2.369, 2.761):
        trim(m, u, 0.617, 8.691, 0.887, 0.051, OCHRE, 0.072)
    for u, d, z, w, h in [
        (-2.695, 1.075, 9.853, 0.914, 0.904),
        (3.759, 0.81, 8.838, 0.561, 0.529),
    ]:
        strip(m, u, -d, z - h / 2, 0.129, w, h, YELLOW)
        strip(m, u, -0.435, z - 0.213, 0.071, 0.636, 0.081, BLACK)
        strip(m, u, -0.435, z + 0.166, 0.071, 0.636, 0.081, BLACK)
        for a, b in [
            ((u, -d - w / 2), (u, -d + w / 2)),
            ((u, -d + w / 2), (u, -d - w / 2)),
        ]:
            frame(m, a, b)
            sign(m, "114", 0, 0.077, z, w * 0.68, h * 0.258, INK)
            m.angles.pop()
    # Yard, upper return and projecting rain edge.
    frame(m, q[0], q[1])
    trim(m, 0, 0.102, 9.459, 8.137, 0.087, NEAR, 0.167)
    trim(m, -1.915, 0.098, 5.919, 2.12, 2.578, GREY, 0.138)
    for x in (-2.766, -1.064):
        trim(m, x, 0.158, 6.922, 0.136, 0.339, BLACK, 0.121)
    trim(m, 2.36, 0.108, 8.047, 1.553, 0.554, INK, 0.169)
    for i in range(4):
        trim(m, 2.36, 0.141, 8.089 + i * 0.137, 1.564, 0.039, IRON, 0.061)
    m.angles.pop()
    frame(m, (4.26, 15.95), (0.041, 15.95))
    row(m, 0.217, 10.205, 1.993, 1.511, 2)
    m.angles.pop()


BUILDERS = {"euro": euro}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
