"""Gladstone House from the development photographs and 2024 last returns.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See gladstone.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap
from city_swift import locality
from city_westplots import frame, rod, roof, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/gladstone.json").read_bytes())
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

CLAY = (191, 158, 116)
LIMESTONE = (206, 178, 142)
ALU = (163, 171, 179)
DUSK = (113, 132, 156)
LITE = (229, 224, 213)
R = 2.198
CORNER = (-6.109 + R, R)


def bend(r):
    return [
        (CORNER[0] + r * np.cos(t), R + r * np.sin(t))
        for t in np.linspace(np.pi, 1.5 * np.pi, 9)
    ]


def rails(m, edge, z):
    for a, b in pairwise(edge):
        w = frame(m, a, b)
        strip(m, 0, 0, z, w + 0.024, 0.071, 0.94, DUSK)
        for h in [0, 0.978]:
            strip(m, 0, 0, z + h, w + 0.037, 0.096, 0.056, ALU)
        for x in np.linspace(-w / 2 + 0.04, w / 2 - 0.04, max(3, round(w / 0.135))):
            strip(m, x, -0.041, z, 0.022, 0.038, 0.951, PALE)
        m.angles.pop()
    for x, y in edge:
        strip(m, x, y, z, 0.063, 0.068, 1.036, LITE)


def terrace(m, edge, z, d=0.94):
    for a, b in pairwise(edge):
        w = frame(m, a, b)
        strip(m, 0, d * 0.5, z - 0.16, w + 0.028, d, 0.172, SOFT)
        trim(m, 0, 0.036, z - 0.149, w + 0.027, 0.055, INK, 0.056)
        m.angles.pop()
    rails(m, edge, z)


def glad(m, p, q, g):
    _, mid, ax = locality(next(iter(STUDY.values()))["design"])
    solid = sh.Polygon(
        (np.array(next(iter(STUDY.values()))["solid_ring"]) - mid) @ ax
    ).simplify(0.002)
    # Distinguish exposed hardstanding at the SW service cut from any of the occupied floors.
    roof(
        m,
        slice_plan(sh.difference(p, solid, grid_size=0.005), 1, 11).simplify(0.021),
        4.62,
        5.162,
        GREY,
        ASH,
    )
    west = solid.intersection(sh.box(9.315, -6, 22, 30))
    lower = solid.difference(west).intersection(
        sh.box(3.41, -1, 12, 13).union(sh.box(-10, 22.476, 10, 30))
    )
    upper = solid.difference(west).difference(lower)
    roof(
        m,
        sh.set_precision(upper, 0.001).simplify(0.002),
        g - 1.33,
        19.532,
        CLAY,
        SLATE,
        "brick",
    )
    roof(
        m,
        sh.set_precision(lower, 0.001).simplify(0.002),
        g - 1.336,
        16.624,
        LIMESTONE,
        SLATE,
        "brick",
    )
    roof(
        m,
        sh.set_precision(west, 0.001).simplify(0.002),
        g - 1.326,
        lambda x, y: 9.03 + 0.395 * (x - 9.315),
        GREYBRICK,
        TILE,
        "brick",
    )
    strip(m, -0.68, 9.41, 19.477, 2.721, 2.664, 0.882, ASH)
    for i in range(5):
        z = 5.52 + i * 2.761
        for x in [0.384, 2.434]:
            row(m, x, z + 0.703, 1.01, 1.222, 2, LITE)
        win(m, -1.922, z + 0.328, 2.289, 1.676, 4, 1, LITE, 0.14, NAVY)
        if i < 4:
            for x in [4.717, 7.45]:
                win(m, x, z + 0.055, 1.392, 2.134, 2, 1, LITE, 0.164, NAVY)
            if i:
                terrace(
                    m,
                    [(3.516, -0.904), (5.2, -0.904), (6.91, -0.904), (9.24, -0.904)],
                    z,
                )
        frame(m, (-6.108, 23.86), (-6.108, 0))
        for x in [3.03, 5.993]:
            row(m, x, z + 0.721, 1.162, 1.25, 2, LITE)
        win(m, 8.011, z + 0.356, 2.005, 1.623, 4, 1, LITE, 0.139, NAVY)
        if i < 4:
            for x in [-7.572, -4.273, -0.944]:
                win(m, x, z + 0.071, 1.501, 2.077, 2, 1, LITE, 0.167, NAVY)
            if i:
                terrace(
                    m,
                    [
                        (-9.77, -0.921),
                        (-7.778, -0.921),
                        (-5.43, -0.921),
                        (-3.114, -0.921),
                        (0.884, -0.921),
                    ],
                    z,
                )
        m.angles.pop()
        for j, (a, b) in enumerate(pairwise(bend(R))):
            w = frame(m, a, b)
            trim(m, 0, 0.044, z, w + 0.009, 2.27, LITE, 0.129)
            trim(m, 0, 0.126, z + 0.055, w - 0.049, 2.107, NAVY, 0.062, "glass")
            if j in (1, 2, 5, 6):
                trim(m, 0, 0.163, z + 0.053, 0.046, 2.102, LITE, 0.044)
            m.angles.pop()
        if i:
            path = [
                (-7.153, 5.4),
                (-7.153, 3.824),
                *bend(R + 1.044),
                (-2.308, -1.044),
                (-0.773, -1.044),
            ]
            slab = sh.Polygon(
                [*path, (-0.773, 0.091), *bend(R - 0.05)[::-1], (-6.04, 5.4)]
            )
            roof(m, slab, z - 0.208, z, SOFT, LITE)
            for t in sh.get_parts(sh.constrained_delaunay_triangles(slab)):
                m.poly(
                    [
                        (*a, z - 0.208)
                        for a in list(sh.orient_polygons(t).exterior.coords)[:3][::-1]
                    ],
                    SOFT,
                    "paint",
                )
            rails(m, path, z)

    # Corner fin, parapet edge, end blades, cream band of soffit and curved capping
    fin = np.array(bend(R)[4])
    outer = np.array(bend(R + 1.252)[4])
    frame(m, fin, outer)
    strip(m, 0, 0, 5.124, 1.738, 0.179, 14.27, CLAY)
    m.angles.pop()
    for x, z in [(3.391, 19.457), (9.195, 16.56)]:
        trim(m, x, 0.443, 5.114, 0.211, z - 5.114, CLAY, 1.05, "brick")
    trim(m, -0.392, 0.072, 19.418, 7.324, 0.207, LITE, 0.219)
    trim(m, 6.344, 0.455, 16.399, 5.925, 0.223, LITE, 1.163)
    for a, b in pairwise(bend(R + 0.194)):
        rod(m, (*a, 19.486), (*b, 19.486), 0.124, LITE)
    strip(m, -6.631, 21.879, 5.07, 1.123, 0.223, 11.463, CLAY)
    strip(m, -6.57, 10.974, 5.073, 1.128, 0.208, 14.42, CLAY)
    strip(m, -6.544, 16.449, 16.416, 1.181, 11.017, 0.165, LITE)
    strip(m, -6.094, 6.931, 19.421, 0.389, 9.638, 0.206, LITE)

    frame(m, q[4], q[5])
    trim(m, 0, 0.106, 5.202, 3.817, 2.376, INK, 0.148)
    for x in np.arange(-1.79, 1.81, 0.192):
        trim(m, x, 0.214, 5.241, 0.091, 2.315, SLATE, 0.057)
    m.angles.pop()
    for a, b, count in [
        ((1.67, 14.17), (1.67, 20.51), 5),
        ((3.77, 23.873), (-6.099, 23.873), 4),
    ]:
        w = frame(m, a, b)
        for i in range(count):
            for x in np.linspace(-w / 2 + 1.476, w / 2 - 1.476, 3):
                row(m, x, 6.276 + 2.759 * i, 1.188, 1.232, 2, LITE)
        m.angles.pop()


BUILDERS = {"glad": glad}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
