"""Mayflower Halls B and C. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swift import (
    DARK,
    WHITE,
    locality,
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/mayhalls.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


STONE = (133, 129, 115)


NAVY = (31, 48, 71)
GILT = (194, 135, 50)
PLASTER = (210, 207, 196)
SMOKE = (54, 65, 77)
ALLOY = (154, 160, 156)


def blockers():
    return []


def slab(m, p, x, y, x2, y2, z, c=PLASTER, lo=2.1):
    zone(m, p, (x, y, x2, y2), lo, z, z, c, "paint")


def rail(m, x0, x1, d, z):
    for x in np.linspace(x0, x1, round((x1 - x0) / 1.33) + 1):
        trim(m, x, d, z, 0.087, 1.025, ALLOY, 0.091)
    for h in (0.257, 0.605, 0.983):
        rod(m, (x0, -d, z + h), (x1, -d, z + h), 0.034, NAVY)


BUFF = (171, 151, 116)
PEARL = (219, 219, 213)
SKIN = (
    (119, 119, 123),
    (132, 135, 143),
    (151, 151, 154),
    (133, 135, 139),
    (112, 116, 123),
)
CRIMSON = (154, 40, 40)
TEAL = (29, 147, 176)
GLASS = (52, 65, 73)
TRIM = (54, 53, 58)


def towerface(m, a, b, top, street=True, colour=TEAL, base=15.111):
    span = frame(m, a, b)
    cols = round(span / 2.751)
    floors = max(1, round((top - base) / 2.963))
    pitch = (top - 0.571 - base) / floors
    bay = span / cols
    for j in range(cols):
        x = (j + 0.5) * bay - span * 0.5
        if j % 2 == 0 and base > 13:
            win(m, x, 12.977, min(2.362, bay - 0.174), 1.066, 2, 1, TRIM, 0.181, GLASS)
        shaft = j in (2, cols - 1) and cols > 3 and street and base > 13
        if shaft:
            trim(
                m, x, 0.482, base + 0.927, bay - 0.142, top - base - 1.297, TRIM, 0.574
            )
        for i in range(floors):
            z = base + i * pitch
            for u in (-0.25, 0.25):
                k = (3 * i + 5 * j + i * j + round(6 * u)) % len(SKIN)
                trim(
                    m,
                    x + u * bay,
                    0.091,
                    z,
                    bay * 0.5 - 0.014,
                    pitch - 0.013,
                    SKIN[k] if street else PEARL,
                    0.157,
                )
                if street:
                    trim(
                        m,
                        x + u * bay,
                        0.109,
                        z,
                        bay * 0.5 - 0.014,
                        pitch * 0.296,
                        SKIN[(k + 2) % 5],
                        0.041,
                    )
            framed = (j * 3 + i * 5) % 11 == 4 and not shaft
            d = 0.632 if shaft else 0.253 if framed else 0.142
            h = pitch * 0.637
            w = bay * 0.731 if shaft else bay * 0.554
            if framed:
                trim(m, x, 0.187, z + 0.279, w + 0.388, h + 0.346, colour, 0.219)
                for u in (-1, 1):
                    trim(
                        m,
                        x + u * (w * 0.5 + 0.127),
                        0.534,
                        z + 0.281,
                        0.126,
                        h + 0.325,
                        colour,
                        0.403,
                    )
                for h0 in (0.239, 0.443 + h):
                    trim(m, x, 0.548, z + h0, w + 0.372, 0.153, colour, 0.445)
            win(m, x, z + 0.445, w, h, 2 if shaft else 1, 2, TRIM, d, GLASS)
    trim(m, 0, 0.189, top - 0.263, span + 0.137, 0.271, PEARL, 0.265)
    m.angles.pop()


def entry(m, x, d, z, b):
    c = TEAL if b else CRIMSON
    trim(m, x, d + 0.239, z - 0.122, 4.211, 3.237, c, 0.358)
    win(m, x, z + 0.127, 3.632, 2.678, 4, 1, TRIM, d + 0.361, GLASS)
    trim(m, x, d + 1.321, z + 3.035, 4.678, 0.129, ALLOY, 1.532)
    for u in np.linspace(x - 2.161, x + 2.161, 5):
        trim(m, u, d + 1.373, z + 3.097, 0.071, 0.116, SMOKE, 1.597)
    sign(
        m,
        "B" if b else "C",
        x + (-2.612 if b else 2.544),
        d + 0.353,
        z + 1.687,
        0.519,
        0.694,
        WHITE,
    )
    if b:
        trim(m, x - 2.758, d + 0.245, z - 0.143, 1.328, 3.376, c, 0.327)
    else:
        trim(m, x - 3.289, d + 0.562, z - 0.111, 0.736, 1.478, c, 0.302)
        for u in (x - 2.661, x + 3.053):
            trim(m, u, d + 0.283, z + 2.156, 0.292, 0.291, WHITE, 0.315)
        for i in range(4):
            shrub(m, x + 3.672 + i * 0.563, d + 0.317, z - 0.084, 0.481, 1.119)


def tower(m, p):
    q = list(p.exterior.coords)
    zone(m, p, (-24, -1, 26, 41), 6.147, 15.197, 15.197, BUFF, "brick")
    for a, b, r, t, h in [
        (-24, -1, -15.301, 10.481, 42.942),
        (-15.301, -1, -10.464, 8.091, 48.038),
        (-10.464, -1, 26, 8.091, 53.381),
        (-15.301, 8.091, -10.464, 10.481, 53.381),
        (-23, 10.481, -10.464, 25.814, 53.371),
        (-10.464, 8.091, 26, 25.814, 53.381),
        (-24, 25.814, 26, 41, 47.953),
    ]:
        slab(m, p, a, b, r, t, h, PEARL, 15.097)
    towerface(m, q[4], (-15.277, 0), 42.942, base=10.065)
    towerface(m, (-15.277, 0), (-10.44, 0), 48.038, base=10.065)
    towerface(m, (-10.44, 0), q[6], 53.381)
    towerface(m, q[11], q[12], 53.372, False)
    frame(m, q[3], q[4])
    trim(m, 0, 0.134, 8.417, 10.326, 34.523, BUFF, 0.211, "brick")
    m.angles.pop()

    towerface(m, q[6], q[7], 53.381)
    towerface(m, q[10], q[11], 53.381)
    # The two short returns fall one step towards Commercial Road.
    for i, j in ((0, 1), (13, 14)):
        a, b = np.array(q[i]), np.array(q[j])
        join = a + (b - a) * ((25.814 - a[1]) / (b[1] - a[1]))
        for u, v in ((a, join), (join, b)):
            towerface(m, u, v, 53.381 if u[1] + v[1] < 51.628 else 47.953, i == 0)
    towerface(m, q[14], q[15], 47.953, False)
    towerface(m, q[18], q[0], 47.953, False)
    # Blue entrance facing the court.
    frame(m, q[13], q[14])
    entry(m, 4.116, 0.148, 11.336, True)
    rail(m, -2.114, 2.177, 1.884, 11.312)
    m.angles.pop()
    # Street plinth, columns and perforated gates.
    trim(m, 1.252, 0.136, 6.576, 14.776, 5.264, TRIM, 0.211)
    for u in (-19.753, -15.028, -9.679, -6.976):
        win(m, u, 8.682, 1.152, 1.081, 1, 1, TRIM, 0.162, GLASS)
    for u in np.linspace(-5.787, 8.26, 5):
        rod(m, (u, -0.391, 6.743), (u, -0.391, 11.973), 0.241, STONE, 10)
    for u in np.linspace(-5.574, 8.047, 52):
        if np.sin(u * 4.91) > 0.362:
            trim(
                m,
                u,
                0.283,
                9.825 + 0.335 * np.cos(u * 4.918),
                0.073,
                0.191,
                GILT,
                0.171,
            )
    for u in (11.295, 16.923, 20.087):
        win(m, u, 10.468, 1.149, 1.332, 2, 1, TRIM, 0.176, GLASS)
    for x in np.linspace(3.411, 15.523, 7):
        rod(m, (x, -0.962, 8.451), (x, -0.962, 9.939), 0.062, TRIM)


def courtyard(m, p):
    q = list(p.exterior.coords)
    zone(m, p, (-22, -2, 23, 17), 8.114, 15.193, 15.193, BUFF, "brick")
    slab(m, p, -22, -2, 23, 17, 37.489, PEARL, 15.139)
    # Outside cladding is patchwork. The courtyard switches to red vertical accents.
    towerface(m, q[4], q[5], 37.489)
    towerface(m, q[0], q[1], 37.489)
    towerface(m, q[5], q[6], 37.489)
    towerface(m, q[13], q[0], 37.489, False)
    for i, j, count in ((6, 7, 1), (8, 9, 4), (10, 11, 3), (12, 13, 5)):
        w = frame(m, q[i], q[j])
        pitch = w / count
        for k in range(count):
            x = (k + 0.5) * pitch - w * 0.5
            for level in range(8):
                z = 15.217 + level * 2.738
                accent = (k + level // 2) % 3 == 0
                trim(
                    m,
                    x,
                    0.079,
                    z,
                    1.471,
                    2.691,
                    CRIMSON if accent else (111, 112, 110),
                    0.115,
                )
                if accent:
                    trim(m, x - 0.673, 0.113, z, 0.443, 2.697, CRIMSON, 0.121)
                win(m, x + 0.092, z + 0.911, 1.113, 1.539, 1, 1, TRIM, 0.174, GLASS)
                trim(m, x + 0.174, 0.185, z + 0.367, 0.224, 0.079, DARK, 0.112)
            if i != 10:
                win(m, x, 12.617, 1.679, 1.627, 2, 1, TRIM, 0.192, GLASS)
        if i == 10:
            entry(m, -0.297, 0.141, 12.077, False)
        m.angles.pop()
    # Route through the courtyard between planted beds.
    for x, d, w in (
        (7.797, 3.543, 4.283),
        (10.314, 8.811, 6.568),
        (-4.469, 4.381, 2.721),
    ):
        trim(m, x, d, 11.204, w, 1.213, BUFF, 1.378, "brick")
        trim(m, x, d + 0.031, 12.376, w + 0.114, 0.124, STONE, 1.442)
        for j, u in enumerate(
            np.linspace(
                x - w * 0.5 + 0.316, x + w * 0.5 - 0.316, max(3, round(w / 0.676))
            )
        ):
            shrub(m, u, d - 0.691, 12.441, 0.342, 0.413 + 0.167 * np.sin(3.294 * j))
    trim(m, 5.273, 3.831, 11.375, 0.085, 4.222, TRIM, 0.073)
    trim(m, 5.273, 4.146, 15.551, 0.621, 0.097, ALLOY, 0.625)
    for i in range(3):
        x = -3.87 + 0.882 * i
        for u in (-0.34, 0.34):
            rod(m, (x + u, -2.271, 11.848), (x + u, -2.271, 12.835), 0.037, ALLOY)
        rod(m, (x - 0.34, -2.271, 12.835), (x + 0.34, -2.271, 12.835), 0.038, ALLOY)


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    if s["style"] == "tower":
        tower(m, p)
    else:
        courtyard(m, p)
    m.angles.pop()
