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
    crossing,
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
    if n == "R17":
        yield 2.695, 0.997, z, 0.395, 0.964
    if n == "R10":
        yield -1.283, 1.271, z, 0.643, 2.384
        yield -1.119, 1.136, z + 1.165, 0.462, 1.753
    if n == "R11":
        yield 1.481, 1.635, z, 0.551, 1.467
    if n == "R13":
        yield 0.631, 1.728, z, 0.603, 1.391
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
        elif s["number"] in ("A17", "A19", "R2"):
            stone = (136, 132, 109) if s["number"] != "R2" else (107, 89, 68)
            trim(m, x, d, z - 0.917, b, 1.422, stone, 0.198, "brick")
            trim(m, x, d + 0.028, z + 0.494, b + 0.048, 0.088, SILL, 0.247)
            for i in (-1, 1):
                trim(
                    m,
                    x + i * b * 0.481,
                    d + 0.046,
                    z - 0.538,
                    0.218,
                    1.327,
                    stone,
                    0.27,
                    "brick",
                )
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
    if n in ("R1", "R2"):
        # The entrance visible at the party line is the left dwelling's.
        # No 2 has a single window on each level and a side access.
        x = 0.272 if n == "R2" else -0.541
        win(m, x, z + 0.796, 1.916, 1.402, 3, 1)
        trim(m, x, 0.15, z + 1.816, 1.929, 0.056, WHITE, 0.092)
        win(m, x, e - 1.674, 1.071, 1.154, 2, 1)
        trim(m, 0, 0.277, e - 0.146, w, 0.165, SLATE, 0.299)
        if n == "R1":
            entrance(m, u, z + 0.104, 0.967, DARK, False)
            trim(m, u, 0.654, z + 2.335, 1.439, 0.147, SILL, 0.714)
        else:
            for a in (x - 1.247, x + 1.247):
                trim(m, a, 0.209, z + 0.687, 0.283, 1.841, OAK, 0.061)
                for j in range(8):
                    panel(m, a, 0.219, z + 0.76 + j * 0.211, 0.261, 0.036, DARK)
            frame(m, (w * 0.5, 0.066), (w * 0.5, 10.314))
            for h in (0.838, 3.359):
                win(m, -2.987, z + h, 0.911, 1.048)
                win(m, 0.765, z + h, 0.735, 1.177)
            entrance(m, 3.009, z + 0.079, 0.89, OAK, False)
            m.angles.pop()
        return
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
            if n == "R11":
                # Slightly splayed face to the pale lintel at the third
                # broad sash from the corner in the No 14 sale view.
                half = 0.686 if y < z + 3 else 0.618
                a, b = (x - half, -0.209, y - 0.018), (x + half, -0.209, y - 0.018)
                c1, d1 = (
                    (b[0] + 0.102, -0.209, y + 0.192),
                    (a[0] - 0.102, -0.209, y + 0.192),
                )
                m.poly([a, b, c1, d1], WHITE, "paint")
                for p, q in pairwise((a, b, c1, d1, a)):
                    m.poly(
                        [q, p, (p[0], 0.018, p[2]), (q[0], 0.018, q[2])], SILL, "paint"
                    )
            else:
                trim(m, x, 0.182, y, 1.462, 0.191, INK if n == "R9" else SILL, 0.207)
        for a in np.arange(-w * 0.5 + 0.118, w * 0.5, 0.333):
            trim(m, a, 0.189, e - 0.295, 0.112, 0.156, SILL, 0.214)
        if n in ("R10", "R11", "R12", "R13"):
            trim(m, 0, 0.047, z + 3.21, w, 0.155, (166, 142, 99), 0.079, "brick")
            trim(m, x, 0.221, z + 2.721, 1.612, 0.085, WHITE, 0.237)
            trim(m, x, 0.213, e - 0.342, 1.415, 0.089, SILL, 0.241)
            if n in ("R11", "R13"):
                trim(
                    m, w * 0.5 - 0.058, 0.136, z - 0.32, 0.082, h + 0.229, SLATE, 0.148
                )
            if n == "R11":
                # Strap at the string course and a short top vent.
                for t in (z + 1.891, z + 3.253, e - 0.731):
                    trim(m, w * 0.5 - 0.058, 0.149, t, 0.116, 0.069, INK, 0.176)
                trim(m, x, 0.146, e - 0.846, 1.12, 0.058, WHITE, 0.081)
            if n == "R10":
                for j in range(11):
                    trim(
                        m,
                        -0.5 * w + 0.125,
                        0.054,
                        z + 0.087 + 0.531 * j,
                        0.269 if j % 2 else 0.184,
                        0.523,
                        (173, 144, 107),
                        0.098,
                        "brick",
                    )
        if n == "R9":
            trim(m, 0, 0.054, z + 3.174, w, 0.143, (122, 91, 73), 0.062)

    elif kind == "stepped":
        win(m, 0.095, z + 0.907, 1.698, 1.23, 2, 2)
        gable(m, -0.041, 0.193, e - 0.078, 3.556, 1.438, BRICK)
        trim(m, 0, 0.177, e - 1.982, 1.974, 0.157, (180, 137, 84), 0.232, "brick")
        trim(m, 0, 0.182, z + 2.213, 2.107, 0.137, (180, 137, 84), 0.169, "brick")
        for u in (-1.714, 1.714):
            trim(m, u, 0.123, z + 0.233, 0.081, 4.976, WHITE, 0.158)
        trim(m, 3.336, 1.719, e - 0.115, 2.424, 0.126, WHITE, 0.312)
        win(m, -0.011, e - 1.934, 1.533, 1.372)
        trim(m, 3.365, 1.512, z + 2.657, 1.387, 0.466, SILL, 0.2)
        for side in (-1, 1):
            trim(m, 3.365 + side * 0.691, 1.561, z + 2.648, 0.062, 0.561, WHITE, 0.118)
        frame(m, (2.22, -1.479), (4.48, -1.479))
        entrance(m, 0, z + 0.093, 0.93, OAK, False)
        win(m, 0, e - 1.931, 0.968, 1.273)
        m.angles.pop()
        return
    else:
        if n == "R16":
            x = 0.281
        win(m, x, z + 0.791, 2.075 if kind == "house" else 1.663, 1.346, 3, 1)
        win(m, x, e - 1.768, 1.667, 1.271, 2, 1)
        if n == "R16":
            # Side passage below the smaller outer light, looking from No 17.
            panel(m, w * 0.5 - 0.594, 0.091, z + 0.031, 1.099, 2.349, INK)
            panel(m, w * 0.5 - 0.594, 0.102, z + 0.129, 0.786, 1.946, (72, 75, 58))
            win(m, w * 0.5 - 0.622, e - 1.723, 0.795, 1.246, 1, 2)
        if n == "R17":
            for j in range(10):
                trim(m, 0, 0.069, z + 0.361 + j * 0.486, w, 0.038, SILL, 0.089)
                for a in np.arange(-w / 2 + 0.125 + 0.389 * (j % 2), w / 2, 0.817):
                    trim(m, a, 0.08, z + 0.369 + j * 0.486, 0.033, 0.476, SILL, 0.081)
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
            0.419
            if n in ("R10", "R11", "R12", "R13")
            else 0.694
            if kind == "arch"
            else 1.113,
            1.297,
            1 if kind == "arch" else 2,
            2,
        )
    curved = kind in ("arch", "bow")
    door = {
        "R5": (111, 146, 129),
        "R16": BLUE,
        "R17": OAK,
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
    if kind == "hip":
        trim(m, 0, 0.265, e - 0.148, w, 0.163, INK, 0.297)
        if n in ("A17", "A19"):
            trim(m, d * 3.829, -0.601, e - 0.117, 3.17, 0.142, INK, 0.312)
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
        trim(m, 0, 0.041, z - 0.537, w, 3.152, BRICK, 0.091, "brick")
        trim(m, x, 0.86, z + 2.511, width + 0.521, h - 2.66, WHITE, 0.915)
        trim(m, x, 0.616, z - 0.648, width, 3.211, BRICK, 0.686, "brick")
        for j in range(2):
            level = z + 0.805 + j * (h - 2.916)
            dep = 0.753 + 0.22 * j
            win(m, x, level, 2.618, 1.566, 4, 1, WHITE, dep)
            trim(m, x, dep + 0.012, level + 1.162, 2.62, 0.054, WHITE, 0.099)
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
            trim(m, x + a * 0.686, 0.924, z + 2.469, 0.086, h - 4.716, INK, 0.124)
        for a in (-1.47, 1.47):
            trim(m, x + a, 0.93, z + 2.511, 0.129, h - 2.641, INK, 0.153)
        trim(m, x, 0.923, z + 2.475, width + 0.538, 0.156, INK, 0.369)
        trim(m, x, 0.973, e - 0.338, width + 0.58, 0.135, INK, 0.171)
        for sign in (-1, 1):
            a, b = (x, -0.972, e + 1.47), (x + sign * 1.919, -0.972, e - 0.258)
            pts = [a, b, (b[0], b[1], b[2] - 0.164), (a[0], a[1], a[2] - 0.164)]
            m.poly(pts if sign < 0 else pts[::-1], INK, "paint")
        trim(m, x, 0.911, e - 0.313, width + 0.224, 0.123, INK, 0.234)
    else:
        accent = WHITE if n not in ("A5", "A7", "A15", "A17") else BRICK
        bay(m, x, z, width, "double", h - 0.062, accent, d)
        if kind in ("apex", "villa") and n != "A13":
            gable(
                m,
                x,
                0.834,
                e - 0.249,
                width + 0.437,
                1.397,
                BRICK if n == "A15" else WHITE,
            )
        if (kind == "hip" and n != "A11") or n == "A15":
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
    if n == "A11":
        gable(m, x, 0.854, e - 0.093, width + 0.242, 0.927, WHITE)
        trim(m, x, 0.671, z + 0.112, width * 0.637, 0.661, BRICK, 0.091, "brick")
        arch(m, u, z + 1.881, 1.816, 0.603, 0.174, BRICK, DARK, 0.219)
    if n in ("A17", "A19", "A21", "A23"):
        # Short, separate hipped cap over each projecting bay. The eave
        # returns to the offset entry rather than growing across the pair.
        left = x - width * 0.555
        right = x + width * 0.555
        z0 = e - 0.072
        a, b, c1, d1 = (
            (left, -0.917, z0),
            (right, -0.917, z0),
            (right, 1.49, z0),
            (left, 1.49, z0),
        )
        apex = (x, 0.861, z0 + 0.992)
        for p1, p2 in ((a, b), (b, c1), (c1, d1), (d1, a)):
            m.poly([p1, p2, apex], (115, 65, 43), "tile")
        trim(m, x, 0.929, z0 - 0.092, right - left + 0.024, 0.117, SILL, 0.166)
        if n in ("A17", "A19"):
            trim(
                m,
                x,
                0.778,
                z + 2.409,
                width * 0.649,
                h - 4.638,
                (161, 81, 49),
                0.159,
                "tile",
            )
            for j in range(5):
                trim(
                    m,
                    x,
                    0.804,
                    z + 2.439 + (h - 4.713) * j * 0.204,
                    width * 0.653,
                    0.038,
                    (118, 52, 36),
                    0.043,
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
    if n in ("A17", "A19"):
        # Brick arch with a recessed panel on the outer side of each bay.
        arch(m, u, z + 1.914, 1.385, 0.594, 0.249, (120, 63, 39), INK, 0.174)
        for edge in (-1, 1):
            trim(
                m,
                u + edge * 0.753,
                0.207,
                z - 0.039,
                0.169,
                1.957,
                (135, 71, 47),
                0.246,
                "brick",
            )
        trim(m, u, 0.281, z + 0.122, 1.19, 1.94, OAK if n == "A17" else WHITE, 0.164)
        for edge in (-1, 1):
            win(m, u + edge * 0.163, z + 0.882, 0.174, 0.962, 1, 1, WHITE, 0.319)
        trim(m, u, 0.481, z - 0.364, 1.284, 0.491, SILL, 0.514)
    if n in ("A21", "A23"):
        trim(
            m,
            u,
            0.287,
            z + 2.271,
            1.889,
            0.148,
            (77, 58, 47) if n == "A21" else SILL,
            0.312,
        )
        if n == "A21":
            win(m, u, z + 0.183, 0.909, 1.951, 1, 2, WHITE, 0.235)
    if n in ("A11", "A21", "A23", "A2", "A4", "A6", "A10", "A12"):
        for sign in (-1, 1):
            win(m, u + 0.726 * sign, z + 0.23, 0.251, 1.902, 1, 1)
    if kind == "apex" and n != "A15" or kind == "tudor":
        rooflet(m, u, z + 2.411, 2.03, 0.847, 0.495, BRICK)
    if kind == "tudor":
        win(m, u, e - 1.851, 1.076, 0.758, 2, 1)
        return
    win(m, u, e - 2.063, 0.819 if n == "A19" else 1.276, 1.434, 2, 2)
    if n == "A11":
        trim(m, u, 0.174, e - 2.092, 1.432, 0.149, SILL, 0.246)
    if offset:
        m.angles.pop()


# Local y of the recessed triple light, y of the projecting paired
# light and x of the junction. Values follow the May 2024 EA steps.
REAR_STEPS = {
    "A4": (8.707, 9.48, -0.138),
    "A6": (8.617, 9.48, -0.13),
    "A8": (8.393, 8.578, -0.056),
}


def rear_hips(m, p, s, main, wall, role):
    """Intersect the two tiled caps above the stepped garden elevation."""
    n = s["number"]
    z = s["ground"]
    near, far, jamb = REAR_STEPS[n]
    shape = p.intersection(
        sh.union_all([sh.box(main, -1, 4, near), sh.box(main, near, jamb, far)])
    )
    crown = 38.391 if n == "A8" else 38.564
    e = 35.526 if n == "A8" else 35.701
    gradient = 0.798 if n == "A8" else 0.887
    first = np.array(
        [
            (0, 0, crown),
            (0, 0.815, e + 0.109),
            (0, -gradient, e + gradient * near),
            (0.871, 0, crown + 0.052),
            (-0.871, 0, crown + 0.052),
        ]
    )
    fall = 0.975 if n == "A8" else 0.874
    second = np.array(
        [
            (0, 0, e + 1.398),
            (0, 0.852, e - 0.852 * (far - 4.214)),
            (0, -fall, e + fall * far),
            (0.897, 0, e + 0.897 * 3.36),
            (-0.897, 0, e + 0.897 * jamb),
        ]
    )
    first[:, 2] -= z
    second[:, 2] -= z
    crossing(m, shape, z, e, first, second, wall, SLATE, role)
    # Low brick extension below the recessed half of the garden face.
    zone(
        m,
        p,
        (jamb, near, 4, 11.2),
        z - 0.761,
        s["rear"] - 0.294,
        s["rear"],
        BRICK,
        "brick",
        1,
    )


def step_lights(m, s):
    n = s["number"]
    z = s["ground"]
    near, far, jamb = REAR_STEPS[n]
    e = 35.526 if n == "A8" else 35.701
    level = e - 1.689
    for y, x, width, cols, centre in (
        (near, -1.644, 1.855, 3, -1.59),
        (far, 1.543, 1.301, 2, 1.723),
    ):
        frame(m, (1, y), (-1, y))
        win(m, x, level, width, 1.321, cols, 1)
        # No 8 opens over one leaf, as seen across the fence from No 10.
        half = n == "A8" and cols == 2
        trim(
            m,
            x - width * 0.25 if half else x,
            0.149,
            level + 0.992,
            width * 0.5 if half else width,
            0.069,
            WHITE,
            0.105,
        )
        span = 3.36 + jamb if cols == 2 else 3.334 - jamb
        trim(m, centre, 0.091, e - 0.139, span + 0.039, 0.167, WHITE, 0.185)
        trim(m, centre, 0.164, e - 0.063, span + 0.058, 0.091, INK, 0.171)
        if cols == 2:
            win(m, 1.618, z + 0.229, 1.639, 1.913, 2, 2)
            trim(m, 3.209, 0.118, z - 0.316, 0.074, e - z + 0.231, INK, 0.144)
        else:
            trim(
                m,
                -3.174,
                0.119,
                s["rear"] - 0.195,
                0.069,
                e - s["rear"] + 0.139,
                INK,
                0.132,
            )
        m.angles.pop()
    frame(m, (jamb, near), (jamb, far))
    trim(m, 0, 0.139, e - 0.071, far - near + 0.192, 0.091, INK, 0.206)
    m.angles.pop()
    if n == "A8":
        frame(m, (-3.369, 8.578), (-3.369, 6.086))
        win(m, 0.218, level + 0.238, 0.56, 0.871, 1, 1)
        m.angles.pop()
        # Dark coping around the lower side wing and rear parapet.
        frame(m, (-3.369, 8.78), (-6.326, 8.78))
        trim(m, 0, 0.084, z + 2.599, 2.998, 0.157, INK, 0.159)
        m.angles.pop()


def gardens(m, s):
    """Backs visible across the fence from 2, 10 and 11 Peartree Avenue."""
    n = s["number"]
    z = s["ground"]
    split = s["split"]
    level = s["eave"] - 1.914
    if n == "A13":
        frame(m, (1, split), (-1, split))
        win(m, 2.741, level, 1.291, 1.191)
        # The white upper bay projects above the low flat extension.
        for a, b in pairwise(
            [(-1.627, 0.011), (-1.179, -0.527), (0.631, -0.527), (1.109, 0.011)]
        ):
            length = frame(m, a, b)
            trim(m, 0, 0.058, level - 0.514, length + 0.016, 2.375, WHITE, 0.119)
            win(m, 0, level - 0.133, length - 0.151, 1.448, 1 if length < 1 else 2, 2)
            m.angles.pop()
        m.poly(
            [
                (u, v, s["eave"] - 0.016)
                for u, v in [
                    (-1.685, 0.011),
                    (-1.198, -0.579),
                    (0.651, -0.579),
                    (1.171, 0.011),
                ]
            ],
            INK,
            "tile",
        )
        trim(m, 1.506, 0.133, s["eave"] - 0.095, 7.574, 0.146, INK, 0.234)
        m.angles.pop()
        frame(m, (1, 13.399), (-1, 13.399))
        trim(m, 1.524, 0.095, s["rear"] - 0.278, 7.58, 0.172, SILL, 0.196)
        win(m, 0.125, z + 0.845, 1.967, 1.409, 3, 1)
        m.angles.pop()
        return
    far = {"A2": 11.826, "A4": 10.825, "A6": 10.818, "A8": 10.816}[n]
    if n in REAR_STEPS:
        step_lights(m, s)
    else:
        frame(m, (1, split), (-1, split))
        win(m, -1.644, level, 1.855, 1.368, 3, 1)
        win(m, 1.543, level, 1.301, 1.267, 2, 1)
        for x, b in [(-1.644, 1.855), (1.543, 1.301)]:
            trim(m, x, 0.149, level + 0.942, b, 0.066, WHITE, 0.105)
        trim(m, 0, 0.151, s["eave"] - 0.073, 6.673, 0.147, INK, 0.205)
        m.angles.pop()
    frame(m, (1, far), (-1, far))
    top = s["rear"] - 0.396
    trim(m, -1.604, 0.037, z - 0.53, 3.315, top - z + 0.51, BRICK, 0.109, "brick")
    trim(m, -1.604, 0.106, top - 0.046, 3.397, 0.147, SILL, 0.156)
    win(
        m, -1.609, z + 0.425, 2.562, 1.743, 5 if n == "A4" else 3, 5 if n == "A4" else 1
    )
    m.angles.pop()
    if n == "A2":
        frame(m, (1, 10.45), (-1, 10.45))
        win(m, 1.675, z + 0.132, 1.655, 2.139, 2, 1)
        m.angles.pop()


def stepped_accents(m, s):
    z = s["ground"]
    e = s["eave"]
    buff = (204, 162, 108)
    for j in range(-6, 7):
        trim(
            m,
            0.141 * j,
            0.163,
            e - 2.283,
            0.125,
            0.267,
            buff if j % 2 else BRICK,
            0.19,
            "brick",
        )
        trim(
            m,
            0.145 * j,
            0.177,
            e - 0.533 - 0.089 * (j / 6) ** 2,
            0.137,
            0.232,
            buff,
            0.196,
            "brick",
        )
    for end in (-1, 1):
        a, b = (0, -0.247, e + 1.36), (end * 1.844, -0.247, e - 0.061)
        pts = [a, b, (b[0], b[1], b[2] - 0.132), (a[0], a[1], a[2] - 0.132)]
        m.poly(pts if end < 0 else pts[::-1], WHITE, "paint")
    frame(m, (-2.251, 8.799), (-2.251, 0.002))
    trim(m, 0, 0.061, z + 2.621, 8.784, 0.182, buff, 0.123, "brick")
    trim(m, 0, 0.138, e - 0.115, 8.793, 0.094, WHITE, 0.213)
    trim(m, 3.977, 0.132, z - 0.219, 0.079, e - z + 0.132, WHITE, 0.16)
    m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    n = s["number"]
    kind = s["style"]
    if kind == "hip":
        s = dict(s, eave=s["eave"] - 0.416, ridge=s["ridge"] + 0.132)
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
    if n in ("A2", "A4", "A6", "A8", "A13"):
        # Isolate the low shoulder of No 2 and the stepped side wing at No 8.
        main = x - 0.027
        if n == "A2":
            main = -3.202
            zone(
                m,
                p,
                (x - 0.027, y - 0.006, main, split),
                z - 0.784,
                z + 2.38,
                z + 2.507,
                WHITE,
                "paint",
                0,
            )
        if n == "A8":
            main = -3.369
            hipped(
                m,
                p,
                (x - 0.027, y - 0.006, main, 6.08),
                z - 0.784,
                eave,
                ridge - 0.635,
                WHITE,
                "paint",
            )
            zone(
                m,
                p,
                (x - 0.027, 6.08, main, 8.78),
                z - 0.784,
                z + 2.54,
                z + 2.792,
                WHITE,
                "paint",
                0,
            )
        first = len(m.parts.get("tile", []))
        if n in REAR_STEPS:
            rear_hips(m, p, s, main, c, role)
        else:
            hipped(
                m,
                p,
                (main, y - 0.006, r + 0.017, split),
                z - 0.784,
                eave,
                ridge,
                c,
                role,
            )
        for i in range(first, len(m.parts["tile"])):
            tri, _ = m.parts["tile"][i]
            m.parts["tile"][i] = (tri, (130, 74, 49) if n != "A8" else (115, 78, 61))
    elif kind == "hip":
        # Each pair shares one hip. Run the inner ridge to the parcel boundary.
        if n in ("A17", "A21"):
            bounds = (x - 0.027, y - 0.006, r + 6.93, split)
        if n in ("A19", "A23"):
            bounds = (x - 6.93, y - 0.006, r + 0.017, split)
        first = len(m.parts.get("tile", []))
        hipped(m, p, bounds, z - 0.784, eave, ridge, c, role)
        for i in range(first, len(m.parts["tile"])):
            tri, _ = m.parts["tile"][i]
            m.parts["tile"][i] = (tri, (108, 65, 49) if n != "A11" else (76, 72, 69))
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
    if split < t and n not in REAR_STEPS:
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
        if n == "R11":
            # The chimney lies along the party wall. Keep this half and
            # its corbel inside No 11 rather than extending into No 12.
            pos = w * 0.5 - 0.437
            m.box(pos, 4.42, ridge - 1.244, 0.531, 1.382, 2.005, BRICK, "brick")
            for j in (0, 0.232):
                m.box(
                    pos,
                    4.42,
                    ridge + 0.411 + j,
                    0.641,
                    1.473,
                    0.126,
                    (153, 96, 69),
                    "brick",
                )
            for off in (-0.422, 0, 0.422):
                m.box(
                    pos,
                    4.42 + off,
                    ridge + 0.748,
                    0.264,
                    0.246,
                    0.369,
                    (188, 121, 80),
                    "brick",
                )
        else:
            stack(
                m,
                0 if kind == "villa" else w * 0.398,
                4.174 if kind == "villa" else split * 0.492,
                ridge,
            )
    for a, b in pairwise(q):
        if n in ("A2", "A4", "A6", "A8", "A13"):
            break
        if b[0] - a[0] > -2.421 or min(a[1], b[1]) < t - 1.567:
            continue
        frame(m, a, b)
        high = s["rear"] if split < t else eave
        if high - z > 2.166:
            win(m, 0, z + 0.814, 1.381, 1.113)
        if high - z > 4.576:
            win(m, 0, high - 1.871, 1.194, 1.249)
        m.angles.pop()
    if n in ("A2", "A4", "A6", "A8", "A13"):
        gardens(m, s)
    if n == "R19,20":
        stepped_accents(m, s)
    surrounds(m, s)
    m.angles.pop()
