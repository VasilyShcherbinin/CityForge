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
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame
from west_bugle import zone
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
    zone(
        m,
        p,
        (x - 0.048, y - 0.043, 4.982, t + 0.052),
        z - 0.742,
        s["eave"],
        s["ridge"],
        RUSSET,
        "brick",
        0,
    )
    zone(
        m,
        p,
        (4.982, 8.451, r + 0.051, t + 0.065),
        z - 0.644,
        s["eave"],
        s["ridge"],
        RUSSET,
        "brick",
        1,
    )
    for a, b in pairwise(p.exterior.coords):
        if np.linalg.norm(np.subtract(a, b)) < 4.018:
            continue
        span = frame(m, a, b)
        for j in range(round(span / 2.921)):
            u = ((j + 0.5) / round(span / 2.921) - 0.5) * span
            for floor in range(3):
                if floor == 0 and j == 1:
                    entrance(m, u, z + 0.164, 0.962, BLUE, False)
                else:
                    win(m, u, z + 0.811 + floor * 2.459, 1.343, 1.236)
        m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    w, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    x, _y, r, t = p.bounds
    frame(m, s["a"], s["b"])
    if s["number"] in ("C1", "W13"):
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
