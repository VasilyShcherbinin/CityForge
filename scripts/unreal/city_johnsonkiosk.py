"""Service buildings at Johnson Street and the Marine Parade yard.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See johnsonkiosk.json for reference views and limitations.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap
from city_swift import locality
from city_westplots import frame, rod, roof, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/johnsonkiosk.json").read_bytes())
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


def grill(m, x, z, w, h):
    trim(m, x, 0.051, z, w, h, INK, 0.083)
    for u in np.arange(0.062, h, 0.081):
        trim(m, x, 0.11, z + u, w - 0.02, 0.036, ASH, 0.088)


def johnson(m, p, q, g):
    def slope(x, y):
        return 9.161 - 0.827 * abs(x - 0.04 * y)

    for r in [(-4, 0), (0, 4)]:
        roof(
            m,
            p.intersection(
                sh.Polygon(
                    [
                        (x + 0.04 * y, y)
                        for x, y in [(r[0], -1), (r[1], -1), (r[1], 5), (r[0], 5)]
                    ]
                )
            ),
            g - 0.864,
            slope,
            SOOT,
            TILE,
            "brick",
        )
    for side in (-1, 1):
        for j in range(12):
            lo, hi = [side * x * 2.165 / 12 for x in (j, j + 1)]

            def v(x, y):
                return (x + 0.04 * y, y, 9.223 - 0.827 * abs(x))

            pts = [v(lo, -0.195), v(hi, -0.195), v(hi, 4.266), v(lo, 4.266)]
            m.poly(
                pts if side > 0 else pts[::-1],
                [(94, 83, 76), (87, 74, 68), (99, 87, 78)][j % 3],
                "paint",
            )
            rod(m, v(lo, -0.192), v(lo, 4.273), 0.018, INK)
        rod(m, (0, -0.148, 9.19), (side * 2.167, -0.148, 7.396), 0.082, INK)
        rod(
            m,
            (side * 2.159, -0.203, 7.389),
            (side * 2.159 + 0.181, 4.278, 7.389),
            0.065,
            INK,
        )
    rod(m, (0, -0.224, 9.22), (0.18, 4.336, 9.22), 0.079, DUST)
    trim(m, 0, 0.043, g - 0.233, 3.967, 0.531, (76, 60, 56), 0.126, "brick")
    for x in [-1.077, 0.988]:
        grill(m, x, 5.119, 1.305, 0.357)
    trim(m, -0.361, 0.064, 6.247, 0.711, 0.883, LIGHT, 0.127)
    for z in [6.333, 6.463, 6.572, 6.765, 6.912]:
        trim(m, -0.361, 0.132, z, 0.571, 0.061, SLATE, 0.026)
    trim(m, -0.372, 0.145, 6.725, 0.241, 0.295, OCHRE, 0.028)
    rod(m, (1.882, -0.098, 4.618), (1.882, -0.098, 7.465), 0.071, BLACK)
    for h in [4.96, 6.27, 7.36]:
        trim(m, 1.882, 0.131, h, 0.221, 0.07, BLACK, 0.12)
    frame(m, q[2], q[3])
    trim(m, 0, 0.03, g + 0.01, 2.175, 2.11, GREY, 0.07)
    for u in np.arange(-1, 1, 0.117):
        trim(m, u, 0.077, g + 0.044, 0.058, 2.05, NEAR, 0.046)
    m.angles.pop()


def wharf(m, p, q, g):
    # Warm tiled hips against cooler grey slate surfaces.
    roof(m, p, g - 0.914, 5.81, (127, 71, 56), TILE, "brick")
    hipform(m, -3.623, 3.62, -0.121, 4.057, 1.863, 5.872, 6.789, (101, 104, 113))
    a = (-1.639, 1.863, 6.797)
    b = (1.636, 1.863, 6.797)
    for u, v in [
        (a, b),
        (a, (-3.623, -0.121, 5.88)),
        (b, (3.62, -0.121, 5.88)),
        (a, (-3.623, 4.057, 5.88)),
        (b, (3.62, 4.057, 5.88)),
    ]:
        rod(m, u, v, 0.117, BRICK)
    for a, b in pairwise(q):
        w = frame(m, a, b)
        trim(m, 0, 0.088, 5.692, w + 0.13, 0.181, INK, 0.162)
        trim(m, 0, 0.05, g - 0.135, w, 0.453, SOOT, 0.128, "brick")
        m.angles.pop()
    strip(m, 0.671, 1.39, 6.419, 0.316, 0.306, 0.393, INK)
    strip(m, 0.671, 1.39, 6.806, 0.419, 0.391, 0.061, BLACK)
    for x in [-2.104, 2.129]:
        grill(m, x, 3.471, 1.146, 0.427)
        grill(m, x, 5.101, 1.263, 0.392)
    trim(m, 0, 0.043, g + 0.055, 2.046, 2.289, DUST, 0.093)
    for i in range(11):
        trim(m, (i - 5) * 0.182, 0.107, g + 0.064, 0.152, 2.277, (85, 76, 70), 0.059)
    trim(m, 0.079, 0.174, 4.347, 0.336, 0.316, SOFT, 0.063)
    trim(m, 0.079, 0.224, 4.386, 0.243, 0.21, OCHRE, 0.061)
    for x in [-3.312, 3.327]:
        rod(m, (x, -0.089, g), (x, -0.089, 5.677), 0.061, INK)
    frame(m, q[0], q[1])
    for x in [-1.14, 0.25]:
        grill(m, x, 5.198, 0.765, 0.236)
    for x in [-1.799, -0.911]:
        strip(m, x, -0.137, 4.931, 0.067, 0.193, 1.773, NEAR)
    trim(m, -1.331, 0.193, 5.648, 1.095, 1.169, PALE, 0.116)
    trim(m, -1.331, 0.256, 5.648, 1.029, 0.441, OCHRE, 0.06)
    m.angles.pop()


BUILDERS = {"johnson": johnson, "wharf": wharf}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
