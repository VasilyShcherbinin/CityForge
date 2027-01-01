"""Obelisk Road, Woolston. Local x follows the named face and y points inward.
Rear returns and front projections are independently fitted to the survey.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import (
    BRICK,
    COLOURS,
    DARK,
    GREY,
    INK,
    LEAF,
    SILL,
    SLATE,
    WHITE,
    bay,
    entrance,
    locality,
    rooflet,
    triangle,
)
from old_high import arch
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/obelisk.json").read_bytes())
REPLACE = KEYS = set(STUDY)
PAINT = {**COLOURS, "ochre": (217, 182, 85), "pink": (208, 104, 91)}
OAK = (94, 65, 46)
BLUE = (33, 68, 109)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def boundary(s, w):
    n = s["number"]
    if n == "6":
        return [(sign * 3.072, 3.731, 1.949) for sign in (-1, 1)]
    if n in ("33", "35", "59", "72", "74", "39"):
        return []
    if n in ("15", "23", "69", "88", "94"):
        setback = {"15": 1.481, "23": 1.536, "69": 1.197, "88": 1.501, "94": 1.277}
        return [(-s["door"] * w * 0.174, w * 0.368, setback[n])]
    if s["boundary"] == "none" or n == "79,81":
        return []
    if n == "1-7":
        return [(-6.177, 7.027, 2.419), (6.085, 7.026, 2.419)]
    if n == "51":
        return [(-1.389, 1.991, 2.676)]
    if n == "53":
        return [(1.374, 2.474, 2.638)]
    if n in ("96", "83,85", "87,87A", "91", "79,81"):
        return [(sign * w * 0.302, w * 0.289, 2.157) for sign in (-1, 1)]
    return [(-s["door"] * w * 0.175, w * 0.517, 1.949)]


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        w, c, axes = locality(s)
        if s["number"] == "4":
            # Sign wall, folded gate leaves, hedge and return along Mirabella.
            for left, right, low, high in [
                [-5.17, -2.39, -3.46, -2.976],
                [2.184, 9.61, -3.47, -3.01],
                [9.21, 9.61, -3.46, 1.48],
                [-2.79, -2.39, -3.36, -1.27],
                [2.184, 2.584, -3.36, -1.27],
            ]:
                points = np.linspace(
                    [left + 0.2, low + 0.2],
                    [right - 0.2, high - 0.2],
                    int(max(right - left, high - low) / 0.32) + 2,
                )
                result.extend([[*(c + axes @ p), 0.238] for p in points])
        for x, b, d in boundary(s, w):
            for u in np.linspace(x - b / 2, x + b / 2, int(b / 0.32) + 2):
                result.append([*(c + axes @ np.array([u, -d])), 0.216])
    return result


def garden(m, s, w):
    n = s["number"]
    kind = s["boundary"]
    z = s["ground"]
    for x, b, d in boundary(s, w):
        if kind in ("rail", "hedge", "wall", "ivy"):
            h = 0.614 if kind == "wall" else 0.33
            trim(m, x, d, z - 0.748, b, h + 0.748, BRICK, 0.226, "brick")
            trim(m, x, d + 0.049, z + h, b + 0.107, 0.079, SILL, 0.31)
            for u in [x - b * 0.496, x + b * 0.496]:
                trim(m, u, d + 0.062, z - 0.621, 0.271, h + 0.913, BRICK, 0.31, "brick")
                trim(m, u, d + 0.088, z + h + 0.266, 0.344, 0.08, SILL, 0.35)
        if kind in ("rail", "picket", "board"):
            c = WHITE if kind != "rail" else INK
            for t in (0.22, 0.59, 0.93):
                trim(m, x, d, z + t, b, 0.125 if kind == "board" else 0.049, c, 0.074)
            for u in np.linspace(
                x - b * 0.492,
                x + b * 0.492,
                round(b / (1.08 if kind == "board" else 0.157)) + 1,
            ):
                trim(
                    m,
                    u,
                    d + 0.048,
                    z - 0.433,
                    0.086 if kind != "rail" else 0.031,
                    1.513,
                    c,
                    0.091,
                )
        if kind in ("ivy", "hedge"):
            for i in range(8):
                m.box(
                    x + (i - 3.5) * b / 8,
                    -d + 0.241,
                    z + 0.303,
                    b * 0.131,
                    0.435,
                    0.719 + 0.061 * (i % 3),
                    LEAF,
                    "plain",
                )
        if n == "83,85" and x < 0:
            # Yellow pedestrian barrier, set immediately beyond the brick planter.
            for u in (x - b * 0.329, x + b * 0.329):
                trim(m, u, d + 0.127, z - 0.259, 0.052, 1.429, (220, 165, 31), 0.059)
            for v in (z + 0.59, z + 1.166):
                trim(m, x, d + 0.122, v, b * 0.666, 0.054, (222, 167, 36), 0.057)


def gable(m, x, d, z, w, r, c):
    triangle(m, x, d, z, w, r, c)
    for sign in (-1, 1):
        pts = [
            (x + sign * w / 2, -d - 0.029, z),
            (x, -d - 0.029, z + r),
            (x, 2.518, z + r),
            (x + sign * w / 2, 2.518, z),
        ]
        m.poly(pts if sign < 0 else pts[::-1], SLATE, "tile")


def stack(m, x, y, z):
    m.box(x, y, z - 1.178, 0.641, 0.777, 2.139, BRICK, "brick")
    m.box(x, y, z + 0.93, 0.733, 0.904, 0.11, SILL, "paint")
    for sign in (-1, 1):
        m.box(x, y + sign * 0.193, z + 1.025, 0.206, 0.216, 0.338, BRICK, "brick")


def sash(m, x, z, w=1.211, d=0.175, h=1.501, cols=2):
    win(m, x, z, w, h, cols, 2, WHITE, d)
    trim(m, x, d + 0.062, z + h + 0.066, w + 0.279, 0.142, WHITE, 0.195)


def quoins(m, x, z, h):
    for i in range(round(h / 0.367)):
        trim(m, x, 0.099, z + i * 0.367, 0.306 if i % 2 else 0.434, 0.281, SILL, 0.133)


def boxes(m, x, z, h, w, c):
    trim(m, x, 0.628, z - 0.441, w, 2.986, c, 0.697)
    win(m, x, z + 0.743, w - 0.281, 1.502, 3, 2, WHITE, 0.759)
    rooflet(m, x, z + 2.522, w + 0.235, 0.813, 0.478, SLATE)
    sash(m, x, z + h - 2.039, 1.328)


def blocks(m, s, w, h, q):
    n = s["number"]
    z = s["ground"]
    if n == "1-7":
        # Two gable fronts and independent recessed flanks.
        for sign in (-1, 1):
            x = sign * 4.21
            gable(m, x, 0.294, z + h - 0.116, 7.372, 3.264, BRICK)
            for level in (0.884, h - 1.957):
                win(m, x - sign * 1.687, z + level, 2.061, 1.287, 3, 2)
                for j in (0.946, 2.204):
                    win(m, x + sign * j, z + level, 0.752, 1.213, 1, 2)
            arch(m, x, z + h - 0.36, 2.838, 1.297, 0.128, GREY, BRICK, 0.078)
        for a, b in pairwise(q):
            if b[0] - a[0] < 4 or not 0.5 < a[1] < 2:
                continue
            span = frame(m, a, b)
            for t in (0.846, h - 1.973):
                win(m, -span * 0.256, z + t, 1.392, 1.244)
                win(m, span * 0.195, z + t, 2.353, 1.244, 3)
            m.angles.pop()
        entrance(m, 0, z, 1.493, (153, 29, 29), False)
        gable(m, 0, 1.384, z + 2.402, 3.208, 1.271, OAK)
        for u in (-1.142, 1.142):
            trim(m, u, 1.321, z - 0.233, 0.119, 2.653, OAK, 0.125)
    elif n == "83,85":
        for x in (-6.019, -2.092, 2.007, 6.066):
            win(
                m,
                x,
                z + h - 1.933,
                2.022 if x != -2.092 else 0.937,
                1.262,
                3 if x != -2.092 else 1,
                2,
                OAK,
            )
        for x in (-0.706, 4.076):
            win(m, x, z + h - 1.941, 0.683, 1.271, 1, 2, OAK)
        for x in (-6.018, 1.301, 6.031):
            win(m, x, z + 0.744, 2.317, 1.542, 3, 2, OAK)
            trim(m, x, 0.217, z + 0.424, 2.546, 0.295, BRICK, 0.249, "brick")
        for x in (-3.491, -2.072, 3.785):
            entrance(m, x, z, 0.934, OAK, False)
        for x in (-4.233, -2.781, -1.382):
            trim(m, x, 0.273, z - 0.215, 0.289, 2.799, WHITE, 0.366)
        trim(m, -2.791, 0.479, z + 2.46, 3.49, 0.274, WHITE, 0.521)
        for x, b in ((-6.023, 2.686), (3.416, 8.61)):
            rooflet(m, x, z + 2.516, b, 0.755, 0.318, OAK)
    else:
        assert n == "79,81"
        taylor(m, z, h)


def taylor(m, z, h):
    # Flat 3 looks across the parking apron. The separate bin shelter
    # does not belong on the wall or across a working parking bay.
    z += 0.228
    trim(m, 0, 0.187, z - 0.547, 11.631, 0.581, INK, 0.198)
    for side in (-1, 1):
        x = side * 0.658
        arch(m, x, z + 2.053, 0.911, 0.446, 0.105, WHITE, (74, 69, 65), 0.082)
        trim(m, x, 0.106, z - 0.076, 0.904, 2.139, (74, 69, 65), 0.155)
        trim(m, x, 0.119, z, 0.783, 1.962, WHITE, 0.092)
        arch(m, x, z + 1.454, 0.454, 0.231, 0.149, WHITE, (80, 81, 84), 0.057)
        panel(m, x, 0.139, z + 0.838, 0.454, 0.616, (80, 81, 84), "glass")
        trim(m, x, 0.176, z + 0.692, 0.282, 0.043, INK)
        for u in (-0.147, 0.147):
            trim(m, x + u, 0.145, z + 0.162, 0.231, 0.418, SILL, 0.037)
        trim(m, 1.343 * side, 0.131, z + 0.371, 0.221, 0.319, SILL)
        trim(m, 1.545 * side, 0.196, z + 1.596, 0.112, 0.311, OAK, 0.154)
        x = side * 3.391
        for t in (0.837, h - 2.481):
            win(m, x, z + t, 1.981, 1.528, 3, 1, WHITE)
            trim(m, x, 0.159, z + t + 1.156, 1.99, 0.071, WHITE)
            for u in (-0.318, 0.319):
                trim(m, x + u, 0.16, z + t, 0.065, 1.491, WHITE)
    trim(m, 5.402, 0.193, z - 0.24, 0.084, h - 0.193, GREY, 0.183)
    trim(m, 4.989, 0.569, z + 3.127, 0.069, 0.398, INK, 0.564)
    rim = [
        (
            5.011 + 0.216 * np.cos(t),
            -0.534 - 0.091 * np.cos(t),
            z + 3.614 + 0.218 * np.sin(t),
        )
        for t in np.arange(12) * np.pi / 6
    ]
    for i in range(12):
        m.poly([(5.011, -0.597, z + 3.614), rim[i - 1], rim[i]], INK, "paint")
    for x, d in ((-7.915, -0.735), (7.307, -1.305)):
        win(m, x, z + h - 2.243, 1.011, 1.179, 2, 1, WHITE, d + 0.141)
        trim(m, x, d + 0.129, z + h - 1.421, 1.014, 0.065, WHITE)
        trim(m, x, d + 0.149, z + h - 0.966, 1.258, 0.155, BRICK, 0.169, "brick")
        trim(m, x, d + 0.182, z + h - 2.356, 1.199, 0.061, BRICK, 0.186, "brick")
    win(m, 7.807, z + 0.915, 0.586, 1.142, 1, 2, WHITE, -1.157)
    trim(m, 7.807, -1.149, z + 2.129, 0.746, 0.15, BRICK, 0.229, "brick")
    m.angles.append((0, 6.448, 1.246))
    entrance(m, 0, z, 0.859, WHITE, False)
    rooflet(m, 0, z + 2.189, 1.43, 0.892, 0.718, (153, 68, 49))
    m.angles.pop()


def ivy(m, x, z, w, h, depth, seed):
    """Vary the margin, leaf tilt and depth of a patch on the masonry."""
    rng = np.random.default_rng(seed)
    palette = [(61, 83, 33), (87, 109, 41), (96, 122, 47), (48, 72, 31), (70, 96, 32)]
    for j in range(round(w * h * 37) + 12):
        u = x + rng.uniform(-0.5, 0.5) * w
        v = z + rng.random() * h
        dx = rng.uniform(0.097, 0.246)
        dz = rng.uniform(0.086, 0.221)
        d = -depth - rng.uniform(0, 0.098)
        tilt = rng.uniform(-0.131, 0.131)
        c = palette[rng.integers(len(palette))]
        m.poly(
            [
                (u - dx, d, v + tilt),
                (u, d - 0.051, v - dz),
                (u + dx, d, v - tilt),
                (u, d + 0.04, v + dz),
            ],
            c,
            "plain",
        )


def villas(m, s, w, h):
    left = s["number"] == "33"
    z = s["ground"]
    for x in [-1.662, 1.758] if left else [-0.761]:
        win(m, x, z + h - 2.243, 1.066, 1.617, 2, 2, WHITE, 0.101)
        for dx in (-0.529, 0.529):
            trim(m, x + dx, 0.173, z + h - 2.472, 0.102, 0.18, SILL, 0.182)
        win(m, x, z + 0.263, 1.181, 2.183, 2, 1, WHITE, 0.138)
        trim(m, x, 0.433, z - 0.199, 1.29, 0.332, SILL, 0.469, "stone")
        trim(m, x, 0.251, z + 0.126, 1.24, 0.107, GREY, 0.273, "stone")
    if left:
        # A recessed arch in the ivy-clad return, not a street door.
        side = -w / 2 - 1.082
        trim(m, side, -1.175, z - 0.497, 2.173, 3.768, PAINT["buff"], 0.382, "brick")
        trim(m, side, -1.092, z + 0.035, 1.168, 2.026, (201, 182, 135), 0.186)
        arch(m, side, z + 2.023, 1.174, 0.542, -1.029, SILL, (201, 182, 135))
        trim(m, side, -0.932, z - 0.201, 1.216, 0.312, SILL, 0.315, "stone")
        ivy(m, side, z + 2.743, 2.088, 0.609, -1.012, 332)
        ivy(m, -3.797, z + 0.617, 0.531, 5.41, 0.094, 331)
        ivy(m, -2.92, z + 4.507, 1.484, 1.5, 0.119, 333)
        ivy(m, -1.45, z + 5.851, 4.873, 0.322, 0.163, 334)
        ivy(m, -2.973, z + 1.197, 1.147, 1.673, 0.136, 335)
        ivy(m, 0.04, z + 0.316, 1.038, 2.542, 0.161, 336)
        trim(m, 0.027, 0.211, z + 0.981, 0.116, 0.172, INK, 0.154)
    else:
        ivy(m, -1.907, z + 4.018, 0.384, 2.053, 0.165, 351)
        ivy(m, 1.792, z + 0.069, 1.561, 5.861, 0.115, 352)
        ivy(m, 1.04, z + 0.053, 2.124, 2.761, 0.327, 353)
    ivy(m, 0, z + 2.659, w - 0.096, 0.519, 0.174, 337 if left else 354)


def timber_pair(m, s, w, h):
    # Looking southwards the left bay belongs to the eastern plot.
    n = s["number"]
    sign = -1 if n == "72" else 1
    z = s["ground"]
    x = 0 if n == "78" else sign * 1.302
    door = -3.408 if n == "78" else -sign * 1.588
    d = -0.684 if n == "78" else 0
    radius = 1.684 if n == "78" else 1.531
    top = z + h - 0.102
    points = [
        (
            x + radius * np.sin(t) / np.sin(0.869),
            -0.036 - 0.674 * (np.cos(t) - np.cos(0.869)) / (1 - np.cos(0.869)),
        )
        for t in np.linspace(-0.869, 0.869, 6)
    ]
    for a, b in pairwise(points):
        span = frame(m, a, b)
        trim(m, 0, 0.039, z - 0.599, span + 0.021, h + 0.454, BRICK, 0.115, "brick")
        for lower, upper in ((z + 0.854, z + 2.252), (top - 1.527, top - 0.079)):
            win(m, 0, lower, span - 0.102, upper - lower, 1, 1, WHITE, 0.118)
            trim(m, 0, 0.136, upper - 0.377, span, 0.073, WHITE, 0.071)
            trim(
                m,
                -span / 2,
                0.133,
                lower - 0.024,
                0.056,
                upper - lower + 0.071,
                WHITE,
                0.146,
            )
        for j in range(9):
            step = (top - z - 3.872) / 9
            trim(
                m,
                0,
                0.154 + j * 0.003,
                z + 2.341 + step * j,
                span + 0.089,
                step * 0.92,
                (152, 64, 43) if n == "78" else (123, 77, 60),
                0.154,
                "tile",
            )
        m.angles.pop()
    gable(m, x, 1.003, top, 2 * radius + 0.396, 1.482, WHITE)
    timber = (166, 154, 134) if n == "78" else (52, 47, 43)
    for u in (-1.084, -0.534, 0, 0.534, 1.084):
        trim(m, x + u, 1.061, top, 0.085, 1.427 - abs(u) * 0.875, timber, 0.101)
    trim(m, x, 1.069, top - 0.045, 2 * radius + 0.297, 0.126, timber, 0.127)
    for side in (-1, 1):
        u = x + side * (radius + 0.237)
        m.poly(
            [
                (u, -1.104, top - 0.054),
                (x, -1.104, top + 1.481),
                (x, -1.104, top + 1.624),
                (u, -1.104, top + 0.094),
            ][::side],
            WHITE,
            "paint",
        )
    win(m, door, z + h - 1.854, 1.212, 1.364, 2, 1, WHITE, d + 0.115)
    trim(m, door, d + 0.123, z + h - 0.814, 1.221, 0.087, WHITE)
    m.angles.append((0, door, -d))
    arch(m, 0, z + 1.666, 1.598, 0.828, 0.127, BRICK, INK, 0.226)
    if n != "78":
        arch(m, 0, z + 1.666, 2.011, 1.039, 0.159, WHITE, INK, 0.044)
        arch(m, 0, z + 1.666, 1.57, 0.791, 0.189, BRICK, INK, 0.206)
    trim(m, 0, 0.138, z + 0.046, 1.524, 1.626, INK, 0.177)
    trim(m, -0.025, 0.173, z + 0.138, 1.086, 1.96, WHITE, 0.082)
    trim(m, -0.035, 0.192, z + 0.172, 0.931, 1.847, WHITE if n == "78" else INK, 0.042)
    for u in (-0.212, 0.132):
        panel(m, u, 0.221, z + 1.031, 0.257, 0.767, (66, 82, 83), "glass")
    trim(m, -0.029, 0.264, z + 0.881, 0.271, 0.049, SILL)
    for u in (-1, 1):
        trim(m, 0.952 * u, 0.794, z - 0.484, 0.268, 1.023, BRICK, 0.84, "brick")
        trim(m, 0.952 * u, 0.839, z + 0.532, 0.328, 0.086, WHITE, 0.919)
    trim(m, 0, 0.789, z - 0.368, 1.676, 0.483, GREY, 0.839, "stone")
    m.angles.pop()


def yellow_pair(m, s, w, h):
    z = s["ground"]
    yellow = s["number"] == "59"
    if yellow:
        trim(m, -5.193, -3.847, z - 0.19, 5.756, 2.888, BRICK, 0.262, "brick")
        trim(m, -6.398, -3.755, z - 0.13, 3.304, 2.372, WHITE, 0.169)
        for i in range(13):
            trim(
                m,
                -6.398,
                -3.722,
                z + 0.096 + 0.162 * i,
                3.27,
                0.017,
                (173, 173, 165),
                0.044,
            )
        trim(m, -5.196, -3.74, z + 2.689, 5.892, 0.156, GREY, 0.484)
        win(m, -4.01, z + 1.053, 0.761, 0.958, 1, 2, WHITE, -3.735)
        trim(m, -3.005, -3.689, z - 0.08, 0.948, 2.274, WHITE, 0.233)
        trim(m, -3.005, -3.636, z + 0.019, 0.832, 2.071, INK, 0.178)
        trim(m, -2.761, -3.588, z + 0.93, 0.073, 0.052, WHITE)
        m.angles.append((-np.pi / 2, -w * 0.5, 1.682))
        for u in (-0.713, 0.813):
            win(m, u, z + h - 2.064, 0.586, 1.347, 1, 2, WHITE)
        m.angles.pop()
    trim(m, -w / 2 + 0.065, 0.15, z - 0.339, 0.108, h + 0.38, (166, 157, 135), 0.174)
    trim(m, 0, 0.163, z + h - 0.209, w, 0.137, GREY, 0.366)
    for t in (0.899, h - 2.139):
        if yellow:
            for x in (-0.716, 0.716):
                win(m, x, z + t, 1.036, 1.599, 2, 3, WHITE)
        else:
            win(m, -0.14, z + t, 2.514, 1.414, 3, 1, WHITE)
            trim(m, -0.14, 0.144, z + t + 0.991, 2.577, 0.062, WHITE)
    trim(m, 0, 0.259, z + h - 0.334, w, 0.185, SILL, 0.295)
    ivy(
        m,
        1.037 if yellow else -1.339,
        z + 0.223,
        1.553,
        2.065,
        0.551,
        590 if yellow else 610,
    )


def terrace(m, s, w, h, q):
    n = s["number"]
    z = s["ground"]
    hand = s["door"]
    style = s["style"]
    x = -hand * w * 0.146
    dx = hand * w * 0.306
    if style == "polygon":
        # The actual three bay edges are already included in the OSM ring.
        for a, b in pairwise(q):
            if a[1] > 1.05 or b[1] > 1.05 or b[0] <= a[0]:
                continue
            span = frame(m, a, b)
            if span > 1.72 and abs(a[0] + b[0]) > 3:
                entrance(m, 0, z, 0.93, WHITE, False)
                sash(m, 0, z + h - 2.114, 0.921)
            else:
                for t in (0.753, h - 2.178):
                    sash(
                        m, 0, z + t, span - 0.316, 0.146, 1.622, 1 if span < 1.52 else 2
                    )
            trim(m, 0, 0.23, z + 2.562, span + 0.08, 0.155, SILL, 0.251)
            trim(m, 0, 0.266, z + h - 0.225, span + 0.116, 0.188, WHITE, 0.318)
            m.angles.pop()
        return
    if style == "courtvilla":
        for sign in (-1, 1):
            boxes(m, sign * w * 0.26, z, h, 2.326, WHITE)
            quoins(m, sign * (w / 2 - 0.194), z, h)
        m.angles.append((np.pi / 2, w / 2, 2.984))
        entrance(m, 0, z, 0.968, INK, False)
        rooflet(m, 0, z + 2.313, 1.736, 0.786, 0.432, SLATE)
        m.angles.pop()
        return
    if style == "villa" and not hand:
        for sign in (-1, 1):
            for t in (0.836, h - 2.234):
                sash(m, sign * w * 0.312, z + t, 1.561, 0.167, 1.617)
        sash(m, 0, z + h - 2.226, 1.075, 0.157, 1.595, 1)
        entrance(m, 0, z, 1.011, BLUE if n == "96" else INK, True)
        if n == "91":
            trim(m, 0, 0.181, z + 2.768, w, 0.159, WHITE, 0.214)
        return
    if style == "boarded":
        trim(m, 0, 0.061, z + 2.693, w, h - 2.694, SLATE, 0.081)
        for j in range(int((h - 2.7) / 0.165)):
            trim(m, 0, 0.083, z + 2.7 + j * 0.165, w, 0.046, GREY, 0.062)
        for u in (-2.906, 0, 2.906):
            win(m, u, z + h - 1.931, 1.24, 1.418)
        for u in (-2.582, 2.582):
            win(m, u, z + 0.879, 2.842, 1.255, 3)
        entrance(m, 0, z, 0.97, WHITE, False)
        return
    if style == "sun":
        trim(m, 0, 0.504, z - 0.308, w - 0.021, 2.972, WHITE, 0.556)
        win(m, x, z + 0.659, 2.874, 1.697, 4, 2, WHITE, 0.646)
        m.angles.append((0, dx, -0.526))
        entrance(m, 0, z, 0.864, WHITE, False)
        m.angles.pop()
        rooflet(m, 0, z + 2.518, w, 0.979, 0.479, GREY)
        win(m, x, z + h - 1.894, 1.544, 1.271)
        win(m, dx, z + h - 1.894, 0.729, 1.271, 1)
        return
    if style == "garage":
        trim(m, -5.654, -0.421, z - 0.253, 3.979, 2.554, WHITE, 0.322)
        for i in range(11):
            panel(m, -5.654, -0.407, z + 0.093 + 0.195 * i, 3.864, 0.024, GREY)
        win(m, -5.646, z + h - 1.962, 2.667, 1.308, 3, 2, WHITE, -0.403)
        win(m, -1.331, z + h - 1.836, 0.872, 1.279, 1, 2, WHITE)
        arch(m, -1.446, z + 1.609, 1.303, 0.719, 0.127, SILL, INK, 0.154)
        trim(m, -1.446, 0.124, z - 0.129, 1.335, 1.774, INK, 0.164)
        trim(m, -1.442, 0.14, z + 0.066, 0.887, 1.862, OAK, 0.083)
        for lower in (0.814, h - 2.054):
            win(m, 1.537, z + lower, 2.047, 1.422, 3, 2, WHITE)
        return
    entrance(
        m,
        dx,
        z,
        0.929,
        WHITE if n in ("9", "11", "17", "19", "39") else INK,
        style == "corner" and n not in ("17", "19"),
    )
    if style == "corner":
        quoins(m, -hand * (w * 0.5 - 0.179), z, h)
        if n == "9":
            for t in (0.851, h - 2.047):
                sash(m, x, z + t, 1.798)
            trim(m, 0, 0.161, z + 2.773, w, 0.152, SILL, 0.164)
        else:
            boxes(m, x, z, h, 2.215, WHITE if n != "11" else PAINT["pink"])
            if n in ("17", "19"):
                # One deep paired porch with white reveals under a dark hood.
                start = hand * w * 0.5
                mid = start - hand * 0.883
                trim(m, mid, 1.083, 16.849, 1.766, 0.141, WHITE, 1.096)
                trim(
                    m,
                    start - hand * 1.654,
                    1.062,
                    z - 0.244,
                    0.186,
                    17.095 - z,
                    WHITE,
                    1.084,
                )
                if n == "19":
                    trim(m, start, 1.054, z - 0.465, 0.208, 17.316 - z, WHITE, 1.081)
                rooflet(m, mid, 17.012, 1.757, 1.209, 0.464, SLATE)
        if n in ("17", "19"):
            sash(m, dx, z + h - 2.053, 0.667, 0.169, 1.479, 1)
    elif style == "facet":
        bay(m, x, z, 2.903, "double", h - 0.121, BRICK, INK)
        sash(m, dx, z + h - 2.127, 0.978)
    else:
        for t in (0.619, h - 2.294):
            sash(m, x, z + t, 1.485, 0.187, 1.714)
        sash(m, dx, z + h - 2.233, 0.821, 0.174, 1.621, 1)
        if style == "stock":
            trim(m, 0, 0.138, z + 2.794, w, 0.152, WHITE, 0.21)
            quoins(m, -hand * (w * 0.5 - 0.216), z, h)


def detached(m, s, w, h, q):
    n = s["number"]
    z = s["ground"]
    hand = s["door"]
    style = s["style"]
    if style == "low":
        entrance(m, -2.29, z, 1.004, WHITE, False)
        win(m, 1.134, z + 0.681, 3.584, 1.578, 4)
        return
    if style == "pair":
        trim(m, 0, 0.377, z + 2.617, w - 0.041, h - 2.693, WHITE, 0.463)
        trim(m, 0, 0.505, z + 2.574, w, 0.122, SILL, 0.572)
        for t, d in ((0.948, 0.141), (h - 1.949, 0.521)):
            win(m, -hand * 0.712, z + t, 2.589, 1.332, 3, 2, WHITE, d)
        entrance(m, hand * w * 0.317, z, 0.892, WHITE, False)
        if n == "12A":
            pitch = (s["ridge"] - s["eave"]) * 2 / s["split"]
            for a, c in ((0.587, WHITE), (0.491, DARK)):
                m.poly(
                    [
                        (
                            u * a - 1.305,
                            3.425 + v * a,
                            z + h + (3.425 + v * a) * pitch + 0.104 - a * 0.086,
                        )
                        for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                    ],
                    c,
                    "plain",
                )
        return
    if style == "wing":
        for t in (0.747, h - 2.076):
            win(m, 0, z + t, 2.31, 1.415, 3)
        m.angles.append((0, hand * (w / 2 + 1.097), 1.157))
        entrance(m, 0, z, 0.923, INK, False)
        win(m, 0, z + h - 1.926, 1.112, 1.317)
        rooflet(m, 0, z + 2.409, 1.704, 0.717, 0.271, SLATE)
        m.angles.pop()
        return
    if style in ("new", "strip"):
        dx = w * hand * 0.218
        entrance(m, dx, z, 0.92, WHITE if n != "94" else BLUE, False)
        rooflet(m, dx, z + 2.252, 1.607, 0.67, 0.193, BLUE if n == "94" else GREY)
        win(m, dx, z + h - 1.957, 1.512, 1.222)
        if style == "strip":
            for t in (0.839, h - 2.036):
                win(m, -dx, z + t, 2.155, 1.375, 3)
        elif n == "92A":
            win(m, -dx, z + h - 2.497, 1.577, 2.146)
            for j in range(12):
                trim(
                    m,
                    -dx + (j - 5.5) * 0.167,
                    0.33,
                    z + h - 2.618,
                    0.043,
                    1.085,
                    INK,
                    0.045,
                )
            trim(m, -dx, 0.366, z + h - 1.567, 1.951, 0.076, INK, 0.107)
            win(m, -dx, z + 0.896, 1.508, 1.36)
        else:
            trim(m, -dx, 0.079, z + 0.694, 1.487, h - 1.039, (103, 119, 96), 0.086)
            for t in (0.796, 2.273, h - 1.679):
                win(m, -dx, z + t, 1.335, 1.212, 1, 1, WHITE, 0.189)
        return
    # The recess depth and the outside edge of the projecting bay are
    # independent OSM measurements on these detached houses.
    stepped = n in ("71", "73", "76", "78", "80", "82", "88", "90")
    x = 0 if stepped else -hand * w * 0.142
    dx = hand * (w * 0.5 + 1.129) if stepped else hand * w * 0.297
    depth = min((a[1] for a in q if a[1] > 0.229), default=0) if stepped else 0
    width = min(w * 0.789, 3.543)
    bay(m, x, z, width, "double", h - 0.157, BRICK, INK)
    for j in range(8):
        panel(
            m,
            x,
            0.668,
            z + 2.504 + j * 0.089,
            width * 0.611,
            0.081,
            (162, 67, 46) if n in ("78", "90") else (107, 78, 55),
            "tile",
        )
    if style == "gable":
        gable(
            m,
            x,
            0.759,
            z + h - 0.155,
            width + 0.531,
            1.311,
            WHITE if n != "71" else OAK,
        )
    m.angles.append((0, dx, depth - 0.06))
    entrance(
        m, 0, z, 0.961, (172, 41, 33) if n == "90" else WHITE, n not in ("88", "90")
    )
    if n in ("88", "90"):
        rooflet(m, 0, z + 2.327, 2.238, 0.941, 0.769, BRICK)
    win(m, 0, z + h - 2.116, 1.048, 1.527)
    m.angles.pop()
    if n == "73":
        for t in (0.837, h - 2.102):
            win(m, 5.357, z + t, 1.613, 1.337, 2, 2, WHITE, -0.237)


def hipped(m, site, bounds, z, eave, ridge, c, role, *, hip_run=None):
    # Subdivide each face of the hip at every surveyed corner instead of
    # stretching a rectangular roof across open access or a dropped wing.
    x, y, r, t = bounds
    mid = (y + t) * 0.5
    cut = hip_run or min((r - x) * 0.273, (t - y) * 0.447)
    a, b, d, f = (x, y), (r, y), (r, t), (x, t)
    u, v = (x + cut, mid), (r - cut, mid)

    def rise(q):
        return eave + max(
            0, min((q[0] - x) / cut, (r - q[0]) / cut, 1 - abs(q[1] - mid) / (mid - y))
        ) * (ridge - eave)

    for facet in ((a, b, v, u), (b, d, v), (d, f, u, v), (f, a, u)):
        for part in sh.get_parts(site.intersection(sh.Polygon(facet))):
            if part.area < 0.001:
                continue
            part = sh.orient_polygons(part)
            for A, B in pairwise(part.exterior.coords):
                m.poly([(*A, z), (*B, z), (*B, rise(B)), (*A, rise(A))], c, role)
            for face in sh.get_parts(sh.constrained_delaunay_triangles(part)):
                m.poly(
                    [
                        (*q, rise(q))
                        for q in list(sh.orient_polygons(face).exterior.coords)[:3]
                    ],
                    SLATE,
                    "tile",
                )


def obelisk_corner(m, s, p, q):
    # Surveyed chamfer on the church-side corner. The west and east
    # building IDs split one roof, with different ranges to the south.
    west = s["number"] == "16"
    z = s["ground"]
    brick = (137, 64, 46)
    x, _y, r, t = p.bounds
    e = 24.063
    if west:
        ends = (-7.88, 4.272)
        hipped(
            m,
            p,
            (ends[0], -0.095, ends[1], 6.396),
            z - 0.745,
            e,
            25.623,
            brick,
            "brick",
            hip_run=2.63,
        )
        # Lower rear falls towards a separate narrow walled yard.
        zone(
            m,
            p,
            (x - 0.04, 6.396, 1.958, t + 0.043),
            z - 0.733,
            21.396,
            22.864,
            brick,
            "brick",
            1,
        )
        zone(
            m,
            p,
            (1.958, 6.396, r + 0.041, t + 0.043),
            z - 0.731,
            20.32,
            20.705,
            brick,
            "brick",
            0,
        )
    else:
        hipped(
            m,
            p,
            (-2.737, -0.102, 9.387, 6.396),
            z - 0.739,
            e,
            25.623,
            brick,
            "brick",
            hip_run=2.63,
        )
        hipped(
            m,
            p,
            (-2.737, 6.396, r + 0.118, t + 0.042),
            z - 0.733,
            24.064,
            24.933,
            brick,
            "brick",
        )
    trim(m, 0, 0.186, e - 0.143, (4.97 if west else 5.3), 0.183, INK, 0.255)
    for j in (-1, 1):
        x = j * 1.187
        win(m, x, 21.747, 1.178, 1.604, 1, 2)
        trim(m, x, 0.172, 23.398, 1.382, 0.135, SILL, 0.185)
        trim(m, x, 0.188, 21.595, 1.389, 0.116, SILL, 0.226)
    trim(m, 0, 0.043, 21.233, 4.973 if west else 5.294, 0.173, (210, 193, 156), 0.079)
    if not west:
        entrance(m, -1.167, z + 0.09, 0.945, WHITE, False)
        win(m, 1.157, z + 0.773, 1.174, 1.544, 1, 2)
        trim(m, 2.568, 0.127, z - 0.41, 0.089, e - z + 0.313, DARK, 0.149)
        frame(m, q[1], q[2])
        win(m, 0.047, 21.78, 1.051, 1.319)
        m.angles.pop()
        return
    win(m, -1.141, z + 0.947, 1.141, 1.5, 1, 2)
    win(m, 1.138, z + 0.944, 1.18, 1.505, 1, 2)
    for i in (4, 5):
        width = frame(m, q[i], q[i + 1])
        trim(m, 0, 0.167, e - 0.13, width + 0.04, 0.157, INK, 0.216)
        if i == 4:
            # Pale infill in the former corner arch with a narrow vent.
            trim(m, 0, 0.071, z - 0.265, 1.716, 2.413, SILL, 0.094)
            arch(m, 0, z + 2.143, 1.717, 0.771, 0.089, brick, SILL, 0.117)
            trim(m, 0, 0.123, z + 2.312, 0.289, 0.362, GREY, 0.113)
            for j in range(5):
                trim(m, 0, 0.144, z + 2.333 + 0.069 * j, 0.271, 0.031, SILL, 0.106)
            trim(m, 0.942, 0.115, z - 0.46, 0.086, e - z + 0.346, INK, 0.148)
        else:
            trim(m, 0, 0.082, 21.23, width, 0.187, (210, 193, 156), 0.119)
            trim(m, -0.313, 0.061, 21.755, 1.493, 1.708, SILL, 0.093)
            trim(m, -0.313, 0.089, 21.799, 1.249, 1.611, (213, 207, 182), 0.106)
            for h in (21.641, 23.44):
                trim(m, -0.313, 0.147, h, 1.618, 0.142, SILL, 0.179)
            trim(m, -0.313, 0.116, 22.743, 1.324, 0.071, WHITE, 0.127)
            entrance(m, 1.074, z - 0.038, 0.912, WHITE, False)
            trim(m, 1.075, 0.188, z + 2.146, 1.196, 0.128, WHITE, 0.224)
        m.angles.pop()
    frame(m, q[0], q[1])
    win(m, 0.913, z + 0.81, 1.278, 1.158)
    m.angles.pop()
    frame(m, q[7], q[8])
    trim(m, 0, 0.092, z - 0.513, 3.041, 2.34, (159, 59, 36), 0.166, "brick")
    trim(m, 0, 0.125, z + 1.781, 3.102, 0.096, SLATE, 0.196)
    m.angles.pop()


def obelisk_court(m, s, p):
    z = s["ground"]
    zone(
        m,
        p,
        (-4.031, -0.005, 4.023, 8.489),
        z - 0.58,
        22.678,
        24.701,
        BRICK,
        "brick",
        1,
    )
    zone(
        m,
        p,
        (-4.031, 8.489, 4.023, 11.32),
        z - 0.551,
        20.119,
        20.794,
        BRICK,
        "brick",
        0,
    )
    # The last photograph of 20B faces the shared driveway.
    trim(m, 0, 0.083, z + 2.528, 7.208, 2.472, (57, 55, 58), 0.112)
    for i in range(19):
        trim(m, 0, 0.095, z + 2.631 + i * 0.124, 7.213, 0.019, (40, 38, 43), 0.043)
    for i in (-1, 0, 1):
        win(m, i * 2.216, z + 3.611, 1.175, 1.099, 2 if i else 1, 1, WHITE, 0.207)
    trim(m, 0, 0.275, 22.503, 8.068, 0.183, WHITE, 0.384)
    trim(m, 0, 0.437, z + 2.292, 7.923, 0.233, WHITE, 0.461)
    win(m, 1.974, z + 0.732, 2.343, 1.431, 3, 1)
    trim(m, -1.734, 0.084, z - 0.217, 3.844, 2.547, DARK, 0.108)
    for x in (-3.639, -2.683, -1.818, -0.636, 0.128):
        trim(m, x, 0.22, z - 0.167, 0.089, 2.49, WHITE, 0.277)
    win(m, -2.268, z + 0.188, 0.718, 1.941, 1, 2, WHITE, 0.217)
    win(m, -1.252, z + 1.943, 1.096, 0.213, 1, 1, WHITE, 0.206)
    trim(m, 0.413, 0.192, z - 0.135, 0.115, 2.474, INK, 0.258)
    frame(m, (1, 8.489), (-1, 8.489))
    for x in (-2.131, 1.051):
        win(m, x, z + 3.378, 1.721, 0.961, 2, 1)
    m.angles.pop()
    frame(m, (1, 11.251), (-1, 11.251))
    win(m, 0.843, z + 0.768, 2.053, 1.384, 2, 1)
    win(m, -1.879, z + 0.166, 1.863, 1.966, 2, 1)
    m.angles.pop()


def obelisk_stock_pair(m, s, p):
    z = s["ground"]
    hand = s["door"]
    x, _y, r, t = p.bounds
    left, right = (-2.882, 8.631) if hand > 0 else (-8.642, 2.937)
    # Both doorways share a portico and one low hip. The wings beyond
    # step down separately, with the longer tail at 51.
    hipped(
        m,
        p,
        (left, -0.105, right, 8.261),
        z - 0.727,
        25.641,
        27.736,
        (188, 150, 92),
        "brick",
        hip_run=3.357,
    )
    run = min(11.664, t)
    zone(
        m,
        p,
        (x - 0.038, 8.261, r + 0.067, run),
        z - 0.673,
        24.013,
        25.611,
        BRICK,
        "brick",
        1,
    )
    zone(
        m,
        p,
        (x - 0.038, run, r + 0.067, t + 0.054),
        z - 0.753,
        21.903,
        22.926,
        BRICK,
        "brick",
        1,
    )
    colour = (115, 71, 42) if hand < 0 else WHITE
    for x in (-hand * 1.414, hand * 0.863):
        trim(m, x, 0.056, 23.341, 1.425, 1.938, WHITE, 0.098)
        for sign in (-1, 1):
            win(m, x + sign * 0.315, 23.466, 0.457, 1.614, 1, 2, colour, 0.177)
    trim(m, 0, 0.116, 23.269, 5.668, 0.153, SILL, 0.174)
    trim(m, 0, 0.146, z - 0.474, 5.671, 0.887, SILL, 0.19)
    trim(m, 0, 0.354, 25.523, 5.717, 0.182, INK, 0.416)
    for j in range(9):
        trim(m, (j - 4) * 0.602, 0.254, 25.342, 0.117, 0.219, SILL, 0.328)
    x = -hand * 1.417
    trim(m, x, 0.09, z + 0.377, 1.773, 2.518, SILL, 0.168)
    win(m, x, z + 0.524, 1.426, 2.193, 2, 1, colour, 0.208)
    trim(m, x, 0.244, z + 2.287, 1.444, 0.079, colour, 0.144)
    trim(m, x, 0.212, z + 2.871, 1.975, 0.173, SILL, 0.304)
    for j in range(15):
        b = 0.436 if j % 2 == 0 else 0.269
        trim(
            m,
            -hand * (2.813 - 0.5 * b),
            0.131,
            z + 0.382 + j * 0.36,
            b,
            0.331,
            SILL,
            0.163,
        )
    u = hand * 1.852
    entrance(
        m, u, z + 0.319, 1.095, (148, 162, 164) if hand > 0 else (135, 60, 35), False
    )
    win(m, u, z + 2.573, 1.088, 0.369, 2, 1, WHITE, 0.181)
    trim(m, hand * 1.806, 1.127, 22.806, 2.038, 0.455, SILL, 1.212)
    for a in (0.962, 2.695):
        trim(m, hand * a, 1.068, z + 0.29, 0.244, 2.819, SILL, 0.27)
    for j in range(3):
        trim(
            m,
            u,
            1.669 - j * 0.239,
            z - 0.429,
            1.803,
            0.584 + j * 0.101,
            (145, 93, 69),
            1.72 - j * 0.238,
        )
    stack(m, -hand * 2.452, 3.961, 26.774)
    # Ground-level rear light centred on each measured rear edge.
    frame(
        m,
        (2.873, 17.993) if hand > 0 else (1.555, 14.603),
        (-0.503, 17.992) if hand > 0 else (-2.687, 14.634),
    )
    win(m, 0, z + 0.731, 1.249, 1.139)
    m.angles.pop()
    garden(m, s, 5.679)


def obelisk_bow(m, s, p):
    z = s["ground"]
    brick = (133, 68, 52)
    hipped(
        m,
        p,
        (-3.478, -0.042, 3.549, 9.847),
        z - 0.775,
        22.716,
        24.781,
        brick,
        "brick",
        hip_run=3.168,
    )
    hipped(
        m,
        p,
        (-8.152, 0.598, -3.478, 6.631),
        z - 0.739,
        22.703,
        24.598,
        brick,
        "brick",
        hip_run=1.995,
    )
    zone(
        m,
        p,
        (-8.151, 6.631, -3.478, 13.079),
        z - 0.784,
        20.292,
        21.064,
        brick,
        "brick",
        0,
    )
    zone(
        m,
        p,
        (-3.478, 9.847, 3.564, 13.079),
        z - 0.783,
        20.281,
        20.582,
        brick,
        "brick",
        0,
    )
    # Garage left and two separate arches either side of the step.
    frame(m, (-8.076, 0.627), (-3.481, 0.627))
    trim(m, -0.685, 0.095, z - 0.359, 2.539, 2.588, WHITE, 0.142)
    for j in range(10):
        trim(m, -0.685, 0.118, z + 0.092 + j * 0.202, 2.477, 0.024, SILL, 0.135)
    win(m, -0.665, z + 3.141, 2.159, 1.529, 3, 1)
    trim(m, -0.664, 0.158, z + 4.347, 2.219, 0.065, WHITE, 0.109)
    win(m, 1.366, z + 3.279, 0.784, 1.333, 1, 2)
    entrance(m, 1.339, z + 0.126, 0.993, WHITE, True)
    trim(m, 0, 0.261, 22.588, 4.746, 0.153, SILL, 0.301)
    m.angles.pop()
    entrance(m, -2.251, z + 0.124, 0.939, DARK, True)
    arch(m, -2.251, z + 1.958, 1.492, 0.748, 0.231, brick, INK, 0.186)
    win(m, -2.178, z + 3.234, 0.854, 1.306, 1, 2)
    # Tile-hung bow confirmed in the left edge of the No 41 view.
    curve = [
        (1.128 + 1.951 * np.sin(a), 0.017 - 0.836 * np.cos(a))
        for a in np.linspace(-np.pi * 0.5, np.pi * 0.5, 8)
    ]
    for a, b in pairwise(curve):
        span = frame(m, a, b)
        trim(m, 0, 0.049, z - 0.477, span + 0.036, 5.72, brick, 0.159, "brick")
        trim(m, 0, 0.073, z + 2.349, span + 0.024, 0.841, (144, 90, 70), 0.136, "tile")
        for i in range(4):
            trim(
                m,
                0,
                0.097,
                z + 2.472 + 0.174 * i,
                span + 0.026,
                0.027,
                (103, 62, 51),
                0.11,
            )
        for h in (0.763, 3.384):
            win(m, 0, z + h, span - 0.136, 1.459, 1, 1, WHITE, 0.149)
            trim(m, 0, 0.167, z + h + 1.098, span - 0.092, 0.049, WHITE, 0.121)
        trim(m, 0, 0.126, 22.54, span + 0.051, 0.165, SILL, 0.277)
        m.angles.pop()
    m.poly([(*a, 22.694) for a in curve], SLATE, "tile")
    trim(m, 0, 0.236, 22.593, 6.992, 0.144, WHITE, 0.31)
    frame(m, (3.514, 9.803), (-2.721, 9.809))
    for x in (-1.472, 1.472):
        win(m, x, z + 0.807, 1.279, 1.248)
        win(m, x, z + 3.231, 1.171, 1.281)
    m.angles.pop()
    frame(m, (-3.999, 12.968), (-8.07, 12.984))
    win(m, 0, z + 0.787, 1.389, 1.127)
    m.angles.pop()


def garden_gable(m, s, w, p, q):
    from west_gate import prism

    # No 20C faces the street. Its gable projects nearly 1.8 m beyond
    # the end of the neighbour's lower garden wing, overlooking 20B.
    z = s["ground"]
    front = p.intersection(sh.box(-3, -0.1, 3, 5.954))
    rear = p.intersection(sh.box(-3, 5.954, 3, 12.6))
    prism(m, front, z - 0.92, 26.384, BRICK, "brick", 1, 3.694, 0.524, SLATE)
    prism(m, rear, z - 0.92, 25.655, (121, 76, 59), "brick", 0, -0.156, 0.513, SLATE)
    detached(m, s, w, 24.45 - z, q)
    trim(m, 0, 0.194, 24.349, w + 0.082, 0.198, SILL, 0.256)
    span = frame(m, q[0], q[1])
    win(m, -1.359, 22.635, 1.097, 1.442, 1, 2, INK)
    trim(m, -1.355, 0.183, 24.166, 1.372, 0.173, GREY, 0.207)
    trim(m, 0.819, 0.134, z - 0.727, 0.095, 24.372 - z + 0.698, SILL, 0.167)
    trim(m, 1.691, 0.134, 24.286, 1.818, 0.081, SILL, 0.164)
    for sign, offset in ((-1, 0.074), (1, -0.074)):
        h = 25.649
        pts = [
            (0.122, -0.127, h),
            (sign * span / 2, -0.127, 24.306 + offset),
            (sign * span / 2, -0.127, 24.435 + offset),
            (0.122, -0.127, h + 0.125),
        ]
        m.poly(pts if sign > 0 else pts[::-1], SILL, "paint")
    m.angles.pop()
    frame(m, q[1], q[2])
    win(m, 0.069, 22.799, 1.167, 1.266, 2, 1)
    trim(m, 0, 0.212, 24.303, 1.846, 0.207, WHITE, 0.284)
    m.angles.pop()


def mirabella_corner(m, s, p):
    """The existing yellow house on SCC 14/01354/FUL p14, not the new houses."""
    from city_swift import crossing
    from precinct_north import logo, rod
    from west_gate import prism

    z = s["ground"]
    wall = (217, 182, 85)
    window = (57, 49, 38)
    brick = (128, 59, 38)
    e = 20.189
    rise = 0.631
    # Keep the two slanted edges of the actual footprint through all returns.
    a, b, c, d, f, g, h, i = np.array(p.exterior.coords)[:-1]
    j = b + [0, 1.303]
    k = np.array([g[0], j[1]])
    l = c + (d - c) * (g[1] - c[1]) / (d[1] - c[1])
    foot = sh.Polygon([a, b, j, k, g, h, i])
    # The street ridge turns south at the narrower rear hip.
    spine = np.array(
        [
            (0, 0, 22.001 - z),
            (0.641, 0, e - z + 0.641 * 4.784),
            (-0.641, 0, e - z + 0.641 * 4.799),
            (0, rise, e - z),
            (0, -rise, e - z + rise * 5.681),
        ]
    )
    hip = np.array(
        [
            (0, 0, 21.934 - z),
            (0.641, 0, e - z + 0.641 * 4.784),
            (-0.641, 0, e - z + 0.641 * 0.641),
            (0, rise, e - z),
            (0, -rise, e - z + rise * 8.245),
        ]
    )
    crossing(m, foot, z, e, spine, hip, wall, (96, 89, 85), "paint")
    prism(
        m, sh.Polygon([b, c, l, g, k, j]), z - 0.836, 19.871, wall, "paint", roof=SLATE
    )
    prism(m, sh.Polygon([g, l, d, f]), z - 0.823, 17.302, wall, "paint", roof=SLATE)
    trim(m, 0, 0.072, e - 0.162, 9.7, 0.184, WHITE, 0.216)
    for x in (-4.651, 4.648):
        trim(m, x, 0.123, z - 0.255, 0.092, e - z + 0.182, WHITE, 0.108)
    for x in (-2.951, 0.053, 2.911):
        width = 2.087 if abs(x) > 1 else 1.093
        for h in [15.551, 18.291] if abs(x) > 1 else [18.291]:
            win(m, x, h, width, 1.363, 3 if width > 2 else 2, 1, window)
            trim(m, x, 0.146, h + 1.071, width, 0.054, window, 0.051)
    trim(m, 0.053, 0.069, 14.62, 1.108, 2.054, window, 0.129)
    arch(m, 0.053, 16.663, 1.103, 0.499, 0.186, WHITE, window, 0.168)
    for sign in (-1, 1):
        trim(m, 0.053 + 0.633 * sign, 0.141, 14.51, 0.169, 2.156, WHITE, 0.159)
        trim(
            m,
            0.053 + 0.215 * sign,
            0.141,
            15.577,
            0.344,
            0.812,
            (55, 69, 79),
            0.092,
            "glass",
        )
    m.box(0.056, -0.251, 14.107, 1.657, 0.578, 0.571, SILL, "stone")
    # The upper side opening is on the flat shoulder. The nearer return is blank.
    frame(m, (5.685, 3.963), (5.688, 8.247))
    win(m, 0.583, 18.016, 1.325, 1.218, 2, 1, window)
    trim(m, 0.582, 0.087, 14.24, 1.077, 2.062, window, 0.173)
    trim(m, 0, 0.069, 19.762, 4.32, 0.154, SLATE, 0.161)
    m.angles.pop()
    frame(m, (4.801, 0.013), (4.803, 3.953))
    trim(m, 0, 0.036, 16.248, 3.93, 0.072, wall, 0.123, "paint")
    trim(m, 0, 0.049, e - 0.143, 4.114, 0.152, WHITE, 0.179)
    m.angles.pop()
    frame(m, (0.64, 8.237), (-4.798, 8.235))
    for x in (-1.252, 1.512):
        win(m, x, 15.232, 1.324, 1.257, 2, 2, window)
        win(m, x, 18.216, 1.307, 1.247, 2, 2, window)
    m.angles.pop()
    # Front wall returns towards Mirabella Close. The gate leaves fold clear of access.
    m.box(5.921, -3.242, 14.016, 7.211, 0.228, 1.761, brick, "brick")
    m.box(5.921, -3.242, 15.772, 7.266, 0.274, 0.063, SILL, "stone")
    m.box(9.394, -0.889, 13.91, 0.241, 4.633, 1.889, brick, "brick")
    for x in (2.377, 5.661, 9.388, -2.574):
        m.box(x, -3.231, 14.077, 0.354, 0.368, 1.836, brick, "brick")
        m.box(x, -3.231, 15.891, 0.378, 0.394, 0.083, SILL, "stone")
    m.box(-3.866, -3.218, 14.097, 2.521, 0.258, 1.612, brick, "brick")
    m.box(-3.824, -3.214, 15.605, 2.484, 0.437, 0.837, (74, 88, 41), "plain")
    for x in (-2.567, 2.373):
        for h in (14.957, 15.319, 15.684):
            m.box(x, -2.132, h, 0.113, 1.758, 0.084, WHITE, "paint")
        for y in (-2.965, -1.346):
            m.box(x, y, 14.715, 0.106, 0.099, 1.045, WHITE, "paint")
        for a, b in ((14.943, 15.741), (15.741, 14.943)):
            rod(m, (x, -2.954, a), (x, -1.351, b), 0.047, WHITE, 6)
    trim(m, 7.499, 3.395, 15.086, 1.584, 0.424, WHITE, 0.062)
    logo(m, "MIRABELLA", 7.499, 3.442, 15.389, 1.335, 0.145, INK, None)
    logo(m, "CLOSE", 7.499, 3.442, 15.204, 0.75, 0.111, INK, None)


def obelisk_villa(m, s, p):
    """Detached historic house one door east of the yellow corner."""
    from west_gate import prism

    z = s["ground"]
    e = 21.057
    brick = (123, 68, 46)
    hipped(
        m,
        p,
        (-5.609, -0.028, 5.614, 6.635),
        z - 0.993,
        e,
        22.728,
        brick,
        "brick",
        hip_run=3.529,
    )
    # SCC 17/00798/FUL, P101 and A101. The existing centre step and
    # lateral kitchen plan are part of one polygon following the EA returns.
    p = p.union(
        sh.Polygon(
            [
                [-5.44, 9.728],
                [2.06, 9.728],
                [2.06, 5.922],
                [5.437, 5.922],
                [5.437, 2.53],
                [7.61, 2.53],
                [7.61, 12.506],
                [5.389, 12.506],
                [5.389, 12.971],
                [-5.44, 12.971],
            ]
        )
    )
    shoulder = p.intersection(sh.box(-6, 6.635, 5.437, 10.025))
    prism(m, shoulder, z - 0.976, 21.036, brick, "brick", 1, 6.635, 0.387, SLATE)
    below = p.difference(shoulder).difference(sh.box(-6, -1, 5.595, 6.635))
    prism(m, below, z - 1.205, 17.863, brick, "brick", roof=SLATE)
    trim(m, 0, 0.025, 14.642, 11.153, 6.283, (131, 106, 68), 0.081, "brick")
    trim(m, 0, 0.103, e - 0.153, 11.254, 0.118, SILL, 0.259)
    for x in (-3.179, 3.179):
        for h in (16.147, 18.991):
            sash(m, x, h, 1.178, 0.173, 1.647, 2)
    sash(m, 0, 18.991, 1.164, 0.173, 1.647, 2)
    # Offset stacks against the original hip return, not a mirrored pair.
    for x, y, w, top in ((-5.117, 3.376, 0.538, 23.112), (3.216, 5.993, 0.916, 23.472)):
        m.box(x, y, 20.827, w, 0.753, top - 20.827, brick, "brick")
        m.box(x, y, top - 0.162, w + 0.146, 0.865, 0.164, SILL, "stone")
        m.box(x, y, top - 0.018, 0.219, 0.219, 0.343, (164, 94, 71), "brick")
    arch(m, 0, 17.533, 1.238, 0.609, 0.157, SILL, DARK)
    trim(m, 0, 0.082, 15.124, 1.253, 2.424, (58, 54, 48), 0.119, "paint")
    for x in (-0.676, 0.676):
        trim(m, x, 0.093, 15.067, 0.137, 2.517, SILL, 0.157)
        trim(m, x * 0.347, 0.171, 16.287, 0.331, 0.898, (63, 79, 85), 0.052, "glass")
    m.box(0, -0.317, 14.452, 1.712, 0.719, 1.016, SILL, "stone")
    frame(m, (5.591, 2.53), (7.608, 2.53))
    win(m, 0, 16.15, 1.559, 0.792, 2, 1, INK)
    trim(m, 0, 0.067, 17.762, 2.073, 0.132, SILL, 0.219)
    m.angles.pop()
    frame(m, (5.389, 12.971), (-5.44, 12.971))
    win(m, 1.471, 15.229, 3.814, 2.114, 5, 1)
    entrance(m, -3.657, 15.269, 0.926, WHITE, False)
    trim(m, 0, 0.058, 17.767, 10.839, 0.141, SILL, 0.132)
    m.angles.pop()
    frame(m, (5.433, 10.025), (-5.555, 10.025))
    for x in (-4.094, -0.982, 3.184):
        win(m, x, 18.359, 0.924, 1.048, 2)
    m.angles.pop()
    frame(m, (7.61, 12.506), (5.389, 12.506))
    entrance(m, 0, 15.046, 0.851, WHITE, False)
    m.angles.pop()
    for x in (-3.623, -1.201, 1.221, 3.624):
        m.box(x, 11.54, 17.832, 0.966, 1.383, 0.164, SLATE, "tile")
        m.box(x, 11.54, 17.981, 0.779, 1.133, 0.064, (75, 95, 103), "glass")
    garden(m, s, 11.16)


def build(m, key):
    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    n = s["number"]
    style = s["style"]
    z = s["ground"]
    split = s["split"]
    eave = s["eave"]
    ridge = s["ridge"]
    h = eave - z
    c = PAINT[s["colour"]]
    role = "brick" if s["colour"] in ("red", "orange", "buff") else "paint"
    frame(m, s["a"], s["b"])
    if n in ("4", "6"):
        if n == "4":
            mirabella_corner(m, s, p)
        else:
            obelisk_villa(m, s, p)
        m.angles.pop()
        return
    if n in ("16", "16A", "20B", "39", "51", "53", "20C"):
        if n in ("16", "16A"):
            obelisk_corner(m, s, p, q)
        elif n in ("51", "53"):
            obelisk_stock_pair(m, s, p)
        elif n == "20B":
            obelisk_court(m, s, p)
        elif n == "20C":
            garden_gable(m, s, w, p, q)
        else:
            obelisk_bow(m, s, p)
        m.angles.pop()
        return
    if split >= t - 0.02:
        split = t + 0.025
    if n == "59":
        # The sold view predates application 10/01206/FUL. In 2024 a
        # transverse hip extends over the lobby, leaving a low strip at
        # the outer end of the garage. Keep the original plan perimeter.
        garage = p.intersection(sh.box(x - 0.04, 3.92, -2.35, split))
        low = garage.intersection(sh.box(x - 0.05, 3.91, -5.943, split))
        upper = garage.difference(low)
        zone(m, low, low.bounds, z - 0.729, z + 2.629, z + 2.837, BRICK)
        hipped(
            m,
            upper,
            (-5.975, 3.975, -0.552, 10.874),
            z - 0.746,
            26.042,
            27.716,
            BRICK,
            "brick",
            hip_run=2.564,
        )
        # Exposed red flank with the two historic stair lights.
        m.box(-2.366, 2.032, z - 0.502, 0.075, 4.064, 26.412 - z, BRICK, "brick")
        trim(m, -4.132, -3.962, 25.876, 3.682, 0.198, SILL, 0.231)
        trim(m, -5.942, -3.914, z + 2.707, 0.107, 3.351, DARK, 0.119)
        p = p.difference(garage)
        x = -2.35
    bounds = (x - 0.02, y - 0.003, r + 0.01, split)
    if n in ("59", "61,61A"):
        # Shared ridge and cornice run across the party line, despite
        # separate local bases and the 18 cm difference in ground datum.
        ends = (-2.388, 7.193) if n == "59" else (-7.161, 2.432)
        hipped(
            m,
            p,
            (ends[0], -0.02, ends[1], 10.853),
            z - 0.754,
            25.932,
            28.259,
            c,
            role,
            hip_run=4.59,
        )
        h = 25.932 - z
    elif n in (
        "79,81",
        "6",
        "29,31",
        "37",
        "87,87A",
        "88",
        "90",
        "91",
        "92",
        "94",
        "96",
    ):
        hipped(m, p, bounds, z - 0.754, eave, ridge, c, role)
    else:
        zone(m, p, bounds, z - 0.754, eave, ridge, c, role, 1)
    if split < t:
        zone(
            m,
            p,
            (x - 0.02, split, r + 0.01, t + 0.02),
            z - 0.761,
            s["rear"],
            s["rear"],
            c,
            role,
            1,
        )
    if n in ("72", "74", "78"):
        timber_pair(m, s, w, h)
    elif n in ("59", "61,61A"):
        yellow_pair(m, s, w, h)
    elif style == "ivy":
        villas(m, s, w, h)
    elif style in ("court", "dormer", "taylor", "holly"):
        blocks(m, s, w, h, q)
    elif style in ("low", "pair", "wing", "strip", "gable", "hip", "new"):
        detached(m, s, w, h, q)
    else:
        terrace(m, s, w, h, q)
    if style != "polygon":
        trim(m, 0, 0.205, z + h - 0.124, w + 0.018, 0.121, SLATE, 0.277)
        trim(m, -w * 0.474, 0.146, z - 0.227, 0.082, h + 0.137, SLATE, 0.108)
    if n in (
        "6",
        "9",
        "13",
        "17",
        "21",
        "22",
        "29,31",
        "33",
        "37",
        "41",
        "43",
        "47",
        "49",
        "51",
        "59",
        "75",
        "77",
        "87,87A",
        "88",
        "90",
        "91",
        "96",
    ):
        u = w * 0.303 if s["door"] >= 0 else -w * 0.303
        if n in ("33", "59"):
            u = w * 0.457
        stack(m, u, split * 0.475, ridge)
        if n in ("6", "87,87A", "96"):
            stack(m, -u, split * 0.474, ridge)
    if n not in ("33", "35", "59", "72", "74", "39"):
        garden(m, s, w)
    # Side and garden openings sit only on exposed edges. In particular
    # a right angle in a party wall is not itself evidence of a window.
    for a, b in pairwise(q):
        if b[0] - a[0] > -2.455 or min(a[1], b[1]) < t - 1.1:
            continue
        span = frame(m, a, b)
        high = s["rear"] if split < t else eave
        count = max(1, round(span / 2.713))
        for j in range(count):
            u = span * ((j + 0.5) / count - 0.5)
            if high - z > 2.462:
                win(m, u, z + 0.822, 1.209, 1.211)
            if high - z > 4.747:
                win(m, u, high - 1.833, 1.063, 1.189)
        m.angles.pop()
    m.angles.pop()
