"""Thornycroft Avenue, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden
from city_manor import shrub
from city_obelisk import OAK, PAINT, stack
from city_swift import (
    BRICK,
    DARK,
    GREY,
    INK,
    SILL,
    WHITE,
    entrance,
    locality,
)
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/thornycroft.json").read_bytes())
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
    z = s["ground"] - 0.172
    n = s["number"]
    if n == "3":
        yield -1.017, 1.579, z, 0.468, 1.334
        for i in range(4):
            yield -1.116 + 0.667 * i, 1.944, z, 0.372, 0.691
    if n == "4":
        yield 1.288, 1.078, z, 0.563, 1.076
    if n == "2":
        yield -1.684, 1.347, z + 4.291, 1.161, 3.114
    if n == "1,1a":
        yield 3.11, 2.04, z, 0.394, 0.681


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _w, cen, ax = locality(s)
        for x, d, z, r, h in plants(s):
            result.append(
                [*(cen + ax @ np.array([x, -d])), 0.176 if s["number"] == "2" else r]
            )
        if "wall" not in s:
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def screen(m, z, x, d, b):
    # Each precast block is a diamond of four diagonal webs and open corners.
    h = 0.441
    cols = max(1, round(b / h))
    for j in range(3):
        trim(m, x, d, z + 0.185 + j * h, b, 0.038, WHITE, 0.126)
    for j in range(cols + 1):
        u = x + b * (j / cols - 0.5)
        trim(m, u, d, z + 0.192, 0.043, h * 2, WHITE, 0.132)
        if j == cols:
            break
        for i in range(2):
            mid = u + b / cols * 0.5
            top = z + 0.205 + i * h
            for sign in (-1, 1):
                for side in (-1, 1):
                    m.poly(
                        [
                            (mid, -d + 0.017, top + 0.207),
                            (mid + sign * 0.064, -d + 0.017, top + 0.219),
                            (mid + sign * 0.222, -d + 0.017, top + 0.219 + side * 0.21),
                            (mid + sign * 0.169, -d + 0.017, top + 0.219 + side * 0.21),
                        ],
                        SILL,
                        "paint",
                    )


def frontage(m, s, w):
    n = s["number"]
    z = s["ground"]
    kind = s["boundary"]
    d = s["door"]
    e = s["eave"]
    dark = kind == "black"
    accent = INK if dark or n == "4" else WHITE
    trim(m, 0, 0.139, e - 0.104, w, 0.142, INK if dark else SILL, 0.167)
    trim(
        m,
        -d * (w * 0.5 - 0.072),
        0.168,
        z - 0.207,
        0.091,
        e - z + 0.222,
        DARK if n in ("5", "10", "11") else GREY,
        0.176,
    )
    if dark:
        trim(m, 0, 0.086, z - 0.283, w, 0.527, INK, 0.146)
    for a in (0.849, e - z - 1.939):
        win(m, 0, z + a, 1.187, 1.476, 1, 1, WHITE, 0.159)
        panel(m, 0, 0.162, z + a + 1.047, 1.149, 0.063, WHITE)
        trim(m, 0, 0.283, z + a - 0.132, 1.411, 0.095, accent, 0.291)
        trim(m, 0, 0.179, z + a + 1.552, 1.495, 0.142, accent, 0.191)
    if n in ("3", "4"):
        trim(m, d * 1.472, 0.266, z + 2.353, 0.216, 0.176, (67, 85, 76), 0.232)
    if n == "2":
        trim(m, -1.684, 1.466, z - 0.362, 0.225, 4.838, OAK, 0.263)
    if n == "11":
        for i in (-1, 1):
            trim(m, i * 0.509, 0.388, z + 0.819, 0.287, 0.233, (114, 70, 45), 0.327)


def boundary(m, s):
    if "wall" not in s:
        return
    x, b, d = s["wall"]
    z = s["ground"]
    kind = s["boundary"]
    if kind == "rail":
        garden(m, s)
        return
    if kind == "car":
        for j in range(42):
            trim(
                m,
                x + b * ((j + 0.5) / 42 - 0.5),
                d,
                z - 0.417,
                0.175,
                1.196,
                OAK,
                0.103,
            )
        for r in (-0.476, -0.044, 0.476):
            trim(m, x + r * b, d + 0.036, z - 0.379, 0.157, 1.242, (97, 88, 68), 0.172)
        return
    c = BRICK if kind == "brick" else WHITE
    h = 0.198 if kind == "screen" else 0.792 if kind == "black" else 0.915
    trim(
        m,
        x,
        d,
        z - 0.461,
        b,
        h + 0.461,
        c,
        0.193,
        "brick" if kind == "brick" else "paint",
    )
    if kind == "screen":
        screen(m, z, x, d, b)
    else:
        trim(
            m,
            x,
            d + 0.042,
            z + h,
            b + 0.018,
            0.065,
            INK if kind == "black" else SILL,
            0.251,
        )
        if kind == "black":
            trim(m, x - b * 0.472, d + 0.024, z - 0.095, 0.266, 1.061, WHITE, 0.246)
            trim(m, x - b * 0.472, d + 0.049, z + 0.956, 0.322, 0.073, INK, 0.296)


def carport(m, p, s):
    z = s["ground"]
    e = s["eave"]
    r = s["ridge"]
    x, y, b, t = p.bounds
    # Eight low LiDAR cells define the canopy, which is open below the roof slab.
    zone(
        m,
        p,
        (-3.965, y - 0.021, b + 0.023, t + 0.037),
        z - 0.648,
        e,
        r,
        BRICK,
        "brick",
        1,
    )
    zone(
        m,
        p,
        (x - 0.022, y - 0.021, -3.965, t + 0.037),
        z + 2.318,
        z + 2.56,
        z + 2.613,
        SILL,
        "paint",
        1,
    )
    m.box(-9.155, 1.453, z - 0.571, 0.532, 0.552, 2.989, BRICK, "brick")
    m.box(-9.145, 5.798, z - 0.571, 0.532, 0.552, 2.998, BRICK, "brick")
    trim(m, -6.693, -1.004, z + 2.181, 5.651, 0.391, WHITE, 0.229)
    for x in (-1.684, 1.884):
        for a in (0.867, e - z - 1.913):
            win(m, x, z + a, 1.867, 1.32, 2, 1)
    trim(m, 0, 0.181, e - 0.116, 8.115, 0.178, SILL, 0.262)
    trim(m, -3.892, 0.131, z - 0.133, 0.096, e - z + 0.176, SILL, 0.147)

    m.poly(
        [
            (-9.42, 1.139, z + 2.31),
            (-9.41, 6.027, z + 2.31),
            (-3.965, 6.027, z + 2.31),
            (-3.965, 1.139, z + 2.31),
        ],
        SILL,
        "plain",
    )
    for x0, x1, y0, y1, col, field in s["garden"]:

        def point(i, j, x0=x0, x1=x1, y0=y0, y1=y1, field=field):
            return (x0 + (x1 - x0) * i / 7, -y0 - (y1 - y0) * j / 10, field[i][j])

        for i in range(7):
            for j in range(10):
                colour = (
                    (149 + 3 * ((i + j) % 3), 87, 61)
                    if col == "brick"
                    else (84, 113 + (2 * i + j) % 7, 49)
                )
                a, b, c, d = (
                    point(i, j),
                    point(i, j + 1),
                    point(i + 1, j + 1),
                    point(i + 1, j),
                )
                m.poly([a, b, c], colour, "plain")
                m.poly([a, c, d], colour, "plain")
                for u, v, edge in [
                    (a, b, i == 0),
                    (b, c, j == 9),
                    (c, d, i == 6),
                    (d, a, j == 0),
                ]:
                    if edge:
                        m.poly(
                            [u, v, (*v[:2], v[2] - 0.253), (*u[:2], u[2] - 0.253)],
                            colour,
                            "plain",
                        )

    # Entry in side wall below the carport.
    frame(m, (-3.966, 5.813), (-3.966, 1.321))
    entrance(m, 1.312, z + 0.067, 0.939, WHITE, False)
    entrance(m, -1.441, z + 0.081, 0.927, WHITE, False)
    win(m, 0, e - 1.798, 0.887, 1.142, 2, 1)
    m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    x, y, r, t = p.bounds
    n = s["number"]
    e = s["eave"]
    ridge = s["ridge"]
    z = s["ground"]
    split = s["split"]
    c = {
        **PAINT,
        "pale": (209, 204, 188),
        "cream": (219, 208, 181),
        "blue": (177, 194, 214),
    }[s["colour"]]
    frame(m, s["a"], s["b"])
    if n == "1,1a":
        carport(m, p, s)
    else:
        zone(
            m,
            p,
            (x - 0.024, y - 0.028, r + 0.023, split),
            z - 0.728,
            e,
            ridge,
            c,
            "paint",
            1,
        )
        if n in ("10", "11"):
            end = 11.018 if n == "10" else 11.583
            zone(
                m,
                p,
                (x - 0.024, split, r + 0.023, end),
                z - 0.611,
                z + 4.63,
                e + 0.656,
                c,
                "paint",
                0,
            )
            zone(
                m,
                p,
                (x - 0.024, end, r + 0.023, t + 0.021),
                z - 0.424,
                z + 0.154,
                z + 0.154,
                (145, 139, 130),
                "paint",
                1,
            )
        else:
            zone(
                m,
                p,
                (x - 0.024, split, r + 0.023, t + 0.027),
                z - 0.665,
                s["rear"] - 0.524,
                s["rear"],
                c,
                "paint",
                1,
            )
        frontage(m, s, w)
        # Keep the principal opening on the side, away from the narrow street elevation.
        for a, b in pairwise(q):
            if (
                a[0] * s["door"] < 1.87
                or b[0] * s["door"] < 1.87
                or abs(a[1] - b[1]) < 6
            ):
                continue
            frame(m, a, b)
            offset = (4.016 - (a[1] + b[1]) * 0.5) * s["door"]
            entrance(m, offset, z + 0.094, 0.921, INK if n == "10" else WHITE, False)
            win(m, offset + s["door"] * 1.852, e - 1.855, 0.681, 1.151, 1, 2)
            m.angles.pop()
            break
        if n in ("3", "5", "7", "9", "11"):
            stack(m, -1.733, 4.178, ridge)
    for a, b in pairwise(q):
        if b[0] - a[0] > -2.449 or min(a[1], b[1]) < t - 1.111 or n in ("10", "11"):
            continue
        frame(m, a, b)
        win(m, 0, z + 0.842, 1.473, 1.153)
        if n == "1,1a":
            win(m, 0, e - 1.845, 1.519, 1.232)
        m.angles.pop()
    boundary(m, s)
    for plant in plants(s):
        shrub(m, *plant)
    m.angles.pop()
