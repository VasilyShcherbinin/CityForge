"""Poole Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden, projecting
from city_florence import baystack, garage
from city_manor import shrub
from city_obelisk import OAK, PAINT, gable, hipped, sash, stack
from city_swift import (
    BRICK,
    DARK,
    INK,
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
from precinct_north import frame, rod
from west_bugle import zone
from west_gate import prism
from west_high import win

STUDY = json.loads(Path("studies/city-pass/poole.json").read_bytes())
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
        if "wall" not in s:
            continue
        _w, cen, ax = locality(s)
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def loft(m, s, w):
    # Number 32B has a very low front eave, with roof lights over the bedrooms.
    z = s["ground"]
    eave = s["eave"]
    slope = (s["ridge"] - eave) / (s["split"] * 0.5)
    for side in (-1, 1):
        for x in (1.332, 2.35, 4.623, 5.716):
            for pad, h, col, role in (
                (0.471, 0.084, WHITE, "paint"),
                (0.403, 0.112, (66, 83, 94), "glass"),
            ):
                m.poly(
                    [
                        (side * x + u, y, eave + h + slope * y)
                        for u, y in (
                            (-pad, 2.1 - pad),
                            (pad, 2.1 - pad),
                            (pad, 2.1 + pad),
                            (-pad, 2.1 + pad),
                        )
                    ],
                    col,
                    role,
                )
        win(m, side * 5.71, z + 0.881, 1.432, 1.169)
        win(m, side * 2.756, z + 0.967, 0.676, 1.153, 1, 2)
        entrance(m, side * 1.343, z, 0.954, WHITE, False)
        gable(m, side * 1.343, 0.633, z + 2.396, 1.654, 0.772, WHITE)
        trim(m, side * 1.343, 0.642, z + 2.334, 1.67, 0.086, WHITE, 0.686)
        for x in (2.549, 3.038):
            trim(m, x * side, 0.125, z + 0.342, 0.413, 0.451, WHITE, 0.168)


def detached(m, w, z, h):
    # The glazed ground extension runs across the front. Keep the upper infill off centre.
    trim(m, 1.233, 0.122, z + 2.773, 6.994, h - 2.813, WHITE, 0.154)
    for u, b in [(-2.792, 2.006), (0.481, 1.493), (3.34, 2.029)]:
        win(m, u, z + h - 1.924, b, 1.417, 3 if b > 2 else 2, 2, WHITE, 0.209)
    trim(m, 0, 0.621, z - 0.315, w - 0.101, 2.761, WHITE, 0.685)
    for u in (-3.346, 3.346):
        win(m, u, z + 0.562, 3.369, 1.763, 4, 2, WHITE, 0.758)
    for u in (-0.607, 0.607):
        win(m, u, z + 0.045, 1.008, 2.247, 1, 2, WHITE, 0.762)
    trim(m, 0, 0.88, z + 2.482, w + 0.015, 0.092, SLATE, 0.904)
    for u in (-1.354, 1.354):
        trim(m, u, 0.741, z - 0.141, 0.141, 2.561, WHITE, 0.301)


def cladding(m, s, w, z, h):
    d = s["door"]
    trim(m, 0, 0.128, z + 2.511, w - 0.015, h - 2.512, WHITE, 0.161)
    for v in np.arange(2.581, h - 0.072, 0.199):
        trim(m, 0, 0.144, z + v, w - 0.024, 0.019, (181, 181, 174), 0.039)
    win(m, -1.414 * d, z + h - 1.337, 1.651, 0.962, 2, 2, WHITE, 0.216)
    win(m, 1.277 * d, z + h - 2.347, 1.548, 1.967, 2, 2, WHITE, 0.214)
    win(m, -1.306 * d, z + 0.039, 1.903, 2.133, 2, 2)
    win(m, 1.374 * d, z + 0.719, 1.282, 1.39)
    entrance(m, -0.092 * d, z, 0.856, WHITE, False)
    trim(m, w * 0.483, 0.186, z - 0.334, 0.116, h + 0.388, SLATE, 0.111)
    if s["number"] == "15":
        # Opaque pale green lower panels visible at the end.
        for u in (-1.391, 1.417):
            trim(m, u, 0.224, z + 0.036, 1.208, 0.729, (156, 176, 173), 0.092)


SOUTH_ROW = ("6", "8", "10", "12", "14", "16")
REAR_ROW = ("17,17A", "19,19A", "25", "27")
COURTYARD = SOUTH_ROW + ("18", "20")
ROSE = (180, 103, 68)
SAND = (211, 199, 172)


def aerial(m, x, d, z):
    rod(m, (x, -0.056, z - 0.234), (x, -d, z), 0.025, DARK)
    for a, b in pairwise(np.linspace(0, 2 * np.pi, 14)):
        m.poly(
            [
                (x, -d, z),
                (x + 0.216 * np.cos(a), -d - 0.021, z + 0.189 * np.sin(a)),
                (x + 0.216 * np.cos(b), -d - 0.021, z + 0.189 * np.sin(b)),
            ],
            (81, 80, 81),
            "paint",
        )


def red_tips(m, x, d, z):
    # The right side of the shrub at 10 has a large irregular patch of red
    # new growth, with green leaves visible between the outer shoots.
    for j in range(9):
        foot = x + 0.491 * np.cos(j * 1.43)
        depth = d + 0.353 * np.sin(j * 1.43)
        top = z + 1.436 + 0.451 * np.sin(2.131 * j)
        r = 0.335 + 0.095 * np.sin(j)
        prev = None
        for p, t in enumerate((0.091, 0.529, 0.787, 0.973)):
            radius = r * (0.53 if p in (0, 3) else 1)
            center = foot + 0.035 * p
            ring = [
                (
                    center + radius * np.cos(a),
                    -depth + radius * np.sin(a),
                    z + t * (top - z) + 0.041 * np.sin(a * 3 + j),
                )
                for a in np.arange(6) * np.pi / 3
            ]
            if prev:
                for i in range(6):
                    hue = (
                        (116 + (j % 4) * 14, 52 + (i % 3) * 11, 41 + j % 3 * 7)
                        if (i + j + p) % 4
                        else (77, 85, 45)
                    )
                    m.poly([prev[i - 1], prev[i], ring[i]], hue, "plain")
                    m.poly([prev[i - 1], ring[i], ring[i - 1]], hue, "plain")
            prev = ring
        m.poly(ring, ROSE, "plain")


def planting(m, s):
    n = s["number"]
    z = s["ground"]
    if n == "16":
        shrub(m, -1.899, 1.691, z - 0.522, 0.479, 1.778)
        return
    x, b, d = s["wall"]
    if n == "6":
        # Tall clipped boundary visible at the left edge of 4.
        trim(m, x, d, z - 1.146, b, 1.325, SAND, 0.34)
        for j in range(6):
            shrub(
                m,
                x + (j - 2.5) * 0.37,
                d - 0.253,
                z + 0.036,
                0.438,
                1.692 + 0.074 * np.sin(j),
            )
    elif n == "8":
        trim(m, x, d, z - 1.147, b, 1.313, BRICK, 0.264, "brick")
        for a in (z + 0.246, z + 0.564):
            trim(m, x, d + 0.054, a, b, 0.059, OAK, 0.055)
        for y in np.arange(x - b * 0.5, x + b * 0.5, 0.159):
            trim(m, y, d + 0.017, z + 0.141, 0.092, 0.558, OAK, 0.112)
    elif n in ("10", "12"):
        trim(m, x, d + 0.05, z - 1.186, b + 0.01, 1.391, WHITE, 0.284)
        trim(m, x, d, z - 0.746, b, 0.912, (94, 83, 71), 1.468)
        for u in (x - 0.473 * b, x + 0.473 * b):
            trim(m, u, d - 0.049, z - 0.943, 0.178, 1.151, WHITE, 2.293)
        if n == "10":
            for i in range(4):
                shrub(
                    m,
                    x - 0.674 + 0.434 * i,
                    d - 0.682,
                    z + 0.089,
                    0.672,
                    2.098 + i * 0.174,
                )
            red_tips(m, x + 0.363, d - 0.316, z + 0.348)
            red_tips(m, x + 0.484, d - 0.494, z + 1.256)
        else:
            for i in (-1, 1):
                u = x + i * 0.54
                shrub(m, u, d - 0.576, z + 0.146, 0.63, 1.957 + i * 0.227)
                shrub(m, u + 0.051, d - 0.644, z + 0.212, 0.443, 2.173 + i * 0.156)
    elif n == "14":
        trim(m, x, d, z - 1.129, b, 0.977, BRICK, 0.173, "brick")
        trim(m, x, d - 0.102, z - 1.071, b, 0.937, (83, 107, 54), 2.581, "plain")
    elif n == "20":
        trim(m, x, d, z - 0.606, b, 0.712, (146, 133, 115), 0.252)
        for i in range(13):
            trim(m, x + 0.176 * (i - 6), d - 0.026, z + 0.058, 0.045, 0.856, OAK, 0.061)
        for t in (0.27, 0.551, 0.859):
            trim(m, x, d + 0.043, z + t, b, 0.046, OAK, 0.058)
        for j in range(4):
            shrub(
                m,
                x + (j - 1.5) * 0.48,
                d - 0.439,
                z - 0.169,
                0.646,
                1.992 + 0.27 * np.sin(j),
            )
    else:
        garden(m, s)


def lower_box(m, x, z, w, c, frame_colour=WHITE):
    trim(m, x, 0.412, z - 0.822, w, 3.245, c, 0.482, "brick" if c == BRICK else "paint")
    win(m, x, z + 0.692, w - 0.159, 1.609, 3, 2, frame_colour, 0.565)
    trim(m, x, 0.605, z + 0.617, w + 0.039, 0.091, WHITE, 0.251)
    trim(m, x, 0.564, z + 2.361, w + 0.035, 0.116, WHITE, 0.214)


def lights(m, x, z, w, cols, colour=WHITE):
    win(m, x, z, w, 1.387, cols, 1, colour, 0.16)
    trim(m, x, 0.181, z + 1.038, w, 0.048, colour, 0.063)
    trim(m, x, 0.22, z - 0.089, w + 0.136, 0.088, WHITE, 0.24)


def row_front(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    x = -s["door"] * 0.714
    u = s["door"] * (w * 0.5 - 0.716)
    colour = (72, 47, 38) if n == "12" else WHITE
    entrance(m, u, z, 0.904, colour, False)
    if n == "20":
        for dx in (-0.186, 0.186):
            win(m, u + dx, z + 0.851, 0.332, 1.096, 1, 1, WHITE, 0.211)
    # Deep landing and three steps down to the sloping pavement.
    for j in range(3 if n in SOUTH_ROW else 1):
        trim(
            m,
            u,
            0.613 + 0.289 * j,
            z - 0.958,
            1.156,
            0.785 - 0.184 * j,
            BRICK if n == "10" and not j else (143, 138, 122),
            0.329,
        )
    if n == "6":
        lower_box(m, x, z, 2.637, WHITE)
        lights(m, x, z + h - 1.868, 1.824, 3)
        rooflet(m, x, z + 2.526, 2.833, 0.715, 0.105, SLATE)
        stack(m, w * 0.422, 3.548, s["ridge"])
    elif n == "8":
        # The shrub at 10 obscures most of this door. Use a shallow
        # white frontage by comparison with the adjacent end at 6.
        lower_box(m, x, z, 2.695, WHITE)
        for u1 in (u - 0.466, u + 0.466):
            trim(m, u1, 0.611, z - 0.732, 0.107, 3.196, WHITE, 0.697)
        win(m, u, z + 0.091, 0.791, 2.168, 1, 2, WHITE, 0.637)
        rooflet(m, 0, z + 2.534, w, 0.861, 0.194, SLATE)
        aerial(m, -w * 0.374, 0.212, z + h - 0.071)
        for t in (-0.454, 0.454):
            lights(m, x + t, z + h - 1.922, 0.699, 1)
    elif n in ("12", "14", "16"):
        red = n == "16"
        lower_box(
            m, x, z, 2.514, BRICK if red else WHITE, (90, 63, 55) if red else WHITE
        )
        rooflet(m, 0, z + 2.489, w, 0.788, 0.258, SLATE)
        trim(m, 0, 0.854, z + 2.462, w, 0.08, DARK, 0.121)
        if n == "12":
            win(m, x - 0.319, z + h - 1.816, 1.329, 1.317, 1, 1, WHITE, 0.168)
            win(m, x + 0.647, z + h - 1.816, 0.529, 1.317, 1, 1, WHITE, 0.168)
            trim(m, x - 0.032, 0.233, z + h - 1.923, 2.083, 0.086, WHITE, 0.254)
            trim(m, w * 0.476, 0.811, z - 0.152, 0.079, 2.635, DARK, 0.113)
            trim(m, 0.951, 0.256, z + 1.487, 0.305, 0.162, OAK, 0.211)
            for sign in (-1, 1):
                rod(
                    m,
                    (0.954 + sign * 0.137, -0.16, z + 1.64),
                    (0.95, -0.116, z + 2.112),
                    0.015,
                    DARK,
                )
        elif n == "14":
            lights(m, x, z + h - 1.938, 1.723, 3, (64, 52, 49))
        else:
            lights(m, x, z + h - 1.987, 0.824, 1)
            trim(m, x, 0.132, z + h - 0.575, 1.087, 0.116, WHITE, 0.236)
    else:
        if n == "20":
            trim(m, 0, 0.067, z - 0.571, w - 0.035, 1.031, WHITE, 0.138)
            trim(m, u + 0.817, 0.259, z + 0.739, 0.388, 0.391, WHITE, 0.277)
            trim(m, u + 0.817, 0.279, z + 1.024, 0.286, 0.056, INK, 0.048)
            win(m, u, z + 2.091, 0.828, 0.237, 1, 1, WHITE, 0.182)
            trim(m, u, 0.232, z + 2.363, 1.105, 0.151, WHITE, 0.214)
        elif n == "10":
            trim(m, u, 0.174, z + 2.14, 1.202, 0.169, BRICK, 0.239, "brick")
            win(m, u, z + 2.024, 0.86, 0.207, 1, 1, WHITE, 0.197)
        else:
            x = -0.918
        face = BRICK if n == "10" else WHITE
        trim(
            m,
            x,
            0.626,
            z - 0.89,
            1.489,
            1.519,
            face,
            0.694,
            "brick" if face == BRICK else "paint",
        )
        projecting(m, x, z, 2.404, 2.463, 0.677, WHITE, apron=face)
        if n == "10":
            win(m, x, z + h - 1.876, 1.28, 1.476, 2, 1, WHITE, 0.156)
            trim(m, u + 0.752, 0.201, z - 0.338, 0.077, h + 0.263, WHITE, 0.125)
        else:
            lights(m, x, z + h - 1.921, 0.832, 1)
            if n == "18":
                trim(m, x, 0.189, z + h - 0.486, 1.038, 0.166, BRICK, 0.223, "brick")
    planting(m, s)


def row_back(m, s, p, bounds, c, role):
    # End-on returns have a separate pitch perpendicular to the main row.
    # At 6 to 16 paired rear gables have one ridge across the property line.
    x, _y, r, t = bounds
    n = s["number"]
    z = s["ground"]
    rear = p.intersection(sh.box(x, t, r, 15))
    x0, y0, x1, y1 = rear.bounds
    edge = 10.684 if n in SOUTH_ROW else 10.757
    if n in SOUTH_ROW:
        high = 32.936
        low = 30.916
        a, b = (x0, x1 + (x1 - x0)) if s["door"] == 1 else (x0 - (x1 - x0), x1)
    elif n == "20":
        a, b = x0 - (x1 - x0), x1
        low, high = 28.206, 29.865
    else:
        a, b = x0, x1
        low, high = 28.757, 30.086
    # Pale upper returns at 8, 12 and 14, with visible brick at 10 and 16.
    if n in ("12", "14"):
        c, role = SAND, "paint"
    zone(m, rear, (a, y0 - 0.01, b, edge), z - 0.924, low, high, c, role)
    zone(
        m,
        rear,
        (x0 - 0.025, edge, x1 + 0.021, y1 + 0.042),
        z - 0.929,
        s["rear"],
        s["rear"],
        c,
        role,
    )
    center = (x0 + x1) * 0.5
    m.angles.append((np.pi, center, edge))
    if n == "14":
        win(m, 0, 29.532, 1.031, 1.018, 1, 2, WHITE, 0.16)
    else:
        lights(m, 0, low - 1.695, 0.998, 1)
    m.angles.pop()
    if n in SOUTH_ROW:
        # Smaller upper casement beneath the main eave beside the return.
        xgap = (x + x0) / 2 if s["door"] == 1 else (r + x1) / 2
        m.angles.append((np.pi, xgap, t))
        lights(m, 0, 29.422, 0.801, 1)
        m.angles.pop()
        if n == "8":
            trim(
                m,
                x0 + 0.295,
                -edge + 0.191,
                29.925,
                0.162,
                0.238,
                (140, 139, 134),
                0.218,
            )
    m.angles.append((np.pi, center, y1 - 0.067))
    trim(m, 0, 0.207, s["rear"] - 0.156, x1 - x0, 0.147, WHITE, 0.317)
    win(m, 0, s["rear"] - 1.556, 1.376, 1.023, 1, 2, WHITE, 0.17)
    m.angles.pop()


def rear_view(m, s, w, p, bounds, z, c, role):
    n = s["number"]
    x, y, r, t = bounds
    if n in ("17,17A", "19,19A"):
        left = n == "19,19A"
        start, finish = (x - w, r) if left else (x, r + w)
        hipped(m, p, (start, y, finish, t), z - 0.977, s["eave"], s["ridge"], c, role)
        trim(m, 0, 0.209, 27.029, w, 0.131, WHITE, 0.23)
        trim(m, 0, 0.086, 24.696, 5.565, 2.313, (218, 209, 193), 0.119)
        # Preserve the twin entrance positions where an east-facing photograph
        # is unavailable. The photographed west side has unequal window groups.
        for sign in (-1, 1):
            entrance(m, sign * 0.697, z, 0.896, WHITE, False)
            win(m, sign * 2.326, z + 0.812, 1.701, 1.388, 2, 1)
            win(m, sign * 1.633, 25.047, 1.918, 1.579, 3, 1, WHITE, 0.226)
        rooflet(m, 0, z + 2.373, 3.003, 0.688, 0.404, SLATE)
        a, b = list(p.exterior.coords)[2:4]
        frame(m, a, b)
        for side in (-1, 1):
            base = side * 1.681
            if (side == -1) == left:
                for dx in (-0.807, 0.807):
                    win(m, base + dx, 25.654, 1.141, 1.204, 2, 1, WHITE, 0.168)
                rod(m, (base, -0.217, z - 0.051), (base, -0.217, 27.162), 0.056, INK)
                rooflet(m, base, z + 2.122, 2.788, 0.503, 0.266, SLATE)
                for i in (1, -1):
                    win(
                        m, base + i * 0.673, z + 0.767, 1.114, 1.237, 2, 1, WHITE, 0.179
                    )
            else:
                win(m, base, 25.629, 1.731, 1.215, 2, 1, WHITE, 0.179)
                win(m, base, z + 0.756, 1.789, 1.263, 2, 1, WHITE, 0.174)
                trim(m, base, 0.241, z + 2.081, 2.119, 0.126, WHITE, 0.265)
        trim(m, 0, 0.19, 27.024, w, 0.133, WHITE, 0.21)
        if left:
            aerial(m, -0.592, 0.328, 24.806)
            aerial(m, 2.605, 0.324, 24.866)
            rod(m, (-1.681, -0.218, 26.657), (-1.681, -0.218, 27.938), 0.058, INK)
        m.angles.pop()
        if left:
            for width, height, color, finish in [
                (0.851, 0.078, WHITE, "paint"),
                (0.689, 0.109, (87, 112, 123), "glass"),
            ]:
                m.poly(
                    [
                        (
                            u,
                            v,
                            s["ridge"]
                            - (v - t * 0.5) * (s["ridge"] - s["eave"]) / (t * 0.5)
                            + height,
                        )
                        for u, v in [
                            (0.092 - width * 0.5, 6.244),
                            (0.092 + width * 0.5, 6.244),
                            (0.092 + width * 0.5, 6.244 + width * 1.162),
                            (0.092 - width * 0.5, 6.244 + width * 1.162),
                        ]
                    ],
                    color,
                    finish,
                )
        return
    # Houses 25 and 27 have a common ridge and an exposed gable. The
    # step at garage height is preserved inside the digitised outline.
    x0 = -2.045 if n == "25" else x
    zone(m, p, (x0, y, r, t), z - 0.969, s["eave"], s["ridge"], c, role, 1)
    if n == "25":
        zone(m, p, (x, y, x0, t), z - 0.969, 25.087, 25.568, BRICK, role, 1)
        frame(m, (-2.048, 7.198), (-2.048, 2.877))
        win(m, 0, 26.418, 1.138, 0.862, 2, 1, WHITE, 0.104)
        m.angles.pop()
    zone(m, p, (x, t, r, p.bounds[3] + 0.027), z - 0.926, s["rear"], s["rear"], c, role)
    m.angles.append((np.pi, 0, t))
    if n == "25":
        aerial(m, 2.19, 0.309, 27.254)
    for delta in (-1.386, 1.396):
        win(m, delta, 26.314, 0.818, 1.305, 1, 1, WHITE, 0.145)
    trim(m, 0, 0.241, 27.902, w, 0.126, WHITE, 0.245)
    m.angles.pop()
    m.angles.append((np.pi, 0, p.bounds[3] - 0.075))
    trim(m, 0, 0.229, s["rear"] - 0.258, w, 0.291, WHITE, 0.353)
    for delta in (-1.356, 1.283):
        win(m, delta, z + 0.411, 1.792, 1.598, 2, 1, WHITE, 0.244)
    m.angles.pop()


def west_gable(m, s, p, z):
    # Preserve the original street elevation and survey pose. The returning
    # west wing has a common north-south hip with the adjoining house.
    from shapely.affinity import rotate

    north = s["number"] == "23"
    wing = p.intersection(sh.box(-5, 8.148, 5, 15))
    x0, _, x1, y1 = wing.bounds
    c = (213, 199, 182) if north else (235, 232, 223)
    width = x1 - x0
    start, end = (x0 - width, x1) if north else (x0, x1 + width)
    # Extend only the roof valley back into the main roof. Clip the body
    # below the return to the exact outer edges so the side path stays open.
    back = p.intersection(sh.box(x0, 5.631, x1, y1 + 0.02))
    m.angles.append((-np.pi / 2, 0, 0))
    hipped(
        m,
        rotate(back, 90, origin=(0, 0)),
        (-y1 - 0.018, start, 1.057, end),
        z - 1.162,
        28.134,
        30.124,
        c,
        "paint",
    )
    m.angles.pop()
    x = (x0 + x1) * 0.5
    m.angles.append((np.pi, x, y1 - 0.049))
    trim(m, 0, 0.152, z - 1.168, width, 1.422, (139, 65, 47), 0.253)
    trim(m, 0, 0.245, 28.034, width, 0.128, WHITE, 0.297)
    lights(m, 0, 26.096, 0.985, 1)
    trim(m, 0, 0.253, 25.952, 1.127, 0.124, OAK, 0.241)
    win(m, 0, z + 0.78, 1.691, 1.306, 2 if north else 3, 1, WHITE, 0.198)
    trim(m, 0, 0.217, z + 2.127, 1.825, 0.103, WHITE, 0.229)
    m.angles.pop()
    flank = 1.917 if north else -1.798
    m.angles.append((np.pi, flank, 8.126))
    trim(m, 0, 0.138, z - 1.029, 1.431, 7.063, c, 0.211)
    for base in (z + 0.749, 25.995):
        win(m, 0, base, 0.844, 1.329, 1, 2, WHITE, 0.251)
        trim(m, 0, 0.283, base - 0.115, 0.974, 0.105, BRICK, 0.152)
    m.angles.pop()
    rod(
        m,
        (x1 - 0.131, y1 + 0.104, z - 0.385),
        (x1 - 0.131, y1 + 0.104, 28.013),
        0.042,
        (104, 106, 99),
    )


def homes(m, s, w, h, q):
    n = s["number"]
    style = s["style"]
    d = s["door"]
    z = s["ground"]
    if style == "cladding":
        cladding(m, s, w, z, h)
        return
    if style == "loft":
        loft(m, s, w)
        return
    if style == "sunroom":
        detached(m, w, z, h)
        return
    if style == "court":
        pairs = 1 if n == "34-40" else 3
        for j in range(pairs):
            x = w * ((j + 0.5) / pairs - 0.5)
            for side in (-1, 1):
                entrance(m, x + side * 0.714, z, 0.876, WHITE, False)
                for v in (0.706, h - 1.734):
                    win(m, x + side * w / pairs * 0.303, z + v, 1.822, 1.216, 2)
                win(m, x + side * 0.867, z + h - 1.722, 0.719, 1.186, 1, 2)
            rooflet(m, x, z + 2.342, 3.424, 0.631, 0.41, SLATE)
        return
    x = -d * w * 0.154
    u = d * (w * 0.5 - 0.792)
    if style == "modern":
        u = d * w * 0.171
        entrance(m, u, z, 0.911, WHITE, False)
        for j in (0.837, h - 1.776):
            win(m, -d * w * 0.216, z + j, 1.874, 1.203, 3)
        win(m, u, z + h - 1.821, 1.101, 1.319)
        if n in ("25", "28"):
            for a, b in pairwise(q):
                if a[1] > 1.1 and b[0] - a[0] > 1.82:
                    span = frame(m, a, b)
                    garage(m, 0, z, span - 0.268)
                    m.angles.pop()
        return
    tone = {"4": (107, 51, 32), "12": (67, 42, 31), "21": OAK, "23": DARK}.get(n, WHITE)
    entrance(m, u, z, 0.876, tone, False)
    if style == "canted":
        projecting(m, x, z, 2.521, 2.428, 0.682, WHITE, apron=WHITE)
        win(m, x, z + h - 1.952, 1.064, 1.392, 1)
        trim(m, u, 0.197, z + 2.184, 1.219, 0.15, SILL, 0.256)
        return
    if style == "gable":
        baystack(m, x, z, 2.796, h, PAINT[s["colour"]], n)
        gable(m, x, 0.764, z + h - 0.104, 3.569, 1.203, WHITE)
        triangle(m, x, 0.803, z + h - 0.059, 2.825, 0.907, SILL)
        sash(m, u, z + h - 2.015, 0.673, 0.149, 1.399, 1)
        trim(m, u, 0.238, z + 2.313, 1.279, 0.136, SILL, 0.263)
        return
    if style == "lean":
        trim(
            m,
            x,
            0.361,
            z - 0.216,
            2.431,
            2.613,
            PAINT[s["colour"]],
            0.393,
            "brick" if s["colour"] == "red" else "paint",
        )
        win(m, x, z + 0.77, 2.221, 1.411, 2 if n == "22" else 3, 2, WHITE, 0.521)
        rooflet(m, 0, z + 2.419, w, 0.715, 0.285, SLATE)
        win(m, x, z + h - 1.851, 1.777, 1.283, 3 if n == "14" else 2)
        if n == "22":
            m.poly(
                [
                    (u + 0.201 * np.cos(t), -0.15, z + 1.539 + 0.329 * np.sin(t))
                    for t in np.linspace(0, 2 * np.pi, 17)[:-1]
                ],
                SLATE,
                "glass",
            )
        return
    if style == "tiled" or style == "paired":
        if n == "2":
            trim(m, x, 0.446, z - 0.311, 2.761, 2.719, WHITE, 0.524)
            win(m, x, z + 0.623, 2.486, 1.651, 3, 2, WHITE, 0.605)
        else:
            projecting(
                m, x, z, 2.534, 2.362, 0.681, WHITE, apron=BRICK if n == "4" else WHITE
            )
        rooflet(m, 0, z + 2.398, w, 0.91, 0.377, BRICK if n == "2" else SLATE)
        for delta in (-0.532, 0.532):
            sash(m, x + delta, z + h - 2.023, 0.725, 0.13, 1.457, 1)
        return


def shared_end(m, s, p):
    # One gable shared across the surveyed party line. At 2 the
    # pitched section stops short of the pale external store.
    first = s["number"] == "2"
    x, _y, r, t = p.bounds
    ridge = -2.579 if first else 2.662
    half = 3.407
    edge = 13.387 if first else 13.401
    body = p.intersection(
        sh.box(
            x - 0.041 if first else -0.734, 4.112, 0.863 if first else r + 0.059, edge
        )
    )
    zone(
        m,
        body,
        (ridge - half, 4.111, ridge + half, edge),
        24.827,
        31.314,
        33.617,
        BRICK,
        "brick",
    )
    if first:
        # Low service return behind a closed passage door. The original
        # ground mask remains valid at the threshold.
        zone(
            m,
            p,
            (0.827, 8.037, r + 0.03, edge),
            24.73,
            28.055,
            28.184,
            SILL,
            "paint",
            1,
        )
        zone(
            m,
            p,
            (x - 0.03, edge, r + 0.03, t + 0.031),
            24.73,
            28.116,
            28.319,
            (161, 153, 137),
            "paint",
            1,
        )
        m.angles.append((np.pi, -0.043, t))
        win(m, 0.057, 26.69, 1.387, 1.251, 2, 1, WHITE, 0.146)
        trim(m, 0, 0.183, 28.032, 2.679, 0.149, WHITE, 0.246)
        entrance(m, -1.846, 25.826, 0.836, (186, 202, 197), False)
        m.angles.pop()
    m.angles.append((np.pi, ridge, edge))
    u = -1.671 if first else 1.652
    win(m, u, 29.195, 0.822, 1.658, 1, 2, WHITE, 0.182)
    trim(m, u, 0.218, 29.038, 1.022, 0.138, SLATE, 0.219)
    trim(m, u, 0.168, 30.938, 1.08, 0.172, (182, 96, 65), 0.183, "brick")
    if not first:
        win(m, u, 26.868, 1.382, 1.254, 2, 1, WHITE, 0.173)
        aerial(m, 2.591, 0.35, 29.688)
    rod(
        m,
        ((-0.123 if first else 0.123), -0.109, 33.592),
        ((-3.337 if first else 3.337), -0.109, 31.356),
        0.053,
        SLATE,
    )
    m.angles.pop()


def cut_plane(p, n, k):
    # Intersect this facade-local shape with n dot xy <= k.
    unit = n / np.linalg.norm(n)
    u = unit * k / np.linalg.norm(n)
    v = 100 * np.array([-unit[1], unit[0]])
    return p.intersection(
        sh.Polygon([u - v, u + v, u + v - unit * 100, u - v - unit * 100])
    )


def corner_roof(m, p):
    # Three planes on the main volume. The northern party wall has a
    # straight rake, never a second hip. Equations fitted to 2024 returns.
    planes = np.array(
        [[0, 0.634, 32.502], [0, -0.616, 40.798], [-0.977, -0.351, 39.189]]
    )
    upper = cut_plane(p, np.array([1.0, 0.36]), 6.423)
    prism(m, p, 24.72, 29.519, BRICK, "brick", roof=(138, 131, 117))
    for i, plane in enumerate(planes):
        part = upper
        for j, other in enumerate(planes):
            if j != i:
                delta = plane - other
                part = cut_plane(part, delta[:2], -delta[2])

        def lift(v, f=plane):
            return (*v, float(f[:2] @ v + f[2]))

        part = sh.orient_polygons(part)
        for a, b in pairwise(part.exterior.coords):
            if upper.boundary.distance(sh.Point(np.add(a, b) * 0.5)) > 0.01:
                continue
            west = max(a[1], b[1]) < 0.1
            m.poly(
                [(*a, 29.428), (*b, 29.428), lift(b), lift(a)],
                (147, 131, 116) if west else BRICK,
                "paint" if west else "brick",
            )
            rod(m, lift(a), lift(b), 0.072, SLATE)
        for face in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            m.poly(
                [lift(q) for q in list(sh.orient_polygons(face).exterior.coords)[:3]],
                SLATE,
                "tile",
            )
    # Small triangular dormer towards the rear with a ridge parallel to
    # the party wall and a semicircular upper light.
    zone(m, p, (-5.854, 8.263, 0.441, 13.341), 29.451, 32.918, 35.384, BRICK, "brick")
    m.angles.append((np.pi, -2.704, 13.199))
    trim(m, 0, 0.139, 32.757, 3.817, 0.121, SILL, 0.164)
    trim(m, 0, 0.145, 32.879, 3.771, 0.066, SLATE, 0.103)
    win(m, 0, 33.071, 0.813, 0.784, 1, 1, (159, 158, 149), 0.173)
    arch(m, 0, 33.838, 0.783, 0.412, 0.197, (198, 186, 165), (68, 82, 93), 0.147)
    trim(m, 0, 0.212, 33.849, 0.055, 0.387, (162, 174, 165), 0.058)
    trim(m, 0, 0.206, 33.779, 0.867, 0.071, SILL, 0.061)
    win(m, -0.267, 30.026, 1.729, 1.311, 2, 1, WHITE, 0.167)
    win(m, 0.389, 26.835, 1.524, 1.416, 1, 2, WHITE, 0.204)
    trim(m, 0, 0.229, 33.002, 1.074, 0.102, SILL, 0.201)
    rod(m, (-1.356, -0.221, 26.124), (-1.356, -0.221, 32.792), 0.049, INK)
    rod(m, (-1.356, -0.233, 29.768), (-0.839, -0.229, 29.419), 0.042, INK)
    for side, length in ((1, 1.896), (-1, 3.054)):
        rod(
            m,
            (0, -0.094, 35.397),
            (side * length, -0.094, 35.397 - length * 0.784),
            0.047,
            SLATE,
        )
    m.angles.pop()
    stack(m, -0.612, 3.371, 35.512)


def corner_wall(m, s, p, q):
    z = s["ground"]
    c = (148, 133, 116)
    trim(m, 0, 0.047, z - 0.911, 9.221, 4.614, c, 0.114)
    # The shallow bay has masonry between the broad centre window and
    # narrower sash returns, visible on the edge of the photo at number 2.
    x = -2.559
    corners = [
        (x - 1.619, 0.026),
        (x - 1.062, -0.68),
        (x + 1.052, -0.68),
        (x + 1.664, 0.026),
    ]
    prism(m, sh.Polygon(corners), z - 0.914, 29.219, c, "paint", roof=SLATE)
    for j, (a, b) in enumerate(pairwise(corners)):
        width = frame(m, a, b)
        win(
            m,
            0,
            26.791,
            1.622 if j == 1 else 0.529,
            2.129,
            2 if j == 1 else 1,
            2,
            WHITE,
            0.118,
        )
        trim(m, 0, 0.174, 26.665, width - 0.159, 0.103, SILL, 0.193)
        trim(m, 0, 0.124, 29.022, width + 0.048, 0.193, WHITE, 0.157)
        trim(m, 0, 0.152, 29.183, width + 0.065, 0.094, SLATE, 0.184)
        m.angles.pop()
    top = (x, 0.1, 29.894)
    for a, b in pairwise(corners):
        m.poly([(*a, 29.231), (*b, 29.231), top], SLATE, "tile")
    win(m, x, 30.008, 2.595, 1.514, 2, 1, WHITE, 0.158)
    entrance(m, 0.164, z, 0.949, INK, False)
    for a in (z + 0.93, 30.021):
        win(m, 2.707, a, 1.61, 1.557, 2, 2, WHITE, 0.179)
    # Retain the mapped corner and oblique return. Windows along this side
    # are estimates. The canopy step comes from the 29.5 m run above it.
    for j in (1, 2):
        a, b = q[j], q[j + 1]
        width = frame(m, a, b)
        count = 1 if j == 1 else 3
        for i in range(count):
            u = width * ((i + 0.5) / count - 0.5)
            win(m, u, z + 0.949, 1.312, 1.674, 2, 2, WHITE, 0.181)
            if j == 2:
                win(m, u, 29.994, 1.372, 1.443, 2, 2, WHITE, -0.478)
        trim(m, 0, 0.079, 29.361, width, 0.151, SILL, 0.169)
        m.angles.pop()
    garden(m, s)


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
    if n in COURTYARD:
        zone(m, p, bounds, z - 0.971, eave, ridge, c, role, 1)
        row_front(m, s, w, h)
        row_back(m, s, p, bounds, c, role)
        trim(m, 0, 0.219, eave - 0.126, w, 0.139, SLATE, 0.248)
        if n in ("8", "12", "16"):
            stack(m, w * 0.423, 3.754, ridge)
        if n == "20":
            stack(m, -w * 0.421, 3.745, ridge)
        m.angles.pop()
        return
    if n in REAR_ROW:
        rear_view(m, s, w, p, bounds, z, c, role)
        if n in ("25", "27"):
            homes(m, s, w, h, q)
        m.angles.pop()
        return
    if n == "28":
        cut = 3.537
        zone(
            m,
            p,
            (cut, y - 0.006, r + 0.017, split),
            z - 0.798,
            z + 2.882,
            z + 3.106,
            c,
            role,
            1,
        )
        bounds = (x - 0.027, y - 0.006, cut, split)
    if n in ("21", "23"):
        zone(
            m,
            p,
            (x - 0.027, y - 0.014, r + 0.017, 8.148),
            z - 0.917,
            eave,
            ridge,
            c,
            role,
            1,
        )
        west_gable(m, s, p, z)
    elif n == "C2989":
        corner_roof(m, p)
        corner_wall(m, s, p, q)
        m.angles.pop()
        return
    else:
        zone(m, p, bounds, z - 0.917, eave, ridge, c, role, 1)
    if n in ("2", "4"):
        shared_end(m, s, p)
    elif split < t and n not in ("21", "23"):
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
    glass_start = len(m.parts.get("glass", ()))
    homes(m, s, w, h, q)
    if n in ("24", "26"):
        from citypass_precision import check_canted_glass

        panes = [xyz for xyz, _ in m.parts.get("glass", ())[glass_start:]]
        check_canted_glass(panes, key, mid, ax, z)
    if style not in ("sunroom", "loft", "cladding"):
        trim(m, 0, 0.207, z + h - 0.116, w + 0.014, 0.131, SLATE, 0.224)
        trim(m, -w * 0.469, 0.146, z - 0.287, 0.078, h + 0.224, SLATE, 0.121)
    if n in ("4", "24", "21", "23"):
        u = w * 0.357 if s["door"] >= 0 else -w * 0.357
        stack(m, u, split * 0.482, ridge)
    garden(m, s)
    if n in ("2", "4", "21", "23"):
        if n == "23":
            aerial(m, -0.493, 0.407, z + 2.973)
        m.angles.pop()
        return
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
