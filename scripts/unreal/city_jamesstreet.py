"""Three James Street plots with separate porch, yard and rear wing levels."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swift import DARK, WHITE, locality
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/jamesstreet.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


BUFF = (185, 146, 93)
RED = (150, 76, 49)
CLAY = (139, 71, 51)
SAND = (197, 178, 132)
ALLOY = (153, 156, 154)
IVORY = (204, 202, 193)
GLASS = (62, 74, 84)
SLATE = (72, 71, 65)
ASH = (146, 138, 119)
DARKRED = (117, 61, 47)


TEAL = (47, 106, 97)
COPPER = (87, 143, 130)
BOARD = (92, 80, 71)
NAVY = (43, 75, 128)


def blockers():
    out = []
    for s in STUDY.values():
        _, cen, ax = locality(s["design"])
        if s["design"]["style"] == "church":
            items = [(x, 1.422, 0.207) for x in (-4.493, 0.564, 5.813)] + [
                (-6.274, 1.954, 0.543)
            ]
        elif s["design"]["style"] == "centre":
            items = [
                (x, 2.581, 0.142) for x in (-6.987, -4.918, 0.557, 2.841, 5.16, 7.228)
            ] + [(x, 1.319, 0.196) for x in np.arange(3.643, 5.223, 0.328)]
        else:
            continue
        out.extend([(*(cen + ax @ np.array([x, -d])), r) for x, d, r in items])
    return out


def chapel(m, p):
    zone(m, p, (-10, -1, 8, 21), 3.714, 7.318, 7.318, SAND)
    ridge = -5.659
    # The ridge rises from the flat annex at close to two metres per metre.
    for side in (-1, 1):
        x = ridge + side * 4.838
        plate = [
            (ridge, 5.714, 15.267),
            (ridge, 19.234, 15.267),
            (x, 19.234, 6.172),
            (x, 5.714, 6.172),
        ]
        m.poly(plate if side < 0 else plate[::-1], COPPER, "paint")
        for y in np.linspace(5.683, 19.231, 20):
            rod(m, (ridge, y, 15.274), (x, y, 6.172), 0.044, TEAL)
        rod(m, (ridge, 5.53, 15.308), (x, 5.53, 6.132), 0.171, WHITE, 8)
        rod(m, (ridge, 19.226, 15.308), (x, 19.226, 6.132), 0.123, IVORY, 8)
    for y in (5.734, 19.159):
        pts = [(ridge - 4.81, y, 6.16), (ridge + 4.81, y, 6.16), (ridge, y, 15.267)]
        m.poly(pts if y < 10 else pts[::-1], GLASS, "glass")
    for j in range(-5, 6):
        dz = 8.096 - 1.376 * abs(j)
        trim(m, ridge + 0.731 * j, -5.613, 6.783, 0.071, dz, IVORY, 0.132)
    for z in (8.12, 10.207, 12.29):
        trim(m, ridge, -5.603, z, 1.024 * (15.18 - z), 0.098, IVORY, 0.217)
    trim(m, ridge, -5.427, 7.018, 0.252, 7.034, TEAL, 0.317)
    trim(m, ridge, -5.427, 11.933, 3.611, 0.238, TEAL, 0.317)
    trim(m, 1.231, 1.782, 6.828, 10.095, 0.519, WHITE, 2.091)
    sign(m, "James Street Church", 1.654, 1.811, 7.09, 5.826, 0.347, SLATE)
    for x in (-4.493, 0.564, 5.813):
        trim(m, x, 1.528, 4.031, 0.165, 2.925, IVORY, 0.196)
    win(m, 0.474, 4.517, 2.471, 2.14, 2, 1, WHITE, 0.169, GLASS)
    win(m, 3.804, 5.246, 2.374, 1.343, 3, 2, WHITE, 0.168, GLASS)
    trim(m, -2.076, 0.131, 5.137, 1.471, 1.179, BOARD, 0.168)
    shrub(m, -6.274, 1.954, 4.203, 0.684, 1.514)
    trim(m, -5.158, 2.076, 4.508, 1.389, 0.863, WHITE, 0.092)
    for x in (-5.764, -4.552):
        trim(m, x, 2.067, 4.073, 0.071, 1.367, IVORY, 0.097)
    # Side buttresses interrupt the low dark masonry wall.
    for y in np.linspace(6.092, 18.679, 6):
        a = (-9.855, y, 4.213)
        b = (-9.871, y, 6.336)
        c = (-10.486, y, 4.217)
        for shift in (-0.094, 0.094):
            m.poly(
                [
                    (u, v + shift, z)
                    for u, v, z in ((a, b, c) if shift < 0 else (c, b, a))
                ],
                WHITE,
                "paint",
            )
        m.poly(
            [
                (-10.486, y - 0.094, 4.217),
                (-10.486, y + 0.094, 4.217),
                (-9.871, y + 0.094, 6.336),
                (-9.871, y - 0.094, 6.336),
            ],
            IVORY,
            "paint",
        )
    m.box(-9.362, 12.411, 4.169, 1.046, 13.281, 1.991, BOARD, "brick")
    # Front parking notice with blue header.
    trim(m, -6.351, 1.937, 4.02, 0.076, 2.931, ALLOY, 0.082)
    trim(m, -6.351, 1.979, 6.207, 0.782, 0.747, IVORY, 0.117)
    trim(m, -6.351, 2.005, 6.521, 0.751, 0.401, NAVY, 0.059)
    sign(m, "P", -6.351, 2.044, 6.724, 0.251, 0.328, WHITE)


def centre(m, p):
    zone(m, p, (-8, -1, 8, 16), 3.751, 7.261, 7.261, IVORY, "paint")
    zone(
        m,
        p.difference(sh.box(-8, 9.24, 2.244, 17)),
        (-8, -1, 8, 16),
        7.253,
        9.917,
        9.917,
        WHITE,
        "paint",
    )
    trim(m, 0, 0.128, 9.866, 14.836, 0.113, SLATE, 0.197)
    for x, w in ((-0.231, 2.411), (5.138, 4.403)):
        trim(m, x, 0.087, 4.523, w, 5.347, BOARD, 0.134)
        for z in np.arange(4.626, 9.794, 0.236):
            trim(m, x, 0.102, z, w, 0.029, SLATE, 0.067)
    for x, w, cols in (
        (-5.812, 1.259, 2),
        (-3.082, 0.798, 1),
        (-0.326, 1.183, 2),
        (4.315, 2.519, 3),
    ):
        win(m, x, 7.894, w, 1.32, cols, 1, WHITE, 0.184, GLASS)
    for x, w, cols in ((-5.858, 1.839, 2), (-2.759, 2.36, 3), (3.893, 5.61, 6)):
        win(m, x, 5.218, w, 1.484, cols, 1, WHITE, 0.191, GLASS)
        trim(m, x, 0.208, 6.427, w, 0.051, WHITE, 0.054)
    win(m, 0.146, 4.449, 1.711, 2.147, 2, 1, WHITE, 0.174, GLASS)
    trim(m, 0.146, 0.219, 4.406, 1.653, 0.72, IVORY, 0.141)
    trim(m, 4.498, 0.157, 6.975, 2.616, 0.741, WHITE, 0.146)
    for j in range(3):
        trim(m, 4.115, 0.203, 7.184 + 0.149 * j, 1.31 + 0.107 * j, 0.057, NAVY, 0.092)
    trim(m, 5.245, 0.203, 7.109, 0.529, 0.41, (168, 98, 61), 0.09)
    sign(m, "clear", 1.968, 0.176, 7.519, 1.592, 0.342, NAVY)
    sign(m, "JAMES STREET CENTRE", -4.019, 0.153, 7.393, 3.922, 0.238, SLATE)
    for x in (-6.987, -4.918, 0.557, 2.841, 5.16, 7.228):
        rod(m, (x, -2.581, 4.023), (x, -2.581, 5.052), 0.079, DARK)
    for x in (3.757, 4.262, 4.767):
        for y in (-0.908, -1.594):
            rod(m, (x, y, 4.015), (x, y, 5.083), 0.031, ALLOY)
        rod(m, (x, -0.908, 5.083), (x, -1.594, 5.083), 0.031, ALLOY)


def yard(m, p):
    # The clear yard opposite James Street Centre is part of the surveyed
    # parcel. Keep this at lane level below the roller shutter.
    zone(m, p, (-17, -1, -10.091, 3.927), 4.074, 4.463, 4.463, ASH, "plain")
    zone(m, p, (-7.825, -1, 9, 11), 3.631, 10.539, 12.673, IVORY, "paint", 1)
    zone(m, p, (-17, 3.927, -7.825, 9), 3.538, 7.934, 7.934, SAND)
    zone(m, p, (-10.091, -1, -7.825, 3.927), 3.556, 7.936, 7.936, SAND)
    for x in (-4.821, -1.129, 2.571, 5.919):
        win(m, x, 8.329, 1.468, 1.373, 2, 2, WHITE, 0.176, GLASS)
        win(m, x, 5.21, 1.738, 1.981, 2, 1, WHITE, 0.176, GLASS)
    trim(m, 0, 0.187, 7.331, 12.333, 0.414, BOARD, 0.206)
    frame(m, (-16.74, 8.17), (-16.74, 3.987))
    trim(m, 0, 0.232, 4.317, 3.45, 2.926, ALLOY, 0.316)
    for z in np.arange(4.448, 7.202, 0.171):
        trim(m, 0, 0.254, z, 3.452, 0.044, SLATE, 0.061)
    trim(m, 0, 0.564, 7.283, 3.872, 0.172, IVORY, 0.683)
    m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    {"church": chapel, "centre": centre, "corner": yard}[s["style"]](m, p)
    m.angles.pop()
