"""Oak Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden, projecting
from city_florence import baystack
from city_obelisk import BLUE, OAK, PAINT, gable, hipped, sash, stack
from city_swift import (
    BRICK,
    CREAM,
    DARK,
    GREY,
    INK,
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
from precinct_north import frame
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/oak.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def front_walls(s):
    if "wall" not in s:
        return []
    if s["number"] == "6":
        # Keep the path to the central arch clear of brickwork and hedges.
        return [(side * 2.691, 3.416, s["wall"][2]) for side in (-1, 1)]
    return [s["wall"]]


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        if "wall" not in s:
            continue
        _w, cen, ax = locality(s)
        for x, span, d in front_walls(s):
            for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
                result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def library(m, s, p, q):
    # Library and Alston Villa are one outline. The taller book rooms meet at
    # the north-west corner. Preserve the lower brick wing across the step.
    z = s["ground"]
    e = s["eave"]
    x, y, r, t = p.bounds
    hipped(
        m,
        p,
        (x - 0.017, y - 0.013, 0.428, t + 0.024),
        z - 0.924,
        e,
        s["ridge"],
        WHITE,
        "paint",
    )
    hipped(
        m,
        p,
        (0.428, y - 0.013, r + 0.014, t + 0.023),
        z - 0.937,
        z + 6.074,
        s["rear"],
        PAINT["buff"],
        "brick",
    )
    red = (168, 80, 46)
    for edge, count in [((q[0], q[1]), 2), ((q[1], (0.42, 0)), 3)]:
        span = frame(m, *edge)
        for j in range(count):
            u = (j + 0.5) * span / count - span * 0.5
            win(m, u, z + 1.589, 1.427, 2.323, 3, 5, WHITE, 0.187)
            win(m, u, e - 2.769, 1.313, 2.372, 3, 5, WHITE, 0.191)
            for i in range(7):
                trim(
                    m,
                    u + (i - 3) * 0.249,
                    0.205,
                    z + 4.061,
                    0.237,
                    0.226,
                    red,
                    0.235,
                    "brick",
                )
        trim(m, 0, 0.212, z + 0.961, span, 0.155, SILL, 0.25)
        trim(m, 0, 0.309, e - 0.106, span + 0.194, 0.216, WHITE, 0.426)
        trim(m, -span * 0.466, 0.164, z - 0.238, 0.079, e - z + 0.315, DARK, 0.144)
        m.angles.pop()
    # Oblique step flight and freestanding banded portal wrapping the original corner.
    m.angles.append((-np.pi / 4, x, 0))
    for i in range(6):
        trim(
            m,
            0,
            2.356 - i * 0.305,
            z - 0.502,
            2.273,
            0.653 + i * 0.155,
            SLATE,
            2.579 - i * 0.246,
        )
    for side in (-1, 1):
        u = side * 1.359
        trim(m, u, 0.211, z - 0.137, 0.443, 4.977, red, 1.917, "brick")
        for v in (0.826, 2.116, 3.365, 4.358):
            trim(m, u, 0.264, z + v, 0.514, 0.212, WHITE, 0.634)
        trim(m, u, 0.319, z + 4.697, 0.674, 0.211, SILL, 0.722)
        trim(m, u, 2.222, z - 0.612, 0.412, 1.848, WHITE, 2.232)
        trim(m, u, 2.308, z + 1.228, 0.534, 0.141, SILL, 2.331)
        trim(m, side * 0.518, 0.234, z + 0.91, 1.026, 2.802, (40, 47, 59), 0.419)
        win(m, side * 0.518, z + 3.016, 0.91, 0.611, 1, 1, INK, 0.309)
        trim(m, side * 0.168, 0.281, z + 2.017, 0.048, 0.369, CREAM, 0.135)
    trim(m, 0, 0.221, z + 3.731, 2.256, 0.926, WHITE, 1.585)
    arch(m, 0, z + 4.586, 2.953, 1.117, 0.203, WHITE, SILL, 0.268)
    sign(m, "PUBLIC", 0, 0.467, z + 4.995, 1.135, 0.241, DARK)
    sign(m, "LIBRARY", 0, 0.463, z + 4.483, 1.519, 0.22, DARK)
    trim(m, 0, 0.269, z + 3.711, 2.223, 0.127, SILL, 0.497)
    m.angles.pop()
    # Lower stock-brick home to the south, with white portico and tall garden doors.
    for u in (2.232, 6.095, 9.866):
        sash(m, u, z + 4.042, 1.274, 0.141, 1.572)
        if u != 6.095:
            win(m, u, z + 0.566, 1.503, 2.219, 3, 3)
    entrance(m, 6.095, z, 0.981, WHITE)
    for side in (-1, 1):
        trim(m, 6.095 + side * 0.970, 1.073, z - 0.316, 0.238, 2.948, WHITE, 1.169)
    arch(m, 6.095, z + 2.452, 1.876, 0.715, 1.119, WHITE, SLATE, 0.195)
    trim(m, 6.095, 1.216, z + 3.206, 2.389, 0.126, WHITE, 1.266)
    trim(m, 7.39, 0.141, z + 1.367, 0.544, 0.34, WHITE, 0.168)
    sign(m, "50", 7.39, 0.173, z + 1.536, 0.351, 0.211, INK)
    trim(m, 6, 0.242, z + 5.936, 11.236, 0.159, WHITE, 0.326)
    for a, b in pairwise(q):
        if a[0] < 10 or b[1] - a[1] < 4.2:
            continue
        frame(m, a, b)
        for v in (0.831, 4.013):
            sash(m, 0, z + v, 1.198, 0.173, 1.558)
        m.angles.pop()
    garden(m, s)


def heather(m, s, p, q):
    z = s["ground"]
    x, y, r, t = p.bounds
    # Fit each cross wing to the pair of measured ridges. A separate
    # longitudinal crown passes under the two cross gables.
    for a, b in [(y - 0.024, 10.96), (10.96, t + 0.022)]:
        hipped(
            m,
            p,
            (x - 0.041, a, r + 0.013, b),
            z - 0.972,
            s["eave"],
            s["ridge"],
            BRICK,
            "brick",
        )
    for a, b in pairwise(q):
        span = frame(m, a, b)
        if span < 1.744:
            m.angles.pop()
            continue
        trim(m, 0, 0.073, z + 2.822, span, 4.729, WHITE, 0.124)
        trim(m, 0, 0.191, z + 7.401, span + 0.079, 0.159, WHITE, 0.214)
        if b[0] - a[0] > 6.2 and a[1] < 3.2:
            # The ends carry tall three-part windows and two Juliet rails.
            d = 1 if a[1] < 0.01 else -1
            u = d * (span * 0.5 - 1.884)
            trim(m, u, 0.33, z - 0.27, 3.516, 7.991, BRICK, 0.382, "brick")
            gable(m, u, 0.398, z + 7.526, 3.77, 1.951, BRICK)
            for j in range(3):
                win(m, u, z + 0.412 + j * 2.732, 2.687, 2.023, 3, 2, WHITE, 0.493)
                if j:
                    v = z + 0.397 + j * 2.732
                    for offset in np.linspace(-1.307, 1.307, 15):
                        trim(m, u + offset, 0.647, v, 0.017, 0.777, SLATE, 0.052)
                    trim(m, u, 0.658, v + 0.732, 2.768, 0.048, SLATE, 0.055)
            u = -d * 1.813
            win(m, u, z + 3.711, 1.387, 1.349, 2, 1, WHITE, 0.222)
            trim(m, u, 0.191, z + 6.814, 1.692, 1.313, WHITE, 0.249)
            gable(m, u, 0.224, z + 8.081, 1.806, 0.901, WHITE)
            win(m, u, z + 6.865, 1.361, 1.192, 2, 1, WHITE, 0.332)
            if d == 1:
                entrance(m, u, z, 1.168, DARK, False)
                rooflet(m, u, z + 2.409, 2.512, 0.993, 0.606, SLATE)
                trim(m, u + 1.027, 0.195, z + 3.091, 1.197, 0.338, SILL, 0.219)
                sign(
                    m, "HEATHER COURT", u + 1.026, 0.215, z + 3.267, 1.146, 0.167, DARK
                )
            else:
                win(m, u, z + 0.856, 1.361, 1.291)
        else:
            for j in range(2):
                count = max(1, round(span / 4.091))
                for i in range(count):
                    u = span * ((i + 0.5) / count - 0.5)
                    win(
                        m,
                        u,
                        z + 0.955 + j * 2.831,
                        min(1.614, span / count - 0.434),
                        1.403,
                        2,
                        1,
                        WHITE,
                        0.226,
                    )
        m.angles.pop()
    garden(m, s)


def bow(m, x, w, z, h, c):
    # Follow the continuous run of slim vertical lights around the bow.
    pts = [
        (x + t * w * 0.5, 0.016 - 0.779 * (1 - t * t)) for t in np.linspace(-1, 1, 8)
    ]
    for a, b in pairwise(pts):
        span = frame(m, a, b)
        trim(m, 0, 0.031, z - 0.266, span + 0.021, h + 0.312, c, 0.061, "paint")
        for v in (0.684, h - 1.977):
            win(m, 0, z + v, span - 0.08, 1.491, 1, 2, WHITE, 0.152)
        trim(m, 0, 0.167, z + h - 0.191, span + 0.041, 0.194, WHITE, 0.225)
        m.angles.pop()
        m.poly(
            [(*a, z + h + 0.017), (*b, z + h + 0.017), (x, 1.28, z + h + 0.776)],
            SLATE,
            "tile",
        )
    m.poly([(*v, z - 0.266) for v in reversed(pts)], SLATE, "plain")


def villa(m, s, w, h, q):
    z = s["ground"]
    n = s["number"]
    span = min(3.419, w * 0.285)
    for u in (-span, 0, span):
        sash(m, u, z + h - 1.967, 1.149 if u != 0 else 0.882, 0.155, 1.47)
        if u == 0:
            continue
        if n == "9" and u < 0:
            trim(m, u, 0.512, z - 0.256, 2.11, 2.841, CREAM, 0.574)
            win(m, u, z + 0.828, 1.876, 1.581, 3, 3, WHITE, 0.659)
            trim(m, u, 0.741, z + 2.53, 2.236, 0.135, WHITE, 0.826)
            for x in np.linspace(u - 0.956, u + 0.956, 12):
                trim(m, x, 0.793, z + 2.669, 0.031, 0.541, INK, 0.064)
            trim(m, u, 0.803, z + 3.177, 2.01, 0.054, INK, 0.056)
        else:
            sash(m, u, z + 0.803, 1.191, 0.156, 1.563)
    entrance(m, 0, z, 0.913, INK if n == "18" else WHITE)
    if n == "18":
        trim(m, 0, 0.123, z + 2.713, w, 0.194, WHITE, 0.166)
        for a, b in pairwise(q):
            if abs(a[1] - b[1]) < 7.2:
                continue
            span = frame(m, a, b)
            trim(m, 0, 0.044, z - 0.186, span - 0.022, h + 0.136, BRICK, 0.094, "brick")
            sash(m, 0, z + 0.83, 1.022, 0.167, 1.418)
            m.angles.pop()
    if n == "9":
        for u in (-0.778, 0.778):
            trim(m, u, 0.541, z - 0.297, 0.202, 2.987, WHITE, 0.552)
        trim(m, 0, 0.681, z + 2.643, 1.891, 0.192, WHITE, 0.713)


def residence(m, s, w, h, q):
    z = s["ground"]
    d = s["door"]
    n = s["number"]
    style = s["style"]
    c = PAINT[s["colour"]]
    if style == "villa":
        villa(m, s, w, h, q)
        return
    if style == "bow":
        bow(m, 0, 3.737, z, h, WHITE)
        if n == "3":
            stack(m, -1.862, 4.771, s["ridge"])
        for a, b in pairwise(q):
            if abs(b[1] - a[1]) < 6.3 or a[0] * d < 1.9 or min(a[1], b[1]) > 0.61:
                continue
            frame(m, a, b)
            entrance(m, 0, z, 0.899, DARK, False)
            win(m, 0, z + h - 1.859, 0.822, 1.283)
            m.angles.pop()
        return
    if style == "twin":
        for u in (-2.991, 2.991):
            bow(m, u, 3.33, z, h, (155, 77, 49))
            for v in np.arange(2.351, h - 2.046, 0.162):
                trim(m, u, 0.803, z + v, 0.475, 0.024, BRICK, 0.035)
        entrance(m, 0, z, 1.293, (119, 152, 136), False)
        for u in (-0.924, 0.924):
            win(m, u, z + 0.212, 0.372, 1.832, 1, 1)
        rooflet(m, 0, z + 2.425, 2.721, 0.889, 0.39, BRICK)
        win(m, 0, z + h - 1.814, 1.241, 1.266)
        return
    if style == "coupled":
        for v in (0.883, h - 2.116):
            sash(m, 0, z + v, 1.214, 0.169, 1.582)
        for u in (-0.881, 0.881):
            sash(m, -d * 4.482 + u, z + h - 2.068, 0.919, -0.493, 1.55)
        sash(m, -d * 4.201, z + 0.813, 1.117, -0.485, 1.532)
        for a, b in pairwise(q):
            if a[0] * d < 2.73 or abs(a[1] - b[1]) < 10.4:
                continue
            span = frame(m, a, b)
            u = d * (1.813 - span * 0.5)
            entrance(m, u, z, 1.033, WHITE)
            for offset in (-0.747, 0.747):
                trim(m, u + offset, 0.747, z - 0.277, 0.202, 2.94, WHITE, 0.779)
            trim(m, u, 0.848, z + 2.646, 1.897, 0.173, WHITE, 0.865)
            m.angles.pop()
        return
    if style in ("terrace", "porch"):
        u = d * 1.386
        trim(m, u, 0.082, z - 0.146, 1.641, h + 0.058, WHITE, 0.138)
        win(m, -d * 0.538, z + h - 1.547, 1.85, 1.056, 2)
        win(m, -d * 0.571, z + 1.104, 1.233, 0.858)
        if style == "porch":
            trim(m, u, 0.791, z - 0.269, 1.647, 2.715, WHITE, 0.83)
            rooflet(m, u, z + 2.372, 1.77, 0.892, 0.218, SLATE)
            m.angles.append((0, 0, -0.795))
        entrance(m, u, z, 0.889, WHITE, False)
        if style == "porch":
            for x in (-0.639, 0.639):
                win(m, u + x, z + 0.839, 0.264, 1.361, 1, 1)
            m.angles.pop()
        else:
            for i in range(2):
                trim(
                    m,
                    u,
                    0.778 - 0.277 * i,
                    z - 0.349,
                    1.342,
                    0.234 + i * 0.137,
                    GREY,
                    0.838,
                )
        return
    if style == "timber":
        trim(m, 0, 0.077, z - 0.131, w, 2.926, PAINT["buff"], 0.104, "brick")
        win(m, 0, z + 0.791, 3.148, 1.603, 4, 3, DARK)
        win(m, 0, z + 3.591, 1.836, 1.589, 3, 2, DARK)
        gable(m, 0, 0.14, z + h - 0.196, w + 0.086, 2.071, WHITE)
        for u in np.arange(-1.896, 1.99, 0.632):
            trim(m, u, 0.178, z + 2.752, 0.093, 4.887 - abs(u) * 0.96, DARK, 0.173)
        for v in (2.715, 3.369, 5.267, h - 0.169):
            trim(m, 0, 0.172, z + v, w, 0.099, DARK, 0.169)
        m.angles.append((0, 5.24, 4.82))
        gable(m, 0, 0.114, z + h - 0.165, 3.283, 1.181, WHITE)
        for u in (-1.424, 1.424):
            trim(m, u, 0.199, z + 2.513, 0.12, h - 2.612, DARK, 0.207)
        entrance(m, 0.211, z, 0.965, BLUE, False)
        rooflet(m, 0.201, z + 2.381, 2.341, 1.201, 0.728, BRICK)
        win(m, 0, z + h - 2.013, 1.631, 1.549, 3, 2, DARK)
        m.angles.pop()
        return
    if style == "paired":
        trim(m, 2.765, 0.168, z + h - 0.124, 10.47, 0.136, WHITE, 0.264)
        u, v = (0.079, 6.594) if n == "35" else (0, 4.383)
        for x in (u, v):
            baystack(m, x, z, 2.936, h, c, n)
        m.angles.append((0, (u + v) / 2, 0.758 if n == "35" else 0.537))
        entrance(m, 0, z, 0.964, WHITE, False)
        trim(m, 0, 0.251, z + 2.192, 1.776, 0.213, CREAM, 0.281)
        sash(m, 0, z + h - 2.116, 1.032, 0.161, 1.482)
        m.angles.pop()
        return
    if style == "gable":
        gable(m, 0, 0.192, z + h - 0.241, 3.87, 1.241, WHITE)
        if n == "15":
            for v in (0.723, h - 1.992):
                win(m, 0, z + v, 2.758, 1.47, 4, 3)
        else:
            for u in (-0.67, 0.67):
                for v in (0.866, h - 2.073):
                    sash(m, u, z + v, 0.841, 0.162, 1.504, 1)
            for u in (-0.543, 0, 0.543):
                trim(
                    m, u, 0.227, z + h - 0.27, 0.088, 1.115 - abs(u) * 0.609, OAK, 0.133
                )
        m.angles.append((0, d * 2.874, 4.423))
        entrance(m, 0, z, 0.836, WHITE, False)
        rooflet(m, 0, z + 2.376, 1.464, 0.858, 0.488, SLATE)
        sash(m, 0, z + h - 2.143, 0.775)
        m.angles.pop()
        return
    x = -d * w * 0.158
    u = d * w * 0.321
    entrance(m, u, z, 0.893, WHITE if n not in ("42", "C1567") else DARK, n == "19")
    if style == "square":
        baystack(m, x, z, 2.917, h, c, n)
        if n == "4":
            trim(m, 5.19, -4.37, z - 0.266, 3.231, 2.46, OAK, 0.233)
            for u0 in np.linspace(3.761, 6.593, 12):
                trim(m, u0, -4.321, z - 0.193, 0.081, 2.39, (119, 84, 63), 0.107)
            for delta in (-0.614, 0.614):
                win(m, u + delta, z + 0.149, 0.231, 1.956, 1, 3)
            rooflet(m, u, z + 2.312, 1.731, 0.554, 0.221, WHITE)
    else:
        if n == "21":
            # Crop of 21 in the listing at 19 shows a broad gridded light.
            win(m, x, z + 0.694, 2.836, 1.576, 6, 4, WHITE, 0.184)
            trim(m, x, 0.222, z + 2.289, 3.014, 0.114, (133, 65, 44), 0.238, "brick")
        else:
            projecting(m, x, z, min(2.918, w * 0.509), 2.614, 0.757, WHITE, apron=WHITE)
        r = 1.877 if style == "ginger" else 1.247
        b = min(4.168, w * 0.619)
        if n == "21":
            # The archive of no. 19 shows a steep, white-edged gable
            # immediately over a gridded sash on the red side.
            b, r = 3.942, 1.817
            trim(m, x, 0.106, z + 2.397, 3.136, 0.109, (87, 72, 68), 0.417)
            trim(m, x, 0.094, z + 2.316, 3.005, 0.071, (104, 82, 72), 0.394)
        gable(m, x, 0.193, z + h - 0.341, b, r, c)
        if style == "ginger":
            for a in np.linspace(-1, 1, 17):
                trim(
                    m,
                    x + a * b * 0.492,
                    0.24,
                    z + h - 0.517 + (1 - abs(a)) * r,
                    0.114,
                    0.219,
                    WHITE,
                    0.162,
                )
            trim(m, x, 0.235, z + h + 0.165, 0.136, 0.617, WHITE, 0.134)
        if n == "21":
            win(m, x, z + h - 2.147, 1.561, 1.427, 4, 4, WHITE, 0.151)
        else:
            sash(m, x, z + h - 2.147, 1.457, 0.151, 1.427)
    win(m, u, z + h - 1.913, 1.227, 1.299)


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
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)
    if style in ("library", "heather"):
        (library if style == "library" else heather)(m, s, p, q)
        m.angles.pop()
        return
    if n == "4":
        zone(
            m,
            p,
            (3.611, y - 0.013, r + 0.037, t + 0.017),
            z - 0.747,
            z + 2.366,
            z + 2.595,
            c,
            role,
            1,
        )
        bounds = (x - 0.037, y - 0.013, 3.611, split)
    if n == "1":
        bounds = (-2.37, y - 0.022, 6.91, split)
    if n == "3":
        bounds = (-6.91, y - 0.022, 2.37, split)
    if n == "10":
        bounds = (x - 0.041, y - 0.026, r + 0.113, split + 0.027)
    if style in ("villa", "square", "twin", "paired", "coupled", "bow"):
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
    residence(m, s, w, h, q)
    if style not in ("paired", "timber"):
        trim(m, 0, 0.207, z + h - 0.116, w + 0.014, 0.131, SLATE, 0.224)
        trim(m, -w * 0.469, 0.146, z - 0.287, 0.078, h + 0.224, SLATE, 0.121)
    if n in ("5", "6", "7", "9", "16", "18", "19", "25", "42", "C1567"):
        u = w * 0.357 if s["door"] >= 0 else -w * 0.357
        stack(m, u, split * 0.482, ridge)
    for wall in front_walls(s):
        garden(m, {**s, "wall": wall})
    if n == "6":
        for j in range(3):
            trim(
                m,
                0,
                0.542 + j * 0.357,
                z - 0.724,
                1.619 - j * 0.048,
                0.967 - j * 0.085,
                SILL,
                0.394,
            )
        for side in (-1, 1):
            for step in range(9):
                trim(
                    m,
                    side * (0.771 + 0.056 * math.cos(step)),
                    0.239,
                    z + step * 0.298,
                    0.153 + 0.041 * (step % 3),
                    0.371,
                    (74, 88, 44),
                    0.322,
                    "plain",
                )
    if n in ("6", "18"):
        stack(m, -u, split * 0.48, ridge)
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

        m.angles.pop()
    m.angles.pop()
