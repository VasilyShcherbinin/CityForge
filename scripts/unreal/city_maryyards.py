"""St Marys Place, Maryfield courtyard and Cook Street rear roofs.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See maryyards.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/maryyards.json").read_bytes())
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

PAIL = (125, 108, 95)
SPAN = (173, 129, 91)
TEMP = (95, 58, 41)
WOOD = (81, 64, 57)
RUSSET = (95, 70, 62)


def doorway(m, x, z, w, c):
    trim(m, x, 0.064, z, w + 0.272, 2.399, DUST, 0.143)
    trim(m, x, 0.139, z + 0.05, w, 2.271, c, 0.094)
    for d in (-1, 1):
        trim(
            m,
            x + d * w * 0.238,
            0.201,
            z + 0.898,
            w * 0.359,
            1.173,
            NAVY,
            0.051,
            "glass",
        )
    trim(m, x, 0.208, z + 0.101, 0.061, 2.155, LIGHT, 0.041)
    trim(m, x + w * 0.342, 0.247, z + 0.802, 0.043, 0.408, ICE, 0.055)


def down(m, x, z, h):
    rod(m, (x, -0.091, z), (x, -0.091, h), 0.058, INK)
    for u in np.arange(z + 0.316, h, 0.992):
        trim(m, x, 0.116, u, 0.187, 0.058, BLACK, 0.121)


def maryfield(m, p, q, g):
    # Profile gives four short runs about a low central valley.
    roof(m, p, g - 1.06, 10.866, SPAN, RUSSET, "brick")
    for y, t, crest in [(3.81, -0.106, 12.672), (11.427, 8.056, 12.638)]:
        hipform(m, -7.195, 7.148, t, 2 * y - t, y, 10.894, crest, RUSSET)
        strip(m, -0.068, y, crest - 0.042, 6.331, 0.148, 0.138, TEMP)
    for a, u, v, w in [(-14.692, -6.891, 1.984, 11.296), (6.83, 14.96, 1.68, 11.01)]:
        mid = (a + u) * 0.5
        j = (a, v, 10.964)
        k = (u, v, 10.964)
        l = (u, w, 10.964)
        b = (a, w, 10.964)
        h = (mid, v + 2.756, 12.583)
        r = (mid, w - 2.834, 12.583)
        for facet in [[j, k, h], [k, l, r, h], [l, b, r], [b, j, h, r]]:
            m.poly(facet, RUSSET, "paint")
        for t, z in [(j, h), (k, h), (l, r), (b, r), (h, r)]:
            rod(m, t, z, 0.078, TEMP)
    # Short eastern return into the rear parking cut.
    roof(
        m,
        slice_plan(p, 6.884, 10.972, 13.661, 13.646),
        10.801,
        lambda x, y: 11.851 - (y - 10.972) * 0.359,
        SPAN,
        PAIL,
        "brick",
    )
    strip(m, -3.51, 11.963, 12.078, 0.733, 0.972, 0.603, FELT)
    strip(m, -3.51, 11.963, 12.628, 0.826, 1.071, 0.062, LIGHT)
    for i, n in [(0, 3), (1, 2), (3, 4), (5, 2), (6, 3), (9, 2), (11, 4), (13, 2)]:
        w = frame(m, q[i], q[i + 1])
        for level in range(3):
            z = 3.923 + 2.483 * level
            for j, x in enumerate(
                np.linspace(-w * 0.5 + w / (2 * n), w * 0.5 - w / (2 * n), n)
            ):
                if i == 11 and j == 1 and level == 0:
                    doorway(m, x, 3.121, 1.429, WOOD)
                    trim(m, x, 0.365, 5.522, 2.146, 0.117, LIGHT, 0.935)
                else:
                    small = j == 1 and i in (6, 11, 3)
                    row(
                        m,
                        x,
                        z + (0.169 if small else 0),
                        1.077 if small else 1.681,
                        1.019 if small else 1.257,
                        2 if small else 3,
                        TEMP,
                    )
        trim(m, 0, 0.087, 10.734, w + 0.131, 0.151, LIGHT, 0.244)
        trim(m, 0, 0.165, 10.853, w + 0.23, 0.08, SLATE, 0.196)
        trim(m, 0, 0.047, 2.947, w, 0.511, SOOT, 0.139, "brick")
        if i in (1, 3, 6, 9, 11, 13):
            down(m, w * 0.5 - 0.203, g, 10.817)
        m.angles.pop()
    # Keep the parking-side access clear.
    for x in np.arange(-6.662, 6.77, 0.744):
        shrub(m, x, 0.715, g, 0.423, 1.237)
    for j in range(8):
        shrub(m, -13.586 + j * 0.827, -11.959, 3.098, 0.459, 1.023)


def cook(m, p, q, g):
    def level(x, y):
        return 13.107 - 0.091 * y

    roof(m, p, g - 1.087, level, (164, 111, 76), PALE, "brick")
    for x in np.arange(-4.341, 6.52, 1.088):
        rod(m, (x, 0.117, level(x, 0.117)), (x, 7.55, level(x, 7.55)), 0.024, LIGHT)
    strip(m, 1.761, 3.819, 12.612, 2.391, 2.11, 1.121, IRON)
    strip(m, 1.761, 3.819, 13.725, 2.518, 2.244, 0.095, LIGHT)
    for x in [0.923, 1.767, 2.624]:
        strip(m, x, 3.819, 13.817, 0.048, 2.284, 0.033, PALE)
    for i in [0, 1, 3]:
        w = frame(m, q[i], q[i + 1])
        count = 4 if i == 1 else 3 if i == 3 else 2
        for levelno in range(2):
            for j, x in enumerate(
                np.linspace(-w * 0.5 + 1.528, w * 0.5 - 1.531, count)
            ):
                row(m, x, 7.812 + levelno * 2.681, 1.503, 1.152, 3, SOFT)
        for z in [6.967, 9.785]:
            trim(m, 0, 0.036, z, w, 0.129, CONCRETE, 0.087)
        trim(m, 0, 0.027, 3.561, w, 0.818, GREYBRICK, 0.086, "brick")
        if i == 1:
            trim(m, -2.811, 0.059, 3.84, 3.567, 2.561, DUST, 0.13)
            for z in np.arange(3.91, 6.323, 0.124):
                trim(m, -2.811, 0.155, z, 3.464, 0.069, IRON, 0.069)
            doorway(m, 1.239, g + 0.029, 1.106, NAVY)
            trim(m, 1.245, 0.197, 6.405, 0.565, 0.183, LIGHT, 0.274)
            down(m, 5.591, g, 13.104)
        elif i == 0:
            down(m, -w * 0.415, g, 12.581)
        else:
            for x in [-2.33, 2.14]:
                row(m, x, 4.782, 1.117, 0.866, 2, ICE)
        m.angles.pop()
    for a, b in pairwise(q):
        for d, c in [(0, INK), (0.125, LIGHT)]:
            rod(m, (*a, level(*a) + d), (*b, level(*b) + d), 0.089, c)


def heritage(m, p, q, g):
    def level(x, y):
        return 12.539 - 0.194 * abs(x - 0.117)

    for a, b in [(-4, 0.117), (0.117, 4)]:
        roof(m, slice_plan(p, a, -0.219, b, 13), g - 1.167, level, SOOT, ICE, "brick")
    for x in np.arange(-3.365, 3.571, 0.518):
        rod(m, (x, -0.081, level(x, 0)), (x, 12.524, level(x, 0)), 0.039, PALE)
    rod(m, (0.117, -0.126, 12.527), (0.117, 12.558, 12.527), 0.11, LIGHT)
    for y in [-0.088, 12.556]:
        for x in [-3.653, 3.658]:
            rod(m, (x, y, level(x, 0)), (0.117, y, 12.541), 0.108, LIGHT)
    for x in [-3.644, 3.642]:
        rod(m, (x, -0.152, 11.857), (x, 12.613, 11.857), 0.107, PALE)
        down(m, x * 0.919, 4.612, 11.861)
    trim(m, 0, 0.04, 4.527, 7.201, 0.753, (91, 56, 48), 0.125, "brick")
    trim(m, 0, 0.11, 8.147, 7.028, 0.221, CONCRETE, 0.149)
    doorway(m, -1.814, g, 0.983, NAVY)
    trim(m, -1.811, 0.337, 7.637, 1.889, 0.156, IRON, 0.713)
    for x in [-1.472, 1.391]:
        row(m, x, 9.101, 2.136, 1.62, 3, ICE)
    row(m, 1.334, 5.931, 2.794, 1.52, 4, LIGHT)
    frame(m, q[2], q[3])
    for x in [-1.419, 1.316]:
        row(m, x, 9.347, 1.479, 1.184, 2, LIGHT)
    m.angles.pop()


BUILDERS = {"hiploop": maryfield, "hatch": cook, "house": heritage}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
