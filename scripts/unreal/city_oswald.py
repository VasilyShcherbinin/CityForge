"""Oswald Road, Centenary Quay. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import OAK, PAINT
from city_swift import (
    BRICK,
    GREY,
    INK,
    SILL,
    WHITE,
    locality,
)
from port_canal import trim
from precinct_north import frame
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/oswald.json").read_bytes())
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
        for depth in np.arange(
            d - (1.09 if s["boundary"] == "screen" else 0.585), d + 0.074, 0.23
        ):
            for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
                result.append([*(cen + ax @ np.array([u, -depth])), 0.212])
    return result


METAL = (57, 65, 68)
GLAZING = (125, 154, 168)
LIMESTONE = (194, 191, 174)


def court(m, s):
    if "wall" not in s:
        return
    x, w, d = s["wall"]
    z = s["ground"]
    n = s["number"]
    if n == "6":
        # The low planted edge is open to the drive.
        for u, dep, r, h in [
            (-0.51, 0.374, 0.439, 1.396),
            (0.42, 0.428, 0.398, 1.024),
            (0.073, 0.127, 0.387, 1.288),
            (-0.195, 0.592, 0.514, 1.54),
        ]:
            shrub(m, x + u, d - dep, z - 0.305, r, h)
        return
    if s["boundary"] == "screen":
        # Brick bin store with grey board doors and four rows of through holes.
        trim(m, x, d - 0.496, z - 0.421, w + 0.017, 1.982, METAL, 1.017)
        trim(m, x, d - 0.489, z + 1.552, w + 0.097, 0.094, GREY, 1.139)
        for j in range(5):
            trim(
                m,
                x,
                d + 0.097,
                z - 0.572 if not j else z + j * 0.278 + 0.109,
                w,
                0.949 if not j else 0.191,
                BRICK,
                0.145,
                "brick",
            )
        for j in range(5):
            trim(
                m,
                x + w * (j - 2) * 0.209,
                d + 0.094,
                z + 0.302,
                w * 0.145,
                1.193,
                BRICK,
                0.156,
                "brick",
            )
        for j in range(8):
            trim(
                m,
                x + s["door"] * w * 0.501,
                d - 0.511,
                z + 0.183 * j,
                0.062,
                0.153,
                (91, 96, 94),
                0.927,
            )
    else:
        for j in range(3):
            shrub(
                m,
                x + w * (j - 1) * 0.306,
                d - 0.599,
                z - 0.352,
                0.446,
                1.011 if n == "18" else 1.448,
            )
        for u in np.linspace(x - w * 0.5, x + w * 0.5, round(w / 0.128) + 1):
            trim(m, u, d, z - 0.263, 0.033, 1.175, METAL, 0.032)
        for level in (0.067, 0.809):
            trim(m, x, d, z + level, w, 0.052, METAL, 0.057)
    if n == "14":
        trim(m, x, d - 0.187, z - 0.231, 0.059, 2.592, GREY, 0.07)
        trim(m, x, d - 0.147, z + 1.687, 0.691, 0.631, (158, 27, 72), 0.064)
        trim(m, x, d - 0.117, z + 2.083, 0.673, 0.166, WHITE, 0.037)
        for j in range(3):
            trim(m, x, d - 0.095, z + 1.951 - j * 0.061, 0.441, 0.021, WHITE, 0.044)


def balcony(m, x, z, w, kind):
    dep = 0.211 if kind == "juliet" else 1.086
    trim(m, x, dep * 0.51, z - 0.236, w + 0.134, 0.238, METAL, dep + 0.073)
    for i in (-1, 1):
        u = x + i * w * 0.497
        trim(m, u, dep * 0.5, z + 0.962, 0.043, 0.059, METAL, dep + 0.061)
        for v in np.linspace(0.121, dep, 7 if dep > 0.4 else 2):
            trim(m, u, v, z, 0.029, 1.021, METAL, 0.029)
    trim(m, x, dep, z + 0.957, w, 0.052, METAL, 0.052)
    if kind in ("juliet", "glass"):
        trim(m, x, dep, z + 0.073, w - 0.045, 0.817, GLAZING, 0.022, "glass")
    else:
        for u in np.linspace(x - w * 0.5, x + w * 0.5, int(w / 0.126) + 1):
            trim(m, u, dep, z, 0.026, 1.015, METAL, 0.032)


def offset(m, x, z, w, hand):
    # Solid fascia turns once at the centre, with a glazed outer corner.
    dep = 1.051
    trim(m, x, dep * 0.51, z - 0.282, w, 0.264, (135, 143, 145), dep + 0.067)
    v = x + hand * w * 0.21
    trim(m, v, dep, z + 0.066, w * 0.566, 0.871, (129, 154, 164), 0.027, "glass")
    trim(m, v, dep, z + 0.942, w * 0.581, 0.042, METAL, 0.048)
    for side in [-1, 1]:
        u = v + side * w * 0.28
        trim(m, u, dep, z - 0.032, 0.036, 1.014, METAL, 0.036)
    u = x + hand * w * 0.488
    trim(
        m, u, dep * 0.52, z + 0.067, 0.026, 0.876, (144, 167, 176), dep - 0.057, "glass"
    )
    trim(m, u, dep * 0.52, z + 0.946, 0.046, 0.048, METAL, dep + 0.031)
    # The other side has a set-back rail before the glazed section.
    trim(
        m, x - hand * w * 0.283, dep - 0.244, z + 0.958, w * 0.422, 0.037, METAL, 0.045
    )
    for u in [-0.483, -0.073]:
        trim(m, x + u * hand * w, dep - 0.244, z - 0.029, 0.039, 1.017, METAL, 0.04)
    trim(m, x - 0.073 * hand * w, dep - 0.126, z + 0.955, 0.04, 0.052, METAL, 0.256)


def oswald_bay(m, n, w, z):
    # Nos. 11 and 13 share a recessed entrance pair opposite no. 14.
    glass = (94, 117, 126)
    for j, level in enumerate([z + 3.091, z + 5.976]):
        hand = {10: (1, -1), 11: (1, -1), 13: (-1, 1)}[n][j]
        broad = hand * w * 0.18
        narrow = -hand * w * 0.203
        panel = (n == 10 and not j) or (n == 11 and j)
        if panel:
            trim(m, 0, 0.118, level - 0.033, 1.684, 2.138, (211, 205, 189), 0.139)
        win(m, broad, level, 1.063, 2.063, 1, 2, METAL, 0.221, glass)
        win(m, narrow, level, 0.526, 2.063, 1, 2, METAL, 0.223, glass)
        if j:
            if n == 11:
                balcony(m, broad, level, 1.863, "steel")
            else:
                balcony(m, broad, level, 1.487, "juliet")
        elif n == 10:
            offset(m, 0.146, level, 2.683, hand)
        else:
            balcony(m, broad, level, 1.649, "glass")
    trim(m, -w * 0.487, 0.131, z - 0.186, 0.074, 8.72, METAL, 0.076)


def upper(m, s, w, h):
    z = s["ground"]
    n = int(s["number"])
    if n in (10, 11, 13):
        oswald_bay(m, n, w, z)
        return
    # Handedness alternates independently between the two floors.
    rightwide = n in (2, 7, 8, 9, 11, 12, 13, 16, 18)
    for j, level in enumerate((3.091, 5.976)):
        wide = rightwide if j else n in (2, 3, 4, 7, 9, 10, 13, 14, 16)
        side = 1 if wide else -1
        one = side * w * 0.187
        two = -side * w * 0.232
        panelled = n in (
            (1, 5, 7, 8, 11, 12, 15, 16, 6) if j else (2, 3, 6, 9, 10, 13, 18)
        )
        if panelled:
            trim(m, 0, 0.113, z + level, 1.431, 2.183, LIMESTONE, 0.107)
        win(m, one, z + level, 1.273, 2.036, 1, 2, METAL, 0.195)
        win(
            m,
            two,
            z + level,
            0.704 if not panelled else 0.646,
            2.036,
            1,
            2,
            METAL,
            0.195,
        )
        if j:
            if n in (5, 11, 12, 16):
                balcony(m, one, z + level, 1.707, "steel")
            elif n in (3, 4, 9, 10, 13, 14, 18):
                balcony(m, one, z + level, 1.306, "juliet")
        else:
            if n in (2, 3, 6, 7, 8, 9, 11, 14, 18):
                balcony(
                    m,
                    -w * 0.174 if n == 18 else 0,
                    z + level,
                    w * (0.37 if n == 18 else 0.637),
                    "steel",
                )
            elif n in (4, 5, 10, 12, 13, 16):
                balcony(m, one, z + level, 1.671, "glass")

    trim(m, -w * 0.487, 0.131, z - 0.186, 0.074, h + 0.182, METAL, 0.076)


def build(m, key):
    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    z = s["ground"]
    eave = s["eave"]
    ridge = s["ridge"]
    h = eave - z
    u = s["door"]
    c = PAINT[s["colour"]]
    frame(m, s["a"], s["b"])
    zone(
        m,
        p,
        (x - 0.013, y - 0.017, r + 0.023, t + 0.025),
        z - 0.781,
        eave,
        ridge,
        c,
        "brick",
        0,
    )
    for sign1 in (-1, 1):
        pts = [
            (sign1 * w * 0.51, -0.229, z + h - 0.068),
            (0, -0.229, ridge - 0.053),
            (0, -0.229, ridge + 0.078),
            (sign1 * w * 0.51, -0.229, z + h + 0.098),
        ]
        m.poly(pts if sign1 < 0 else pts[::-1], METAL, "paint")
        for i, j in ((2, 3), (0, 1)):
            a, b = pts[i], pts[j]
            skin = [a, b, (b[0], 0.132, b[2]), (a[0], 0.132, a[2])]
            m.poly(skin if sign1 < 0 else skin[::-1], METAL, "paint")
    if s["style"] == "garage":
        g = -u * 0.915
        trim(
            m,
            g,
            0.192,
            z - 0.478,
            2.748,
            3.022,
            (145, 92, 65) if s["number"] in ("11", "13") else OAK,
            0.372,
        )
        for j in range(14):
            trim(
                m,
                g + (j - 6.5) * 0.189,
                0.396,
                z + 0.013,
                0.018,
                2.467,
                (65, 42, 34),
                0.034,
            )
        trim(m, g, 0.416, z + 2.504, 2.938, 0.259, METAL, 0.326)
        door = u * 1.583
    else:
        door = u * w * 0.216
        trim(m, 0, 0.097, z - 0.339, 1.414, 3.095, LIMESTONE, 0.15)
        win(m, -u * w * 0.211, z + 0.693, 0.686, 1.483, 1, 1, METAL, 0.218)
        court(m, s)
    trim(m, door, 0.186, z - 0.236, 1.151, 2.623, INK, 0.173)
    trim(m, door, 0.289, z + 1.117, 0.376, 0.041, SILL, 0.051)
    trim(m, door + 0.415, 0.301, z + 0.903, 0.044, 0.141, SILL, 0.054)
    upper(m, s, w, h)
    for a, b in pairwise(q):
        if b[0] - a[0] > -3.1:
            continue
        length = frame(m, a, b)
        for v in (0.739, 3.032, 5.955):
            for i in (-1, 1):
                win(
                    m,
                    i * length * 0.222,
                    z + v,
                    1.201,
                    1.472 if v < 1 else 2.027,
                    1,
                    2,
                    METAL,
                    0.164,
                )
        m.angles.pop()
    m.angles.pop()
