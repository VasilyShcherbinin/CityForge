"""Hoglands Park pavilion. Local +Y from the cricket pitch to the path.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See hoglands.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap, rain
from city_swift import locality
from city_westplots import frame, rod, shrub, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/hoglands.json").read_bytes())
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


WOOD = (119, 96, 73)
ROOF = (57, 91, 76)
FELT = (47, 76, 65)
SOFFIT = (179, 179, 151)
PALE = (173, 177, 166)
ZINC = (79, 88, 85)
MOSS = (111, 136, 82)
RUST = (183, 88, 53)
SUN = (202, 164, 69)
LINE = (56, 67, 71)
SEA = (82, 128, 133)
GRASS = (118, 153, 81)


def ellipse(m, x, z, a, b, depth, c):
    t = np.linspace(0, 2 * math.pi, 17)
    m.poly(
        [(x + a * math.cos(u), -depth, z + b * math.sin(u)) for u in t[:-1]], c, "paint"
    )


def mural(m, w, side):
    # Original geometric sports and park motifs in the observed palette.
    # Leave the side doors and the grilled openings legible.
    for direction in (-1, 1):
        for i, c in enumerate((MOSS, GRASS, SEA)):
            x = direction * (w * 0.36 - 0.311 * i)
            ellipse(m, x, 4.938, 0.944, 0.563 - i * 0.092, 0.098 + 0.008 * i, c)
        if not side % 2:
            x = direction * 2.866
            ellipse(m, x, 5.834, 1.223, 1.168, 0.089, RUST if direction < 0 else SEA)
            for i in range(4):
                v = i * 0.153
                m.poly(
                    [
                        (x - 0.982, -0.107, 5.124 + v),
                        (x + 0.996, -0.107, 5.947 + v),
                        (x + 1.02, -0.107, 6.061 + v),
                        (x - 0.977, -0.107, 5.224 + v),
                    ],
                    SUN if i == 1 else LIGHT,
                    "paint",
                )
            ellipse(m, x + 0.198, 6.329, 0.408, 0.408, 0.126, LINE)
            ellipse(m, x + 0.198, 6.329, 0.334, 0.334, 0.134, ICE)
            ellipse(m, x + 0.198, 6.329, 0.158, 0.158, 0.145, SUN)
            for angle in np.arange(0, 2 * math.pi, math.tau / 5):
                ellipse(
                    m,
                    x + 0.198 + 0.252 * math.cos(angle),
                    6.329 + 0.252 * math.sin(angle),
                    0.069,
                    0.067,
                    0.155,
                    LINE,
                )
        else:
            x = direction * (w * 0.365)
            trim(m, x, 0.094, 4.872, 0.213, 1.78, WOOD)
            for i in (0, 1, 2):
                ellipse(
                    m,
                    x + direction * (i % 2 - 0.5) * 0.347,
                    5.646 + i * 0.412,
                    0.62,
                    0.676,
                    0.115 + i * 0.008,
                    (SEA, ROOF, MOSS)[i],
                )


def eaves(m, w, side):
    trim(m, 0, 0.661, 7.449, w + 1.234, 0.166, SOFFIT, 0.745)
    trim(m, 0, 0.754, 7.492, w + 1.451, 0.122, ZINC, 0.168)
    for x in np.linspace(-w / 2 + 0.368, w / 2 - 0.368, 10 if side % 2 == 0 else 6):
        trim(m, x, 0.186, 7.072, 0.073, 0.54, SOFFIT, 0.214)
        rod(m, (x, -0.076, 7.074), (x, -0.517, 7.459), 0.053, SOFFIT, 6)
        trim(m, x, 0.523, 7.41, 0.098, 0.092, ICE, 0.551)
    for z in (5.029, 5.221):
        trim(m, 0, 0.124, z, w + 0.054, 0.102, SOFFIT, 0.178)
    for x in (-w * 0.5 + 0.066, w * 0.5 - 0.066):
        trim(m, x, 0.107, 4.111, 0.144, 3.386, ZINC, 0.191)
    if side % 2 == 0:
        x = w / 2 - 0.594
        rod(m, (x, -0.712, 7.511), (x, -0.153, 7.129), 0.058, ZINC)
        rain(m, x, 4.226, 7.129, ZINC)


def pavilion(m, p, q, g):
    # The single-section low apron is about 2.35m deep. A second steeper
    # section climbs to 9.9 m. Recorded last returns mix canopy and slate.
    m.angles.append((0, 0, 4.489))
    b = 5.943
    d = 3.157
    m.box(0, 0, 3.596, b * 2 + 0.103, d * 2 + 0.107, 1.47, (126, 149, 132), "stone")
    m.box(0, 0, 5.049, b * 2, d * 2, 2.543, PALE, "stone")
    for i in range(4):
        x, y = (b, d) if i % 2 == 0 else (d, b)
        w = x * 2
        m.angles.extend([(math.pi / 2 * i, 0, 0), (0, 0, -y)])
        mural(m, w, i)
        eaves(m, w, i)
        for t in (
            (-4.783, -3.721, -1.362, 1.364, 3.722, 4.778)
            if i % 2 == 0
            else (-1.752, 1.754)
        ):
            win(m, t, 5.866, 0.641, 1.248, 3, 5, SOFFIT, 0.215, (63, 74, 73))
            trim(m, t, 0.297, 5.736, 0.874, 0.123, SOFFIT, 0.324)
            for u in np.arange(-0.261, 0.32, 0.094):
                trim(m, t + u, 0.25, 5.853, 0.019, 1.281, PALE, 0.041)
        if i in (1, 2, 3):
            trim(m, 0, 0.144, 4.457, 1.324, 2.332, ROOF, 0.203)
            for s in (-1, 1):
                trim(m, 0.319 * s, 0.183, 4.494, 0.599, 2.171, (108, 134, 127), 0.126)
                trim(m, 0.079 * s, 0.264, 5.424, 0.059, 0.18, DARK, 0.115)
            win(m, 0, 6.901, 1.187, 0.382, 5, 2, SOFFIT, 0.247, DARK)
        else:
            win(m, 0, 6.328, 1.188, 0.696, 5, 3, SOFFIT, 0.245, DARK)
            ellipse(m, 0, 5.674, 0.51, 0.51, 0.192, LINE)
            ellipse(m, 0, 5.674, 0.424, 0.424, 0.211, RUST)
        m.angles.pop()
        m.angles.pop()
    # Continuous apron, short side steps and white risers. Grade stays at ODN.
    for s in (-1, 1):
        strip(m, 0, s * (d + 0.41), 4.064, 12.464, 1.031, 0.46, SOFFIT)
        strip(m, 0, s * (d + 1.139), 4.026, 12.994, 0.623, 0.351, GREY)
        strip(m, 0, s * (d + 1.386), 4.274, 13.025, 0.091, 0.137, WOOD)
        strip(m, s * 6.283, 0, 4.077, 0.618, 2.181, 0.434, SOFFIT)
        strip(m, s * 6.764, 0, 4.027, 0.437, 2.389, 0.362, GREY)
    for s in (-1, 1):
        a = (-6.632, s * 3.906, 7.565)
        t = (6.632, s * 3.906, 7.565)
        c = (4.597, s * 1.198, 8.762)
        d1 = (-4.597, s * 1.198, 8.762)
        m.poly([a, t, c, d1] if s < 0 else [d1, c, t, a], ROOF, "paint")
        m.poly(
            [d1, c, (4.597, 0, 9.861), (-4.597, 0, 9.861)]
            if s < 0
            else [(-4.597, 0, 9.861), (4.597, 0, 9.861), c, d1],
            FELT,
            "paint",
        )
        pts = [
            (s * 6.632, -3.906, 7.565),
            (s * 6.632, 3.906, 7.565),
            (s * 4.597, 1.198, 8.762),
            (s * 4.597, -1.198, 8.762),
        ]
        m.poly(pts if s > 0 else pts[::-1], ROOF, "paint")
        for u in (-1, 1):
            rod(
                m,
                (s * 6.632, u * 3.906, 7.584),
                (s * 4.597, u * 1.198, 8.779),
                0.044,
                FELT,
            )
        for v in np.linspace(-4.497, 4.497, 41):
            rod(m, (v, s * 3.9, 7.564), (v, s * 1.199, 8.768), 0.012, FELT, 5)
        # Side gablets with light bargeboards on the two dark triangles.
        pts = [
            (s * 4.596, -1.213, 8.752),
            (s * 4.596, 1.213, 8.752),
            (s * 4.596, 0, 9.861),
        ]
        m.poly(pts if s > 0 else pts[::-1], FELT, "paint")
        for u in (-1, 1):
            rod(m, (s * 4.615, u * 1.213, 8.751), (s * 4.615, 0, 9.867), 0.056, ICE)
        pts = [
            (-0.937, s * 2.05, 8.383),
            (0.937, s * 2.05, 8.383),
            (0, s * 2.05, 9.322),
        ]
        m.poly(pts if s < 0 else pts[::-1], FELT, "paint")
        rod(m, pts[0], pts[1], 0.053, SOFFIT)
        for u in (-1, 1):
            rod(m, (u * 0.937, s * 2.05, 8.39), pts[-1], 0.052, SOFFIT)
            pane = [
                (u * 0.937, s * 2.05, 8.383),
                pts[-1],
                (0, s * 0.512, 9.322),
                (u * 0.937, s * 0.512, 8.383),
            ]
            m.poly(pane if s * u > 0 else pane[::-1], ROOF, "paint")
    rod(m, (-4.641, 0, 9.863), (4.641, 0, 9.863), 0.067, FELT)
    for x in (-5.481, -4.783, -4.024):
        shrub(m, x, -2.992, 4.232, 0.534, 0.51)
    # Dark litter bin, squat body and yellow opening at corner of the apron.
    strip(m, 5.537, -3.981, 4.495, 0.674, 0.476, 1.086, LINE)
    strip(m, 5.537, -3.981, 5.551, 0.721, 0.538, 0.077, GREY)
    strip(m, 5.537, -4.244, 5.344, 0.458, 0.174, 0.141, GOLD)
    strip(m, 5.537, -4.281, 4.914, 0.392, 0.112, 0.263, ICE)
    m.angles.pop()


BUILDERS = {"pavilion": pavilion}


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
