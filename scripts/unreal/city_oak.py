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
    if s.get("boundary") == "historic":
        return {
            "2": [(-3.381, 4.791, 5.523), (3.381, 4.791, 5.523)],
            "8": [(-3.196, 4.475, 5.372), (3.196, 4.475, 5.372)],
            "10": [(0, 10.248, 5.419), (-4.791, 0.162, 5.89)],
            "16": [(-3.307, 0.447, 6.667), (3.307, 0.447, 6.667)],
            "7": [(-1.418, 7.947, 5.375)],
        }[s["number"]]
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
                radius = 0.212
                if s.get("boundary") == "historic":
                    radius = 0.347 if s["number"] == "16" else 0.287
                    if s["number"] == "10" and span < 1:
                        radius = 0.319
                result.append([*(cen + ax @ np.array([u, -d])), radius])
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


def record_villa(m, s, w, h, q):
    """Individual Oak Road photographs in HGP's 2010 appraisal, pp. 65?66."""
    z = s["ground"]
    n = s["number"]
    accent = {
        "2": (160, 139, 94),
        "8": (158, 64, 46),
        "10": (159, 72, 52),
        "16": (169, 148, 116),
    }[n]
    trim(m, 0, 0.035, z - 0.503, w, h + 0.42, accent, 0.082, "brick")
    if n == "2":
        for a, b in pairwise(q):
            if min(a[0], b[0]) < -w * 0.48 and abs(b[1] - a[1]) > 4.63:
                length = frame(m, a, b)
                trim(m, 0, 0.047, z - 0.467, length, h + 0.384, BRICK, 0.101, "brick")
                m.angles.pop()
        stack(m, 0.657, 2.648, s["ridge"] - 0.275)
    if n == "8":
        for side in (-1, 1):
            stack(m, side * w * 0.437, 3.55, s["ridge"] - 0.552)
    if n == "10":
        stack(m, -w * 0.421, 3.463, s["ridge"] - 0.236)
    spacing = {"2": 0.287, "8": 0.296, "10": 0.288, "16": 0.255}[n] * w
    for column in (-1, 0, 1):
        x = spacing * column
        for upper in (False, True):
            if not column and not upper:
                continue
            wid = 1.189 if column else 1.069
            ht = 1.575 if upper else 1.698
            base = z + (h - ht - 0.355 if upper else 0.724)
            trim(m, x, 0.082, base - 0.072, wid + 0.199, ht + 0.151, CREAM, 0.111)
            if n == "10" and not column:
                trim(m, x, 0.145, base, wid, ht, (195, 173, 134), 0.086)
            else:
                shade = (207, 203, 189) if n in ("8", "10") else (78, 86, 89)
                win(m, x, base, wid, ht, 1, 2, WHITE, 0.159, shade)
            low = base + ht + 0.062
            a = wid / 2 + 0.048
            m.poly(
                [
                    (x - a, -0.162, low),
                    (x + a, -0.162, low),
                    (x + a + 0.146, -0.162, low + 0.194),
                    (x - a - 0.146, -0.162, low + 0.194),
                ],
                WHITE,
                "ashlar",
            )
            trim(m, x, 0.184, low + 0.171, wid + 0.437, 0.061, WHITE, 0.168)
    leaf = {"2": INK, "8": (103, 29, 30), "10": (54, 48, 40), "16": (37, 79, 63)}[n]
    entrance(m, 0, z + 0.013, 1.062, leaf, False)
    arch(
        m,
        0,
        z + 2.125,
        1.248,
        0.592,
        0.174,
        WHITE if n != "16" else (174, 147, 114),
        INK,
        0.167,
    )
    for side in (-1, 1):
        trim(m, side * 0.688, 0.178, z - 0.081, 0.139, 2.209, accent, 0.201, "brick")
        trim(m, side * 0.686, 0.216, z + 2.071, 0.262, 0.12, CREAM, 0.213)
    for j in range(2):
        trim(m, 0, 0.614 + 0.333 * j, z - 0.709, 1.447, 0.699 - j * 0.138, GREY, 0.352)
    if n == "16":
        for side in (-1, 1):
            trim(m, side * 1.248, 0.239, z + 1.731, 0.108, 0.299, DARK, 0.198)
            trim(m, side * 1.248, 0.272, z + 1.778, 0.087, 0.189, CREAM, 0.112)


