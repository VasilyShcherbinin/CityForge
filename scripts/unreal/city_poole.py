"""Poole Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden, projecting
from city_florence import baystack, garage
from city_obelisk import OAK, PAINT, gable, hipped, sash, stack
from city_swift import (
    BRICK,
    DARK,
    INK,
    SILL,
    SLATE,
    WHITE,
    entrance,
    locality,
    rooflet,
    triangle,
)
from port_canal import trim
from precinct_north import frame
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/poole.json").read_bytes())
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
        if "wall" not in s:
            continue
        _w, cen, ax = locality(s)
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def loft(m, s, w):
    # Number 32B has a very low front eave, with roof lights over the bedrooms.
    z = s["ground"]
    eave = s["eave"]
    slope = (s["ridge"] - eave) / (s["split"] * 0.5)
    for side in (-1, 1):
        for x in (1.332, 2.35, 4.623, 5.716):
            for pad, h, col, role in (
                (0.471, 0.084, WHITE, "paint"),
                (0.403, 0.112, (66, 83, 94), "glass"),
            ):
                m.poly(
                    [
                        (side * x + u, y, eave + h + slope * y)
                        for u, y in (
                            (-pad, 2.1 - pad),
                            (pad, 2.1 - pad),
                            (pad, 2.1 + pad),
                            (-pad, 2.1 + pad),
                        )
                    ],
                    col,
                    role,
                )
        win(m, side * 5.71, z + 0.881, 1.432, 1.169)
        win(m, side * 2.756, z + 0.967, 0.676, 1.153, 1, 2)
        entrance(m, side * 1.343, z, 0.954, WHITE, False)
        gable(m, side * 1.343, 0.633, z + 2.396, 1.654, 0.772, WHITE)
        trim(m, side * 1.343, 0.642, z + 2.334, 1.67, 0.086, WHITE, 0.686)
        for x in (2.549, 3.038):
            trim(m, x * side, 0.125, z + 0.342, 0.413, 0.451, WHITE, 0.168)


def detached(m, w, z, h):
    # The glazed ground extension runs across the front. Keep the upper infill off centre.
    trim(m, 1.233, 0.122, z + 2.773, 6.994, h - 2.813, WHITE, 0.154)
    for u, b in [(-2.792, 2.006), (0.481, 1.493), (3.34, 2.029)]:
        win(m, u, z + h - 1.924, b, 1.417, 3 if b > 2 else 2, 2, WHITE, 0.209)
    trim(m, 0, 0.621, z - 0.315, w - 0.101, 2.761, WHITE, 0.685)
    for u in (-3.346, 3.346):
        win(m, u, z + 0.562, 3.369, 1.763, 4, 2, WHITE, 0.758)
    for u in (-0.607, 0.607):
        win(m, u, z + 0.045, 1.008, 2.247, 1, 2, WHITE, 0.762)
    trim(m, 0, 0.88, z + 2.482, w + 0.015, 0.092, SLATE, 0.904)
    for u in (-1.354, 1.354):
        trim(m, u, 0.741, z - 0.141, 0.141, 2.561, WHITE, 0.301)


def cladding(m, s, w, z, h):
    d = s["door"]
    trim(m, 0, 0.128, z + 2.511, w - 0.015, h - 2.512, WHITE, 0.161)
    for v in np.arange(2.581, h - 0.072, 0.199):
        trim(m, 0, 0.144, z + v, w - 0.024, 0.019, (181, 181, 174), 0.039)
    win(m, -1.414 * d, z + h - 1.337, 1.651, 0.962, 2, 2, WHITE, 0.216)
    win(m, 1.277 * d, z + h - 2.347, 1.548, 1.967, 2, 2, WHITE, 0.214)
    win(m, -1.306 * d, z + 0.039, 1.903, 2.133, 2, 2)
    win(m, 1.374 * d, z + 0.719, 1.282, 1.39)
    entrance(m, -0.092 * d, z, 0.856, WHITE, False)
    trim(m, w * 0.483, 0.186, z - 0.334, 0.116, h + 0.388, SLATE, 0.111)
    if s["number"] == "15":
        # Opaque pale green lower panels visible at the end.
        for u in (-1.391, 1.417):
            trim(m, u, 0.224, z + 0.036, 1.208, 0.729, (156, 176, 173), 0.092)


def homes(m, s, w, h, q):
    n = s["number"]
    style = s["style"]
    d = s["door"]
    z = s["ground"]
    if style == "cladding":
        cladding(m, s, w, z, h)
        return
    if style == "loft":
        loft(m, s, w)
        return
    if style == "sunroom":
        detached(m, w, z, h)
        return
    if style == "court":
        pairs = 1 if n == "34-40" else 3
        for j in range(pairs):
            x = w * ((j + 0.5) / pairs - 0.5)
            for side in (-1, 1):
                entrance(m, x + side * 0.714, z, 0.876, WHITE, False)
                for v in (0.706, h - 1.734):
                    win(m, x + side * w / pairs * 0.303, z + v, 1.822, 1.216, 2)
                win(m, x + side * 0.867, z + h - 1.722, 0.719, 1.186, 1, 2)
            rooflet(m, x, z + 2.342, 3.424, 0.631, 0.41, SLATE)
        return
    if style == "duplex":
        for side in (-1, 1):
            entrance(m, side * 0.687, z, 0.911, WHITE, False)
            for v in (0.809, h - 1.981):
                win(m, side * 2.334, z + v, 1.673, 1.381, 2)
        rooflet(m, 0, z + 2.361, 3.001, 0.73, 0.427, SLATE)
        return
    if style == "corner":
        projecting(m, -2.341, z, 3.625, 2.916, 0.54, WHITE, apron=PAINT["grey"])
        win(m, -2.31, z + 3.414, 2.679, 1.564, 3)
        entrance(m, 0.546, z, 0.989, INK, False)
        for v in (0.921, 3.376):
            win(m, 2.689, z + v, 1.444, 1.526)
        for a, b in pairwise(q):
            if b[1] - a[1] < 2.1:
                continue
            span = frame(m, a, b)
            count = max(1, round(span / 3.135))
            for i in range(count):
                for v in (0.922, 3.421):
                    win(m, span * ((i + 0.5) / count - 0.5), z + v, 1.374, 1.367)
            m.angles.pop()
        return
    x = -d * w * 0.154
    u = d * (w * 0.5 - 0.792)
    if style == "modern":
        u = d * w * 0.171
        entrance(m, u, z, 0.911, WHITE, False)
        for j in (0.837, h - 1.776):
            win(m, -d * w * 0.216, z + j, 1.874, 1.203, 3)
        win(m, u, z + h - 1.821, 1.101, 1.319)
        if n in ("25", "28"):
            for a, b in pairwise(q):
                if a[1] > 1.1 and b[0] - a[0] > 1.82:
                    span = frame(m, a, b)
                    garage(m, 0, z, span - 0.268)
                    m.angles.pop()
        return
    tone = {"4": (107, 51, 32), "12": (67, 42, 31), "21": OAK, "23": DARK}.get(n, WHITE)
    entrance(m, u, z, 0.876, tone, False)
    if style == "gable":
        baystack(m, x, z, 2.796, h, PAINT[s["colour"]], n)
        gable(m, x, 0.764, z + h - 0.104, 3.569, 1.203, WHITE)
        triangle(m, x, 0.803, z + h - 0.059, 2.825, 0.907, SILL)
        sash(m, u, z + h - 2.015, 0.673, 0.149, 1.399, 1)
        trim(m, u, 0.238, z + 2.313, 1.279, 0.136, SILL, 0.263)
        return
    if style == "lean":
        trim(
            m,
            x,
            0.361,
            z - 0.216,
            2.431,
            2.613,
            PAINT[s["colour"]],
            0.393,
            "brick" if s["colour"] == "red" else "paint",
        )
        win(m, x, z + 0.77, 2.221, 1.411, 2 if n == "22" else 3, 2, WHITE, 0.521)
        rooflet(m, 0, z + 2.419, w, 0.715, 0.285, SLATE)
        win(m, x, z + h - 1.851, 1.777, 1.283, 3 if n == "14" else 2)
        if n == "22":
            m.poly(
                [
                    (u + 0.201 * np.cos(t), -0.15, z + 1.539 + 0.329 * np.sin(t))
                    for t in np.linspace(0, 2 * np.pi, 17)[:-1]
                ],
                SLATE,
                "glass",
            )
        return
    if style == "tiled" or style == "paired":
        if n == "2":
            trim(m, x, 0.446, z - 0.311, 2.761, 2.719, WHITE, 0.524)
            win(m, x, z + 0.623, 2.486, 1.651, 3, 2, WHITE, 0.605)
        else:
            projecting(
                m, x, z, 2.534, 2.362, 0.681, WHITE, apron=BRICK if n == "4" else WHITE
            )
        rooflet(m, 0, z + 2.398, w, 0.91, 0.377, BRICK if n == "2" else SLATE)
        for delta in (-0.532, 0.532):
            sash(m, x + delta, z + h - 2.023, 0.725, 0.13, 1.457, 1)
        return
    projecting(m, x, z, 2.521, 2.428, 0.682, WHITE, apron=BRICK if n == "10" else WHITE)
    win(
        m, x, z + h - 1.952, 1.308 if n == "10" else 1.064, 1.392, 2 if n == "10" else 1
    )
    trim(m, u, 0.197, z + 2.184, 1.219, 0.15, SILL, 0.256)


def build(m, key):
    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    n = s["number"]
    style = s["style"]
    z = s["ground"]
    split = s["split"]
    eave = s["eave"]
    ridge = s["ridge"]
    h = eave - z
    c = PAINT[s["colour"]]
    role = "brick" if s["colour"] in ("red", "orange", "buff") else "paint"
    frame(m, s["a"], s["b"])
    if split >= t - 0.02:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)
    if n == "25":
        cut = -2.321
        zone(
            m,
            p,
            (x - 0.027, y - 0.006, cut, split),
            z - 0.798,
            z + 2.83,
            z + 3.186,
            c,
            role,
            1,
        )
        bounds = (cut, y - 0.006, r + 0.017, split)
    if n == "28":
        cut = 3.537
        zone(
            m,
            p,
            (cut, y - 0.006, r + 0.017, split),
            z - 0.798,
            z + 2.882,
            z + 3.106,
            c,
            role,
            1,
        )
        bounds = (x - 0.027, y - 0.006, cut, split)
    if n in ("C2989", "25", "27"):
        hipped(m, p, bounds, z - 0.917, eave, ridge, c, role)
    else:
        zone(m, p, bounds, z - 0.917, eave, ridge, c, role, 1)
    if split < t:
        zone(
            m,
            p,
            (x - 0.027, split, r + 0.017, t + 0.023),
            z - 0.874,
            s["rear"],
            s["rear"],
            c,
            role,
            1,
        )
    homes(m, s, w, h, q)
    if style not in ("sunroom", "loft", "cladding"):
        trim(m, 0, 0.207, z + h - 0.116, w + 0.014, 0.131, SLATE, 0.224)
        trim(m, -w * 0.469, 0.146, z - 0.287, 0.078, h + 0.224, SLATE, 0.121)
    if n in ("4", "8", "12", "16", "20", "24", "21", "23"):
        u = w * 0.357 if s["door"] >= 0 else -w * 0.357
        stack(m, u, split * 0.482, ridge)
    garden(m, s)
    if n in ("10", "12") and "wall" in s:
        x, b, d = s["wall"]
        trim(m, x, d + 0.11, z - 0.532, b + 0.09, 0.987, WHITE, 0.311)
        for i in (-0.225, 0.225):
            u = x + i * b
            for j in range(4):
                trim(
                    m,
                    u,
                    d - 0.121 + j * 0.066,
                    z + 0.351 + j * 0.341,
                    b * (0.457 - j * 0.066),
                    0.425,
                    (61 + j * 4, 82 + j * 3, 39),
                    0.479,
                    "plain",
                )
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
