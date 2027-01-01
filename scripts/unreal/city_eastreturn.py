"""Three mapped East Street parcels and the low roof between them.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See eastreturn.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap
from city_swift import locality
from city_westplots import frame, rod, roof, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/eastreturn.json").read_bytes())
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


STOCK = (166, 149, 125)
RENDER = (190, 189, 176)
DRESS = (190, 172, 149)
GRAPHITE = (36, 39, 45)
PANE = (54, 62, 69)
ZINC = (92, 94, 96)


def triplet(m, x, z, w, h, soldier=True):
    win(m, x, z, w, h, 1, 1, GRAPHITE, 0.093, PANE)
    trim(m, x, 0.173, z - 0.065, w + 0.115, 0.075, GRAPHITE, 0.226)
    for u in (-1, 1):
        trim(m, x + u * w * 0.262, 0.156, z, 0.068, h, GRAPHITE, 0.107)
        if h > 1.4:
            trim(
                m,
                x + u * w * 0.377,
                0.154,
                z + 0.356,
                w * 0.225,
                0.047,
                GRAPHITE,
                0.121,
            )
    if soldier:
        trim(m, x, 0.067, z + h + 0.009, w + 0.171, 0.23, DRESS, 0.108, "brick")
        for u in np.arange(-w / 2, w / 2, 0.109):
            trim(m, x + u, 0.086, z + h + 0.012, 0.013, 0.227, STOCK, 0.072)


def high(m, x):
    for z in [4.601, 7.347, 10.277]:
        triplet(m, x, z, 2.079, 1.281 if z < 6 else 1.679)


def drench(m, x, z, t):
    strip(m, x, -0.103, z, 0.076, 0.088, t - z, GRAPHITE)
    for y in np.arange(z + 0.415, t, 1.495):
        strip(m, x, -0.106, y, 0.129, 0.097, 0.051, ZINC)
    strip(m, x, -0.113, t - 0.197, 0.229, 0.196, 0.213, GRAPHITE)


def dish(m, x, z):
    rod(m, (x, -0.065, z - 0.172), (x, -0.481, z), 0.051, ZINC)
    for a, b in zip(
        np.linspace(0, math.tau, 13)[:-1], np.linspace(0, math.tau, 13)[1:]
    ):
        m.poly(
            [
                (x, -0.38, z),
                (x + 0.251 * math.cos(a), -0.478, z + 0.237 * math.sin(a)),
                (x + 0.251 * math.cos(b), -0.478, z + 0.237 * math.sin(b)),
            ],
            ZINC,
            "paint",
        )


def rim(m, w, z):
    trim(m, 0, 0.057, z - 0.133, w, 0.136, GRAPHITE, 0.09)


def corner(m, p, q, g):
    roof(m, p, g - 0.393, 12.861, STOCK, FELT, "brick")
    rim(m, 7.579, 12.87)
    high(m, -2.344)
    high(m, 1.885)
    frame(m, q[4], q[0])
    trim(m, 0, 0.061, 6.951, 7.554, 5.841, RENDER, 0.089)
    rim(m, 7.594, 12.859)
    win(m, -1.458, 10.366, 0.608, 1.342, 1, 2, GRAPHITE, 0.124, PANE)
    win(m, 1.572, 10.618, 1.95, 1.237, 2, 1, GRAPHITE, 0.126, PANE)
    win(m, 1.945, 7.789, 1.171, 1.569, 2, 1, GRAPHITE, 0.123, PANE)
    dish(m, 0.578, 11.041)
    dish(m, 3.088, 12.873)
    drench(m, 3.357, 7.126, 12.842)
    m.angles.pop()


def lowwindows(m, w, z):
    rim(m, w, z)
    win(m, -0.853, 7.991, 1.477, 1.363, 2, 1, GRAPHITE, 0.107, PANE)
    win(m, 1.322, 8.415, 0.58, 0.848, 1, 1, GRAPHITE, 0.111, PANE)
    drench(m, 2.577, 3.34, z)
    triplet(m, -0.89, 4.831, 1.643, 1.167, False)


def east(m, p, q, g):
    roof(m, p, g - 0.425, 10.042, RENDER, TILE)
    roof(m, slice_plan(p, y1=7.413), 10.042, 12.806, STOCK, FELT, "brick")
    roof(m, slice_plan(p, y0=7.413, y1=13.243), 10.042, 12.724, RENDER, ZINC)
    trim(m, 0, 0.037, 3.25, 8.211, 6.826, STOCK, 0.061, "brick")
    rim(m, 8.179, 12.812)
    high(m, 2.067)
    for z in (7.35, 10.28):
        triplet(m, -1.894, z, 1.878, 1.673)
    trim(m, -2.288, 0.116, 3.277, 1.682, 2.871, BLACK, 0.171)
    win(m, -2.292, 3.698, 1.488, 2.359, 2, 1, GRAPHITE, 0.175, PANE)
    trim(m, -2.463, 0.232, 4.063, 0.07, 0.829, LIGHT, 0.121)
    trim(m, -2.289, 0.353, 6.146, 1.899, 0.135, ZINC, 0.39)
    frame(m, q[7], q[0])
    lowwindows(m, 7.128, 10.055)
    m.angles.pop()
    frame(m, (2.938, 13.243), (-4.147, 13.243))
    rim(m, 7.09, 12.73)
    win(m, -1.465, 10.576, 1.247, 1.55, 2, 1, GRAPHITE, 0.132, PANE)
    win(m, 2.622, 10.824, 0.755, 1.025, 1, 1, GRAPHITE, 0.124, PANE)
    drench(m, 2.361, 10.04, 12.737)
    for x in [1.743, 2.414]:
        strip(m, x, 0.831, 12.631, 0.168, 0.169, 0.486, IRON)
        strip(m, x, 0.831, 13.105, 0.313, 0.344, 0.087, ZINC)
    m.angles.pop()
    frame(m, q[4], q[5])
    for x in (-2.36, 1.879):
        for z in (4.764, 7.42, 10.355):
            win(m, x, z, 1.165, 1.128, 2, 1, GRAPHITE, 0.11, PANE)
    m.angles.pop()


def lower(m, p, q, g):
    roof(m, p, g - 0.4, 10.082, RENDER, FELT)
    rim(m, 7.518, 10.086)
    triplet(m, 0.632, 8.067, 2.841, 1.382, False)
    win(m, -2.849, 8.324, 0.718, 0.938, 1, 1, GRAPHITE, 0.121, PANE)
    drench(m, 2.934, g - 0.145, 10.084)
    triplet(m, 0.613, 4.811, 2.473, 1.211, False)
    trim(m, -2.495, 0.109, 3.289, 1.287, 2.444, ZINC, 0.147)
    trim(m, -2.963, 0.138, 4.374, 0.053, 0.279, GRAPHITE, 0.117)
    frame(m, q[0], q[1])
    rim(m, 7.668, 10.082)
    m.angles.pop()


BUILDERS = {"corner": corner, "east": east, "lower": lower}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    for ring in STUDY[key].get("additional_solid_rings", []):
        roof(
            m,
            sh.Polygon((np.array(ring) - mid) @ ax),
            s["ground"] - 0.4,
            7.17,
            STOCK,
            FELT,
            "brick",
        )
    m.angles.pop()
