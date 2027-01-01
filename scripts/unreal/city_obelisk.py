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
PAINT = {**COLOURS, "pink": (208, 104, 91)}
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
    if n in ("15", "23", "69", "88", "94"):
        setback = {"15": 1.481, "23": 1.536, "69": 1.197, "88": 1.501, "94": 1.277}
        return [(-s["door"] * w * 0.174, w * 0.368, setback[n])]
    if s["boundary"] == "none" or n == "79,81":
        return []
    if n == "1-7":
        return [(-6.177, 7.027, 2.419), (6.085, 7.026, 2.419)]
    if n in ("96", "83,85", "87,87A", "91", "79,81"):
        return [(sign * w * 0.302, w * 0.289, 2.157) for sign in (-1, 1)]
    return [(-s["door"] * w * 0.175, w * 0.517, 1.949)]


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        w, c, axes = locality(s)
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
    elif n == "4":
        for sign in (-1, 1):
            x = sign * w * 0.255
            entrance(m, x - sign * 1.143, z, 0.911, WHITE, False)
            rooflet(m, x - sign * 1.143, z + 2.306, 2.204, 0.979, 0.396, DARK)
            win(m, x + sign * 1.039, z + 0.853, 1.545, 1.243)
            for u in (-1.157, 1.157):
                win(m, x + u, z + h - 1.843, 1.372, 1.283)
            trim(m, x, -0.531, z + h - 0.095, 2.127, 1.456, WHITE, 2.493)
            win(m, x, z + h + 0.164, 1.64, 1.043, 2, 2, WHITE, -0.448)
            gable(m, x, -0.447, z + h + 1.322, 2.419, 0.774, WHITE)
    else:
        for j in (-2, -1, 1, 2):
            x = j * 2.251
            for t in (0.879, h - 2.116):
                sash(m, x, z + t, 1.431)
        entrance(m, 0, z, 1.248, INK, True)
        trim(m, 0, 0.117, z + 2.948, w, 0.134, WHITE, 0.132)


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
    if style == "stock" and n == "59":
        trim(m, -5.193, -3.847, z - 0.19, 5.756, 3.158, BRICK, 0.262, "brick")
        trim(m, -6.271, -3.755, z - 0.13, 3.292, 2.372, WHITE, 0.169)
        win(m, -3.973, z + 1.053, 0.746, 0.948, 1, 2, WHITE, -3.735)
        m.angles.append((0, -2.983, 3.638))
        entrance(m, 0, z, 0.748, INK, False)
        m.angles.pop()
        for t in (0.848, h - 1.999):
            win(m, 0, z + t, 2.311, 1.429, 3)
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
    elif style in ("garage", "facet"):
        bay(m, x, z, 2.903, "double", h - 0.121, BRICK, INK)
        sash(m, dx, z + h - 2.127, 0.978)
    elif style == "ivy":
        for t in (0.264, h - 2.227):
            sash(m, x, z + t, 1.447, 0.207, 1.851 if t < 1 else 1.47)
        sash(m, dx, z + h - 2.227, 1.209)
        for j in range(11):
            trim(
                m,
                -w * 0.461,
                0.18,
                z + j * h / 11,
                0.471 + 0.058 * (j % 4),
                h * 0.098,
                LEAF,
                0.258,
                "plain",
            )
        trim(m, 0, 0.136, z + 2.697, w, 0.364, LEAF, 0.169, "plain")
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
        if n in ("72", "74", "78"):
            for u in (-0.811, 0, 0.811):
                trim(
                    m,
                    x + u,
                    0.81,
                    z + h - 0.142,
                    0.087,
                    1.143 - abs(u) * 0.55,
                    OAK,
                    0.124,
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


def hipped(m, site, bounds, z, eave, ridge, c, role):
    # Subdivide each face of the hip at every surveyed corner instead of
    # stretching a rectangular roof across open access or a dropped wing.
    x, y, r, t = bounds
    mid = (y + t) * 0.5
    cut = min((r - x) * 0.273, (t - y) * 0.447)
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
    if split >= t - 0.02:
        split = t + 0.025
    if n == "59":
        # The white garage and brick lobby have a short low front.
        # Behind them the scan climbs sharply to the main roof height.
        annexe = p.intersection(sh.box(x - 0.03, -0.01, -2.365, 5.677))
        zone(m, annexe, annexe.bounds, z - 0.722, z + 2.962, z + 3.402, BRICK)
        p = p.difference(annexe)
    bounds = (x - 0.02, y - 0.003, r + 0.01, split)
    if n in ("6", "29,31", "37", "87,87A", "88", "90", "91", "92", "94", "96"):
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
    if style in ("court", "dormer", "taylor", "holly"):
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
        stack(m, u, split * 0.475, ridge)
        if n in ("6", "87,87A", "96"):
            stack(m, -u, split * 0.474, ridge)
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
