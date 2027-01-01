"""Bridge Road, Woolston and Peartree. Photo dates and visibility vary by parcel.
Axes follow each measured building edge through the bend north of the parade.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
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
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/bridge.json").read_bytes())
KEYS = REPLACE = set(STUDY)
TEAL = (34, 135, 138)
LIGHT = (222, 208, 163)
GLASS = (87, 104, 118)
PEACH = (199, 116, 97)
PARADE = {
    "vacant",
    "workshop",
    "potato",
    "gshop",
    "rshop",
    "salon",
    "kiosk",
    "tattoo",
    "laundry",
    "mansard",
    "shop",
    "corner",
    "flat",
    "coop",
}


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
        _, cen, ax = locality(s)
        if s["number"] == "64":
            for dep in np.linspace(0.256, 3.389, 15):
                result.append([*(cen + ax @ np.array([2.51, -dep])), 0.174])
            continue
        if s["number"] == "62":
            continue
        x, span, d = s["wall"]
        for u in np.linspace(x - span / 2, x + span / 2, int(span / 0.326) + 2):
            result.append([*(cen + ax @ np.array([u, -d])), 0.212])
    return result


def garden(m, s):
    if "wall" not in s:
        return
    x, b, d = s["wall"]
    z = s["ground"]
    kind = s["boundary"]
    n = s["number"]
    h = 0.623 if kind == "wall" else 0.214
    trim(m, x, d, z - 1.153, b, 1.153 + h, BRICK, 0.227, "brick")
    trim(m, x, d + 0.053, z + h, b + 0.097, 0.072, SILL, 0.295)
    for u in (x - b * 0.49, x + b * 0.49):
        trim(m, u, d + 0.067, z - 0.916, 0.242, 1.158 + h, BRICK, 0.32, "brick")
        trim(m, u, d + 0.091, z + h + 0.218, 0.291, 0.089, SILL, 0.36)
    if kind in ("rail", "picket", "board"):
        col = INK if kind == "rail" else WHITE if n == "33" else OAK
        for t in (z + 0.418, z + 0.894):
            trim(m, x, d + 0.026, t, b, 0.064, col, 0.055)
        for u in np.linspace(x - b * 0.47, x + b * 0.47, int(b / 0.146) + 1):
            trim(
                m,
                u,
                d + 0.091,
                z + 0.257,
                0.024 if kind == "rail" else 0.133 if kind == "board" else 0.074,
                1.076 if kind == "board" else 0.766,
                col,
                0.059,
            )
    elif kind == "hedge":
        for j in range(9):
            trim(
                m,
                x + (j - 4) * b / 9,
                d - 0.079,
                z + 0.258,
                b * 0.119,
                0.72 + 0.065 * (j % 3),
                LEAF,
                0.418,
                "plain",
            )
    if n == "67":
        u = x + b * 0.389
        trim(m, u, d + 0.106, z - 0.272, 0.078, 3.469, GREY, 0.076)
        trim(m, u, d + 0.172, z + 2.775, 0.711, 0.378, BLUE, 0.103)
        trim(m, u, d + 0.19, z + 2.935, 0.382, 0.059, WHITE, 0.084)
        m.poly(
            [
                (u + 0.114, -d - 0.218, z + 2.863),
                (u + 0.254, -d - 0.218, z + 2.964),
                (u + 0.114, -d - 0.218, z + 3.065),
            ],
            WHITE,
            "plain",
        )


def projecting(
    m, x, z, w, h, base=0.68, colour=WHITE, *, bow=False, apron=BRICK, solid=False
):
    # Separate angled frames preserve the white edges at the canted corners.
    a = w * 0.5
    if bow:
        points = [(x + a * t, -0.687 * (1 - t * t)) for t in np.linspace(-1, 1, 6)]
    else:
        points = [
            (x - a, 0.014),
            (x - a * 0.602, -0.623),
            (x + a * 0.602, -0.623),
            (x + a, 0.014),
        ]
    for j, (left, right) in enumerate(pairwise(points)):
        span = frame(m, left, right)
        trim(
            m,
            0,
            0.032,
            z - 0.176,
            span + 0.027,
            h + 0.219,
            apron,
            0.055,
            "brick" if apron == BRICK else "paint",
        )
        if not solid:
            win(
                m,
                0,
                z + base,
                max(0.232, span - 0.143),
                h - base - 0.243,
                2 if j == 1 and not bow else 1,
                2,
                colour,
                0.16,
            )
        else:
            panel(m, 0, 0.101, z + base, span - 0.113, h - base - 0.193, OAK)
            for u in np.linspace(-span * 0.35, span * 0.35, 3):
                trim(m, u, 0.142, z + base, 0.031, h - base - 0.193, GREY, 0.075)
        trim(m, 0, 0.182, z + h - 0.145, span + 0.033, 0.172, colour, 0.221)
        m.angles.pop()
        m.poly(
            [
                (*left, z + h + 0.054),
                (*right, z + h + 0.054),
                (x, 0.035, z + h + 0.474),
            ],
            SLATE,
            "tile",
        )
    m.poly([(*pt, z - 0.176) for pt in reversed(points)], DARK, "plain")


def shopfront(m, w, z, dx, c, *, bays=3, plinth=0.48, facade=WHITE):
    trim(m, 0, 0.069, z - 0.186, w - 0.038, 3.291, facade, 0.148)
    trim(m, 0, 0.148, z + 2.648, w - 0.015, 0.591, c, 0.201)
    trim(m, 0, 0.209, z + 3.244, w, 0.072, SLATE, 0.233)
    trim(m, dx, 0.192, z - 0.04, 0.965, 2.644, facade, 0.145)
    win(m, dx, z + 0.349, 0.718, 2.109, 1, 2, facade, 0.293)
    for a, b in ((-w / 2 + 0.157, dx - 0.652), (dx + 0.652, w / 2 - 0.157)):
        if b - a < 0.526:
            continue
        u = (a + b) / 2
        win(m, u, z + plinth, b - a, 2.469 - plinth, bays, 1, facade, 0.206)
        panel(m, u, 0.211, z + 2.057, b - a, 0.047, facade)
    trim(m, dx + 0.326, 0.339, z + 0.873, 0.045, 0.339, GREY, 0.086)


def beeston(m, s, q):
    z = s["ground"]
    h = s["eave"] - z
    # East-facing funeral directors. OSM already includes the narrower
    # lower right bay. Keep the cream portico between the two projections.
    for t in (-0.061, h * 0.49):
        projecting(
            m,
            1.692,
            z + t,
            2.662,
            h * 0.498,
            0.694 if t < 0 else 0.314,
            LIGHT,
            apron=BRICK,
        )
    for a, b in pairwise(q):
        if b[0] <= 6.96 or max(a[1], b[1]) > 1.139:
            continue
        span = frame(m, a, b)
        if span > 0.658:
            sash(m, 0, z + 0.716, span - 0.309, 0.132, 1.697, 1)
            trim(m, 0, 0.214, z + 2.584, span + 0.017, 0.169, LIGHT, 0.271)
        m.angles.pop()
    trim(m, 7.701, -0.056, z + 2.669, 3.18, h - 2.681, BRICK, 0.949, "brick")
    win(m, 7.701, z + h - 2.267, 2.467, 1.759, 3, 2, LIGHT, 0.122)
    trim(m, 4.811, 0.023, z - 0.36, 4.832, h + 0.324, BRICK, 1.046, "brick")
    entrance(m, 4.957, z, 1.393, BLUE, True)
    trim(m, 4.957, 0.346, z + 2.481, 3.733, 0.447, WHITE, 0.447)
    sign(m, "BEESTONS", 4.957, 0.359, z + 2.705, 3.24, 0.313, BLUE)
    for x in (3.339, 6.566):
        trim(m, x, 0.248, z - 0.158, 0.221, 2.692, LIGHT, 0.276)
        trim(m, x, 0.304, z + 2.309, 0.432, 0.16, LIGHT, 0.357)
    sash(m, 4.153, z + h - 2.146, 0.737, 0.155, 1.531, 1)
    trim(m, 5.373, 0.117, z + h - 1.466, 0.709, 0.459, LIGHT, 0.153)
    for side in (0.212, 9.442):
        for j in range(13):
            trim(
                m,
                side,
                0.107,
                z + j * 0.404,
                0.331 if j % 2 else 0.437,
                0.327,
                LIGHT,
                0.212,
            )
    trim(m, 4.759, 0.113, z + h - 0.125, 4.348, 0.144, LIGHT, 0.133)
    # Three-metre single-storey side annex precedes the taller pavilion.
    trim(m, -1.717, 0.117, z + 2.817, 3.477, 0.35, LIGHT, 0.137)
    entrance(m, -0.718, z, 0.932, INK, False)
    win(m, -2.276, z + 0.87, 1.227, 1.409, 2, 2, LIGHT)


def parade(m, s, w, h, q):
    style = s["style"]
    z = s["ground"]
    dx = s["door"] * (w / 2 - 0.76)
    if style == "kiosk":
        trim(m, 0, 0.089, z - 0.141, w - 0.04, 2.684, SLATE, 0.182)
        for i in range(19):
            panel(m, 0, 0.111, z + 0.092 + i * 0.125, w - 0.192, 0.045, GREY)
        trim(m, 0, 0.167, z + 2.521, w, 0.387, WHITE, 0.217)
        return
    if style == "coop":
        # The 49-51 address is a single stepped parcel in the map.
        trim(m, 0, 0.171, z - 0.257, w, 3.549, SLATE, 0.207)
        for j in range(7):
            x = (j - 3) * 2.739
            win(
                m, x, z + (0.436 if j != 3 else 0.115), 2.463, 2.349, 2, 1, SLATE, 0.294
            )
            trim(m, x, 0.247, z + 3.307, 2.736, 1.071, (45, 75, 84), 0.301)
        trim(m, -4.495, 0.411, z + 3.19, 2.081, 1.382, (13, 154, 188), 0.301)
        sign(m, "Co-op", -4.495, 0.446, z + 3.901, 1.882, 0.463, WHITE)
        for x in (-9.857, -4.139, 4.125, 9.822):
            trim(m, x, 0.341, z - 0.221, 0.296, 3.512, BRICK, 0.442, "brick")
        return
    if style == "corner":
        shopfront(m, w, z, 0, SLATE, bays=4)
        for j in range(3):
            sash(m, (j - 1) * w * 0.295, z + h - 2.248, w * 0.19)
        for a, b in pairwise(q):
            if a[1] > 0.23 and b[1] > 0.23:
                continue
            if (
                abs(a[0] - b[0]) < 0.485
                or np.linalg.norm(a - b) > 7
                or np.linalg.norm(a - b) < 0.91
            ):
                continue
            if min(a[1], b[1]) < 0.1 and max(a[1], b[1]) < 0.1:
                continue
            span = frame(m, a, b)
            win(m, 0, z + 0.444, span - 0.31, 1.942, 2)
            sash(m, 0, z + h - 2.217, span - 0.443)
            trim(m, 0, 0.142, z + 2.65, span, 0.563, SLATE, 0.179)
            m.angles.pop()
        return
    if style == "flat":
        a, b = max(pairwise(q), key=lambda seg: np.linalg.norm(seg[1] - seg[0]))
        span = frame(m, a, b)
        for j in range(4):
            u = span * (0.245 - j * 0.207)
            win(m, u, z + h - 2.038, 1.293 if j == 1 else 1.98, 1.327, 2)
            if j == 1:
                entrance(m, u, z, 0.963, WHITE, False)
            else:
                win(m, u, z + 0.996, 1.946, 1.308, 2)
        m.angles.pop()
        shopfront(m, w, z, dx, WHITE)
        win(m, 0, z + h - 1.96, 2.037, 1.311)
        return
    palette = {
        "potato": (SLATE, PEACH, "PERFECT SPUD"),
        "workshop": (WHITE, (112, 41, 47), "WORKSHOP"),
        "tattoo": (INK, (193, 161, 94), "BJ's Tattoo Studio"),
        "laundry": ((74, 183, 201), INK, "FabCare 2"),
        "salon": ((215, 122, 158), INK, "Younique"),
    }
    c, ink, name = palette.get(
        style, (WHITE if style == "vacant" else SLATE, INK, None)
    )
    framecol = (
        INK if style == "tattoo" else (64, 90, 92) if style == "potato" else WHITE
    )
    if style == "mansard":
        dx = 0
    shopfront(
        m,
        w,
        z,
        dx,
        c,
        bays=5 if style == "potato" else 3,
        plinth=0.884 if style == "vacant" else 0.418,
        facade=framecol,
    )
    if name:
        sign(m, name, 0, 0.176, z + 2.939, w - 0.418, 0.343, ink)
    if style == "workshop":
        sign(
            m, "SOUTHAMPTON SPECIAL PURPOSE", 0, 0.173, z + 3.16, w - 0.486, 0.112, ink
        )
    if style == "potato":
        panel(m, -0.619, 0.242, z + 1.256, w - 1.813, 0.063, SLATE)
        trim(m, -0.551, 0.196, z - 0.097, w - 1.378, 0.481, OAK, 0.182, "tile")
    if style in ("shop", "salon"):
        for u in (-w * 0.226, w * 0.226):
            sash(m, u, z + h - 2.001, 1.013, 0.148, 1.423)
        return
    if style == "vacant":
        rooflet(m, 0, z + 3.224, w - 0.031, 0.435, 0.261, OAK)
    projecting(
        m,
        0,
        z + 3.408,
        min(w * 0.633, 3.134),
        max(1.786, h - 3.484),
        0.234,
        WHITE,
        bow=style in ("vacant", "rshop"),
        apron=CREAM if style == "tattoo" else WHITE,
        solid=style == "laundry",
    )
    if style in ("gshop", "workshop", "potato", "tattoo"):
        gable(
            m,
            0,
            0.766,
            z + h - 0.066,
            2.942,
            1.037,
            BRICK if style == "workshop" else WHITE,
        )
        if style == "tattoo":
            trim(m, 0, 0.834, z + h - 0.05, 0.091, 0.965, INK, 0.086)
            for side in (-1, 1):
                m.poly(
                    [
                        (0, -0.845, z + h - 0.03),
                        (side * 0.698, -0.845, z + h + 0.515),
                        (side * 0.655, -0.845, z + h + 0.604),
                        (0, -0.845, z + h + 0.119),
                    ],
                    INK,
                    "plain",
                )
    if style == "mansard":
        m.poly(
            [
                (-w / 2, -0.134, z + h - 0.118),
                (w / 2, -0.134, z + h - 0.118),
                (w / 2, 1.123, z + h + 1.394),
                (-w / 2, 1.123, z + h + 1.394),
            ],
            SLATE,
            "tile",
        )


def homes(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    style = s["style"]
    hand = s["door"]
    x = -hand * w * 0.149
    dx = hand * w * 0.31
    if style == "double":
        for side in (-1, 1):
            entrance(m, side * 0.631, z, 0.807, (123, 41, 35), False)
            win(m, side * 2.554, z + 0.768, 2.011, 1.574, 3)
            for u in (0.963, 2.686):
                sash(m, side * u, z + h - 1.986, 0.897, 0.176, 1.446, 1)
                for xx in (u - 0.604, u + 0.604):
                    for j in range(6):
                        trim(
                            m,
                            side * xx,
                            0.117,
                            z + h - 2.164 + j * 0.284,
                            0.175,
                            0.187,
                            SILL,
                            0.183,
                        )
        rooflet(m, 0, z + 2.557, w, 0.772, 0.321, SLATE)
        return
    if style in ("converted", "villa"):
        entrance(m, -0.364, z, 0.983, WHITE, True)
        for u in (-w * 0.303, w * 0.298):
            sash(m, u, z + h - 2.329, 1.464, 0.172, 1.763)
            if u < 0 or style == "villa":
                sash(m, u, z + 0.766, 1.477, 0.182, 1.668)
            else:
                win(m, 1.866, z + 0.537, 1.749, 1.576)
                entrance(m, 3.791, z, 0.936, WHITE, False)
        if style == "converted":
            for i in range(3):
                trim(
                    m,
                    -0.365,
                    0.577 + i * 0.292,
                    z - 0.311 - i * 0.093,
                    1.268,
                    0.321,
                    GREY,
                    0.304,
                )
            m.angles.append((np.pi * 0.5, w / 2, 5.937))
            for t in (0.784, h - 2.313):
                sash(m, 0, z + t, 1.332)
            m.angles.pop()
        return
    if style == "twin":
        entrance(m, dx, z, 0.946, WHITE if n == "107B" else OAK, False)
        if n == "107A":
            trim(m, x, 0.694, z - 0.324, 3.379, 2.955, PAINT["pink"], 0.739)
            win(m, x, z + 0.79, 2.258, 1.402, 3, 2, WHITE, 0.817)
            trim(m, x, 0.796, z + 2.604, 3.625, 0.162, DARK, 0.831)
            win(m, dx, z + h - 2.026, 0.994, 1.387)
        else:
            projecting(m, x, z, 3.126, 2.831, 0.741)
        projecting(
            m, x, z + 2.918, 3.117, h - 3.043, 0.513, WHITE, apron=PAINT[s["colour"]]
        )
        gable(m, x, 0.829, z + h - 0.136, 3.469, 0.938, WHITE)
        return
    if style == "modern":
        c = DARK if n == "77" else WHITE
        entrance(m, dx, z, 0.905, c, False)
        trim(m, dx, 0.596, z + 2.302, 1.477, 0.119, WHITE, 0.676)
        for t in (0.863, h - 1.838):
            win(m, x, z + t, 2.108 if n == "75" else 1.775, 1.217, 2, 2, c)
        if n == "77":
            trim(m, 0, 0.191, z + 2.648, w, 0.134, DARK, 0.232)
        return
    if style == "canopy":
        trim(m, x, 0.467, z - 0.337, 3.094, 2.926, LIGHT, 0.531)
        win(m, x, z + 0.797, 2.716, 1.545, 4, 2, WHITE, 0.603)
        win(m, x, z + h - 1.982, 2.251, 1.424, 3)
        entrance(m, dx, z, 0.961, WHITE, False)
        rooflet(m, 0, z + 2.623, w, 0.949, 0.41, SLATE)
        for u in (1.09, 2.12):
            trim(m, u, 0.514, z + 2.191, 0.101, 0.436, OAK, 0.192)
        return
    archdoor = style in ("slim", "arch", "archbay", "bow") or n == "103"
    tone = {
        "60": (113, 148, 132),
        "58": (213, 167, 153),
        "78": BLUE,
        "87": OAK,
        "64": INK,
        "65": INK,
        "67": INK,
        "79": WHITE,
        "81": (158, 164, 141),
    }.get(n, WHITE)
    if style == "porch":
        trim(m, dx, 0.714, z - 0.255, 1.547, 2.588, BRICK, 0.763, "brick")
        m.angles.append((0, 0, -0.749))
    entrance(m, dx, z, 0.881, tone, archdoor)
    if style == "porch":
        rooflet(m, dx, z + 2.26, 1.608, 0.341, 0.488, OAK)
        m.angles.pop()
    if style in ("arch", "slim"):
        if style == "slim":
            for t in (0.937, h - 1.879):
                win(m, x, z + t, 1.942, 1.241)
        else:
            for t in (0.842, h - 2.046):
                sash(m, x, z + t, 1.34, 0.173, 1.514)
    else:
        projecting(
            m,
            x,
            z,
            2.631,
            2.551,
            0.76,
            OAK if style == "bow" else WHITE,
            bow=style == "bow",
            apron=WHITE if n == "26" else BRICK,
        )
        if n in ("30", "34", "36", "65", "67"):
            for u in (-0.549, 0.549):
                sash(m, x + u, z + h - 2.079, 0.738, 0.147, 1.447, 1)
        else:
            sash(
                m,
                x,
                z + h - 2.036,
                1.513 if n not in ("54", "87", "103") else 1.162,
                0.174,
                1.443,
                2,
            )
    if style != "slim" and n != "101":
        sash(m, dx, z + h - 2.032, 0.687, 0.169, 1.462, 1)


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
    if n == "35":
        # Low western rear wing and service bay are separately resolved
        # by the EA cells, dropping to about 3 m next to the main ridge.
        annex = p.intersection(
            sh.Polygon(
                [
                    (x - 0.1, y - 0.1),
                    (-0.194, y - 0.1),
                    (0.109, 4.01),
                    (1.849, 7.401),
                    (1.849, t + 0.3),
                    (x - 0.1, t + 0.3),
                ]
            )
        )
        zone(m, annex, annex.bounds, z - 0.753, z + 2.804, z + 3.316, SILL, "paint", 1)
        p = p.difference(annex)
        hipped(
            m, p, (-0.355, y - 0.024, r + 0.01, split), z - 0.826, eave, ridge, c, role
        )
        x = -0.234
    elif n in ("91", "93"):
        # Clip a continuous roof to each half of the original pair.
        # Both parcels keep their own local frame for all other features.
        m.angles.pop()
        full = {"a": [960.86, 711.83], "b": [964.7, 721.48]}
        span, centre, axes = locality(full)
        frame(m, full["a"], full["b"])
        footprint = sh.Polygon((outlines()[key] - centre) @ axes)
        hipped(
            m,
            footprint,
            (-span / 2 - 0.034, -0.061, span / 2 + 0.035, 8.968),
            z - 0.917,
            eave,
            ridge,
            c,
            role,
        )
        m.angles.pop()
        frame(m, s["a"], s["b"])
    elif n in ("18", "40", "71", "85", "109"):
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
    if style in PARADE:
        parade(m, s, w, h, q)
    elif style == "beeston":
        beeston(m, s, q)
    else:
        homes(m, s, w, h)
    if n == "35":
        trim(m, 4.79, 0.205, z + h - 0.116, 9.882, 0.131, SLATE, 0.224)
    else:
        trim(m, 0, 0.207, z + h - 0.116, w + 0.014, 0.131, SLATE, 0.224)
        trim(m, -w * 0.469, 0.146, z - 0.287, 0.078, h + 0.224, SLATE, 0.121)
    if n in (
        "18",
        "33",
        "37",
        "41",
        "45",
        "49",
        "53",
        "59",
        "65",
        "71",
        "75",
        "81",
        "87",
        "91",
        "97",
        "101",
        "107B",
        "22",
        "26",
        "34",
        "40",
        "44",
        "48",
        "54",
        "58",
        "64",
        "72",
        "78",
        "84",
    ):
        u = w * 0.329 if s["door"] >= 0 else -w * 0.329
        stack(m, u, split * 0.482, ridge)
        if n in ("18", "71"):
            stack(m, -u, split * 0.47, ridge)
    if n == "64":
        # The fence runs away from the party wall between both drives.
        for depth in (0.229, 1.769, 3.349):
            trim(m, 2.512, depth, z - 0.584, 0.133, 2.417, (98, 76, 57), 0.132)
        for depth in np.linspace(0.286, 3.295, 24):
            trim(m, 2.511, depth, z - 0.583, 0.066, 2.283, (84, 67, 56), 0.119)
        for height in (0.329, 1.324):
            trim(m, 2.47, 3.302, z + height, 0.078, 0.105, (104, 78, 53), 3.156)
    elif n != "62":
        garden(m, s)
    if n == "91":
        from city_manor import shrub

        for x0, d0, r0, h0 in (
            (-1.656, 1.793, 0.76, 2.825),
            (-0.814, 1.577, 0.63, 3.757),
            (-1.181, 1.821, 0.687, 3.226),
        ):
            shrub(m, x0, d0, z - 0.43, r0, h0)
    if style not in ("flat", "kiosk", "coop"):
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