def old_screen(m, s, x, span, d):
    n = s["number"]
    z = s["ground"] - {"2": 0.268, "7": -0.086, "8": 0.463, "10": 0.326, "16": 0.409}[n]
    if n == "16":
        trim(m, x, d, z - 0.694, span, 2.073, (171, 163, 142), 0.433, "stone")
        trim(m, x, d + 0.037, z + 1.372, span + 0.091, 0.143, CREAM, 0.502)
        return
    if n == "10":
        if span < 1:
            trim(m, x, d, z - 0.412, 0.076, 3.183, INK, 0.084)
            trim(m, x, d + 0.042, z + 1.794, 0.417, 0.827, WHITE, 0.087)
            trim(m, x, d + 0.061, z + 2.261, 0.419, 0.409, (227, 185, 46), 0.046)
            for i in range(20):

                def point(j, r):
                    angle = j * math.pi / 10
                    return (
                        x + r * math.cos(angle),
                        -d - 0.083,
                        z + 2.467 + r * math.sin(angle),
                    )

                m.poly(
                    [
                        point(i, 0.138),
                        point(i, 0.185),
                        point(i + 1, 0.185),
                        point(i + 1, 0.138),
                    ],
                    (174, 44, 43),
                    "paint",
                )
            sign(m, "20", x, d + 0.102, z + 2.46, 0.215, 0.171, INK)
            return
        trim(m, x, d, z - 0.627, span, 1.159, BRICK, 0.207, "brick")
        trim(m, x, d + 0.021, z + 0.798, span, 0.093, SILL, 0.248)
        for u in np.linspace(-span / 2, span / 2, 40):
            trim(m, u, d, z + 0.524, 0.091, 0.281, SILL, 0.16)
            trim(m, u, d, z + 0.651, 0.184, 0.074, SILL, 0.151)
        for j in range(5):
            planting(
                m,
                -4.547 + 0.457 * j,
                d - 0.245,
                z + 0.47,
                0.52,
                0.577 + 0.188 * np.sin(j),
            )
        return
    pitch = span / round(span / 0.168)
    trim(m, x, d, z - 0.477, span, 0.784, BRICK, 0.166, "brick")
    for j in range(round(span / 0.168)):
        hue = {"2": (63, 56, 47), "7": (141, 124, 105), "8": (93, 63, 49)}[n]
        trim(
            m,
            x - span * 0.5 + (j + 0.5) * pitch,
            d,
            z + 0.223,
            pitch - 0.007,
            1.254 if n != "8" else 0.757,
            np.array(hue) + j % 4 * 3,
            0.115,
        )
    for side in (-1, 1):
        trim(
            m,
            x + side * span * 0.491,
            d + 0.062,
            z - 0.587,
            0.201,
            2.335 if n != "8" else 1.816,
            CREAM if n == "2" else OAK,
            0.233,
        )
    for j in range(4 if n != "7" else 8):
        off = x + span * (-0.335 + j * (0.213 if n != "7" else 0.104))
        planting(
            m,
            off,
            d - 0.417,
            z + 0.682,
            0.587,
            1.093 + 0.284 * math.sin(j) + (0.563 if n == "7" else 0),
        )


def villa(m, s, w, h, q):
    if s.get("boundary") == "historic":
        return record_villa(m, s, w, h, q)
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


