"""Wharf Road, Condor Close, Keswick Road and Jackmans Close, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_obelisk import BLUE, gable
from city_swift import (
    DARK,
    GREY,
    INK,
    SILL,
    SLATE,
    WHITE,
    entrance,
    locality,
)
from old_holyrood import beam
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame
from west_bugle import zone
from west_gate import prism
from west_high import win

STUDY = json.loads(Path("studies/city-pass/wharf.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


RUSSET = (149, 85, 66)
GOLD = (186, 126, 77)
LIME = (206, 188, 151)


def blockers():
    # The wheelie bins sit inside the original mapped building envelope.
    return []


def bin_pair(m, u, z):
    for i in (-1, 1):
        x = u + i * 0.448
        d = -3.692
        trim(m, x, d, z + 0.086, 0.627, 1.025, (43, 81, 50), 0.616)
        trim(m, x, d + 0.043, z + 1.105, 0.671, 0.077, (39, 62, 43), 0.701)
        for j in (-1, 1):
            trim(m, x + j * 0.224, d + 0.029, z, 0.119, 0.207, INK, 0.192)


def roof(m, p, s, top):
    x, y, r, t = p.bounds
    g = s["ground"]
    e = s["eave"]
    ridge = s["ridge"]
    mid = 4.837 if top else (t + y) / 2
    f = 1.048 if top else y - 0.034
    b = t - 0.991 if t > 10 else t + 0.049
    a = sh.box(x - 0.07, f, r + 0.062, mid)
    zone(
        m,
        p.intersection(a),
        (x - 0.084, f, r + 0.092, 2 * mid - f),
        g + 2.734,
        e,
        ridge,
        GOLD if top else RUSSET,
        "brick",
        1,
    )
    back = sh.box(x - 0.078, mid, r + 0.068, b)
    zone(
        m,
        p.intersection(back),
        (x - 0.084, 2 * mid - b, r + 0.083, b),
        g + 2.734,
        g + 5.693,
        ridge,
        RUSSET,
        "brick",
        1,
    )
    if top:
        trim(m, 0, 0.052, g + 2.741, r - x, 2.947, RUSSET, 1.152, "brick")
        trim(m, 0, -1.012, e - 0.086, r - x, 0.125, WHITE, 0.231)
        trim(m, 0, -1.029, g + 5.608, r - x, 0.072, (101, 66, 47), 0.17)
    u = -s["door"] * 0.691
    if t > 10:
        trim(m, 0, -t + 1.062, g + 2.744, r - x, 2.951, RUSSET, 1.089, "brick")
        frame(m, (r, t), (x, t))
        gable(m, -u, 0.123, g + 5.621, 3.494 if top else 3.281, 1.687, RUSSET)
        m.angles.pop()
    if not top:

        def z(v):
            return e + (ridge - e) * (v - f) / (mid - f) + 0.047

        m.poly(
            [
                (x, v, z(v))
                for x, v in [
                    (u - 0.534, 1.398),
                    (u + 0.534, 1.398),
                    (u + 0.534, 2.515),
                    (u - 0.534, 2.515),
                ]
            ],
            INK,
            "glass",
        )
    else:
        m.poly(
            [
                (u - 1.765, -0.208, g + 5.654),
                (u + 1.765, -0.208, g + 5.654),
                (u + 1.765, 1.062, g + 6.464),
                (u - 1.765, 1.062, g + 6.464),
            ],
            SLATE,
            "tile",
        )
        trim(m, u, 0.234, g + 5.555, 3.513, 0.152, SILL, 0.271)
        for end in (-1, 1):
            x = u + end * 1.759
            m.poly(
                [(x, -0.207, g + 5.623), (x, 1.069, g + 6.469), (x, 1.069, g + 5.623)],
                RUSSET,
                "brick",
            )


def front(m, w, s):
    n = s["number"]
    z = s["sill"]
    g = s["ground"]
    d = s["door"]
    u = -d * 0.693
    # The central paired carports are open below the projecting tiled apron.
    cp = w - 1.972
    x = d * (w * 0.5 - 0.82)
    trim(m, 0, -5.143, g - 0.538, w, 3.331, LIME, 0.163)
    trim(m, u, 0.007, g - 0.572, cp, 0.617, (129, 120, 101), 5.224)
    for signum in (-1, 1):
        trim(
            m,
            u + signum * (cp / 2 - 0.021),
            -0.221,
            g - 0.049,
            0.042,
            2.727,
            LIME,
            4.976,
        )
    trim(m, 0, 0.091, g + 2.639, w, 0.157, GOLD, 5.459, "brick")
    for center, width in (
        (-d * (w * 0.5 - 0.112), 0.222),
        (u + d * (cp * 0.5 + 0.128), 0.254),
        (d * (w * 0.5 - 0.102), 0.205),
    ):
        trim(m, center, 0.065, g - 0.603, width, 3.281, GOLD, 5.349, "brick")
    trim(m, x, -0.776, g - 0.678, 1.316, 3.369, LIME, 4.681)
    for step in range(3):
        trim(
            m,
            x,
            -0.15 - step * 0.22,
            g - 0.423,
            1.245,
            0.469 + step * 0.063,
            GREY,
            0.237,
        )
    frame(m, (-w * 0.5, 0.775), (w * 0.5, 0.775))
    entrance(m, x, z + 0.052, 0.896, DARK if n == "W7" else WHITE, False)
    m.angles.pop()
    trim(m, x, 0.147, g + 2.564, 1.573, 0.254, RUSSET, 0.918, "brick")
    if n == "W7":
        bin_pair(m, u, g + 0.097)
    for j in (-1, 1):
        win(m, u + j * 0.572, g + 3.566, 0.718, 1.498, 1, 1)
    win(m, x, g + 3.822, 0.742, 0.79, 1, 1)
    if s["style"] == "loft":
        frame(m, (-w * 0.5, 1.048), (w * 0.5, 1.048))
        for j in (-1, 1):
            win(m, j * 0.551, g + 6.491, 0.653, 0.951, 1, 1)
        m.angles.pop()
    if n == "W9":
        trim(m, 1.858, 0.159, g + 2.977, 1.045, 0.686, WHITE, 0.161)
        for j, label in enumerate(("Private", "Car Park", "Residents only")):
            sign(m, label, 1.858, 0.196, g + 3.506 - j * 0.197, 0.962, 0.126, INK)
    trim(m, -w * 0.5 + 0.066, 0.093, g + 0.096, 0.061, 5.486, DARK, 0.127)


def rear(m, w, t, s):
    g = s["ground"]
    d = s["door"]
    frame(m, (w / 2, t), (-w / 2, t))
    u = d * 0.706
    for i in (-1, 1):
        win(m, u + i * 0.614, g + 3.555, 0.857, 1.218, 1, 1)
        win(
            m,
            u + i * 0.528,
            g + 0.137,
            0.939,
            2.021,
            1,
            1,
            BLUE if i > 0 else WHITE,
            0.142,
        )
    win(m, -d * 1.579, g + 3.518, 0.787, 1.202, 1, 1)
    win(m, -d * 1.579, g + 0.955, 0.745, 0.799, 1, 1)
    trim(m, u, 0.089, g + 4.889, 2.182, 0.271, GOLD, 0.113, "brick")
    trim(m, u, 0.101, g + 2.416, 2.234, 0.26, GOLD, 0.146, "brick")
    trim(m, -d * 1.101, 0.151, g + 0.411, 0.087, 5.198, DARK, 0.166)
    m.angles.pop()


def special(m, s, p):
    x, y, r, t = p.bounds
    z = s["ground"]
    if s["number"] == "W13":
        zone(
            m,
            p,
            (x - 0.035, y - 0.04, r + 0.051, 5.318),
            z - 0.595,
            z + 5.693,
            z + 7.403,
            RUSSET,
            "brick",
            0,
        )
        zone(
            m,
            p,
            (x - 0.038, 5.318, r + 0.052, t + 0.047),
            z - 0.655,
            z + 5.676,
            s["ridge"],
            RUSSET,
            "brick",
            1,
        )
        frame(m, (r, 2.129), (r, 9.461))
        entrance(m, -2.663, z + 0.199, 0.911, WHITE, False)
        for u in (-1.163, 1.485):
            for h in (0.763, 3.549):
                win(m, u, z + h, 1.237, 1.389, 2, 1)
        m.angles.pop()
        return
    condor(m, s, p)


def condor(m, s, p):
    # The flats are three intersecting ranges. The roofs share neither
    # one axis nor one ridge level. Work in the original north-facing frame.
    g = s["ground"]
    q = np.array(p.exterior.coords)
    terracotta = (173, 91, 63)
    slate = (111, 101, 98)
    prism(m, p, g - 0.74, 11.792, terracotta, "brick", roof=slate)
    # West and north street returns. The high cross-gable overlooks the
    # former clinic. Its eave, ridge and spring lie in the 2024 point cloud.
    zone(
        m,
        p,
        (-4.969, -0.064, 4.986, 11.127),
        11.775,
        11.874,
        14.681,
        terracotta,
        "brick",
        0,
    )
    zone(
        m,
        p,
        (-4.963, 7.213, 1.682, 16.762),
        11.777,
        11.855,
        15.956,
        terracotta,
        "brick",
        1,
    )
    zone(
        m,
        p,
        (3.771, 10.723, 15.175, 20.437),
        11.774,
        11.87,
        14.921,
        terracotta,
        "brick",
        1,
    )
    # Hip over the principal corner, drawn inside the parcel outline.
    a = (-3.936, 8.662, 12.167)
    b = (7.032, 8.662, 12.167)
    c = (7.032, 22.928, 12.167)
    d = (-3.936, 22.928, 12.167)
    u = (1.442, 13.577, 16.557)
    v = (1.442, 17.544, 16.557)
    for r, t in pairwise((a, b, c, d, a)):
        m.poly([(*r[:2], 11.786), (*t[:2], 11.786), t, r], terracotta, "brick")
    for face in ((a, b, u), (b, c, v, u), (c, d, v), (d, a, u, v)):
        m.poly(face, slate, "tile")
    for r, t in ((a, u), (b, u), (c, v), (d, v), (u, v)):
        beam(m, r, t, 0.062, (129, 113, 96), 6)
    for i, (a, b) in enumerate(pairwise(q)):
        span = np.linalg.norm(b - a)
        if span < 3.56:
            continue
        frame(m, a, b)
        trim(m, 0, 0.014, g - 0.389, span, 0.471, GREY, 0.116)
        trim(m, 0, 0.018, g + 0.034, span, 2.669, GOLD, 0.081, "brick")
        trim(m, 0, 0.026, g + 2.687, span, 0.137, (167, 112, 75), 0.086, "brick")
        trim(m, -span * 0.5 + 0.153, 0.132, g - 0.173, 0.075, 7.796, INK, 0.094)
        if i == 1:
            # West wing with two attic dormers and a single rooflight.
            for j, x in enumerate((-2.761, -0.816, 0.74, 2.679)):
                win(
                    m,
                    x,
                    g + 3.639,
                    0.77 if j in (1, 2) else 1.157,
                    1.181,
                    1 if j in (1, 2) else 2,
                    1,
                )
                if j == 1:
                    entrance(m, x, g + 0.096, 0.839, WHITE, False)
                else:
                    win(m, x, g + 0.927, 1.104 if j != 2 else 0.771, 1.289, 2, 1)
            for x in (-2.756, 2.67):
                dorm = sh.box(x - 0.903, -0.142, x + 0.903, 2.244)
                zone(
                    m,
                    dorm,
                    (x - 0.974, -0.153, x + 0.974, 2.254),
                    11.593,
                    12.624,
                    13.46,
                    WHITE,
                    "paint",
                    0,
                )
                win(m, x, 11.663, 1.142, 0.884, 2, 1, WHITE, 0.247)
                for side in (-1, 1):
                    beam(
                        m,
                        (x + side * 0.952, -0.183, 12.626),
                        (x, -0.183, 13.451),
                        0.058,
                        WHITE,
                        6,
                    )
            m.poly(
                [
                    (x, y, 11.942 + y * 0.628)
                    for x, y in (
                        (-0.641, 1.343),
                        (0.412, 1.343),
                        (0.412, 2.658),
                        (-0.641, 2.658),
                    )
                ],
                INK,
                "glass",
            )
            trim(m, 0, 0.071, 11.717, span, 0.126, WHITE, 0.181)
        elif i == 3:
            # The projecting gable is in front of an unbroken hipped roof.
            proj = sh.box(-1.43, -0.371, 1.43, 2.219)
            zone(
                m,
                proj,
                (-1.491, -0.381, 1.491, 2.246),
                g - 0.274,
                12.343,
                13.731,
                terracotta,
                "brick",
                0,
            )
            trim(m, 0, 0.392, g - 0.165, 2.871, 2.868, GOLD, 0.079, "brick")
            for side in (-1, 1):
                beam(
                    m,
                    (side * 1.563, -0.464, 12.25),
                    (0, -0.464, 13.754),
                    0.102,
                    WHITE,
                    6,
                )
                trim(m, side * 3.501, 0.049, 12.058, 4.025, 0.139, WHITE, 0.155)
            for level in range(3):
                z = g + 1.109 + level * 2.579
                win(m, 0, z, 1.416, 1.329, 2, 1, WHITE, 0.518)
                for x in (-4.233, -2.977, 2.954, 4.21):
                    win(m, x, z, 0.923, 1.172, 1, 1)
        else:
            count = max(1, round(span / 3.018))
            for x in np.linspace(
                -span / 2 + span / (2 * count), span / 2 - span / (2 * count), count
            ):
                for level in range(3):
                    z = g + 0.966 + level * 2.516
                    if level == 0 and i in (6, 8) and abs(x) < 1.718:
                        entrance(m, x, g + 0.21, 0.916, BLUE, False)
                    else:
                        win(m, x, z, 1.179, 1.092, 2, 1)
        m.angles.pop()


def keswick_corner(m, s, p):
    # A two-storey end wall with a square stair light and sheltered dark
    # door. The flanking loft units keep their original carport geometry.
    g = s["ground"]
    w = 4.493
    low = (197, 132, 78)
    red = (168, 87, 65)
    prism(m, p, g - 0.597, g + 2.629, low, "brick", roof=INK)
    prism(m, p, g + 2.629, g + 5.477, red, "brick", roof=INK)
    zone(
        m,
        p,
        (-2.299, -0.034, 2.305, 7.264),
        g + 5.476,
        g + 6.365,
        g + 9.198,
        low,
        "brick",
        1,
    )
    # Back roof continues down to the garden eave.
    q = p.intersection(sh.box(-2.3, 3.617, 2.3, 9.11))
    zone(
        m,
        q,
        (-2.318, -1.98, 2.327, 9.151),
        g + 5.445,
        g + 5.443,
        g + 9.194,
        low,
        "brick",
        1,
    )
    frame(m, (-2.251, 9.051), (-2.25, -0.003))
    win(m, 0.349, g + 4.554, 0.707, 0.708, 1, 1)
    trim(m, 0, 0.052, g + 2.571, 9.044, 0.149, GOLD, 0.111, "brick")
    trim(m, 4.273, 0.092, g + 0.087, 0.099, 5.532, INK, 0.083)
    m.angles.pop()
    entrance(m, -0.29, g + 0.169, 0.919, BLUE, False)
    win(m, -1.627, g + 1.121, 0.724, 0.91, 1, 1)
    win(m, -1.535, g + 3.839, 0.804, 1.063, 1, 1)
    for x in (0.433, 1.499):
        win(m, x, g + 3.744, 0.824, 1.282, 1, 1)
    trim(m, 1.352, 0.06, g + 0.073, 1.606, 2.247, (102, 84, 69), 0.123)
    porch = sh.box(-1.306, -1.126, 0.698, 0.034)
    zone(
        m,
        porch,
        (-1.362, -1.174, 0.741, 0.057),
        g + 2.323,
        g + 2.451,
        g + 3.266,
        WHITE,
        "paint",
        0,
    )
    for x in (-1.349, 0.737):
        beam(m, (x, -1.154, g + 2.453), (-0.312, -1.154, g + 3.274), 0.068, WHITE, 6)
    trim(m, 0, 0.057, g + 6.294, w, 0.136, WHITE, 0.189)
    trim(m, -2.077, 0.129, g - 0.023, 0.072, 6.368, DARK, 0.063)
    rear(m, w, 9.052, s)


def build(m, key):
    s = STUDY[key]["design"]
    w, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    x, _y, r, t = p.bounds
    frame(m, s["a"], s["b"])
    if s["number"] == "K1":
        keswick_corner(m, s, p)
    elif s["number"] in ("C1", "W13"):
        special(m, s, p)
    else:
        zone(
            m,
            p,
            (x - 0.041, 5.212, r + 0.044, t + 0.022),
            s["ground"] - 0.679,
            s["ground"] + 2.755,
            s["ground"] + 2.758,
            RUSSET,
            "brick",
            1,
        )
        roof(m, p, s, s["style"] == "loft")
        front(m, w, s)
        rear(m, w, t, s)
    m.angles.pop()
