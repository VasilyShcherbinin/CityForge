"""Defender Road and Defender Walk, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import BLUE, OAK, PAINT, stack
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
from precinct_north import frame
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/defender.json").read_bytes())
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
        if s["number"] == "D16":
            result.append([*(cen + ax @ np.array([3.113, -0.497])), 0.362])
        if s["number"] == "D50":
            for x in (0.279, 0.943):
                result.append([*(cen + ax @ [x, -2.532]), 0.386])
            for x in np.linspace(0.085, 2.302, 7):
                result.append([*(cen + ax @ [x, -0.313]), 0.237])
        if "wall" not in s:
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def plants(s):
    if "bed" not in s:
        return
    n = s["number"]
    x, _, _, _, h = s["bed"]
    if n in ("D42", "D44", "W6", "W7"):
        return
    z = h[2][2] - 0.153
    if n == "D50":
        yield -0.617, 1.821, z, 0.596, 1.832
        yield -0.909, 2.11, z + 0.796, 0.529, 1.206
        yield -0.147, 1.547, z, 0.405, 1.513
        return
    if n == "D52":
        yield x + 0.989, 2.214, z, 0.548, 1.827
        return
    if n == "W5":
        yield 1.895, 0.676, z, 0.396, 1.501
        yield 1.899, 0.697, z + 1.163, 0.333, 1.307
        return
    if n == "W8":
        for j in range(4):
            yield -2.611, 0.273, z + j * 1.01, 0.357, 1.652
        return
    if n == "D20":
        yield 2.058, 1.466, z, 0.624, 1.117
        return
    yield x - 0.945 * s["door"], 1.234, z, 0.413, 0.863
    yield x + 0.416 * s["door"], 1.061, z, 0.314, 0.497


def verge(m, s):
    # Six stations each way follow the surveyed ground and stop short of
    # the footway. Leave the door, passage and hardstanding unobstructed.
    x, b, start, end, h = s["bed"]
    n = s["number"]

    def point(i, j):
        return (x + b * (i / 5 - 0.5), -start - (end - start) * j / 5, h[i][j])

    c = (133, 121, 74) if n in ("D42", "D44") else (81, 99, 49)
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
    if n in ("D50", "D52") and "wall" in s:
        x, b, d = s["wall"]
        for dx in (-0.47, 0.47):
            trim(
                m, x + dx * b, d, s["ground"] - 0.518, 0.123, 1.582, (46, 64, 44), 0.168
            )
        for j in range(3):
            trim(
                m, x, d, s["ground"] + 0.158 + 0.323 * j, b, 0.137, (52, 69, 43), 0.104
            )


def pane(m, x, z, w, h, split, vent=None, depth=0.071):
    win(m, x, z, w, h, 1, 1, WHITE, depth)
    mid = x + (split - 0.5) * w
    trim(m, mid, depth + 0.019, z, 0.052, h, WHITE, 0.042)
    if vent is not None:
        a, b = vent
        span = w * (b - a)
        trim(
            m,
            x + w * (0.5 * (a + b) - 0.5),
            depth + 0.022,
            z + h * 0.674,
            span,
            0.055,
            WHITE,
            0.042,
        )


def side_store(m):
    # Separate from the unrelated shed recorded beyond the other gable.
    x1, x2, y1, y2 = 4.019, 5.085, 2.168, 7.135
    tan = (25.047 - 24.639) / (x2 - x1)

    def top(x):
        return 25.047 - (x - x1) * tan

    ring = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]
    for a, b in pairwise(ring):
        m.poly(
            [(*a, 21.853), (*b, 21.853), (*b, top(b[0])), (*a, top(a[0]))],
            SILL,
            "paint",
        )
    m.poly([(*a, top(a[0])) for a in ring[:-1]], INK, "tile")
    frame(m, (x1, y1), (x2, y1))
    entrance(m, 0, 22.44, 0.805, WHITE, False)
    trim(m, 0, 0.176, 23.524, 0.636, 0.745, WHITE, 0.057)
    trim(m, 0, 0.207, 23.801, 0.182, 0.332, INK, 0.037)
    m.angles.pop()
    frame(m, (x2, y1), (x2, y2))
    for j in range(11):
        trim(m, 0, 0.015, 22.502 + j * 0.182, y2 - y1, 0.015, (149, 157, 161), 0.032)
    trim(m, 0, 0.038, 24.574, y2 - y1 + 0.089, 0.083, INK, 0.095)
    m.angles.pop()


def central_pair(m, s, w):
    west = s["number"] == "D42"
    sign = 1 if west else -1
    z = 22.625
    door = -sign * (w / 2 - 1.328)
    entrance(m, door, z, 0.902, WHITE if west else (23, 64, 126), False)
    trim(m, 0, 0.048, z - 0.673, w, 0.729, DARK if west else SILL, 0.123)
    trim(m, 0, 0.111, 27.609, w, 0.145, SILL, 0.318)
    trim(m, 0, 0.219, 27.718, w + 0.013, 0.093, INK, 0.166)
    trim(m, sign * (w / 2 - 0.132), 0.103, z - 0.398, 0.081, 5.481, INK, 0.124)
    # The two portions of the porch meet over the party wall.
    trim(m, door, 0.528, z + 2.207, 2.656, 0.091, (154, 149, 135), 1.134)
    trim(m, door, 0.53, z - 0.251, 2.493, 0.246, DARK, 1.103)
    if west:
        trim(m, -w / 2 + 0.033, 0.526, z - 0.14, 0.097, 2.359, SILL, 1.13)
        trim(m, door, 0.169, z + 1.035, 0.732, 0.846, WHITE, 0.057)
        trim(m, door, 0.205, z + 1.166, 0.341, 0.512, INK, 0.037)
        trim(m, door - 0.709, 0.176, z + 1.703, 0.164, 0.218, INK, 0.174)
        trim(m, door - 0.709, 0.234, z + 1.728, 0.104, 0.169, SILL, 0.123)
        trim(m, door, 0.181, z + 0.908, 0.293, 0.062, DARK, 0.056)
        side_store(m)
        frame(m, (4.053, 0), (4.043, 6.936))
        win(m, -1.461, 26.38, 0.974, 1.086, 1, 2, WHITE, 0.082)
        trim(m, -0.669, 0.079, 24.959, 0.074, 3.683, DARK, 0.104)
        m.angles.pop()
    else:
        trim(m, door, 0.184, z + 0.826, 0.056, 0.248, (211, 181, 113), 0.111)
    pane(
        m,
        sign * 2.162,
        z + 1.198,
        1.516,
        0.942,
        0.66 if west else 0.34,
        (0, 0.66) if west else (0.34, 1),
    )
    pane(
        m,
        sign * 0.906,
        z + 3.732,
        1.619,
        0.961,
        0.68 if west else 0.64,
        None if west else (0, 0.64),
    )
    pane(
        m,
        door,
        z + 3.732,
        1.596,
        0.961,
        0.348 if west else 0.633,
        None if west else (0, 0.633),
    )
    trim(m, 0.061, 0.013, 24.817, 0.012, 2.871, (95, 102, 106), 0.03)
    m.box(0.107, 3.828, 28.704, 0.586, 0.693, 1.964, (138, 134, 118), "paint")
    m.box(0.107, 3.828, 30.631, 0.628, 0.762, 0.09, SILL, "paint")
    verge(m, s)


def end_detail(m, s, w):
    z = s["ground"]
    if s["number"] == "D14":
        face14(m, s, w)
        return
    entrance(m, -1.981, z, 0.907, SILL, False)
    trim(m, -1.981, 0.427, z + 2.221, 2.132, 0.111, (152, 139, 115), 0.967)
    # Short vent over the left pane. The adjacent light opens beneath
    # a fixed top sash. The broader right window has a low crossrail.
    pane(m, -1.948, z + 3.596, 1.194, 1.257, 0.433, (0, 0.433))
    trim(m, -1.689, 0.093, z + 3.951, 0.647, 0.049, WHITE, 0.039)
    win(m, 1.146, z + 3.573, 1.593, 1.241, 3, 1, WHITE, 0.071)
    trim(m, 0.615, 0.094, z + 3.948, 0.534, 0.061, WHITE, 0.043)
    trim(m, 1.403, 0.094, z + 4.488, 1.052, 0.054, WHITE, 0.043)
    # The returns in the oblique view are part of the same square bay.
    # Carry the backing wall to the face of the return and turn the head.
    trim(m, 1.199, 0.483, z - 0.642, 2.311, 2.926, PAINT["pale"], 0.528)
    trim(m, 1.199, 0.556, z + 2.251, 2.431, 0.122, WHITE, 0.629)
    for corner in (0.063, 2.334):
        trim(m, corner, 0.54, z + 0.611, 0.098, 1.641, WHITE, 0.105)
    win(m, 1.199, z + 0.743, 2.041, 1.356, 3, 1, WHITE, 0.552)
    trim(m, 0.531, 0.564, z + 1.127, 0.673, 0.052, WHITE, 0.042)
    trim(m, 1.199, 0.566, z + 1.711, 0.675, 0.052, WHITE, 0.042)
    for a, b in (((0.043, 0.017), (0.043, -0.482)), ((2.355, -0.482), (2.355, 0.017))):
        frame(m, a, b)
        win(m, 0, z + 0.782, 0.344, 1.271, 1, 1, WHITE, 0.064)
        m.angles.pop()
    trim(m, 0, 0.14, s["eave"] - 0.137, w + 0.031, 0.172, SLATE, 0.203)
    trim(m, -0.041, 0.079, z - 0.313, 0.058, 5.633, SLATE, 0.094)
    for x, lid in ((0.279, BLUE), (0.943, (58, 86, 56))):
        trim(m, x, 2.819, z - 0.099, 0.542, 1.044, (54, 78, 45), 0.574)
        trim(m, x, 2.854, z + 0.938, 0.59, 0.077, lid, 0.636)
        for dx in (-0.214, 0.214):
            trim(m, x + dx, 2.456, z - 0.153, 0.104, 0.209, INK, 0.198)
    x, b, d = s["wall"]
    for dx in (-0.47, 0.47):
        trim(m, x + dx * b, d + 0.022, z + 1.038, 0.174, 0.062, SILL, 0.212)
    verge(m, s)


def face14(m, s, w):
    z = s["ground"]
    entrance(m, 1.826, z, 0.93, (139, 70, 46), False)
    trim(m, 1.826, 0.473, z + 2.214, 1.938, 0.139, SILL, 1.073)
    trim(m, 0, 0.14, s["eave"] - 0.137, w + 0.031, 0.172, SLATE, 0.203)
    for x, h, b in [(-1.078, 0.743, 2.373), (-1.15, 3.556, 1.924)]:
        win(m, x, z + h, b, 1.368, 3, 1, WHITE, 0.084)
        for side in (-1, 0, 1):
            trim(
                m,
                x + side * b / 3,
                0.119,
                z + h + (0.409 if side == -1 else 1.009),
                b / 3,
                0.053,
                WHITE,
                0.043,
            )
    pane(m, 1.759, z + 3.562, 0.994, 1.326, 0.508, (0, 0.508))
    frame(m, (w / 2, 0), (w / 2, 7.963))
    trim(m, -0.319, 0.084, z - 0.546, 0.086, 5.924, (113, 72, 51), 0.139)
    for x in (-1.347, 0.881):
        pane(m, x, z + 3.435, 1.016, 1.312, 0.462, (0.462, 1))
    win(m, 0.918, z + 0.882, 1.168, 1.198, 2, 1, WHITE, 0.074)
    m.angles.pop()
    verge(m, s)


def face(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    d = s["door"]
    if s["style"] == "central":
        return central_pair(m, s, w)
    if n in ("D14", "D50"):
        return end_detail(m, s, w)
    passage = s["style"] == "through"
    u = d * (w * 0.5 - 1.089)
    x = -d * (w * 0.192 if not passage else w * 0.111)
    col = {"W8": OAK, "D52": INK, "D50": DARK}.get(n, WHITE)
    entrance(m, u, z, 0.926, col, False)
    if n in ("D16", "D18", "D20", "W6"):
        win(m, u - d * 0.698, z + 0.327, 0.329, 1.675, 1, 1, WHITE, 0.142)
    trim(
        m,
        u,
        0.512,
        z + 2.236,
        2.129,
        0.163,
        (166, 156, 126),
        1.136,
    )
    trim(m, 0, 0.14, z + h - 0.137, w + 0.031, 0.172, SLATE, 0.203)
    trim(
        m,
        -d * w * (0.367 if passage else 0.478),
        0.133,
        z - 0.281,
        0.077,
        h + 0.341,
        SLATE,
        0.127,
    )
    if n == "D16":
        trim(m, 3.113, 0.497, z + 0.093, 0.516, 0.943, (40, 93, 159), 0.514)
        trim(m, 3.113, 0.501, z + 1.021, 0.601, 0.081, BLUE, 0.618)
        for dx in (-0.224, 0.224):
            trim(m, 3.113 + dx, 0.292, z + 0.077, 0.102, 0.199, INK, 0.196)
    low = 2.346
    hi = 1.964
    for a, v, b, j in [
        (x, 0.784, low, 3),
        (x, h - 1.872, hi, 2),
        (u, h - 1.872, 1.18 if n != "D20" else 1.663, 2),
    ]:
        win(m, a, z + v, b, 1.309, j, 2, WHITE, 0.194)
        trim(m, a, 0.232, z + v - 0.062, b + 0.174, 0.072, SILL, 0.196)
    if passage:
        win(m, -d * (w * 0.5 - 0.657), z + h - 1.872, 0.849, 1.308, 2, 2, WHITE, 0.186)
    if n in ("W8", "W5", "D20"):
        trim(m, u, 0.252, z + 1.278, 0.205, 0.152, col, 0.072)
    if n == "D52":
        for dx in (-1.975, -0.407, 1.25):
            slope = (s["ridge"] - s["eave"]) * 2 / s["split"]
            pts = [
                (dx + du, v, z + h + 0.099 + slope * v)
                for du, v in (
                    (-0.429, 2.417),
                    (0.429, 2.417),
                    (0.429, 3.628),
                    (-0.429, 3.628),
                )
            ]
            m.poly(pts, INK, "glass")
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
    split = s["split"]
    eave = s["eave"]
    ridge = s["ridge"]
    h = eave - z
    c = (122, 144, 161) if n == "D42" else PAINT[s["colour"]]
    role = "brick" if s["colour"] in ("red", "orange", "buff") else "paint"
    frame(m, s["a"], s["b"])
    if split >= t - 0.02:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)

    if s["style"] == "through":
        # Keep the shared undercroft open through the entire block.
        cut = x + 0.698 if s["door"] == 1 else r - 0.698
        inner = (
            (cut, y - 0.006, r + 0.017, split)
            if s["door"] == 1
            else (x - 0.027, y - 0.006, cut, split)
        )
        above = (
            (x - 0.027, y - 0.006, cut, split)
            if s["door"] == 1
            else (cut, y - 0.006, r + 0.017, split)
        )
        zone(m, p, inner, z - 0.983, eave, ridge, c, role, 1)
        zone(m, p, above, z + 2.47, eave, ridge, c, role, 1)
        m.box(
            (above[0] + above[2]) / 2,
            split / 2,
            z + 2.385,
            above[2] - above[0],
            split,
            0.14,
            c,
            "paint",
        )
    else:
        zone(m, p, bounds, z - 0.983, eave, ridge, c, role, 1)
    if split < t:
        zone(
            m,
            p,
            (x - 0.027, split, r + 0.017, t + 0.023),
            z - 0.874,
            s["rear"] - 0.135,
            s["rear"],
            c,
            role,
            1,
        )
    face(m, s, w, h)
    if n in ("W5", "W7", "D16", "D20"):
        stack(m, 1.137, split * 0.499, ridge)
    if n == "W8":
        for a, b in pairwise(q):
            if a[0] > 2.4 and b[0] > 2.4 and b[1] - a[1] > 6.2:
                frame(m, a, b)
                for u in (-1.123, 1.073):
                    win(m, u, z + 3.343, 0.715, 1.282)
                m.angles.pop()
    for a, b in pairwise(q):
        if b[0] - a[0] > -2.446 or min(a[1], b[1]) < t - 1.1:
            continue
        span = frame(m, a, b)
        high = s["rear"] if split < t else eave
        count = max(1, round(span / 2.79))
        for j in range(count):
            u = span * ((j + 0.5) / count - 0.5)
            if high - z > 2.427:
                win(m, u, z + 0.786, 1.161, 1.124)
            if high - z > 4.746:
                win(m, u, high - 1.857, 1.164, 1.218)

        m.angles.pop()
    m.angles.pop()
