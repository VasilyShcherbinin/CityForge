"""Peartree Road and Peartree Avenue, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden
from city_manor import shrub
from city_obelisk import BLUE, OAK, PAINT, gable, hipped, quoins, stack
from city_swift import (
    BRICK,
    DARK,
    GREY,
    INK,
    SILL,
    SLATE,
    WHITE,
    bay,
    entrance,
    locality,
    rooflet,
)
from old_high import arch
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/peartree.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def plants(s):
    z = s["ground"] - 0.217
    n = s["number"]
    if n == "A11":
        yield 2.79, 2.792, z + 1.717, 1.543, 3.451
    if n == "R17":
        yield 2.695, 0.997, z, 0.395, 0.964
    if n == "R8":
        yield 1.254, 1.536, z, 1.019, 2.327
    if n == "R14":
        yield 1.288, 1.479, z, 0.501, 1.372
        yield 1.368, 0.714, z, 0.311, 3.819
        yield 1.303, 0.987, z + 2.523, 0.351, 1.916
    if s["boundary"] == "hedge" and "wall" in s:
        x, b, d = s["wall"]
        for j in range(4):
            yield x + b * (j - 1.5) * 0.246, d - 0.543, z, 0.486, 1.278 - 0.104 * j


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _w, cen, ax = locality(s)
        for x, d, z, r, h in plants(s):
            result.append([*(cen + ax @ np.array([x, -d])), r])
        if "wall" not in s:
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def surrounds(m, s):
    z = s["ground"]
    if "wall" in s:
        x, b, d = s["wall"]
        if s["boundary"] == "fence":
            trim(m, x, d, z - 0.628, b, 2.321, OAK, 0.151)
            for v in (-0.483, 0.483):
                trim(
                    m,
                    x + v * b,
                    d + 0.086,
                    z - 0.663,
                    0.269,
                    2.519,
                    BRICK,
                    0.281,
                    "brick",
                )
            for j in range(21):
                trim(
                    m,
                    x + b * (j - 10) * 0.045,
                    d + 0.021,
                    z + 0.224,
                    0.022,
                    1.404,
                    (74, 56, 38),
                    0.039,
                )
            trim(m, x, d + 0.042, z + 0.133, b, 0.112, DARK, 0.094)
        else:
            garden(m, s)
        if s["number"] == "R14":
            # No entry plate at the lane junction, just inside the garden wall.
            u = x + 0.877
            v = d + 0.118
            trim(m, u, v, z - 0.608, 0.062, 3.731, GREY, 0.074)
            for c, r, offset in ((WHITE, 0.351, 0.018), ((177, 39, 25), 0.326, 0.032)):
                m.poly(
                    [
                        (u + r * np.cos(t), -v - offset, z + 2.878 + r * np.sin(t))
                        for t in np.arange(16) * np.pi / 8
                    ],
                    c,
                    "paint",
                )
            panel(m, u, v + 0.041, z + 2.817, 0.488, 0.112, WHITE)
            trim(m, u, v + 0.057, z + 1.985, 0.453, 0.465, BLUE, 0.134)
            for j in range(4):
                panel(
                    m,
                    u,
                    v + 0.065,
                    z + 2.073 + 0.089 * j,
                    0.207 + 0.119 * (j % 2),
                    0.021,
                    WHITE,
                )
    if s["number"] == "A11":
        trim(m, 2.79, 2.907, z - 0.361, 0.266, 2.674, OAK, 0.231)
    for args in plants(s):
        shrub(m, *args)


def road(m, s, w, c):
    n = s["number"]
    kind = s["style"]
    d = s["door"]
    z = s["ground"]
    e = s["eave"]
    h = e - z
    x = -d * w * 0.182
    u = d * (w * 0.5 - 1.061)
    if kind in ("bow", "oriel"):
        if n == "R6":
            x = 0
        bay(m, x, z, 1.797 if n == "R6" else 2.429, "square", h, WHITE, d)
        win(m, x, e - 2.112, 1.177, 1.479, 1, 2)
        if n == "R5":
            quoins(m, w * 0.5 - 0.211, z, h)
        if n == "R3":
            quoins(m, u + 0.713, z, 2.782)
            trim(m, u, 0.09, e - 2.138, 1.296, 1.731, WHITE, 0.131)
            quoins(m, u - 0.668, z, 2.782)
    elif kind == "arch":
        win(m, x, z + 0.862, 1.299, 1.585, 1, 2)
        win(m, x, e - 2.034, 1.114, 1.47, 1, 2)
        for y in (z + 2.534, e - 0.483):
            trim(m, x, 0.182, y, 1.462, 0.191, INK if n == "R9" else SILL, 0.207)
        for a in np.arange(-w * 0.5 + 0.118, w * 0.5, 0.333):
            trim(m, a, 0.189, e - 0.295, 0.112, 0.156, SILL, 0.214)
        if n == "R9":
            trim(m, 0, 0.054, z + 3.174, w, 0.143, (122, 91, 73), 0.062)

    elif kind == "stepped":
        win(m, 0.095, z + 0.907, 1.698, 1.23, 2, 2)
        gable(m, -0.041, 0.167, e - 0.207, 3.418, 1.344, WHITE)
        win(m, -0.011, e - 1.934, 1.533, 1.372)
        trim(m, -0.01, 0.186, z + 2.393, 1.582, 0.963, OAK, 0.2)
        frame(m, (2.22, -1.479), (4.48, -1.479))
        entrance(m, 0, z + 0.093, 0.93, OAK, False)
        win(m, 0, e - 1.931, 0.968, 1.273)
        m.angles.pop()
        return
    else:
        win(m, x, z + 0.791, 2.075 if kind == "house" else 1.663, 1.346, 3, 1)
        win(m, x, e - 1.768, 1.667, 1.271, 2, 1)
        if n == "R2":
            for a in (x - 1.168, x + 1.168):
                trim(m, a, 0.171, z + 0.19, 0.264, 1.82, OAK, 0.131)
        if n == "R17":
            for j in range(8):
                trim(m, 0, 0.069, z + 0.457 + j * 0.606, w, 0.042, SILL, 0.089)
                for a in np.arange(-w / 2 + 0.125 + 0.46 * (j % 2), w / 2, 0.979):
                    trim(m, a, 0.08, z + 0.48 + j * 0.606, 0.043, 0.586, SILL, 0.081)
    trim(m, 0, 0.148, e - 0.132, w, 0.141, SLATE, 0.161)
    if n == "R6":
        trim(m, 0, 0.117, z + 2.956, w, 0.071, SILL, 0.124)
        frame(m, (-w / 2, 4.432), (-w / 2, 0.316))
        entrance(m, 0, z + 0.083, 0.932, DARK, False)
        m.angles.pop()
        return
    if n != "R5":
        win(
            m,
            u,
            e - (1.988 if kind in ("bow", "arch") else 1.714),
            0.694 if kind == "arch" else 1.113,
            1.297,
            1 if kind == "arch" else 2,
            2,
        )
    curved = kind in ("arch", "bow")
    door = {
        "R5": (111, 146, 129),
        "R16": BLUE,
        "R18": BLUE,
        "R3": OAK,
        "R4": DARK,
        "R9": OAK,
    }.get(n, WHITE)
    entrance(m, u, z + 0.096, 0.912, door, curved)
    if curved and n == "R9":
        arch(m, u, z + 2.211, 1.117, 0.495, 0.153, INK, SLATE, 0.232)
    if not curved:
        trim(m, u, 0.758, z + 2.341, 1.652, 0.143, SILL, 0.826)


def avenue(m, s, w, c):
    n = s["number"]
    kind = s["style"]
    d = s["door"]
    z = s["ground"]
    e = s["eave"]
    h = e - z
    offset = n in ("A10", "A12", "A14", "A16", "A13", "A17", "A19")
    x = 0 if offset else -d * w * 0.184
    u = 0 if offset else d * (w * 0.5 - 1.427)
    width = 2.977 if offset else 3.124
    if kind == "tudor":
        if n == "A2":
            trim(m, -4.103, -1.238, z - 0.346, 1.675, 2.617, SILL, 0.182)
            for j in range(10):
                trim(
                    m,
                    -4.103,
                    -1.176,
                    z + 0.142 + 0.22 * j,
                    1.629,
                    0.032,
                    (150, 152, 154),
                    0.091,
                )
        trim(m, x, 0.616, z - 0.648, width, h + 0.648, WHITE, 0.686)
        for j in range(2):
            win(m, x, z + 0.816 + j * (h - 2.916), 2.618, 1.623, 4, 2, WHITE, 0.76)
        trim(m, x, 0.68, z - 0.482, width, 0.995, BRICK, 0.141, "brick")
        gable(m, x, 0.874, e - 0.26, 3.769, 1.734, WHITE)
        for a in range(-2, 3):
            trim(
                m,
                x + a * 0.686,
                0.946,
                e - 0.238,
                0.104,
                1.479 - abs(a) * 0.587,
                INK,
                0.121,
            )
            trim(m, x + a * 0.686, 0.679, z + 2.469, 0.086, h - 4.716, INK, 0.124)
        for a in (-1.47, 1.47):
            trim(m, x + a, 0.746, z + 0.249, 0.129, h - 0.414, INK, 0.153)
        trim(m, x, 0.911, e - 0.313, width + 0.224, 0.123, INK, 0.234)
    else:
        accent = WHITE if n not in ("A5", "A7", "A15", "A17") else BRICK
        bay(m, x, z, width, "double", h - 0.062, accent, d)
        if kind in ("apex", "villa"):
            gable(
                m,
                x,
                0.834,
                e - 0.249,
                width + 0.437,
                1.397,
                BRICK if n == "A15" else WHITE,
            )
        if kind == "hip" or n == "A15":
            trim(
                m,
                x,
                0.686,
                z + 2.478,
                width * 0.633,
                h - 4.792,
                (149, 75, 53),
                0.141,
                "tile",
            )
            for j in range(1, 5):
                trim(
                    m,
                    x,
                    0.708,
                    z + 2.478 + (h - 4.792) * j / 5,
                    width * 0.638,
                    0.043,
                    (114, 61, 47),
                    0.061,
                )
    if n in ("A11", "A21", "A23"):
        trim(
            m,
            0,
            0.063,
            z - 0.631,
            w,
            1.322 if n != "A11" else 3.397,
            BRICK,
            0.085,
            "brick",
        )
    if offset:
        return_x = (3.781 if w > 4.35 else 3.08) * d
        face = 0.786 if n in ("A10", "A12", "A14", "A16") else 0.798
        frame(m, (return_x - 0.918, face), (return_x + 0.918, face))
    col = DARK if n in ("A10", "A12") else BLUE if n == "A23" else WHITE
    entrance(
        m,
        u,
        z + 0.124,
        0.955,
        col,
        kind == "villa" or n in ("A11", "A15", "A17", "A19"),
    )
    if n in ("A11", "A21", "A23", "A2", "A4", "A6", "A10", "A12"):
        for sign in (-1, 1):
            win(m, u + 0.726 * sign, z + 0.23, 0.251, 1.902, 1, 1)
    if kind == "apex" and n != "A15" or kind == "tudor":
        rooflet(m, u, z + 2.411, 2.03, 0.847, 0.495, BRICK)
    win(m, u, e - 2.063, 1.276, 1.434, 2, 2)
    if offset:
        m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    n = s["number"]
    kind = s["style"]
    z = s["ground"]
    split = s["split"]
    eave = s["eave"]
    ridge = s["ridge"]
    c = {
        **PAINT,
        "light": WHITE,
        "stone": (179, 169, 152),
        "cream": (226, 210, 170),
        "sage": (174, 188, 183),
    }[s["colour"]]
    role = "brick" if s["colour"] == "red" else "paint"
    frame(m, s["a"], s["b"])
    if split >= t - 0.17:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)
    if kind == "hip":
        # Each pair shares one hip. Run the inner ridge to the parcel boundary.
        if n in ("A17", "A21"):
            bounds = (x - 0.027, y - 0.006, r + 6.93, split)
        if n in ("A19", "A23"):
            bounds = (x - 6.93, y - 0.006, r + 0.017, split)
        hipped(m, p, bounds, z - 0.784, eave, ridge, c, role)
    elif kind == "villa":
        # A taller pitched street range and a separate ridge running back above the wing.
        zone(
            m,
            p,
            (x - 0.027, y - 0.006, r + 0.017, 8.347),
            z - 0.789,
            eave,
            ridge,
            c,
            role,
            1,
        )
        zone(
            m,
            p,
            (x - 0.027, 8.347, r + 0.017, split),
            z - 0.789,
            eave,
            ridge - 0.292,
            c,
            role,
            0,
        )
    else:
        zone(m, p, bounds, z - 0.789, eave, ridge, c, role, 1)
    if split < t:
        back = 11.831 if n == "R2" else t + 0.041
        zone(
            m,
            p,
            (x - 0.034, split, r + 0.041, back),
            z - 0.734,
            s["rear"] - 0.387,
            s["rear"],
            c,
            role,
            0,
        )
        if n == "R2":
            zone(
                m,
                p,
                (x - 0.034, back, r + 0.041, t + 0.041),
                z - 0.731,
                z + 2.26,
                z + 2.753,
                c,
                role,
                0,
            )
    if n[0] == "R":
        road(m, s, w, c)
        if n == "R14":
            a, b = q[1], q[2]
            frame(m, a, b)
            win(m, -2.673, eave - 1.741, 0.676, 1.248)
            m.angles.pop()
    else:
        avenue(m, s, w, c)
    if n in (
        "R3",
        "R4",
        "R7",
        "R9",
        "R11",
        "R13",
        "R15",
        "R17",
        "A5",
        "A7",
        "A19",
        "A21",
    ):
        stack(
            m,
            0 if kind == "villa" else w * 0.398,
            4.174 if kind == "villa" else split * 0.492,
            ridge,
        )
    for a, b in pairwise(q):
        if b[0] - a[0] > -2.421 or min(a[1], b[1]) < t - 1.567:
            continue
        frame(m, a, b)
        high = s["rear"] if split < t else eave
        if high - z > 2.166:
            win(m, 0, z + 0.814, 1.381, 1.113)
        if high - z > 4.576:
            win(m, 0, high - 1.871, 1.194, 1.249)
        m.angles.pop()
    surrounds(m, s)
    m.angles.pop()