def garden_row(m, s, p, w, z, bounds, h, c):
    """Oak Road gardens face west. The smaller kitchen windows face the service road."""
    from west_gate import prism

    n = int(s["number"])
    length = p.bounds[3]
    # The survey shows lean-to porches at the service side. The generated
    # road abuts the existing outline. Build the lobby against a recessed
    # wall inside it until the lane width is resurveyed.
    inset = s["entry_setback"]
    lower = p.intersection(sh.box(-10, -1, 10, length - inset))
    level = z + 2.631
    prism(m, lower, z - 1.312, level + 0.018, c, "brick", roof=None)
    zone(m, p, bounds, level, s["eave"], s["ridge"], c, "brick", 1)
    soffit = p.intersection(sh.box(-10, length - inset, 10, 15))
    for face in sh.get_parts(sh.constrained_delaunay_triangles(soffit)):
        if face.area > 0.001:
            m.poly(
                [
                    (*v, level)
                    for v in list(sh.orient_polygons(face).exterior.coords)[:3][::-1]
                ],
                SILL,
                "paint",
            )
    # The view across the lawn at No 26 shows pale alternating upper
    # panels, broad sitting-room windows and opposite-handed patio doors.
    sign_side = 1 if n in (22, 26, 30) else -1
    if sign_side < 0:
        trim(m, 0, 0.073, z + 2.359, w - 0.023, h - 2.39, WHITE, 0.133, "paint")
    trim(m, 0, 0.086, z + h - 0.131, w - 0.05, 0.117, WHITE, 0.177)
    trim(m, -w * 0.5 + 0.071, 0.124, z - 0.357, 0.083, h + 0.322, SLATE, 0.123)
    win(m, -sign_side * 0.331, z + h - 1.493, 2.284, 1.144, 3, 1, WHITE, 0.179)
    win(m, -sign_side * 0.367, z + 0.808, 2.759, 1.438, 3, 1, WHITE, 0.096)
    entry_garden = sign_side * 1.561
    trim(m, entry_garden, 0.103, z - 0.111, 0.989, 2.373, WHITE, 0.123)
    win(m, entry_garden, z + 0.491, 0.816, 1.572, 1, 1, WHITE, 0.204)
    if n in (22, 26, 30):
        stack(m, -w / 2 + 0.375, length * 0.494, s["ridge"])
    if n == 26:
        for i in range(3):
            trim(
                m,
                entry_garden,
                0.421 + 0.237 * i,
                z - 0.413,
                1.177,
                0.415 - 0.116 * i,
                (147, 116, 88),
                0.337,
            )
    # Reverse the local x-axis as well as the outward normal on the
    # eastern face. No 28 sits to the left of 30 when seen from the lane.
    m.angles.append((math.pi, 0, length))
    door_side = -1 if n in (20, 24, 28, 32) else 1
    lobby = door_side * 1.266
    trim(m, lobby, 0.038, level, 1.923, h - 2.635, WHITE, 0.083, "paint")
    win(m, -door_side * 0.977, z + h - 1.425, 1.973, 1.028, 3, 1, WHITE, 0.061)
    trim(m, 0, 0.105, z + h - 0.114, w - 0.042, 0.128, WHITE, 0.174)
    m.angles.pop()
    m.angles.append((math.pi, 0, length - inset))
    if n in (28, 30):
        win(m, -door_side * 0.743, z + 0.997, 1.343, 0.919, 2, 1, WHITE, 0.064)
    elif n not in (22, 24):
        win(m, -door_side * 0.877, z + 0.952, 1.476, 1.011, 2, 1, WHITE, 0.063)
    if n in (22, 24, 28, 32):
        d = {22: 0.827, 24: 0.836, 28: 0.963, 32: 0.952}[n]
        width = 3.652 if n in (22, 24) else 2.112
        centre = 0.014 if n in (22, 24) else lobby
        # Brick sill and glazed returns on 28. The end house has white
        # boarding around the paired porch openings, with a brick plinth.
        trim(
            m,
            centre,
            d,
            z - 0.691,
            width,
            1.342 if n == 28 else 0.951,
            c,
            d + 0.023,
            "brick",
        )
        trim(
            m,
            centre,
            d + 0.028,
            z + (0.638 if n == 28 else 0.237),
            width,
            1.741 if n == 28 else 2.173,
            WHITE,
            d + 0.048,
        )
        rooflet(m, centre, z + 2.341, width + 0.041, d + 0.102, 0.195, SLATE)
        m.angles.append((0, 0, -d - 0.035))
        entrance(m, lobby, z + 0.136, 0.89, WHITE, False)
        if n == 28:
            for off in (-0.718, 0.719):
                win(m, lobby + off, z + 0.818, 0.426, 1.368, 1, 1, WHITE, 0.087)
            m.angles.append((math.pi * 0.5, centre + width * 0.5, 0.486))
            win(m, 0, z + 0.818, 0.682, 1.323, 1, 1, WHITE, 0.059)
            m.angles.pop()
        elif n == 32:
            win(m, lobby + 0.714, z + 0.986, 0.42, 0.767, 1, 1, WHITE, 0.081)
            trim(m, lobby + 0.519, 0.081, z + 0.064, 0.07, 2.124, SILL, 0.057)
            trim(m, lobby - 0.141, 0.262, z - 0.385, 1.226, 0.491, GREY, 0.326)
        else:
            win(m, -door_side * 0.551, z + 0.917, 1.631, 1.128, 2, 1, WHITE, 0.073)
        m.angles.pop()
    else:
        entrance(m, lobby, z + 0.129, 0.943, WHITE, False)
        if n == 30:
            for i in range(3):
                trim(
                    m,
                    lobby,
                    0.249 + i * 0.316,
                    z - 0.492,
                    1.141,
                    0.604 - 0.143 * i,
                    GREY,
                    0.358,
                )
            for side in (-1, 1):
                trim(
                    m,
                    lobby + side * 0.629,
                    0.925,
                    z - 0.61,
                    0.244,
                    0.987,
                    PAINT["buff"],
                    1.048,
                    "brick",
                )
                trim(
                    m, lobby + side * 0.629, 0.935, z + 0.352, 0.288, 0.102, GREY, 1.119
                )
                trim(
                    m, lobby + side * 0.596, 1.084, z + 0.411, 0.046, 0.379, INK, 0.047
                )
                trim(m, lobby + side * 0.596, 0.661, z + 0.775, 0.051, 0.046, INK, 0.91)
    m.angles.pop()


