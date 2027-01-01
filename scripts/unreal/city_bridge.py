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
    "crafty",
    "zeroink",
    "grameen",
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
        if s["number"] == "82":
            for x in TABLES:
                for xx in (x - 0.571, x, x + 0.571):
                    result.append([*(cen + ax @ np.array([xx, -TABLE_DEPTH])), 0.342])
            continue
        if s["number"] == "44":
            for dep in np.linspace(0.11, 2.501, 12):
                result.append([*(cen + ax @ np.array([2.582, -dep])), 0.164])
            continue
        if s["number"] == "42":
            continue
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


# Evidence-led corrections for the east parade and Bridge Road pairs.
# Units 4, 6, 6B appear together in the archive of the flat at 6A.
def east_parade(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    if n == "6B":
        # Flat infill has a white sign and glazed entrance under the low roof.
        trim(m, 0, 0.142, z - 0.364, w - 0.065, 2.892, CREAM, 0.16)
        win(m, 0.294, z + 0.224, 0.844, 2.037, 1, 2, WHITE, 0.18)
        win(m, -0.515, z + 0.51, 0.533, 1.653, 1, 1, WHITE, 0.191)
        trim(m, 0, 0.205, z + 2.36, w, 0.447, WHITE, 0.217)
        sign(m, "K & M", 0, 0.224, z + 2.655, w - 0.282, 0.147, BLUE)
        sign(m, "DOMESTICS", 0, 0.224, z + 2.482, w - 0.217, 0.143, BLUE)
        return
    if n == "8":
        # The two unambiguous salons stop at 6. Retain a neutral shop at 8.
        shopfront(m, w, z, -w * 0.281, SLATE, bays=2)
        for x in (-1.028, 1.038):
            sash(m, x, z + h - 2.066, 1.119, 0.156, 1.473)
        return
    pink = n == "4"
    c = (208, 124, 159) if pink else (43, 41, 45)
    text = INK if pink else WHITE
    dx = -1.328 if pink else 1.488
    shopfront(m, w, z, dx, c, bays=2 if pink else 1, plinth=0.294 if pink else 0.417)
    if pink:
        trim(m, 0, 0.243, z + 2.974, w - 0.354, 0.553, c, 0.123)
        sign(m, "Younique", -0.158, 0.274, z + 3.177, 3.113, 0.379, text)
        sign(
            m,
            "Nails       Lashes       Sunbed       Hairdresser",
            0,
            0.278,
            z + 2.829,
            w - 0.222,
            0.129,
            text,
        )
        trim(m, dx, 0.344, z - 0.029, 1.002, 0.836, WHITE, 0.102)
        trim(m, dx, 0.366, z + 0.297, 0.266, 0.034, INK, 0.077)
        trim(m, 0.805, 0.23, z - 0.047, 3.124, 0.312, (138, 81, 102), 0.198)
    else:
        sign(m, "The Hair Retreat", 0, 0.278, z + 2.919, w - 0.324, 0.277, text)
        trim(m, dx, 0.348, z - 0.027, 0.965, 0.526, WHITE, 0.119)
        trim(m, dx, 0.371, z + 0.281, 0.256, 0.045, DARK, 0.069)
    for x in (-0.947, 0.936):
        sash(m, x, z + h - 2.113, 1.032, 0.162, 1.506, 1)
        trim(m, x, 0.182, z + h - 0.571, 1.457, 0.188, WHITE, 0.184)
        for i in (-1, 1):
            trim(m, x + i * 0.616, 0.179, z + h - 0.715, 0.173, 0.189, WHITE, 0.164)


def road_return(m, s, w, q):
    # Two-level long wall at 53, offset service door, three pale upper windows.
    z = s["ground"]
    span = frame(m, q[0], q[1])
    # Brickwork at the foot of the return rises with the pavement.
    for start, end in ((-span / 2, -0.73), (1.391, span / 2)):
        for a, b in pairwise(np.linspace(start, end, 5)):
            trim(
                m,
                (a + b) * 0.5,
                0.031,
                z - 0.842,
                b - a,
                1.294 - 0.036 * (a + b) * 0.5,
                BRICK,
                0.064,
                "brick",
            )
    for x, width, height in [
        (-7.182, 1.998, 1.568),
        (-3.236, 0.886, 1.295),
        (1.013, 1.108, 1.386),
    ]:
        win(m, x, z + 3.383, width, height, 3 if width > 1.6 else 2, 2, WHITE, 0.112)
    win(m, -6.733, z + 0.849, 1.349, 1.262, 2, 2, WHITE, 0.111)
    m.angles.append((0, 0, 0.791))
    trim(m, 0.356, 0.085, z + 0.179, 1.724, 2.171, WHITE, 0.151)
    entrance(m, 0.093, z + 0.372, 0.935, WHITE, False)
    win(m, 0.831, z + 0.501, 0.471, 1.933, 1, 1, WHITE, 0.128)
    trim(m, 0.355, 0.652, z - 0.195, 1.811, 0.541, GREY, 0.721)
    for x1 in (-0.491, 1.184):
        trim(m, x1, 0.661, z + 0.087, 0.047, 1.067, GREY, 0.049)
        trim(m, x1, 0.692, z + 1.083, 0.051, 0.051, GREY, 0.651)
    m.angles.pop()
    for x1 in (1.734, 2.338):
        trim(m, x1, 0.091, z + 0.494, 0.543, 0.682, SILL, 0.111)
        trim(m, x1, 0.121, z + 0.817, 0.051, 0.047, INK, 0.115)
    dish = [
        (-5.723 + 0.427 * np.cos(t), -0.334, z + 3.114 + 0.339 * np.sin(t))
        for t in np.arange(12) * np.pi / 6
    ]
    m.poly(dish, GREY, "paint")
    trim(m, -5.748, 0.354, z + 2.994, 0.077, 0.246, SLATE, 0.354)
    win(m, 5.003, z + 0.784, 1.198, 1.434, 2, 2, WHITE, 0.116)
    trim(m, -1.358, 0.126, z - 0.28, 0.083, 5.798, GREY, 0.133)
    trim(m, -2.853, 0.097, z + 0.19, 0.079, 2.231, DARK, 0.099)
    trim(m, -2.853, 0.176, z + 2.326, 0.296, 0.285, WHITE, 0.181)
    m.angles.pop()
    shopfront(m, w, z, w * 0.31, (69, 79, 88), bays=2)
    sign(m, "WOOLSTON FOOD & WINE", 0, 0.239, z + 2.918, w - 0.299, 0.218, WHITE)
    win(m, 0, s["eave"] - 2.31, 1.854, 1.482, 2, 2, WHITE)


def north_corner(m, s, w, q):
    z = s["ground"]
    # The angled shop return above the lower trade frontage is visible
    # at the left edge of the planning photographs of number 71.
    shopfront(m, w, z, 0.884, INK)
    m.angles.append((np.arctan2(*(q[3] - q[2])[::-1]), *list((q[2] + q[3]) * 0.5)))
    span = np.linalg.norm(q[3] - q[2])
    shopfront(m, span, z, -0.717, (73, 74, 79), bays=1)
    projecting(m, 0, z + 3.324, 2.741, 2.296, 0.156, WHITE, apron=BRICK)
    m.poly(
        [
            (-1.464, -0.698, z + 5.728),
            (1.457, -0.698, z + 5.728),
            (1.457, 0.118, z + 7.082),
            (-1.464, 0.118, z + 7.082),
        ],
        SLATE,
        "tile",
    )
    m.angles.pop()
    for x in (-1.107, 1.061):
        win(m, x, z + 3.652, 1.417, 1.827, 2, 2, WHITE, 0.114)


# Relative levels were sampled at each door from the game terrain as well
# as from the EA point cloud. Retain survey datum for the roof and mass.
def corrected_house(m, s, w, h):
    n = s["number"]
    head = s["eave"]
    z = s["ground"]
    hand = s["door"]
    if n in ("34", "36", "42", "44", "54", "56", "70", "72", "80", "28"):
        z = {
            "34": 19.587,
            "36": 19.659,
            "42": 20.64,
            "44": 20.733,
            "54": 21.958,
            "56": 22.193,
            "70": 23.261,
            "72": 23.428,
            "80": 23.887,
            "28": 19.024,
        }[n]
    if n in ("34", "36", "28", "63", "80"):
        x = -hand * w * 0.154
        dx = hand * w * 0.312
        entrance(m, dx, z, 0.892, INK if n == "63" else WHITE, False)
        trim(m, dx, 0.144, z + 2.135, 1.126, 0.218, SILL, 0.184)
        wbay = 2.648 if n != "80" else 2.352
        if n == "80":
            trim(m, x, 0.636, z - 0.312, wbay, 2.911, WHITE, 0.689)
            win(m, x, 0.704 + z, 2.113, 1.735, 2, 1, WHITE, 0.718)
            trim(m, x, 0.849, z + 1.627, 2.204, 0.093, WHITE, 0.137)
            rooflet(m, x, z + 2.553, wbay + 0.279, 0.853, 0.639, (119, 84, 62))
        else:
            projecting(
                m, x, z, wbay, 2.564, 0.656, WHITE, apron=WHITE if n == "28" else BRICK
            )
        if n == "80":
            sash(m, x, head - 2.082, 1.14, 0.172, 1.59)
        else:
            for t in (-0.514, 0.514):
                sash(m, x + t, head - 2.061, 0.731, 0.171, 1.484, 1)
        sash(m, dx, head - 2.102, 0.72, 0.167, 1.453, 1)
        if n == "28":
            trim(m, 0.537, 0.146, head - 0.412, 0.232, 0.242, (68, 133, 126), 0.109)
        if n == "63":
            for j in range(3):
                trim(
                    m,
                    dx,
                    0.719 + 0.299 * j,
                    z - 0.886,
                    1.087,
                    0.746 - 0.159 * j,
                    GREY,
                    0.336,
                )
        if n in ("34", "36"):
            for j in (-1, 1):
                trim(m, x + 1.35 * j, 0.336, z + 1.227, 0.257, 0.214, OAK, 0.301)
                trim(
                    m,
                    x + 1.35 * j,
                    0.399,
                    z + 1.435,
                    0.371,
                    0.207,
                    LEAF,
                    0.318,
                    "plain",
                )
        return
    if n in ("42", "44"):
        # One continuous eave and porch. The timber garden division runs
        # down the shared drive and no longer crosses either front window.
        dx = hand * 1.791
        x = -hand * 0.708
        entrance(m, dx, z, 0.959, WHITE if n == "44" else DARK, False)
        win(m, dx, z + 2.085, 0.961, 0.264, 1, 1, WHITE, 0.112)
        rooflet(m, 0, 23.394, w - 0.049, 1.228, 0.489, (102, 86, 75))
        from old_holyrood import beam

        trim(m, dx, 0.21, 22.731, 0.087, 0.796, OAK, 0.195)
        beam(m, (dx, -0.208, 22.908), (dx, -1.202, 23.378), 0.068, OAK, 6)
        if n == "44":
            trim(m, x, 0.536, z - 0.212, 3.128, 2.861, LIGHT, 0.586)
            for j in range(6):
                trim(m, x, 0.572, z + 0.124 + j * 0.1, 3.135, 0.031, CREAM, 0.119)
            win(m, x, z + 0.824, 2.769, 1.513, 4, 2, WHITE, 0.623)
            win(m, x, head - 2.097, 2.136, 1.467, 3, 2, WHITE, 0.166)
        else:
            trim(m, x, 0.781, z - 0.329, 3.136, 3.068, CREAM, 0.857)
            for dx1 in (-0.819, 0.819):
                win(m, x + dx1, z + 0.641, 0.882, 1.694, 1, 2, WHITE, 0.871)
                trim(m, x + dx1, 0.984, z + 0.544, 1.091, 0.113, WHITE, 0.257)
            for t in (-0.559, 0.559):
                sash(m, x + t, head - 2.158, 0.721, 0.184, 1.572, 1)
        return
    if n in ("54", "56", "70", "72"):
        dx = hand * (w / 2 - 0.621)
        x = -hand * 0.787
        tone = INK if n == "56" else WHITE
        entrance(m, dx, z, 0.956, tone, True)
        warm = (190, 141, 101)
        if n in ("54", "56"):
            projecting(m, x, z, 2.664, 2.722, 0.659, WHITE)
            for side in (-1, 1):
                trim(m, dx + side * 0.566, 0.179, z - 0.025, 0.122, 2.107, CREAM, 0.192)
        else:
            win(m, x, z + 0.762, 1.137, 1.597, 1, 2, WHITE, 0.142)
            trim(
                m, x, 0.165, z + 2.383, 1.369, 0.236, warm if n == "72" else SILL, 0.164
            )
        sash(m, x, head - 2.096, 1.119, 0.151, 1.505, 1)
        sash(m, dx, head - 2.073, 0.659, 0.151, 1.523, 1)
        if n == "72":
            for u, t in ((x, 1.344), (dx, 0.917)):
                trim(m, u, 0.235, head - 0.536, t, 0.158, warm, 0.212)
            trim(m, dx, 0.197, z + 2.428, 1.044, 0.122, warm, 0.144)
        return
    if n in ("73", "75"):
        z = 21.364
        dx = hand * w * 0.322
        x = -hand * w * 0.172
        entrance(m, dx, z, 0.918, WHITE, False)
        trim(m, dx, 0.632, z + 2.29, 1.624, 0.101, WHITE, 0.698)
        for elev in (0.839, head - z - 1.886):
            win(
                m,
                x,
                z + elev,
                2.022 if n == "75" else 1.827,
                1.337,
                3 if n == "75" else 2,
                2,
                WHITE,
                0.119,
            )
        for j in range(4 if n == "73" else 2):
            trim(
                m,
                dx,
                0.628 + 0.313 * j,
                z - 0.808,
                1.069,
                0.658 - 0.174 * j,
                GREY,
                0.369,
            )
        return
    if n in ("79", "81", "83"):
        dx = hand * (w / 2 - 0.666)
        x = -hand * 0.739
        entrance(
            m,
            dx,
            z,
            0.894,
            (126, 138, 107) if n == "81" else (135, 71, 56) if n == "83" else WHITE,
            True,
        )
        for t in (z + 0.719, head - 1.951):
            win(m, x, t, 1.803, 1.294, 3, 2, WHITE, 0.149)
            trim(m, x, 0.153, t + 1.347, 1.963, 0.102, SILL, 0.184)
        # The door landing is raised almost a metre above the footway.
        # Fit each stair to the road grade rather than burying its lower tread.
        for j in range(6 if n != "83" else 4):
            trim(
                m,
                dx,
                0.664 + 0.337 * j,
                z - 1.215,
                1.108,
                1.064 - 0.159 * j,
                GREY,
                0.369,
            )
        if n == "83":
            # The return on the right sits below the eaves of the end house.
            span = frame(m, (2.289, 0.348), (5.735, 0.389))
            win(m, 0, z + 0.937, span * 0.541, 1.039, 2, 1, WHITE, 0.133)
            trim(m, 0, 0.121, z + 2.438, span, 0.149, GREY, 0.16)
            m.angles.pop()
        return
    if n == "103":
        x = -0.779
        dx = 1.756
        entrance(m, dx, z, 0.904, (116, 56, 46), True)
        projecting(m, x, z, 2.532, 2.72, 0.637, WHITE, apron=WHITE)
        sash(m, x, head - 2.093, 1.239, 0.176, 1.597, 1)
        sash(m, dx, head - 2.081, 0.674, 0.164, 1.543, 1)
        for j in range(2):
            trim(
                m,
                dx,
                0.648 + j * 0.317,
                z - 0.587,
                1.072,
                0.439 - 0.158 * j,
                GREY,
                0.327,
            )
        return
    if n == "107A":
        x = -0.891
        dx = 1.954
        c = (213, 189, 180)
        entrance(m, dx, z, 0.904, OAK, False)
        trim(m, -0.924, 0.864, z - 0.497, w - 1.856, 3.165, c, 0.913)
        trim(m, -0.924, 0.948, z + 2.571, w - 1.846, 0.192, DARK, 0.982)
        win(m, x - 0.171, z + 0.934, 1.849, 1.145, 2, 1, WHITE, 0.989)
        trim(m, x - 0.171, 1.072, z + 2.089, 2.172, 0.139, WHITE, 0.366)
        projecting(m, x, z + 3.241, 2.559, 2.171, 0.214, WHITE, apron=c)
        gable(m, x, 0.811, head - 0.331, 2.984, 0.879, c)
        win(m, dx, head - 2.063, 1.151, 1.072, 2, 1, WHITE, 0.132)
        for j in range(2):
            trim(
                m,
                dx,
                0.644 + 0.31 * j,
                z - 0.638,
                1.074,
                0.515 - 0.165 * j,
                GREY,
                0.324,
            )
        return


def frontage_boundary(m, s):
    from city_manor import shrub

    n = s["number"]
    if n == "42":
        return
    if n == "44":
        # Shared timber screen line. Same centre as blockers() above.
        for depth in (0.284, 1.411, 2.538):
            trim(m, 2.582, depth, 20.381, 0.119, 1.256, OAK, 0.115)
        for d in np.linspace(0.194, 2.423, 20):
            trim(m, 2.585, d, 20.562, 0.055, 0.842, (139, 104, 79), 0.121)
        for h in (20.791, 21.413):
            trim(m, 2.591, 2.545, h, 0.103, 0.083, (118, 89, 64), 2.491)
        return
    x, b, d = s["wall"]
    if n in ("73", "75", "79", "81", "83"):
        # Retaining wall follows the existing collision footprint. The old
        # frontage floated on a blank plinth with no garden behind it.
        z = 21.364 if n in ("73", "75") else s["ground"]
        trim(m, x, d, 19.818, b, z - 19.862, (138, 104, 83), 0.237, "brick")
        trim(
            m,
            x,
            d - 0.166,
            19.872,
            b - 0.123,
            z - 19.967,
            (98, 109, 62),
            d - 0.311,
            "plain",
        )
        trim(m, x, d + 0.039, z - 0.067, b + 0.044, 0.088, (145, 125, 101), 0.301)
        if n in ("73", "75"):
            for t in (z + 0.223, z + 0.617):
                trim(m, x, d - 0.014, t, b, 0.076, OAK, 0.099)
            for u in np.linspace(x - b * 0.471, x + b * 0.471, 16):
                trim(m, u, d + 0.062, z, 0.088, 0.783, OAK, 0.092)
        else:
            for u in (-0.617, 0.049, 0.644):
                shrub(
                    m,
                    x + u,
                    1.919,
                    z - 0.198,
                    0.293 + 0.091 * abs(u),
                    0.574 + abs(u) * 0.536,
                )
        return
    if n in ("63", "103", "107A", "80"):
        z = {"63": 18.363, "103": 23.233, "107A": 23.264, "80": 23.763}[n]
        h = {"63": 0.608, "103": 0.413, "107A": 0.448, "80": 1.118}[n]
        if n == "80":
            for u in np.linspace(x - b * 0.487, x + b * 0.487, 28):
                trim(m, u, d, z - 0.347, 0.087, h + 0.349, (164, 112, 59), 0.114)
            for u in (x - b * 0.486, x + b * 0.486):
                trim(m, u, d + 0.029, z - 0.38, 0.136, h + 0.485, OAK, 0.135)
        else:
            trim(m, x, d, z - 0.612, b, h + 0.612, (124, 98, 83), 0.259, "brick")
            trim(m, x, d + 0.041, z + h, b + 0.036, 0.069, (159, 139, 116), 0.309)
        if n == "63":
            for u in (-0.946, 0.931):
                shrub(m, x + u, d - 0.352, z + h - 0.059, 0.391, 0.734)
        if n == "103":
            for u in (2.191, 2.472):
                shrub(m, u, 1.068, z + 0.062, 0.407, 2.225)
        if n == "107A":
            for u in (-1.828, -0.715):
                trim(m, u, 2.298, z + 0.203, 0.393, 0.762, (42, 71, 55), 0.494)
                trim(m, u, 2.324, z + 0.931, 0.441, 0.079, (34, 61, 42), 0.531)
        return
    garden(m, s)


TABLES = (-1.37, 1.731)
TABLE_DEPTH = 1.56
ESPRESSO = (44, 34, 32)


def cafe_table(m, x, z):
    """Dark round bistro table, two slatted chairs. Feet on the paving."""
    y = -TABLE_DEPTH
    trim(m, x, -y + 0.041, z, 0.077, 0.748, ESPRESSO, 0.082)
    m.box(x, y, z, 0.44, 0.44, 0.054, ESPRESSO, "paint")
    ring = [
        (x + 0.337 * np.cos(t), y + 0.337 * np.sin(t))
        for t in np.arange(16) * np.pi / 8
    ]
    high = z + 0.766
    low = z + 0.708
    m.poly([(*p, high) for p in ring], (65, 57, 51), "paint")
    m.poly([(*p, low) for p in ring[::-1]], ESPRESSO, "paint")
    for a, b in pairwise(ring + [ring[0]]):
        m.poly([(*a, low), (*b, low), (*b, high), (*a, high)], ESPRESSO, "paint")
    for side in (-1, 1):
        u = x + side * 0.571
        m.box(u, y, z + 0.437, 0.392, 0.403, 0.053, ESPRESSO, "paint")
        for v in (-0.155, 0.155):
            for dx in (-0.144, 0.144):
                m.box(u + dx, y + v, z, 0.036, 0.035, 0.449, ESPRESSO, "paint")
        u += side * 0.181
        for i in range(-3, 4):
            m.box(u, y + i * 0.059, z + 0.472, 0.036, 0.027, 0.431, ESPRESSO, "paint")
        m.box(u, y, z + 0.891, 0.054, 0.413, 0.043, (91, 75, 63), "paint")


def crafty(m, s, w):
    """Shop and two flanking cafe tables in the pre-conversion photograph."""
    z = s["ground"]
    for x in (-1.346, 1.348):
        win(m, x, z + 3.923, 1.335, 1.369, 2, 1, WHITE, 0.143)
    # Low masonry plinth. The shop windows project either side of a setback.
    for x, width in ((-1.338, 2.553), (1.763, 1.669)):
        trim(m, x, 0.299, z - 0.238, width, 2.943, ESPRESSO, 0.328)
        win(
            m,
            x,
            z + 0.872,
            width - 0.181,
            1.704,
            2 if x < 0 else 1,
            1,
            ESPRESSO,
            0.378,
            (82, 96, 103),
        )
        trim(m, x, 0.449, z + 0.745, width, 0.036, WHITE, 0.169)
    trim(m, 0.428, 0.135, z - 0.232, 1.036, 3.092, ESPRESSO, 0.177)
    win(m, 0.428, z + 0.408, 0.821, 1.983, 1, 1, ESPRESSO, 0.192)
    trim(m, 0.726, 0.258, z + 1.141, 0.047, 0.315, (179, 151, 102), 0.089)
    trim(m, 0.428, 0.593, z + 0.111, 1.007, 0.117, GREY, 0.528)
    trim(m, 0, 0.283, z + 2.681, w - 0.051, 0.606, WHITE, 0.316)
    aqua = (76, 169, 157)
    for side in (-1, 1):
        trim(m, side * 2.178, 0.331, z + 2.714, 0.862, 0.527, aqua, 0.199)
    trim(m, 0, 0.384, z + 2.747, w - 0.124, 0.383, (237, 233, 221), 0.182)
    sign(m, "THE CRAFTY BUG", -1.251, 0.404, z + 2.937, 2.303, 0.192, ESPRESSO)
    sign(m, "CAFE", 1.068, 0.404, z + 2.937, 0.851, 0.178, ESPRESSO)
    for i, tint in enumerate(
        ((154, 66, 47), (64, 126, 112), (103, 139, 87), (140, 56, 74))
    ):
        u = 0.073 + i * 0.132
        m.poly(
            [
                (
                    u + 0.077 * np.cos(t),
                    -0.407 - i * 0.003,
                    z + 2.936 + 0.076 * np.sin(t),
                )
                for t in np.arange(12) * np.pi / 6
            ],
            tint,
            "paint",
        )
    m.box(0, -1.506, z - 0.362, w - 0.098, 3.059, 0.527, (149, 145, 138), "stone")
    for x in (-0.093, 0.944):
        m.box(x, -1.661, z + 0.157, 0.071, 2.747, 0.014, (81, 74, 67), "stone")
    for x in TABLES:
        cafe_table(m, x, z + 0.164)


def retail_roof(m, shape, number, ground, colour, role):
    """Fit the 7 May 2024 survey to the separate Bridge Road sites.

    All planes are ODN here. Preserve the map edge and the fall across the
    pavement. The Co-op has its own loading block behind the flat centre.
    """
    from city_swift import crossing
    from west_gate import prism

    def part(left=-20, front=-1, right=20, back=39):
        return shape.intersection(sh.box(left, front, right, back))

    def pitched(q, top, axis, peak, slope):
        prism(m, q, ground - 1.906, top, colour, role, axis, peak, slope, SLATE)

    def roof(q, peak):
        prism(m, q, ground - 1.916, peak, colour, role, roof=SLATE)

    def valley(q, first, second, low=21.344):
        def planes(points):
            return np.array([(u, v, d - ground) for u, v, d in points])

        # The plinth extends down below the sloping pavement. The roof
        # helper supplies the upper walls, including intersecting gables.
        crossing(
            m,
            q,
            ground - 1,
            low,
            planes([(u, v, d + 1) for u, v, d in first]),
            planes([(u, v, d + 1) for u, v, d in second]),
            colour,
            SLATE,
            role,
        )

    if number == "2":
        # The slopes meet either side of a central flat strip.
        side = [(0.724, 0, 22.014), (-0.729, 0, 28.422)]
        valley(part(back=4.87), [(0, 0.918, 23.192), (0, -0.934, 27.753)], side)
        valley(part(front=4.87, back=7.456), [(0, 0.012, 23.066)], side)
        valley(
            part(front=7.456, back=12.041),
            [(0, 0.921, 16.253), (0, -0.955, 34.829)],
            side,
        )
        pitched(part(front=12.041, right=0.023, back=17.834), 24.932, 0, -1.744, 0.984)
        pitched(part(left=0.023, front=12.041, back=17.834), 21.942, 0, 2.493, 0.503)
        pitched(part(front=17.834), 20.747, 0, 0.518, 0.207)
    elif number == "12":
        valley(
            part(back=10.01),
            [(0, 0.528, 21.576), (0, -0.524, 27.046), (-0.553, 0, 24.854)],
            [(-0.641, 0, 22.852), (0.653, 0, 25.013), (0, 0.826, 17.527)],
        )
        pitched(part(front=10.01, back=12.995), 24.019, 0, -1.64, 0.717)
        roof(part(front=12.995), 19.618)
    elif number == "14":
        valley(
            part(back=8.246),
            [(0, 0.485, 21.617), (0, -0.487, 26.681), (0.583, 0, 23.082)],
            [(0.606, 0, 22.226), (-0.553, 0, 24.67), (0, 0.804, 15.648)],
        )
        pitched(part(front=8.246, back=12.762), 23.359, 0, 1.81, 0.573)
        roof(part(front=12.762), 19.726)

    elif number in ("8", "10"):
        # Two handed outer hips meet at the line of Nos 8 and 10.
        jade = number == "8"
        k = 1 if jade else -1
        x0 = 1.052 if jade else -1.201
        centre = -1.551 if jade else 1.949
        side = (-k * 0.541, 0, 22.931 if jade else 23.136)
        tail = [
            (-k * 0.494, 0, 22.587 if jade else 22.463),
            (k * 0.512, 0, 24.18 if jade else 24.411),
            (0, 0.671, 18.79),
        ]
        valley(part(back=8.431), [(0, 0.541, 21.637), (0, -0.547, 26.381), side], tail)
        body = part(front=8.431, back=12.089)
        core = body.intersection(
            sh.box(-4, 8, x0, 13) if jade else sh.box(x0, 8, 4, 13)
        )
        pitched(core, 23.394, 0, centre, 0.521)
        roof(
            body.intersection(sh.box(x0, 8, 4, 13) if jade else sh.box(-4, 8, x0, 13)),
            18.925,
        )
        valley(
            part(front=12.089, back=14.969),
            [(0, -0.352, 24.055)],
            [(0, 0, 18.935)],
            low=18.859,
        )
        pitched(
            part(front=14.969, back=19.474), 19.461 if jade else 19.167, 0, 1.536, 0.168
        )
        if jade:
            valley(
                part(front=19.474, back=26.663),
                [(0, -0.053, 21.016)],
                [(0, 0.692, 2.522)],
                low=19.068,
            )
            valley(
                part(front=26.663), [(0, 0.032, 19.784)], [(0, 0, 19.58)], low=19.235
            )
            trim(m, 0.513, -4.716, 22.438, 0.622, 2.144, BRICK, 0.772, "brick")
            trim(m, -1.185, -9.759, 22.747, 0.654, 2.148, BRICK, 0.739, "brick")
        else:
            roof(part(front=19.474), 19.072)
    elif number == "6B":
        roof(part(back=7.524), 18.981)
        roof(part(front=7.524, back=14.594), 18.904)
        roof(part(front=14.594, back=17.441), 19.16)
        roof(part(front=17.441, back=20.502), 19.548)
        roof(part(front=20.502), 20.224)
    elif number == "41":
        # Stepped first-floor return leaves a narrow lightwell on the north.
        valley(
            part(back=8.339),
            [(0, 0.487, 21.817), (0, -0.537, 26.243)],
            [(-0.533, 0, 22.208), (0, 0.521, 19.441)],
        )
        valley(
            part(front=8.339, back=13.551).buffer(0),
            [(-0.475, 0, 22.23)],
            [(0, -0.052, 22.272)],
            low=21.128,
        )
        valley(
            part(front=13.551).buffer(0),
            [(-0.489, -0.032, 22.383), (0, -0.5, 30.266)],
            [(0, 0, 21.571)],
            low=21.009,
        )
    elif number == "16":
        # Low flat apron on the crossing wraps the chamfer. The northern
        # part of the upper storey turns on the axis of the side street.
        apron = sh.Polygon(
            [
                (-8, -1),
                (8, -1),
                (8, 2.912),
                (2.92, 2.912),
                (2.426, 2.438),
                (0.878, 2.433),
                (0.63, 1.191),
                (-0.829, 1.185),
                (-1.334, 1.962),
                (-3.113, 1.923),
                (-6.279, 4.842),
                (-8, 4.842),
            ]
        )
        roof(shape.intersection(apron), 20.917)
        upper = shape.difference(apron)
        valley(
            upper,
            [
                (0, 0.544, 22.751),
                (-0.754, 0, 26.437),
                (0.685, 0, 27.661),
                (0, -0.668, 29.962),
            ],
            [(0.477, 0.48, 23.799), (-0.486, -0.489, 28.076), (0, 0.535, 22.339)],
            low=22.174,
        )
        trim(m, -2.389, -7.529, 25.116, 0.704, 2.313, BRICK, 0.748, "brick")
    else:
        # Lower left service strip and long upper shed to the rear,
        # above which the plant housing stands another 3.4 metres.
        valley(
            part(back=8.403),
            [
                (0, 0.446, 22.859),
                (0, -0.496, 27.583),
                (-0.497, 0, 28.701),
                (0.165, 0, 26.213),
            ],
            [(0.522, 0, 21.145), (-0.522, 0, 28.971), (0, 0.633, 20.378)],
            low=20.039,
        )
        roof(part(front=8.403, right=-9.588, back=17.233), 19.977)
        roof(part(left=-9.588, front=8.403, right=4.566, back=17.233), 23.354)
        valley(
            part(left=4.566, front=8.403, back=17.233),
            [(0, 0, 23.336)],
            [(0.563, 0, 20.797), (-0.574, 0, 29.119), (0, -0.612, 30.259)],
        )
        pitched(part(front=17.233, right=-4.084, back=26.443), 24.937, 0, -4.039, 0.244)
        roof(part(left=-4.084, front=17.233, back=26.443), 23.292)
        roof(part(front=26.443), 26.565)
        m.box(0.347, 28.59, 26.534, 2.977, 3.374, 3.307, GREY, "paint")
        m.box(0.347, 28.59, 29.807, 3.123, 3.485, 0.134, SLATE, "paint")
        m.box(9.689, 6.754, 23.992, 1.847, 1.667, 1.938, BRICK, "brick")
        m.box(9.689, 6.754, 25.821, 1.994, 1.833, 0.167, WHITE, "paint")


def takeaways(m, s, w, h):
    """Zamano's menu boards and the neighbouring blue shop."""
    n = s["number"]
    z = s["ground"]
    red = (160, 48, 42)
    blue = (32, 82, 139)
    if n == "12":
        timber = (113, 66, 51)
        trim(m, 0, 0.174, z - 0.421, w - 0.044, 3.019, timber, 0.241)
        for x in (-1.302, 1.302):
            win(m, x, z + 0.026, 1.565, 2.416, 1, 1, red, 0.208)
            trim(m, x, 0.253, z + 0.406, 1.551, 0.619, (167, 179, 172), 0.029)
            trim(m, x, 0.278, z + 0.601, 0.753, 0.252, (58, 132, 93), 0.034)
            trim(m, x, 0.291, z + 0.681, 0.859, 0.064, WHITE, 0.024)
            trim(m, x, 0.264, z + 1.194, 1.324, 0.047, red, 0.037)
            trim(m, x - 0.415, 0.277, z + 1.992, 0.412, 0.154, (203, 106, 48), 0.041)
        win(m, 0, z + 0.026, 0.959, 2.421, 1, 1, red, 0.221)
        trim(m, 0, 0.261, z + 2.132, 1.011, 0.056, red)
        trim(m, 0, 0.212, z - 0.134, 1.062, 0.149, GREY)
        for x in (-2.277, 2.277):
            trim(m, x, 0.261, z - 0.235, 0.277, 2.743, timber, 0.286)
        trim(m, 0, 0.263, z + 2.494, w - 0.039, 0.881, timber, 0.38)
        for i in range(11):
            trim(
                m,
                0,
                0.278,
                z + 2.502 + i * 0.076,
                w - 0.078,
                0.011,
                (131, 83, 68),
                0.04,
            )
        sign(m, "ZAMANO'S", -0.796, 0.307, z + 3.052, 2.39, 0.31, (230, 69, 53))
        sign(m, "PIZZA", 1.143, 0.309, z + 3.052, 1.575, 0.31, (54, 179, 82))
        trim(m, -0.028, 0.315, z + 2.623, 0.882, 0.109, INK)
        trim(m, 2.278, 0.794, z + 3.117, 0.079, 0.445, GREY, 0.581)
        trim(m, 2.269, 0.778, z + 3.156, 0.094, 0.367, (68, 127, 88), 0.476)
        for x in (-1.93, -0.067, 1.821):
            win(m, x, s["eave"] - 1.747, 0.642, 1.416, 1, 2, WHITE, 0.134)
        for x in (-1.011, 1.006):
            trim(m, x, 0.182, z + 3.477, 0.998, 1.123, WHITE, 0.19)
            trim(m, x, 0.207, z + 4.269, 0.941, 0.269, red)
            trim(m, x, 0.206, z + 3.521, 0.938, 0.213, (48, 118, 68))
            for dx in (-0.211, 0.139):
                trim(m, x + dx, 0.225, z + 3.824, 0.377, 0.297, (186, 136, 84))
    else:
        trim(m, 0, 0.153, z - 0.34, w - 0.056, 3.431, blue, 0.222)
        for dy in np.arange(0.144, 2.316, 0.19):
            trim(m, 2.204, 0.169, z + dy, 0.338, 0.014, (53, 103, 159))
        win(m, -0.807, z + 0.519, 2.948, 1.838, 2, 1, blue, 0.214)
        trim(m, -0.806, 0.232, z + 1.917, 2.924, 0.051, blue)
        win(m, 1.366, z + 0.046, 0.99, 2.251, 1, 1, blue, 0.219)
        for dy in (0.528, 1.942):
            trim(m, 1.366, 0.258, z + dy, 1.069, 0.076, blue)
        trim(m, 1.653, 0.331, z + 0.823, 0.053, 0.277, GREY)
        trim(m, 0, 0.283, z + 2.429, w - 0.054, 0.642, WHITE, 0.317)
        trim(m, 0, 0.297, z + 2.481, w - 0.148, 0.546, blue)
        sign(m, "QUALITY FISH & CHIPS", 0, 0.324, z + 2.742, w - 0.234, 0.304, WHITE)
        for x in (-1.113, 1.109):
            win(m, x, s["eave"] - 1.819, 0.996, 1.355, 1, 2, WHITE)


def pavement_flowers(m):
    # The pair of black troughs on the apron in the photograph of No 8.
    # Sightline between the boxes remains open. Collision envelopes include
    # both ribbed faces. Surveyed pavement falls towards the appliance shop.
    from city_manor import shrub

    for x, d, z, colour in [
        (-1.639, 5.661, 16.246, (184, 59, 123)),
        (1.463, 5.401, 16.158, (176, 51, 34)),
    ]:
        trim(m, x, d + 0.296, z - 0.151, 1.502, 0.654, INK, 0.593)
        trim(m, x, d + 0.321, z + 0.422, 1.542, 0.072, SLATE, 0.641)
        trim(m, x, d + 0.269, z + 0.473, 1.456, 0.035, (61, 48, 40), 0.532)
        for side in (-1, 1):
            for j in range(11):
                trim(
                    m,
                    x + (j - 5) * 0.142,
                    d + (0.317 if side > 0 else -0.282),
                    z + 0.01,
                    0.023,
                    0.416,
                    SLATE,
                    0.036,
                )
        for j in range(7):
            u = x - 0.561 + 0.186 * j
            h = 0.224 + 0.063 * (j % 3)
            v = d - 0.134 + 0.08 * ((j * 3) % 4)
            shrub(m, u, v, z + 0.397, 0.227, h)
            if j % 3 != 1:
                point = (218, 207, 192) if j == 2 else colour
                # Small flower heads above the leaves, local to the planter.
                for a, b in ((-0.046, 0.061), (0.035, 0), (-0.068, -0.051)):
                    trim(
                        m,
                        u + a,
                        v + b,
                        z + 0.382 + h,
                        0.07,
                        0.065,
                        point,
                        0.068,
                        "plain",
                    )


def short_awning(m, w, z, col):
    shade = [
        (-w / 2, -1.193, z + 2.474),
        (w / 2, -1.193, z + 2.474),
        (w / 2, -0.181, z + 2.943),
        (-w / 2, -0.181, z + 2.943),
    ]
    m.poly(shade, col, "paint")
    m.poly(shade[::-1], col, "paint")
    for j in (0, 1):
        x = shade[j][0]
        m.poly([shade[j], (x, -0.182, z + 2.943), (x, -0.182, z + 2.448)], col, "paint")
    trim(m, 0, 1.211, z + 2.199, w, 0.281, col, 0.057)
    for j in range(21):
        a = w * (j / 21 - 0.5)
        b = a + w / 21
        face = [
            (a, -1.209, z + 2.202),
            ((a + b) * 0.5, -1.209, z + 2.145),
            (b, -1.209, z + 2.202),
        ]
        m.poly(face, col, "paint")
        m.poly(face[::-1], col, "paint")


def east_row(m, s, w, z):
    """Flower Room, New Jade Palace and K & M. The small kiosk is
    bounded by a full-height shop at each end, with no upstairs lights."""
    number = s["number"]
    if number == "6B":
        blue = (41, 54, 128)
        trim(m, 0, 0.088, z - 0.389, w, 2.756, INK, 0.168)
        for x in (-0.421, 0.417):
            win(m, x, z + 0.019, 0.714, 2.175, 1, 1, SLATE, 0.148)
            trim(m, x, 0.182, z + 0.057, 0.743, 0.563, WHITE)
            trim(m, x, 0.182, z + 1.982, 0.753, 0.157, WHITE)
            for j in range(6):
                trim(
                    m,
                    x + 0.073,
                    0.205,
                    z + 1.153 + 0.126 * j,
                    0.492 - (j % 3) * 0.074,
                    0.047,
                    WHITE,
                )
        sign(m, "REPAIRS", -0.421, 0.211, z + 2.063, 0.654, 0.093, INK)
        trim(m, 0, 0.202, z + 2.318, w, 0.738, WHITE, 0.223)
        sign(m, "K&M Domestics", 0, 0.227, z + 2.822, w - 0.125, 0.201, blue)
        sign(m, "Sales - Service", 0, 0.226, z + 2.561, w - 0.328, 0.128, blue)
        return
    jade = number == "8"
    z -= 0.089
    hue = (197, 208, 83) if jade else (173, 142, 135)
    green = (23, 81, 54)
    sand = (169, 150, 129)
    trim(m, 0, 0.091, z - 0.346, w - 0.005, 3.597, hue, 0.213)
    for u in (-w * 0.241, w * 0.237):
        win(m, u, z + 3.529, 0.771, 1.549, 1, 1, WHITE, 0.171)
        trim(m, u, 0.203, z + 4.687, 0.761, 0.063, WHITE)
        trim(m, u, 0.204, z + 5.146, 1.243, 0.333, CREAM, 0.235)
        trim(m, u, 0.217, z + 5.109, 0.962, 0.073, WHITE)
    if jade:
        win(m, -1.448, z + 0.051, 0.908, 2.419, 1, 1, green, 0.15)
        trim(m, -1.456, 0.197, z + 0.104, 0.882, 0.318, (74, 45, 37))
        trim(m, -1.113, 0.251, z + 0.98, 0.047, 0.438, SILL)
        win(m, 0.515, z + 0.483, 2.963, 1.988, 1, 1, green, 0.16)
        trim(m, 1.599, 0.184, z + 0.563, 0.679, 1.164, (233, 232, 204))
        for j in range(10):
            trim(
                m,
                1.593,
                0.206,
                z + 0.609 + 0.107 * j,
                0.589,
                0.019,
                green if j % 4 else PEACH,
            )
        sign(m, "DELIVERY", 0.409, 0.214, z + 1.738, 1.06, 0.185, LIGHT)
        trim(m, 0, 0.217, z + 2.942, w - 0.187, 0.788, WHITE, 0.225)
        trim(m, 0, 0.235, z + 2.972, w - 0.271, 0.729, green, 0.069)
        sign(m, "NEW JADE PALACE", 0, 0.252, z + 3.434, w - 0.634, 0.263, WHITE)
        sign(m, "PEKING & CANTONESE", -0.727, 0.252, z + 3.105, 2.19, 0.102, WHITE)
        short_awning(m, w - 0.174, z, (28, 74, 56))
        sign(m, "New Jade Palace", 0, 1.234, z + 2.343, w - 0.936, 0.224, CREAM)
        pavement_flowers(m)
    else:
        cream = (229, 215, 196)
        red = (131, 54, 56)
        win(m, 1.807, z + 0.057, 0.824, 2.216, 1, 1, GREY, 0.156)
        trim(m, 1.817, 0.191, z + 0.861, 0.862, 0.196, SILL)
        win(m, -0.507, z + 0.531, 3.133, 1.911, 1, 1, cream, 0.186)
        for j in range(5):
            x = -1.639 + 0.551 * j
            h = 0.523 + 0.143 * (j % 3)
            trim(m, x, 0.226, z + 0.555, 0.26, 0.313, CREAM)
            trim(m, x, 0.234, z + 0.846, 0.029, h, LEAF)
            for a in (-0.12, 0.038, 0.127):
                trim(
                    m,
                    x + a,
                    0.258,
                    z + 0.772 + h + abs(a),
                    0.103,
                    0.114,
                    (209, 176, 167) if j % 2 else WHITE,
                )
        trim(m, 0, 0.217, z + 2.924, w, 0.811, cream, 0.228)
        for x, text, colour in ((-0.652, "FLOWER", green), (1.034, "ROOM", red)):
            sign(m, text, x, 0.241, z + 3.471, 1.957 if x < 0 else 1.229, 0.308, colour)
        sign(m, "FLORAL OCCASIONS", 0, 0.242, z + 3.122, 2.614, 0.113, red)
        short_awning(m, w - 0.18, z, sand)
        # Roughcast base and exposed upper brick on the side lane beside 12.
        trim(
            m,
            -w / 2 - 0.033,
            -0.164,
            z - 0.367,
            0.122,
            3.266,
            (161, 139, 110),
            8.035,
            "stone",
        )
        trim(m, -w / 2 - 0.076, -0.205, z + 2.847, 0.068, 0.156, BRICK, 7.959, "brick")


def utilities(m, w, z):
    # Photograph from the dining room opposite, during the hardware tenancy.
    z -= 0.598
    trim(m, 0, 0.124, z - 0.364, w - 0.076, 3.476, INK, 0.219)
    trim(m, 0, 0.151, z - 0.121, w - 0.216, 2.941, (128, 130, 132), 0.063)
    for j in range(31):
        trim(m, 0, 0.165, z + j * 0.088, w - 0.259, 0.013, SLATE, 0.049)
    trim(m, 0, 0.227, z + 2.948, w, 0.639, WHITE, 0.238)
    trim(m, 0, 0.273, z + 3.501, w - 0.013, 0.119, (173, 144, 62), 0.274)
    sign(m, "MANOR UTILITIES", 0, 0.252, z + 3.208, w - 0.616, 0.282, (153, 72, 71))
    for x in (-w * 0.478, w * 0.478):
        trim(m, x, 0.23, z - 0.422, 0.133, 3.376, WHITE, 0.224)
    projecting(m, -0.086, z + 3.892, 2.214, 2.221, 0.067, WHITE, apron=BRICK)
    # The adjacent shop at 43 has broader white trim. This smaller
    # pediment has a dark bargeboard around a red triangular panel.
    x0 = -0.475
    for t, c, d in ((1.0, INK, 0.77), (0.811, BRICK, 0.792)):
        m.poly(
            [
                (x0 - 0.824 * t, -d, z + 6.041),
                (x0 + 0.824 * t, -d, z + 6.041),
                (x0, -d, z + 6.041 + 0.789 * t),
            ],
            c,
            "tile",
        )
    for side in (-1, 1):
        face = [
            (x0 + side * 0.826, -0.799, z + 6.041),
            (x0, -0.799, z + 6.83),
            (x0, 2.115, z + 6.83),
            (x0 + side * 0.826, 2.115, z + 6.041),
        ]
        m.poly(face if side < 0 else face[::-1], SLATE, "tile")
    trim(m, x0, 0.835, z + 5.973, 1.741, 0.087, INK, 0.278)


def tackle_shop(m, z, q):
    # Cornice follows the low shop all the way round the broad splay.
    # The white oriel rises well behind it at the next change of direction.
    gold = (174, 135, 54)
    for j, (a, b) in enumerate(pairwise(q[:5])):
        span = frame(m, a, b)
        trim(m, 0, 0.108, z - 0.413, span + 0.013, 4.224, (212, 202, 165), 0.159)
        trim(m, 0, 0.164, z + 3.321, span + 0.167, 0.432, gold, 0.274)
        trim(m, 0, 0.188, z + 3.716, span + 0.174, 0.156, CREAM, 0.277)
        if j == 1:
            win(m, -0.763, z + 0.481, 3.233, 1.957, 2, 1, WHITE, 0.143)
            win(m, 1.431, z + 0.123, 0.951, 2.329, 1, 2, SLATE, 0.149)
            trim(m, -0.318, 0.193, z + 2.448, 4.638, 0.804, (32, 61, 117), 0.265)
            sign(m, "AL'S", -0.318, 0.209, z + 3.011, 1.446, 0.269, (222, 189, 99))
            sign(m, "BAIT & TACKLE", -0.318, 0.209, z + 2.676, 4.135, 0.203, WHITE)
        elif j == 0:
            win(m, 0, z + 0.493, span - 0.764, 1.953, 3, 1, WHITE, 0.142)
            trim(m, 0, 0.177, z + 2.476, span - 0.497, 0.754, (36, 63, 108), 0.236)
        m.angles.pop()
    span = frame(m, (-0.829, 1.185), (0.63, 1.191))
    trim(m, 0, 0.051, 20.88, span + 0.033, 2.942, WHITE, 0.179)
    win(m, 0, 21.237, span - 0.169, 2.243, 1, 2, WHITE, 0.083)
    trim(m, 0, 0.211, 23.602, span + 0.216, 0.141, INK, 0.316)
    m.angles.pop()
    frame(m, (-6.279, 4.842), (-3.113, 1.923))
    for x in (-1.031, 1.031):
        win(m, x, 21.285, 0.923, 1.937, 1, 2, CREAM, 0.181)
    m.angles.pop()


def bridge_market(m, w, z, q):
    """The photo from 45 confirms the steps, white jamb and lime band.
    The balance of the old shopfront is provisional."""
    left = -w / 2
    band = (123, 162, 74)
    sill = z - 0.566
    trim(m, 0, 0.089, z - 1.469, w - 0.031, 4.407, (87, 94, 98), 0.246)
    trim(m, 0, 0.218, z + 2.391, w - 0.036, 0.941, band, 0.276)
    trim(m, 0, 0.286, z + 3.288, w + 0.017, 0.145, WHITE, 0.315)
    for i in range(7):
        x = -7.883 + i * 2.859
        win(m, x, sill + 0.301, 2.642, 2.416, 2, 1, INK, 0.207)
        trim(m, x, 0.253, sill + 2.27, 2.708, 0.051, GREY)
        trim(m, x - 1.403, 0.265, z - 1.42, 0.187, 3.804, WHITE, 0.277)
    sign(m, "Co-operative", 0.281, 0.248, z + 2.867, 4.862, 0.491, WHITE)
    trim(m, left + 0.787, 0.176, z - 0.81, 1.411, 3.208, WHITE, 0.24)
    trim(m, left + 0.783, 0.226, z - 0.642, 0.988, 2.651, GREY, 0.092)
    trim(m, left + 0.781, 0.263, z + 1.176, 0.768, 0.329, (61, 111, 104))
    # Restrict treads and cheeks to the already occupied corner line.
    for j in range(3):
        trim(
            m,
            left + 0.786,
            0.362 - j * 0.067,
            z - 1.388,
            1.027,
            0.424 + j * 0.151,
            DARK,
            0.241,
        )
    trim(m, left + 0.788, 0.211, z - 0.612, 1.131, 0.057, SILL, 0.371)
    for x in (-7.022, -4.114, -1.278, 1.618, 4.341, 7.199):
        win(m, x, z + 3.779, 1.473, 1.249, 2, 1, WHITE)
    for a, b in pairwise(q[6:]):
        span = frame(m, a, b)
        trim(m, 0, 0.218, z + 2.384, span + 0.174, 0.942, band, 0.224)
        m.angles.pop()


def bridal_shop(m, w, z, h, q):
    """Older window display visible through 43a. No assumption that
    the current tenant retains the stock, fascia or the opening sequence."""
    floor = z - 0.415
    trim(m, 0, 0.098, z - 1.142, w - 0.029, 3.653, BRICK, 0.222, "brick")
    win(m, -4.075, floor + 0.032, 1.197, 2.214, 1, 1, WHITE)
    trim(m, -4.079, 0.188, floor + 1.398, 1.173, 0.842, CREAM)
    for j in range(3):
        x = -2.113 + j * 2.763
        win(m, x, floor + 0.511, 2.516, 1.811, 1, 1, WHITE, 0.203)
        trim(m, x, 0.238, floor + 1.911, 2.552, 0.062, WHITE)
        trim(m, x, 0.219, floor + 0.416, 2.639, 0.12, WHITE, 0.253)
    for x, c in [
        (-2.364, (43, 45, 74)),
        (-1.57, (65, 50, 72)),
        (0.552, (32, 65, 95)),
        (1.273, (58, 47, 70)),
        (3.5, (43, 48, 58)),
    ]:
        # Faceted display dresses on hangers, with fixed shades below
        # the pale transom. Do not transfer the subsequent tenant's name.
        pts = [
            (-0.267, 0.523),
            (0.267, 0.523),
            (0.087, 1.317),
            (0.202, 1.562),
            (0, 1.7),
            (-0.202, 1.562),
            (-0.087, 1.317),
        ]
        for a, b in pairwise(pts + [pts[0]]):
            m.poly(
                [
                    (x, -0.232, floor + 1.121),
                    (x + a[0], -0.232, floor + a[1]),
                    (x + b[0], -0.232, floor + b[1]),
                ],
                c,
                "paint",
            )
        trim(m, x, 0.242, floor + 1.645, 0.024, 0.258, GREY, 0.029)
    trim(m, 0, 0.184, floor + 2.429, w, 0.582, CREAM, 0.229)
    trim(m, 0, 0.279, floor + 2.89, w, 0.127, SLATE, 0.266)
    trim(m, 0, 0.194, floor + 3.235, w, 0.135, WHITE, 0.206)
    for x in (-3.719, -1.262, 1.247, 3.711):
        win(m, x, z + h - 2.441, 1.128, 1.645, 2, 2, WHITE)
        trim(m, x, 0.193, z + h - 0.726, 1.486, 0.159, WHITE, 0.211)
    for a, b in pairwise(q[1:4]):
        span = frame(m, a, b)
        if span < 2:
            win(m, 0, floor + 0.548, span - 0.195, 1.706, 1, 1, WHITE)
            trim(m, 0, 0.183, floor + 2.429, span + 0.149, 0.581, CREAM, 0.221)
        else:
            for x in (-2.278, 0, 2.278):
                win(m, x, z + h - 2.27, 1.112, 1.644, 2, 2, WHITE)
        m.angles.pop()


def parade(m, s, w, h, q):
    style = s["style"]
    z = s["ground"]
    dx = s["door"] * (w / 2 - 0.76)
    if s["number"] in ("6B", "8", "10"):
        return east_row(m, s, w, z)
    if s["number"] == "41":
        return utilities(m, w, z)
    if s["number"] == "16":
        return tackle_shop(m, z, q)
    if s["number"] in ("12", "14"):
        return takeaways(m, s, w, h)
    if s["number"] == "2":
        return bridal_shop(m, w, z, h, q)
    if style == "crafty":
        return crafty(m, s, w)
    if s["number"] in ("4", "6", "6B", "8"):
        east_parade(m, s, w, h)
        return
    if s["number"] == "69":
        north_corner(m, s, w, q)
        return
    if style == "kiosk":
        trim(m, 0, 0.089, z - 0.141, w - 0.04, 2.684, SLATE, 0.182)
        for i in range(19):
            panel(m, 0, 0.111, z + 0.092 + i * 0.125, w - 0.192, 0.045, GREY)
        trim(m, 0, 0.167, z + 2.521, w, 0.387, WHITE, 0.217)
        return
    if style == "coop":
        return bridge_market(m, w, z, q)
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
        road_return(m, s, w, q)
        return
    palette = {
        "potato": ((74, 79, 83), (219, 104, 43), "PERFECT SPUD"),
        "grameen": ((34, 23, 28), (145, 210, 84), "GRAMEEN SPICE"),
        "zeroink": (INK, WHITE, "ZERO INK"),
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
    if style == "grameen":
        framecol = INK
        dx = 0.619
    if style == "zeroink":
        framecol = SLATE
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
    if s["number"] == "55":
        sign(m, "The Bridge 55", 0, 0.232, z + 2.942, w - 0.452, 0.291, WHITE)
    if name:
        sign(m, name, 0, 0.176, z + 2.939, w - 0.418, 0.343, ink)
    if style == "workshop":
        sign(
            m, "SOUTHAMPTON SPECIAL PURPOSE", 0, 0.173, z + 3.16, w - 0.486, 0.112, ink
        )
    if style == "grameen":
        for a, b in ((-w / 2 + 0.047, dx - 0.536), (dx + 0.536, w / 2 - 0.043)):
            trim(m, (a + b) / 2, 0.171, z - 0.287, b - a, 0.731, BRICK, 0.196, "brick")
        trim(m, dx, 0.284, z + 0.071, 0.806, 0.234, INK, 0.191)
        for u in (-1, 1):
            for j in range(4):
                panel(
                    m,
                    u * (w * 0.462 - 0.093 * j),
                    0.174,
                    z + 2.768,
                    0.056,
                    0.239 - 0.039 * j,
                    (169 + 14 * j, 68 + 15 * j, 43),
                )
    if style == "potato":
        for u in np.linspace(-1.941, 1.941, 4):
            trim(m, u, 0.364, z + 3.292, 0.322, 0.078, INK, 0.363)
            trim(m, u, 0.228, z + 3.261, 0.041, 0.142, INK, 0.138)
        panel(m, -0.619, 0.242, z + 1.256, w - 1.813, 0.063, SLATE)
        trim(m, -0.541, 0.196, z - 0.144, w - 1.272, 0.594, (53, 36, 32), 0.182, "tile")
        for i in range(19):
            trim(
                m,
                -w / 2 + 0.163 + i * 0.182,
                0.208,
                z + 0.021,
                0.014,
                0.416,
                (109, 95, 87),
                0.033,
            )
        for i in range(3):
            trim(
                m,
                -0.545,
                0.211,
                z + 0.048 + i * 0.176,
                w - 1.283,
                0.012,
                (109, 95, 87),
                0.021,
            )
        trim(m, dx, 0.346, z + 0.037, 0.754, 0.444, GREY, 0.061)
        trim(m, dx, 0.397, z + 0.397, 0.291, 0.048, (173, 138, 89), 0.058)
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
        bow=style in ("vacant", "rshop", "zeroink"),
        apron=CREAM if style == "tattoo" else WHITE,
        solid=style == "laundry",
    )
    if style in ("gshop", "workshop", "potato", "tattoo", "grameen"):
        gable(
            m,
            0,
            0.766,
            z + h - 0.066,
            2.942,
            1.037,
            BRICK if style in ("workshop", "potato", "grameen") else WHITE,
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
    if n in (
        "34",
        "36",
        "42",
        "44",
        "54",
        "56",
        "70",
        "72",
        "80",
        "28",
        "63",
        "103",
        "107A",
        "73",
        "75",
        "79",
        "81",
        "83",
    ):
        corrected_house(m, s, w, h)
        return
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
    c = (213, 189, 180) if n == "107A" else PAINT[s["colour"]]
    role = "brick" if s["colour"] in ("red", "orange", "buff") else "paint"
    frame(m, s["a"], s["b"])
    if split >= t - 0.02:
        split = t + 0.025
    bounds = (x - 0.027, y - 0.006, r + 0.017, split)
    if n in ("2", "6B", "8", "10", "12", "14", "16", "41", "47-51"):
        if n == "41":
            p = sh.Polygon(
                np.round((np.asarray(STUDY[key]["solid_ring"]) - mid) @ ax, 3)
            )
        retail_roof(m, p, n, z, c, role)
        split = t + 0.091
    elif n in ("34", "36", "70", "72", "42", "44"):
        # The long axis is common to both halves. Intersect in this
        # common frame before returning to the individual front axes.
        group = {
            "34": ("36", "34"),
            "36": ("36", "34"),
            "42": ("44", "42"),
            "44": ("44", "42"),
            "70": ("72", "70"),
            "72": ("72", "70"),
        }
        a, b = group[n]
        plans = {r["design"]["number"]: r["design"] for r in STUDY.values()}
        full = {"a": plans[a]["a"], "b": plans[b]["b"]}
        span, centre, axes = locality(full)
        m.angles.pop()
        frame(m, full["a"], full["b"])
        pair_shape = sh.Polygon((outlines()[key] - centre) @ axes)
        clip = (-span / 2 - 0.337, -0.132, span / 2 + 0.338, 8.941)
        if n in ("42", "44"):
            zone(m, pair_shape, clip, z - 1.021, eave, ridge, c, role, 1)
        else:
            hipped(m, pair_shape, clip, z - 1.021, eave, ridge, c, role)
        zone(
            m,
            pair_shape,
            (-10, 8.941, 10, 19.23),
            z - 0.998,
            s["rear"],
            s["rear"],
            c,
            role,
            1,
        )
        split = t + 0.048
        m.angles.pop()
        frame(m, s["a"], s["b"])
    elif n == "82":
        # The shared ridge reaches the No. 84 boundary. The return has a
        # transverse pitch down from the party wall of the narrower wing.
        hipped(
            m,
            p,
            (-9.114, -0.201, w / 2 + 0.161, 8.331),
            z - 1.061,
            eave,
            ridge,
            c,
            role,
        )
        zone(
            m,
            p,
            (-6.041, 8.331, 0.976, t + 0.201),
            z - 1.184,
            z + 5.341,
            z + 6.658,
            c,
            role,
            0,
        )
        split = t + 0.021
    elif n == "83":
        # EA 2024 resolves a narrow 24.3 m side wing well below the
        # terrace. Clip it from the two-storey shell at the old corner.
        annex = p.intersection(sh.box(2.304, -1, 7.211, 13))
        zone(
            m,
            annex,
            (2.303, -0.043, 6.225, 11.127),
            z - 1.05,
            24.211,
            24.557,
            c,
            role,
            0,
        )
        p = p.difference(annex)
        zone(m, p, bounds, z - 0.917, eave, ridge, c, role, 1)
    elif n == "53":
        # Separate the flat-topped rear return from the pitched main span.
        # Keep the entrance step and rails on the building side of the
        # generated carriageway. Only the ground-floor doorway is recessed.
        from west_gate import prism

        centre = (q[0] + q[1]) / 2
        along = (q[1] - q[0]) / np.linalg.norm(q[1] - q[0])
        normal = np.array([-along[1], along[0]])
        recess = sh.Polygon(
            [
                centre + u * along + v * normal
                for u, v in ((-0.73, -0.3), (1.391, -0.3), (1.391, 0.79), (-0.73, 0.79))
            ]
        )
        prism(m, p.difference(recess), z - 1.061, z + 2.688, c, role, roof=None)
        m.poly(
            [
                (*point, z + 2.661)
                for point in list(
                    sh.orient_polygons(p.intersection(recess)).exterior.coords
                )[-2::-1]
            ],
            WHITE,
            "paint",
        )
        front = p.intersection(sh.box(-11, -0.1, 5, 9.041))
        zone(m, front, (-11, -0.04, 5, 9.075), z + 2.661, eave, ridge, c, role, 1)
        middle = p.intersection(sh.box(-11, 9.041, 5, 14.513))
        zone(
            m,
            middle,
            (-8.031, 9.011, -1.056, 14.557),
            z + 2.661,
            23.615,
            24.581,
            c,
            role,
            0,
        )
        zone(m, p, (-10, 14.513, 1, 22.137), z + 2.661, 23.292, 23.292, c, role, 1)
        split = t + 0.041
    elif n == "35":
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
    if n == "16":
        pass
    elif n == "35":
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
        if n == "72":
            u = -1.273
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
    elif n in ("42", "44", "63", "73", "75", "79", "81", "83", "103", "107A", "80"):
        frontage_boundary(m, s)
    elif n not in ("62", "82"):
        garden(m, s)
    if n == "28":
        from city_manor import shrub

        for i in range(6):
            shrub(
                m,
                -1.938 + i * 0.406,
                2.409,
                z + 0.085,
                0.477,
                2.238 + 0.194 * np.cos(i),
            )
    if n == "91":
        from city_manor import shrub

        for x0, d0, r0, h0 in (
            (-1.656, 1.793, 0.76, 2.825),
            (-0.814, 1.577, 0.63, 3.757),
            (-1.181, 1.821, 0.687, 3.226),
        ):
            shrub(m, x0, d0, z - 0.43, r0, h0)
    if n not in ("8", "10", "16", "41") and style not in ("flat", "kiosk", "coop"):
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
