"""The Colonnade, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_obelisk import stack
from city_swift import (
    CREAM,
    DARK,
    GREY,
    INK,
    SLATE,
    WHITE,
    locality,
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/colonnade.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


IVORY = (202, 193, 175)
CLAY = (123, 73, 55)
LIMESTONE = (167, 151, 128)
GLASS = (43, 54, 65)
ZINC = (115, 116, 121)
AMBER = (191, 139, 74)


def blockers():
    s = next(k["design"] for k in STUDY.values() if k["design"]["style"] == "cafe")
    _, cen, ax = locality(s)
    return [
        [*(cen + ax @ np.array([x, -d])), r]
        for x, d, r in [
            (0.395, 1.923, 0.418),
            (0.314, 1.568, 0.111),
            (1.073, 1.568, 0.111),
            (1.832, 1.568, 0.111),
            (2.591, 1.568, 0.111),
        ]
    ]


GREEN = (34, 77, 61)
RED = (145, 47, 55)
NAVY = (43, 61, 85)
CLOUD = (183, 179, 171)


def dormer(m, w, s):
    # A shared ridge and eaves line run over all five shop boundaries.
    style = s["style"]
    roof = (116, 68, 54) if style == "salon" else SLATE
    m.box(0, 2.328, 19.591, 3.359, 2.806, 1.723, roof, "tile")
    m.box(0, 2.293, 21.304, 3.646, 3.074, 0.133, GREY, "paint")
    frame(m, (-1.644, 0.915), (1.644, 0.915))
    win(m, 0, 19.871, 3.084, 1.296, 5, 2, WHITE, 0.116, (78, 88, 96))
    m.angles.pop()
    if style in ("salon", "post", "news"):
        stack(m, -w * 0.449 if style == "news" else 0.445 * w, 5.472, 22.924)
    if style == "salon":
        # Red tiled slope at the end of the grey run.
        for side in (-1, 1):
            m.poly(
                [
                    (x, y, z)
                    for x, y, z in (
                        (side * w * 0.482, 5.183, 22.716),
                        (-side * w * 0.482, 5.183, 22.716),
                        (-side * w * 0.482, 5.183 - side * 5.174, 18.458),
                        (side * w * 0.482, 5.183 - side * 5.174, 18.458),
                    )
                ],
                roof,
                "tile",
            )


def oriel(m, w):
    trim(m, 0, 0.786, 15.728, 4.798, 0.132, DARK, 0.821)
    trim(m, 0, 0.752, 15.823, 4.782, 0.196, CREAM, 0.799)
    for i, (a, b) in enumerate(
        pairwise([(-2.515, 0), (-1.738, -0.639), (1.738, -0.639), (2.515, 0)])
    ):
        t = frame(m, a, b)
        trim(m, 0, 0.093, 15.827, t + 0.105, 2.334, WHITE, 0.224)
        win(
            m,
            0,
            16.029,
            t - 0.137,
            1.837,
            4 if i == 1 else 1,
            1,
            WHITE,
            0.197,
            (82, 96, 103),
        )
        trim(m, 0, 0.217, 17.352, t - 0.113, 0.064, WHITE, 0.069)
        trim(m, 0, 0.238, 18.011, t + 0.182, 0.183, IVORY, 0.357)
        trim(m, 0, 0.297, 18.171, t + 0.261, 0.144, SLATE, 0.451)
        m.angles.pop()
    trim(m, 0, 0.867, 18.167, 4.483, 0.116, SLATE, 0.918)
    trim(m, 0, 0.263, 18.311, w, 0.134, GREY, 0.308)
    for x in (-w * 0.449, w * 0.449):
        trim(m, x, 0.176, 15.541, 0.074, 2.817, IVORY, 0.232)


def body(m, p, w, s):
    style = s["style"]
    x, _, r, t = p.bounds
    if s["ridge"] > 20:
        zone(
            m,
            p,
            (x - 0.115, -0.051, r + 0.117, 10.417),
            10.824,
            18.427,
            22.665,
            CLAY if style == "cafe" else IVORY,
            "brick" if style == "cafe" else "paint",
            1,
        )
        if style == "post":
            zone(
                m,
                p,
                (x - 0.151, 15.127, r + 0.112, t + 0.115),
                10.729,
                13.56,
                13.603,
                GREY,
                "paint",
                1,
            )
        zone(
            m,
            p,
            (x - 0.124, 10.417, r + 0.125, 15.127 if style == "post" else t + 0.132),
            10.877,
            s["back"] - 0.08,
            s["back"] + 0.064,
            CLAY,
            "brick",
            1,
        )
        if style == "salon":
            m.box(0.124, 18.92, 16.0, 6.078, 2.316, 2.363, GREY, "paint")
        trim(
            m,
            0,
            0.032,
            15.375,
            w - 0.029,
            3.009,
            WHITE if style == "cafe" else CREAM,
            0.196,
        )
        dormer(m, w, s)
        oriel(m, w)
        return
    dark = style in ("smoke", "mac")
    wall = (99, 68, 54) if dark else IVORY
    zone(
        m,
        p,
        (x - 0.12, -0.143, r + 0.123, 9.321 if dark else t + 0.1),
        10.844,
        18.596,
        18.681,
        wall,
        "brick" if dark else "paint",
        1,
    )
    if dark:
        zone(
            m,
            p,
            (x - 0.111, 9.321, r + 0.112, t + 0.115),
            10.767,
            15.751,
            15.926,
            CLAY,
            "brick",
            1,
        )
    trim(m, 0, 0.184, 18.613, w - 0.011, 0.153, DARK, 0.293)
    count = {"mac": 1, "smoke": 2, "flower": 2, "corner": 3}[style]
    for i in range(count):
        x = w * (i + 0.5) / count - w / 2
        win(
            m,
            x,
            15.886,
            1.082 if dark else 1.578,
            1.593,
            1 if dark else 2,
            1,
            WHITE,
            0.157,
        )
        trim(m, x, 0.182, 17.153, 1.083 if dark else 1.583, 0.051, WHITE, 0.075)
    if style == "flower":
        trim(m, 0, 0.089, 18.42, w - 0.049, 0.521, IVORY, 0.331)
        trim(m, 0, 0.227, 18.905, w + 0.049, 0.124, GREY, 0.452)
    if style == "corner":
        q = list(p.exterior.coords)
        for a, b in pairwise(q[1:8]):
            span = frame(m, a, b)
            trim(
                m, 0, 0.156, 11.637, span + 0.061, 6.994, (113, 82, 58), 0.253, "brick"
            )
            trim(m, 0, 0.294, 18.428, span + 0.132, 0.255, GREY, 0.444)
            trim(m, 0, 0.334, 15.393, span + 0.084, 0.234, (171, 133, 78), 0.391)
            trim(m, -0.43 * span, 0.214, 11.858, 0.494, 6.641, (171, 133, 78), 0.302)
            win(m, 0, 15.928, 1.13, 1.856, 1, 2, WHITE, 0.257)
            win(
                m,
                0,
                12.734,
                min(span * 0.609, 3.293),
                2.131,
                max(1, int(span / 1.737)),
                1,
                DARK,
                0.279,
            )
            m.angles.pop()


def shop(m, w, s):
    z = s["sill"]
    style = s["style"]
    fascia = {
        "corner": (67, 53, 106),
        "mac": (112, 124, 133),
        "salon": NAVY,
        "news": (128, 114, 116),
        "post": GREEN,
        "office": WHITE,
        "smoke": CLOUD,
        "flower": WHITE,
        "cafe": NAVY,
    }[style]
    trim(m, 0, 0.189, z - 0.506, w - 0.032, 15.63 - z + 0.506, CLOUD, 0.262)
    trim(m, 0, 0.345, 14.861, w - 0.041, 0.863, fascia, 0.454)
    trim(m, 0, 0.398, 15.644, w - 0.017, 0.13, IVORY, 0.482)
    for x in (-w * 0.467, w * 0.467):
        trim(m, x, 0.361, z - 0.461, 0.263, 16.184 - z, IVORY, 0.423)
        trim(m, x, 0.425, 15.393, 0.407, 0.218, WHITE, 0.21)
        trim(m, x, 0.436, z - 0.161, 0.375, 0.481, DARK, 0.309)
    if style in ("news", "post"):
        c = GREEN if style == "post" else (166, 163, 163)
        trim(m, 0, 0.236, z - 0.256, w - 0.777, 15.108 - z, INK, 0.278)
        for j in range(28):
            trim(
                m,
                0,
                0.287,
                z + (14.811 - z) * j / 28,
                w - 0.886,
                (14.811 - z) / 28 - 0.013,
                c,
                0.137,
            )
        if style == "post":
            sign(m, "POST OFFICE", 0, 0.377, 15.299, w * 0.712, 0.39, WHITE)
        else:
            # Parts of the fascia read as pale projecting letters. Keep just
            # their relief until there is a legible view for this shutter.
            for j in range(14):
                trim(
                    m,
                    (j - 6.5) * 0.191,
                    0.419,
                    15.112,
                    0.148,
                    0.319 + (0.107 if j % 4 == 1 else 0),
                    CLOUD,
                    0.116,
                )
        if style == "post":
            trim(m, -w * 0.407, 0.988, 15.306, 0.144, 0.096, ZINC, 1.051)
            frame(m, (-w * 0.407, -0.061), (-w * 0.407, -1.19))
            trim(m, 0, 0.086, 14.976, 0.858, 0.647, RED, 0.164)
            sign(m, "POST", 0, 0.106, 15.321, 0.744, 0.164, WHITE)
            m.angles.pop()
        return
    c = DARK if style in ("mac", "cafe") else WHITE
    win(
        m,
        0,
        z + 0.253,
        w - 0.831,
        14.738 - z - 0.253,
        max(1, round(w / 1.373)),
        1,
        c,
        0.282,
    )
    trim(m, 0, 0.298, 14.215, w - 0.827, 0.063, c, 0.072)
    door = -w * 0.229 if style == "cafe" else 0
    wd = 1.862 if style == "cafe" else 0.851 if style == "mac" else 1.237
    win(m, door, z + 0.037, wd, 2.097, 1 if style == "mac" else 2, 1, WHITE, 0.378)
    trim(m, door, 0.439, z + 0.826, wd, 0.134, CLOUD, 0.113)
    if style == "mac":
        sign(m, "Mac", -0.524, 0.387, 15.398, 0.853, 0.352, WHITE)
        sign(m, "Hair", 0.493, 0.387, 15.398, 0.816, 0.353, WHITE)
        trim(m, 0, 0.399, 15.366, 0.082, 0.081, (68, 139, 99), 0.081)
        sign(m, "unisex hair salon", 0, 0.396, 15.137, 1.349, 0.131, WHITE)
    elif style == "salon":
        trim(m, -w * 0.405, 1.132, 15.576, 0.091, 0.094, GREY, 1.197)
        frame(m, (-w * 0.405, -0.147), (-w * 0.405, -1.118))
        trim(m, 0, 0.109, 14.891, 0.885, 0.675, (183, 144, 56), 0.153)
        trim(m, 0, 0.176, 15.115, 0.761, 0.108, NAVY, 0.111)
        m.angles.pop()
    elif style == "office":
        trim(m, 0, 0.461, 14.508, w - 0.677, 0.384, RED, 0.678)
        for i in range(-6, 7):
            trim(m, 0.476 * i, 0.484, 14.531, 0.072, 0.336, WHITE, 0.074)
        sign(m, "Sklep Pod Orlem", 0, 0.388, 15.319, w - 0.891, 0.492, RED)
        for side in (-1, 1):
            trim(m, side * 1.873, 0.325, z - 0.045, 2.316, 0.439, RED, 0.124)
    elif style == "cafe":
        sign(m, "Boat Shop CAFE", 0, 0.398, 15.411, 5.497, 0.481, WHITE)
        for i in range(13):
            x = (i - 6) * 0.472
            trim(
                m,
                x,
                0.397,
                14.917,
                0.478,
                0.138 + 0.072 * np.cos(i * 0.463),
                (44, 108, 158),
                0.083,
            )
        trim(m, 1.487, 1.613, z - 0.584, 2.531, 0.606, (93, 81, 66), 1.894)
        for j in range(4):
            x = 0.314 + j * 0.759
            trim(m, x, 1.597, z, 0.075, 0.912, DARK, 0.085)
            if j:
                rod(
                    m,
                    (x - 0.759, -1.564, z + 0.751),
                    (x, -1.564, z + 0.751),
                    0.024,
                    DARK,
                )
        trim(m, 0.395, 2.018, z - 0.384, 0.778, 0.861, DARK, 0.19)
        sign(m, "CAFE", 0.395, 2.046, z + 0.277, 0.572, 0.158, WHITE)
        frame(m, (-w / 2, 1.355), (-w / 2, 0.148))
        trim(m, 0, 0.133, 13.231, 0.535, 2.162, WHITE, 0.256)
        for j, letter in enumerate("CAFE"):
            sign(m, letter, 0, 0.154, 15.073 - 0.465 * j, 0.344, 0.392, RED)
        m.angles.pop()
    elif style == "corner":
        for x in (-1.23, 1.23):
            trim(m, x, 0.374, 15.165, 1.925, 0.255, (204, 171, 73), 0.098)


def build(m, key):
    s = STUDY[key]["design"]
    w, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    body(m, p, w, s)
    shop(m, w, s)
    m.angles.pop()
