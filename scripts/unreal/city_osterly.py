"""Osterly Road, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import OAK, hipped, stack
from city_swift import (
    BRICK,
    SILL,
    WHITE,
    entrance,
    locality,
)
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/osterly.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def planting(s):
    n = s["number"]
    z = s["sill"] - 0.247
    if n == "2":
        for i in range(5):
            yield -2.011 + 0.773 * i, 2.929, z, 0.621, 1.756 + 0.153 * i
    if n == "6":
        for i in range(3):
            yield -3.626, 0.543 + 0.776 * i, z, 0.581, 2.137
    if n == "8":
        yield 2.435, 1.822, z, 0.572, 1.924


def blockers():
    result = []
    for item in STUDY.values():
        s = item["design"]
        _w, cen, ax = locality(s)
        for x, d, z, r, h in planting(s):
            result.append([*(cen + ax @ np.array([x, -d])), r])
        if "wall" not in s:
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def bow(m, x, z, w, e, hung):
    low = z + 3.541 if hung else z - 0.327

    def curve(i):
        a = (i - 2) * 0.385
        return (x + np.sin(a) * w * 0.722, 0.064 - 2.627 * (np.cos(a) - np.cos(0.77)))

    points = [curve(i) for i in range(5)]
    for a, b in pairwise(points):
        length = frame(m, a, b)
        if not hung:
            trim(
                m, 0, 0.065, low, length + 0.017, z + 2.146 - low, BRICK, 0.136, "brick"
            )
        trim(
            m,
            0,
            0.082,
            z + 2.146 if not hung else low,
            length + 0.021,
            e - (z + 2.146 if not hung else low),
            WHITE,
            0.164,
        )
        for level in [e - 2.043] if hung else [z + 0.708, e - 2.043]:
            win(m, 0, level, length - 0.088, 1.659, 1, 1, WHITE, 0.192)
            panel(m, 0, 0.234, level + 1.208, length - 0.091, 0.04, WHITE)
            # Coloured leaded top panes are visible in both first floor interior views.
            if level > z + 2.693:
                u = level + 1.444
                m.poly(
                    [
                        (0, -0.243, u - 0.119),
                        (0.078, -0.243, u),
                        (0, -0.243, u + 0.113),
                        (-0.078, -0.243, u),
                    ],
                    (106, 154, 128),
                    "paint",
                )
        m.angles.pop()
    m.poly([(*a, e) for a in points], SILL, "plain")
    if hung:
        for a, b in pairwise(points):
            m.poly([(*b, low), (*a, low), (x, 0.01, low - 0.298)], WHITE, "paint")


def build(m, key):
    s = STUDY[key]["design"]
    _w, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    x, _y, r, t = p.bounds
    n = s["number"]
    z = s["sill"]
    g = s["ground"]
    d = s["door"]
    e = s["eave"]
    ridge = s["ridge"]
    frame(m, s["a"], s["b"])
    main = p.intersection(sh.box(x - 0.065, 0.763, r + 0.061, 10.084))
    hipped(
        m,
        main,
        (
            x - 0.054 - (6.003 if d == 1 else 0),
            0.743,
            r + 0.054 + (6.001 if d == -1 else 0),
            10.108,
        ),
        g - 0.916,
        e,
        ridge,
        BRICK,
        "brick",
    )
    zone(
        m,
        p,
        (x - 0.047, 10.084, r + 0.041, t + 0.053),
        g - 0.707,
        g + 2.745,
        g + 3.174,
        BRICK,
        "brick",
        0,
    )
    trim(m, 0, 0.014, g - 0.541, 3.61, 1.411, BRICK, 0.969, "brick")
    bow(m, 0, z, 3.322, e, False)
    trim(m, 0, 0.632, e - 0.064, 3.671, 0.119, SILL, 1.442)
    frame(m, (x, 0.746), (r, 0.746))
    u = 1.879 * d
    win(m, u, e - 1.729, 1.256, 1.324, 2, 1)
    trim(m, u, 0.218, e - 0.737, 1.255, 0.057, WHITE, 0.088)
    trim(m, u, 0.212, z + 2.276, 2.121, 0.212, WHITE, 0.258)
    entrance(m, u, z, 0.96, OAK if n == "2" else WHITE, False)
    for side in (-1, 1):
        win(m, u + side * 0.743, z + 0.748, 0.352, 1.316, 1, 1)
    if n == "6":
        for j in range(12):
            trim(
                m,
                u,
                0.04 + j * 0.236,
                z - 0.263,
                1.088,
                0.261,
                (133, 66, 53),
                0.242,
                "brick",
            )
    m.angles.pop()
    if d < 0:
        stack(m, 1.508, 5.488, ridge - 0.143)
    for args in planting(s):
        shrub(m, *args)
    m.angles.pop()
