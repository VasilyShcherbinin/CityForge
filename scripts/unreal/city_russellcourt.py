"""Two separate shells at Russell Street and Threefield Lane.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See russellcourt.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap, door, rain
from city_kingstreet import LEAF, MINT, SAND, STOCK, WHITE, deck
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/russellcourt.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: tuple(np.array(ring) for ring in r["outline"])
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


def galleries(m, a, b, z, units, depth, cap=True):
    w = frame(m, a, b)
    strip(m, 0, -depth / 2, 3.28, w, depth + 0.08, max(0.12, z - 3.27), ASH)
    for i in range(3):
        v = z + i * 2.671
        if i:
            deck(m, 0, w, v, depth, LEAF if i == 2 else MINT)
            strip(m, 0, -depth / 2, v, w, depth, 0.135, WHITE)
        for j in range(units):
            x = w * ((j + 0.5) / units - 0.5)
            door(m, x + 1.167, v + 0.108, NAVY if (j + i) % 2 else LEAF)
            win(m, x - 0.737, v + 1.416, 1.231, 0.811, 2, 1, ICE, 0.122, DARK)
        if i < 2:
            for x in np.linspace(-w / 2 + 0.07, w / 2 - 0.07, units + 1):
                strip(m, x, -depth + 0.052, v, 0.071, 0.069, 2.757, WHITE)
    strip(m, 0, -depth / 2, z + 7.959, w + 0.181, depth + 0.266, 0.191, LIGHT)
    if cap:
        for j in range(units):
            x = w * ((j + 0.5) / units - 0.5)
            door(m, x + 1.043, z + 8.207, WHITE)
            win(m, x - 0.691, z + 8.879, 1.586, 0.967, 2, 1, ICE, 0.131, DARK)
        trim(m, 0, 0.134, z + 10.094, w + 0.076, 0.588, WHITE, 0.169)
    m.angles.pop()


def rear(m, a, b, z, count):
    w = frame(m, a, b)
    trim(m, 0, 0.09, z + 10.093, w, 0.595, WHITE, 0.166)
    for j in range(count):
        x = w * ((j + 0.5) / count - 0.5)
        for i in range(4):
            win(
                m,
                x - 0.75,
                z + 1.082 + i * 2.669,
                2.181,
                1.211,
                2,
                1,
                WHITE,
                0.146,
                DARK,
            )
            win(
                m,
                x + 1.302,
                z + 1.392 + i * 2.669,
                0.843,
                0.826,
                1,
                1,
                WHITE,
                0.143,
                NEAR,
            )
        rain(m, x + 2.089, z, 14.063, INK)
    m.angles.pop()


def stair(m, a, b, z):
    w = frame(m, a, b)
    for i, c in enumerate((LIGHT, MINT, LEAF)):
        t = z + 2.662 * i
        win(
            m,
            0,
            t + 0.121,
            w - 0.259,
            2.357,
            max(2, round(w / 1.393)),
            1,
            ICE,
            0.127,
            NEAR,
        )
        trim(m, 0, 0.189, t + 0.162, w - 0.201, 1.093, c, 0.091)
        for x in np.linspace(-w / 2 + 0.064, w / 2 - 0.064, 1 + round(w / 1.393)):
            trim(m, x, 0.214, t + 0.074, 0.063, 2.645, WHITE, 0.116)
    trim(m, 0, 0.154, z + 7.508, w + 0.136, 0.604, WHITE, 0.196)
    m.angles.pop()


def minor(m, p):
    # Smaller detached shell south of the community room.
    roof(m, slice_plan(p, x1=-42.246), 3.277, 6.49, STOCK, FELT, "brick")
    roof(m, slice_plan(p, x0=-42.246, y0=-29.918), 3.258, 11.918, SAND, FELT, "brick")
    roof(m, slice_plan(p, x0=-42.246, y1=-29.918), 3.277, 14.663, SAND, FELT, "brick")
    galleries(m, (-17.791, -27.214), (-37.099, -27.311), 3.958, 4, 0.548, False)
    frame(m, (-17.761, -29.918), (-42.246, -29.918))
    for x in [-9.202, -3.017, 3.013, 9.202]:
        win(m, x - 0.89, 12.919, 1.278, 1.026, 2, 1, WHITE, 0.139, DARK)
        door(m, x + 0.852, 12.076, WHITE)
    trim(m, 0, 0.14, 14.086, 24.575, 0.581, LIGHT, 0.196)
    m.angles.pop()
    rear(m, (-42.226, -37.281), (-17.717, -37.107), 3.961, 4)
    stair(m, (-37.126, -27.307), (-37.126, -23.105), 3.851)
    stair(m, (-37.126, -23.105), (-42.228, -23.105), 3.851)
    trim(m, -37.4, 37.395, 3.741, 0.166, 10.363, GREY, 0.33)


def main_court(m, p):
    # Split on the roof ledges independently of the old parcel tags.
    def block(x0, x1, y0, y1, z):
        roof(m, slice_plan(p, x0, y0, x1, y1), 3.22, z, SAND, FELT, "brick")

    block(-40, -24.37, -10, -3.3, 6.782)
    block(-40, -24.37, -3.3, -2.001, 9.536)
    block(-40, -12.38, -2.001, 4.722, 14.833)
    block(-24.37, -12.38, -10, -2.001, 14.81)
    block(-40, -28.19, 4.722, 15, 6.762)
    block(-28.19, -12.38, 4.722, 15, 12.201)
    block(-12.38, 12.375, -3.634, 8.37, 14.841)
    block(-12.38, 12.375, 8.37, 14, 12.097)
    block(12.375, 25, -3.634, 15, 12.219)
    block(4.12, 25, -42.19, -3.634, 14.818)
    block(4.12, 25, -55, -42.19, 14.812)
    # Green double gallery turns towards the dark stair and along Russell.
    for a, b, n in [
        ((16.862, -53.492), (16.862, -37.583), 3),
        ((19.287, -37.581), (19.287, -13.728), 4),
        ((20.605, -13.721), (20.605, -3.661), 2),
    ]:
        galleries(m, a, b, 4.119, n, 1.414)
    galleries(m, (12.356, 10.777), (-12.372, 10.777), 4.129, 4, 0.502, False)
    frame(m, (12.356, 8.37), (-12.372, 8.37))
    for x in [-9.204, -3.021, 3.021, 9.204]:
        door(m, x - 0.61, 12.385, WHITE)
        win(m, x + 1.04, 13.116, 1.48, 1.018, 2, 1, WHITE, 0.168, DARK)
    trim(m, 0, 0.14, 14.244, 24.816, 0.632, LIGHT, 0.169)
    m.angles.pop()
    galleries(m, (-12.424, 8.749), (-19.991, 8.749), 4.141, 2, 0.568, False)
    galleries(m, (-20.008, 10.736), (-28.178, 10.736), 4.141, 2, 0.587, False)
    stair(m, (20.58, 5.843), (20.58, 10.784), 4.088)
    stair(m, (20.586, 10.781), (15.868, 10.781), 4.088)
    galleries(m, (20.58, -3.624), (20.58, 5.782), 4.118, 2, 1.145, False)
    galleries(m, (15.862, 10.775), (12.38, 10.775), 4.118, 1, 1.097, False)
    rear(m, (-12.378, 0), (12.368, 0), 4.134, 4)
    rear(m, (9.507, -13.924), (9.507, -40.522), 4.114, 5)
    rear(m, (7.406, -40.544), (7.406, -53.528), 4.094, 2)
    rear(m, (-24.362, -3.397), (-12.38, -3.397), 4.121, 2)
    frame(m, (7.396, -53.54), (16.846, -53.54))
    trim(m, 0, 0.141, 14.23, 9.528, 0.567, WHITE, 0.19)
    m.angles.pop()
    # Existing community room at x < -35.18 belongs to another building.


def xwall(y):
    return 27.521 + min(y + 16.019, 0) * 0.112


def boundary(m):
    # Wall angles back along Threefield Lane beside the visible green terraces.
    for a, b in [(-53.45, -16.019), (-16.019, 7.542)]:
        w = frame(m, (xwall(a), a), (xwall(b), b))
        m.box(0, 0, 3.284, w, 0.162, 1.904, GREYBRICK, "brick")
        for x in np.linspace(-w / 2, w / 2, 1 + round(w / 3.725)):
            m.box(x, 0, 3.227, 0.367, 0.356, 2.025, GREYBRICK, "brick")
        strip(m, 0, 0, 5.171, w + 0.202, 0.246, 0.082, STOCK)
        m.angles.pop()
    m.box(24.127, 7.514, 3.271, 6.804, 0.171, 1.921, GREYBRICK, "brick")
    frame(m, (27.521, 7.532), (20.784, 7.532))
    board(m, -1.087, 4.497, 1.678, 0.255, SOFT, 0.162)
    sign(m, "THREEFIELD LANE", -1.087, 0.26, 4.625, 1.544, 0.117, INK)
    m.angles.pop()
    for j, y in enumerate(np.arange(-38.776, -16.638, 1.266)):
        shrub(m, xwall(y) - 1.016, -y, 3.612, 0.953, 1.958 + 0.362 * (j % 3))
    for y in (-49.01, -46.821, -42.871, -13.439, -8.564, -4.666):
        shrub(m, xwall(y) - 1.512, -y, 3.611, 0.733, 1.118)


def blockers():
    s = next(iter(STUDY.values()))["design"]
    _, mid, ax = locality(s)
    edge = [(xwall(y), y) for y in np.arange(-53.433, 7.534, 0.372)]
    edge.extend((x, 7.514) for x in np.arange(20.78, 27.63, 0.376))
    return [(*(mid + ax @ np.array(point)), 0.376) for point in edge]


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    small, large = (sh.Polygon((ring - mid) @ ax) for ring in outlines()[key])
    frame(m, s["a"], s["b"])
    minor(m, small)
    main_court(m, large)
    boundary(m)
    m.angles.pop()