def planting(m, x, d, z, r, h):
    """Tapered clipped shrubs along the photographed garden edge."""
    for j in range(9):
        pts = [j * math.tau / 9, (j + 1) * math.tau / 9]
        for i, ((t, a), (t1, b)) in enumerate(
            pairwise([(0.038, 0.43), (0.32, 1), (0.84, 0.823), (1.0, 0.412)])
        ):
            m.poly(
                [
                    (
                        x + r * scale * math.cos(p),
                        -d + r * scale * math.sin(p),
                        z + height * h,
                    )
                    for p, scale, height in (
                        (pts[0], a, t),
                        (pts[1], a, t),
                        (pts[1], b, t1),
                        (pts[0], b, t1),
                    )
                ],
                (59 + 6 * i, 78 + 4 * (j % 3) + 7 * i, 37 + 7 * i),
                "paint",
            )
    m.poly(
        [
            (x + 0.412 * r * math.cos(p), -d + 0.412 * r * math.sin(p), z + h)
            for p in np.arange(9) * math.tau / 9
        ],
        (88, 121, 62),
        "paint",
    )


def side_drive(m, s):
    """Follow the sloping drive at No 1, leaving the tree pit clear."""
    from city_bryanston import House

    _, origin, axes = locality(s)
    surface = House.__new__(House)
    surface.origin = origin
    surface.u, surface.v = axes.T
    surface.z = 0
    for a, b, c in ((-4.169, -2.222, (140, 70, 52)), (-2.222, 1.913, (179, 168, 150))):
        for x, r in pairwise(np.linspace(a, b, 7)):
            for y, t in pairwise(np.linspace(-6.279, -0.074, 14)):
                m.poly(
                    [
                        (xx, yy, surface.surface(xx, yy) + 0.088)
                        for xx, yy in ((x, y), (r, y), (r, t), (x, t))
                    ],
                    c,
                    "stone",
                )


