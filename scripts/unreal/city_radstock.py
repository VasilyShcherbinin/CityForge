"""Radstock Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden, projecting
from city_florence import baystack
from city_obelisk import OAK, PAINT, gable, hipped, sash, stack
from city_swift import (
    BRICK,
    CREAM,
    DARK,
    GREY,
    INK,
    LEAF,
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
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/radstock.json").read_bytes())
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
        if s["style"] == "buriton":
            _width, cent, axes = locality(s)
            for u in np.linspace(2.889, 10.001, 24):
                result.append([*(cent + axes @ np.array([u, -2.595])), 0.212])
        if "wall" not in s:
            continue
        _w, cen, ax = locality(s)
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def senior(m, s, z, w, h, q):
    n = s["number"]
    if n == "C2414":
        # Later buff wing with a ramp, canopy and dark handrails.
        trim(m, 0, 0.097, z - 0.312, w, 6.28, PAINT["buff"], 0.161, "brick")
        for t in (0.894, h - 1.876):
            win(m, 1.498, z + t, 2.133, 1.345, 3)
        win(m, -1.735, z + h - 1.876, 1.235, 1.329)
        entrance(m, -1.464, z, 0.959, WHITE, False)
        trim(m, -1.428, 1.376, z + 2.513, 2.693, 0.193, WHITE, 1.451)
        for u in [-2.574, -0.281]:
            trim(m, u, 1.356, z - 0.196, 0.133, 2.788, WHITE, 0.178)
        trim(m, 1.468, 0.187, z + 2.79, 1.614, 0.782, WHITE, 0.195)
        for i, name in enumerate(("HOUSE", "BUTTERCUP")):
            sign(m, name, 1.456, 0.214, z + 2.981 + 0.359 * i, 1.428, 0.207, LEAF)
        for j in range(3):
            win(m, -4.274 - j * 1.115, z + 0.494, 1.017, 2.032, 2, 2, WHITE, -0.927)
        # Earlier stock wing across the recess.
        m.angles.append((0, -10.528, 0.071))
        for y in (0.816, h - 2.146):
            for x in (-1.155, 1.151):
                sash(m, x, z + y, 1.286, 0.144, 1.634)
        for u in (-2.586, 0.004, 2.562):
            trim(m, u, 0.128, z - 0.391, 0.244, h + 0.391, CREAM, 0.221)
        trim(m, 0, 0.193, z + 2.913, 6.629, 0.19, CREAM, 0.266)
        m.angles.pop()
        return
    # White pilaster heads and string courses are independent of the window plane.
    trim(m, -4.86, 0.054, z - 0.717, 2.561, h + 0.611, BRICK, 0.134, "brick")
    for v in (0.863, h - 2.211):
        for x in (-5.318, -4.231):
            sash(m, x, z + v, 0.656, 0.155, 1.434, 1)
        for x in (-1.431, 4.11):
            sash(m, x, z + v, 1.877, 0.154, 1.793, 3)
        if v > 2:
            sash(m, 1.382, z + v, 0.873, 0.16, 1.762, 1)
    for u in (-3.359, -2.684, -0.173, 0.36, 2.355, 2.859, 5.414, 6.027):
        for v in (-0.142, 3.294):
            trim(m, u, 0.188, z + v, 0.223, 3.181, WHITE, 0.206)
            trim(m, u, 0.258, z + v + 3.007, 0.355, 0.182, WHITE, 0.272)
            trim(m, u, 0.228, z + v, 0.291, 0.214, SILL, 0.227)
    for v in (3.057, h - 0.252):
        trim(m, 1.292, 0.245, z + v, 9.816, 0.244, WHITE, 0.259)
    entrance(m, 1.383, z, 1.158, WHITE, True)
    arch(m, 1.382, z + 2.181, 1.445, 0.569, 0.173, WHITE, DARK, 0.16)


def estate(m, s, w, z, q):
    style = s["style"]
    if style == "lowrise":
        for side in (-1, 1):
            trim(m, side * w * 0.47, 0.171, z - 0.49, 0.124, 5.983, GREY, 0.18)
        for x in (-w / 3, 0, w / 3):
            for delta in (-3.638, 3.638):
                for j in (0.87, 3.58):
                    win(m, x + delta, z + j, 2.637, 1.357, 3)
            for delta in (-0.537, 0.537):
                entrance(m, x + delta, z, 0.859, OAK, False)
            win(m, x, z + 3.781, 1.584, 1.014)
            trim(m, x, 0.611, z + 2.341, 2.471, 0.143, WHITE, 0.634)
        return
    if style == "laburnum":
        trim(m, 0, 0.075, z - 0.19, 5.423, 8.604, PAINT["buff"], 0.162, "brick")
        for j in range(3):
            v = z + j * 2.782
            for side in (-1, 1):
                for u in (4.604, 7.421):
                    win(m, u * side, v + 0.916, 2.716, 1.34, 3)
                win(
                    m,
                    (0.787 if j else 1.785) * side,
                    v + 1.087,
                    1.182,
                    1.019,
                    2,
                    2,
                    WHITE,
                    0.234,
                )
        for x in (-0.491, 0.491):
            win(m, x, z + 0.044, 0.937, 2.222, 1, 1, WHITE, 0.254)
        trim(m, 0, 0.667, z + 2.408, 5.527, 0.162, SLATE, 0.676)
        for x in (-2.699, 2.699):
            trim(m, x, 0.226, z - 0.138, 0.191, 2.587, WHITE, 0.233)
        return
    if style == "robere":
        cores = 3 if s["number"] == "C2407" else 2
        for side in (-1, 1):
            trim(
                m,
                side * (w * 0.5 - 2.026),
                0.086,
                z - 0.118,
                3.463,
                8.785,
                DARK,
                0.113,
                "tile",
            )
        for i in range(cores):
            x = w * ((i + 0.5) / cores - 0.5)
            for j in range(3):
                for delta in (-3.355, 3.355):
                    win(
                        m,
                        x + delta,
                        z + 0.927 + j * 2.847,
                        3.341,
                        1.335,
                        3,
                        2,
                        WHITE,
                        0.219,
                    )
                if j:
                    win(m, x, z + 1.138 + j * 2.847, 1.389, 1.07, 2)
            for delta in (-0.41, 0.41):
                trim(m, x + delta, 0.132, z + 0.052, 0.781, 2.128, (108, 45, 38), 0.176)
                panel(
                    m, x + delta, 0.155, z + 0.849, 0.549, 1.192, (91, 98, 111), "glass"
                )
            trim(m, x, 0.481, z + 2.226, 2.115, 0.171, DARK, 0.492)
            trim(m, x, 0.625, z - 0.348, 2.126, 0.424, GREY, 0.669)
            trim(m, x + 1.185, 0.114, z + 1.29, 0.475, 0.262, CREAM, 0.115)
            sign(m, "ROBERE", x + 1.185, 0.14, z + 1.434, 0.437, 0.102, DARK)
        return
    # Wider three-storey side wings at 25-27.
    for a, b in pairwise(q):
        if b[0] - a[0] < 3:
            continue
        span = frame(m, a, b)
        for j in range(3):
            count = round(span / 3.382)
            for k in range(count):
                x = span * ((k + 0.5) / count - 0.5)
                if j == 0 and count == 3 and k == 1:
                    entrance(m, 0, z, 1.165, DARK, False)
                else:
                    win(m, x, z + 0.862 + j * 2.778, 1.816, 1.315, 3)
        m.angles.pop()


def buriton(m, w, z, h):
    for x in [-w * 0.479, -2.681, 2.681, w * 0.479]:
        for i in range(15):
            trim(
                m,
                x,
                0.427 if abs(x) < 3 else 0.143,
                z + i * 0.387,
                0.663 if i % 2 else 0.396,
                0.371,
                BRICK,
                0.158,
                "brick",
            )
    trim(m, 0, 0.132, z + 2.774, w, 0.177, BRICK, 0.199, "brick")
    trim(m, 0, 0.361, z - 0.338, 5.323, h + 0.371, PAINT["buff"], 0.376, "brick")
    trim(m, 0, 0.436, z + 2.774, 5.367, 0.189, BRICK, 0.163, "brick")
    gable(m, 0, 0.466, z + h - 0.056, 5.661, 1.775, PAINT["buff"])
    trim(m, 0, 0.492, z + h + 0.614, 0.469, 0.331, BRICK, 0.099, "brick")
    # The narrow return window faces the side path below the hip.
    m.angles.append((np.pi * 0.5, w * 0.5, 3.727))
    win(m, 0, z + 0.842, 1.249, 1.404, 2, 1, OAK, 0.139)
    trim(m, 0, 0.068, z + 2.774, 7.422, 0.176, BRICK, 0.137, "brick")
    m.angles.pop()
    for j in (0.798, h - 1.943):
        for i, x in enumerate((-7.39, -4.441, -1.674, 1.674, 4.446, 7.39)):
            win(
                m,
                x,
                z + j,
                1.44 if i in (1, 4) else 2.008,
                1.389,
                2 if i in (1, 4) else 3,
                1,
                OAK,
                0.516 if abs(x) < 2 else 0.198,
            )


def homes(m, s, w, h, q):
    z = s["ground"]
    d = s["door"]
    style = s["style"]
    n = s["number"]
    if style in ("pilaster", "butter"):
        senior(m, s, z, w, h, q)
        return
    if style in ("laburnum", "robere", "block", "lowrise"):
        estate(m, s, w, z, q)
        return
    if style == "buriton":
        buriton(m, w, z, h)
        return
    if style == "simple":
        for j in (0.779, h - 1.705):
            win(m, -1.561, z + j, 1.101, 1.241)
            win(m, 1.151, z + j, 1.711, 1.269, 3)
        return
    if style == "stepped":
        c = WHITE if n == "29B" else OAK
        entrance(m, 0, z, 0.941, INK if n == "29B" else OAK, False)
        rooflet(m, 0, z + 2.404, w, 0.572, 0.288, SLATE)
        trim(m, -0.774, 0.497, z - 0.183, 0.074, 2.607, OAK, 0.089)
        win(m, 0, z + h - 1.87, 1.474, 1.271, 3, 1, c)
        for a, b in pairwise(q):
            if b[0] - a[0] < 1.49 or a[1] < 0.51:
                continue
            span = frame(m, a, b)
            for j in (0.798, h - 1.88):
                win(m, 0, z + j, span - 0.495, 1.259, 2, 1, c)
            m.angles.pop()
        return
    if style == "hip":
        trim(m, 0, 0.108, z - 0.234, w, 1.048, BRICK, 0.166, "brick")
        sash(m, -1.429, z + h - 1.694, 1.943, 0.153, 1.255, 3)
        trim(m, -1.407, 0.384, z + 0.754, 2.162, 1.766, WHITE, 0.445)
        win(m, -1.413, z + 0.794, 1.916, 1.554, 4, 3, WHITE, 0.518)
        win(m, 1.572, z + h - 1.513, 1.137, 1.029, 2, 3)
        entrance(m, 1.546, z, 0.903, WHITE, False)
        for u in (0.446, 2.685):
            trim(m, u, 1.025, z - 0.241, 0.101, 2.627, WHITE, 0.11)
        rooflet(m, 1.544, z + 2.404, 2.599, 1.241, 0.711, BRICK)
        return
    if style == "bay":
        u = d * (w * 0.5 - 0.783)
        x = -d * w * 0.112
        entrance(m, u, z, 0.918, WHITE, False)
        rooflet(m, u, z + 2.423, 1.422, 0.771, 0.278, SLATE)
        projecting(m, x, z, 3.159, 2.551, 0.735, WHITE, apron=PAINT["buff"])
        for delta in (-0.585, 0.585):
            sash(m, x + delta, z + h - 2.269, 0.893, 0.144, 1.643, 1)
        return
    if style == "twin":
        baystack(m, 0, z, 3.205, h, PAINT[s["colour"]], n)
        for a, b in pairwise(q):
            if abs(a[1] - 4) > 0.32 or b[0] - a[0] < 0.83:
                continue
            frame(m, a, b)
            entrance(m, 0, z, 0.844, WHITE, False)
            sash(m, 0, z + h - 1.917, 0.689, 0.142, 1.351, 1)
            m.angles.pop()
        return
    x = -d * 0.847
    u = d * (w * 0.5 - 0.898)
    baystack(m, x, z, 2.948, h, PAINT[s["colour"]], n)
    gable(m, x, 0.787, z + h - 0.081, 3.664, 1.272, WHITE)
    entrance(m, u, z, 0.913, INK if n in ("7", "9") else WHITE)
    sash(m, u, z + h - 2.021, 0.757, 0.145, 1.515, 1)
    if n in ("7", "5", "1", "3"):
        arch(m, u, z + 2.127, 1.122, 0.618, 0.119, WHITE, DARK, 0.161)
    if n in ("9", "11"):
        trim(m, u, 0.313, z + 2.631, 1.759, 0.131, WHITE, 0.338)
    if n == "3":
        for t in (0.821, 1.479):
            trim(m, 2.19, 0.146, z + t, 0.476, 0.521, WHITE, 0.187)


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
    if n in ("23", "22,22a", "24,24a", "C2414", "31", "25-27"):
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
    if style not in ("block", "pilaster", "stepped"):
        trim(m, 0, 0.207, z + h - 0.116, w + 0.014, 0.131, SLATE, 0.224)
        trim(m, -w * 0.469, 0.146, z - 0.287, 0.078, h + 0.224, SLATE, 0.121)
    if n in ("1", "5", "9", "13", "17", "14", "16", "18", "22,22a", "23"):
        u = w * 0.357 if s["door"] >= 0 else -w * 0.357
        stack(m, u, split * 0.482, ridge)
    garden(m, s)
    if style == "buriton":
        garden(m, dict(s, wall=[6.445, 7.112, 2.595]))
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
            if high - z > 8.312:
                win(m, u, z + 3.504, 1.164, 1.218)
        m.angles.pop()
    m.angles.pop()
