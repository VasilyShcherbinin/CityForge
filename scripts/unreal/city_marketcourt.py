"""Small shops facing Kingsland Market and the turn into the parking court.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See marketcourt.json for reference views and limitations.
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

STUDY = json.loads(Path("studies/city-pass/marketcourt.json").read_bytes())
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


CREAM = (208, 197, 177)
PAPER = (202, 192, 164)
WHEAT = (185, 176, 111)
CHOC = (110, 65, 46)
SILL = (209, 209, 199)


def canopy(m, w, d, h, c):
    for i in range(5):
        depth = d * (i + 1) / 5
        trim(m, 0, depth, h - 0.123 * i, w, 0.137, c, depth + 0.026, "tile")
    trim(m, 0, d + 0.02, h - 0.613, w, 0.142, INK, d + 0.041)


def counter(m, p, q, g):
    z = lambda x, y: 11.73 - 0.564 * abs(y - 2.942)
    for pt in [slice_plan(p, y1=2.942), slice_plan(p, y0=2.942)]:
        roof(m, pt, 4.674, z, CREAM, SLATE)
    trim(m, 0, 0.184, 10.037, 3.646, 0.079, INK, 0.191)
    win(m, -0.432, 8.564, 1.638, 1.24, 2, 1, ICE, 0.108, (111, 135, 128))
    trim(m, -0.432, 0.154, 8.475, 1.724, 0.11, ICE, 0.192)
    canopy(m, 3.656, 1.108, 8.301, (76, 66, 60))
    trim(m, 0, 0.175, 4.85, 3.622, 2.912, CHOC, 0.194, "brick")
    win(m, -0.524, 5.057, 1.731, 2.533, 2, 1, CHOC, 0.231, (37, 39, 41))
    win(m, 1.037, 5.773, 1.213, 1.841, 1, 1, CHOC, 0.237, DARK)
    trim(m, 1.011, 0.33, 5.681, 1.236, 0.118, WHEAT, 0.344)
    for x in [-1.543, 0.391]:
        trim(m, x, 0.268, 5.189, 0.196, 2.591, SOOT, 0.17)
        for i in range(4):
            trim(
                m,
                x,
                0.315,
                5.972 + i * 0.417,
                0.173,
                0.246,
                LIGHT if i % 2 else CONCRETE,
                0.076,
            )
    trim(m, -0.398, 1.166, 7.42, 2.664, 0.873, (171, 54, 32), 0.238)
    for t in np.linspace(0, math.tau, 29)[:-1]:
        m.poly(
            [
                (-0.398, -1.188, 7.861),
                *[
                    (0.613 * math.cos(u) - 0.398, -1.188, 7.861 + 0.328 * math.sin(u))
                    for u in [t, t + math.pi / 14]
                ],
            ],
            SILL,
            "paint",
        )
    trim(m, -0.398, 1.219, 7.848, 0.84, 0.068, CHOC, 0.067)
    # Short pavement bench and the freestanding ice-cream display.
    strip(m, -1.26, -1.441, 5.431, 1.024, 0.392, 0.076, WHEAT)
    for x in (-1.654, -0.866):
        for y in (-1.322, -1.543):
            strip(m, x, y, 4.942, 0.063, 0.068, 0.544, WHEAT)
    for y in (5.645, 5.777):
        strip(m, -1.26, -1.279, y, 1.025, 0.072, 0.096, WHEAT)
    for x in (-1.654, -0.866):
        strip(m, x, -1.276, 5.443, 0.065, 0.069, 0.407, WHEAT)
    for i in range(9):
        w = 0.166 + i * 0.041
        strip(m, 1.495, -0.987, 5.015 + i * 0.08, w, w, 0.083, REDWALL)
    for i in range(6):
        w = 0.563 - i * 0.088
        strip(m, 1.495 + 0.021 * i, -0.987, 5.732 + i * 0.103, w, w, 0.112, LIGHT)
    trim(m, 1.613, 0.121, 7.903, 0.091, 2.194, INK, 0.173)


def satellite(m, x, z):
    rod(m, (x, -0.048, z - 0.138), (x, -0.457, z), 0.031, GREY)
    for t in np.linspace(0, math.tau, 15)[:-1]:
        m.poly(
            [
                (x, -0.441, z),
                *[
                    (x + 0.212 * math.cos(u), -0.557, z + 0.246 * math.sin(u))
                    for u in [t, t + math.pi / 7]
                ],
            ],
            INK,
            "paint",
        )


def middle(m, p, q, g):
    z = lambda x, y: 11.412 - 0.466 * abs(x)
    for pt in [slice_plan(p, x1=0, y0=2.665), slice_plan(p, x0=0, y0=2.665)]:
        roof(m, pt, 4.771, z, CREAM, SOOT)
    for pt in [slice_plan(p, x1=0, y1=2.665), slice_plan(p, x0=0, y1=2.665)]:
        roof(m, pt, 4.771, lambda x, y: min(z(x, y), 10.128 + y * 0.482), CREAM, SOOT)
    trim(m, 0, 0.13, 9.972, 5.239, 0.389, CREAM, 0.164)
    win(m, -0.591, 8.612, 2.189, 1.417, 2, 1, ICE, 0.164, (103, 122, 129))
    trim(m, -0.594, 0.225, 8.51, 2.383, 0.113, SILL, 0.192)
    trim(m, -2.523, 0.156, 7.79, 0.104, 2.564, SLATE, 0.2)
    canopy(m, 5.202, 1.537, 8.047, (120, 72, 54))
    win(m, -0.291, 5.551, 3.331, 1.713, 2, 1, ICE, 0.172, DARK)
    trim(m, -0.293, 0.215, 5.444, 3.427, 0.124, ICE, 0.244)
    trim(m, 1.952, 0.091, 4.977, 1.012, 2.443, GREY, 0.151)
    trim(m, 2.138, 0.14, 5.979, 0.054, 0.471, IRON, 0.058)
    satellite(m, 1.837, 8.417)
    trim(m, 1.826, 0.185, 9.681, 0.19, 0.48, SLATE, 0.225)


def service(m, p, q, g):
    for x0, x1 in [(-20, -9.01), (-9.01, 5.628)]:
        for a in [
            slice_plan(p, x0=x0, x1=x1, y1=2.371),
            slice_plan(p, x0=x0, x1=x1, y0=2.371),
        ]:
            roof(
                m,
                a,
                4.65,
                lambda x, y: min(
                    11.695 - 0.603 * abs(y - 2.371), 10.331 + 0.534 * (x + 11.59)
                ),
                REDWALL,
                SLATE,
                "brick",
            )
    for a in [slice_plan(p, x0=5.628, x1=8.404), slice_plan(p, x0=8.404)]:
        roof(
            m,
            a,
            4.65,
            lambda x, y: 11.853 - 0.438 * abs(x - 8.404),
            REDWALL,
            TILE,
            "brick",
        )
    # Narrow, worn end facing the market, separated from the brick service return.
    w = frame(m, q[0], q[1])
    trim(m, 0, 0.128, 4.661, w, 5.784, (192, 178, 155), 0.181)
    trim(m, 0, 0.199, 10.341, w, 0.117, GREY, 0.241)
    for x in [-1.435, 1.172]:
        win(m, x, 8.49, 1.176, 1.459, 2, 1, ICE, 0.174, (86, 97, 94))
        trim(m, x, 0.218, 8.381, 1.26, 0.101, ICE, 0.139)
    win(m, -1.225, 5.743, 1.765, 1.681, 2, 1, LIGHT, 0.189, DARK)
    trim(m, 1.313, 0.202, 4.896, 1.655, 2.586, INK, 0.264)
    trim(m, 1.287, 0.283, 7.421, 1.867, 0.159, SLATE, 0.301)
    for x in (-0.684, -0.291, 0.119, 0.366, 2.191):
        trim(m, x, 0.133, 7.87 + 0.732 * math.sin(6 * x), 0.079, 1.648, METAL, 0.027)
    satellite(m, -0.037, 8.986)
    m.angles.pop()
    for x in (-7.131, 1.204, 6.078):
        win(m, x, 8.601, 1.262, 0.922, 2, 1, LIGHT, 0.159, DARK)
    trim(m, 11.347, 0.116, 4.975, 0.117, 5.203, INK, 0.188)
    trim(m, -3.497, 0.083, 4.791, 2.487, 2.697, SOOT, 0.114)
    trim(m, -3.517, 0.176, 7.423, 2.721, 0.178, SLATE, 0.206)


BUILDERS = {"counter": counter, "middle": middle, "service": service}


def blockers():
    s = next(
        it["design"] for it in STUDY.values() if it["design"]["style"] == "counter"
    )
    _, mid, ax = locality(s)
    return [
        (*map(float, mid + ax @ [x, -d]), r)
        for x, d, r in [
            (-1.519, 1.431, 0.343),
            (-1.018, 1.431, 0.343),
            (1.481, 0.96, 0.352),
        ]
    ]


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