def lilacs(m, s, w, h):
    """Nos. 12 and 14 retain the shared central entrance head."""
    z = s["ground"]
    left = s["number"] == "14"
    sign = 1 if left else -1
    dx = sign * (w / 2 - 0.778)
    outside = -sign * 0.988
    sash(m, outside, z + 0.754, 1.472, 0.249, 1.722, 1)
    trim(m, outside, 0.36, z + 2.568, 1.874, 0.145, SILL, 0.437)
    for i in (-1, 1):
        trim(m, outside + i * 0.821, 0.31, z + 0.476, 0.164, 2.142, WHITE, 0.289)
        sash(m, outside + i * 0.398, z + h - 2.144, 0.565, 0.179, 1.624, 1)
    entrance(m, dx, z, 0.944, WHITE, True)
    trim(m, dx, 0.534, z + 2.594, 1.549, 0.204, SILL, 0.596)
    sash(m, dx, z + h - 2.146, 0.643, 0.166, 1.608, 1)
    for i in (-1, 1):
        trim(m, dx + i * 0.649, 0.438, z - 0.163, 0.184, 2.812, WHITE, 0.404)
    if left:
        # Red brick side face alongside the car, with ivy at the shoulder.
        m.angles.append((-math.pi * 0.5, -w * 0.5, 4.174))
        trim(m, 0, 0.065, z - 0.428, 8.347, h + 0.391, BRICK, 0.157, "brick")
        for floor in (0.859, h - 2.111):
            sash(m, -2.32, z + floor, 1.016, 0.184, 1.487, 1)
        m.angles.pop()
        for i in range(17):
            trim(
                m,
                -w * 0.5 + 0.071 + 0.045 * math.sin(i),
                0.239,
                z + 0.224 + i * 0.321,
                0.322 + 0.122 * (i % 3),
                0.391,
                (62, 82 + 6 * (i % 4), 43),
                0.34,
            )
        for i in range(6):
            planting(
                m,
                -2.368 + i * 0.482,
                1.017,
                z - 0.161,
                0.476,
                1.198 + 0.086 * math.cos(i),
            )
        stack(m, -w * 0.5 + 0.375, s["split"] * 0.485, s["ridge"])


def red_cottage(m, s, w, h):
    z = s["ground"]
    # The side entrance of 42 is on the setback, not in the bow.
    m.angles.append((0, -3.284, 2.422))
    entrance(m, 0, z, 0.947, INK, False)
    arch(m, 0, z + 2.085, 1.206, 0.203, 0.121, WHITE, INK, 0.094)
    trim(m, 0, 0.205, z + 2.421, 1.542, 0.113, WHITE, 0.249)
    sash(m, 0, z + h - 2.123, 0.926, 0.144, 1.429, 1)
    m.angles.pop()
    x = 0.074
    h1 = h - 0.813
    trim(m, x, 0.523, z - 0.371, 2.997, h1 + 0.387, BRICK, 0.531, "brick")
    for base in (0.768, h1 - 1.925):
        win(m, x, z + base, 2.31, 1.561, 3, 2, WHITE, 0.683)
        trim(m, x, 0.709, z + base - 0.144, 2.556, 0.129, WHITE, 0.272)
    trim(m, x, 0.711, z + 2.751, 3.052, 0.227, WHITE, 0.231)
    gable(m, x, 0.799, z + h1, 4.239, 1.722, BRICK)
    for side in (-1, 1):
        m.poly(
            [
                (x, -0.878, z + h1 + 1.757),
                (x + side * 2.165, -0.878, z + h1),
                (x + side * 2.165, -0.878, z + h1 - 0.165),
                (x, -0.878, z + h1 + 1.593),
            ][::side],
            WHITE,
            "paint",
        )


def oaklea(m, s, h, c):
    # One faceted projection is visible at the property line in the photograph
    # of 35. The other face in the old twin-bay design had obscured the door.
    z = s["ground"]
    x = 4.358
    baystack(m, x, z, 3.301, h, c, "26")
    trim(m, x, 0.617, z + 2.546, 2.336, 0.204, SILL, 0.253)
    for a in (-1.189,):
        for b in (0.784, h - 2.189):
            sash(m, a, z + b, 1.073, 0.139, 1.599, 1)
    entrance(m, 1.195, z, 1.003, CREAM, False)
    sash(m, 1.193, z + h - 2.184, 0.978, 0.147, 1.589, 1)
    trim(m, 1.192, 0.334, z + 2.449, 1.623, 0.182, SILL, 0.497)


