"""East Street service court and Hamwic rear range.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See rearaccess.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap
from city_swift import locality
from city_westplots import frame, rod, roof, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/rearaccess.json").read_bytes())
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


from itertools import pairwise


def east(m, p, q, g):
    roof(m, p, g - 1.421, 12.227, (138, 96, 74), SLATE, "brick")
    for a, b in pairwise(q):
        rod(m, (*a, 12.23), (*b, 12.23), 0.073, DUST)
    trim(m, 0, 0.052, 5.111, 11.056, 0.712, GREYBRICK, 0.121, "brick")
    for x in [-3.549, 0, 3.332]:
        win(m, x, 9.737, 1.739, 0.846, 3, 1, PALE, 0.134, DARK)
    trim(m, 1.092, 0.076, g, 1.845, 2.591, SLATE, 0.16)
    trim(m, 1.091, 0.174, g + 0.065, 1.668, 2.447, DARK, 0.118)
    trim(m, 1.091, 0.236, g + 0.061, 0.056, 2.466, IRON, 0.037)
    trim(m, 1.037, 0.282, 6.287, 0.166, 0.046, SOFT, 0.096)
    trim(m, 1.066, 0.196, 8.114, 0.681, 0.146, SOFT, 0.309)
    trim(m, -3.44, 0.089, 6.011, 1.687, 0.552, INK, 0.162)
    for y in np.arange(6.046, 6.53, 0.083):
        trim(m, -3.441, 0.171, y, 1.552, 0.034, IRON, 0.061)
    for x in [-4.922, 4.912]:
        rod(m, (x, -0.119, g - 0.18), (x, -0.119, 12.198), 0.069, INK)
        for z in np.arange(5.909, 12.1, 1.442):
            trim(m, x, 0.129, z, 0.221, 0.052, BLACK, 0.117)
    strip(m, -4.413, 1.591, 12.177, 0.592, 0.75, 0.234, SLATE)
    strip(m, -4.413, 1.591, 12.393, 0.694, 0.849, 0.082, GREY)
    strip(m, -4.413, 1.591, 12.464, 0.287, 0.312, 0.092, INK)


def shed(m, p, q, g):
    # EA last returns visible below the foliage resolve hips, not a tall block.
    roof(m, p, g - 1.071, 6.823, (149, 77, 52), GREY, "brick")
    hipform(m, -4.305, 4.303, -0.063, 3.735, 1.802, 6.814, 8.333, SLATE)
    trim(m, 0, 0.074, g - 0.069, 8.364, 0.466, SOOT, 0.159, "brick")
    for x in [-2.04, 1.457]:
        trim(m, x, 0.063, 3.506, 2.603, 2.389, INK, 0.146)
        for u in np.linspace(x - 1.14, x + 1.14, 14):
            trim(m, u, 0.164, 3.538, 0.148, 2.218, NAVY, 0.079)
        trim(m, x, 0.218, 4.648, 0.162, 0.066, ASH, 0.082)
        trim(m, x, 0.079, 5.861, 2.946, 0.162, CONCRETE, 0.209)
        for u in [-0.645, 0.64]:
            trim(m, x + u, 0.076, 6.221, 0.433, 0.226, INK, 0.091)
            for h in [6.239, 6.319, 6.399]:
                trim(m, x + u, 0.131, h, 0.413, 0.039, ASH, 0.043)
    for a, b in pairwise(q):
        rod(m, (*a, 6.721), (*b, 6.721), 0.081, INK)
    for x in [-3.974, 3.907]:
        rod(m, (x, -0.081, 3.439), (x, -0.081, 6.712), 0.062, INK)


BUILDERS = {"east": east, "shed": shed}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
