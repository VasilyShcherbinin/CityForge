"""Commercial Road restaurant opposite Mayflower Halls.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See prive.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import lamp, rain
from city_swift import locality
from city_westplots import frame, rod, roof, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/prive.json").read_bytes())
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

HONEY = (172, 133, 82)
CREAM = (224, 218, 200)
SLATE = (70, 66, 62)
JET = (38, 38, 39)
TAN = (134, 91, 62)
BLOOM = (139, 88, 142)
SOIL = (94, 86, 52)


def sash(m, x, z, w, h, framecol=JET):
    win(m, x, z, w, h, 1, 2, framecol, 0.166, (57, 66, 70))
    trim(m, x, 0.192, z - 0.156, w + 0.203, 0.153, framecol, 0.25)
    trim(m, x, 0.133, z + h + 0.083, w + 0.279, 0.236, (190, 150, 102), 0.16, "brick")


POSTS = ((-3.062, -2.569), (-1.157, -2.54), (0.726, -2.53), (2.621, -2.507))


def blockers():
    _, mid, ax = locality(next(iter(STUDY.values()))["design"])
    return [(*(mid + ax @ np.array([x, y])), 0.163) for x, y in POSTS]


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    frame(m, s["a"], s["b"])
    g = s["ground"]
    # Side gable rises behind the low parapet. The narrower rear section has
    # a second ridge along the perpendicular axis.
    for a, b in [(-1, 6.041), (6.041, 12.419)]:
        roof(
            m,
            p.intersection(sh.box(-8, a, 8, b)),
            g - 0.323,
            lambda x, y: 25.718 - 0.762 * abs(y - 6.041),
            HONEY,
            SLATE,
            "brick",
        )
    for a, b in [(-8, -0.36), (-0.36, 8)]:
        roof(
            m,
            p.intersection(sh.box(a, 12.419, b, 17)),
            g - 0.164,
            lambda x, y: 22.398 - 0.458 * abs(x + 0.36),
            HONEY,
            SLATE,
            "brick",
        )
    rod(m, (-4.043, 6.042, 25.718), (3.579, 6.042, 25.718), 0.102, BRICK)
    trim(m, 0, 0.137, 20.877, 7.617, 0.636, HONEY, 0.254, "brick")
    trim(m, 0, 0.192, 21.447, 7.714, 0.119, GREY, 0.377)
    trim(m, 0, 0.154, 20.649, 7.636, 0.096, TAN, 0.172, "brick")
    for x in (-2.413, 0.018, 2.474):
        sash(m, x, 17.714, 1.016, 2.273)
    trim(m, 0, 0.156, g - 0.12, 6.683, 3.37, JET, 0.277)
    win(m, -0.053, g + 0.409, 6.051, 2.447, 5, 1, JET, 0.213, DARK)
    trim(m, -0.037, 0.245, g + 0.099, 1.579, 2.589, INK, 0.223)
    for x in (-0.39, 0.307):
        win(m, x, g + 0.32, 0.583, 2.179, 1, 1, JET, 0.292, DARK)
        trim(m, 0.365 * x, 0.371, g + 1.107, 0.047, 0.563, LIGHT, 0.091)
    trim(m, 0, 0.235, 16.657, 6.704, 0.552, JET, 0.325)
    sign(m, "PRIVE", 0, 0.259, 16.942, 2.658, 0.309, ICE)
    rain(m, -3.614, g, 21.39, INK)
    # Two sides of the black projecting plaque and bracket.
    strip(m, 3.598, -0.446, 17.651, 0.141, 1.197, 0.083, JET)
    strip(m, 3.596, -0.64, 16.716, 0.122, 0.926, 0.939, JET)
    for a, b in [
        ((3.689, -1.097), (3.689, -0.177)),
        ((3.507, -0.177), (3.507, -1.097)),
    ]:
        frame(m, a, b)
        trim(m, 0, 0.017, 16.733, 0.911, 0.884, JET, 0.14)
        for j, t in enumerate(("PRIVE", "BAR", "RESTAURANT")):
            sign(m, t, 0.01, 0.039, 17.405 - 0.238 * j, 0.812, 0.211 - j * 0.048, ICE)
        m.angles.pop()
    # End elevation visible to the right of ArchitecturePLB's Mayflower photo.
    frame(m, q[2], q[3])
    trim(m, -4.986, 0.079, 20.788, 2.618, 0.927, HONEY, 0.301, "brick")
    trim(m, -4.97, 0.146, 21.634, 2.682, 0.129, SLATE, 0.281)
    for x in (-5.574, -4.361):
        sash(m, x, 17.869, 0.842, 1.982, CREAM)
        sash(m, x, 14.621, 0.846, 2.013, JET)
    for x in (0.986, 3.571):
        sash(m, x, 17.979, 0.967, 1.974, CREAM)
    for x in (-1.241, -0.231):
        sash(m, x, 21.626, 0.836, 1.216, CREAM)
    trim(m, -0.753, 0.222, 21.421, 2.413, 0.164, JET, 0.262)
    trim(m, -0.739, 0.228, 22.938, 2.361, 0.178, CREAM, 0.294)
    trim(m, -2.037, 0.163, 17.049, 1.235, 0.759, CREAM, 0.201)
    trim(m, -2.024, 0.209, 17.737, 1.393, 0.119, CREAM, 0.22)
    lamp(m, -2.136, 16.557)
    # Shadow rim of the oval plaque seen below the loft sill.
    for d, c, scale in [(0.149, INK, 1), (0.177, CREAM, 0.91)]:
        for i in range(24):
            t = i * math.tau / 24
            u = (i + 1) * math.tau / 24
            m.poly(
                [
                    (-0.759, -d, 20.671),
                    (
                        -0.759 + 0.797 * scale * math.cos(t),
                        -d,
                        20.671 + 0.402 * scale * math.sin(t),
                    ),
                    (
                        -0.759 + 0.797 * scale * math.cos(u),
                        -d,
                        20.671 + 0.402 * scale * math.sin(u),
                    ),
                ],
                c,
                "paint",
            )
    for x in (-0.756, 1.282, 3.357):
        win(m, x, 14.161, 1.741, 2.669, 2, 1, JET, 0.201, DARK)
        for side in (-1, 1):
            trim(m, x + side * 0.937, 0.308, 13.845, 0.193, 3.082, CREAM, 0.362)
            trim(m, x + side * 0.937, 0.368, 16.812, 0.28, 0.216, CREAM, 0.396)
    trim(m, 1.326, 0.813, 16.924, 6.536, 0.169, JET, 0.916)
    for x in np.arange(-1.622, 4.28, 0.391):
        strip(m, x, -0.48, 17.112, 0.383, 0.433, 0.214, SOIL)
        for t in (-1, 1):
            strip(
                m,
                x + 0.128 * t,
                -0.635,
                17.239 + 0.065 * math.sin(x * 11),
                0.088,
                0.144,
                0.151,
                BLOOM if t < 0 else OCHRE,
            )
    for x in (-3.715, 5.808):
        rain(m, x, 13.86, 21.537, INK)
    trim(m, -4.138, 1.417, 13.398, 4.332, 1.707, HONEY, 0.281, "brick")
    trim(m, -4.133, 1.452, 15.041, 4.371, 0.117, TAN, 0.373)
    m.angles.pop()
    for j, (x, y) in enumerate(POSTS):
        z = 13.441 + j * 0.074
        for bot, h, r in [
            (-0.468, 1.231, 0.071),
            (0.757, 0.074, 0.093),
            (0.825, 0.073, 0.124),
            (0.891, 0.052, 0.086),
        ]:
            rod(m, (x, y, z + bot), (x, y, z + bot + h), r, JET, 8)
    m.angles.pop()
