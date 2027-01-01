"""Manor Road South and Tranby Road. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden, projecting
from city_obelisk import BLUE, OAK, PAINT, gable, hipped, sash, stack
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
    triangle,
)
from old_high import arch
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/manor.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


# Thresholds follow the local EA terrain at each street door. The imported
# site heights and roof planes stay fixed to the original survey datum.
THRESHOLDS = {
    "T4": 24.369,
    "T9": 24.763,
    "T5": 24.49,
    "T6": 24.49,
    "T12A": 25.162,
    "T14": 25.162,
    "T15": 25.19,
    "T16": 25.24,
}


def bins(s):
    if s["number"] == "T15":
        for x, c in [
            (2.116, (44, 93, 49)),
            (2.722, (42, 79, 122)),
            (-1.25, (47, 91, 56)),
        ]:
            yield x, 1.241, c
    if s["number"] == "T16":
        yield 1.224, 1.778, (41, 99, 68)


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _w, cen, ax = locality(s)
        for x, d, c1 in bins(s):
            result.append([*(cen + ax @ np.array([x, -d])), 0.341])
        for x, d, z, r, h in plantings(s):
            result.append([*(cen + ax @ np.array([x, -d])), r])
        if "wall" not in s:
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def shrub(m, x, d, z, r, h):
    # Ring profile gives an irregular crown and darker lower leaves above the bed.
    prev = None
    for j, (u, b) in enumerate(
        ((0, 0.626), (0.283, 1), (0.729, 0.912), (0.96, 0.531), (1, 0.146))
    ):
        ring = []
        for i in range(7):
            a = i * 2 * np.pi / 7
            radius = r * b * (1 + 0.086 * np.cos(3 * i + 2 * j))
            ring.append(
                (x + radius * np.cos(a), -d + 0.799 * radius * np.sin(a), z + u * h)
            )
        if prev:
            for i in range(7):
                c = (46 + j * 6, 66 + j * 7 + (i % 3) * 5, 32 + j * 3)
                m.poly([prev[i - 1], prev[i], ring[i]], c, "plain")
                m.poly([prev[i - 1], ring[i], ring[i - 1]], c, "plain")
        prev = ring
    m.poly(ring, LEAF, "plain")


def plantings(s):
    n = s["number"]
    z = s["ground"]
    if n == "T6":
        yield -1.027, 1.662, z, 0.327, 0.569
        return
    if "wall" not in s:
        return
    x, b, d = s["wall"]
    if n == "M7":
        yield -1.612, 1.847, z - 0.083, 0.437, 2.667
    if n == "T12A":
        yield 1.716, 1.819, z, 0.527, 1.49
    if n in ("M4", "T5", "T9", "T12A"):
        for j in range(3):
            u = x + (j - 1) * b * 0.277
            r = min(0.441, b * 0.166)
            yield (
                u,
                d - 0.665,
                z - 0.106,
                r,
                (1.011 if n != "T5" else 1.213) + 0.106 * ((j + 2) % 3),
            )


def forecourt(m, s):
    n = s["number"]
    z = s["ground"]
    for item in plantings(s):
        shrub(m, *item)
    for x, d, c in bins(s):
        trim(m, x, d, z - 0.074, 0.507, 0.984, c, 0.568)
        trim(m, x, d, z + 0.876, 0.558, 0.087, SLATE, 0.619)
    garden(m, s)
    if "wall" not in s:
        return
    x, b, d = s["wall"]
    if n == "M23":
        u = x - b * 0.439
        trim(m, u, d + 0.034, z - 0.131, 0.082, 2.999, GREY, 0.089)
        trim(m, u, d + 0.09, z + 2.116, 0.588, 0.654, WHITE, 0.068)
        trim(m, u, d + 0.136, z + 2.179, 0.319, 0.301, BLUE, 0.031)
        trim(m, u, d + 0.137, z + 2.619, 0.476, 0.071, DARK, 0.033)


def hall(m, s, p):
    # Low entrance on the northeast side of the parish hall, at the break
    # between the two EA roof plateaux. Stepped brick piers face Tranby Road.
    z = s["ground"]
    x, y, r, t = p.bounds
    zone(
        m,
        p,
        (x - 0.04, y - 0.01, -6.64, t + 0.02),
        z - 1.35,
        z + 4.597,
        z + 4.853,
        BRICK,
        "brick",
        1,
    )
    zone(
        m,
        p,
        (-6.64, y - 0.01, r + 0.04, t + 0.02),
        z - 1.35,
        s["eave"],
        s["ridge"],
        BRICK,
        "brick",
        1,
    )
    trim(m, -9.365, 0.457, z + 4.219, 5.735, 0.491, SLATE, 0.688)
    trim(m, -7.943, 0.224, z + 1.368, 2.107, 2.574, INK, 0.411)
    for dx in (-0.477, 0.477):
        win(m, -7.943 + dx, z + 1.549, 0.887, 2.341, 1, 1, WHITE, 0.461)
        trim(m, -7.943 + dx, 0.515, z + 2.549, 0.918, 0.153, WHITE, 0.099)
        trim(m, -7.943 + dx, 0.514, z + 1.462, 0.922, 0.238, SILL, 0.109)
    trim(m, -10.357, 0.226, z + 2.491, 0.689, 0.843, (222, 172, 25), 0.391)
    trim(m, -10.357, 0.431, z + 2.516, 0.544, 0.749, (30, 121, 64), 0.047)
    trim(m, -5.708, 0.321, z - 0.955, 1.931, 8.213, BRICK, 0.786, "brick")
    trim(m, -5.693, 0.754, z + 4.653, 1.412, 1.857, (49, 104, 171), 0.118)
    for j, label in enumerate(("PEAR", "TREE", "CHURCH", "HALL")):
        sign(m, label, -5.693, 0.821, z + 6.173 - j * 0.374, 1.283, 0.286)
    for j in range(5):
        x = -3.692 + 2.759 * j
        win(m, x, z + 1.781, 1.91, 4.483, 2, 1, WHITE, 0.145)
        trim(m, x, 0.236, z + 2.691, 1.981, 0.729, INK, 0.173)
        trim(m, x, 0.234, z + 5.614, 1.981, 0.106, SILL, 0.188)
        trim(m, x + 1.396, 0.357, z - 1.146, 0.778, 8.417, BRICK, 0.735, "brick")
    trim(m, 2.011, 0.236, z + 6.239, 14.182, 0.984, BRICK, 0.458, "brick")
    trim(m, 2.796, 0.425, z + 7.191, 18.982, 0.121, GREY, 0.594)
    trim(m, 2.795, -t - 0.061, z + 7.124, 18.582, 0.097, SLATE, 0.209)
    for x in (-10.358, -7.924):
        win(m, x, z + 1.982, 1.989, 1.103, 3, 1, WHITE, 0.13 - t)
    # Hall ramp door is 1.41 m above the low rear ground. The railing
    # descends toward the access court, in front of the service block.
    trim(m, -8.11, 1.644, z + 0.482, 3.844, 1.126, GREY, 2.827)
    for j, ht in enumerate((1.427, 1.422, 1.396, 1.337, 1.388, 1.346, 1.206)):
        trim(
            m,
            -4.361 + j * 2.361,
            0.917,
            z + 0.29,
            2.363,
            ht - 0.229,
            (67, 99, 47),
            0.731,
            "plain",
        )
    if "wall" in s:
        x, b, d = s["wall"]
        for i in range(8):
            u = x + b * (i - 3.5) / 8
            trim(m, u, d, z - 0.333, b * 0.126, 2.088 - 0.031 * i, GREY, 0.279)
            trim(m, u, d, z + 1.711 - 0.031 * i, b * 0.131, 0.072, SILL, 0.322)
            trim(m, u, d, z + 2.751 - 0.031 * i, b * 0.131, 0.079, SILL, 0.154)
            for dx in (-0.165, 0, 0.165):
                trim(m, u + dx, d, z + 1.738 - 0.031 * i, 0.042, 1.049, SILL, 0.059)


def manor(m, s, w, h, q):
    n = s["number"]
    z = s["ground"]
    d = s["door"]
    c = PAINT[s["colour"]]
    xs = q[q[:, 1] < 1.48, 0]
    span = np.ptp(xs)
    mid = (max(xs) + min(xs)) / 2
    if not d:
        entrance(m, 0, z, 1.185, WHITE, True)
        sash(m, 0, z + h - 2.038, 1.013, 0.122, 1.578, 1)
        for i in (-1, 1):
            u = i * w * 0.277
            win(m, u, z + 0.718, 2.698, 1.619, 4, 2, WHITE, 0.154)
            sash(m, u, z + h - 2.108, 2.348, 0.167, 1.603, 3)
            rooflet(m, u, z + 2.538, 3.917, 0.847, 0.252, SLATE)
        if n == "M4":
            trim(m, 0, 0.544, z + 2.709, 2.368, 0.177, WHITE, 0.944)
            for u in (-0.957, 0.957):
                trim(m, u, 0.555, z + 0.071, 0.237, 2.731, CREAM, 0.261)
                trim(m, u, 0.552, z + 2.817, 0.287, 0.312, WHITE, 0.321)
        return
    # The mapped projection is already inside the footprint for the lower
    # numbers. The outer wall line determines the width of the door recess.
    b = min(3.057, span - 1.627)
    x = mid - d * (span - b - 0.523) * 0.5
    u = mid + d * (span / 2 - 0.784)
    trim(m, u, -0.28, z - 0.534, 1.331, h + 0.552, c, 0.796)
    entrance(
        m,
        u,
        z,
        0.871,
        {
            "M7": INK,
            "M9": (119, 36, 32),
            "M13": DARK,
            "M17": (147, 193, 175),
            "M25": INK,
        }.get(n, WHITE),
        n not in ("M23", "M25", "M27", "M29"),
    )
    sash(m, u, z + h - 1.998, 0.787, 0.169, 1.429, 1)
    if s["style"] == "box":
        colour = INK if n == "M7" else WHITE
        for v in (0.712, h - 1.986):
            win(m, x, z + v, b - 0.512, 1.613, 3, 2, colour, 0.19)
            trim(
                m,
                x,
                0.233,
                z + v - 0.057,
                b - 0.283,
                0.112,
                INK if n in ("M7", "M13") else SILL,
                0.147,
            )
        if n in ("M11", "M15", "M17"):
            for j in range(4):
                trim(
                    m,
                    x,
                    0.195,
                    z + 2.561 + j * 0.159,
                    b,
                    0.178,
                    (149 - j * 4, 65, 47),
                    0.228,
                    "tile",
                )
        if n == "M7":
            for j in range(8):
                trim(
                    m,
                    x + 0.271 * (j - 3.5),
                    0.213,
                    z + 2.874,
                    0.186,
                    0.147,
                    SILL,
                    0.135,
                )
    else:
        # Narrow vertical sashes on a three-sided projection.
        pts = [
            (x - b / 2, 0.018),
            (x - b * 0.297, -0.489),
            (x + b * 0.297, -0.489),
            (x + b / 2, 0.018),
        ]
        for j, (a, bb) in enumerate(pairwise(pts)):
            span1 = frame(m, a, bb)
            trim(m, 0, 0.036, z - 0.434, span1 + 0.014, h + 0.476, c, 0.071)
            for v in (0.677, h - 2.062):
                sash(m, 0, z + v, span1 * (0.672 if j == 1 else 0.624), 0.209, 1.567, 1)
                trim(
                    m,
                    0,
                    0.244,
                    z + v - 0.067,
                    span1 + 0.027,
                    0.121,
                    INK if n in ("M23", "M29", "M31", "M33") else WHITE,
                    0.178,
                )
            m.angles.pop()
            m.poly(
                [(*a, z + h + 0.019), (*bb, z + h + 0.019), (x, 0.069, z + h + 0.434)],
                SLATE,
                "tile",
            )
        trim(m, u, 0.207, z + 2.362, 1.444, 0.154, WHITE, 0.274)
    depth = 0.231 if s["style"] == "box" else 0.758
    cap = (
        BLUE
        if n == "M17"
        else INK
        if n in ("M9", "M15", "M29", "M31", "M33")
        else WHITE
    )
    gable(m, x, depth, z + h - 0.097, b + 0.419, 1.238, cap)
    if cap != WHITE:
        for side in (-1, 1):
            a = (x + side * (b + 0.413) * 0.5, -depth - 0.146, z + h - 0.096)
            b1 = (x, -depth - 0.146, z + h + 1.146)
            points = [
                a,
                b1,
                (x, -depth - 0.146, z + h + 0.934),
                (x + side * (b - 0.146) * 0.5, -depth - 0.146, z + h - 0.096),
            ]
            m.poly(points if side > 0 else points[::-1], cap, "paint")
        triangle(m, x, depth + 0.058, z + h - 0.102, b - 0.233, 0.917, WHITE)
    if n in ("M15", "M17", "M23", "M25"):
        trim(
            m,
            x,
            depth + 0.158,
            z + h - 0.092,
            0.088,
            1.081,
            cap if n != "M23" else SILL,
            0.129,
        )


def masonry_bay(m, n, x, z, span):
    # Lintel and sill wrap the three walls. These are punched openings.
    pts = [
        (x - span * 0.5, 0.011),
        (x - span * 0.303, -0.711),
        (x + span * 0.303, -0.711),
        (x + span * 0.5, 0.011),
    ]
    for j, (a, b) in enumerate(pairwise(pts)):
        width = frame(m, a, b)
        trim(m, 0, 0.042, z - 0.635, width + 0.024, 3.113, BRICK, 0.109, "brick")
        win(
            m,
            0,
            z + 0.571,
            1.076 if j == 1 else 0.491,
            1.697,
            1,
            2,
            DARK if n == "T6" else WHITE,
            0.156,
        )
        for level in (0.473, 2.299):
            trim(m, 0, 0.191, z + level, width + 0.076, 0.144, WHITE, 0.253)
        m.angles.pop()
        m.poly([(*a, z + 2.452), (*b, z + 2.452), (x, 0.104, z + 3.024)], SLATE, "tile")


def tranby(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    d = s["door"]
    x = -d * 1.027
    u = d * (w * 0.5 - 0.871)
    if n == "T16":
        # No shared canopy over this front. The paired sashes sit above two
        # isolated low bay roofs at 15 and 16. Keep the bin clear of the entry.
        trim(m, u, 0.174, z + 2.189, 1.084, 0.155, WHITE, 0.198)
        trim(m, 0, 0.126, z + h - 0.118, w, 0.17, WHITE, 0.224)
        trim(m, -0.621, 3.093, z - 0.457, 4.274, 1.115, BRICK, 0.24, "brick")
        for level in (0.713, 1.164):
            trim(m, -0.623, 3.093, z + level, 4.231, 0.049, INK, 0.075)
        for j in range(24):
            trim(m, -2.596 + 0.169 * j, 3.095, z + 0.657, 0.035, 0.587, INK, 0.044)
        for x1 in (-2.623, 1.392):
            trim(m, x1, 3.091, z - 0.413, 0.341, 1.743, BRICK, 0.362, "brick")
            trim(m, x1, 3.096, z + 1.317, 0.368, 0.066, GREY, 0.377)
        # The short outer fence separates the hall court from this plot.
        for j in range(11):
            trim(
                m,
                -2.762,
                0.16 + j * 0.264,
                z - 0.853,
                0.104,
                2.165,
                (123, 76, 58),
                0.259,
                "plain",
            )
    elif n == "T9":
        # Light gable cheek, white drip course and a short brick return.
        trim(m, x, 0.188, z + h - 0.071, 2.288, 0.147, WHITE, 0.249)
        trim(m, 2.354, 1.882, z - 0.446, 0.161, 1.169, BRICK, 2.735, "brick")
        for x1 in (-0.276, 2.302):
            trim(m, x1, 3.219, z - 0.487, 0.287, 1.391, BRICK, 0.297, "brick")
            trim(m, x1, 3.22, z + 0.889, 0.311, 0.071, GREY, 0.321)
    elif n == "T4":
        trim(m, -2.288, 3.148, z - 0.428, 0.346, 1.285, BRICK, 0.344, "brick")
        trim(m, -2.288, 3.148, z + 0.836, 0.392, 0.069, WHITE, 0.384)
        trim(m, -1.038, 3.13, z - 0.383, 2.378, 0.816, BRICK, 0.208, "brick")
        for j in range(12):
            trim(m, -2.078 + j * 0.186, 3.141, z + 0.414, 0.027, 0.407, INK, 0.043)
        trim(m, -1.037, 3.144, z + 0.769, 2.317, 0.051, INK, 0.069)
        trim(m, -2.612, 0.061, z - 0.438, 0.073, h + 0.421, INK, 0.124)

    if s["style"] == "apron":
        trim(m, d * 0.911, 0.169, z + 3.326, 3.563, h - 3.674, WHITE, 0.192)
        win(m, x, z + h - 2.086, 2.298, 1.521, 3, 2, WHITE, 0.304)
        win(m, x, z + 0.646, 2.94, 1.641, 4, 2, WHITE, 0.229)
        rooflet(m, 0, z + 2.511, w - 0.027, 0.751, 0.262, SLATE)
        entrance(m, u, z, 1.131, WHITE, False)
        if n == "T7":
            for dx in (-0.869, 0.869):
                # Paired roof windows rise with the slope of the front roof plane.
                slope = (s["ridge"] - s["eave"]) * 2 / s["split"]
                pts = [
                    (x + dx + du, v, z + h + 0.084 + slope * v)
                    for du, v in (
                        (-0.462, 2.181),
                        (0.462, 2.181),
                        (0.462, 3.472),
                        (-0.462, 3.472),
                    )
                ]
                m.poly(pts, INK, "glass")
        return
    large = n in ("T12A", "T14", "T15", "T16")
    painted = n in ("T5", "T6", "T1", "T2", "T3", "T4")
    projection = 2.757 if large else 2.594
    if large or n in ("T4", "T5", "T6", "T9"):
        masonry_bay(m, n, x, z, projection)
    else:
        projecting(
            m,
            x,
            z,
            projection,
            2.78 if large else 2.562,
            0.587,
            INK if n == "T6" else WHITE,
            apron=BRICK,
        )
    for v in (x, u):
        sash(
            m,
            v,
            z + h - 2.153,
            1.009 if n == "T9" and v == x else 1.193 if v == x else 0.811,
            0.174,
            1.631,
            1,
        )
    entrance(m, u, z, 0.889, INK if n in ("T6", "T14", "T12A") else WHITE, False)
    if n in ("T5", "T6"):
        trim(m, u, 0.374, z + 2.29, 1.79, 0.137, WHITE, 0.785)
        if n == "T6":
            arch(m, u + d * 0.819, z + 2.398, 3.302, 0.463, 0.238, CREAM, SILL, 0.1)
        trim(m, u + d * 0.694, 0.372, z + 0.016, 0.16, 2.283, WHITE, 0.172)
    elif painted:
        arch(m, u, z + 2.336, 1.618, 0.34, 0.214, WHITE, INK, 0.183)
        trim(m, u, 0.358, z + 2.273, 1.81, 0.14, SILL, 0.611)
    elif n == "T16":
        return
    elif large:
        rooflet(m, d * 1.635, z + 2.402, 2.446, 0.731, 0.473, SLATE)
    else:
        rooflet(m, u, z + 2.598, 1.577, 0.713, 0.329, SLATE)
    if large:
        trim(m, u + d * 0.684, 0.567, z + 1.791, 0.102, 0.831, OAK, 0.319)

    if n == "T9":
        gable(m, x, 0.213, z + h - 0.127, 2.177, 0.813, WHITE)


# Both cadastral halves belong to one converted villa, with different bays.
# Use a common local frame so both pieces meet on the original subdivision.
def villa(m, key):
    from city_marine import datum

    a, b = (1107.52, 449.96), (1107.55, 456.08)
    _, origin, axes = locality({"a": a, "b": b})
    left = STUDY[key]["design"]["number"] == "M31"
    p = sh.Polygon((outlines()[key] - origin) @ axes)
    frame(m, a, b)
    c = (229, 221, 201)
    z = 23.937
    hipped(m, p, (-3.119, -0.023, 9.745, 8.417), 22.663, 29.218, 31.477, c, "paint")
    zone(m, p, (-1.584, 8.417, 7.221, 15.589), 22.639, 28.596, 30.592, c, "paint", 0)
    if left:
        zone(
            m, p, (-1.597, 15.589, 3.233, 22.331), 22.439, 28.604, 29.601, c, "paint", 0
        )
    else:
        # Classified last returns identify a low rear store, not a continuation
        # of the two storeys on the southern half.
        zone(
            m, p, (2.968, 15.589, 6.978, 20.039), 22.439, 26.109, 26.683, c, "paint", 1
        )
    trim(
        m,
        0.006 if left else 6.014,
        0.094,
        29.126,
        6.114 if left else 5.911,
        0.172,
        INK,
        0.273,
    )

    def strip(x0, x1, y0, y1, colour):
        for x in np.arange(x0, x1, 0.94):
            for y in np.arange(y0, y1, 0.91):
                u, v = min(x1, x + 0.94), min(y1, y + 0.91)
                m.poly(
                    [
                        (i, j, datum(*(origin + axes @ [i, j])) + 0.074)
                        for i, j in ((x, y), (u, y), (u, v), (x, v))
                    ],
                    colour,
                    "plain",
                )

    def fence(x0, x1, y):
        for x in np.linspace(x0, x1, 4):
            m.box(x, y, 23.49, 0.141, 0.143, 1.926, (69, 58, 52), "plain")
        for i in range(8):
            m.box(
                0.5 * (x0 + x1),
                y,
                23.718 + 0.201 * i,
                x1 - x0,
                0.082,
                0.206,
                (120 - 4 * (i % 3), 93, 69),
                "plain",
            )

    if left:
        # The measured low strip sits outside the building polygon, between
        # the villa and the railway access path. Roof falls to its outside edge.
        wing = sh.Polygon(
            [
                (-4.819, 0.317),
                (-2.812, 0.317),
                (-2.812, 8.243),
                (-1.455, 8.243),
                (-1.455, 9.438),
                (-3.715, 9.438),
                (-4.819, 8.129),
            ]
        )
        zone(
            m,
            wing,
            (-4.824, 0.306, -0.416, 9.45),
            22.543,
            26.059,
            27.181,
            c,
            "paint",
            0,
        )
        frame(m, (-4.819, 0.317), (-2.812, 0.317))
        win(m, -0.141, z + 0.653, 1.462, 1.129, 3, 1, WHITE, 0.158)
        trim(m, 0, 0.068, 26.032, 2.135, 0.139, INK, 0.268)
        m.angles.pop()
        frame(m, (-4.819, 8.148), (-4.819, 0.317))
        entrance(m, 3.051, z, 0.885, WHITE, False)
        for x in (-2.421, 1.274):
            win(m, x, z + 0.622, 1.706, 1.085, 3, 1, WHITE, 0.158)
        trim(m, 0, 0.107, 25.994, 7.932, 0.126, INK, 0.221)
        m.angles.pop()
        trim(m, -2.231, 0.126, 23.573, 0.082, 5.593, INK, 0.101)
        sash(m, -2.511, 27.608, 0.671, 0.104, 1.013, 1)
        # Single centre entrance immediately to the right of the first bay.
        entrance(m, 2.347, z, 0.949, WHITE, True)
        win(m, 2.349, 26.162, 0.907, 0.297, 1, 1, WHITE, 0.133)
        sash(m, 2.347, 27.865, 0.718, 0.121, 1.014, 1)
        path = [(-1.864, 0.068), (-1.137, -0.752), (0.234, -0.752), (1.064, 0.013)]
        gable(m, -0.406, 1.159, 29.072, 3.785, 1.172, INK)
        triangle(m, -0.406, 1.237, 29.121, 3.199, 0.964, c)
        trim(m, -0.406, 1.289, 29.099, 3.648, 0.144, INK, 0.122)
        trim(m, -0.406, 1.278, 29.212, 0.094, 0.924, INK, 0.089)
        for hand in (-1, 1):
            u = -0.406
            v = u + hand * 0.845
            panel = [
                (u, -1.318, 29.221),
                (v, -1.318, 29.712),
                (v, -1.318, 29.827),
                (u, -1.318, 29.334),
            ]
            m.poly(panel if hand > 0 else panel[::-1], INK, "paint")
        strip(-5.424, -2.942, -4.096, 0.306, (86, 82, 78))
        strip(-2.942, 3.036, -4.096, 0.016, (176, 155, 127))
        # Existing barrier centres retained. Brick piers and timber gate in
        # the conversion archive as well as the former brick frontage.
        trim(m, -1.137, 3.216, 23.52, 3.048, 1.612, BRICK, 0.238, "brick")
        for x in (-2.548, 0.211):
            trim(m, x, 3.216, 23.519, 0.331, 1.774, BRICK, 0.353, "brick")
            trim(m, x, 3.216, 25.265, 0.358, 0.062, GREY, 0.392)
        fence(0.386, 2.976, -2.168)
    else:
        # The second projection has two forward sashes, angling away to a
        # single side light. The door is down the north drive.
        path = [
            (5.583, 0.049),
            (6.159, -0.718),
            (7.464, -0.718),
            (8.637, -0.456),
            (9.147, 0.434),
            (8.956, 1.107),
        ]
        trim(m, 8.982, -0.453, 23.698, 0.072, 5.547, INK, 0.113)
        frame(m, (8.962, 0.079), (8.962, 3.721))
        entrance(m, 0.978, z, 0.961, WHITE, False)
        win(m, 0.979, 26.074, 0.967, 0.411, 1, 1, WHITE, 0.127)
        sash(m, 0.144, 27.218, 0.919, 0.173, 1.582, 1)
        trim(m, 0.144, 0.197, 27.131, 1.143, 0.136, INK, 0.221)
        trim(m, 0.064, 0.192, 24.451, 0.418, 0.341, INK, 0.091)
        m.angles.pop()
        strip(3.036, 9.212, -4.096, 0.012, (182, 161, 136))
        strip(9.212, 11.081, -4.096, 3.625, (87, 80, 73))
        fence(3.143, 5.664, -2.168)
        # Sloping tile cap, broken at the two short white-edged ridges.
        for index, (u, v) in enumerate(pairwise(path)):
            tip = (7.497, 1.204, 30.374)
            m.poly([(*u, 29.193), (*v, 29.193), tip], SLATE, "tile")
            if index in (1, 2):
                peak = (*((np.array(u) + v) * 0.5 + [0.018, -0.014]), 29.883)
                m.poly([(*u, 29.192), (*v, 29.192), peak], INK, "tile")

                def edge(p, peak=peak):
                    return tuple(
                        np.array(p) * 0.781 + np.array(peak[:2]) * 0.219 + [0, -0.054]
                    )

                m.poly(
                    [
                        (*edge(u), 29.228),
                        (*edge(v), 29.228),
                        (peak[0], peak[1] - 0.069, 29.726),
                    ],
                    (141, 96, 79),
                    "brick",
                )
                for P, Q in ((u, edge(u)), (v, edge(v))):
                    m.poly(
                        [
                            (*P, 29.196),
                            (*Q, 29.228),
                            (peak[0], peak[1] - 0.071, 29.726),
                            peak,
                        ],
                        WHITE,
                        "paint",
                    )
                m.poly([(*u, 29.192), peak, tip], SLATE, "tile")
                m.poly([peak, (*v, 29.192), tip], SLATE, "tile")
    for j, (a1, b1) in enumerate(pairwise(path)):
        span = frame(m, a1, b1)
        trim(m, 0, 0.012, 23.339, span + 0.021, 5.883, c, 0.099)
        for z0 in (24.319, 26.048, 27.118, 29.036):
            trim(m, 0, 0.132, z0, span + 0.093, 0.141, INK, 0.177)
        if left or j in (1, 2, 3):
            for zz in (24.487, 27.286):
                win(m, 0, zz, span * 0.744, 1.604, 1, 2, WHITE, 0.172)
        m.angles.pop()
    m.angles.pop()


def build(m, key):
    if STUDY[key]["design"]["number"] in ("M31", "M33"):
        villa(m, key)
        return

    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    n = s["number"]
    z = s["ground"]
    split = s["split"]
    eave = s["eave"]
    ridge = s["ridge"]
    h = eave - z
    c = PAINT[s["colour"]]
    role = "brick" if s["colour"] in ("red", "orange", "buff") else "paint"
    frame(m, s["a"], s["b"])
    if s["style"] == "venue":
        hall(m, s, p)
        m.angles.pop()
        return
    if split >= t - 0.067:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)
    if n == "M4":
        hipped(m, p, bounds, z - 0.983, eave, ridge, c, role)
    elif n in ("T5", "T6", "T7", "T8", "T12A", "T14", "T15", "T16", "M31", "M33"):
        # One hip over both dwellings. Clip each facet against the individual parcel.
        left, y0, right, y1 = bounds
        if s["door"] == 1:
            right += w
        else:
            left -= w
        hipped(m, p, (left, y0, right, y1), z - 0.983, eave, ridge, c, role)
    else:
        zone(m, p, bounds, z - 0.983, eave, ridge, c, role, 1)
    tail = s["rear"]
    if split < t:
        cut = {
            "M7": 15.447,
            "M9": 14.917,
            "T1": 12.176,
            "T2": 11.117,
            "T7": 14.206,
            "T16": 16.462,
        }.get(n, t + 0.021)
        zone(
            m,
            p,
            (x - 0.027, split, r + 0.017, cut),
            z - 0.874,
            tail - 0.324,
            tail,
            c,
            role,
            1,
        )
        if cut < t:
            tail = z + 2.812 if n != "T16" else z + 3.236
            zone(
                m,
                p,
                (x - 0.027, cut, r + 0.017, t + 0.024),
                z - 0.874,
                tail - 0.191,
                tail,
                c,
                role,
                1,
            )
    if n.startswith("M"):
        manor(m, s, w, h, q)
    else:
        s = {**s, "ground": THRESHOLDS.get(n, z)}
        tranby(m, s, w, eave - s["ground"])
    if n in ("M11", "M19", "M23", "T1", "T5", "T6", "T12A", "T15"):
        stack(m, -w * 0.362 * s["door"], split * 0.482, ridge)
    forecourt(m, s)
    for a, b in pairwise(q):
        if b[0] - a[0] > -2.446 or min(a[1], b[1]) < t - 1.1:
            continue
        span = frame(m, a, b)
        high = tail if split < t else eave
        count = max(1, round(span / 2.79))
        for j in range(count):
            u = span * ((j + 0.5) / count - 0.5)
            if high - z > 2.427:
                win(m, u, z + 0.786, 1.161, 1.124)
            if high - z > 4.746:
                win(m, u, high - 1.857, 1.164, 1.218)

        m.angles.pop()
    m.angles.pop()
