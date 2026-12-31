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


def face(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    d = s["door"]
    central = s["style"] == "central"
    passage = s["style"] == "through"
    u = d * (w * 0.5 - (1.089 if not central else 1.26))
    x = -d * (w * 0.192 if not passage else w * 0.111)
    col = {"D42": (28, 79, 147), "W8": OAK, "D52": INK, "D50": DARK}.get(n, WHITE)
    entrance(m, u, z, 0.926, col, False)
    if n in ("D16", "D18", "D20", "W6"):
        win(m, u - d * 0.698, z + 0.327, 0.329, 1.675, 1, 1, WHITE, 0.142)
    trim(
        m,
        u,
        0.512,
        z + 2.236,
        2.129 if not central else 2.589,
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
    if n == "D42":
        trim(m, u, 0.212, z + 0.406, 0.059, 0.236, (211, 181, 113), 0.16)
    low = 1.746 if central else 2.346
    hi = 1.964 if not central else 1.732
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
    c = PAINT[s["colour"]]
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
    if n in ("W5", "W7", "D16", "D20", "D42"):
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
