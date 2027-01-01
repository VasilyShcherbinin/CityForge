"""Wharncliffe Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import BLUE, OAK, PAINT, stack
from city_swift import (
    DARK,
    SILL,
    SLATE,
    WHITE,
    entrance,
    locality,
)
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/wharncliffe.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


PALETTE = {
    **PAINT,
    "peach": (218, 191, 166),
    "mint": (186, 208, 196),
    "blue": (122, 181, 208),
    "buff": (210, 197, 166),
    "lilac": (186, 179, 184),
    "yellow": (223, 209, 142),
    "cloud": (188, 195, 198),
    "pearl": (213, 210, 201),
}
CORE = (128, 157, 181)


def plants(s):
    z = s["ground"]
    if s["number"] == "6":
        yield -0.752, 0.937, z - 0.274, 0.447, 1.816
    if s["number"] == "12":
        yield 0.27, 1.436, z - 0.261, 0.409, 0.83
    if s["number"] == "18":
        yield 0.908, 1.363, z - 0.331, 0.429, 0.631


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _w, cen, ax = locality(s)
        if s["number"] == "20":
            for u in np.arange(-4.582, -3.331, 0.282):
                result.append([*(cen + ax @ np.array([u, 0.46])), 0.191])
        for x, d, z in s.get("trees", []):
            result.append([*(cen + ax @ np.array([x, -d])), 0.234])
        for x, d, z, r, h in plants(s):
            result.append([*(cen + ax @ np.array([x, -d])), r])
    return result


def apartment(m, p, q, s, c):
    z = s["ground"]
    e = s["eave"]
    top = s["ridge"]
    x, y, r, t = p.bounds
    w = r - x
    # The stair towers rise above the roof and each have their own glazed entrance.
    zone(
        m, p, (x - 0.031, y - 0.032, r + 0.027, t + 0.021), z - 2.073, e, e, c, "paint"
    )
    step = (e - z - 0.346) / 5
    for side in (-1, 1):
        u = side * w * 0.251
        trim(m, u, 0.751, z - 1.857, 5.197, top - z + 1.859, CORE, 2.353)
        trim(m, u, 0.996, top - 0.067, 5.691, 0.212, DARK, 2.85)
        trim(m, u, 0.846, top - 0.327, 5.378, 0.251, SILL, 2.64)
        trim(m, u, 1.535, z - 1.764, 3.684, 4.649, BLUE, 1.684)
        trim(m, u, 1.729, z + 2.688, 4.215, 0.237, DARK, 2.216)
        for j in range(
            max(1, round((z + 0.183 - s["entry_ground"][int(side > 0)]) / 0.176))
        ):
            trim(
                m,
                u,
                1.99 + j * 0.28,
                z - 1.932,
                3.574,
                2.02 - j * 0.176,
                (134, 133, 124),
                0.429,
            )
        win(m, u, z + 0.086, 3.264, 2.329, 4, 2, BLUE, 1.638)
        for floor in range(1, 5):
            win(m, u, z + 0.29 + floor * step, 3.627, 1.968, 4, 2, WHITE, 0.932)
        for j in (4.509, 8.306):
            a = side * (abs(u) + j)
            for floor in range(5):
                win(
                    m,
                    a,
                    z + 0.996 + step * floor,
                    1.754 if j < 6 else 1.48,
                    1.309,
                    2,
                    1,
                )
    for u, d, base in s.get("trees", []):
        trim(m, u, d + 0.113, base - 0.361, 0.263, 3.187, OAK, 0.22)
        shrub(m, u, d, base + 1.773, 1.431, 3.368)
        shrub(m, u + 0.619, d, base + 2.428, 0.946, 1.968)
        shrub(m, u - 0.817, d, base + 2.992, 0.995, 1.654)
    for j in range(6):
        for floor in range(5):
            win(
                m,
                (j - 2.5) * 3.541,
                z + 0.936 + floor * step,
                1.895 if j % 3 else 1.376,
                1.413,
                2,
                1,
            )
    for a, b in pairwise(q):
        span = frame(m, a, b)
        trim(m, 0, 0.173, e - 0.277, span + 0.112, 0.26, SLATE, 0.248)
        if min(a[1], b[1]) > t - 1 and span > 12.1:
            # Rear wings have an open balcony on each side of a central casement.
            for floor in range(5):
                level = z + 0.13 + floor * step
                win(m, 0, level + 0.863, 1.59, 1.326, 2, 1)
                for sign in (-1, 1):
                    v = sign * (span * 0.5 - 2.142)
                    win(m, v, level + 0.094, 3.172, 2.291, 3, 2)
                    trim(m, v, 1.349, level - 0.113, 3.915, 0.173, SILL, 1.404)
                    trim(m, v, 1.339, level + 0.049, 3.913, 0.866, WHITE, 0.133)
                    for side in (-1, 1):
                        trim(
                            m,
                            v + side * 1.917,
                            1.277,
                            level + 0.058,
                            0.107,
                            0.864,
                            WHITE,
                            1.287,
                        )
                        trim(
                            m,
                            v + side * 1.918,
                            1.213,
                            level + 0.92,
                            0.095,
                            step - 0.922,
                            WHITE,
                            0.093,
                        )
        elif a[1] > 7 and b[1] > 7 and span > 4.145:
            count = max(1, round(span / 3.728))
            for i in range(count):
                for floor in range(5):
                    win(
                        m,
                        span * ((i + 0.5) / count - 0.5),
                        z + 1.017 + floor * step,
                        1.338,
                        1.306,
                        2,
                        1,
                    )
        m.angles.pop()


def face(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    d = s["door"]
    passage = s["style"] == "through"
    u = d * (w * 0.5 - 1.047)
    x = -d * (0.885 if passage else 1.39)
    porch = n in ("18", "20")
    trim(
        m,
        d * 0.349 if passage else 0,
        0.098,
        z - 0.366,
        w - 0.734 if passage else w,
        0.564,
        DARK,
        0.121,
    )
    if porch:
        a = d * (w * 0.5 - 1.129)
        trim(m, a, 1.047, z - 0.348, 2.241, 2.683, WHITE, 1.111)
        win(m, a, z + 0.713, 2.075, 1.502, 2, 1, WHITE, 1.193)
        trim(m, a, 1.254, z + 2.293, 2.247, 0.145, DARK, 1.302)
    else:
        colour = DARK if n in ("1", "10") else WHITE
        level = max(z + 0.091, s["apron"][3][0] + 0.118 if "apron" in s else z + 0.117)
        entrance(m, u, level, 0.981, colour, False)
        trim(m, u, 0.486, level - 0.416, 1.145, 0.423, (117, 114, 106), 0.506)
        win(m, u - 0.751 * d, z + 0.196, 0.391, 1.832, 1, 1, WHITE, 0.156)
        trim(
            m,
            d * (w * 0.5 - 1.214),
            0.856,
            z + 2.236,
            2.422,
            0.138,
            (137, 128, 114),
            0.914,
        )
    win(m, x, z + 0.917, 2.036, 1.277, 3 if n in ("4", "6") else 2, 1)
    panel(m, x, 0.146, z + 1.844, 2.017, 0.059, WHITE)
    trim(m, 0, 0.18, z + h - 0.157, w + 0.021, 0.179, SILL, 0.217)
    trim(
        m,
        -d * (w * 0.5 - 0.148),
        0.133,
        z + (0.01 if not passage else 2.414),
        0.091,
        h - (0.017 if not passage else 2.477),
        DARK,
        0.161,
    )
    for a in (u, x):
        win(m, a, z + h - 1.752, 1.097, 1.244, 2, 1)
    if passage:
        win(m, -d * (w * 0.5 - 0.63), z + h - 1.752, 0.794, 1.24, 1, 1)
    if n in ("4", "6"):
        trim(m, -d * (w * 0.5 - 0.359), -0.083, z - 0.166, 0.724, 2.126, OAK, 0.087)
        for j in range(4):
            trim(
                m,
                -d * (w * 0.5 - 0.359) + 0.15 * (j - 1.5),
                -0.05,
                z - 0.138,
                0.016,
                2.066,
                DARK,
                0.043,
            )
    if n in ("20", "10", "4"):
        a = 0 if n != "10" else 1.143
        pts = [
            (a + 0.244 * np.cos(t), -0.266, z + 2.847 + 0.208 * np.sin(t))
            for t in np.arange(12) * np.pi / 6
        ]
        m.poly(pts, SLATE, "paint")
        trim(m, a, 0.266, z + 2.494, 0.048, 0.369, DARK, 0.294)
    if n == "20":
        trim(m, -3.975, -0.412, z - 0.326, 1.321, 2.355, OAK, 0.137)
        for j in range(8):
            trim(
                m,
                -4.591 + 0.174 * j,
                -0.37,
                z - 0.119,
                0.122,
                2.072,
                (177, 128, 78),
                0.067,
            )
    if "apron" in s:
        # A small grid tracks the slope of the approach, leaving the carriageway clear.
        def ground(i, j):
            return (-2.985 + 0.995 * i, -0.24 - 0.814 * j, s["apron"][i][j] + 0.067)

        for i in range(6):
            colour = (
                (99, 121, 63)
                if (n == "8" and i < 4 or n == "12" and i == 3)
                else (162, 137, 107)
                if n in ("10", "20")
                else (138, 139, 138)
            )
            for j in range(5):
                a, b, c, d0 = (
                    ground(i, j),
                    ground(i, j + 1),
                    ground(i + 1, j + 1),
                    ground(i + 1, j),
                )
                m.poly([a, b, c], colour, "plain")
                m.poly([a, c, d0], colour, "plain")
                for p, q, edge in [
                    (a, b, i == 0),
                    (b, c, j == 4),
                    (c, d0, i == 5),
                    (d0, a, j == 0),
                ]:
                    if edge:
                        m.poly(
                            [p, q, (*q[:2], q[2] - 0.275), (*p[:2], p[2] - 0.275)],
                            colour,
                            "plain",
                        )
    for plant in plants(s):
        shrub(m, *plant)


def build(m, key):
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
    c = PALETTE[s["colour"]]
    role = "brick" if s["colour"] in ("red", "orange", "buff") else "paint"
    frame(m, s["a"], s["b"])
    if s["style"] == "block":
        apartment(m, p, q, s, c)
        m.angles.pop()
        return
    if split >= t - 0.02:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)

    if s["style"] == "through":
        # Keep the shared undercroft open through the entire block.
        cut = x + 0.698 if s["door"] == 1 else r - 0.698
        inner = (
            (cut, y - 0.006, r + 0.017, split)
            if s["door"] == 1
            else (x - 0.027, y - 0.006, cut, split)
        )
        above = (
            (x - 0.027, y - 0.006, cut, split)
            if s["door"] == 1
            else (cut, y - 0.006, r + 0.017, split)
        )
        zone(m, p, inner, z - 0.983, eave, ridge, c, role, 1)
        zone(m, p, above, z + 2.47, eave, ridge, c, role, 1)
        m.box(
            (above[0] + above[2]) / 2,
            split / 2,
            z + 2.385,
            above[2] - above[0],
            split,
            0.14,
            c,
            "paint",
        )
    else:
        zone(m, p, bounds, z - 0.983, eave, ridge, c, role, 1)
    if split < t:
        zone(
            m,
            p,
            (x - 0.027, split, r + 0.017, t + 0.023),
            z - 0.874,
            s["rear"] - 0.135,
            s["rear"],
            c,
            role,
            1,
        )
    face(m, s, w, h)
    if n in ("4", "8", "10", "12", "18", "20", "24", "28"):
        stack(m, s["door"] * 1.282, split * 0.496, ridge)
    for a, b in pairwise(q):
        if b[0] - a[0] > -3.41 or min(a[1], b[1]) < split - 0.147:
            continue
        span = frame(m, a, b)
        for a0 in (-span * 0.224, span * 0.224):
            win(m, a0, eave - 1.752, 1.335, 1.112, 2, 1)
        win(m, 0.342, z + 0.937, 1.591, 1.158)
        m.angles.pop()
    for a, b in pairwise(q):
        if b[0] - a[0] > -2.446 or min(a[1], b[1]) < t - 1.1:
            continue
        if split < t:
            frame(m, a, b)
            win(m, 0, z + 0.823, 1.143, 1.131)
            m.angles.pop()
    m.angles.pop()