def residence(m, s, w, h, q):
    z = s["ground"]
    d = s["door"]
    n = s["number"]
    style = s["style"]
    c = PAINT[s["colour"]]
    if n in ("12", "14"):
        lilacs(m, s, w, h)
        return
    if n == "42":
        red_cottage(m, s, w, h)
        return
    if n == "29":
        oaklea(m, s, h, c)
        return
    if style == "villa":
        villa(m, s, w, h, q)
        return
    if style == "bow":
        bow(m, 0, 3.737, z, h, WHITE)
        if n == "1":
            side_drive(m, s)
            for a, b in pairwise(np.linspace(-1, 1, 8)):
                p = (a * 1.8685, 0.016 - 0.779 * (1 - a * a))
                r = (b * 1.8685, 0.016 - 0.779 * (1 - b * b))
                span = frame(m, p, r)
                trim(m, 0, 0.066, z - 0.475, span + 0.019, 1.023, BRICK, 0.076, "brick")
                m.angles.pop()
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
        trim(
            m,
            0.275 if n == "5" else 0,
            0.081,
            z - 0.427,
            w - (0.601 if n == "5" else 0.051),
            0.742,
            WHITE,
            0.117,
        )
        if n == "5":
            m.angles.append((0, 4.317, 0.637))
            entrance(m, 0, z, 0.961, INK, False)
            win(m, 0, z + 2.207, 0.924, 0.417, 2, 1, WHITE, 0.153)
            m.angles.pop()
            for i in range(4):
                planting(m, 5.13 + 0.25 * i, 0.459, z - 0.086, 0.423, 1.499 + 0.131 * i)
        sash(m, -d * 4.854, z + h - 2.094, 1.025, -0.488, 1.516, 1)
        if n == "7":
            sash(m, -d * 4.252, z + 0.811, 1.038, -0.489, 1.507, 1)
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


