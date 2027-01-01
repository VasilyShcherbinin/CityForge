"""Mirabella Close, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import gable, hipped
from city_swift import (
    DARK,
    GREY,
    INK,
    SILL,
    SLATE,
    WHITE,
    entrance,
    locality,
)
from old_high import arch
from port_canal import trim
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/mirabella.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


HONEY = (194, 151, 102)
CLAY = (157, 74, 48)
CREAM = (219, 206, 179)


def plants(s):
    n = s["number"]
    z = s["sill"]
    if n in ("4", "5"):
        x = 1.902 if n == "4" else -1.862
        for j in range(4):
            yield x, 0.923 + j * 0.527, z - 0.252, 0.341, 0.484 + j * 0.053
    if n == "C1088":
        for j in range(4):
            yield 8.327 + j * 0.721, 2.625, z - 0.418, 0.497, 1.172
        for j in range(5):
            yield 18.774 + j * 0.688, 1.384, z - 0.411, 0.481, 0.967


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _, cen, ax = locality(s)
        for x, d, z, r, _h in plants(s):
            result.append([*(cen + ax @ np.array([x, -d])), r])
        if s["number"] == "5":
            result.append([*(cen + ax @ np.array([2.378, -2.452])), 0.104])
    return result


def porch(m, x, z, w, depth):
    trim(m, x, depth, z + 2.339, w, 0.112, WHITE, depth + 0.077)
    m.poly(
        [
            (x - w / 2, -depth, z + 2.494),
            (x + w / 2, -depth, z + 2.494),
            (x + w / 2, 0.048, z + 3.143),
            (x - w / 2, 0.048, z + 3.143),
        ],
        SLATE,
        "tile",
    )
    for side in (-1, 1):
        u = x + side * w * 0.5
        m.poly(
            [(u, -depth, z + 2.472), (u, 0.032, z + 3.124), (u, 0.032, z + 2.383)],
            WHITE,
            "paint",
        )


def gabled(m, w, s):
    n = s["number"]
    e = s["eave"]
    g = s["ground"]
    z = s["sill"]
    d = s["door"]
    trim(m, 0, 0.084, z + 3.043, w, e - z - 3.012, CREAM, 0.118)
    trim(m, 0, 0.149, z + 2.975, w, 0.13, HONEY, 0.196)
    gable(m, 0, 0.122, e - 0.056, w + 0.098, s["ridge"] - e, CREAM)
    for side in (-1, 1):
        u = side * 1.022
        win(m, u, z + 3.509, 1.071, 1.237, 2, 1, WHITE, 0.216)
        trim(m, u, 0.231, z + 4.791, 1.266, 0.153, HONEY, 0.194)
        trim(m, u, 0.235, z + 3.432, 1.262, 0.1, HONEY, 0.176)
    porch(m, 0, z, w + 0.092, 1.01)
    x = 0.68 * d
    trim(m, -0.869 * d, 0.709, g - 0.287, 2.022, 2.714, CLAY, 0.793, "brick")
    win(m, -0.869 * d, z + 0.62, 1.796, 1.666, 3, 2, WHITE, 0.817)
    trim(m, -0.869 * d, 0.854, z + 0.523, 1.975, 0.107, HONEY, 0.174)
    trim(m, x, 0.694, g - 0.246, 1.092, 2.744, WHITE, 0.742)
    frame(m, (-w * 0.494, -0.711), (w * 0.494, -0.711))
    entrance(m, x, z, 0.909, WHITE, False)
    gable(m, x, 0.352, z + 2.431, 1.477, 0.679, WHITE)
    trim(m, x, 0.382, z + 2.5, 0.065, 0.474, SILL, 0.084)
    m.angles.pop()
    u = 1.676 * d
    trim(m, u, 0.121, z + 1.236, 0.537, 0.429, SILL, 0.149)
    arch(m, u, z + 1.672, 0.524, 0.286, 0.115, WHITE, INK, 0.105)
    if n == "5":
        trim(m, 2.378, 2.513, z - 0.368, 0.129, 1.051, INK, 0.138)
        trim(m, 2.378, 2.524, z + 0.641, 0.152, 0.121, DARK, 0.159)


def middle(m, s):
    n = s["number"]
    z = s["sill"]
    d = 1 if n == "2" else -1
    x = -2.251 * d
    # Mid-pair utility boxes are the shallow stepped footprints in the survey.
    frame(m, (-1, 1.33), (1, 1.33))
    win(m, x, z + 0.841, 1.147, 1.188, 2, 1)
    trim(m, x, 0.182, z + 2.064, 1.424, 0.171, HONEY, 0.211)
    entrance(m, -0.752 * d, z, 0.817, WHITE, False)
    trim(m, 0.518 * d, 1.349, z - 0.247, 1.226, 2.534, CREAM, 1.416)
    trim(m, 0.534 * d, 1.398, z + 0.382, 0.576, 0.681, WHITE, 0.122)
    for u, span in ((x, 1.142), (-0.406 * d, 0.624)):
        win(m, u, z + 3.646, span, 1.221, 2 if span > 1 else 1, 1)
        trim(m, u, 0.167, z + 3.528, span + 0.137, 0.113, HONEY, 0.181)
    porch(m, -0.241 * d, z, 2.747, 1.556)
    x = -1.557 * d
    trim(m, x, 1.397, z, 0.111, 2.42, WHITE, 0.128)
    for j in range(6):
        trim(m, x + d * (0.1 + j * 0.113), 1.391, z + 0.055, 0.043, 0.717, WHITE, 0.06)
    trim(m, x + d * 0.398, 1.411, z + 0.741, 0.799, 0.071, WHITE, 0.081)
    m.angles.pop()


def short(m, w, s):
    z = s["sill"]
    g = s["ground"]
    for x, b in ((-1.466, 0.621), (0.964, 1.167)):
        win(m, x, z + 3.615, b, 1.371, 2 if b > 1 else 1, 1)
        trim(m, x, 0.186, z + 3.488, b + 0.164, 0.134, HONEY, 0.182)
    win(m, 1.115, z + 0.943, 1.186, 1.146)
    trim(m, 1.115, 0.2, z + 2.116, 1.626, 0.207, HONEY, 0.246)
    entrance(m, -0.648, z, 0.936, WHITE, False)
    porch(m, -1.059, z, 2.423, 1.051)
    trim(m, -1.934, 0.966, g - 0.183, 0.129, 2.683, WHITE, 0.146)
    for j in range(7):
        trim(m, -1.837 + j * 0.108, 0.946, z + 0.073, 0.046, 0.706, WHITE, 0.085)
    trim(m, -1.462, 0.979, z + 0.732, 0.893, 0.081, WHITE, 0.11)
    for x in (-1.249, 0.371):
        trim(m, x, 2.573, z - 0.374, 0.157, 0.395, HONEY, 2.621, "brick")


def surround(m, x, z, w, d, large):
    h = 2.036 if large else 1.065
    c = (207, 172, 133)
    win(m, x, z, w, h, 4 if large else 1 if w < 0.8 else 2, 1, WHITE, d)
    trim(m, x, d + 0.002, z + h + 0.083, w + 0.215, 0.163, c, 0.133)
    trim(m, x, d + 0.079, z + h + 0.039, 0.164, 0.268, CREAM, 0.111)
    if large:
        rail(m, x, z - 0.074, w, d)


def rail(m, x, z, w, d):
    for u in np.linspace(x - w * 0.529, x + w * 0.529, 17):
        trim(m, u, d + 0.262, z, 0.027, 0.998, INK, 0.039)
    for height in [0.016, 0.948]:
        trim(m, x, d + 0.272, z + height, w * 1.086, 0.052, INK, 0.056)
        for u in (-0.527, 0.527):
            trim(m, x + u * w, d + 0.086, z + height, 0.047, 0.058, INK, 0.408)


def dish(m, x, d, z, r):
    rod(m, (x, -d + 0.18, z - 0.171), (x, -d - 0.317, z), 0.024, INK)
    for a, b in pairwise(np.linspace(0, 2 * np.pi, 17)):
        m.poly(
            [
                (x, -d - 0.317, z),
                (x + r * np.cos(a), -d - 0.387, z + r * np.sin(a)),
                (x + r * np.cos(b), -d - 0.387, z + r * np.sin(b)),
            ],
            GREY,
            "paint",
        )
    rod(m, (x, -d - 0.307, z - 0.195), (x, -d - 0.665, z - 0.09), 0.017, INK)


def bands(m, w, g, d=0.097):
    trim(m, 0, d, g + 5.733, w, 2.015, (224, 218, 201), 0.162)
    trim(m, 0, d + 0.083, g + 7.757, w + 0.147, 0.141, WHITE, 0.326)
    for height in [0.643, 3.194, 5.671]:
        trim(
            m, 0, d + 0.037, g + height, w, 0.079 if height < 4 else 0.142, HONEY, 0.164
        )


def shared(m, s, p):
    # The front projection contains two low store rooms.
    x, _y, r, t = p.bounds
    g = s["ground"]
    foot = p.intersection(sh.box(x - 1, 0.016, r + 1, t + 1))
    hipped(
        m,
        foot,
        (x - 0.057, -0.013, r + 0.037, t + 0.053),
        g - 1.128,
        s["eave"],
        20.872,
        CLAY,
        "brick",
    )
    for x0, x1 in [(5.12, 9.35), (9.35, 13.59)]:
        area = p.intersection(sh.box(x0, -2.13, x1, 0.038))
        hipped(
            m,
            area,
            (x0 - 0.033, -2.053, x1 + 0.038, 0.06),
            g - 0.85,
            12.768,
            13.653,
            CLAY,
            "brick",
        )
        trim(m, (x0 + x1) / 2, 2.079, 12.624, x1 - x0 + 0.093, 0.158, WHITE, 0.337)
        trim(m, (x0 + x1) / 2, 2.026, g + 0.645, x1 - x0, 0.088, HONEY, 0.118)
    for x0 in [6.146, 12.557]:
        trim(m, x0, 2.152, g - 0.484, 1.366, 2.716, WHITE, 0.224)
        for j in range(10):
            trim(
                m,
                x0 + (j - 4.5) * 0.131,
                2.271,
                g - 0.11,
                0.022,
                2.31,
                (194, 194, 190),
                0.022,
            )
        trim(m, x0 + 0.015, 2.273, g + 0.878, 0.112, 0.154, INK, 0.089)
        trim(m, x0 + 0.012, 2.269, g + 1.788, 0.167, 0.263, GREY, 0.051)
    for left, right, z in [
        (-5.122, -0.427, 0.329),
        (-0.427, 17.333, 0.138),
        (17.333, 22.641, 0.357),
    ]:
        if z > 0.2:
            trim(
                m,
                (left + right) / 2,
                z * 0.427,
                g - 0.812,
                right - left,
                8.516,
                CLAY,
                z + 0.04,
                "brick",
            )
        frame(m, (left, 0), (right, 0))
        bands(m, right - left, g, z + 0.102)
        m.angles.pop()
    for x0 in [-0.037, 1.996, 3.397, 10.285, 13.919, 18.469, 20.924]:
        east = x0 > 17.335
        big = x0 > 20
        d = 0.534 if east else 0.289
        width = 2.104 if big else 1.09 if east or x0 < 0 else 0.557
        for floor in range(3):
            if floor == 0 and x0 > 1 and not east:
                continue
            z = g + floor * 2.522
            if big and not floor:
                win(m, x0, z + 0.453, width, 1.684, 4, 1, WHITE, d)
                trim(m, x0, d, z + 2.208, width + 0.231, 0.152, HONEY, 0.121)
            else:
                surround(m, x0, z + (0.149 if big else 0.849), width, d, big)
    for x0 in [-4.886, 1.064, 9.344, 17.175, 22.447]:
        low = x0 == 9.344
        d = 2.131 if low else 0.462 if x0 < 0 or x0 > 17 else 0.352
        rod(
            m, (x0, -d, g - 0.277), (x0, -d, 12.683 if low else 18.052), 0.059, WHITE, 8
        )
    for xx, dd, zz in [
        (-3.826, 0.396, 13.981),
        (-0.811, 0.414, 15.511),
        (11.184, 0.26, 15.735),
        (18.9, 0.476, 13.233),
        (19.007, 0.461, 16.034),
    ]:
        dish(m, xx, dd, zz, 0.237)
    # Shared sidelight entry and tiled shelter, tied into the first low hip.
    trim(m, 3.104, 0.264, g - 0.317, 1.891, 2.633, WHITE, 0.197)
    trim(m, 3.091, 0.371, g - 0.269, 0.866, 2.547, (68, 70, 78), 0.127)
    for u in [2.424, 3.747]:
        win(m, u, g + 0.588, 0.362, 1.542, 1, 1, WHITE, 0.424)
    win(m, 3.098, g + 1.068, 0.522, 0.941, 1, 1, WHITE, 0.451)
    trim(m, 3.029, 1.397, g + 2.322, 4.327, 0.152, WHITE, 0.241)
    m.poly(
        [
            (0.908, -1.49, g + 2.459),
            (5.205, -1.49, g + 2.459),
            (5.205, -0.157, g + 2.979),
            (0.908, -0.157, g + 2.979),
        ],
        (112, 107, 91),
        "tile",
    )
    for u in [1.352, 4.931]:
        rod(m, (u, -0.235, g + 1.738), (u, -1.154, g + 2.365), 0.058, WHITE)
    # West return visible from no.11. Wrap the white top storey and paired rails.
    q = np.array(p.exterior.coords)
    for i in [0, 7, 8, 9]:
        span = frame(m, q[i], q[i + 1])
        bands(m, span, g)
        for u in [1.566, -1.737] if i == 0 else [-span * 0.29, 0, span * 0.29]:
            for floor in range(3):
                big = (i == 0 and u > 0) or (i > 7 and u < 0)
                if big and floor:
                    surround(m, u, g + floor * 2.521 + 0.188, 2.134, 0.288, True)
                else:
                    surround(
                        m,
                        u,
                        g + floor * 2.521 + 0.811,
                        2.067 if big else 0.826,
                        0.238,
                        False,
                    )
        m.angles.pop()


def apartment(m, s, p):
    x, y, r, t = p.bounds
    g = s["ground"]
    e = s["eave"]
    ridge = s["ridge"]
    n = s["number"]
    if n == "C1088":
        return shared(m, s, p)
    elif n == "C1051":
        hipped(
            m,
            p.intersection(sh.box(x - 0.138, y - 0.051, 9.217, 10.292)),
            (x - 0.158, y - 0.117, 9.231, 10.326),
            g - 0.886,
            e,
            ridge,
            CLAY,
            "brick",
        )
        zone(
            m,
            p,
            (9.217, y - 0.088, r + 0.097, t + 0.048),
            g - 1.116,
            e,
            ridge,
            CLAY,
            "brick",
            0,
        )
        zone(
            m,
            p,
            (x - 0.092, 10.292, 9.217, t + 0.067),
            g - 0.919,
            e,
            ridge,
            CLAY,
            "brick",
            0,
        )
    else:
        zone(
            m,
            p,
            (x - 0.082, y - 0.07, r + 0.024, 14.538),
            g - 1.007,
            g + 5.402,
            g + 7.488,
            CLAY,
            "brick",
            1,
        )
        zone(
            m,
            p,
            (x - 0.097, 14.538, r + 0.052, t + 0.033),
            g - 0.916,
            e,
            ridge,
            CLAY,
            "brick",
            0,
        )
    for idx, (a, b) in enumerate(pairwise(p.exterior.coords)):
        if np.linalg.norm(np.subtract(a, b)) < 3.834:
            continue
        span = frame(m, a, b)
        count = max(1, round(span / 3.206))
        step = span / count
        floors = 2 if n == "C0994" and (a[1] + b[1]) * 0.5 < 14.4 else 3
        if floors == 3:
            trim(m, 0, 0.097, g + 5.767, span, 2.013, CREAM, 0.149)
            trim(m, 0, 0.247, g + 7.782, span, 0.141, WHITE, 0.286)
        for h in (0.548, 3.346, 5.683):
            if h > 5 and floors == 2:
                continue
            trim(m, 0, 0.149, g + h, span, 0.083, HONEY, 0.185)
        for j in range(count):
            u = (j + 0.5) * step - span * 0.5
            balcony = j == count - 1 and count > 2 and idx not in (2, 3)
            for floor in range(floors):
                z = g + 0.163 + floor * 2.515
                if floor == 0 and count >= 3 and j == 1:
                    entrance(m, u, z, 0.997, WHITE, False)
                    porch(m, u, z, 2.381, 1.243)
                elif balcony:
                    win(m, u, z + 0.192, 2.084, 1.978, 3, 1, WHITE, 0.208)
                    if floor:
                        for bar in range(14):
                            trim(
                                m,
                                u - 0.986 + bar * 0.15,
                                0.324,
                                z + 0.061,
                                0.031,
                                0.977,
                                INK,
                                0.043,
                            )
                        for h in (0.103, 1.034):
                            trim(m, u, 0.334, z + h, 2.187, 0.053, DARK, 0.08)
                else:
                    win(m, u, z + 0.598, 1.122, 1.252, 2, 1, WHITE, 0.216)
                    trim(m, u, 0.232, z + 1.928, 1.326, 0.138, HONEY, 0.153)
        m.angles.pop()


def garden_pair(m, key, s):
    """1A and 1B. Common coordinates from ends of the original party line."""
    from city_bryanston import survey
    from city_swift import crossing
    from west_gate import prism

    origin = np.array([839.18, 5.2])
    axis = np.array([10.6, -3.84])
    axis = axis / np.linalg.norm(axis)
    axes = np.column_stack([[axis[1], -axis[0]], axis])
    previous = sh.Polygon((outlines()[key] - origin) @ axes)
    solid = sh.Polygon(
        ((np.asarray(STUDY[key]["solid_ring"]) - origin) @ axes).round(6)
    )
    frame(m, origin - 0.5 * axes[:, 0], origin + 0.5 * axes[:, 0])
    ground = s["ground"]
    g = survey()[1]

    def level(x, y):
        east, north = origin + axes @ [x, y]
        u, v = (east + 2240) / 8, (1600 - north) / 8
        i, j = int(u), int(v)
        u, v = u - i, v - j
        return (
            g[j, i] * (1 - max(u, v))
            + g[j + 1, i + 1] * min(u, v)
            + g[j, i + 1] * max(0, u - v)
            + g[j + 1, i] * max(0, v - u)
            + 0.049
        )

    # These are open side paths and paved front approaches. They are kept
    # distinct from roof sites when reporting the unchanged audit inset.
    for shape in sh.get_parts(previous.difference(solid)):
        if shape.area < 0.001:
            continue
        for face in sh.get_parts(
            sh.constrained_delaunay_triangles(sh.segmentize(shape, 0.84))
        ):
            if face.area > 0.0001:
                m.poly(
                    [
                        (x, y, level(x, y))
                        for x, y in sh.orient_polygons(face).exterior.coords[:-1]
                    ],
                    (143, 138, 127),
                    "stone",
                )
    core = solid.intersection(sh.box(-6, 1.104, 6, 12))
    planes = np.array(
        [
            (0.7053, 0, 22.18 - ground),
            (-0.6908, 0, 22.43 - ground),
            (0, 0.6978, 18.104 - ground),
            (0, -0.6858, 26.483 - ground),
        ]
    )
    crossing(
        m,
        core,
        ground,
        18.698,
        planes,
        np.array([(0, 0, 3.192)]),
        CLAY,
        (86, 82, 72),
        "brick",
    )
    d = 1 if s["number"] == "1b" else -1
    width = 5.218 if d == 1 else 4.961
    mid = d * width * 0.5
    z = s["sill"]
    # Shallow angled dining bay, with a pent over the adjacent door.
    bay = solid.intersection(sh.box(-5, 0, 5, 1.104))
    prism(m, bay, ground - 0.424, 15.891, CLAY, "brick", roof=None)
    ext = 2.97 * d
    pts = [
        (ext - 1.127, 1.104),
        (ext - 0.616, 0.427),
        (ext + 0.616, 0.427),
        (ext + 1.127, 1.104),
    ]
    for j, (a, b) in enumerate(pairwise(pts)):
        span = frame(m, a, b)
        win(m, 0, z + 0.667, span - 0.149, 1.311, 2 if j == 1 else 1, 1, WHITE, 0.061)
        m.angles.pop()
    frame(m, (mid - width * 0.5, 1.104), (mid + width * 0.5, 1.104))
    entrance(m, d * 0.783 - mid, z, 0.956, WHITE, False)
    m.box(0, 0.02, 16.11, width - 0.031, 0.091, 2.782, CREAM, "paint")
    m.box(0, -0.039, 17.143, width - 0.036, 0.086, 0.129, HONEY, "paint")
    m.box(0, -0.081, 18.746, width + 0.011, 0.198, 0.108, WHITE, "paint")
    win(m, ext - mid, 17.146, 1.813, 1.126, 3, 1, WHITE, 0.181)
    win(m, d * 0.797 - mid, 17.197, 0.607, 1.064, 1, 1, WHITE, 0.181)
    left, right = sorted((d * 0.084, d * (width - 0.266)))
    x = (left + right) * 0.5 - mid
    w = right - left
    m.poly(
        [
            (left - mid, -0.894, 15.889),
            (right - mid, -0.894, 15.889),
            (right - mid, 0.019, 16.668),
            (left - mid, 0.019, 16.668),
        ],
        SLATE,
        "tile",
    )
    m.box(x, -0.887, 15.798, w, 0.117, 0.119, WHITE, "paint")
    for u in (left - mid, right - mid):
        m.poly(
            [(u, -0.885, 15.874), (u, 0.013, 16.678), (u, 0.013, 15.823)],
            WHITE,
            "paint",
        )
    m.angles.pop()
    frame(m, (mid + width * 0.5, 11.106), (mid - width * 0.5, 11.106))
    win(m, -d * 0.042, z + 0.071, 2.631, 1.978, 3, 1)
    for u in (-1.254, 1.247):
        win(m, u, 17.062, 1.132, 1.214, 2, 1)
    m.angles.pop()
    frame(m, (width * d, 6.105 - d * 5.001), (width * d, 6.105 + d * 5.001))
    for u in (-1.024, 1.028):
        win(m, u, 14.539, 0.652, 1.096, 1, 1)
    win(m, 0, 17.243, 0.678, 0.988, 1, 1)
    m.angles.pop()
    m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    if s["number"] in ("1a", "1b"):
        return garden_pair(m, key, s)
    w, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    x, y, r, t = p.bounds
    z = s["sill"]
    g = s["ground"]
    e = s["eave"]
    n = s["number"]
    d = s["door"]
    frame(m, s["a"], s["b"])
    if n.startswith("C"):
        apartment(m, s, p)
    else:
        if n in ("1", "2", "3", "4"):
            cutoff = {"1": 9.65, "2": 8.413, "3": 8.667, "4": 8.136}[n]
            zone(
                m,
                p,
                (x - 0.051, cutoff, r + 0.033, t + 0.039),
                g - 0.732,
                g + 0.061,
                g + 0.069,
                GREY,
                "paint",
                1,
            )
            t = cutoff - 0.063
        if n in ("2", "3"):
            zone(
                m,
                p,
                (x - 0.027, 1.298, r + 0.026, t + 0.063),
                g - 0.997,
                e,
                s["ridge"],
                CLAY,
                "brick",
                1,
            )
            zone(
                m,
                p,
                (x - 0.026, y - 0.021, r + 0.047, 1.298),
                g - 0.883,
                g + 0.018,
                g + 0.056,
                CREAM,
                "paint",
                1,
            )
            middle(m, s)
        else:
            zone(
                m,
                p,
                (x - 0.047, y - 0.031, r + 0.022, t + 0.063),
                g - 0.975,
                e,
                s["ridge"],
                CLAY,
                "brick",
                0 if n in ("1", "5") else 1,
            )
            if n in ("1", "5"):
                gabled(m, w, s)
            elif n == "4":
                short(m, w, s)
            else:
                entrance(m, d * 1.494, z, 0.94, WHITE, False)
                for h in (0.839, 3.445):
                    win(m, -d * 1.217, z + h, 1.571, 1.361)
                win(m, d * 1.411, z + 3.632, 0.776, 1.211)
                porch(m, d * 1.433, z, 1.882, 0.993)
        frame(m, (r, t), (x, t))
        win(m, 0.731, z + 0.091, 1.497, 1.969)
        win(m, -1.217, z + 0.901, 0.991, 1.062)
        win(m, 0.128, z + 3.471, 1.431, 1.238)
        m.angles.pop()
    for args in plants(s):
        shrub(m, *args)
    m.angles.pop()
