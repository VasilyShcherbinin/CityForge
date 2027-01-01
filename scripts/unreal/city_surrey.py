"""Surrey Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden
from city_obelisk import OAK, PAINT, quoins, sash, stack
from city_swift import (
    GREY,
    INK,
    LEAF,
    SLATE,
    WHITE,
    entrance,
    locality,
    rooflet,
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/surrey.json").read_bytes())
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
        if s["number"] in ("13", "5", "9"):
            result.append(
                [
                    *(
                        cen
                        + ax
                        @ np.array([1.771 if s["number"] != "9" else -1.633, -0.884])
                    ),
                    0.179,
                ]
            )
        if "wall" not in s:
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def palm(m, x, d, z):
    # Compact cabbage palm at 13. Blade clusters radiate at staggered heights.
    trim(m, x, d, z - 0.314, 0.133, 2.096, OAK, 0.127)
    for i in range(27):
        u = i * 2.399
        a = np.array([np.cos(u), np.sin(u), 0])
        b = np.array([-np.sin(u), np.cos(u), 0])
        base = np.array([x, -d, z + 1.697])
        shoulder = base + a * 0.437 + np.array([0, 0, 0.202 + 0.172 * (i % 3)])
        end = (
            base
            + a * (0.623 + 0.083 * (i % 4))
            + np.array([0, 0, -0.44 + 0.405 * (i % 4)])
        )
        pts = [base, shoulder - b * 0.071, end, shoulder + b * 0.071]
        c = (58 + i % 5 * 5, 79 + i % 7 * 6, 33 + i % 3 * 7)
        for j in (0, 2):
            face = [pts[j], pts[(j + 1) % 4], pts[(j + 3) % 4]]
            m.poly(face, c, "plain")
            m.poly(face[::-1], c, "plain")


def facing_eight(m, z, h, c):
    from city_manor import shrub

    trim(m, 0, 0.423, z - 0.413, 2.716, 3.117, c, 0.545)
    win(m, 0, z + 0.802, 2.286, 1.564, 4, 1, WHITE, 0.501)
    trim(m, 0, 0.629, z + 2.546, 2.942, 0.158, (111, 109, 104), 0.743)
    trim(m, 0, 0.644, z + 2.704, 2.977, 0.052, GREY, 0.757)
    win(m, 0, z + h - 1.83, 1.902, 1.231, 1, 1, WHITE, 0.152)
    trim(m, 0.389, 0.168, z + h - 1.834, 0.073, 1.239, WHITE, 0.085)
    trim(m, 1.682, 0.128, z + 0.14, 0.028, h - 1.15, INK, 0.043)
    for j in range(12):
        t = 2 * np.pi * j / 12
        u = t + np.pi / 6
        m.poly(
            [
                (1.643, -0.223, z + h - 1.32),
                (1.643 + 0.219 * np.cos(t), -0.302, z + h - 1.32 + 0.175 * np.sin(t)),
                (1.643 + 0.219 * np.cos(u), -0.302, z + h - 1.32 + 0.175 * np.sin(u)),
            ],
            (75, 76, 75),
            "paint",
        )
    trim(m, 1.686, 0.37, z + h - 1.428, 0.059, 0.048, INK, 0.372)
    for j in range(6):
        shrub(m, 0.031 + 0.269 * j, 1.40, z + 0.491, 0.206, 0.41 + 0.127 * (j % 3))


def facing_four(m, z, h, w):
    # Three narrow vertical lights, with a slightly stronger outer casement bead.
    win(m, 0, z + h - 1.937, 1.514, 1.417, 3, 1, WHITE, 0.142)
    trim(m, 0.253, 0.157, z + h - 1.939, 0.078, 1.422, WHITE, 0.054)
    trim(m, 0, 0.157, z + h - 0.479, 1.924, 0.157, WHITE, 0.224)
    for j in range(42):
        width = 0.23 if j % 2 else 0.115
        trim(
            m,
            -w / 2 + width * 0.5,
            0.038,
            z + j * 0.14,
            width,
            0.134,
            (175, 154, 117),
            0.075,
            "brick",
        )
    # Distinct brick corner piers and narrow side lights above the parked car.
    verts = [(-1.273, 0.042), (-0.831, -0.572), (0.831, -0.572), (1.273, 0.042)]
    trim(m, 0, 0.366, z - 0.432, 1.923, 2.912, PAINT["red"], 0.414, "brick")
    for j, (a, b) in enumerate(pairwise(verts)):
        d = frame(m, a, b)
        trim(m, 0, 0.041, z - 0.481, d + 0.031, 2.901, PAINT["red"], 0.383, "brick")
        win(
            m,
            0,
            z + 0.674,
            d - 0.324 if j == 1 else d - 0.279,
            1.551,
            2 if j == 1 else 1,
            1 if j == 1 else 2,
            WHITE,
            0.086,
        )
        trim(m, 0, 0.109, z + 2.353, d + 0.089, 0.241, WHITE, 0.247)
        trim(m, 0, 0.151, z + 2.568, d + 0.146, 0.086, WHITE, 0.205)
        m.angles.pop()
    A, B, C, D = [
        (x, y, z + 2.649)
        for x, y in [(-1.409, 0.033), (-0.907, -0.729), (0.907, -0.729), (1.409, 0.033)]
    ]
    E, F = (-0.582, 0.033, z + 3.082), (0.582, 0.033, z + 3.082)
    for face in [(B, C, F, E), (C, D, F), (A, B, E)]:
        m.poly(face, (115, 73, 57), "tile")
    for x, y in ((B, E), (C, F), (A, B), (C, D), (B, C)):
        t = np.array(x)
        u = np.array(y)
        n = np.array([u[1] - t[1], t[0] - u[0], 0])
        n *= 0.042 / np.linalg.norm(n)
        q = (0, 0, 0.057)
        m.poly([t - n, t + q, u + q, u - n], WHITE, "paint")
        m.poly([t + q, t + n, u + n, u + q], WHITE, "paint")
        m.poly([t - n, t + n, t + q], WHITE, "paint")
        m.poly([u - n, u + q, u + n], WHITE, "paint")


def front(m, s, w, h, q):
    z = s["ground"]
    n = s["number"]
    d = s["door"]
    c = (151, 158, 127) if n == "8" else PAINT[s["colour"]]
    square = s["style"] == "square"
    dark = INK if n in ("6", "3", "1") else SLATE
    trim(
        m,
        0,
        0.122,
        z + h - 0.128,
        w + 0.077,
        0.148,
        (37, 87, 57) if n == "13" else dark,
        0.224,
    )
    trim(m, -d * w * 0.47, 0.154, z - 0.22, 0.079, h + 0.231, SLATE, 0.101)
    if n == "8":
        facing_eight(m, z, h, c)
    elif n == "4":
        facing_four(m, z, h, w)
    elif square:
        trim(
            m,
            0,
            0.312,
            z - 0.351,
            2.895,
            2.948,
            c,
            0.705,
            "brick",
        )
        win(m, 0, z + 0.736, 2.542, 1.514, 3, 2, WHITE, 0.759)
        rooflet(m, 0, z + 2.426, 3.187, 0.792, 0.472, SLATE)
        sash(m, 0, z + h - 1.852, 1.652, 0.167, 1.364, 2)
    else:
        brick = n in ("9", "13", "6", "4", "2")
        span = 2.628 if n != "1" else 2.43
        pts = [
            (-span / 2, 0.011),
            (-span * 0.284, -0.717),
            (span * 0.284, -0.717),
            (span / 2, 0.011),
        ]
        for j, (a, b) in enumerate(pairwise(pts)):
            side = frame(m, a, b)
            trim(
                m,
                0,
                0.016,
                z - 0.415,
                side + 0.031,
                2.889,
                c,
                0.093,
                "brick" if brick else "paint",
            )
            win(
                m,
                0,
                z + 0.628,
                side - (0.342 if brick else 0.176),
                1.542,
                2 if j == 1 and n not in ("1", "13", "9") else 1,
                2,
                WHITE,
                0.131,
            )
            for v in (0.562, 2.33):
                trim(m, 0, 0.152, z + v, side + 0.048, 0.122, WHITE, 0.219)
            m.angles.pop()
            m.poly(
                [(*a, z + 2.458), (*b, z + 2.458), (0, 0.129, z + 2.951)],
                (126, 65, 48) if n in ("17", "19", "7", "13") else dark,
                "tile",
            )
        sash(m, 0, z + h - 1.928, 1.136, 0.163, 1.486, 1)
    if n in ("9", "11", "15"):
        quoins(m, d * w * 0.446, z, h)
    if n in ("1", "3"):
        trim(m, 0, 0.11, z - 0.411, w, 0.611, INK, 0.144)
    for a, b in pairwise(q):
        if a[0] * d < w * 0.454 or abs(b[1] - a[1]) < 5.102 or min(a[1], b[1]) > 0.357:
            continue
        length = frame(m, a, b)
        entrance(m, d * (2.517 - length * 0.5), z, 0.926, WHITE, False)
        m.angles.pop()
    if n == "13":
        palm(m, 1.771, 0.884, z)
    if n == "5":
        trim(m, 1.771, 0.884, z - 0.148, 0.327, 0.436, (148, 85, 51), 0.291)
        trim(m, 1.771, 0.884, z + 0.274, 0.36, 0.192, LEAF, 0.338, "plain")
    if n == "9":
        trim(m, -1.633, 0.884, z - 0.397, 0.076, 3.164, GREY, 0.078)
        trim(m, -1.633, 0.929, z + 2.261, 0.412, 0.484, (41, 74, 153), 0.073)
        sign(m, "P", -1.633, 0.973, z + 2.498, 0.249, 0.317)
    garden(m, {**s, "ground": z + 0.314} if n == "8" else s)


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
    c = (151, 158, 127) if n == "8" else PAINT[s["colour"]]
    role = "brick" if s["colour"] in ("red", "orange", "buff") else "paint"
    frame(m, s["a"], s["b"])
    if split >= t - 0.02:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)
    if n == "1":
        zone(
            m,
            p,
            (x - 0.027, y - 0.006, -2.064, split),
            z - 0.983,
            s["rear"] - 0.21,
            s["rear"],
            c,
            role,
            1,
        )
        bounds = (-2.064, y - 0.006, r + 0.017, split)
    zone(m, p, bounds, z - 0.983, eave, ridge, c, role, 1)
    if split < t:
        zone(
            m,
            p,
            (x - 0.027, split, r + 0.017, t + 0.023),
            z - 0.874,
            s["rear"] - 0.226,
            s["rear"],
            c,
            role,
            1,
        )
    front(m, s, w, h, q)
    if n in ("1", "7", "11", "15", "6", "4"):
        stack(m, -s["door"] * w * 0.407, 4.456, ridge)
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
