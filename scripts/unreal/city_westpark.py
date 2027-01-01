"""West Park Road and Blechynden Terrace. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swift import (
    DARK,
    locality,
)
from port_canal import trim
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/westpark.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


IVORY = (202, 193, 175)
CLAY = (123, 73, 55)
GLASS = (43, 54, 65)


STONE = (133, 129, 115)
WOOD = (77, 50, 44)


NAVY = (31, 48, 71)
PLASTER = (210, 207, 196)
SMOKE = (54, 65, 77)
FROST = (87, 104, 116)
ALLOY = (154, 160, 156)


def blockers():
    return []


def slab(m, p, x, y, x2, y2, z, c=PLASTER, lo=2.1):
    zone(m, p, (x, y, x2, y2), lo, z, z, c, "paint")


def rail(m, x0, x1, d, z):
    for x in np.linspace(x0, x1, round((x1 - x0) / 1.33) + 1):
        trim(m, x, d, z, 0.087, 1.025, ALLOY, 0.091)
    for h in (0.257, 0.605, 0.983):
        rod(m, (x0, -d, z + h), (x1, -d, z + h), 0.034, NAVY)


BUFFBRICK = (147, 112, 75)
RED = (151, 76, 45)
MESH = (30, 64, 114)
BLUEGLASS = (85, 123, 158)
GCOLS = ((224, 222, 214), (149, 157, 159), (180, 181, 178), (195, 198, 196))
ECOLS = ((206, 208, 205), (99, 119, 127), (137, 154, 160), (77, 100, 109))


def deck(m, a, b, count, lo, step, screen=False):
    span = frame(m, a, b)
    bay = span / count
    for j in range(6):
        z = lo + j * step
        trim(
            m,
            0,
            0.157,
            z,
            span,
            0.853,
            BUFFBRICK if j > 2 else (101, 81, 62),
            0.448,
            "brick",
        )
        if screen and j < 3:
            for i in range(count):
                x = (i + 0.5) * bay - 0.5 * span
                trim(m, x, 0.094, z + 0.859, bay - 0.276, 1.269, MESH, 0.105)
                for k in np.linspace(x - 0.451 * bay, x + 0.451 * bay, 10):
                    trim(m, k, 0.115, z + 0.869, 0.036, 1.371, NAVY, 0.069)
    for x in np.linspace(-span * 0.5 + 0.147, span * 0.5 - 0.147, count + 1):
        trim(m, x, 0.191, lo - 2.18, 0.469, step * 6 + 2.179, BUFFBRICK, 0.605, "brick")
    trim(m, 0, 0.168, lo + step * 6 - 0.097, span, 1.095, BUFFBRICK, 0.444, "brick")
    m.angles.pop()


def parking(m, p):
    q = list(p.exterior.coords)
    # The ramps connect two different half-levels. Plate tops follow LiDAR.
    for j in range(7):
        for y0, y1, top in ((-0.412, 16.315, 19.541), (16.315, 33.229, 20.791)):
            z = top - (6 - j) * 2.526
            slab(m, p, -37.674, y0, 43.896, y1, z, STONE, z - 0.225)
    for x in np.arange(-34.66, 40, 7.592):
        for y in (3.162, 10.672, 15.371, 20.117, 30.443):
            if p.contains(sh.Point(x, y)):
                trim(m, x, -y, 2.657, 0.397, 16.727 if y < 16 else 17.898, IVORY, 0.486)
    deck(m, q[25], q[1], 10, 4.335, 2.526, True)
    deck(m, q[1], q[2], 1, 4.335, 2.526)
    deck(m, q[8], q[9], 2, 4.335, 2.526)
    deck(m, q[9], q[11], 2, 5.587, 2.526)
    deck(m, q[11], q[20], 8, 5.587, 2.526)
    deck(m, q[20], q[21], 2, 5.587, 2.526)
    # Stair towers at opposite ends and rear.
    for x, y, x2, y2, z in (
        (-43, 3.479, -37.279, 14.789, 27.836),
        (43.6, 7.59, 49, 13.516, 22.344),
        (-6.612, 32.495, 0.513, 37.637, 24.641),
    ):
        slab(m, p, x, y, x2, y2, z, BUFFBRICK)
    frame(m, q[4], q[5])
    for j in range(6):
        z = 4.375 + j * 2.558
        trim(m, 0, 0.131, z, 5.527, 0.125, (96, 77, 63), 0.175)
        trim(m, -2.137, 0.178, z + 0.069, 1.062, 2.411, MESH, 0.201)
    rail(m, -2.615, 2.601, 0.011, 22.328)
    m.angles.pop()
    frame(m, q[2], q[4])
    for j in range(6):
        win(m, -0.78, 4.837 + j * 2.632, 1.785, 1.783, 2, 1, ALLOY, 0.183, NAVY)
    rail(m, -1.846, 1.851, 0.092, 22.311)
    m.angles.pop()
    trim(m, 5.005, 1.104, 5.58, 0.121, 7.515, ALLOY, 0.152)
    trim(m, 5.005, 1.123, 12.991, 1.091, 0.119, ALLOY, 0.152)
    trim(m, 5.42, 1.189, 12.86, 0.519, 0.154, IVORY, 0.265)
    xs = np.arange(-2.89, 42.81, 1.422)
    last = None
    for x in xs:
        z = np.interp(
            x,
            [-3, 3, 7, 11, 15, 19, 26, 32, 42],
            [7.031, 6.873, 6.712, 6.031, 5.172, 4.971, 4.743, 4.587, 4.447],
        )
        trim(m, x, 1.351, z - 1.064, 0.049, 2.085, ALLOY, 0.067)
        if last is not None:
            for delta in (0.261, 0.611, 0.978):
                rod(
                    m,
                    (last[0], -1.331, last[1] + delta),
                    (x, -1.331, z + delta),
                    0.024,
                    ALLOY,
                )
        last = (x, z)


def balcony(m, x, z, w, d, reach):
    trim(m, x, d + reach, z, w, 0.166, SMOKE, 0.127 + reach)
    trim(
        m,
        x,
        d + reach - 0.032,
        z + 0.195,
        w - 0.037,
        0.89,
        (107, 132, 132),
        0.078,
        "glass",
    )
    for s in (-1, 1):
        trim(
            m,
            x + s * (w * 0.5 - 0.062),
            d + reach - 0.064,
            z + 0.175,
            0.086,
            0.918,
            (128, 143, 140),
            reach - 0.067,
            "glass",
        )
        trim(
            m,
            x + s * (w * 0.5 - 0.062),
            d + reach,
            z + 1.084,
            0.092,
            0.063,
            ALLOY,
            reach + 0.044,
        )
    for u in np.linspace(x - w * 0.5 + 0.072, x + w * 0.5 - 0.072, 4):
        trim(m, u, d + reach + 0.023, z + 0.157, 0.044, 0.973, DARK, 0.064)
    trim(m, x, d + reach + 0.034, z + 1.091, w, 0.066, ALLOY, 0.128)


def face(m, a, b, g, top, cols, levels, doors=(), projection=0):
    span = frame(m, a, b)
    h = (top - g - 3.956) / levels
    w = span / cols
    for i in range(cols):
        x = w * (i + 0.5) - span * 0.5
        for j in range(levels):
            z = g + 3.938 + h * j
            if j + 1 == levels:
                win(
                    m,
                    x,
                    z + 0.149,
                    w - 0.157,
                    h - 0.594,
                    max(round(w / 1.22), 1),
                    1,
                    ALLOY,
                    0.162,
                    FROST,
                )
            elif i in doors:
                trim(m, x, 0.087, z, w - 0.036, h - 0.028, GCOLS[0], 0.126)
                win(
                    m, x, z + 0.161, w - 0.279, h - 0.427, 2, 1, ALLOY, 0.218, BLUEGLASS
                )
                balcony(m, x, z + 0.042, w - 0.116, 0.224, projection)
            else:
                colours = GCOLS if levels == 7 and g < 4.7 else ECOLS
                c = colours[(i * 3 + j * 7 + j // 2 + i // 2) % 4]
                trim(m, x, 0.088, z, w - 0.029, h - 0.034, c, 0.172)
                trim(
                    m,
                    x,
                    0.107,
                    z + h * 0.691,
                    w - 0.038,
                    h * 0.296,
                    colours[(i * 3 + j * 2) % 4],
                    0.055,
                )
                if w > 2.551:
                    trim(
                        m,
                        x + w * 0.277,
                        0.119,
                        z,
                        w * 0.421,
                        h * 0.674,
                        colours[(j + 2 * i) % 4],
                        0.044,
                    )
                win(
                    m,
                    x - 0.111 * w,
                    z + 0.478,
                    min(w * 0.584, 1.628),
                    h * 0.406,
                    1,
                    1,
                    ALLOY,
                    0.186,
                    FROST,
                )
    trim(m, 0, 0.467, top - 0.046, span + 0.166, 0.198, ALLOY, 0.593)
    trim(m, 0, 0.356, top - 0.298, span + 0.128, 0.246, SMOKE, 0.494)
    m.angles.pop()


def atrium(m, x, d, g, z, w):
    # Segmented lift enclosure and projecting metal roof.
    t = np.linspace(-np.pi * 0.5, np.pi * 0.5, 6)
    pts = [(x + w * 0.5 * np.sin(a), -d - w * 0.43 * np.cos(a)) for a in t]
    m.box(x, -d + 0.178, g + 3.644, w, 0.573, z - g - 3.632, SMOKE, "paint")
    for a, b in pairwise(pts):
        span = frame(m, a, b)
        trim(
            m,
            0,
            0.064,
            g + 3.457,
            span + 0.044,
            z - g - 3.527,
            BLUEGLASS,
            0.161,
            "glass",
        )
        trim(m, -span * 0.5, 0.123, g + 3.357, 0.068, z - g - 3.425, DARK, 0.187)
        trim(m, 0, 0.366, z - 0.121, span + 0.346, 0.183, ALLOY, 0.678)
        for height in np.arange(g + 3.876, z - 0.391, 3.003):
            trim(m, 0, 0.123, height, span + 0.082, 0.082, NAVY, 0.165)
        m.angles.pop()
        m.poly([(*a, z), (*b, z), (x, -d, z)], STONE, "paint")
    for u in (-1, 1):
        trim(
            m,
            x + u * (w * 0.5 + 0.344),
            d + 0.073,
            g + 3.483,
            0.674,
            z - g - 4.621,
            GLASS,
            0.324,
            "glass",
        )
        for h in np.arange(g + 4.074, z - 0.976, 0.446):
            trim(m, x + u * (w * 0.5 + 0.344), d + 0.162, h, 0.673, 0.044, ALLOY, 0.182)
    trim(m, x, d + 2.629, g + 3.264, 7.651, 0.35, SMOKE, 2.758)
    trim(m, x, d + 2.769, g + 3.573, 7.746, 0.147, ALLOY, 2.941)
    for a in (-3.351, 3.351):
        trim(m, x + a, d + 2.395, g - 0.781, 0.123, 4.083, SMOKE, 0.152)
    win(m, x, g + 0.005, 5.119, 3.074, 5, 1, NAVY, d + 0.227, GLASS)
    trim(m, x + 2.856, d + 0.166, g + 1.254, 0.332, 0.645, SMOKE, 0.186)


def gardenbed(m, a, b, g):
    span = frame(m, a, b)
    trim(m, 0, 0.164, g - 0.929, span, 1.627, RED, 0.461, "brick")
    trim(m, 0, 0.189, g + 0.681, span + 0.073, 0.064, CLAY, 0.537)
    for i, x in enumerate(
        np.linspace(-span * 0.5 + 0.322, span * 0.5 - 0.322, max(1, round(span / 0.77)))
    ):
        shrub(
            m,
            x,
            -0.466,
            g + 0.443,
            0.548 + 0.047 * np.cos(i * 1.38),
            0.931 + 0.317 * np.sin(i * 2.56),
        )
    for x in np.linspace(-span * 0.5 + 0.106, span * 0.5 - 0.106, round(span / 0.197)):
        trim(m, x, 0.079, g + 0.717, 0.036, 0.578, DARK, 0.055)
    trim(m, 0, 0.093, g + 1.193, span, 0.051, DARK, 0.074)
    m.angles.pop()


def housing(m, p, g, style):
    q = list(p.exterior.coords)
    # OSM here includes the walled forecourt. Keep that boundary at ground,
    # with the residential storeys set back to the EA point-cloud returns.
    if style == "gantry":
        x, d, top, core, levels = -1.896, -4.576, 28.127, 29.946, 7
        body = p.intersection(
            sh.Polygon(
                [(-23, 4.576), (7.132, 4.576), (20.092, 9.325), (21, 29), (-24, 29)]
            )
        )
        street = [
            ((-10.728, 4.576), (-3.951, 4.576), 2, (), 0),
            ((0.161, 4.576), (7.132, 4.576), 2, (), 0),
            (q[0], (-10.776, 4.576), 4, (1,), 1.579),
            ((7.132, 4.576), (18.612, 8.781), 4, (1, 3), 1.412),
            (q[12], q[13], 2, (0,), 1.591),
            (q[17], q[18], 2, (0,), 1.613),
        ]
        gardenbed(m, q[1], (-3.871, 0.098), g)
        gardenbed(m, (2.516, -0.175), q[7], g)
        gardenbed(m, q[7], q[8], g)
        rod(m, (5.271, 1.694, g - 0.134), (5.323, 1.702, g + 3.967), 0.158, WOOD)
        for i in range(6):
            theta = i * 2.399
            dx = np.cos(theta) * 1.212
            dy = np.sin(theta) * 1.181
            rod(
                m,
                (5.323, 1.702, g + 2.031),
                (5.323 + dx, 1.702 + dy, g + 3.737 + 0.228 * i),
                0.072,
                WOOD,
            )
            shrub(m, 5.323 + dx, -1.702 - dy, g + 2.762 + 0.228 * i, 1.875, 3.717)
    elif style == "empire":
        x, d, top, core, levels = 2.208, -3.317, 33.787, 35.477, 9
        body = p.intersection(
            sh.Polygon(
                [
                    (-16, 11.744),
                    (-3.624, 3.317),
                    (4.523, 3.317),
                    (4.523, 0.021),
                    (20, 0.021),
                    (20, 27),
                    (-16, 27),
                ]
            )
        )
        street = [
            ((-9.284, 7.175), (-3.624, 3.317), 2, (0,), 1.279),
            ((-3.624, 3.317), (0.242, 3.317), 2, (), 0),
            ((4.523, -0.104), q[7], 1, (), 0),
            (q[8], q[9], 2, (), 0),
            (q[10], q[11], 1, (0,), 0.327),
            (q[12], q[13], 3, (1,), 1.548),
            (q[13], q[0], 2, (1,), 1.741),
        ]
        gardenbed(m, q[1], q[2], g)
        gardenbed(m, q[2], q[3], g)
    else:
        x, d, top, core, levels = -0.416, 0.051, 29.611, 31.454, 7
        body = p.intersection(sh.box(-15, -0.039, 16, 24))
        street = [
            (q[1], q[2], 3, (0,), 0.292),
            (q[6], q[7], 3, (2,), 0.305),
            (q[11], q[12], 3, (1,), 1.488),
            (q[13], q[14], 5, (1, 3), 1.526),
        ]
    slab(m, p, -24, -3, 24, 30, g + 0.015, STONE, 2.213)
    zone(m, body, (-24, -2, 24, 30), g - 0.09, g + 3.963, g + 3.963, RED, "brick")
    if style == "empire":
        # The top flat steps back above both banks of balcony sliders.
        slab(m, body, -24, -3, 24, 30, 30.649, ECOLS[2], g + 3.942)
        setback = body.intersection(
            sh.Polygon(
                [
                    (-11, 18.821),
                    (-1.568, 6.281),
                    (-1.568, 3.209),
                    (6.529, 3.209),
                    (6.529, 6.248),
                    (16.393, 6.248),
                    (16.393, 17.513),
                    (4.787, 17.513),
                    (-1.281, 22.258),
                ]
            )
        )
        slab(m, setback, -24, -3, 24, 30, top, SMOKE, 30.578)
        for a, b in (
            ((-6.101, 12.327), (-1.568, 6.281)),
            ((4.55, 3.184), (6.529, 3.184)),
            ((6.529, 3.221), (6.529, 6.248)),
            ((6.529, 6.248), (15.041, 6.248)),
        ):
            span = frame(m, a, b)
            win(
                m,
                0,
                30.926,
                span - 0.148,
                2.363,
                round(span / 1.343),
                1,
                ALLOY,
                0.158,
                FROST,
            )
            trim(m, 0, 0.418, 33.571, span + 0.376, 0.187, ALLOY, 0.529)
            m.angles.pop()
        span = frame(m, (4.578, 3.252), (4.578, 0.091))
        trim(m, 0, 0.148, g + 0.253, span, 25.77, SMOKE, 0.246)
        m.angles.pop()
    else:
        slab(
            m,
            body,
            -24,
            -3,
            24,
            30,
            top,
            GCOLS[0] if style == "gantry" else ECOLS[2],
            g + 3.942,
        )
    for a, b, cols, doors, reach in street:
        short = style == "empire" and (a[0] < -4.621 or a[0] > 4.31 or a[1] > 10)
        face(
            m,
            a,
            b,
            g,
            30.649 if short else top,
            cols,
            8 if short else levels,
            doors,
            reach,
        )
    atrium(m, x, d, g, core, 3.187)
    if style == "wing":
        for a, b in ((q[7], q[8]), (q[10], q[11])):
            span = frame(m, a, b)
            trim(m, 0, 0.093, g, span, top - 2.92 - g, RED, 0.195, "brick")
            win(m, 0, top - 2.723, span - 0.223, 2.301, 4, 1, SMOKE, 0.228, FROST)
            m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    if s["style"] == "parking":
        parking(m, p)
    else:
        housing(m, p, s["ground"], s["style"])
    m.angles.pop()