def stock_pair(m, s, w, h, p):
    """Southern member. Keep the shared hip and the number 14 door jamb."""
    from city_marine import datum

    z = s["ground"]
    x, y, r, _t = p.bounds
    hipped(
        m,
        p,
        (x - 5.419, y - 0.01, r + 0.02, s["split"]),
        z - 0.917,
        s["eave"],
        s["ridge"],
        PAINT["buff"],
        "brick",
    )
    # A shallow rear lean-to in the garden view. Measured to 7 May 2024.
    for y0, y1, h0, h1 in (
        (8.66, 11.348, 27.912, 26.758),
        (11.348, 13.818, 25.458, 24.364),
    ):
        for ring1 in sh.get_parts(p.intersection(sh.box(-4, y0, 4, y1))):
            if ring1.area < 0.003:
                continue

            def height(d, y0=y0, y1=y1, h0=h0, h1=h1):
                return h0 + (h1 - h0) * (d - y0) / (y1 - y0)

            coords = sh.orient_polygons(ring1).exterior.coords
            for a, b in pairwise(coords):
                m.poly(
                    [
                        (*a, z - 0.916),
                        (*b, z - 0.916),
                        (*b, height(b[1])),
                        (*a, height(a[1])),
                    ],
                    CREAM,
                    "paint",
                )
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(ring1)):
                m.poly(
                    [
                        (*a, height(a[1]))
                        for a in sh.orient_polygons(tri).exterior.coords[:-1]
                    ],
                    SLATE,
                    "tile",
                )
    m.angles.append((math.pi, -1.031, 13.761))
    win(m, 0.02, z + 0.864, 1.624, 0.994, 2, 1, WHITE, 0.116)
    m.angles.pop()
    # Three upper groups across the pair. One single upper sash here,
    # no extra short window over either arch.
    x = 0.704
    for bz in (z + 0.752, z + 3.662):
        sash(m, x, bz, 1.342, 0.217, 1.626, 1)
        for side in (-1, 1):
            trim(m, x + side * 0.757, 0.239, bz - 0.054, 0.146, 1.856, WHITE, 0.231)
        trim(m, x, 0.278, bz - 0.081, 1.734, 0.128, WHITE, 0.285)
    dx = -w / 2 + 0.778
    entrance(m, dx, z, 0.944, WHITE, True)
    trim(m, dx, 0.534, z + 2.594, 1.549, 0.204, SILL, 0.596)
    for side in (-1, 1):
        trim(m, dx + side * 0.641, 0.438, z - 0.163, 0.183, 2.812, WHITE, 0.404)
        trim(m, x + side * 0.818, 0.451, z + 2.278, 0.113, 0.292, DARK, 0.289)
    trim(m, x, 0.464, z + 2.568, 2.112, 0.162, WHITE, 0.495)
    trim(m, -0.252, 0.49, z + 2.779, 3.689, 0.113, GREY, 0.441)
    trim(m, 0.039, 0.121, z + 5.687, 5.448, 0.196, (125, 102, 77), 0.184)
    trim(m, 0.018, 0.173, s["eave"] - 0.065, w, 0.113, INK, 0.27)
    trim(m, 0.642, 0.051, z - 0.416, 3.765, 0.611, CREAM, 0.113)
    frame(m, (2.721, 0.012), (2.705, 8.702))
    trim(m, 0, 0.071, z - 0.721, 8.683, h + 0.713, BRICK, 0.151, "brick")
    for floor in (0.884, h - 2.119):
        sash(m, 1.578, z + floor, 1.015, 0.178, 1.408, 1)
    trim(m, 0.443, 0.204, z - 0.432, 0.074, h + 0.451, INK, 0.123)
    m.angles.pop()
    # The red timber gate is outside the wall, behind the front hedge.
    trim(m, 3.563, -0.591, z - 0.661, 1.705, 2.127, (106, 49, 37), 0.121, "plain")
    for j in range(12):
        trim(
            m,
            2.837 + 0.131 * j,
            -0.517,
            z - 0.612,
            0.117,
            2.086,
            (127 + 6 * (j % 2), 65, 49),
            0.053,
            "plain",
        )
    _, mid, ax = locality(s)
    for i in range(9):
        y = -0.361 - 0.784 * i
        x = dx + 0.018 + 0.169 * i + 0.044 * i * i
        m.poly(
            [
                (a, b, datum(*(mid + ax @ [a, b])) + 0.064)
                for a, b in (
                    (x - 0.411, y - 0.784),
                    (x + 0.438, y - 0.802),
                    (
                        dx + 0.438 + 0.169 * max(0, i - 1) + 0.044 * max(0, i - 1) ** 2,
                        y,
                    ),
                    (
                        dx - 0.411 + 0.169 * max(0, i - 1) + 0.044 * max(0, i - 1) ** 2,
                        y,
                    ),
                )
            ],
            (104, 102, 98),
            "plain",
        )
    for j in range(5):
        planting(
            m, -2.421, 0.989 + 0.636 * j, z - 0.184, 0.478, 1.319 + 0.105 * math.sin(j)
        )


def old_villa(m, key):
    """One detached villa, split across two outlines. No second doorway."""
    a, b = (1104.5, 214.95), (1103.15, 210)
    _, mid, ax = locality({"a": a, "b": b})
    p = sh.Polygon((outlines()[key] - mid) @ ax)
    frame(m, a, b)
    south = STUDY[key]["design"]["number"] == "C1598"
    c = PAINT["buff"]
    z = 21.221
    lower = 20.032
    centre = p.intersection(sh.box(-7.741, -1, 2.581, 10.591))
    hipped(m, centre, (-7.753, -0.015, 2.608, 9.161), lower, 26.795, 28.568, c, "brick")
    zone(
        m,
        centre,
        (-7.754, 9.161, 2.631, 10.593),
        lower,
        25.177 if south else 26.518,
        25.293 if south else 26.592,
        c,
        "brick",
        1,
    )
    out = p.difference(centre)
    if south:
        zone(m, out, (2.581, 0.632, 4.707, 6.064), lower, 26.187, 26.541, c, "brick", 0)
        zone(
            m, out, (2.581, 6.064, 4.707, 10.491), lower, 24.901, 25.959, c, "brick", 1
        )
    else:
        zone(
            m,
            out,
            (-9.892, 0.632, -7.741, 10.491),
            lower,
            26.419,
            26.562,
            c,
            "brick",
            0,
        )
    x = -0.069 if south else -5.108
    trim(m, x, 0.096, 26.704, 5.114, 0.139, INK, 0.271)
    for k in (1.538, -1.538):
        pos = x + k
        for dz in (0.709, 3.397):
            if dz < 2 and abs(pos + 2.565) < 1.1:
                continue
            sash(m, pos, z + dz, 0.912, 0.127, 1.483, 1)
    side = 3.589 if south else -8.813
    for dz in (0.745, 3.213):
        sash(m, side, z + dz, 0.767, -0.653, 1.216, 1)
    if south:
        entrance(m, -2.561, z, 1.038, INK, True)
        trim(m, -2.561, 0.383, z + 2.482, 1.783, 0.172, CREAM, 0.673)
    else:
        stack(m, -6.795, 7.193, 28.324)
    m.angles.pop()


