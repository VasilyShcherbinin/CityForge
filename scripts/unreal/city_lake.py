"""Lake Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden
from city_florence import baystack
from city_manor import shrub
from city_obelisk import OAK, PAINT, gable, quoins, sash, stack
from city_swift import (
    CREAM,
    DARK,
    GREY,
    INK,
    SILL,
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


def layout(s, w):
    n = s["number"]
    d = s["door"]
    if n in ("5", "7", "9", "13", "15", "17", "19", "21", "23", "25"):
        s = {
            **s,
            "wall": [
                -d * w * 0.121,
                w * 0.661,
                2.487 if n in ("5", "7", "9") else 2.591,
            ],
        }
    if n in ("20", "24"):
        s = {**s, "wall": [-d * w * 0.121, w * 0.661, 0.996]}
    return s


def poles(s, w):
    if s["number"] in ("9", "17", "23", "27"):
        yield s["door"] * (w * 0.45 + 0.189), 2.406


def planting(s, w):
    if s["number"] in ("13", "21"):
        x = 0.847 if s["number"] == "13" else -0.792
        for i in range(4 if s["number"] == "13" else 2):
            yield x, 1.13, s["ground"] + i * 0.827, 0.473, 1.269
    if s["number"] == "24":
        yield -0.993, 0.691, s["ground"], 0.362, 1.763
    if s["number"] == "7":
        for dx in (-0.71, -0.04, 0.62):
            yield dx, 1.686, s["ground"], 0.409, 0.944


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        w, cen, ax = locality(s)
        s = layout(s, w)
        for u, v in poles(s, w):
            result.append([*(cen + ax @ np.array([u, -v])), 0.127])
        for u, v, z, r, h in planting(s, w):
            result.append([*(cen + ax @ np.array([u, -v])), r])
        if "wall" not in s:
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def pier_bay(m, n, z, c):
    # Separate brick cheeks interrupt the panes. The front sash is narrower
    # than the masonry panel and the canted side sashes narrower again.
    b = 1.347
    pts = [(-b, 0.016), (-0.863, -0.739), (0.863, -0.739), (b, 0.016)]
    for j, (a, bb) in enumerate(pairwise(pts)):
        side = frame(m, a, bb)
        render = n in ("7", "13", "21")
        trim(
            m,
            0,
            0.024,
            z - 0.532,
            side + 0.019,
            3.11,
            WHITE if render else c,
            0.104,
            "paint" if render else "brick",
        )
        win(
            m,
            0,
            z + 0.623,
            1.025 if j == 1 else 0.416,
            1.624,
            1,
            2,
            (201, 197, 179) if n == "5" else WHITE,
            0.148,
        )
        for level, span in ((0.554, side - 0.11), (2.406, side + 0.042)):
            trim(m, 0, 0.153, z + level, span, 0.127, WHITE, 0.173)
        m.angles.pop()
        m.poly(
            [(*a, z + 2.549), (*bb, z + 2.549), (0, 0.089, z + 3.113)], SLATE, "tile"
        )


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
        pier_bay(m, n, z, c)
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
    s = layout(s, w)
    garden(m, s)
    if "wall" in s:
        x, b, d = s["wall"]
        if n in ("1", "7", "24"):
            trim(
                m,
                x,
                d + 0.103,
                z - 0.756,
                b + 0.087,
                1.577,
                WHITE if n != "24" else GREY,
                0.253,
            )
        if n in ("5", "14", "16", "20"):
            for u in np.linspace(x - b * 0.473, x + b * 0.473, 9):
                trim(m, u, d, z + 0.698, 0.123, 0.262, SILL, 0.243)
            trim(m, x, d, z + 0.956, b + 0.047, 0.062, SILL, 0.26)
    for args in planting(s, w):
        shrub(m, *args)
    for u, d in poles(s, w):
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
