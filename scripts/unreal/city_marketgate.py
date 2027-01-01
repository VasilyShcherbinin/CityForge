"""Kingsland Market corner, including the shelter located by 2024 EA returns."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_obelisk import hipped
from city_swift import WHITE, locality
from port_canal import trim
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/marketgate.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


BUFF = (185, 146, 93)
RED = (150, 76, 49)
CLAY = (139, 71, 51)
SAND = (197, 178, 132)
ALLOY = (153, 156, 154)
IVORY = (204, 202, 193)
GLASS = (62, 74, 84)
SLATE = (72, 71, 65)
ASH = (146, 138, 119)
DARKRED = (117, 61, 47)


EMERALD = (40, 81, 84)


def blockers():
    s = next(s["design"] for s in STUDY.values() if s["design"]["style"] == "corner")
    _, cen, ax = locality(s)
    return [
        (*(cen + ax @ np.array([x, y])), r)
        for x, y, r in [
            *[(x, 1.182, 0.234) for x in np.arange(20.083, 24.463, 0.368)],
            *[
                (x, y, 0.197)
                for x in [20.087, 24.305]
                for y in (-0.219, 0.142, 0.494, 0.854)
            ],
            (24.617, -0.446, 0.159),
        ]
    ]


def shelter(m):
    # OSM 1071065101 on the east side. The canopy plane is measured
    # independently of the main building, 7.49-7.62 m ODN.
    for x in [20.087, 21.493, 22.899, 24.305]:
        trim(m, x, -1.123, 4.74, 0.073, 2.591, EMERALD, 0.087)
        if x in (20.087, 24.305):
            trim(m, x, 0.293, 4.771, 0.084, 2.558, EMERALD, 0.088)
            m.box(x, 0.449, 5.391, 0.033, 1.361, 1.932, GLASS, "glass")
            m.box(x, 0.449, 6.204, 0.071, 1.512, 0.091, EMERALD, "paint")
        for a, b in pairwise(np.linspace(-0.478, 1.395, 8)):

            def level(y):
                return 7.613 - 0.31 * (y - 0.458) ** 2

            rod(m, (x, a, level(a)), (x, b, level(b)), 0.036, EMERALD, 6)
            if x == 20.087:
                m.poly(
                    [
                        (20.031, a, level(a)),
                        (24.361, a, level(a)),
                        (24.361, b, level(b)),
                        (20.031, b, level(b)),
                    ],
                    ALLOY,
                    "plain",
                )
    trim(m, 22.196, -1.142, 5.358, 4.218, 1.958, GLASS, 0.034, "glass")
    trim(m, 22.196, -1.089, 6.215, 4.218, 0.093, EMERALD, 0.071)
    trim(m, 22.196, 0.518, 7.267, 4.349, 0.112, EMERALD, 0.088)
    trim(m, 22.196, -0.573, 5.437, 2.731, 0.089, RED, 0.416)
    for x in (21.153, 23.298):
        trim(m, x, -0.684, 4.807, 0.084, 0.642, EMERALD, 0.111)
    trim(m, 24.617, 0.496, 4.781, 0.083, 3.359, IVORY, 0.098)
    trim(m, 24.617, 0.571, 7.726, 0.718, 0.483, WHITE, 0.098)
    trim(m, 24.617, 0.598, 7.771, 0.714, 0.113, (53, 94, 154), 0.055)


def corner(m, p):
    # Four roof directions meet at the tower, two ridges and stepped yard.
    hip = p.intersection(sh.box(-12, -1, -3.258, 6.799))
    hipped(
        m, hip, (-11.394, -0.092, -3.237, 6.889), 3.969, 13.106, 14.677, BUFF, "brick"
    )
    m.box(-7.304, 3.527, 14.398, 1.655, 1.133, 0.358, SLATE, "tile")
    hipped(
        m,
        p.intersection(sh.box(-3.258, -1, 12, 6.799)),
        (-3.303, -0.013, 11.579, 6.827),
        3.955,
        10.481,
        12.014,
        RED,
        "brick",
    )
    zone(
        m,
        p.intersection(sh.box(-12, 6.799, -1.608, 24)),
        (-11.491, 6.799, -1.237, 24),
        3.903,
        10.531,
        12.679,
        RED,
    )
    zone(m, p, (-1.608, 6.799, 12, 22), 3.956, 11.167, 11.167, RED)
    # White casements and narrow metal eaves on the bus-stop side.
    trim(m, -7.304, 0.437, 13.026, 8.459, 0.141, SLATE, 0.518)
    trim(m, 4.031, 0.385, 10.423, 15.437, 0.137, SLATE, 0.459)
    trim(m, -3.296, 0.086, 4.891, 1.085, 5.584, SAND, 0.173, "brick")
    for x in (-9.339, -7.411, -5.483):
        trim(m, x, 0.115, 8.293, 1.357, 2.952, SAND, 0.159, "brick")
        win(m, x, 8.432, 1.029, 2.718, 1, 2, IVORY, 0.235, GLASS)
        win(m, x, 5.219, 1.029, 1.891, 1, 1, IVORY, 0.197, GLASS)
        trim(m, x, 0.155, 7.867, 1.064, 0.153, DARKRED, 0.211)
    trim(m, -8.352, 1.101, 7.178, 4.254, 0.162, ALLOY, 1.289)
    for x in np.linspace(-1.593, 9.971, 6):
        for z in (5.968, 8.676):
            win(m, x, z, 1.08, 1.45, 1, 1, IVORY, 0.164, GLASS)
    for x in (-2.947, 10.968):
        trim(m, x, 0.107, 4.903, 0.104, 5.568, SLATE, 0.144)
    q = list(p.exterior.coords)
    for i, j, num in ((0, 1, 3), (2, 3, 2), (4, 5, 1), (6, 7, 3), (7, 8, 4), (8, 9, 9)):
        span = frame(m, q[i], q[j])
        for k in range(num):
            x = span * ((k + 0.5) / num - 0.5)
            if i == 8 and k >= 6:
                win(m, x, 8.421, 1.183, 2.657, 1, 2, IVORY, 0.165, GLASS)
            else:
                win(m, x, 8.716, 1.173, 1.352, 1, 2, IVORY, 0.172, GLASS)
            if i == 0:
                trim(m, x, 0.083, 5.163, span / num, 3.257, IVORY, 0.168)
            else:
                win(m, x, 5.748, 1.173, 1.589, 1, 2, IVORY, 0.161, GLASS)
        m.angles.pop()
    shelter(m)


def store(m, p):
    zone(m, p, (-15, -11.541, 4, 4.121), 3.808, 8.153, 10.023, RED, "brick", 1)
    trim(m, 0, 0.186, 8.97, 6.443, 0.152, SLATE, 0.255)
    for x in (-1.454, 1.454):
        trim(m, x, 0.092, 5.034, 2.577, 2.417, DARKRED, 0.162)
        trim(m, x, 0.151, 7.412, 2.763, 0.145, SLATE, 0.187)
        for z in np.arange(5.257, 7.283, 0.271):
            trim(m, x, 0.126, z, 2.489, 0.053, RED, 0.057)
        trim(m, x, 0.513, 7.527, 2.869, 0.079, ALLOY, 0.635)


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    if s["style"] == "corner":
        corner(m, p)
    else:
        store(m, p)
    m.angles.pop()
