"""Bloomsbury Walk, Woolston. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bridge import garden
from city_manor import shrub
from city_obelisk import BLUE, OAK, gable, hipped, sash, stack
from city_swift import (
    BRICK,
    CREAM,
    DARK,
    GREY,
    INK,
    SILL,
    WHITE,
    entrance,
    locality,
)
from old_high import arch
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/bloomsbury.json").read_bytes())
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
    if n == "7":
        for j in range(3):
            yield -4.552 + j * 0.538, 0.586, z, 0.456, 1.795 + 0.072 * j
    if n == "4":
        for j in range(3):
            yield -3.614, 0.637 + j * 0.788, z, 0.519, 1.112 + j * 0.068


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
                m, 0, 0.065, low, length + 0.017, z + 2.874 - low, BRICK, 0.136, "brick"
            )
        trim(
            m,
            0,
            0.082,
            z + 2.874 if not hung else low,
            length + 0.021,
            e - (z + 2.874 if not hung else low),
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


def villa(m, p, s):
    e = s["eave"]
    ridge = s["ridge"]
    g = s["ground"]
    z = s["sill"]
    main = p.intersection(sh.box(-4.421, -0.036, 4.527, 10.956))
    hipped(
        m, main, (-4.512, -0.063, 4.581, 10.912), g - 0.697, e, ridge, WHITE, "paint"
    )
    zone(
        m,
        p,
        (-6.124, 5.047, -4.421, 10.958),
        g - 0.682,
        g + 2.635,
        g + 2.971,
        BRICK,
        "brick",
        0,
    )
    for a, b in pairwise(sh.orient_polygons(main).exterior.coords):
        length = frame(m, a, b)
        trim(m, 0, 0.041, g - 0.581, length, 3.455 + z - g, BRICK, 0.107, "brick")
        m.angles.pop()
    bow(m, -2.441, z, 1.994, e - 0.044, True)
    bow(m, 1.835, z, 3.287, e + 0.036, False)
    trim(m, 0, 0.234, e - 0.099, 9.281, 0.147, WHITE, 0.296)
    gable(m, 1.835, 0.939, e - 0.045, 4.148, 1.976, WHITE)
    trim(m, 1.835, 0.993, e + 0.649, 0.116, 0.124, DARK, 0.133)
    trim(m, -2.447, 0.109, z, 1.81, 2.232, INK, 0.145)
    arch(m, -2.447, z + 1.612, 2.273, 0.984, 0.124, (122, 57, 45), INK, 0.136)
    for i in (-1, 1):
        win(m, -2.447 + i * 0.439, z + 1.232, 0.776, 0.819, 1, 1, DARK, 0.216)
        trim(m, -2.447 + i * 0.47, 0.219, z + 0.121, 0.803, 0.893, (43, 43, 47), 0.067)
    stack(m, 3.486, 3.891, ridge - 0.464)
    # The dormer light sits on the actual hip pitch.
    m.poly(
        [
            (u, v, e + 0.117 + (ridge - e) * (v + 0.063) / 5.487)
            for u, v in [
                (-1.708, 1.855),
                (-0.513, 1.855),
                (-0.513, 3.246),
                (-1.708, 3.246),
            ]
        ],
        INK,
        "glass",
    )


def palm(m, x, d, z):
    trim(m, x, d, z - 0.337, 0.116, 2.057, (116, 91, 63), 0.115)
    for j in range(19):
        a = j * 2.412
        u = np.cos(a)
        v = np.sin(a)
        end = (x + 0.736 * u, -d + 0.736 * v, z + 0.775 + 1.793 * (j % 5) * 0.227)
        root = (x, -d, z + 1.694)
        q = (x + 0.295 * u, -d + 0.295 * v, z + 1.785 + 0.184 * (j % 4))
        for side in (-1, 1):
            edge = (q[0] - side * v * 0.086, q[1] + side * u * 0.086, q[2])
            m.poly([root, edge, end], (88 + j % 3 * 17, 102 + j % 4 * 7, 43), "plain")


def lane(m, p, s):
    e = s["eave"]
    peak = s["ridge"]
    g = s["ground"]
    z = s["sill"]
    x, _y, r, t = p.bounds
    hipped(
        m,
        p.intersection(sh.box(x - 0.044, -0.045, 0.257, t + 0.041)),
        (x - 0.061, -0.08, 0.271, 8.735),
        g - 0.637,
        e,
        peak,
        (225, 199, 153),
        "paint",
    )
    zone(
        m,
        p,
        (0.257, -0.072, r + 0.072, t + 0.078),
        g - 0.667,
        g + 2.626,
        g + 2.956,
        (223, 207, 171),
        "paint",
        1,
    )
    trim(m, -2.546, 0.058, g - 0.601, 5.559, e - g + 0.603, BRICK, 0.088, "brick")
    trim(m, -2.546, 0.226, e - 0.079, 5.965, 0.131, DARK, 0.254)
    for u in (-3.828, -1.507):
        for h in (z + 0.596, z + 2.952):
            win(m, u, h, 0.893, 1.461, 1, 2, WHITE, 0.152)
        trim(m, u, 0.13, z + 2.158, 1.066, 0.183, (133, 75, 56), 0.142, "brick")
    stack(m, -3.895, 3.757, peak)
    entrance(m, 0.792, z, 0.884, WHITE, False)
    win(m, 2.794, z + 0.796, 1.987, 1.346)
    palm(m, -2.158, 1.134, z)
    # The garden elevation includes double doors and separate upper lights.
    frame(m, (5.108, 9.002), (-1.615, 9.002))
    win(m, 1.882, z + 0.786, 1.542, 1.099)
    win(m, -0.548, z + 0.087, 1.475, 1.944)
    m.angles.pop()
    frame(m, (-1.611, 7.618), (-5.32, 7.618))
    win(m, 0.189, z + 0.082, 2.153, 2.043)
    win(m, 0.23, z + 3.181, 0.962, 1.283)
    m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    w, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    x, y, r, t = p.bounds
    n = s["number"]
    z = s["sill"]
    e = s["eave"]
    ridge = s["ridge"]
    g = s["ground"]
    frame(m, s["a"], s["b"])
    box = (x - 0.071, y - 0.051, r + 0.041, t + 0.034)
    if n == "7":
        first = len(m.parts.get("tile", []))
        villa(m, p, s)
        for j in range(first, len(m.parts["tile"])):
            tri, _ = m.parts["tile"][j]
            m.parts["tile"][j] = (tri, (133, 60, 46))
    elif n == "6":
        lane(m, p, s)
    elif n == "5O":
        hipped(m, p, box, g - 0.723, e, ridge, BRICK, "brick")
        trim(m, 0, 0.194, e - 0.157, w + 0.259, 0.153, SILL, 0.246)
        for u in (-1.088, 1.162):
            sash(m, u, z + 3.526, 0.907)
            stack(m, 0.443 * u, 4.243 + (u + 1.088) * 1.615, ridge - 0.403)
        # The light wall cap on the eave continues round the long garden return.
        frame(m, (r, 0.028), (r, t - 0.021))
        trim(m, 0, 0.182, e - 0.156, t + 0.211, 0.152, SILL, 0.227)
        m.angles.pop()
        entrance(m, -1.102, z, 0.993, WHITE, False)
        sash(m, 1.137, z + 0.711, 1.141)
        frame(m, (r, 0.213), (r, t - 0.083))
        win(m, 1.104, z + 0.911, 0.756, 1.032, 1, 2)
        m.angles.pop()
    elif n == "4":
        hipped(m, p, box, g - 0.732, e, ridge, (232, 223, 191), "paint")
        for u in (-1.374, 0.496):
            win(m, u, z + 1.144, 0.715, 0.994, 1, 1)
        win(m, -0.296, z + 3.231, 0.719, 1.216, 1, 1)
        win(m, 2.829, z + 0.115, 0.845, 1.966, 1, 2)
        trim(m, 0, 0.204, e - 0.109, w + 0.336, 0.124, DARK, 0.242)
        frame(m, (r, 0.151), (r, 6.074))
        entrance(m, -1.197, z, 0.836, OAK, False)
        m.angles.pop()
        m.poly(
            [
                (2.821 + 0.348 * np.cos(a), -0.23, e - 0.329 + 0.353 * np.sin(a))
                for a in np.arange(16) * np.pi / 8
            ],
            GREY,
            "paint",
        )
    elif n in ("2", "3"):
        d = s["door"]
        main = p.intersection(sh.box(x - 0.034, -0.048, r + 0.047, 9.844))
        hipped(
            m,
            main,
            (
                x - 0.046 - (4.214 if d == 1 else 0),
                -0.023,
                r + 0.046 + (4.318 if d == -1 else 0),
                9.848,
            ),
            g - 0.713,
            e,
            ridge,
            CREAM,
            "paint",
        )
        zone(
            m,
            p,
            (x - 0.086, 9.844, r + 0.038, 11.917),
            g - 0.867,
            g + 4.729,
            g + 5.413,
            BRICK,
            "brick",
            0,
        )
        zone(
            m,
            p,
            (x - 0.086, 11.917, r + 0.038, t + 0.083),
            g - 0.768,
            g + 2.382,
            g + 3.146,
            BRICK,
            "brick",
            0,
        )
        for h in (z + 0.839, z + 3.346):
            sash(m, -0.628 * d, h, 1.322)
        entrance(m, 1.261 * d, z, 0.889, BLUE, False)
        stack(m, 1.616 * d, 4.721, ridge - 0.168)
    else:
        hipped(m, p, box, g - 0.679, e, ridge, (164, 111, 78), "brick")
        entrance(m, -1.393, z, 0.977, WHITE, False)
        for u in (-8.237, -4.732, 0.841) if n == "8" else (-3.122, 1.764):
            win(
                m,
                u,
                z + 0.674,
                1.771,
                1.492,
                3,
                1,
                WHITE,
                2.264 if u == -4.732 else 0.218,
            )
    if n != "6":
        for a, b in pairwise(p.exterior.coords):
            if b[0] - a[0] > -3.471 or min(a[1], b[1]) < t - 0.915:
                continue
            span = frame(m, a, b)
            for u in [-span * 0.215, span * 0.215] if span > 5.765 else [0]:
                win(m, u, z + 0.778, 1.387, 1.214)
                if n in ("7", "4", "5O"):
                    win(m, u, z + 3.341, 1.182, 1.151)
            m.angles.pop()
    garden(m, s)
    for args in planting(s):
        shrub(m, *args)
    m.angles.pop()
