"""Radstock Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden, projecting
from city_bryanston import survey
from city_florence import baystack
from city_manor import shrub
from city_obelisk import OAK, PAINT, gable, hipped, sash, stack
from city_swift import (
    BRICK,
    CREAM,
    DARK,
    GREY,
    INK,
    LEAF,
    SILL,
    SLATE,
    WHITE,
    entrance,
    locality,
    rooflet,
)
from old_high import arch
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, panel, rod
from west_bugle import zone
from west_gate import prism
from west_high import win

STUDY = json.loads(Path("studies/city-pass/radstock.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        if s["style"] == "buriton":
            _width, cent, axes = locality(s)
            for u in np.linspace(2.889, 10.001, 24):
                result.append([*(cent + axes @ np.array([u, -2.595])), 0.212])
        if "divider" in s:
            x, a, b = s["divider"]
            _w, cen, ax = locality(s)
            for d in np.arange(a, b + 0.11, 0.217):
                result.append([*(cen + ax @ [x, -d]), 0.164])
        if "wall" not in s:
            continue
        _w, cen, ax = locality(s)
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def senior(m, s, z, w, h, q):
    n = s["number"]
    if n == "C2414":
        # Later buff wing with a ramp, canopy and dark handrails.
        trim(m, 0, 0.097, z - 0.312, w, 6.28, PAINT["buff"], 0.161, "brick")
        for t in (0.894, h - 1.876):
            win(m, 1.498, z + t, 2.133, 1.345, 3)
        win(m, -1.735, z + h - 1.876, 1.235, 1.329)
        entrance(m, -1.464, z, 0.959, WHITE, False)
        trim(m, -1.428, 1.376, z + 2.513, 2.693, 0.193, WHITE, 1.451)
        for u in [-2.574, -0.281]:
            trim(m, u, 1.356, z - 0.196, 0.133, 2.788, WHITE, 0.178)
        trim(m, 1.468, 0.187, z + 2.79, 1.614, 0.782, WHITE, 0.195)
        for i, name in enumerate(("HOUSE", "BUTTERCUP")):
            sign(m, name, 1.456, 0.214, z + 2.981 + 0.359 * i, 1.428, 0.207, LEAF)
        for j in range(3):
            win(m, -4.274 - j * 1.115, z + 0.494, 1.017, 2.032, 2, 2, WHITE, -0.927)
        # Earlier stock wing across the recess.
        m.angles.append((0, -10.528, 0.071))
        for y in (0.816, h - 2.146):
            for x in (-1.155, 1.151):
                sash(m, x, z + y, 1.286, 0.144, 1.634)
        for u in (-2.586, 0.004, 2.562):
            trim(m, u, 0.128, z - 0.391, 0.244, h + 0.391, CREAM, 0.221)
        trim(m, 0, 0.193, z + 2.913, 6.629, 0.19, CREAM, 0.266)
        m.angles.pop()
        return
    # White pilaster heads and string courses are independent of the window plane.
    trim(m, -4.86, 0.054, z - 0.717, 2.561, h + 0.611, BRICK, 0.134, "brick")
    for v in (0.863, h - 2.211):
        for x in (-5.318, -4.231):
            sash(m, x, z + v, 0.656, 0.155, 1.434, 1)
        for x in (-1.431, 4.11):
            sash(m, x, z + v, 1.877, 0.154, 1.793, 3)
        if v > 2:
            sash(m, 1.382, z + v, 0.873, 0.16, 1.762, 1)
    for u in (-3.359, -2.684, -0.173, 0.36, 2.355, 2.859, 5.414, 6.027):
        for v in (-0.142, 3.294):
            trim(m, u, 0.188, z + v, 0.223, 3.181, WHITE, 0.206)
            trim(m, u, 0.258, z + v + 3.007, 0.355, 0.182, WHITE, 0.272)
            trim(m, u, 0.228, z + v, 0.291, 0.214, SILL, 0.227)
    for v in (3.057, h - 0.252):
        trim(m, 1.292, 0.245, z + v, 9.816, 0.244, WHITE, 0.259)
    entrance(m, 1.383, z, 1.158, WHITE, True)
    arch(m, 1.382, z + 2.181, 1.445, 0.569, 0.173, WHITE, DARK, 0.16)


def estate(m, s, w, z, q):
    style = s["style"]
    if style == "lowrise":
        for side in (-1, 1):
            trim(m, side * w * 0.47, 0.171, z - 0.49, 0.124, 5.983, GREY, 0.18)
        for x in (-w / 3, 0, w / 3):
            for delta in (-3.638, 3.638):
                for j in (0.87, 3.58):
                    win(m, x + delta, z + j, 2.637, 1.357, 3)
            for delta in (-0.537, 0.537):
                entrance(m, x + delta, z, 0.859, OAK, False)
            win(m, x, z + 3.781, 1.584, 1.014)
            trim(m, x, 0.611, z + 2.341, 2.471, 0.143, WHITE, 0.634)
        return
    if style == "laburnum":
        trim(m, 0, 0.075, z - 0.19, 5.423, 8.604, PAINT["buff"], 0.162, "brick")
        for j in range(3):
            v = z + j * 2.782
            for side in (-1, 1):
                for u in (4.604, 7.421):
                    win(m, u * side, v + 0.916, 2.716, 1.34, 3)
                win(
                    m,
                    (0.787 if j else 1.785) * side,
                    v + 1.087,
                    1.182,
                    1.019,
                    2,
                    2,
                    WHITE,
                    0.234,
                )
        for x in (-0.491, 0.491):
            win(m, x, z + 0.044, 0.937, 2.222, 1, 1, WHITE, 0.254)
        trim(m, 0, 0.667, z + 2.408, 5.527, 0.162, SLATE, 0.676)
        for x in (-2.699, 2.699):
            trim(m, x, 0.226, z - 0.138, 0.191, 2.587, WHITE, 0.233)
        return
    if style == "robere":
        cores = 3 if s["number"] == "C2407" else 2
        for side in (-1, 1):
            trim(
                m,
                side * (w * 0.5 - 2.026),
                0.086,
                z - 0.118,
                3.463,
                8.785,
                DARK,
                0.113,
                "tile",
            )
        for i in range(cores):
            x = w * ((i + 0.5) / cores - 0.5)
            for j in range(3):
                for delta in (-3.355, 3.355):
                    win(
                        m,
                        x + delta,
                        z + 0.927 + j * 2.847,
                        3.341,
                        1.335,
                        3,
                        2,
                        WHITE,
                        0.219,
                    )
                if j:
                    win(m, x, z + 1.138 + j * 2.847, 1.389, 1.07, 2)
            for delta in (-0.41, 0.41):
                trim(m, x + delta, 0.132, z + 0.052, 0.781, 2.128, (108, 45, 38), 0.176)
                panel(
                    m, x + delta, 0.155, z + 0.849, 0.549, 1.192, (91, 98, 111), "glass"
                )
            trim(m, x, 0.481, z + 2.226, 2.115, 0.171, DARK, 0.492)
            trim(m, x, 0.625, z - 0.348, 2.126, 0.424, GREY, 0.669)
            trim(m, x + 1.185, 0.114, z + 1.29, 0.475, 0.262, CREAM, 0.115)
            sign(m, "ROBERE", x + 1.185, 0.14, z + 1.434, 0.437, 0.102, DARK)
        return
    # Wider three-storey side wings at 25-27.
    for a, b in pairwise(q):
        if b[0] - a[0] < 3:
            continue
        span = frame(m, a, b)
        for j in range(3):
            count = round(span / 3.382)
            for k in range(count):
                x = span * ((k + 0.5) / count - 0.5)
                if j == 0 and count == 3 and k == 1:
                    entrance(m, 0, z, 1.165, DARK, False)
                else:
                    win(m, x, z + 0.862 + j * 2.778, 1.816, 1.315, 3)
        m.angles.pop()


def buriton(m, w, z, h):
    for x in [-w * 0.479, -2.681, 2.681, w * 0.479]:
        for i in range(15):
            trim(
                m,
                x,
                0.427 if abs(x) < 3 else 0.143,
                z + i * 0.387,
                0.663 if i % 2 else 0.396,
                0.371,
                BRICK,
                0.158,
                "brick",
            )
    trim(m, 0, 0.132, z + 2.774, w, 0.177, BRICK, 0.199, "brick")
    trim(m, 0, 0.361, z - 0.338, 5.323, h + 0.371, PAINT["buff"], 0.376, "brick")
    trim(m, 0, 0.436, z + 2.774, 5.367, 0.189, BRICK, 0.163, "brick")
    gable(m, 0, 0.466, z + h - 0.056, 5.661, 1.775, PAINT["buff"])
    trim(m, 0, 0.492, z + h + 0.614, 0.469, 0.331, BRICK, 0.099, "brick")
    # The narrow return window faces the side path below the hip.
    m.angles.append((np.pi * 0.5, w * 0.5, 3.727))
    win(m, 0, z + 0.842, 1.249, 1.404, 2, 1, OAK, 0.139)
    trim(m, 0, 0.068, z + 2.774, 7.422, 0.176, BRICK, 0.137, "brick")
    m.angles.pop()
    for j in (0.798, h - 1.943):
        for i, x in enumerate((-7.39, -4.441, -1.674, 1.674, 4.446, 7.39)):
            win(
                m,
                x,
                z + j,
                1.44 if i in (1, 4) else 2.008,
                1.389,
                2 if i in (1, 4) else 3,
                1,
                OAK,
                0.516 if abs(x) < 2 else 0.198,
            )


TERRACOTTA = (147, 73, 54)
ALMOND = (221, 192, 153)
STONE = (173, 163, 141)
EMPRESS = (74, 51, 44)
SAGE = (113, 116, 101)


def cap(m, x, z, width, front, back, rise, c):
    """Clipped hip with a short ridge at the wall."""
    a, b = (x - width / 2, -front, z), (x + width / 2, -front, z)
    c1, d = (x + width / 2, back, z), (x - width / 2, back, z)
    u, v = (x - width * 0.106, back, z + rise), (x + width * 0.106, back, z + rise)
    for points in ([a, b, v, u], [b, c1, v], [a, u, d]):
        m.poly(points, c, "tile")
    for p, q in ((a, u), (b, v)):
        rod(m, p, q, 0.054, c)
    trim(m, x, front + 0.033, z - 0.125, width + 0.086, 0.139, WHITE, 0.218)
    for side in (-1, 1):
        trim(
            m,
            x + side * width * 0.494,
            front,
            z - 0.122,
            0.131,
            0.132,
            WHITE,
            back + front,
        )
    m.poly(
        [
            (x - width / 2, -front, z),
            (x - width / 2, back, z),
            (x + width / 2, back, z),
            (x + width / 2, -front, z),
        ],
        CREAM,
        "paint",
    )


def aerial(m, x, d, z):
    rod(m, (x, -0.034, z - 0.246), (x, -d, z), 0.031, DARK)
    for a, b in pairwise(np.linspace(0, 2 * np.pi, 16)):
        m.poly(
            [
                (x, -d, z),
                (x + 0.209 * np.cos(a), -d - 0.042, z + 0.199 * np.sin(a)),
                (x + 0.209 * np.cos(b), -d - 0.042, z + 0.199 * np.sin(b)),
            ],
            GREY,
            "paint",
        )


def sash_bay(m, s, w, h, q):
    n = s["number"]
    z = s["ground"]
    pair = n in ("13", "15")
    x = 0.819 if not pair else -0.053 if n == "15" else 0.051
    c = ALMOND if n == "13" else WHITE if n == "15" else PAINT["red"]
    lining = (77, 79, 77) if n == "15" else WHITE
    # Brick or rendered infill on three facets, with separate narrow sash reveals.
    half = 1.544 if pair else 1.473
    bw = 0.831 if pair else 0.817
    outer = 0.758 if pair else 0.655
    corners = [(x - half, 0.026), (x - bw, -outer), (x + bw, -outer), (x + half, 0.026)]
    prism(
        m,
        sh.Polygon(corners),
        z - 0.537,
        z + h,
        c,
        "paint" if pair else "brick",
        roof=None,
    )
    for i, (a, b) in enumerate(pairwise(corners)):
        width = frame(m, a, b)
        span = 1.021 if i == 1 else 0.452
        for j in (0, 1):
            base = z + (0.855 if pair else 0.709) + j * (h * 0.471)
            win(m, 0, base, span, 1.733, 1, 2, WHITE, 0.142)
            trim(m, 0, 0.194, base + 1.765, span + 0.183, 0.121, lining, 0.173)
            trim(m, 0, 0.221, base - 0.126, span + 0.189, 0.102, lining, 0.206)
            if not pair:
                trim(m, 0, 0.078, base + 1.794, width, 0.143, WHITE, 0.111)
        m.angles.pop()
    if pair:
        cap(m, x, z + h + 0.128, 3.596, 1.016, 1.291, 1.146, TERRACOTTA)
        for a, b in pairwise(q):
            if b[0] - a[0] > 0.737 and abs(a[1] - 4) < 0.25:
                frame(m, a, b)
                if n == "13":
                    trim(
                        m, -0.488, 0.219, z - 0.34, 0.235, 2.685, BRICK, 0.249, "brick"
                    )
                entrance(m, 0, z, 0.789, WHITE, False)
                rooflet(m, 0, z + 2.326, 1.151, 0.673, 0.368, EMPRESS)
                win(m, 0, z + h - 2.014, 0.541, 1.469, 1, 2, WHITE, 0.153)
                m.angles.pop()
        if n == "15":
            aerial(m, 1.832, 0.189, z + 3.596)
            trim(m, -0.398, 0.878, z + 2.815, 0.326, 0.506, WHITE, 0.056)
            trim(m, -0.399, 0.914, z + 3.139, 0.133, 0.151, (54, 92, 139), 0.034)
            sign(m, "P", -0.398, 0.938, z + 3.213, 0.112, 0.104, WHITE)
            for h1 in [2.904, 2.972]:
                trim(m, -0.397, 0.929, z + h1, 0.265, 0.032, INK, 0.023)
        return
    gable(m, x, 0.832, z + h + 0.032, 3.668, 1.344, WHITE)
    for dx in (-1.796, 1.796):
        rod(m, (x + dx, -0.89, z + h + 0.064), (x, -0.89, z + h + 1.393), 0.053, SLATE)
    entrance(m, -1.687, z, 0.947, WHITE)
    trim(m, -1.693, 0.279, z + 2.392, 1.776, 0.163, WHITE, 0.297)
    win(m, -1.698, z + h - 2.047, 0.734, 1.574, 1, 2, WHITE, 0.17)
    stack(m, 2.176, 3.714, z + h + 1.069)
    for dx, r in [(-0.495, 0.46), (0.143, 0.554), (0.94, 0.51), (1.67, 0.381)]:
        shrub(m, dx, 2.127, z - 0.055, r, 1.962 - r * 0.31)
    frame(m, (w / 2, 0), (w / 2, 4.114))
    aerial(m, -0.723, 0.206, z + 4.77)
    m.angles.pop()


def detached23(m, w, z, h):
    trim(m, 0, 0.099, z - 0.392, w, 0.991, BRICK, 0.162, "brick")
    for x, n, span in [(-1.633, 3, 1.837), (1.512, 2, 0.997)]:
        win(m, x, z + h - 1.313, span, 1.103, n * 2, 3, WHITE, 0.193)
        trim(m, x, 0.244, z + h - 1.534, span + 0.241, 0.168, EMPRESS, 0.215)
    x = -1.622
    # Square bay with canted outer lights and a stepped fascia.
    corners = [
        (x - 1.063, 0.031),
        (x - 0.821, -0.327),
        (x + 0.809, -0.327),
        (x + 1.053, 0.031),
    ]
    prism(m, sh.Polygon(corners), z + 0.681, z + 2.469, WHITE, "paint", roof=None)
    for i, (a, b) in enumerate(pairwise(corners)):
        span = frame(m, a, b)
        win(m, 0, z + 0.813, span - 0.09, 1.523, 6 if i == 1 else 1, 4, WHITE, 0.086)
        trim(m, 0, 0.145, z + 2.39, span + 0.115, 0.178, STONE, 0.141)
        m.angles.pop()
    x = 1.552
    entrance(m, x, z, 0.887, WHITE, False)
    for d in (-1, 1):
        win(m, x + d * 0.675, z + 0.508, 0.263, 1.566, 1, 4, WHITE, 0.153)
        u = x + d * 1.169
        trim(m, u, 1.464, z - 0.25, 0.111, 2.683, WHITE, 0.119)
        rod(m, (u, -1.413, z + 1.902), (u - d * 0.45, -1.413, z + 2.394), 0.039, WHITE)
        trim(m, u, 1.467, z - 0.133, 0.147, 0.427, (99, 73, 53), 0.344)
        shrub(m, u, 1.277, z + 0.24, 0.302, 0.537)
    cap(m, x, z + 2.544, 2.712, 1.547, 0.036, 0.938, (125, 93, 76))
    aerial(m, 0.339, 0.327, z + 3.076)
    for j in range(4):
        shrub(m, -2.897 + j * 0.533, 1.894, z - 0.21, 0.379, 0.926 + j * 0.155)


def drive(m, s, bounds):
    # Follow the driving surface with a thin red paver apron within each lot.
    _, mid, ax = locality(s)
    heights = survey()[1]

    def point(x, y):
        east, north = mid + ax @ [x, y]
        u, v = (east + 2240) / 8, (1600 - north) / 8
        i, j = int(u), int(v)
        u -= i
        v -= j
        z = (
            heights[j, i] * (1 - max(u, v))
            + heights[j + 1, i + 1] * min(u, v)
            + heights[j, i + 1] * max(0, u - v)
            + heights[j + 1, i] * max(0, v - u)
        )
        return x, y, z + 0.068

    a, b, left, right = bounds
    for x0, x1 in pairwise(np.linspace(left, right, 7)):
        for y0, y1 in pairwise(np.linspace(a, b, 11)):
            p = point(x0, y0)
            q = point(x1, y0)
            r = point(x1, y1)
            t = point(x0, y1)
            for tri in ((p, q, r), (p, r, t)):
                m.poly(tri, (164, 104, 81), "brick")


def court29(m, s, p):
    n = s["number"]
    z = s["ground"]
    wall = 0.869
    lo, hi = {"29A": (-2.876, 0.891), "29B": (-0.895, 2.889), "29C": (-0.889, 2.889)}[n]
    # Survey shows one continuous front on A-B. The stepped protrusions stop
    # at the first-floor soffit. C has a lower two-storey eastern return.
    body = p.intersection(sh.box(-8, 0.862, 2.886, 12.118))
    zone(
        m,
        body,
        (-8, 0.859, 3.021, 11.914),
        z - 0.863,
        s["eave"],
        s["ridge"],
        PAINT[s["colour"]],
        "brick",
        1,
    )
    if n == "29C":
        area = p.intersection(sh.box(2.886, 1.8, 6.1, 10.491))
        zone(
            m,
            area,
            (2.885, 1.894, 5.561, 10.43),
            z - 0.784,
            28.887,
            31.181,
            PAINT["red"],
            "brick",
            1,
        )
        win(m, 4.124, 27.699, 1.37, 1.036, 2, 1, EMPRESS, -1.69)
        trim(m, 4.141, -1.764, z - 0.366, 2.258, 2.68, EMPRESS, 0.21)
        trim(m, 4.159, -1.677, 26.123, 2.624, 0.176, SILL, 0.339)
        drive(m, s, (-3.491, 1.775, 3.024, 5.29))
    else:
        drive(m, s, (-5.326, 0.838, lo + 0.028, hi - 0.029))
    m.angles.append((0, 0, wall))
    side = -1 if n == "29B" else 1
    step = hi - lo
    center = (lo + hi) * 0.5
    x = center + 0.742 * side
    colour = WHITE if n == "29B" else EMPRESS
    entrance(m, x, z + 0.092, 0.906, INK if n == "29B" else (112, 48, 37), False)
    win(m, center - 0.887 * side, z + 0.832, 1.014, 1.192, 2, 1, colour, 0.227)
    win(
        m,
        center - 0.264 * side,
        27.847,
        1.788,
        1.093,
        2 if n == "29B" else 3,
        1,
        colour,
        0.221,
    )
    trim(m, center - 0.289 * side, 0.231, 28.669, 1.722, 0.061, colour, 0.121)
    trim(m, center, 0.217, 29.029, step, 0.14, SLATE, 0.242)
    if n == "29C":
        rooflet(m, x, 26.392, 1.676, 1.214, 0.518, SLATE)
        trim(m, lo + 0.431, 0.132, 28.61, 0.205, 0.332, (159, 36, 36), 0.121)
        shrub(m, lo + 0.557, 1.615, z - 0.237, 0.588, 1.783)
        trim(m, x - 0.645, 0.239, z + 1.39, 0.262, 0.149, (56, 91, 112), 0.112)
        sign(m, "29C", x - 0.645, 0.257, z + 1.464, 0.229, 0.107, WHITE)
    else:
        hood = 1.642
        rooflet(
            m,
            hi - hood * 0.5 if side == 1 else lo + hood * 0.5,
            26.348,
            hood,
            1.307,
            0.559,
            (118, 105, 98),
        )
        trim(m, x - 0.438 * side, 1.116, z - 0.235, 0.092, 2.982, EMPRESS, 0.1)
        rod(
            m,
            (x - 0.438 * side, -1.05, 25.887),
            (x - 0.438 * side, -0.481, 26.318),
            0.048,
            EMPRESS,
        )
        for i in (-1, 1):
            trim(
                m,
                center - 0.854 * side + i * 0.267,
                0.187,
                z + 0.192,
                0.407,
                0.5,
                WHITE,
                0.122,
            )
    if n == "29A":
        aerial(m, lo + 0.411, 0.246, 27.476)
    px = center - side * (step * 0.5 - 0.215)
    rod(m, (px, -0.192, z - 0.43), (px, -0.192, 29.062), 0.051, EMPRESS)
    m.angles.pop()


def divider(m, s):
    x, a, b = s["divider"]
    z = s["ground"]
    if s["number"] == "15":
        trim(m, x, b, z - 0.361, 0.212, 1.468, BRICK, b - a, "brick")
        trim(m, x, b + 0.007, z + 1.1, 0.244, 0.076, STONE, b - a + 0.036)
        trim(m, x, b + 0.031, z - 0.375, 0.318, 1.536, BRICK, 0.344, "brick")
    else:
        for dist in np.arange(a, b, 0.165):
            trim(m, x, dist + 0.163, z - 0.275, 0.076, 1.364, OAK, 0.149)
        for d in (a, b):
            trim(m, x, d + 0.098, z - 0.28, 0.115, 1.467, STONE, 0.131)
        for level in (0.146, 0.936):
            trim(
                m,
                x + 0.043,
                b + 0.082,
                z + level,
                0.097,
                0.074,
                (129, 86, 56),
                b - a + 0.166,
            )


def villa_roof(m, s, p, bounds, z, eave, ridge, c, role):
    # The hip runs front to back at these houses. Rotate the local roof
    # section into that frame while retaining the individual OSM footprints.
    x, y, r, t = bounds
    # Clip to the recorded rear step before generating the front planes.
    body = p.intersection(sh.box(x, y, r, t))
    from shapely.affinity import rotate

    if s["number"] == "13":
        c = ALMOND
        r = 7.574
        stack(m, 1.868, 3.235, ridge)
    elif s["number"] == "15":
        x = -7.181
    m.angles.append((-np.pi / 2, 0, 0))
    hipped(
        m,
        rotate(body, 90, origin=(0, 0)),
        (-t, x, -y, r),
        z - 0.917,
        eave,
        ridge,
        c,
        role,
    )
    m.angles.pop()


def homes(m, s, w, h, q):
    z = s["ground"]
    d = s["door"]
    style = s["style"]
    n = s["number"]
    if n in ("11", "13", "15"):
        sash_bay(m, s, w, h, q)
        return
    if n == "23":
        detached23(m, w, z, h)
        return
    if style in ("pilaster", "butter"):
        senior(m, s, z, w, h, q)
        return
    if style in ("laburnum", "robere", "block", "lowrise"):
        estate(m, s, w, z, q)
        return
    if style == "buriton":
        buriton(m, w, z, h)
        return
    if style == "simple":
        for j in (0.779, h - 1.705):
            win(m, -1.561, z + j, 1.101, 1.241)
            win(m, 1.151, z + j, 1.711, 1.269, 3)
        return
    if style == "bay":
        u = d * (w * 0.5 - 0.783)
        x = -d * w * 0.112
        entrance(m, u, z, 0.918, WHITE, False)
        rooflet(m, u, z + 2.423, 1.422, 0.771, 0.278, SLATE)
        projecting(m, x, z, 3.159, 2.551, 0.735, WHITE, apron=PAINT["buff"])
        for delta in (-0.585, 0.585):
            sash(m, x + delta, z + h - 2.269, 0.893, 0.144, 1.643, 1)
        return
    if style == "twin":
        baystack(m, 0, z, 3.205, h, PAINT[s["colour"]], n)
        for a, b in pairwise(q):
            if abs(a[1] - 4) > 0.32 or b[0] - a[0] < 0.83:
                continue
            frame(m, a, b)
            entrance(m, 0, z, 0.844, WHITE, False)
            sash(m, 0, z + h - 1.917, 0.689, 0.142, 1.351, 1)
            m.angles.pop()
        return
    x = -d * 0.847
    u = d * (w * 0.5 - 0.898)
    baystack(m, x, z, 2.948, h, PAINT[s["colour"]], n)
    gable(m, x, 0.787, z + h - 0.081, 3.664, 1.272, WHITE)
    entrance(m, u, z, 0.913, INK if n in ("7", "9") else WHITE)
    sash(m, u, z + h - 2.021, 0.757, 0.145, 1.515, 1)
    if n in ("7", "5", "1", "3"):
        arch(m, u, z + 2.127, 1.122, 0.618, 0.119, WHITE, DARK, 0.161)
    if n in ("9", "11"):
        trim(m, u, 0.313, z + 2.631, 1.759, 0.131, WHITE, 0.338)
    if n == "3":
        for t in (0.821, 1.479):
            trim(m, 2.19, 0.146, z + t, 0.476, 0.521, WHITE, 0.187)


def bowed_pair(m, s, w, p):
    """Fox & Sons photograph and floor plans for Radstock Road No. 19."""
    from city_swift import crossing
    from precinct_north import logo

    number = s["number"]
    side = s["door"]
    east = number == "19"
    z = s["ground"]
    # The 4.75 m room behind No. 19's curved window is narrower than
    # the parcel. Keep the side entry on the measured strip at this end.
    inside = -side * w / 2
    edge = 2.176 if east else -w * 0.5
    centre = (inside + edge) * 0.5
    width = abs(edge - inside)
    main = p.intersection(
        sh.box(-6, -0.05, 2.176 if east else 5, 13.958 if east else 15)
    )
    planes = np.array(
        [
            (0, 0, 30.597),
            (0, 0.698, 27.061),
            (0, -0.666, 36.386),
            (-side * 0.704, 0, 28.535),
            (0, -0.146, 31.387),
        ]
    )
    planes[:, 2] -= z
    crossing(
        m,
        main,
        z,
        26.507,
        planes,
        np.array([(0, 0, 2.456)]),
        WHITE,
        (98, 85, 76),
        "paint",
    )
    if east:
        extension = p.intersection(sh.box(-6, 13.958, 6, 19))
        prism(m, extension, z - 1.67, 25.057, WHITE, "paint", 0, -0.445, 0.271, SLATE)
    else:
        m.box(2.615, 5.673, 29.455, 0.636, 0.777, 2.262, (189, 178, 158), "paint")
        m.box(2.615, 5.673, 31.714, 0.693, 0.828, 0.086, SLATE, "paint")
    base = 21.919 if east else 21.834
    trim(m, centre, 0.052, z - 1.143, width, base - z + 1.537, BRICK, 0.087, "brick")
    trim(m, centre, 1.018, 26.816, width, 0.199, WHITE, 1.064)
    for x in np.arange(centre - width * 0.5 + 0.062, centre + width * 0.5, 0.154):
        trim(m, x, 1.013, 26.803, 0.022, 0.017, (181, 183, 181), 1.021)
    trim(m, centre, 1.127, 26.963, width, 0.112, WHITE if east else INK, 0.161)
    m.box(centre, -0.512, 27.003, width, 1.1, 0.076, (105, 89, 74), "tile")
    pts = np.array(s["bow"])
    prism(m, sh.Polygon(pts), z - 1.124, 26.85, WHITE, "paint", roof=WHITE)

    def lights(x, bottom, span):
        win(m, x, bottom, span, 1.53, 1, 1, WHITE, 0.101)
        trim(m, x, 0.134, bottom + 1.196, span, 0.051, WHITE, 0.045)

    for a, b in pairwise(pts[:7]):
        span = frame(m, a, b)
        trim(
            m,
            0,
            0.047,
            z - 0.787,
            span + 0.023,
            base - z + 1.174,
            BRICK,
            0.106,
            "brick",
        )
        for bottom in (base + 0.527, 24.999):
            lights(0, bottom, span - 0.067)
        m.angles.pop()
    x = -side * 1.805
    for bottom in (base + 0.532, 24.999):
        lights(x, bottom, 0.489)
    # Dish mounts and wires are represented by a compact bracket and
    # shallow curved reflector at the party side, clear of the window.
    x = -side * 1.927
    height = 24.387 if east else 24.171
    rod(m, (x, -0.018, height), (x, -0.282, height + 0.155), 0.037, DARK, 6)
    ring = [
        (
            x + 0.243 * np.cos(t),
            -0.304 - 0.076 * np.sin(t),
            height + 0.155 + 0.226 * np.sin(t),
        )
        for t in np.linspace(0, np.pi * 2, 13)
    ]
    for a, b in pairwise(ring):
        m.poly([(x, -0.227, height + 0.155), a, b], SILL, "paint")
    rod(
        m,
        (x, -0.281, height - 0.024),
        (x + 0.046, -0.56, height + 0.115),
        0.015,
        INK,
        5,
    )
    logo(
        m,
        number,
        side * (1.956 if east else 2.492),
        0.085,
        base + 1.816,
        0.214,
        0.157,
        INK,
        None,
    )
    m.angles.append((side * np.pi / 2, edge, 3.98))
    entrance(m, 0, base, 0.929, WHITE, False)
    for a, b in ((side * 1.617, 24.995), (side * 3.51, base + 0.925)):
        win(m, a, b, 1.091, 1.198, 2, 1, WHITE, 0.112)
    m.angles.pop()
    m.angles.append((np.pi, 0, 18.142 if east else 13.952))
    win(m, 0.78, base + 0.75, 1.678, 1.277, 3)
    entrance(m, -1.043, base, 0.893, WHITE, False)
    if not east:
        win(m, 0.128, 24.872, 1.66, 1.311, 2)
    m.angles.pop()
    if east:
        m.angles.append((np.pi, 0, 13.93))
        win(m, 0.852, 25.117, 1.428, 1.177, 2)
        m.angles.pop()

    # Front boundary is registered in blockers(). The side approach
    # remains clear for both plot entrances.
    x, w, d = s["wall"]
    head = 22.19 if east else 22.079
    trim(m, x, d + 0.117, z - 1.147, w, head - z + 1.144, (133, 90, 68), 0.241, "brick")
    trim(m, x, d + 0.132, head - 0.054, w + 0.01, 0.071, (165, 121, 91), 0.271, "brick")
    for off in np.linspace(-1.838, 1.838, 12):
        loop = [
            (x + off + 0.167 * np.cos(t), -d, head + 0.143 * np.sin(t))
            for t in np.linspace(0, np.pi, 7)
        ]
        for a, b in pairwise(loop):
            rod(m, a, b, 0.014, (95, 73, 52), 4)
    for i, offset in enumerate(np.arange(-1.72, 1.83, 0.405)):
        shrub(
            m,
            x + offset,
            2.144 + 0.182 * np.sin(4.6 * i),
            z - 0.362,
            0.286 + 0.026 * (i % 3),
            0.902 + 0.144 * (i % 4),
        )
    if east:
        trim(m, -1.037, 0.151, base + 0.087, 0.339, 0.387, (185, 178, 150), 0.183)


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
    if n in {"17", "19"}:
        bowed_pair(m, s, w, p)
        m.angles.pop()
        return
    if split >= t - 0.02:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)
    if style == "stepped":
        court29(m, s, p)
        if "divider" in s:
            divider(m, s)
    elif n in ("13", "15", "23"):
        villa_roof(m, s, p, bounds, z, eave, ridge, c, role)
    elif n in ("22,22a", "24,24a", "C2414", "31", "25-27"):
        hipped(m, p, bounds, z - 0.917, eave, ridge, c, role)
    else:
        zone(m, p, bounds, z - 0.917, eave, ridge, c, role, 1)
    if split < t:
        zone(
            m,
            p,
            (x - 0.027, split, r + 0.017, t + 0.023),
            z - 0.874,
            s["rear"],
            s["rear"],
            c,
            role,
            1,
        )
    if style != "stepped":
        homes(m, s, w, h, q)
    if style not in ("block", "pilaster", "stepped"):
        trim(m, 0, 0.207, z + h - 0.116, w + 0.014, 0.131, SLATE, 0.224)
        trim(m, -w * 0.469, 0.146, z - 0.287, 0.078, h + 0.224, SLATE, 0.121)
    if n in ("1", "5", "9", "17", "14", "16", "18", "22,22a", "23"):
        u = w * 0.357 if s["door"] >= 0 else -w * 0.357
        stack(m, u, split * 0.482, ridge)
    if n == "15":
        divider(m, s)
    garden(m, s)
    if style == "buriton":
        garden(m, dict(s, wall=[6.445, 7.112, 2.595]))
    for a, b in pairwise(q):
        if b[0] - a[0] > -2.446 or min(a[1], b[1]) < t - 1.1:
            continue
        span = frame(m, a, b)
        high = s["rear"] if split < t else eave
        count = max(1, round(span / 2.79))
        for j in range(count):
            u = span * ((j + 0.5) / count - 0.5)
            if high - z > 2.427:
                win(m, u, z + 0.786, 1.161, 1.124)
            if high - z > 4.746:
                win(m, u, high - 1.857, 1.164, 1.218)
            if high - z > 8.312:
                win(m, u, z + 3.504, 1.164, 1.218)
        m.angles.pop()
    m.angles.pop()
