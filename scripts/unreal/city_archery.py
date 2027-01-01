"""Archery Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden
from city_manor import shrub
from city_obelisk import OAK, PAINT, gable, hipped, stack
from city_swift import (
    BRICK,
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
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/archery.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def planting(s):
    n = s["number"]
    z = s["sill"]
    if n == "17":
        yield 2.316, 2.527, z + 0.434, 0.711, 1.377
    if n == "15":
        yield -1.614, 2.265, z, 0.761, 1.728
    if n in ("7", "5", "3") and "wall" in s:
        x, width, d = s["wall"]
        for j in range(4):
            yield (
                x + width * (j - 1.52) * 0.239,
                d - 0.836,
                z - 0.186,
                0.586,
                (2.427 if n == "7" else 1.484) - j * 0.112,
            )
    if n == "1":
        yield -2.711, 2.898, z - 0.242, 0.441, 1.103


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _w, cen, ax = locality(s)
        for x, d, z, r, h in planting(s):
            result.append([*(cen + ax @ np.array([x, -d])), r])
        if "wall" not in s:
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def garage(m, x, z, w, h, c):
    trim(m, x, 0.167, z - 0.393, w + 0.146, h + 0.477, INK, 0.207)
    trim(m, x, 0.211, z - 0.227, w, h + 0.237, c, 0.132)
    trim(m, x, 0.234, z - 0.166, 0.032, h + 0.147, DARK, 0.044)
    for side in (-1, 1):
        trim(m, x + side * w * 0.058, 0.255, z + 0.84, 0.067, 0.072, SILL, 0.058)
        win(m, x + side * w * 0.237, z + h - 0.771, 0.401, 0.493, 1, 1, SILL, 0.292)


def bowed(m, x, z, w, h, c, tile=False):
    # Pale top lights align vertically. Tile hanging is limited to the spandrel.
    points = [
        (x - w * 0.5, 0.04),
        (x - w * 0.361, -0.662),
        (x + w * 0.361, -0.662),
        (x + w * 0.5, 0.04),
    ]
    for i, (a, b) in enumerate(pairwise(points)):
        length = frame(m, a, b)
        trim(m, 0, 0.047, z - 0.512, length + 0.044, h + 0.527, c, 0.121)
        if tile:
            trim(
                m,
                0,
                0.093,
                z + 2.297,
                length + 0.018,
                h - 4.478,
                (139, 70, 49),
                0.075,
                "tile",
            )
            for j in range(6):
                trim(
                    m,
                    0,
                    0.118,
                    z + 2.323 + j * (h - 4.578) / 6,
                    length,
                    0.031,
                    (98, 56, 47),
                    0.041,
                )
        for level in (z + 0.771, z + h - 1.938):
            win(m, 0, level, length - 0.146, 1.421, 3 if i == 1 else 1, 1, WHITE, 0.192)
            panel(m, 0, 0.218, level + 1.116, length - 0.141, 0.061, WHITE)
        m.angles.pop()
    m.poly([(*a, z + h) for a in points], DARK, "plain")


def detached(m, p, s):
    z = s["sill"]
    g = s["ground"]
    peak = s["ridge"]
    # Centre the transverse ridge on the upper EA readings. Continue the
    # east pitch across the lower garage in the same plane.
    zone(
        m,
        p,
        (-7.251, -0.044, 4.617, 10.432),
        g - 0.973,
        g + 2.953,
        peak,
        WHITE,
        "paint",
        0,
    )
    trim(m, 0, 0.038, g - 0.433, 9.139, 3.125, BRICK, 0.077, "brick")
    trim(m, 0.995, 0.287, g - 0.48, 0.585, 8.928, BRICK, 0.377, "brick")
    trim(m, 0.995, 0.334, peak - 0.082, 0.686, 0.146, BRICK, 0.453, "brick")
    for a, b in [
        ((-4.527, g + 5.472), (-1.317, peak)),
        ((-1.317, peak), (4.559, g + 2.977)),
    ]:
        m.poly(
            [
                (a[0], -0.184, a[1]),
                (b[0], -0.184, b[1]),
                (b[0], -0.184, b[1] - 0.173),
                (a[0], -0.184, a[1] - 0.173),
            ],
            SLATE,
            "paint",
        )
        m.poly(
            [
                (a[0], -0.195, a[1] + 0.049),
                (b[0], -0.195, b[1] + 0.049),
                (b[0], -0.195, b[1] - 0.019),
                (a[0], -0.195, a[1] - 0.019),
            ],
            SILL,
            "paint",
        )
    garage(m, 3.06, z, 2.526, 1.928, (86, 66, 61))
    entrance(m, -2.847, z, 0.966, OAK, False)
    arch(m, -2.847, z + 2.051, 1.391, 0.516, 0.241, BRICK, DARK)
    bowed(m, -0.917, z, 2.715, 5.026, WHITE)
    gable(m, -0.917, 0.898, z + 4.971, 3.159, 1.196, (188, 189, 181))
    # Retain the small circular porch window instead of a rectangular light.
    for r, d, c in ((0.317, 0.197, WHITE), (0.244, 0.211, DARK)):
        m.poly(
            [
                (-4.039 + r * np.cos(t), -d, z + 1.331 + r * np.sin(t))
                for t in np.arange(18) * np.pi / 9
            ],
            c,
            "paint",
        )
    for x, width in ((-4.19, 0.621), (2.629, 3.891)):
        trim(m, x, 0.187, z + 2.618, width, 0.087, SILL, 0.201)


def approach(m, s, u):
    z = s["sill"]
    # Successive treads run uphill from the threshold. No excavation into the LiDAR grid.
    for j, datum in enumerate(s["stairs"]):
        landing = max(z + 0.019, datum + 0.111)
        trim(
            m,
            u,
            0.791 + j * 0.313,
            landing - 0.615,
            1.267,
            0.615,
            (155, 143, 121),
            0.34,
        )
        for v in (-0.669, 0.669):
            trim(m, u + v, 0.818 + j * 0.313, landing - 0.623, 0.106, 0.761, OAK, 0.343)
    trim(m, -4.169, -2.875, z - 0.239, 0.746, 1.388, (95, 105, 109), 0.688)
    trim(m, -4.169, -2.845, z + 1.122, 0.801, 0.084, DARK, 0.747)


def pair(m, s, p, w, c, role):
    x, y, r, t = p.bounds
    n = s["number"]
    d = s["door"]
    z = s["sill"]
    g = s["ground"]
    left = x - 0.041
    right = r + 0.041
    if n in ("17", "15"):
        cut = -3.304 if n == "17" else 3.423
        low = (
            (left, y - 0.033, cut, t + 0.026)
            if n == "17"
            else (cut, y - 0.033, right, t + 0.026)
        )
        zone(m, p, low, g - 0.879, g + 2.485, g + 3.331, BRICK, "brick", 0)
        if n == "17":
            left = cut
            frame(m, (-5.512, 3.811), (-3.281, 3.811))
            win(m, 0, z + 1.196, 0.911, 0.915)
            m.angles.pop()
        else:
            right = cut
            frame(m, (3.208, 1.396), (5.609, 1.396))
            win(m, 0, z + 0.951, 1.334, 1.046)
            m.angles.pop()
    e = s["eave"]
    ridge = s["ridge"]
    if n in ("9", "7"):
        zone(m, p, (left, y - 0.026, right, t + 0.018), g - 0.711, e, ridge, c, role, 1)
        u = -1.667 * d
        slope = 2 * (ridge - e) / (t + 0.044)
        m.poly(
            [
                (u + i, v, e + 0.135 + v * slope)
                for i, v in [
                    (-0.553, 2.854),
                    (0.553, 2.854),
                    (0.553, 4.122),
                    (-0.553, 4.122),
                ]
            ],
            INK,
            "glass",
        )
    else:
        footprint = p.intersection(
            sh.box(left - 0.001, y - 0.047, right + 0.001, t + 0.039)
        )
        overall = (
            left if d < 0 else left - 6.27,
            y - 0.041,
            right if d > 0 else right + 6.27,
            t + 0.031,
        )
        hipped(m, footprint, overall, g - 0.952, e, ridge, c, role)
    u = d * (w * 0.5 - 1.223)
    center = -d * 1.189
    bowed(
        m,
        center,
        z,
        3.158,
        e - z + 0.058,
        WHITE if n != "5" else c,
        n in ("7", "9", "15"),
    )
    gable(
        m,
        center,
        0.927,
        e - 0.062,
        3.683,
        1.316,
        BRICK if n in ("7", "9", "15") else c if role != "brick" else WHITE,
    )
    win(m, u, e - 1.931, 1.239, 1.328, 2, 1)
    panel(m, u, 0.149, e - 0.944, 1.208, 0.053, WHITE)
    entrance(m, u, z, 0.991, WHITE if n in ("9", "17", "3") else DARK, False)
    if n == "17":
        approach(m, s, u)
    if n in ("9", "7"):
        for sign in (-1, 1):
            win(m, u + sign * 0.811, z + 0.788, 0.368, 1.311, 1, 1)
        rooflet(m, u, z + 2.284, 2.313, 0.974, 0.587, BRICK)
    else:
        arch(m, u, z + 2.106, 1.346, 0.503, 0.175, (128, 73, 46), GREY, 0.148)
    if n in ("5", "3"):
        for j in range(14):
            trim(
                m,
                d * (w * 0.5 - 0.146),
                0.092,
                z + 0.164 + j * 0.381,
                0.248 if j % 2 else 0.41,
                0.192,
                (151, 98, 69),
                0.117,
            )
    if n in ("17", "11", "9", "5"):
        stack(m, -d * 2.346, t * 0.506, ridge)


def build(m, key):
    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    n = s["number"]
    style = s["style"]
    z = s["ground"]
    c = {**PAINT, "cream": (212, 183, 151), "sage": (173, 180, 158), "brown": OAK}[
        s["colour"]
    ]
    role = "brick" if s["colour"] == "red" else "paint"
    frame(m, s["a"], s["b"])
    if style == "garage":
        if n == "C0128":
            # The hip ridge runs down the plot, not across the drive.
            p1 = sh.Polygon([(b, -a) for a, b in q])
            m.angles.append((np.pi / 2, 0, 0))
            hipped(
                m,
                p1,
                p1.bounds,
                z - 0.586,
                s["eave"],
                s["ridge"],
                c,
                role,
                hip_run=1.57,
            )
            m.angles.pop()
            trim(m, 0, 0.101, s["eave"] - 0.108, w + 0.06, 0.097, WHITE, 0.138)
        else:
            zone(
                m,
                p,
                (x - 0.026, y - 0.037, r + 0.033, t + 0.024),
                z - 0.586,
                s["eave"],
                s["ridge"],
                c,
                role,
                0,
            )
        garage(
            m,
            (x + r) * 0.5,
            s["sill"],
            r - x - 0.39,
            1.926,
            (82, 84, 84) if n != "C0032" else (181, 186, 196),
        )
    elif n == "1":
        detached(m, p, s)
    else:
        pair(m, s, p, w, c, role)
    if style != "garage":
        for a, b in pairwise(q):
            if b[0] - a[0] > -3.513 or min(a[1], b[1]) < t - 0.855:
                continue
            span = frame(m, a, b)
            for u in (-0.227 * span, 0.221 * span):
                win(m, u, z + 0.783, 1.366, 1.246)
                win(m, u, z + 3.643, 1.271, 1.273)
            m.angles.pop()
        garden(m, s)
        for args in planting(s):
            shrub(m, *args)
    m.angles.pop()
