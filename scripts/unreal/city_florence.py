"""Florence Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden, projecting
from city_obelisk import BLUE, PAINT, gable, hipped, quoins, sash, stack
from city_swift import (
    BRICK,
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
from precinct_gallery import sign
from precinct_north import frame
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/florence.json").read_bytes())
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


def garage(m, x, z, w):
    trim(m, x, 0.136, z - 0.215, w, 2.45, WHITE, 0.207)
    for v in np.arange(0.17, 2.12, 0.291):
        trim(m, x, 0.182, z + v, w - 0.163, 0.024, GREY, 0.058)
    trim(m, x, 0.242, z + 2.264, w + 0.175, 0.14, SILL, 0.303)


def baystack(m, x, z, w, h, c, n):
    # Both floors follow the same three-sided projection.
    pts = [
        (x - w * 0.5, 0.031),
        (x - w * 0.33, -0.737),
        (x + w * 0.33, -0.737),
        (x + w * 0.5, 0.031),
    ]
    for j, (a, b) in enumerate(pairwise(pts)):
        span = frame(m, a, b)
        trim(
            m,
            0,
            0.016,
            z - 0.274,
            span + 0.027,
            h + 0.314,
            c,
            0.069,
            "brick" if n in ("26", "28") else "paint",
        )
        if n == "16":
            trim(m, 0, 0.074, z + 2.35, span, 1.056, GREY, 0.088)
        for u in (z + 0.681, z + h - 1.974):
            win(m, 0, u, span - 0.176, 1.564, 2 if j == 1 else 1, 2, WHITE, 0.166)
            trim(m, 0, 0.212, u + 1.577, span + 0.037, 0.16, WHITE, 0.306)
        m.angles.pop()
        m.poly(
            [
                (*a, z + h + 0.061),
                (*b, z + h + 0.061),
                (x, 0.064, z + h + (0.95 if n in ("26", "28") else 0.392)),
            ],
            SLATE,
            "tile",
        )
    m.poly([(*pt, z - 0.274) for pt in reversed(pts)], DARK, "plain")


def villa(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    u = 1.416 if n == "43" else -1.452 if n == "41a" else 0
    span = w - 3.32 if n in ("43", "41a") else w
    if n in ("43", "41a"):
        x = -4.125 if n == "43" else 5.427
        garage(m, x, z, 2.554)
        if n == "43":
            sash(m, x, z + h - 2.128, 0.947, 0.147, 1.263)
    entrance(m, u, z, 0.972, INK if n == "43" else WHITE)
    for x in (u - span * 0.261, u + span * 0.261):
        for j in (0.821, h - 2.048):
            sash(m, x, z + j, 1.29 if span > 7 else 1.029, 0.179, 1.553, 2)
    if n == "43":
        for v in (-0.807, 0.807):
            trim(m, u + v, 0.178, z - 0.273, 0.284, 2.707, CREAM, 0.239)
        arch(m, u, z + 2.384, 1.377, 0.545, 0.223, CREAM, DARK, 0.179)
        trim(m, u, 0.121, z + 3.206, 1.293, h - 3.344, CREAM, 0.129)
        trim(m, u, 0.191, z + 3.163, 1.477, 0.123, SILL, 0.282)
        trim(m, -2.38, 0.194, z - 0.19, 0.15, h + 0.15, WHITE, 0.226)
    else:
        sash(m, u, z + h - 2.029, 0.833, 0.174, 1.477)


def flats(m, w, z, q):
    for j, u in enumerate((-1.61, 2.121)):
        d = 0.214 if not j else 0.061
        if not j:
            trim(m, u, d, z - 0.083, 3.348, 5.971, BRICK, 0.244, "brick")
            trim(m, u, d + 0.077, z + 0.162, 2.761, 5.259, DARK, 0.122, "tile")
            trim(m, u, d + 0.239, z + 5.897, 3.569, 0.131, WHITE, 0.439)
        for v in (0.815, 3.831):
            win(m, u, z + v, 2.68 if not j else 2.131, 1.386, 2, 2, WHITE, d + 0.186)
    trim(m, 2.02, 0.172, z + 2.698, 1.321, 0.572, SLATE, 0.107)
    for j, name in enumerate(("COURT", "BOWMAN")):
        sign(m, name, 2.02, 0.216, z + 2.761 + 0.244 * j, 1.224, 0.17)
    for a, b in pairwise(q):
        if b[0] < a[0] - 6:
            frame(m, a, b)
            trim(m, 1.47, 0.164, z - 0.077, 3.156, 5.94, BRICK, 0.193, "brick")
            trim(m, 1.47, 0.231, z + 0.012, 2.801, 5.323, DARK, 0.104, "tile")
            for v in (0.835, 3.83):
                win(m, 1.47, z + v, 2.687, 1.469, 2, 2, WHITE, 0.325)
                win(m, -2.031, z + v, 2.128, 1.251)
            m.angles.pop()
        if abs(a[1] - b[1]) < 10:
            continue
        frame(m, a, b)
        for x in (-5, -1.6, 1.6, 5):
            for v in (0.844, 3.848):
                win(m, x, z + v, 1.426, 1.323, 2)
        m.angles.pop()


def school(m, s, p, q):
    z = s["ground"]
    crimson = (175, 30, 30)
    green = (31, 98, 69)
    for rect, e, r in [
        ((-35, -1, -12, 16.52), 3, 4.69),
        ((-12, -1, 13, 12.23), 3.03, 4.93),
        ((-12, 12.23, 13, 16.52), 3, 3.58),
        ((-35, 16.52, -25, 30), 3.04, 3.51),
        ((-25, 16.52, -10.21, 30), 3.22, 6.94),
        ((-10.21, 16.52, 13, 30), 2.99, 4.68),
        ((-35, 30, -24, 50), 3.1, 5.17),
        ((-24, 30, -12.33, 50), 3, 3.19),
        ((-12.33, 30, 13, 50), 3.05, 4.37),
    ]:
        hipped(m, p, rect, z - 0.977, z + e, z + r, PAINT["orange"], "brick")
    for a, b in pairwise(q):
        if np.linalg.norm(a - b) < 3.01:
            continue
        span = frame(m, a, b)
        trim(m, 0, 0.325, z + 2.848, span + 0.156, 0.186, WHITE, 0.34)
        count = max(1, round(span / 2.884))
        for j in range(count):
            u = span * ((j + 0.5) / count - 0.5)
            if abs(a[1]) < 0.013 and j == 2:
                for delta in (-0.468, 0.468):
                    win(m, u + delta, z + 0.06, 0.872, 2.49, 1, 2, crimson)
                trim(m, u, 0.532, z + 2.738, 2.47, 0.153, SLATE, 0.603)
            else:
                win(m, u, z + 0.858, min(span / count - 0.36, 2.151), 1.613, 3, 2)
            if j > 0:
                trim(
                    m,
                    u - span / count * 0.5,
                    0.243,
                    z - 0.233,
                    0.076,
                    3.121,
                    INK,
                    0.089,
                )
        m.angles.pop()
    x, w, d = s["wall"]
    for u in np.linspace(x - w * 0.5, x + w * 0.5, 37):
        trim(m, u, d, z - 0.391, 0.033, 1.512, green, 0.059)
    for y in [0.153, 0.937]:
        trim(m, x, d + 0.036, z + y, w, 0.054, green, 0.075)
    for u in [-0.766, 0.766]:
        trim(m, x + u, d + 0.12, z - 0.166, 0.082, 2.448, GREY, 0.116)
    trim(m, x, d + 0.191, z + 1.289, 1.877, 0.922, crimson, 0.125)
    sign(m, "Woolston Infant", x, d + 0.215, z + 1.835, 1.74, 0.192, CREAM)
    sign(m, "School", x, d + 0.216, z + 1.489, 1.217, 0.222, CREAM)


def homes(m, s, w, h, q):
    n = s["number"]
    style = s["style"]
    d = s["door"]
    z = s["ground"]
    x = -d * w * 0.166
    u = d * (w * 0.5 - 0.881)
    if style in ("listed", "villa", "wide"):
        villa(m, s, w, h)
        return
    if style == "bowman":
        flats(m, w, z, q)
        return
    if style == "polygon":
        garage(m, 0.277, z, 2.023)
        entrance(m, -5.91, z, 0.884, DARK, False)
        sash(m, -5.928, z + h - 2.061, 0.818, 0.142, 1.643)
        for a, b in pairwise(q):
            if min(a[1], b[1]) > -0.103:
                continue
            span = frame(m, a, b)
            for j in (0.892, h - 2.112):
                sash(m, 0, z + j, span - 0.289, 0.156, 1.608, 1)
            trim(m, 0, 0.186, z + h - 0.178, span + 0.022, 0.199, WHITE, 0.233)
            m.angles.pop()
        return
    if style == "side":
        if n == "3":
            trim(m, 0, 0.212, z - 0.077, 2.577, 0.874, WHITE, 0.243)
        win(
            m,
            0,
            z + 0.831,
            2.433 if n != "7" else 3.14,
            1.434,
            3,
            3 if n in ("9", "1") else 2,
        )
        trim(m, 0, 0.314, z + 2.34, 2.646 if n != "7" else 3.364, 0.133, WHITE, 0.344)
        win(
            m,
            0,
            z + h - 1.742,
            1.699 if n in ("9", "11") else 2.229,
            1.233,
            3 if n == "1" else 2,
        )
        if n in ("9", "1", "7"):
            for a, b in pairwise(q):
                if b[1] - a[1] > -4 or abs(b[1]) > 0.11:
                    continue
                span = frame(m, a, b)
                entrance(m, span * 0.5 - 1.069, z, 0.935, WHITE, False)
                m.angles.pop()
        return
    if style == "flush":
        for j in (0.891, h - 2.09):
            sash(m, 0, z + j, 1.22, 0.14, 1.578)
        return
    if style == "portal":
        entrance(m, u, z, 0.876, WHITE, n == "8")
        trim(m, u, 0.311, z + 2.694, 1.762, 0.182, CREAM, 0.391)
        trim(m, u - d * 0.72, 0.194, z - 0.148, 0.17, 2.881, CREAM, 0.247)
        for j in (0.774, h - 2.214):
            sash(m, x, z + j, 1.515, 0.17, 1.591, 2)
        sash(m, d * (w * 0.5 - 0.449), z + h - 2.213, 0.663, 0.155, 1.597, 1)
        return
    tone = {
        "2": INK,
        "12": INK,
        "16": INK,
        "18": BLUE,
        "23": INK,
        "31": (164, 49, 34),
        "41": INK,
    }.get(n, WHITE)
    if n == "37":
        u = 0.038
        x = -1.548
    entrance(
        m,
        u,
        z,
        0.893,
        tone,
        style not in ("hood", "bow", "gable") and n not in ("26", "28", "41"),
    )
    if style == "arch":
        for j in (0.839, h - 2.101):
            sash(m, x, z + j, 1.263, 0.166, 1.539)
        if n == "23":
            quoins(m, -w * 0.47, z, h)
    elif style in ("stacked", "garage"):
        if n == "16":
            garage(m, -2.451, z, 2.163)
            sash(m, -2.472, z + h - 2.013, 0.94)
            x = 0.226
        baystack(m, x, z, 2.714, h, PAINT[s["colour"]] if n != "16" else WHITE, n)
        if n == "41":
            rooflet(m, u, z + 2.47, 1.759, 0.5, 0.14, BRICK)
    elif style in ("hood", "box"):
        if n == "37":
            x = -1.479
            u = 1.369
            win(m, u, z + 0.82, 1.226, 1.413)
        b = 1.91 if n == "37" else 2.559
        trim(m, x, 0.441, z - 0.246, b, 2.731, WHITE, 0.533)
        win(m, x, z + 0.76, b - 0.239, 1.494, 3, 2, WHITE, 0.596)
        if n == "33":
            trim(m, x, 0.186, z + 2.442, b, 0.77, WHITE, 0.15)
        if style == "hood":
            rooflet(m, 0, z + 2.511, w, 0.952, 0.457, SLATE if n != "37" else BRICK)
        else:
            trim(m, x, 0.623, z + 2.429, b + 0.123, 0.114, SLATE, 0.68)
        win(m, x if n != "37" else 0.141, z + h - 1.882, 1.937, 1.337, 3)
    elif style == "slim":
        win(m, x, z + 0.755, 2.26, 1.396, 3)
        win(m, x, z + h - 1.799, 1.823, 1.112)
    else:
        b = min(w - 0.5 - 1.391, 2.717)
        projecting(
            m,
            x,
            z,
            b,
            2.533,
            0.696,
            WHITE,
            bow=style == "bow",
            apron=BRICK if n in ("15", "31") else WHITE,
        )
        if style == "gable":
            gable(m, x, 0.143, z + h - 0.177, b + 0.316, 1.386, WHITE)
            for j in [-0.624, 0, 0.624]:
                trim(
                    m,
                    x + j,
                    0.194,
                    z + h - 0.176,
                    0.093,
                    1.274 - abs(j) * 0.822,
                    DARK,
                    0.094,
                )
            rooflet(m, u, z + 2.244, 1.499, 0.672, 0.497, SLATE)
        if style == "bow":
            rooflet(m, u, z + 2.47, 1.759, 0.511, 0.124, BRICK)
            win(m, x, z + h - 1.914, 2.368, 1.347, 4, 3)
        else:
            sash(
                m,
                x,
                z + h - 2.02,
                1.273 if n != "6a" else 2.049,
                0.162,
                1.452,
                3 if n == "6a" else 2,
            )
    if n not in ("6a", "15", "17", "27", "29", "37", "39", "41"):
        sash(m, u, z + h - 2.025, 0.701, 0.161, 1.453, 1)
    if n == "2" and "wall" in s:
        x, b, d = s["wall"]
        u = x - b * 0.5
        trim(m, u, d + 0.13, z - 0.17, 0.061, 3.154, DARK, 0.092)
        trim(m, u, d + 0.19, z + 2.459, 0.673, 0.394, WHITE, 0.125)
        trim(m, u - 0.177, d + 0.211, z + 2.528, 0.225, 0.232, BLUE, 0.058)
        sign(m, "P", u - 0.177, d + 0.237, z + 2.64, 0.173, 0.152)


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
    if style == "school":
        school(m, s, p, q)
        m.angles.pop()
        return
    if split >= t - 0.02:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)
    if n in ("34", "41a"):
        cut = -0.829 if n == "34" else 4.076
        zone(
            m,
            p,
            (cut, y - 0.006, r + 0.017, split),
            z - 0.737,
            z + 2.712,
            z + 2.829,
            c,
            role,
            1,
        )
        bounds = (x - 0.027, y - 0.006, cut, split)
    if n in ("30", "32", "41a", "43", "45", "36"):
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
    if n not in ("34", "41a"):
        trim(
            m,
            0,
            0.207,
            z + h - 0.116,
            w + 0.014,
            0.131,
            WHITE if n not in ("6", "8", "30") else SLATE,
            0.224,
        )
        trim(m, -w * 0.469, 0.146, z - 0.287, 0.078, h + 0.224, SLATE, 0.121)
    if n in (
        "2",
        "6",
        "9",
        "12",
        "15",
        "18",
        "20",
        "23",
        "26",
        "28",
        "30",
        "31",
        "32",
        "34",
        "37",
        "43",
    ):
        u = w * 0.342 if s["door"] >= 0 else -w * 0.342
        stack(m, u if n != "34" else -3.12, split * 0.482, ridge)
        if n in ("30", "43"):
            stack(m, -1.837 if n == "43" else -u, split * 0.47, ridge)
    if n == "30":
        for a, b in pairwise(q):
            if b[1] - a[1] < 6:
                continue
            span = frame(m, a, b)
            trim(m, 0, 0.042, z - 0.225, span - 0.013, h + 0.201, BRICK, 0.072, "brick")
            sash(m, -span * 0.264, z + 0.831, 1.167, 0.186, 1.59)
            m.angles.pop()
    garden(m, s)
    if style not in ("polygon", "bowman"):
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
