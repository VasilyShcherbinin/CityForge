"""Southbrook workshops and Mountbatten Business Centre. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import hipped
from city_swift import (
    DARK,
    locality,
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/southbrook.json").read_bytes())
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
GLASS = (43, 54, 65)


STONE = (133, 129, 115)
WOOD = (77, 50, 44)


NAVY = (31, 48, 71)
PLASTER = (210, 207, 196)
SMOKE = (54, 65, 77)
FROST = (87, 104, 116)
ALLOY = (154, 160, 156)


def blockers():
    return []


def slab(m, p, x, y, x2, y2, z, c=PLASTER, lo=2.1):
    zone(m, p, (x, y, x2, y2), lo, z, z, c, "paint")


RED = (151, 76, 45)
MARINE = (28, 55, 85)
STEEL = (66, 90, 112)
PALE = (180, 190, 186)
YELLOW = (179, 172, 133)
RUST = (114, 67, 48)
RUBY = (139, 30, 37)
RAIL = (37, 92, 142)


def rolling(m, x, d, z, w, h, c=ALLOY):
    trim(m, x, d, z - 0.236, w + 0.194, h + 0.318, DARK, 0.211)
    trim(m, x, d + 0.034, z - 0.178, w, h + 0.153, c, 0.058)
    for dz in np.arange(0.15, h - 0.055, 0.196):
        trim(m, x, d + 0.058, z + dz, w, 0.019, STONE, 0.034)
    trim(m, x, d + 0.104, z + h - 0.068, w + 0.235, 0.178, SMOKE, 0.198)


def rooflight(m, x, y, run, z0, z1, width, c):
    pts = [
        (x - width / 2, y, z0),
        (x + width / 2, y, z0),
        (x + width / 2, y + run, z1),
        (x - width / 2, y + run, z1),
    ]
    m.poly(pts, c, "paint")


def stores(m, p, s):
    n = s["number"]
    x, y, r, t = p.bounds
    ridge = s["ridge"]
    eave = 7.537 if n != "C4053" else 7.678
    w, _, _ = locality(s)
    zone(
        m,
        p,
        (x - 0.013, y - 0.027, r + 0.019, t + 0.041),
        s["ground"] - 1.224,
        eave,
        ridge,
        MARINE,
        "paint",
        1,
    )
    for j in range(s["bays"]):
        i = s["bays"]
        u = (j + 0.5) * w / i - w / 2
        if n == "C4098" or j % 2 == 1:
            rolling(m, u, 0.169, s["ground"], min(4.655, w / i - 0.316), 2.953, PALE)
        else:
            trim(m, u, 0.184, s["ground"] - 0.076, w / i - 0.227, 2.927, STEEL, 0.12)
            trim(m, u - 0.441, 0.214, s["ground"], 0.913, 2.081, ALLOY, 0.09)
            trim(
                m,
                u - 0.461,
                0.237,
                s["ground"] + 1.351,
                0.698,
                0.566,
                SMOKE,
                0.063,
                "glass",
            )
            trim(m, u - 0.166, 0.267, s["ground"] + 0.918, 0.146, 0.088, PLASTER, 0.07)
        for d in (-0.477, 0.477):
            trim(
                m,
                u + d * w / i,
                0.201,
                s["ground"] - 0.647,
                0.071,
                eave - s["ground"] + 0.638,
                MARINE,
                0.127,
            )
        if n == "C4098":
            rooflight(
                m, u, 0.219, t * 0.5 - 0.267, eave + 0.079, ridge + 0.032, 1.012, IVORY
            )
        rooflight(
            m,
            u,
            t * 0.5 + 0.116,
            t * 0.5 - 0.376,
            ridge + 0.041,
            eave + 0.109,
            1.084 if i <= 7 else 0.824,
            IVORY if i == 4 else YELLOW,
        )
    for u in np.arange(x + 0.382, r - 0.266, 0.672):
        for yy, lo, hi in (
            (0.076, eave + 0.065, ridge + 0.031),
            (t * 0.5, ridge + 0.035, eave + 0.068),
        ):
            rooflight(m, u, yy, 0.5 * t - 0.131, lo, hi, 0.029, ALLOY)
    trim(m, 0, 0.283, eave - 0.11, w + 0.148, 0.158, ALLOY, 0.334)
    trim(m, 0, -t / 2 + 0.115, ridge - 0.03, w + 0.053, 0.137, STEEL, 0.234)


def cabins(m, p, s):
    x, y, r, t = p.bounds
    g = s["ground"]
    top = s["ridge"]
    n = s["number"]
    if n == "C4078":
        hipped(
            m,
            p,
            (x - 0.026, y - 0.013, r + 0.022, t + 0.061),
            g - 0.765,
            6.126,
            top,
            RUST,
            "brick",
        )
        trim(m, 0.01, 0.223, 6.019, 7.629, 0.16, SMOKE, 0.286)
        trim(m, -1.162, 0.101, g - 0.171, 1.113, 2.217, WOOD, 0.151)
        win(m, 1.944, 4.584, 1.346, 0.871, 3, 1, ALLOY, 0.143)
        return
    deck = top if n != "C4127" else 6.466
    slab(
        m,
        p,
        x - 0.11,
        y - 0.067,
        r + 0.14,
        t + 0.11,
        deck,
        SMOKE if n == "C4127" else PALE,
        g - 0.776,
    )
    if n == "C4127":
        zone(
            m,
            p,
            (x - 0.06, 5.226, -0.156, t + 0.029),
            deck - 0.081,
            7.331,
            top,
            STONE,
            "paint",
            1,
        )
        for k in (-4.756, -0.155, 4.516):
            rolling(m, k, 0.237, g, 3.921, 2.413, ALLOY)
    else:
        w, _, _ = locality(s)
        trim(m, 0, 0.145, deck - 0.184, w + 0.146, 0.169, STEEL, 0.298)
        trim(m, 0, 0.102, g - 0.433, w - 0.041, 0.728, SMOKE, 0.134)
        trim(m, -0.314 * w, 0.179, g, 1.594, 2.212, STEEL, 0.194)
        for i in range(5):
            trim(m, w * 0.287, 0.142, g + 1.632 + 0.086 * i, 1.339, 0.047, SMOKE, 0.115)
        for u in (-0.172 * w, 0.145 * w):
            trim(m, u, 0.143, g - 0.314, 0.052, deck - g + 0.159, ALLOY, 0.13)


def works(m, p, s):
    x, _y, r, t = p.bounds
    g = s["ground"]
    for i, (a, b, eave, top) in enumerate(
        (
            (-0.015, 6.487, 6.761, 8.527),
            (6.487, 14.576, 6.961, 9.497),
            (14.576, t + 0.087, 6.938, 9.484),
        )
    ):
        zone(m, p, (x - 0.046, a, r + 0.024, b), g - 0.692, eave, top, RUST, "brick", 1)
        mid = (a + b) / 2
        if i:
            for u in (-4.156, -1.064, 3.596, 7.219):
                rooflight(
                    m,
                    u,
                    a + 0.794,
                    (mid - a) * 0.543,
                    eave + 0.583,
                    top - 0.536,
                    0.744,
                    PALE,
                )
        for u in np.arange(x + 0.264 if i == 0 else -6.545, 11.384, 0.363):
            rooflight(
                m, u, a + 0.061, mid - a - 0.063, eave + 0.112, top + 0.035, 0.039, WOOD
            )
        trim(m, 11.931 + 0.101 * i, -a, g - 0.112, 0.315, eave - g + 0.162, DARK, 0.268)
    for u in (-8.377, -1.551, 5.163, 9.761):
        win(
            m,
            u,
            5.031,
            6.152 if u < 6 else 2.287,
            1.361,
            7 if u < 6 else 3,
            2,
            ALLOY,
            0.202,
            SMOKE,
        )
    trim(m, 0.016, 0.293, 6.648, 23.927, 0.153, DARK, 0.402)
    for i, (u, c) in enumerate(((3.254, PLASTER), (10.994, MARINE), (18.782, PALE))):
        trim(m, 12.127, 1.581 - u, g - 0.168, 0.462, 3.041, c, 3.163)
        trim(m, 12.387, 0.022 - u, g - 0.098, 0.084, 2.76, SMOKE, 0.056)
    trim(m, 11.726, -15.293, 5.543, 0.626, 5.494, RED, 0.695, "brick")
    trim(m, 11.726, -15.219, 10.891, 0.771, 0.206, STONE, 0.829)


def gallery(m, g):
    # Six glazed pairs behind the elevated access deck. Right hand stair
    # runs along the return so it does not project into the service aisle.
    for x in np.linspace(-14.81, 14.81, 6):
        win(m, x, g + 4.154, 3.031, 1.501, 3, 1, MARINE, 0.176)
        trim(m, x, 0.142, g + 3.156, 3.147, 0.911, PLASTER, 0.169)
        win(m, x + 2.123, g + 3.237, 1.029, 2.241, 1, 1, MARINE, 0.173)
    trim(m, 0, 1.506, g + 2.925, 36.14, 0.244, ALLOY, 1.621)
    for x in np.linspace(-17.699, 17.699, 8):
        trim(m, x, 1.494, g - 0.516, 0.135, 4.798, RAIL, 0.138)
        trim(m, x, 1.53, g + 2.649, 0.712, 0.098, RAIL, 0.164)
        trim(m, x, 1.538, g + 2.578, 0.436, 0.091, RAIL, 0.161)
    for h in (3.305, 3.752, 4.247):
        trim(m, 0, 1.516, g + h, 36.23, 0.057, RAIL, 0.073)
    for x in np.linspace(-17.925, 17.925, 93):
        trim(m, x, 1.491, g + 3.209, 0.025, 1.029, RAIL, 0.045)
    for x, w in ((-16.966, 1.152), (-14.451, 3.251), (-10.552, 3.562)):
        rolling(m, x, 0.167, g, w, 2.398)
    for x in (-5.271, -1.143, 6.175, 10.332, 14.579):
        win(m, x, g + 0.138, 3.692, 2.145, 3, 2, MARINE, 0.163, FROST)
        trim(m, x, 0.197, g + 0.844, 3.628, 0.521, RUBY if x < 0 else NAVY, 0.121)
    for x in (-7.846, 3.182):
        win(m, x, g + 0.071, 1.009, 2.238, 1, 2, MARINE, 0.186, FROST)
    for x, label in ((-5.272, "Venture"), (-1.143, "Studios")):
        trim(m, x, 0.224, g + 2.333, 3.995, 0.456, RUBY, 0.148)
        sign(m, label, x, 0.26, g + 2.565, 2.311, 0.203, PLASTER)
    for i in range(18):
        trim(
            m,
            17.397 + 0.223 * i,
            1.387,
            g + 2.987 - i * 0.173,
            0.298,
            0.131,
            SMOKE,
            1.183,
        )
        if i % 2 == 0:
            trim(
                m,
                17.397 + 0.223 * i,
                1.427,
                g + 2.987 - i * 0.173,
                0.052,
                1.044,
                RAIL,
                0.072,
            )
    rod(m, (17.397, -1.417, g + 4.021), (21.188, -1.417, g + 1.098), 0.044, RAIL)
    for i in range(5):
        shrub(m, 18.454 + i * 0.617, 2.037, g - 0.108, 0.396, 0.751)


def oriel(m, x, z, w, h, rows):
    trim(m, x, 0.623, z, w, h, MARINE, 0.724)
    for k in range(rows):
        win(
            m,
            x,
            z + 1.699 + k * 3.057,
            w - 0.215,
            1.139,
            round(w / 1.219),
            1,
            MARINE,
            0.731,
            GLASS,
        )
        trim(m, x, 0.652, z + 0.104 + k * 3.057, w - 0.204, 1.384, IVORY, 0.206)
        trim(m, x, 0.685, z + 0.814 + k * 3.057, w - 0.173, 0.042, NAVY, 0.06)
    for u in np.linspace(
        x - w * 0.5 + 0.055, x + w * 0.5 - 0.055, max(3, round(w / 1.121) + 1)
    ):
        trim(m, u, 0.705, z, 0.064, h, MARINE, 0.102)


def office(m, p, s):
    x, y, r, t = p.bounds
    g = s["ground"]
    n = s["number"]
    top = s["ridge"]
    court = n in ("C4128", "C4170")
    eave = {"C4105": 16.131, "C4153": 16.327, "C4128": 19.114, "C4170": 19.488}[n]
    depth = 13.375 if n == "C4105" else t + 0.047
    hipped(
        m,
        p,
        (x - 0.061, y - 0.094, r + 0.056, depth),
        g - 0.846,
        eave,
        top,
        RED,
        "brick",
    )
    if n == "C4105":
        hipped(
            m,
            p,
            (1.469, depth, r + 0.056, t + 0.052),
            g - 0.846,
            eave,
            18.279,
            RED,
            "brick",
        )
    w, _, _ = locality(s)
    trim(m, 0, 0.559, eave - 0.164, w + 0.236, 0.199, ALLOY, 0.692)
    trim(m, 0, 0.587, eave - 0.048, w + 0.337, 0.127, MARINE, 0.682)
    if n == "C4153":
        gallery(m, g)
        return
    count = 2 if n == "C4170" else 4 if court else 5
    for u in (
        (-6.44, -3.739)
        if count == 2
        else (-9.475, -6.914, 4.583, 7.135)
        if count == 4
        else (-10.457, -7.881, 2.883, 5.431, 11.19)
    ):
        h = (top - eave) * 2 / depth
        rooflight(m, u, 2.688, 1.091, eave + 2.83 * h, eave + 3.921 * h, 1.116, ALLOY)
    for i in range(7):
        u = w * (i - 3) / 7
        win(m, u, g + 0.191, w / 7 - 0.474, 2.415, 3, 2, MARINE, 0.159, SMOKE)
        trim(m, u, 0.195, g + 0.098, w / 7 - 0.333, 0.539, IVORY, 0.145)
        for j in range(1 if not court else 2):
            if i in (1, 4, 5):
                continue
            z = g + 4.742 + 3.024 * j if court else g + 4.435
            win(
                m,
                u,
                z,
                2.876 if i % 2 == 0 else 1.125,
                1.174,
                2,
                1,
                MARINE,
                0.159,
                SMOKE,
            )
            trim(m, u, 0.146, z - 1.113, 1.207, 1.055, IVORY, 0.142)
    for u, b in (
        ((-7.625, 4.743), (6.896, 4.771))
        if court
        else ((-10.171, 5.134), (3.849, 5.087), (11.331, 2.559))
    ):
        oriel(m, u, g + 2.903, b, 5.882 if court else 3.009, 2 if court else 1)
    for side in (-1, 1):
        edge = min(r, w * 0.5)
        a, b = (
            ((edge, 0.014), (edge, depth - 0.083))
            if side == 1
            else ((-edge, depth - 0.093), (-edge, 0))
        )
        frame(m, a, b)
        oriel(m, 0, g + 2.143, 4.113, 6.088 if court else 3.441, 2 if court else 1)
        for j in range(3 if court else 2):
            for u in (-depth * 0.319, depth * 0.319):
                win(
                    m,
                    u,
                    g + 0.606 + j * 2.913,
                    1.048,
                    1.016,
                    1,
                    1,
                    MARINE,
                    0.209,
                    FROST,
                )
        m.angles.pop()
    if court:
        for u in np.linspace(-10.61, 10.61, 7):
            trim(m, u, -depth + 0.067, g + 3.78, 0.994, 1.312, MARINE, 0.314)
        for u in np.linspace(-11.643, 11.643, 6):
            win(m, u, g + 0.363, 1.741, 1.894, 2, 1, MARINE, 0.271, FROST)
        for side in (-1, 1):
            brace = side * (w * 0.5 - 5.612)
            z = eave + 1.774
            m.poly(
                [
                    (brace - 1.941, depth * 0.5 - 2.12, z),
                    (brace + 1.941, depth * 0.5 - 2.12, z),
                    (brace, depth * 0.5 - 2.12, z + 0.843),
                ],
                SMOKE,
                "glass",
            )
    else:
        for u in (-15.651, 15.662):
            for i in range(3):
                shrub(m, u, 1.28 + 0.668 * i, g - 0.152, 0.547, 1.137)


def house(m, p, s):
    g = s["ground"]
    q = list(p.exterior.coords)
    for bounds, lo, hi in (
        ((-9, 5.185, 3, 11.279), 19.181, 20.799),
        ((-9, 11.279, 3, 18.18), 19.277, 20.781),
        ((-2.71, -0.131, 2.803, 5.185), 18.688, 19.217),
    ):
        hipped(m, p, bounds, g - 0.76, lo, hi, RUST, "brick")
    frame(m, q[3], q[5])
    for i in range(3):
        win(m, -2.119 + i * 2.158, g + 4.71, 1.03, 1.543, 2, 2, PLASTER, 0.201)
        win(m, -2.119 + i * 2.158, g + 1.203, 1.057, 1.562, 2, 2, PLASTER, 0.206)
    trim(m, 0, 0.266, g + 4.447, 6.126, 0.168, IVORY, 0.362)
    m.angles.pop()
    trim(m, 0.041, 0.176, g - 0.219, 4.821, 7.066, RUST, 0.26, "brick")
    for u in (-1.027, 1.033):
        win(m, u, g + 4.792, 1.113, 1.544, 2, 2, PLASTER, 0.288)
    win(m, -1.022, g + 1.243, 1.047, 1.433, 2, 2, PLASTER, 0.291)
    trim(m, 1.122, 0.275, g - 0.089, 1.156, 2.719, WOOD, 0.201)
    trim(m, 1.122, 0.312, g + 2.336, 1.032, 0.281, PLASTER, 0.126)
    trim(m, 1.424, 0.337, g + 0.956, 0.096, 0.129, ALLOY, 0.116)
    frame(m, q[5], q[6])
    win(m, 0, g + 4.767, 0.918, 1.343, 2, 2, PLASTER, 0.137)
    m.angles.pop()
    trim(m, 0.031, 0.316, g + 4.516, 4.994, 0.136, IVORY, 0.266)
    # The four-window frontage is on the southern hip. The gallery in
    # the foreground and the neighbouring office towers fix the bearing.
    w = frame(m, q[1], q[2])
    trim(m, 0, 0.19, 15.235, w + 0.164, 0.321, IVORY, 0.292)
    trim(m, 0, 0.203, 18.994, w + 0.409, 0.168, WOOD, 0.339)
    for x in (-3.964, -1.394, 1.311, 3.913):
        trim(m, x, 0.153, 15.883, 1.492, 2.638, IVORY, 0.257)
        win(m, x, 16.021, 1.147, 2.314, 1, 2, PLASTER, 0.235)
        trim(m, x, 0.269, 16.691, 1.151, 0.05, PLASTER, 0.077)
        trim(m, x, 0.277, 15.863, 1.619, 0.14, PLASTER, 0.371)
        trim(m, x, 0.214, 18.517, 0.947, 0.122, PLASTER, 0.273)
    for x in (-3.289, 0.858):
        trim(m, x, 0.137, 12.114, 1.849, 2.58, IVORY, 0.203)
        win(m, x, 12.316, 1.523, 2.231, 1, 2, PLASTER, 0.209)
        trim(m, x, 0.259, 13.099, 1.534, 0.057, PLASTER, 0.08)
    for x in (-w / 2 + 0.23, w / 2 - 0.227):
        trim(m, x, 0.156, 11.119, 0.406, 7.896, PLASTER, 0.293)
        for j in range(9):
            trim(m, x, 0.17, 11.329 + 0.846 * j, 0.684, 0.316, IVORY, 0.291)
    for x in (-w / 2 + 0.017, -0.344):
        rod(m, (x, -0.331, 11.416), (x, -0.331, 18.947), 0.068, WOOD, 7)
    for x in (-4.06, 4.217):
        trim(m, x, -1.939, 19.183, 0.807, 2.721, RUST, 0.853, "brick")
        trim(m, x, -1.896, 21.788, 0.963, 0.224, STONE, 1.004)
        for sign in (-1, 1):
            trim(
                m, x + 0.218 * sign, -2.181, 21.916, 0.243, 0.463, RUST, 0.207, "brick"
            )
    m.angles.pop()
    frame(m, q[0], q[1])
    trim(m, 2.591, 0.179, g - 0.366, 12.214, 7.973, PLASTER, 0.246)
    win(m, -2.689, g + 4.71, 1.003, 1.603, 1, 2, IVORY, 0.281)
    win(m, -5.826, g + 4.22, 1.115, 1.625, 1, 2, IVORY, 0.197)
    trim(m, 2.626, 0.267, 18.952, 12.392, 0.144, WOOD, 0.376)
    m.angles.pop()
    for x in (-6.627, 1.372):
        trim(m, x, -8.675, 19.167, 0.646, 2.675, RUST, 0.843, "brick")
        trim(m, x, -8.636, 21.74, 0.771, 0.236, STONE, 0.974)


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    start = len(m.parts["tile"])
    style = s["style"]
    {
        "stores": stores,
        "hut": cabins,
        "cabin": cabins,
        "yard": cabins,
        "works": works,
        "office": office,
        "house": house,
    }[style](m, p, s)
    colour = {
        "stores": (108, 131, 149),
        "works": (100, 72, 58),
        "hut": (95, 73, 62),
        "office": (111, 99, 87),
        "house": (99, 84, 76),
    }.get(style, SMOKE)
    roofs = m.parts["tile"]
    roofs[start:] = [(tri, colour) for tri, _ in roofs[start:]]
    m.angles.pop()
