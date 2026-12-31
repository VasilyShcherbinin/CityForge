"""Lake Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden, projecting
from city_florence import baystack
from city_obelisk import OAK, PAINT, gable, quoins, sash, stack
from city_swift import (
    BRICK,
    CREAM,
    DARK,
    INK,
    SLATE,
    WHITE,
    entrance,
    locality,
    rooflet,
)
from old_high import arch
from port_canal import trim
from precinct_north import frame
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/lake.json").read_bytes())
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


def home(m, s, w, h, q):
    n = s["number"]
    z = s["ground"]
    style = s["style"]
    d = s["door"]
    c = PAINT[s["colour"]]
    if style == "lobby":
        x = -d * 1.067
        u = d * 1.913
        baystack(m, x, z, 2.652, h, WHITE if n == "27" else CREAM, n)
        if n == "27":
            trim(m, u, 0.077, z - 0.191, 2.144, 2.535, WHITE, 0.162)
        entrance(m, u, z, 0.929, (204, 131, 42) if n == "27" else WHITE, False)
        rooflet(m, u, z + 2.334, 2.228, 0.748, 0.435, SLATE)
        if n == "27":
            win(m, u - 0.716, z + 0.716, 0.417, 1.403, 1, 1)
        else:
            for du in (-0.846, 0.846):
                trim(m, u + du, 0.437, z + 1.793, 0.082, 0.799, OAK, 0.453)
        return

    if style == "double":
        baystack(m, 0, z, 2.71, h, c, n)
        gable(m, 0, 0.793, z + h - 0.112, 3.244, 1.283, c)
        if n == "3":
            for dx in (-0.713, -0.379, 0, 0.379, 0.713):
                trim(
                    m,
                    dx,
                    0.846,
                    z + h - 0.101,
                    0.096,
                    1.228 - abs(dx) * 0.769,
                    DARK,
                    0.104,
                )
            for v in (2.324, h - 0.205):
                trim(m, 0, 0.965, z + v, 2.201, 0.141, INK, 0.176)
    elif style == "canted":
        projecting(
            m,
            0,
            z,
            2.67,
            2.523,
            0.56,
            DARK if n == "5" else WHITE,
            apron=WHITE if n in ("7", "13", "21") else BRICK,
        )
        sash(m, 0, z + h - 1.995, 1.166, 0.144, 1.486, 1)
        if n in ("19", "6"):
            quoins(m, -w * 0.449, z, h)
    else:
        x = -d * 0.808 if style == "arch" else 0
        b = w * 0.582 if style == "arch" else w * 0.864
        role = "brick" if s["colour"] in ("buff", "red", "orange") else "paint"
        trim(m, x, 0.248, z - 0.28, b, h + 0.292, c, 0.339, role)
        gable(m, x, 0.328, z + h - 0.075, b + 0.094, 1.116, c)
        head = INK if n == "22" else (56, 96, 48) if n == "20" else WHITE
        for v in (0.743, h - 1.996):
            if style == "twin":
                for u in (-0.641, 0.641):
                    sash(m, x + u, z + v, 0.912, 0.423, 1.461, 1)
                    trim(m, x + u, 0.452, z + v + 1.439, 1.145, 0.166, CREAM, 0.161)
            else:
                win(m, x, z + v, b - 0.589, 1.408, 2, 2, WHITE, 0.434)
                for level in (-0.064, 1.404):
                    trim(m, x, 0.462, z + v + level, b - 0.381, 0.144, head, 0.137)
        if style == "arch":
            u = d * (w * 0.5 - 0.872)
            entrance(m, u, z, 0.892, WHITE, False)
            arch(m, u, z + 2.348, 1.458, 0.611, 0.193, WHITE, DARK, 0.192)
            for dx in (-0.651, 0.651):
                trim(m, u + dx, 0.168, z - 0.237, 0.166, 2.618, WHITE, 0.298)
        if n == "6":
            quoins(m, w * 0.464, z, h)
        if n == "4":
            trim(m, -1.319, 0.46, z + 3.108, 0.266, 0.293, (234, 200, 57), 0.164)
    if style != "arch":
        for a, b in pairwise(q):
            if (
                a[0] * d < w * 0.439
                or abs(b[1] - a[1]) < 4.457
                or min(a[1], b[1]) > 0.42
            ):
                continue
            span = frame(m, a, b)
            entrance(m, d * (2.226 - span * 0.5), z, 0.94, WHITE, False)
            m.angles.pop()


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
    zone(m, p, bounds, z - 0.983, eave, ridge, c, role, 1)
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
    home(m, s, w, h, q)
    if s["style"] not in ("twin", "panel", "double", "arch"):
        trim(m, 0, 0.207, z + h - 0.116, w + 0.014, 0.131, SLATE, 0.224)
    trim(m, -w * 0.479, 0.146, z - 0.287, 0.078, h + 0.224, SLATE, 0.121)
    if n in ("3", "7", "11", "17", "19", "25", "27", "14", "20", "24"):
        u = -w * 0.357 * s["door"]
        stack(m, u, split * 0.482, ridge)
    garden(m, s)
    if n in ("17", "23") and "wall" in s:
        x, b, d = s["wall"]
        u = x - s["door"] * (b * 0.437)
        trim(m, u, d + 0.042, z - 0.487, 0.058, 2.876, SLATE, 0.063)
        trim(m, u, d + 0.089, z + 1.917, 0.362, 0.471, WHITE, 0.063)
        trim(m, u - 0.078, d + 0.128, z + 2.192, 0.126, 0.131, (32, 75, 167), 0.027)
        for i in range(3):
            trim(m, u, d + 0.126, z + 2.128 - i * 0.058, 0.265, 0.022, SLATE, 0.026)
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
