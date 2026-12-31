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
from precinct_north import frame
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


def apartment(m, s, p):
    x, y, r, t = p.bounds
    g = s["ground"]
    e = s["eave"]
    ridge = s["ridge"]
    n = s["number"]
    if n == "C1088":
        hipped(
            m,
            p,
            (x - 0.037, y - 0.032, r + 0.061, t + 0.074),
            g - 1.254,
            e,
            ridge,
            CLAY,
            "brick",
        )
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


def build(m, key):
    s = STUDY[key]["design"]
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