def build(m, key):
    if STUDY[key]["design"]["number"] in ("C1598", "C1612"):
        old_villa(m, key)
        return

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
    if n == "12":
        stock_pair(m, s, w, h, p)
        m.angles.pop()
        return
    if "entry_setback" in s:
        garden_row(m, s, p, w, z, bounds, h, c)
        m.angles.pop()
        return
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
        # Keep the main hip aligned to No 3. The side store is a separate
        # low volume, previously omitted where the hip clipped the plan.
        cut = -2.37
        store = p.intersection(sh.box(-12, 0, cut, 24))
        zone(
            m,
            store,
            (x - 0.119, 6.602, cut + 0.053, t + 0.123),
            z - 1.284,
            z + 2.398,
            z + 2.574,
            c,
            "brick",
            0,
        )
        p = p.intersection(sh.box(cut, -1, 19, 24))
        bounds = (cut, y - 0.022, 6.91, split)
    if n == "3":
        bounds = (-6.91, y - 0.022, 2.37, split)
    if n == "8":
        # The north return is the low part of the rear wing.
        core = p.intersection(sh.box(q[4, 0], -0.084, w * 0.5 + 0.024, split))
        hipped(m, core, core.bounds, z - 0.917, eave, ridge, c, role, hip_run=3.367)
        from west_gate import prism

        annex = sh.simplify(p.difference(core), 0.003)
        prism(m, annex, z - 0.884, 25.074, c, role, 1, split, 0.307, SLATE)
        split = t + 0.074
    if n == "10":
        bounds = (x - 0.041, y - 0.026, r + 0.113, split + 0.027)
    if style == "lilacs":
        bounds = (
            x - 5.419 if n == "12" else x - 0.02,
            y - 0.01,
            r + 5.421 if n == "14" else r + 0.02,
            split,
        )
    if n == "8":
        pass
    elif style in ("villa", "square", "twin", "paired", "coupled", "bow", "lilacs"):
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
        if s.get("boundary") == "historic":
            old_screen(m, s, *wall)
        elif n == "5":
            mid, length, depth = wall
            for x1 in np.linspace(mid - length * 0.476, mid + length * 0.476, 4):
                trim(m, x1, depth, z - 0.447, 0.091, 1.493, (159, 85, 49), 0.112)
            for y1 in (0.123, 0.376, 0.678, 0.985):
                trim(m, mid, depth + 0.029, z + y1, length, 0.076, (178, 93, 48), 0.068)
        elif n == "42":
            for off in (-0.538, 0.534):
                planting(
                    m, wall[0] + off, wall[2], z - 0.194, 0.713, 2.523 + off * 0.303
                )
        else:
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
    if n == "1":
        m.angles.append((math.pi, 0, t))
        win(m, -0.317, z + 0.658, 1.636, 1.244)
        win(m, 3.316, z + 1.08, 0.811, 0.746)
        m.angles.pop()
        m.angles.pop()
        return
    for a, b in pairwise(q):
        if b[0] - a[0] > -2.446 or min(a[1], b[1]) < t - 1.1:
            continue
        span = frame(m, a, b)
        if n == "2":
            m.angles.pop()
            continue
        high = s["rear"] if split < t or n == "8" else eave
        count = max(1, round(span / 2.79))
        for j in range(count):
            u = span * ((j + 0.5) / count - 0.5)
            if high - z > 2.427:
                win(m, u, z + 0.786, 1.161, 1.124)
            if high - z > 4.746:
                win(m, u, high - 1.857, 1.164, 1.218)

        m.angles.pop()
    m.angles.pop()
