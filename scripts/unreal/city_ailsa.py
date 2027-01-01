"""Ailsa Lane, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import OAK, stack
from city_swift import (
    DARK,
    INK,
    SILL,
    SLATE,
    WHITE,
    entrance,
    locality,
)
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/ailsa.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _w, cen, ax = locality(s)
        for x, d, z, r, h in plants(s):
            result.append([*(cen + ax @ np.array([x, -d])), r])

        if s["number"] == "2":
            result.append([*(cen + ax @ np.array([3.475, -0.59])), 0.368])
    return result


def plants(s):
    z = s["ground"] - 0.065
    if s["number"] == "1":
        yield -0.985, 0.622, z - 0.112, 0.452, 1.936
        yield -1.216, 0.927, z - 0.119, 0.344, 0.748
    if s["number"] == "2":
        yield -0.814, 0.983, z, 0.724, 2.67
        yield -1.478, 1.14, z, 0.642, 1.491


def verge(m, s):
    # Six stations each way follow the surveyed ground and stop short of
    # the footway. Leave the door, passage and hardstanding unobstructed.
    x, b, start, end, h = s["bed"]

    def point(i, j):
        return (x + b * (i / 5 - 0.5), -start - (end - start) * j / 5, h[i][j])

    c = (81, 99, 49)
    for i in range(5):
        for j in range(5):
            a = point(i, j)
            b1 = point(i, j + 1)
            c1 = point(i + 1, j + 1)
            d = point(i + 1, j)
            m.poly([a, b1, c1], c, "plain")
            m.poly([a, c1, d], c, "plain")
    # Soil edges cover the small offset from the terrain mesh.
    for path in (
        [point(i, 0) for i in range(6)],
        [point(5, i) for i in range(6)],
        [point(i, 5) for i in reversed(range(6))],
        [point(0, i) for i in reversed(range(6))],
    ):
        for a, b2 in pairwise(path):
            m.poly(
                [a, b2, (*b2[:2], b2[2] - 0.397), (*a[:2], a[2] - 0.397)],
                (74, 66, 44),
                "plain",
            )
    for args in plants(s):
        shrub(m, *args)


def casement(m, x, z, w, h, split=True):
    win(m, x, z, w, h, 2, 1, WHITE, 0.151)
    if split:
        panel(m, x + w * 0.25, 0.161, z + h * 0.692, w * 0.49, 0.057, WHITE)


def utility(m, s, w):
    z = s["ground"]
    style = s["style"]
    if style == "garden":
        trim(m, 0, 0.271, s["eave"] - 0.096, w + 0.02, 0.119, SILL, 0.291)
        # Facing the garden, the access is on the house side of the wing.
        trim(m, 1.908, 0.097, z - 0.209, 0.857, 2.206, SILL, 0.112)
        trim(m, 1.908, 0.12, z + 0.062, 0.748, 1.873, (207, 213, 203), 0.058)
        trim(m, 2.209, 0.172, z + 0.949, 0.093, 0.044, INK, 0.072)
        win(m, -0.282, z + 0.758, 2.657, 1.023, 3, 1, INK, 0.119)
        trim(m, -0.282, 0.209, z + 0.612, 2.801, 0.077, OAK, 0.231)
        for j in range(32):
            trim(
                m,
                -2.471 + j * 0.159,
                0.299,
                s["eave"] - 0.012,
                0.043,
                0.052,
                SLATE,
                0.102,
            )
    elif style in ("double", "single", "store"):
        count = 1 if style == "single" else 2
        for i in range(count):
            a = w / count * ((i + 0.5) - count * 0.5)
            span = w / count - 0.5
            trim(m, a, 0.096, z - 0.197, span + 0.227, 2.516, DARK, 0.108)
            trim(m, a, 0.144, z - 0.118, span, 2.341, (146, 155, 152), 0.064)
            for j in range(9):
                trim(
                    m,
                    a,
                    0.167,
                    z + 0.192 + 0.234 * j,
                    span,
                    0.025,
                    (96, 102, 101),
                    0.039,
                )
            trim(m, a, 0.183, z + 0.843, 0.236, 0.064, INK, 0.072)
        trim(m, 0, 0.187, z + 2.339, w, 0.134, (160, 157, 149), 0.211)
    else:
        high = min(1.976, s["eave"] - z - 0.072)
        x = s["door"] * min(w * 0.15, 0.715)
        trim(m, x, 0.083, z - 0.181, 0.961, high + 0.181, INK, 0.099)
        trim(m, x, 0.109, z - 0.119, 0.844, high + 0.024, (103, 92, 75), 0.077)
        for i in range(5):
            trim(
                m,
                x - 0.278 + i * 0.139,
                0.123,
                z - 0.116,
                0.015,
                high + 0.018,
                (75, 64, 54),
                0.036,
            )
        trim(m, x + 0.316, 0.169, z + 0.843, 0.087, 0.093, INK, 0.068)
        if w > 3.17:
            win(m, -0.748, z + 0.882, 0.849, 0.708, 2, 1)


def house(m, s, left, right):
    n = s["number"]
    z = s["ground"]
    d = s["door"]
    e = s["eave"]
    w = right - left
    cen = (left + right) * 0.5
    u = cen + d * (w * 0.5 - 1.527)
    a = cen - d * w * 0.128
    pair = s["style"] == "pair"
    x = cen - d * w * 0.171
    entrance(m, u, z + 0.077, 0.969, WHITE, n == "2")
    trim(m, u, 0.564, z - 0.391, 1.248, 0.478, (129, 116, 105), 0.587)
    canopy = 25.873 - z if pair else 2.34
    trim(
        m,
        cen + d * (w * 0.5 - 1.494),
        0.893,
        z + canopy,
        2.985,
        0.126,
        (81, 83, 79),
        0.919,
    )
    casement(m, x, z + 0.946, 1.923 if pair else 1.729, 1.142)
    casement(m, u, e - 1.447, 1.608 if pair else 1.328, 1.129)
    casement(m, a, e - 1.447, 1.674 if pair else 1.532, 1.129, False)
    trim(m, cen, 0.154, e - 0.129, w + 0.023, 0.157, SLATE, 0.196)
    trim(
        m,
        cen - d * (w * 0.5 - 0.123),
        0.148,
        z - 0.285,
        0.084,
        e - z + 0.293,
        SLATE,
        0.168,
    )
    if n == "2":
        trim(m, 3.475, 0.843, z - 0.071, 0.493, 0.994, (52, 106, 58), 0.547)
        trim(m, 3.475, 0.876, z + 0.889, 0.548, 0.088, (179, 172, 91), 0.592)
        for u in (-0.169, 0.169):
            trim(m, 3.475 + u, 0.557, z - 0.142, 0.093, 0.241, INK, 0.189)
    if "bed" in s:
        verge(m, s)


def build(m, key):
    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    n = s["number"]
    z = s["ground"]
    eave = s["eave"]
    ridge = s["ridge"]
    c = {
        "slate": (102, 117, 124),
        "cream": (220, 204, 159),
        "light": (195, 193, 174),
        "timber": (123, 100, 76),
        "brick": (155, 90, 62),
    }[s["colour"]]
    role = "brick" if s["colour"] == "brick" else "paint"
    frame(m, s["a"], s["b"])
    left = x - 0.017
    right = r + 0.017
    if not n.isdigit():
        end = 6.029 if n == "C2995" else t + 0.021
        zone(
            m,
            p,
            (left, y - 0.023, right, end),
            z - 0.546,
            eave,
            ridge,
            c,
            role,
            int(n == "C2984"),
        )
        if end < t:
            zone(
                m,
                p,
                (left, end, right, t + 0.021),
                z - 0.549,
                eave - 0.256,
                ridge - 0.335,
                c,
                role,
                0,
            )
        utility(m, s, w)
    else:
        if n == "9":
            # Eight consecutive low measurements on the NW side indicate a single-storey wing.
            left = -1.477
            zone(
                m,
                p,
                (x - 0.027, y - 0.01, left, t + 0.023),
                z - 0.724,
                z + 2.559,
                z + 2.83,
                c,
                role,
                0,
            )
            casement(m, (left + x) * 0.5, z + 0.912, 1.485, 1.132)
        zone(
            m,
            p,
            (left, y - 0.006, right, t + 0.021),
            z - 0.812,
            eave,
            ridge,
            c,
            role,
            1,
        )
        house(m, s, left, right)
        if n in ("1", "2"):
            stack(m, 0, t * 0.503, ridge)
        for a, b in pairwise(q):
            if b[0] - a[0] > -3.19 or min(a[1], b[1]) < t - 0.63:
                continue
            span = frame(m, a, b)
            for j in range(2):
                u = (j - 0.5) * span * 0.411
                if n == "1":
                    win(m, u, z + 0.162, 1.764, 1.877, 2, 1)
                else:
                    casement(m, u, z + 0.897, 1.467, 1.172)
                if n != "9" or j == 0:
                    casement(m, u, eave - 1.546, 1.487, 1.113)
            if n == "1":
                # Garden deck from No.1's own rear view. Preserve the
                # clear strip to the white door on the return at C2984.
                for j in range(15):
                    trim(
                        m,
                        -0.008,
                        (j + 1) * 0.151,
                        z - 0.308,
                        5.566,
                        0.421,
                        (137 + j % 3 * 6, 78 + j % 4 * 5, 49),
                        0.147,
                    )
                for j in range(10):
                    trim(
                        m,
                        -2.506 + 0.589 * j,
                        2.172,
                        z + 2.445,
                        0.076,
                        0.131,
                        OAK,
                        2.189,
                    )
                trim(m, 0.141, 2.153, z + 2.322, 5.394, 0.154, OAK, 0.144)
                for a0 in (-2.436, -0.379, 2.678):
                    trim(m, a0, 2.152, z - 0.277, 0.137, 2.604, OAK, 0.142)
            m.angles.pop()
    m.angles.pop()
