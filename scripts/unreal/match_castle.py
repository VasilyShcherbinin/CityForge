"""Castle Square and the surviving Castle Lane elevations in ENU metres."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from old_west import lights
from precinct_north import frame, logo, rod
from west_bugle import door, zone

CHAMBERS = "way/184117990"
LANE = "way/184117994"
WHITE = "way/184117992"
KEEP = ("way/184120221", "way/184120220", "way/184120219")
HOUSE = "way/184120203"
EAST = "way/184120205"
WEST = "relation/2451927"
SQUARE = "way/184120202"
EDGES = {
    CHAMBERS: 0,
    LANE: 7,
    WHITE: 3,
    HOUSE: 8,
    EAST: 18,
    WEST: 18,
    SQUARE: 8,
    **dict.fromkeys(KEEP, 0),
}
KEYS = set(EDGES)
REPLACE = KEYS - {EAST, WEST}
RED = (139, 65, 44)
PALE = (224, 220, 205)
LIME = (199, 193, 173)
INK = (40, 42, 40)
CORN = (116, 98, 77)
SLATE = (67, 67, 65)
TILE = (116, 62, 40)
BROWN = (94, 45, 34)


@lru_cache
def plans():
    return {
        r["id"]: np.array(r["outline"][0])
        for r in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if r["id"] in KEYS
    }


def trim(m, x, z, w, h, d=0.14, c=PALE):
    m.box(x, -d * 0.5, z, w, d + 0.018, h, c, "paint")


def sash(m, x, z, w, h, d=0.11, n=3, v=4, c=PALE):
    lights(m, x, d, z, w, h, n, v, c)
    m.box(x, -d - 0.056, z + 0.5 * h, w, 0.078, 0.059, c, "paint")
    trim(m, x, z - 0.136, w + 0.195, 0.126, d + 0.152, LIME)


def rail(m, a, b, z, d):
    for x in np.linspace(a, b, round((b - a) * 6) + 1):
        m.box(x, -d, z, 0.025, 0.025, 0.963, INK, "paint")
    for rise in [0.1, 0.948]:
        m.box((a + b) / 2, -d, z + rise, b - a, 0.046, 0.052, INK, "paint")


def arch(m, x, z):
    # Paired white transoms beneath shallow brick segmental arches.
    sash(m, x, z, 2.08, 1.91, 0.115, 6, 5)
    for off in [-0.352, 0.352]:
        m.box(x + off, -0.17, z, 0.059, 0.093, 1.98, PALE, "paint")
    for a, b in pairwise(np.linspace(-1.04, 1.04, 13)):
        u = (x + a, -0.142, z + 1.89 + 0.185 * (1 - a * a))
        v = (x + b, -0.142, z + 1.89 + 0.185 * (1 - b * b))
        m.poly(
            [(x + a, -0.142, z + 1.86), (x + b, -0.142, z + 1.86), v, u],
            (62, 78, 87),
            "glass",
        )
        rod(m, u, v, 0.052, PALE, 5)
        rod(
            m,
            (u[0], u[1], u[2] + 0.14),
            (v[0], v[1], v[2] + 0.14),
            0.095,
            RED,
            6,
            "brick",
        )
    for off in [-0.694, -0.347, 0, 0.347, 0.694]:
        m.box(
            x + off,
            -0.16,
            z + 1.82,
            0.042,
            0.042,
            0.252 - 0.185 * off * off,
            PALE,
            "paint",
        )


def dormer(m, x):
    m.box(x, 0.04, 18.62, 2.129, 1.08, 2.683, INK, "tile")
    sash(m, x, 18.89, 1.83, 2.137, 0.556, 4, 4)
    trim(m, x, 18.693, 2.16, 0.126, 0.637)
    trim(m, x, 21.07, 2.18, 0.23, 0.684)
    trim(m, x, 21.3, 2.29, 0.083, 0.726, LIME)
    for sign in [-1, 1]:
        trim(m, x + sign * 0.978, 18.77, 0.101, 2.288, 0.597)
    trim(m, x, 18.887, 0.099, 2.136, 0.623)


def mansard(m, w):
    # Shingle courses on the steep roof cheeks, dormers stand clear.
    for i in range(20):
        v = i / 20
        depth = 0.36 - 0.29 * v
        m.box(
            w / 2,
            -depth * 0.5,
            18.37 + 2.789 * v,
            w,
            depth,
            0.14,
            (74 - i % 3 * 4, 72 - i % 3 * 4, 67 - i % 3 * 4),
            "tile",
        )
    for x in [w * 0.046, w * 0.284, w * 0.523, w * 0.718, w * 0.927]:
        m.box(x, -0.361, 18.524, 0.242, 0.253, 0.213, SLATE, "plain")
    for z, d in [(18.149, 0.315), (18.31, 0.411), (21.164, 0.216), (21.37, 0.233)]:
        trim(m, w / 2, z, w, 0.065, d, PALE)


def lantern(m, x, z):
    rod(m, (x, 0, z), (x, -0.65, z), 0.044, INK)
    rod(m, (x, -0.66, z), (x, -0.66, z + 0.62), 0.194, (191, 166, 128), 4, "glass")
    for a in [-1, 1]:
        rod(m, (x + a * 0.086, -0.746, z), (x + a * 0.18, -0.84, z + 0.62), 0.025, INK)
    m.box(x, -0.66, z + 0.61, 0.42, 0.42, 0.091, INK, "paint")
    rod(m, (x, -0.66, z + 0.66), (x, -0.66, z + 0.86), 0.061, INK)


def chamber_face(m, w, back=False):
    for z, h, d, c in [
        (14.62, 0.13, 0.21, CORN),
        (17.01, 1.124, 0.118, PALE),
        (18.17, 0.207, 0.196, LIME),
        (21.16, 0.25, 0.19, PALE),
    ]:
        trim(m, w / 2, z, w, h, d, c)
    if not back:
        trim(m, w / 2, 7.61, w, 3.79, 0.044)
    else:
        # Rear DTM reaches 12.3 m ODN. Retain the slope, stepping the
        # white plinth rather than drawing a basement below the pavement.
        trim(m, w / 2, 10.87, w, 1.836, 0.069)
        trim(m, w / 2, 12.656, w, 0.09, 0.147, LIME)
        for x in [w * 2 / 7, w * 5 / 7]:
            rod(m, (x, -0.179, 11.44), (x, -0.179, 18.371), 0.06, INK, 8)
        trim(m, w / 2, 17.8, w * 3 / 7, 0.191, 0.431)
        for x in np.linspace(w * 2 / 7, w * 5 / 7, 22):
            trim(m, x, 17.665, 0.089, 0.167, 0.344, LIME)
    mansard(m, w)
    for i in range(7):
        x = w * (i + 0.5) / 7
        if i != 4 or back:
            if back:
                sash(m, x, 12.879, 1.882, 1.344, 0.125, 6, 4)
                for sign in [-1, 1]:
                    rod(
                        m,
                        (x, -0.097, 14.475),
                        (x + sign * 0.977, -0.097, 14.329),
                        0.077,
                        RED,
                        5,
                        "brick",
                    )
                trim(m, x, 14.358, 0.193, 0.201, 0.211, LIME)
            else:
                arch(m, x, 11.47)
            for s in [-1, 1]:
                sash(m, x + s * 0.625, 14.88, 0.894, 2.069, 0.102, 3, 4)
        if not back or i in (2, 3, 4):
            dormer(m, x)
    if back:
        for x in [w / 7, w * 6 / 7]:
            m.box(x, -0.183, 18.36, 5.76, 0.591, 2.95, RED, "brick")
            for sign in [-1, 1]:
                rod(
                    m,
                    (x + sign * 3, -0.531, 21.346),
                    (x, -0.531, 23.166),
                    0.081,
                    LIME,
                    5,
                )
            trim(m, x, 21.196, 6.118, 0.189, 0.65)
            sash(m, x, 18.68, 4.45, 2.251, 0.53, 12, 4)
            m.poly(
                [(x - 3, -0.53, 21.35), (x + 3, -0.53, 21.35), (x, -0.53, 23.16)],
                PALE,
                "paint",
            )
        return
    x = w * 4.5 / 7
    for u in [1.22, 2.42]:
        m.box(x, -u * 0.232, 7.93, 3.36, u * 0.42, 1.466 - u * 0.094, LIME, "ashlar")
    trim(m, x, 9.31, 3.32, 7.93, 0.093)
    for s in [-1, 1]:
        trim(m, x + s * 1.58, 9.33, 0.301, 3.254, 0.57)
        trim(m, x + s * 1.58, 12.468, 0.414, 0.135, 0.64)
    lights(m, x, 0.149, 9.541, 1.62, 2.843, 4, 6, PALE)
    m.box(x, -0.35, 8.05, 2.93, 0.701, 1.476, PALE, "ashlar")
    m.box(x, -0.77, 8.05, 2.93, 0.319, 1.306, LIME, "ashlar")
    trim(m, x, 9.535, 0.099, 2.841, 0.219)
    for side in [-1, 1]:
        trim(m, x + side * 0.415, 9.539, 0.812, 0.386, 0.219)
        trim(m, x + side * 0.132, 10.59, 0.034, 0.358, 0.273, CORN)
        trim(m, x + side * 0.416, 11.741, 0.816, 0.096, 0.222)
    for z in [12.61, 12.84, 14.719]:
        trim(m, x, z, 3.724, 0.086, 0.682, LIME)
    for j in range(8):
        trim(m, x - 1.11, 9.95 + 0.191 * j, 0.471, 0.175, 0.147, LIME)
        trim(m, x - 1.11, 10.053 + 0.191 * j, 0.361, 0.032, 0.169, INK)
    trim(m, x, 12.61, 3.53, 2.16, 0.571)
    for text, z, width in [("CASTLE", 13.994, 1.415), ("CHAMBERS", 13.452, 2.14)]:
        logo(m, text, x, 0.616, z, width * 1.128, 0.421, INK, None)
    for i in [-1, 0, 1]:
        sash(m, x + i * 1.064, 14.88, 0.849, 2.122, 0.519, 2, 5)
    trim(m, x, 17.04, 3.624, 0.22, 0.658)
    m.poly(
        [(x - 1.81, -0.619, 17.26), (x + 1.81, -0.619, 17.26), (x, -0.619, 18.11)],
        LIME,
        "paint",
    )
    for s in [-1, 1]:
        rod(m, (x + s * 1.812, -0.64, 17.27), (x, -0.64, 18.15), 0.099, PALE, 6)
    lantern(m, w * 6 / 7, 14.68)
    for a in [0.16, x - 1.959, w - 0.134]:
        rod(m, (a, -0.195, 8.16), (a, -0.195, 18.35), 0.074, INK, 8)


def chambers(m, p):
    # DSM shows a substantial step. The main block ends before the garages.
    w = 22.79
    zone(m, p, (-0.1, -0.05, w, 11.57), 6.97, 21.03, 23.627, RED, axis=1)
    zone(m, p, (w, -0.05, 33, 11.57), 6.94, 16.96, 16.96, RED)
    chamber_face(m, w)
    m.angles.append((math.pi, w, 11.518))
    chamber_face(m, w - 2.13, True)
    m.angles.pop()
    m.angles.append((math.pi / 2, w, 0))
    trim(m, 5.76, 17.01, 11.54, 1.156, 0.13)
    trim(m, 5.76, 18.189, 11.54, 0.208, 0.192, LIME)
    m.box(5.76, 0.019, 18.35, 11.52, 0.13, 2.83, SLATE, "tile")
    dormer(m, 3.92)
    arch(m, 3.61, 11.47)
    for x in [3.02, 4.24]:
        sash(m, x, 14.88, 0.905, 2.07)
    m.box(8.11, 0.03, 8.14, 0.89, 0.82, 14.37, RED, "brick")
    m.angles.pop()
    # Lower elevation behind the corner. The roof is intentionally flat.
    m.angles.append((math.pi, 32.578, 11.529))
    for x in [2.416, 7.408]:
        trim(m, x, 10.92, 4.783, 1.939, 0.158, LIME)
        trim(m, x, 15.988, 4.783, 0.711, 0.152)
        for u in [-1.204, 0, 1.204]:
            sash(m, x + u, 13.227, 1.04, 2.291, 0.185, 3, 4)
        for u in [-2.24, 2.24]:
            m.box(x + u, -0.113, 11.046, 0.308, 0.311, 5.931, BROWN, "brick")
    m.angles.pop()
    for x in [25.34, 30.04]:
        trim(m, x, 16.29, 4.63, 0.57)
        for z in [12.02, 14.32]:
            for s in [-1, 0, 1]:
                sash(m, x + s * 1.121, z, 0.934, 1.61, 0.119, 3, 4)
        lights(m, x, 0.133, 8.73, 3.44, 2.456, 7, 5, PALE)


def keep(m, p, w, key):
    zone(
        m,
        p,
        (-1.28, -0.03, 5.34, 8.19),
        4.23,
        15.33,
        15.81,
        (208, 192, 166),
        "paint",
        axis=1,
    )
    zone(m, p, (-1.28, 8.19, 5.34, 15.2), 6.73, 14.53, 14.93, LIME, "paint", axis=1)
    x = [2.41, 1.686, 2.42][KEEP.index(key)]
    sash(m, x, 13.011, 1.003, 1.63, 0.122, 3, 4)
    trim(m, w / 2, 15.22, w, 0.176, 0.22, INK)
    if key == KEEP[1]:
        m.box(0.26, 3.96, 15.51, 0.691, 0.67, 1.086, PALE, "paint")
        for u in [0.103, 0.42]:
            rod(m, (u, 4, 16.51), (u, 4, 16.946), 0.137, LIME, 8)


def house(m, p, w):
    zone(m, p, (-9, -0.015, -0.02, 11), 6.95, 14.19, 15.41, RED, axis=1)
    zone(m, p, (-0.02, -0.015, 5.43, 11), 6.95, 14.126, 15.882, RED)
    trim(m, w / 2, 11.28, w, 0.23)
    # Hedge kept close against the low sill in the 2014 pub view.
    for i in range(11):
        x = w - 1.524 + 0.124 * i
        rod(
            m,
            (x, -0.21, 8.492),
            (x, -0.21, 9.008 + 0.048 * (i % 3)),
            0.144,
            (56 + i % 4 * 4, 81 + i % 3 * 4, 37),
            7,
            "plain",
        )
    for u in [-0.679, 0.679]:
        for z in [9.151, 11.913]:
            trim(m, w / 2 + u, z, 0.079, 1.59, 0.207, LIME)
    for z in [9.15, 11.91]:
        sash(m, w / 2, z, 2.704, 1.58, 0.123, 4, 2)
    m.box(w - 0.079, 0.366, 8.29, 0.453, 0.74, 6.911, RED, "brick")
    m.box(w - 0.079, 0.366, 15.176, 0.577, 0.815, 0.136, BROWN, "brick")
    for x in (0, w):
        # The ridge falls right of centre at the corner setback.
        eave = 15.882 - abs(x - 2.705) * 1.756 / 2.725
        rod(m, (x, -0.04, eave), (2.705, -0.04, 15.882), 0.081, BROWN, 6)
    rod(m, (w - 0.055, -0.086, 8.2), (w - 0.055, -0.086, 14.14), 0.049, LIME)
    m.angles.append((0, -3.11, 2.811))
    for z in [9.15, 11.91]:
        for x in [-1.48, 1.48]:
            sash(m, x, z, 1.43, 1.54, 0.15, 3, 2)
    m.angles.pop()


def white_corner(m, p):
    zone(m, p, (-0.12, -0.12, 4.262, 8.87), 8.94, 16.96, 17.89, PALE, "paint", axis=1)
    zone(m, p, (4.262, -0.12, 12.97, 8.3), 8.91, 18.95, 20.657, PALE, "paint", axis=1)
    # Wrap the short hipped side down towards Castle Lane.
    # Fill the surveyed corner up to the angled Castle Lane edge.
    zone(m, p, (12.97, -0.11, 16.66, 8.64), 8.96, 18.95, 18.95, PALE, "paint")
    ridge = (12.97, 4.09, 20.657)
    for a, b in pairwise([(12.97, 0), (16.435, 0), (16.135, 8.29), (12.97, 7.97)]):
        m.poly([(*a, 18.95), (*b, 18.95), ridge], SLATE, "tile")
    for x in [1.06, 3.033]:
        for z in [11.25, 14.131]:
            sash(m, x, z, 0.97, 1.759, 0.089, 3, 4, LIME)
    for i, x in enumerate([5.722, 7.247, 8.774, 13.05]):
        for z in [11.25, 14.131, 17.301]:
            sash(m, x, z, 0.97, 1.811 if z < 17 else 1.283, 0.089, 3, 4, LIME)
            if i != 3 and z < 17:
                trim(m, x, z + 1.879, 1.128, 0.129, 0.123, LIME)
    rod(m, (4.281, -0.137, 10.07), (4.281, -0.137, 18.799), 0.046, LIME)
    rod(m, (16.233, -0.127, 10.072), (16.233, -0.127, 18.806), 0.052, LIME)
    m.box(5.123, 3.01, 19.721, 0.733, 1.042, 1.644, RED, "brick")
    m.box(5.123, 3.01, 21.363, 0.841, 1.12, 0.114, BROWN, "brick")
    for y in [2.717, 3.29]:
        rod(m, (5.121, y, 21.42), (5.121, y, 21.887), 0.164, RED, 8, "brick")
    trim(m, 10.36, 18.816, 12.15, 0.194, 0.221)
    trim(m, 8.19, 8.91, 16.38, 1.88, 0.072, INK)
    logo(m, "CASTLE WAY", 14.76, 0.103, 13.648, 1.636, 0.306, LIME, SLATE)
    rail(m, 0.344, 11.55, 10.64, 0.439)
    w = frame(m, (16.435, 0), (16.135, 8.29))
    trim(m, 0, 8.96, w, 1.795, 0.11, INK)
    trim(m, 0, 18.817, w, 0.189, 0.2)
    for z in [11.25, 14.13, 17.301]:
        for x in [-2.33, 2.33] if z > 17 else [-2.33, 0, 2.33]:
            sash(m, x, z, 1.136, 1.262 if z > 17 else 1.813, 0.104, 3, 4, LIME)
    logo(m, "CASTLE LANE", -2.48, 0.124, 13.63, 1.872, 0.289, LIME, INK)
    m.angles.pop()


def lane(m, p, w):
    zone(m, p, (-0.7, -0.1, 20, 8.35), 8.83, 21.578, 23.61, RED, axis=1)
    zone(m, p, (-0.7, 8.35, 20, 24), 8.76, 16.657, 18.76, RED, axis=1)
    for z in [11.716, 14.829, 18.262, 21.297]:
        trim(m, w / 2, z, w, 0.153, 0.169, CORN if z < 20 else LIME)
    for i, x in enumerate(np.linspace(1.38, w - 1.38, 7)):
        for z in [12.083, 15.301, 18.747]:
            if z < 13 and i == 2:
                door(m, x, 0.12, 10.658, 1.328, 2.9)
                for s in [-1, 1]:
                    trim(m, x + s * 0.825, 10.43, 0.248, 3.475, 0.34, LIME)
                    rod(
                        m,
                        (x + s * 1.125, -0.321, 13.98),
                        (x, -0.32, 14.545),
                        0.115,
                        PALE,
                        6,
                    )
                trim(m, x, 13.783, 2.278, 0.223, 0.394, LIME)
            else:
                sash(m, x, z, 0.995, 1.963, 0.145, 2, 2)
    rail(m, 0.55, 4.822, 10.583, 0.33)
    rail(m, 7.56, w - 0.41, 10.619, 0.33)
    w = frame(m, (17.229, 0.893), (19.134, 20.91))
    for x in [-8.31, -6.17, -4.01]:
        for z in [12.104, 15.344, 18.739]:
            sash(m, x, z, 1.066, 1.921, 0.169, 2, 2)
    m.angles.pop()


def gable(m, x, z, w, h, depth, d, colour):
    m.poly([(x - w / 2, -d, z), (x + w / 2, -d, z), (x, -d, z + h)], colour, "brick")
    for s in [-1, 1]:
        m.poly(
            [
                (x + s * w / 2, -d - 0.086, z),
                (x + s * w / 2, depth, z),
                (x, depth, z + h),
                (x, -d - 0.086, z + h),
            ][::s],
            TILE,
            "tile",
        )
        rod(m, (x + s * w / 2, -d - 0.091, z), (x, -d - 0.091, z + h), 0.083, BROWN, 5)


def bugle(m, p, w, key):
    if key == SQUARE:
        zone(m, p, (-5.2, -1.5, 17.75, 7.11), 6.66, 16.41, 18.993, RED, axis=1)
        zone(m, p, (13.47, 7.11, 17.75, 11.21), 6.66, 12.44, 13.331, RED)
    if key == EAST:
        m.box(w / 2, -0.072, 7.451, w, 0.159, 8.713, RED, "brick")
        # Extend the tile-hung infill over the generic v2 lintels.
        m.box(w / 2, -0.043, 16.012, w, 0.133, 2.901, RED, "brick")
        for j in range(18):
            z = 16.223 + j * 0.151
            d = 0.511 - 0.021 * j
            m.box(
                w / 2,
                -d / 2,
                z,
                w,
                d,
                0.151,
                (131 - j % 4 * 4, 75 - j % 4 * 4, 50),
                "tile",
            )
        trim(m, w / 2, 16.177, w, 0.139, 0.538, BROWN)
        m.box(w / 2, -0.192, 10.789, w, 0.395, 5.52, RED, "brick")
        m.poly(
            [
                (0, -0.498, 16.231),
                (w, -0.498, 16.231),
                (w, 2.717, 19.36),
                (0, 2.717, 19.36),
            ],
            TILE,
            "tile",
        )
        for i in range(3):
            x = 3.85 + 8.021 * i
            m.box(x, -0.469, 10.676, 3.76, 1.283, 6.264, RED, "brick")
            gable(m, x, 16.94, 3.837, 1.796, 2.338, 1.129, RED)
            for z in [11.073, 13.872]:
                sash(m, x, z, 2.917, 2.292, 1.153, 4, 2, BROWN)
            for z in [8.542, 11.734]:
                sash(m, x - 2.959, z, 1.725, 1.71, 0.414, 2, 2, BROWN)
            sash(m, x, 8.55, 1.89, 1.398, 0.173, 3, 2, BROWN)
            for z in [11.073, 13.872]:
                for u in [-1.458, -0.728, 0, 0.728, 1.458]:
                    trim(m, x + u, z, 0.064, 2.288, 1.218, BROWN)
            for x1 in [x - 1.844, x + 1.844]:
                trim(m, x1, 10.535, 0.085, 6.413, 1.161, BROWN)
            trim(m, x, 10.582, 3.755, 0.129, 1.14, BROWN)
            if i < 2:
                lights(m, x + 3.733, 0.482, 16.933, 1.717, 0.631, 3, 1, BROWN)
        return
    if key == WEST:
        trim(m, w / 2, 6.756, w, 8.65, 0.102, RED)
    count = 5 if key == WEST else 3
    for i in range(count):
        x = (i + 0.5) * w / count
        for z in [8.682, 11.58, 14.321]:
            for u in [-0.621, 0.621]:
                sash(m, x - 0.982 + u, z, 1.013, 1.278, 0.154, 1, 2, LIME)
        x += 1.391
        top = 13.452 if i % 2 else 15.76
        m.box(x, -0.286, 7.01, 2.233, 0.829, top - 7.01, RED, "brick")
        gable(m, x, top, 2.437, 1.31, 2.824, 0.712, RED)
        for z in [11.46] if i % 2 else [11.46, 14.127]:
            sash(m, x, z, 1.74, 1.264, 0.737, 2, 2, LIME)
        trim(m, x, 7.842, 1.081, 2.377, 0.746, (141, 42, 28))
        trim(m, x, 9.055, 0.476, 0.058, 0.775, LIME)
        m.poly(
            [
                (x - 1.21, -1.096, 10.38),
                (x + 1.21, -1.096, 10.38),
                (x + 1.21, -0.352, 11.075),
                (x - 1.21, -0.352, 11.075),
            ],
            TILE,
            "tile",
        )
        rail(m, x - 3.683, x - 1.437, 7.831, 0.484)


def build(m, key):
    q = plans()[key]
    i = EDGES[key]
    a, b = q[i : i + 2]
    u = b - a
    w = np.linalg.norm(u)
    u /= w
    p = sh.Polygon((q - a) @ np.stack([u, [-u[1], u[0]]]).T)
    m.angles.append((math.atan2(u[1], u[0]), *a))
    if key == CHAMBERS:
        chambers(m, p)
    elif key in KEEP:
        keep(m, p, w, key)
    elif key == LANE:
        lane(m, p, w)
    elif key == WHITE:
        white_corner(m, p)
    elif key == HOUSE:
        house(m, p, w)
    else:
        bugle(m, p, w, key)
    m.angles.pop()
