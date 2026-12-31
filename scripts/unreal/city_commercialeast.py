"""East end shops on Commercial Road, Southampton. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import OAK, stack
from city_swift import (
    BRICK,
    DARK,
    GREY,
    INK,
    SILL,
    SLATE,
    WHITE,
    locality,
)
from old_high import arch
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/commercialeast.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


CREAM = (222, 216, 196)
GLASS = (49, 56, 56)
JET = (35, 38, 44)
SCARLET = (161, 41, 36)
MOSS = (79, 93, 55)
NAVY = (29, 42, 94)
BRASS = (183, 137, 74)


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _, cen, ax = locality(s)
        for x, z, d in s.get("paving", []):
            result.append([*(cen + ax @ np.array([x, -d])), 0.103])
    return result


def bay_light(m, x, z):
    points = [
        (x - 1.347, 0.036),
        (x - 0.821, -0.646),
        (x + 0.821, -0.646),
        (x + 1.347, 0.036),
    ]
    for i, (a, b) in enumerate(pairwise(points)):
        span = frame(m, a, b)
        trim(m, 0, 0.043, z - 0.183, span + 0.082, 2.991, CREAM, 0.108)
        win(m, 0, z + 0.255, span - 0.328, 2.079, 1, 2, WHITE, 0.152)
        trim(m, 0, 0.162, z + 2.695, span + 0.15, 0.121, INK, 0.19)
        m.angles.pop()
        m.poly([(*a, z + 2.741), (*b, z + 2.741), (x, 0.047, z + 3.197)], SLATE, "tile")
    m.poly([(*a, z - 0.121) for a in points[::-1]], SILL, "plain")


def upper(m, w, s):
    k = s["style"]
    z = s["sill"]
    signum = 1 if k in ("soleto", "galego", "rop") else -1
    bay_light(m, signum * (w * 0.5 - 1.518), z + 3.925)
    for u in [1.115, 2.103] if k in ("max", "sukee") else [1.552]:
        win(m, -signum * u, z + 4.017, 0.826, 1.874, 1, 2)
    trim(m, 0, 0.178, z + 6.825, w, 0.107, JET, 0.229)
    trim(m, -w * 0.5 + 0.066, 0.137, z + 3.534, 0.102, 3.168, DARK, 0.208)
    # Flat dormers step up the lane in pairs. Keep them seated into the pitch.
    dz = -0.446 if k == "galego" else 0
    frame(m, (-w * 0.5, 1.311), (w * 0.5, 1.311))
    trim(m, 0, 0.049, z + 7.267 + dz, 3.119, 1.828, WHITE, 2.073)
    for i in (-1, 1):
        win(m, 0.712 * i, z + 7.445 + dz, 1.281, 1.42, 1, 2, WHITE, 0.164)
    trim(m, 0, 0.216, z + 9.02 + dz, 3.278, 0.17, JET, 2.198)
    m.angles.pop()
    if k == "max":
        trim(m, 0, 0.936, z + 4.461, w - 0.088, 0.061, JET, 0.071)
        for x in np.linspace(-w * 0.46, w * 0.46, 28):
            trim(m, x, 0.936, z + 3.634, 0.025, 0.873, JET, 0.031)
    if k in ("max", "soleto"):
        stack(m, -w * 0.413, 5.492, s["ridge"] - 0.266)


def tree_pot(m, x, z):
    trim(m, x, 0.871, z - 0.263, 0.457, 0.763, (157, 89, 55), 0.482)
    trim(m, x, 0.886, z + 0.498, 0.532, 0.106, (186, 111, 61), 0.514)
    trim(m, x, 0.665, z + 0.571, 0.067, 0.816, OAK, 0.067)
    shrub(m, x, 0.639, z + 1.099, 0.445, 0.936)


def stage(m, w, s):
    k = s["style"]
    z = s["sill"]
    u = w * 0.5
    shade, title, letter = {
        "bbq": (NAVY, "K.BAP", WHITE),
        "soleto": (JET, "SOLETO", (215, 160, 141)),
        "pizza": (SCARLET, "PIZZA COTTAGE", WHITE),
        "max": (MOSS, "MAX'S", BRASS),
        "galego": (JET, "GALEGO", WHITE),
        "sukee": (JET, "SUKEE STORE", WHITE),
        "rop": (JET, "Roppongi", JET),
    }[k]
    h = 2.352 if k == "pizza" else 2.714
    band = 0.646 if k == "pizza" else 0.974
    pole = CREAM if k == "bbq" else BRICK if k in ("rop", "galego", "sukee") else shade
    back = 0.82 if k in ("rop", "soleto") else 0.062
    trim(m, 0, 0.207, z + h, w, band, shade, 0.332 + back)
    for i in (-1, 1):
        trim(m, i * (u - 0.106), 0.182, z - 0.302, 0.207, h + 0.308, pole, 0.285 + back)
    trim(m, 0, 0.199, z - 0.382, w, 0.441, GREY, 0.391 + back)
    if k == "pizza":
        sign(m, title, 0, 0.245, z + h + 0.424, 2.996, 0.241, letter)
        sign(
            m,
            "Pizzas - Kebabs - Burgers",
            0,
            0.249,
            z + h + 0.152,
            2.794,
            0.137,
            letter,
        )
        win(m, -0.865, z + 0.079, 0.976, 2.161, 1, 2, SCARLET, 0.211)
        win(m, 0.557, z + 0.348, 1.594, 1.883, 2, 2, SCARLET, 0.215)
        for i in range(3):
            panel(
                m,
                0.026 + i * 0.531,
                0.259,
                z + 0.264,
                0.476,
                0.801,
                (174, 86 + 40 * i, 49),
            )
    elif k == "bbq":
        sign(m, title, 0, 0.264, z + h + 0.601, 2.693, 0.414, WHITE)
        sign(
            m, "Korean BBQ Restaurant", 0, 0.264, z + h + 0.205, w - 0.486, 0.204, WHITE
        )
        win(m, -0.857, z + 0.517, 2.698, 2.068, 1, 1, WHITE, 0.192)
        for x in (1.028, 1.906):
            win(m, x, z + 0.046, 0.774, 2.526, 1, 1, WHITE, 0.189)
        trim(m, 0, 0.132, z + 3.704, w, 0.292, CREAM, 0.146)
        trim(m, 2.416, 0.835, z + h + 0.113, 0.107, 0.718, NAVY, 0.841)
    elif k in ("soleto", "rop"):
        frame(m, (-u, back), (u, back))
        win(m, 0.219, z + 0.071, w - 0.986, 2.554, 4, 1, JET, 0.211)
        if k == "soleto":
            for j in range(3):
                arch(
                    m,
                    -0.413 + 1.084 * j,
                    z + 1.88,
                    0.986,
                    0.504,
                    0.286,
                    JET,
                    GLASS,
                    0.061,
                )
        m.angles.pop()
        if k == "soleto":
            sign(m, title, 0.781, 0.256, z + h + 0.553, 2.378, 0.337, letter)
            sign(
                m,
                "BISTRO TRATTORIA ITALIANA",
                0.781,
                0.256,
                z + h + 0.274,
                2.373,
                0.106,
                letter,
            )
            trim(m, -u + 0.823, 0.024, z - 0.222, 1.112, h + 0.226, JET, 0.934)
            win(m, -u + 0.823, z + 0.176, 0.917, 2.327, 1, 1, JET, 0.114)
            for x in (-1.33, 2.311):
                tree_pot(m, x, z)
            trim(m, 0.792, 0.824, z + 0.039, 1.832, 0.903, MOSS, 0.054)
        else:
            trim(m, 0.859, 0.316, z + h - 0.029, 1.968, 1.126, WHITE, 1.276)
            sign(m, title, 0.859, 0.362, z + h + 0.527, 1.747, 0.286, JET)
            trim(m, -0.865, 0.234, z, 0.125, 1.133, SILL, 0.124)
            trim(m, -0.865, 0.273, z + 1.051, 0.617, 0.369, WHITE, 0.098)
    elif k == "max":
        sign(m, "MAX'S", 0, 0.255, z + h + 0.591, 2.542, 0.515, BRASS)
        sign(m, "BRASSERIE", 0, 0.263, z + h + 0.186, 2.311, 0.156, BRASS)
        trim(m, 0, 0.117, z - 0.275, w, h + 0.329, (68, 75, 77), 0.181)
        win(m, -0.836, z + 0.595, 3.799, 1.976, 2, 2, DARK, 0.199)
        win(m, 1.881, z + 0.13, 1.324, 2.473, 1, 2, DARK, 0.198)
        for x in (-2.784, 2.765):
            trim(m, x, 0.258, z + 0.011, 0.05, h - 0.047, BRASS, 0.084)
            shrub(m, x, 0.407, z + 1.674, 0.274, 0.418)
        sign(m, "MAX'S", -0.836, 0.29, z + 1.424, 1.869, 0.274, BRASS)
    else:
        win(m, 0, z + 0.097, w - 0.39, h - 0.186, 4, 1, JET, 0.223)
        for u in (-1.852, 0.651) if k == "galego" else (1.805,):
            trim(m, u, 0.278, z + 0.377, 0.944, 0.082, JET, 0.059)
            trim(m, u + 0.288, 0.282, z + 0.797, 0.037, 0.646, GREY, 0.074)
            trim(m, u, 0.275, z + 2.087, 1.001, 0.074, JET, 0.062)
        if k == "galego":
            for i, ch in enumerate(title):
                sign(
                    m,
                    ch,
                    -1.412 + i * 0.411,
                    0.267,
                    z + h + 0.547,
                    0.399,
                    0.427,
                    (WHITE, WHITE, WHITE, BRASS, SCARLET, SCARLET)[i],
                )
            for j, c in enumerate(((43, 107, 64), SCARLET)):
                panel(m, 1.291 + j * 0.312, 0.258, z + h + 0.092, 0.314, 0.804, c)
        else:
            panel(m, -0.415, 0.249, z + h + 0.055, w - 0.963, 0.887, SCARLET)
            sign(m, title, -0.415, 0.272, z + h + 0.599, w - 1.271, 0.35, WHITE)
            sign(m, "Oriental Foods", 0.378, 0.273, z + h + 0.232, 1.976, 0.187, WHITE)
            for j in range(3):
                for row in range(2):
                    panel(
                        m,
                        -1.801 + j * 1.184,
                        0.249,
                        z + 0.257 + row * 0.551,
                        1.034,
                        0.497,
                        (127 + 22 * j, 59 + 38 * row, 66),
                    )
                m.poly(
                    [
                        (
                            -1.801 + j * 1.184 + 0.219 * np.cos(a),
                            -0.255,
                            z + 2.121 + 0.258 * np.sin(a),
                        )
                        for a in np.arange(12) * np.pi / 6
                    ],
                    (124, 43, 44),
                    "plain",
                )
    for x, datum, d in s.get("paving", []):
        trim(m, x, d, datum - 0.226, 0.127, 1.225, JET, 0.141)
        trim(m, x, d + 0.011, datum + 0.926, 0.161, 0.077, DARK, 0.169)


def build(m, key):
    s = STUDY[key]["design"]
    w, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    x, y, r, t = p.bounds
    k = s["style"]
    g = s["ground"]
    z = s["sill"]
    frame(m, s["a"], s["b"])
    if k == "pizza":
        zone(
            m,
            p,
            (x - 0.05, y - 0.021, r + 0.05, 5.777),
            g - 0.812,
            g + 2.941,
            g + 3.31,
            CREAM,
            "paint",
            1,
        )
        zone(
            m,
            p,
            (x - 0.05, 5.777, r + 0.05, t + 0.025),
            g - 0.721,
            g + 5.667,
            s["ridge"],
            CREAM,
            "paint",
            1,
        )
    else:
        cut = 10.067 if k in ("sukee", "galego", "rop") else 11.512
        back = 0.783 if k in ("rop", "soleto") else 0
        zone(
            m,
            p,
            (x - 0.104, back - 0.008, r + 0.092, cut),
            g - 0.837,
            z + 3.627,
            z + 3.629,
            CREAM,
            "paint",
            1,
        )
        zone(
            m,
            p,
            (x - 0.094, y - 0.034, r + 0.054, cut),
            z + 3.525,
            z + 6.867,
            s["ridge"],
            CREAM,
            "paint",
            1,
        )
        drop = {"max": 20.146, "galego": 18.382}.get(k, t + 0.023)
        zone(
            m,
            p,
            (x - 0.027, cut, r + 0.041, drop),
            g - 0.867,
            g + 6.019,
            g + 7.251,
            BRICK,
            "brick",
            0,
        )
        if drop < t:
            zone(
                m,
                p,
                (x - 0.048, drop, r + 0.023, t + 0.019),
                g - 0.981,
                g + 3.057,
                g + 3.873,
                BRICK,
                "brick",
                1,
            )
        upper(m, w, s)
    stage(m, w, s)
    m.angles.pop()
