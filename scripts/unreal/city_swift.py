"""Swift Road, Swift Hollow and the reassigned Church Road east terrace. Each design entry fixes a street orientation,
survey roof break, ridge, eave, rear return and observed or inferred detailing.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from old_high import arch
from port_canal import trim
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/swift.json").read_bytes())
KEYS = REPLACE = set(STUDY)
BRICK = (154, 71, 49)
RED = (171, 86, 54)
SILL = (218, 208, 182)
WHITE = (229, 226, 214)
INK = (39, 39, 41)
DARK = (55, 49, 48)
GREY = (114, 111, 105)
LEAF = (70, 91, 43)
SLATE = (69, 72, 73)
OAK = (154, 120, 81)
CREAM = (222, 206, 163)
LIGHT = (88, 101, 109)
COLOURS = {
    "white": (218, 216, 204),
    "red": BRICK,
    "buff": (194, 156, 106),
    "pale": (222, 209, 179),
    "blue": (156, 187, 204),
    "grey": (121, 116, 111),
    "slate": (175, 178, 183),
    "orange": (179, 92, 57),
}

# Observed mortared or picketed boundaries, kept off shared driveway throats.
FENCES = {
    "70A",
    "70B",
    "70C",
    "70D",
    "9",
    "11",
    "13",
    "19",
    "21",
    "23",
    "25",
    "27",
    "35",
    "37",
    "49",
    "55",
    "57",
    "61",
    "63",
    "65",
    "69",
    "71",
    "75",
    "83",
    "89",
    "91",
    "99",
    "H14",
    "H16",
    "80",
    "92",
    "6",
    "10",
    "12",
    "14",
    "16",
}


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def locality(s):
    a, b = np.array(s["a"]), np.array(s["b"])
    w = np.linalg.norm(b - a)
    d = (b - a) / w
    return w, (a + b) * 0.5, np.column_stack([d, [-d[1], d[0]]])


def wall(s, w):
    if s["number"] in ("70A", "70B", "70C", "70D"):
        return -s["door"] * 1.319, 2.562, 2.478
    span = w * 0.551
    return (
        -s["door"] * w * 0.174,
        span,
        1.695 if s["number"] in ("9", "11", "13") else 2.091,
    )


def blockers():
    obstacles = []
    for item in STUDY.values():
        s = survey_detail(item["design"])
        if s["style"] == "church":
            w, mid, axes = locality(s)
            # Include the porch or canted plinth without blocking a door.
            centre = -s["door"] * 0.711
            left, right = (
                (-1.846, 1.846)
                if s["number"] == "4"
                else (centre - 0.528, centre + 0.528)
            )
            for xf in np.linspace(left, right, int((right - left) / 0.31) + 2):
                for yf in (-0.21, -0.652):
                    obstacles.append([*(mid + axes @ [xf, yf]), 0.238])
            for kind, x, b, d in church_road_yard(s):
                if kind in ("wall", "picket"):
                    for u in np.linspace(x - b / 2, x + b / 2, int(b / 0.28) + 1):
                        obstacles.append([*(mid + axes @ [u, -d]), 0.2])
                else:
                    obstacles.append([*(mid + axes @ [x, -d]), b])
            continue
        if s["number"] not in FENCES:
            continue
        w, mid, axes = locality(s)
        x, span, d = wall(s, w)
        for q in np.linspace(x - span / 2, x + span / 2, int(span / 0.322) + 2):
            obstacles.append([*(mid + axes @ np.array([q, -d])), 0.225])
    return obstacles


def front(m, s, w, z):
    n = s["number"]
    x, span, d = wall(s, w)
    if n in {"9", "23", "25", "63", "71", "89", "99", "80"}:
        colour = (
            (193, 215, 197)
            if n == "23"
            else OAK
            if n in {"63", "71", "99", "80"}
            else WHITE
        )
        for h in (z + 0.198, z + 0.652):
            trim(m, x, d, h, span, 0.067, colour, 0.061)
        for u in np.linspace(x - span * 0.5, x + span * 0.5, round(span / 0.151)):
            trim(m, u, d + 0.051, z - 0.238, 0.076, 0.972, colour, 0.059)
            m.poly(
                [
                    (u - 0.038, -d - 0.054, z + 0.733),
                    (u + 0.038, -d - 0.054, z + 0.733),
                    (u, -d - 0.054, z + 0.799),
                ],
                colour,
                "paint",
            )
    else:
        colour = WHITE if n in ("19", "55", "61", "83", "H16") else BRICK
        trim(
            m,
            x,
            d + 0.108,
            z - 0.571,
            span,
            1.093,
            colour,
            0.217,
            "brick" if colour == BRICK else "paint",
        )
        trim(m, x, d + 0.128, z + 0.513, span + 0.105, 0.062, SILL, 0.261)
        for u in (x - span / 2, x + span / 2):
            trim(
                m,
                u,
                d + 0.148,
                z - 0.533,
                0.229,
                1.251,
                colour,
                0.289,
                "brick" if colour == BRICK else "paint",
            )
            trim(m, u, d + 0.179, z + 0.692, 0.309, 0.084, SILL, 0.327)
        if n in {"21", "19", "14", "H14", "92"}:
            # The hedge abuts the low wall without blocking the gate.
            for j in range(7):
                trim(
                    m,
                    x + (j - 3) * span * 0.114,
                    d - 0.14,
                    z + 0.051,
                    span * 0.141,
                    0.895 + (j % 3) * 0.051,
                    LEAF,
                    0.419,
                    "plain",
                )


def rooflet(m, x, z, w, d, rise, c):
    # Thin verge and sloped tile canopy.
    rect = [
        (x - w / 2, -d, z),
        (x + w / 2, -d, z),
        (x + w / 2, 0.02, z + rise),
        (x - w / 2, 0.02, z + rise),
    ]
    trim(m, x, d + 0.036, z - 0.078, w + 0.06, 0.108, WHITE, 0.122)
    m.poly(rect, c, "tile")
    m.poly([(a, b, h - 0.048) for a, b, h in reversed(rect)], DARK, "plain")
    for sign in [-1, 1]:
        a = x + sign * w / 2
        m.poly([(a, -d, z), (a, 0.01, z), (a, 0.01, z + rise)], c, "plain")


def triangle(m, x, d, z, w, h, c):
    for scale, col, depth in [(1, WHITE, d), (0.838, c, d + 0.02)]:
        m.poly(
            [
                (x - scale * w / 2, -depth, z),
                (x + scale * w / 2, -depth, z),
                (x, -depth, z + h * scale),
            ],
            col,
            "paint",
        )
    # Narrow ridge line and dark reveal under the verge.
    trim(m, x, d + 0.074, z - 0.073, w, 0.088, WHITE, 0.211)


def entrance(m, x, z, w, c, curved=True):
    trim(m, x, 0.074, z - 0.137, w + 0.173, 2.268, DARK, 0.126)
    trim(m, x, 0.102, z - 0.016, w, 2.038, c, 0.073)
    for u in (-0.213, 0.213):
        panel(
            m, x + u * w, 0.121, z + 0.183, w * 0.307, 0.557, c if c != WHITE else SILL
        )
        panel(m, x + u * w, 0.123, z + 1.118, w * 0.311, 0.734, LIGHT, "glass")
    trim(m, x, 0.157, z + 0.874, 0.249, 0.039, INK, 0.077)
    trim(m, x + 0.376 * w, 0.168, z + 0.978, 0.044, 0.115, SILL, 0.092)
    if curved:
        arch(m, x, z + 2.104, w + 0.072, 0.373, 0.112, WHITE, DARK, 0.125)
        for sign in [-1, 1]:
            trim(
                m,
                x + sign * (w * 0.5 + 0.104),
                0.147,
                z - 0.024,
                0.134,
                2.121,
                WHITE,
                0.172,
            )
    trim(m, x, 0.318, z - 0.241, w + 0.116, 0.246, GREY, 0.339)


def single(m, x, z, w, d, rows=2, cols=2):
    win(m, x, z, w, 1.281, cols, rows, WHITE, d)
    trim(m, x, d + 0.051, z + 1.347, w + 0.218, 0.088, SILL, 0.183)


def bay(m, x, z, w, style, h, colour, door):
    tall = style in ("double", "gable", "paired")
    depth = 0.587 if tall else 0.447
    # Angled Welsh-slate cheeks end in projecting lower and upper sills.
    factor = 0.246 if style in ("square", "diamond") else 0.31
    outline = [
        (x - w * 0.5, 0.026),
        (x - w * factor, -depth),
        (x + w * factor, -depth),
        (x + w * 0.5, 0.026),
    ]
    for j, (a, b) in enumerate(pairwise(outline)):
        span = frame(m, a, b)
        trim(
            m,
            0,
            0.041,
            z - 0.42,
            span + 0.024,
            h + 0.392 if tall else 2.927,
            colour,
            0.067,
            "brick" if colour == BRICK else "paint",
        )
        if style == "paired":
            trim(m, 0, 0.058, z + 2.462, span, 1.033, (97, 65, 53), 0.059, "tile")
        for floor in range(2 if tall else 1):
            base = z + 0.81 + floor * (h - 3.027)
            win(
                m,
                0,
                base,
                max(0.242, span - 0.177),
                1.479,
                2 if j == 1 else 1,
                2,
                WHITE,
                0.124,
            )
            trim(m, 0, 0.163, base + 1.527, span + 0.021, 0.098, SILL, 0.201)
        m.angles.pop()
    # Dark cap and thin eaves follow the facet sides.
    top = z + (h if tall else 2.541)
    m.poly([(a, b, top + 0.018) for a, b in outline], SLATE, "plain")
    if style in ("gable", "paired"):
        triangle(m, x, depth + 0.121, top, w + 0.089, 0.786, BRICK)
        for side in (-1, 1):
            outer = x + side * w * 0.5
            m.poly(
                [
                    (outer, -depth, top),
                    (x, -depth, top + 0.721),
                    (x, 0.784, top + 0.721),
                    (outer, 0.784, top),
                ],
                SLATE,
                "tile",
            )
    elif style == "double":
        rooflet(m, x, top, w + 0.101, 0.786, 0.532, SLATE)
    else:
        rooflet(m, x, top, w + 0.127, 0.641, 0.349, BRICK if style == "bay" else GREY)


def heritage(m, s, w, h):
    n = s["number"]
    style = s["style"]
    hand = s["door"]
    z = s["ground"]
    col = COLOURS[s["colour"]]
    if n in {"15", "27", "31A", "31B", "35A", "39", "57", "69"}:
        lower_cottages(m, s, w, h)
        return
    if n in ("84", "86"):
        # The broad, shallow bays meet a level fascia. The brickwork rises
        # above the lower glazing on the east half only.
        c = CREAM if n == "84" else BRICK
        role = "paint" if n == "84" else "brick"
        trim(m, 0, 0.474, z - 0.291, 3.297, h + 0.236, c, 0.51, role)
        if n == "86":
            trim(m, 0, 0.486, z + h - 2.056, 3.303, 2.036, CREAM, 0.123)
        for dz in (0.893, h - 1.788):
            win(m, 0, z + dz, 3.014, 1.388, 3, 2, WHITE, 0.539)
            trim(m, 0, 0.67, z + dz - 0.106, 3.224, 0.115, WHITE, 0.321)
        trim(m, 0, 0.75, z + h - 0.13, 3.618, 0.137, WHITE, 0.842)
        trim(m, 0, 0.289, z + h - 0.036, w, 0.104, WHITE, 0.342)
        if n == "84":
            m.angles.append((0, w / 2 + 0.755, 0.38))
            trim(m, 0, 0.014, z - 0.425, 1.475, 2.819, BRICK, 2.358, "brick")
            entrance(m, 0, z, 0.912, (127, 80, 58), True)
            m.poly(
                [
                    (-0.747, -0.023, z + 2.387),
                    (0.751, -0.023, z + 2.387),
                    (-0.747, -0.023, z + 3.161),
                ],
                BRICK,
                "brick",
            )
            m.poly(
                [
                    (-0.783, -0.24, z + 3.214),
                    (0.862, -0.24, z + 2.381),
                    (0.862, 2.332, z + 2.381),
                    (-0.783, 2.332, z + 3.214),
                ],
                DARK,
                "tile",
            )
            m.angles.pop()
        return
    if n == "81":
        # The street-side opening occupies the left side of the wider plot.
        m.angles.append((0, 1.247, 0))
        w -= 2.494
    dx = w * 0.302 * hand
    x = -hand * w * 0.154
    pale = n in ("11", "25", "61", "65", "83", "10", "14", "89")
    door = WHITE if pale else (34, 63, 61) if n in ("31", "25", "9") else INK
    if n == "11":
        door = (127, 174, 177)
    curved = style in ("plain", "diamond", "bay", "paired", "square", "passage") or (
        style == "gable" and n not in ("35A", "37")
    )
    entrance(m, dx, z, min(0.946, w * 0.207), door, curved)
    top = z + h - 1.971
    wide = min(2.702, w * 0.519)
    if style in ("double", "gable", "bay", "diamond", "square", "paired"):
        baycol = WHITE if n in ("31", "29", "75", "80") else col
        bay(m, x, z, wide, style, h - 0.16, baycol, door)
        if n == "29":
            trim(m, x, 0.654, z + 2.657, wide * 0.603, 0.638, BRICK, 0.108, "brick")
        if style == "double" and n == "80":
            rooflet(m, dx, z + 2.33, 1.562, 0.638, 0.409, BRICK)
    else:
        single(m, x, z + 0.886, wide * 0.852, 0.158, cols=3)
        if style in ("long", "rough"):
            rooflet(
                m,
                0,
                z + 2.562,
                w - 0.111,
                0.693,
                0.278,
                SLATE if style == "rough" else BRICK,
            )
            if style == "rough":
                for sign in (-1, 1):
                    trim(
                        m,
                        x + sign * wide * 0.491,
                        0.137,
                        z + 0.782,
                        0.214,
                        1.472,
                        SILL,
                        0.121,
                    )
    if style not in ("double", "gable", "paired"):
        single(m, x, top, min(w * 0.331, 1.483), 0.141, 2, 1 if w < 4.641 else 2)
    if (
        n
        in (
            "19",
            "25",
            "33",
            "35A",
            "31A",
            "31B",
            "76",
            "78",
            "80",
            "82",
            "92",
            "39",
            "84",
            "86",
            "88",
            "90",
        )
        or w > 5.872
    ):
        single(m, dx, top, min(1.062, w * 0.206), 0.139, 1, 1)
    if style == "diamond" or n in (
        "7",
        "21",
        "59",
        "61",
        "63",
        "65",
        "67",
        "69",
        "71",
        "73",
        "75",
        "77",
        "79",
        "81",
        "83",
        "87",
        "89",
        "91",
        "33",
        "35",
    ):
        belt = z + 2.987
        trim(m, 0, 0.083, belt, w, 0.111, CREAM, 0.101)
        if style == "diamond":
            for u in [x - 0.904, x + 0.904]:
                for scale, c, d in ((0.209, CREAM, 0.144), (0.087, BRICK, 0.155)):
                    b = top + 0.8
                    m.poly(
                        [
                            (u - scale, -d, b),
                            (u, -d, b - scale),
                            (u + scale, -d, b),
                            (u, -d, b + scale),
                        ],
                        c,
                        "paint",
                    )
        for j in range(int(w / 0.295)):
            panel(
                m, -w / 2 + 0.121 + j * 0.295, 0.09, belt + 0.024, 0.128, 0.069, BRICK
            )
    if n in ("6", "10", "12", "14", "16", "29", "31", "49", "47", "78"):
        for j in range(10):
            trim(
                m,
                hand * (w / 2 - 0.116),
                0.069,
                z + 0.311 + j * 0.503,
                0.213,
                0.174,
                CREAM,
                0.082,
            )
    if n == "7":
        trim(m, 0, 0.109, z + 3.284, w, 0.081, SILL, 0.151)
        trim(m, 0, 0.109, z + 5.278, w, 0.087, SILL, 0.151)
    if style == "paired":
        single(m, dx, z + h - 1.667, 1.026, 0.141)
        # Tile-hung spandrels below the upper bay.
        for j in range(7):
            panel(
                m,
                x,
                0.669,
                z + 2.499 + j * 0.099,
                wide * 0.608,
                0.092,
                (87 + j % 2 * 10, 63, 51),
                "tile",
            )
    if n in ("70C", "70E", "70A"):
        top = s["ridge"]
        u = -w * 0.451
        m.box(u, s["split"] * 0.48, top - 1.333, 0.717, 0.749, 2.414, BRICK, "brick")
        m.box(u, s["split"] * 0.48, top + 1.051, 0.792, 0.883, 0.136, SILL, "paint")
        for side in (-1, 1):
            m.box(
                u,
                s["split"] * 0.48 + side * 0.184,
                top + 1.152,
                0.191,
                0.191,
                0.327,
                BRICK,
                "brick",
            )
    if n == "78":
        trim(m, x, 0.665, z + 2.456, wide * 0.603, 0.752, BRICK, 0.114, "tile")
    if n == "81":
        m.angles.pop()
        trim(m, -2.492, 0.094, z + 2.813, 2.427, 0.109, SILL, 0.153)
        single(m, -2.492, top, 1.263, 0.14, 2, 1)
    elif n in FENCES:
        front(m, s, w, z)


def hollow(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    side = s["door"]
    x = side * w * 0.193
    if n in ("H1", "H2"):
        trim(m, -1.476, 0.147, z - 0.078, 2.472, 2.293, WHITE, 0.173)
        for j in range(10):
            panel(m, -1.476, 0.159, z + 0.19 * j, 2.458, 0.035, GREY)
        x = 0.479
        single(m, 2.131, z + 0.927, 0.937, 0.122)
    else:
        single(m, -x, z + 0.918, min(1.601, w * 0.301), 0.141)
    entrance(m, x, z, 0.846, WHITE if side < 0 or n in ("H14", "H16") else INK, False)
    if n in ("H13", "H14", "H15", "H16"):
        # Projecting eaves, storm canopy cheeks and downpipes.
        lip = 0.138 if n in ("H13", "H16") else 0.063
        for sign in (-1, 1):
            trim(
                m,
                x + sign * 0.742,
                0.676,
                z - 0.263,
                0.124,
                2.579,
                BRICK,
                0.754,
                "brick",
            )
        trim(m, x, 0.822, z + 2.217, 1.777, 0.134, WHITE, 0.173)
        trim(m, 0, 0.247, z + h - 0.195, w, 0.123, WHITE, 0.316)
        trim(m, -0.387, 0.155, z - 0.107, 0.086, h + 0.172, WHITE, 0.155)
        m.poly(
            [
                (-w / 2, -0.153, z + h),
                (w / 2, -0.153, z + h),
                (w / 2, -0.153, z + h + lip * w),
            ],
            BRICK,
            "brick",
        )
        m.poly(
            [
                (-w / 2, -0.189, z + h),
                (w / 2, -0.189, z + h + lip * w),
                (w / 2, -0.189, z + h + lip * w + 0.083),
                (-w / 2, -0.189, z + h + 0.083),
            ],
            SLATE,
            "paint",
        )
    rooflet(m, x, z + 2.274, 1.73 if not n in ("H1", "H2") else w, 0.827, 0.343, SLATE)
    for a in (-1, 1):
        single(m, a * w * 0.209, z + h - 1.687, min(1.279, w * 0.247), 0.121)
    if n in FENCES:
        front(m, s, w, z)


def villa(m, s, w, h):
    z = s["ground"]
    n = s["number"]
    care = n == "115"
    entrance(m, 0, z, 1.223, INK, True)
    if care:
        trim(m, 0, 0.111, z + 3.801, w, 0.167, (200, 190, 173), 0.164)
        win(m, 0, z + h - 1.039, 1.007, 0.526, 2, 1, WHITE, 0.156)
        for u in (-w * 0.289, w * 0.289):
            for level in (1.043, h - 2.393):
                win(m, u, z + level, 1.308, 1.786, 3, 4, WHITE, 0.141)
        for sign in (-1, 1):
            trim(m, sign * 1.156, 0.288, z + 2.071, 0.232, 0.422, DARK, 0.218)
            for j in range(3):
                trim(
                    m,
                    sign * (1.369 + j * 0.151),
                    1.107,
                    z - 0.221,
                    0.041,
                    3.334,
                    DARK,
                    0.054,
                )
            for b in (z + 0.519, z + 2.317):
                trim(m, sign * 1.546, 1.114, b, 0.422, 0.056, DARK, 0.066)
        rooflet(m, 0, z + 3.071, 3.886, 1.384, 0.206, GREY)
    else:
        if w > 8:
            center = -w * 0.25
            trim(
                m, center, 0.228, z - 0.686, w * 0.336, h + 0.793, BRICK, 0.718, "brick"
            )
            m.angles.append((0, center, -0.24))
            bay(m, 0, z, 2.79, "bay", h, WHITE, INK)
            single(m, 0, z + h - 2.116, 1.416, 0.174, 2)
            triangle(m, 0, 0.276, z + h, w * 0.357, 1.708, BRICK)
            m.angles.pop()

            single(m, w * 0.255, z + 1.016, 2.287, 0.184)
            single(m, w * 0.255, z + h - 2.113, 1.473, 0.181)
            rooflet(m, w * 0.163, z + 2.661, w * 0.613, 0.876, 0.256, GREY)
        else:
            for x in (-1.49, 1.49):
                single(m, x, z + 1.004, 1.129, 0.18)
                single(m, x, z + h - 2.111, 1.183, 0.182)
            rooflet(m, 0, z + 2.577, 2.321, 0.927, 0.456, SLATE)
    if n == "117":
        for x, y in [(6.17, 1.389), (-6.927, 3.708)]:
            for t in (1.056, h - 2.221):
                win(m, x, z + t, 2.17, 1.47, 3, 2, WHITE, -y + 0.437)


def survey_detail(s):
    # Paired bays on the uphill south side meet in the middle. The doors
    # sit outside the bay pair when approached from across the road.
    n = s["number"]
    if s["style"] == "paired" or n in ("25", "74", "76"):
        return dict(s, door=-s["door"])
    if n == "82":
        return dict(s, colour="pale")
    return s


def lower_cottages(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    x = -w * 0.148
    if n == "27":
        # The diagonally boarded, pale blue door is flanked by two side lights.
        trim(m, 1.187, 0.393, z - 0.329, 2.092, 2.929, WHITE, 0.437)
        trim(m, 1.187, 0.478, z + 2.513, 2.219, 0.098, GREY, 0.56)
        for j in range(3):
            u = 1.18 + (j - 1) * 0.631
            if j == 1:
                trim(m, u, 0.425, z + 0.017, 0.598, 2.227, (77, 135, 157), 0.063)
                for k in range(6):
                    panel(
                        m, u - 0.263 + k * 0.107, 0.433, z + 0.039, 0.021, 2.121, GREY
                    )
            else:
                win(m, u, z + 0.207, 0.516, 1.991, 1, 2, WHITE, 0.492)
        x = -1.207
        bay(m, x, z, 2.128, "bay", h, SILL, INK)
        single(m, x, z + h - 1.925, 1.112, 0.157, 2, 1)
        return
    if n == "15":
        entrance(m, 1.422, z, 0.873, WHITE, True)
        win(m, x, z + 1.134, 1.475, 1.193, 3, 2, WHITE, 0.17)
        trim(m, x, 0.291, z + 2.428, 1.916, 0.143, INK, 0.313)
        win(m, -0.3, z + h - 2.047, 2.768, 1.58, 4, 2, WHITE, 0.149)
        # A narrower stair light shares the taller parapet.
        win(m, 1.708, z + h - 2.047, 0.526, 1.58, 1, 2, WHITE, 0.154)
        trim(m, 0, 0.212, z + h - 0.295, w, 0.129, WHITE, 0.231)
        return
    if n == "35A":
        # Full forward gable and broad, pale canted bay. Side access stays
        # beyond the bay rather than drawing an extra door on this face.
        w -= 0.398
        m.angles.append((0, 0.199, 0))
        bay(m, 0, z, w * 0.836, "double", h - 0.233, (194, 178, 140), INK)
        triangle(m, 0, 0.782, z + h - 0.069, w + 0.069, 1.598, CREAM)
        for side in (-1, 1):
            sidepts = [
                (side * w * 0.5, -0.792, z + h - 0.021),
                (0, -0.792, z + h + 1.439),
                (0, 1.832, z + h + 1.439),
                (side * w * 0.5, 1.832, z + h - 0.021),
            ]
            m.poly(sidepts if side == -1 else sidepts[::-1], DARK, "tile")
        m.angles.pop()
        return
    if n == "39":
        win(m, x, z + 0.994, 1.276, 1.528, 2, 2, WHITE, 0.159)
        single(m, x, z + h - 1.985, 1.316, 0.169, 2, 2)
        entrance(m, w * 0.318, z, 0.897, INK, False)
        return
    if n == "57":
        entrance(m, w * 0.321, z, 0.951, WHITE, False)
        trim(m, x, 0.476, z - 0.131, 2.431, 2.717, BRICK, 0.512, "brick")
        win(m, x, z + 0.881, 2.029, 1.347, 3, 2, WHITE, 0.552)
        rooflet(m, x, z + 2.527, 2.561, 0.731, 0.176, DARK)
        single(m, x, z + h - 1.943, 1.389, 0.125)
        return
    if n == "69":
        trim(m, 0, 0.051, z - 0.226, w, 2.957, CREAM, 0.071)
        trim(m, x, 0.137, z - 0.241, 2.131, 1.144, BRICK, 0.174, "brick")
        trim(m, x, 0.087, z + 0.651, 2.131, 1.782, WHITE, 0.142)
        win(m, x, z + 0.902, 1.782, 1.213, 3, 1, WHITE, 0.196)
        m.angles.append((0, 0, -0.103))
        entrance(m, w * 0.291, z, 0.911, INK, False)
        m.angles.pop()
        rooflet(m, 0, z + 2.479, w, 0.746, 0.347, DARK)
        single(m, x, z + h - 1.794, 1.285, 0.144, 2, 1)
        front(m, s, w, z)
        xx, span, d = wall(s, w)
        trim(m, xx, d + 0.155, z - 0.451, span, 0.984, WHITE, 0.086)
        for i in range(7):
            panel(m, xx + (i - 3) * span / 7, d + 0.163, z + 0.296, 0.154, 0.126, GREY)
        return
    # The roughcast pair has a short plinth and a single upstairs window
    # per half. Horizontal shutter slats flank the white joinery.
    hand = s["door"]
    x = -hand * 0.354
    trim(m, 0, 0.044, z - 0.613, w, 1.394, BRICK, 0.089, "brick")
    for level, width in ((0.847, 1.953 if n == "31A" else 2.426), (h - 1.874, 1.973)):
        win(m, x, z + level, width, 1.471, 3, 2, WHITE, 0.161)
        for side in (-1, 1):
            u = x + side * (width / 2 + 0.224)
            for j in range(10):
                trim(
                    m,
                    u,
                    0.194,
                    z + level + 0.019 + j * 0.143,
                    0.294,
                    0.109,
                    SILL,
                    0.131,
                )
    if n == "31A":
        entrance(m, -w * 0.389, z, 0.722, INK, False)


def end_villa(m, w, z, h):
    # Align to both independently surveyed facade segments. The centre
    # porch used to intersect the foremost corner of the west projection.
    edge = 0.062
    mid = (w * 0.5 + edge) / 2
    trim(m, -w * 0.25, 0.747, z - 0.489, w * 0.502, h + 0.55, BRICK, 0.993, "brick")
    m.angles.append((0, -w * 0.25, -0.756))
    bay(m, 0, z, 3.162, "bay", h, WHITE, INK)
    win(m, 0, z + h - 2.233, 1.746, 1.669, 2, 2, WHITE, 0.151)
    arch(m, 0, z + h - 0.572, 1.738, 0.249, 0.195, WHITE, SLATE, 0.143)
    triangle(m, 0, 0.251, z + h - 0.04, w * 0.519, 2.169, BRICK)
    for side in (-1, 1):
        points = [
            (side * w * 0.259, -0.296, z + h - 0.04),
            (0, -0.296, z + h + 2.127),
            (0, 3.31, z + h + 2.127),
            (side * w * 0.259, 3.31, z + h - 0.04),
        ]
        m.poly(points if side == -1 else points[::-1], SLATE, "tile")
    m.angles.pop()
    trim(m, mid, 0.111, z - 0.47, w * 0.497, h + 0.506, BRICK, 0.71, "brick")
    m.angles.append((0, mid, -0.149))
    entrance(m, -2.077, z, 1.339, INK, False)
    for a in (-3.044, -1.101):
        win(m, a, z + 0.167, 0.33, 2.074, 1, 3, WHITE, 0.154)
    for a in (-2.001, 1.597):
        win(m, a, z + h - 2.373, 1.427, 1.739, 2, 2, WHITE, 0.154)
    win(m, 1.56, z + 0.417, 2.873, 1.889, 3, 2, WHITE, 0.177)
    rooflet(m, 0, z + 2.735, w * 0.511, 1.19, 0.347, GREY)
    m.angles.pop()


def side_hip(m, site, bounds, z, eave, ridge, colour, role, n, w):
    # Four clipped roof planes. The rear projection of number 80 is
    # narrower than the front wall and should not move the street ridge.
    lo, a, hi, b = bounds
    left = -w / 2
    right = w / 2
    if n == "92":
        cut = right - 0.017
        annexe = site.intersection(sh.box(cut, 1.625, hi, b))
        if not annexe.is_empty:
            zone(m, annexe, annexe.bounds, z, z + 3.648, z + 3.648, BRICK)
            trim(m, right + 1.183, -1.493, z + 0.811, 2.116, 2.074, INK, 0.213)
            for j in range(8):
                panel(
                    m, right + 1.183, -1.475, z + 0.924 + j * 0.225, 2.051, 0.02, GREY
                )
            trim(m, right + 1.188, -1.333, z + 3.532, 2.701, 0.142, DARK, 0.672)
        site = site.intersection(sh.box(lo, a, cut, b))
    main = site.intersection(sh.box(lo, a, hi, b))
    zone(m, main, bounds, z, eave, eave, colour, role)
    d = (b - a) / 2
    mid = a + d
    c = w * 0.179
    # Eave line overhang, then triangular hips and two trapezoids.
    for side in (-1, 1):
        u = left - 0.164 if side < 0 else right + 0.164
        tri = [
            (u, a - 0.263, eave + 0.022),
            (side * c, mid, ridge),
            (u, b + 0.149, eave + 0.022),
        ]
        m.poly(tri if side < 0 else tri[::-1], SLATE, "tile")
    for side, x in [(-1, a - 0.263), (1, b + 0.149)]:
        roof = [
            (left - 0.164, x, eave + 0.022),
            (right + 0.164, x, eave + 0.022),
            (c, mid, ridge),
            (-c, mid, ridge),
        ]
        m.poly(roof if side < 0 else roof[::-1], BRICK if n == "80" else SLATE, "tile")


def width_steps(m, s, w, h):
    # Recessed entrance between the original gabled wing and later
    # two-bay brick extension, facing north.
    z = s["ground"]
    m.angles.append((0, 0, -0.12))
    trim(m, -3.007, 0.577, z - 0.578, 5.162, h + 0.592, BRICK, 1.192, "brick")
    trim(m, 0.821, 0.152, z - 0.561, 2.493, h + 0.563, BRICK, 1.032, "brick")
    trim(m, 3.856, 0.218, z - 0.584, 3.446, h + 0.613, BRICK, 1.099, "brick")
    m.angles.append((0, -3.035, -0.626))
    bay(m, 0, z, 3.06, "gable", h - 0.194, BRICK, INK)
    m.angles.pop()
    m.angles.append((0, 0.736, -0.18))
    entrance(m, 0, z, 1.141, WHITE, True)
    single(m, 0, z + h - 2.123, 0.978, 0.149)
    m.angles.pop()
    for x in (3.161, 4.654):
        for t in (1.029, h - 2.103):
            single(m, x, z + t, 1.017, 0.36, 2, 1)
    trim(m, 3.873, 0.423, z + h - 0.185, 3.646, 0.167, WHITE, 0.391)
    m.angles.pop()


def modern(m, s, w, h):
    z = s["ground"]
    n = s["number"]
    x = -s["door"] * w * 0.148
    entrance(m, s["door"] * w * 0.306, z, 0.914, INK, False)
    trim(m, x, 0.363, z - 0.299, 2.773, h + 0.412, BRICK, 0.529, "brick")
    triangle(m, x, 0.437, z + h, 2.921, 0.921, BRICK)
    for t in (0.738, h - 1.946):
        for u in (-0.537, 0.537):
            win(m, x + u, z + t, 0.718, 1.413, 1, 2, WHITE, 0.511)
        trim(m, x, 0.581, z + t + 1.423, 2.267, 0.146, CREAM, 0.238)
    single(m, s["door"] * w * 0.306, z + h - 1.917, 0.676, 0.179, 1, 1)
    if n in FENCES:
        front(m, s, w, z)


def fitted_zone(m, p, bounds, z, eave, ridge, c, role):
    if p.is_empty or p.area < 0.022:
        return
    zone(m, p, bounds, z, eave, ridge, c, role, 1)


def longitudinal_hip(m, site, bounds, base, s, colour, mat):
    """Fit the short depthwise ridge at 80 and 82 from the 2024 sections."""
    n = s["number"]
    if n == "80":
        x, r, b, peak, lo, hi = -3.318, 3.314, 8.428, 0.317, 3.199, 5.421
        side = (164, 77, 51)
    else:
        x, r, b, peak, lo, hi = -3.106, 3.118, 8.389, 0.344, 2.949, 5.434
        side = (129, 83, 57)
    eave, ridge = s["eave"], s["ridge"]
    p = np.array(site.exterior.coords)
    if n == "80":
        body = sh.Polygon(np.vstack((p[:3], p[5:])))
        tail = sh.Polygon(p[2:6])
    else:
        t = (p[3, 1] - p[0, 1]) / (p[1, 1] - p[0, 1])
        q = p[0] + t * (p[1] - p[0])
        body = sh.Polygon(np.vstack((p[0], q, p[3:])))
        tail = sh.Polygon(np.vstack((q, p[1:4])))
    zone(m, body, bounds, base, eave, eave, colour, mat)
    a = (x, -0.197, eave)
    c = (r, -0.197, eave)
    d = (r, b, eave)
    e = (x, b, eave)
    p = (peak, lo, ridge)
    q = (peak, hi, ridge)
    for f in ((a, c, p), (c, d, q, p), (d, e, q), (e, a, p, q)):
        m.poly(list(f), side, "tile")
    m.box(
        peak, (lo + hi) / 2, ridge - 0.049, 0.168, hi - lo + 0.124, 0.108, side, "tile"
    )
    for u in (x, r):
        m.box(u, b / 2 - 0.1, eave - 0.093, 0.094, b + 0.214, 0.127, WHITE, "paint")
    m.box(0, b, eave - 0.086, r - x, 0.108, 0.127, WHITE, "paint")
    # A separately surveyed service return, kept inside its own plan.
    ux = 0 if n == "80" else 1.658
    top = s["ground"] + (3.026 if n == "80" else 4.041)
    cut = (b - 0.09 + tail.bounds[3]) / 2
    from west_gate import prism

    prism(m, tail, base, top, colour, mat, axis=0, ridge=ux, rise=0.287, roof=side)
    if n == "82":
        frame(m, (3.01, b - 0.16), (-3.02, b - 0.16))
        win(m, -1.433, s["ground"] + 4.101, 0.881, 1.169, 1, 2, WHITE, 0.181)
        win(m, 1.164, s["ground"] + 4.106, 1.623, 1.174, 2, 2, WHITE, 0.181)
        m.angles.pop()
    m.box(ux, cut, top - 0.082, 0.112, tail.bounds[3] - b + 0.11, 0.126, side, "tile")


def shared_hip(m, site, bounds, base, s, colour, mat, w):
    """72/74. The two halves meet at the same ridge height."""
    party = 1 if s["number"] == "74" else -1
    eave, ridge = s["eave"], s["ridge"]
    zone(m, site, bounds, base, eave, eave, colour, mat)
    end = -party * (w * 0.5 + 0.124)
    centre = party * (w * 0.5 + 0.012)
    a = (end, -0.162, eave)
    b = (centre, -0.162, eave)
    c = (centre, 12.728, eave)
    d = (end, 12.728, eave)
    p = (centre, 5.663, ridge)
    q = (centre, 7.696, ridge)
    for f in ([a, b, p], [a, p, q, d], [q, c, d]):
        m.poly(f if party == 1 else f[::-1], (101, 74, 61), "tile")
    m.box(end, 6.27, eave - 0.087, 0.119, 12.909, 0.129, WHITE, "paint")
    if party == 1:
        m.box(centre, 6.675, ridge - 0.092, 0.134, 2.11, 0.133, (116, 78, 65), "tile")


def sloping_porch(m, s, w, h):
    """13 to 15 Swift Hollow. The brick slope of the old screen was artificial."""
    n = s["number"]
    z = s["ground"]
    left = -w * 0.5 + (0.349 if n == "H14" else 0)
    right = w * 0.5 - (0.588 if n == "H13" else 0)
    door = right - (1.479 if n == "H13" else 1.344)
    drain = right - 0.198 if n == "H13" else door - 0.843
    upper = (
        [(left + 1.389, 1.224), (right - 1.389, 1.246)]
        if n == "H13"
        else [(left + 1.059, 1.037), (right - 1.122, 0.837)]
    )
    for x, span in upper:
        win(m, x, z + h - 1.615, span, 1.178, 2, 1, WHITE, 0.118)
        if n == "H15":
            trim(m, x, 0.292, z + h - 1.867, span * 0.75, 0.163, (79, 74, 55), 0.302)
            trim(
                m,
                x,
                0.305,
                z + h - 1.716,
                span * 0.747,
                0.146,
                (95, 119, 58),
                0.285,
                "plain",
            )
    low = left + 1.048 if n != "H13" else left + 1.32
    win(m, low, z + 0.951, 1.11 if n != "H13" else 1.394, 1.299, 2, 1, WHITE, 0.143)
    panel(m, low + 0.266, 0.152, z + 1.751, 0.518, 0.057, WHITE)
    entrance(m, door, z, 0.863, WHITE, False)
    panel(m, door, 0.127, z + 0.853, 0.651, 1.044, (94, 124, 134), "glass")
    for dx in (-0.151, 0, 0.151):
        panel(m, door + dx, 0.132, z + 0.891, 0.018, 0.99, (105, 139, 150))
    if n == "H13":
        win(m, door + 0.779, z + 0.309, 0.482, 1.681, 1, 2, WHITE, 0.136)
    else:
        trim(m, door + 0.523, 0.147, z - 0.142, 0.173, 2.391, DARK, 0.137)
        panel(m, right - 0.315, 0.079, z + 0.617, 0.411, 0.535, WHITE)
    d = 1.168 if n == "H13" else 0.942
    upperx = door + 0.228
    rooflet(
        m, upperx, z + 2.329, 2.177 if n == "H13" else 1.986, d, 0.445, (122, 86, 61)
    )
    trim(
        m,
        drain,
        0.187,
        z - 0.173,
        0.103,
        h + 0.122,
        WHITE if n != "H13" else DARK,
        0.137,
    )
    trim(m, upperx, d + 0.05, z + 2.242, 2.063, 0.095, SILL, 0.104)
    for sign in (-1, 1):
        x = upperx + sign * 0.854
        m.poly(
            [(x, -0.09, z + 1.617), (x, -d + 0.114, z + 2.249), (x, -0.09, z + 2.249)],
            WHITE,
            "paint",
        )
        trim(m, x, 0.099, z + 1.611, 0.11, 0.664, WHITE, 0.112)
    if n in FENCES:
        front(m, s, w, z)


def coated_bay(m, x, z, w, h, panelled):
    """Canted sash faces with colour changes on all three facets."""
    poly = [
        (x - w / 2, 0),
        (x - w * 0.334, -0.572),
        (x + w * 0.334, -0.572),
        (x + w / 2, 0),
    ]
    for j, (a, b) in enumerate(pairwise(poly)):
        span = frame(m, a, b)
        tint = (161, 77, 60) if panelled else WHITE
        trim(m, 0, 0.038, z - 0.504, span + 0.017, h + 0.467, WHITE, 0.061)
        trim(
            m,
            0,
            0.049,
            z - 0.508,
            span + 0.021,
            1.204,
            tint,
            0.068,
            "brick" if panelled else "paint",
        )
        courses = 9 if panelled else 7
        for v in range(courses):
            base = z + 2.259
            dy = (h - 4.024) / courses
            trim(
                m,
                0,
                0.056,
                base + v * dy,
                span + 0.016,
                dy - 0.013,
                tint,
                0.089,
                "tile" if panelled else "paint",
            )
        for vh in (z + 0.796, z + h - 1.731):
            win(
                m,
                0,
                vh,
                max(0.25, span - 0.119),
                1.331,
                3 if j == 1 else 1,
                1,
                WHITE,
                0.129,
            )
            panel(m, 0, 0.136, vh + 1.027, span - 0.108, 0.054, WHITE)
            trim(
                m,
                0,
                0.184,
                vh - 0.18,
                span + 0.06,
                0.091,
                WHITE if panelled else (167, 182, 129),
                0.194,
            )
        m.angles.pop()
    top = z + h - 0.029
    m.poly([(a, b, top) for a, b in poly], (161, 153, 140), "plain")
    if panelled:
        triangle(m, x, 0.667, z + h - 0.211, w + 0.286, 1.16, (211, 213, 205))
        for i in range(7):
            panel(
                m,
                x,
                0.69,
                z + h - 0.121 + i * 0.123,
                w * (0.813 - i * 0.112),
                0.022,
                SILL,
            )
        for side in (-1, 1):
            pts = [
                (x + side * (w / 2 + 0.116), -0.708, z + h - 0.207),
                (x, -0.708, z + h + 0.953),
                (x, 1.914, z + h + 0.953),
                (x + side * (w / 2 + 0.116), 1.914, z + h - 0.207),
            ]
            m.poly(pts if side < 0 else pts[::-1], (105, 77, 61), "tile")
    else:
        trim(m, x, 0.787, z + h - 0.183, w + 0.079, 0.147, WHITE, 0.839)


def revisited(m, s, w, h):
    n = s["number"]
    z = s["ground"]
    if n == "80":
        x = -1.755
        coated_bay(m, 1.024, z, 2.907, h, False)
        entrance(m, x, z, 0.972, (142, 178, 128), False)
        panel(m, x, 0.137, z + 0.987, 0.763, 0.803, (157, 166, 135), "glass")
        rooflet(m, x, z + 2.386, 1.744, 0.839, 0.604, (148, 77, 51))
        win(m, x, z + h - 1.725, 1.281, 1.196, 2, 1, WHITE, 0.108)
        trim(m, x, 0.161, z + h - 1.854, 1.512, 0.083, (168, 178, 125), 0.153)
        for u in (x - 0.992, x + 0.992, 2.763):
            for x0 in (u - 0.113, u + 0.113):
                trim(m, x0, 0.078, z + 0.157, 0.034, 1.984, (114, 92, 65), 0.056)
            for dz in np.arange(0.211, 2.11, 0.241):
                panel(m, u, 0.087, z + dz, 0.358, 0.026, (102, 92, 66))
        trim(m, 0, 0.302, z + h - 0.134, w + 0.194, 0.086, (173, 179, 127), 0.291)
        front(m, s, w, z)
        return
    if n == "74":
        trim(m, 0, 0.036, z - 0.458, w, 3.196, BRICK, 0.053, "brick")
        coated_bay(m, -0.876, z, 2.818, h, True)
        entrance(m, 1.614, z, 0.992, WHITE, True)
        single(m, 1.646, z + h - 1.962, 1.021, 0.125)
        m.angles.append((-np.pi / 2, -w / 2, 4.87))
        trim(m, 0, 0.021, z - 0.356, 8.365, 3.127, BRICK, 0.067, "brick")
        trim(m, 0, 0.358, z + 2.782, 3.16, 2.362, WHITE, 0.41)
        win(m, 0, z + 3.21, 2.121, 1.471, 3, 2, WHITE, 0.421)
        m.angles.pop()
        return
    if n == "23":
        dx = 1.448
        entrance(m, dx, z, 1.011, (56, 51, 49))
        panel(m, dx, 0.132, z + 1.718, 0.887, 0.248, (173, 177, 148), "glass")
        bay(m, -0.661, z, 2.756, "bay", h - 0.17, WHITE, DARK)
        win(m, -0.67, z + h - 2.174, 1.348, 1.659, 2, 1, WHITE, 0.13)
        panel(m, -0.67, 0.151, z + h - 0.939, 1.3, 0.046, WHITE)
        front(m, s, w, z)
        return
    if n == "31A":
        trim(m, 0, 0.051, z - 0.621, w, 1.412, BRICK, 0.076, "brick")
        win(m, -0.035, z + h - 1.803, 1.889, 1.255, 3, 1, WHITE, 0.139)
        panel(m, -0.035, 0.149, z + h - 0.813, 1.881, 0.052, WHITE)
        entrance(m, -1.732, z, 0.755, SLATE, False)
        trim(m, 0.058, 0.444, z + 0.664, 2.336, 1.796, WHITE, 0.511)
        win(m, 0.058, z + 0.836, 2.127, 1.395, 3, 1, WHITE, 0.522)
        panel(m, 0.058, 0.541, z + 1.907, 2.093, 0.066, WHITE)
        trim(m, 0.058, 0.558, z + 2.412, 2.566, 0.173, DARK, 0.597)
        rooflet(m, -1.783, z + 2.251, 1.112, 0.617, 0.184, SLATE)
        return
    if n == "57":
        trim(m, 0, 0.498, z - 0.321, w - 0.046, 3.081, BRICK, 0.539, "brick")
        win(m, -0.522, z + 1.011, 2.127, 1.427, 2, 2, WHITE, 0.571)
        m.angles.append((0, 1.349, -0.469))
        entrance(m, 0, z, 0.946, WHITE, False)
        m.angles.pop()
        trim(m, 0, 0.697, z + 2.681, w + 0.011, 0.128, SLATE, 0.733)
        trim(m, 0, 0.701, z + 2.609, w + 0.031, 0.089, WHITE, 0.714)
        win(m, -0.524, z + h - 1.912, 1.349, 1.443, 1, 2, WHITE, 0.129)
        front(m, s, w, z)
        return
    if n in ("77", "79", "91"):
        hand = s["door"]
        x = -hand * 0.757
        dx = hand * 1.295
        entrance(m, dx, z, 0.96, WHITE if n != "79" else DARK, n == "91")
        win(m, x, z + 0.841, 1.937, 1.371, 3 if n != "91" else 2, 1, WHITE, 0.122)
        panel(m, x, 0.146, z + 1.876, 1.941, 0.05, WHITE)
        win(
            m,
            x,
            z + h - 1.944,
            1.558 if n == "91" else 1.337,
            1.392,
            2 if n == "91" else 1,
            1,
            WHITE,
            0.129,
        )
        panel(m, x, 0.154, z + h - 0.889, 1.326, 0.043, WHITE)
        if n == "91":
            trim(m, 0, 0.08, z + 2.945, w, 0.133, CREAM, 0.098)
            for j in range(13):
                panel(m, -1.903 + j * 0.309, 0.096, z + 2.976, 0.119, 0.055, BRICK)
            front(m, s, w, z)
        else:
            rooflet(m, 0, z + 2.397, w - 0.061, 0.811, 0.45, (137, 77, 57))
            trim(m, 0, 0.876, z + 2.251, w - 0.055, 0.154, WHITE, 0.196)
            for u in (-1.84, 1.842):
                m.poly(
                    [
                        (u, -0.043, z + 1.662),
                        (u, -0.745, z + 2.279),
                        (u, -0.043, z + 2.297),
                    ],
                    WHITE,
                    "paint",
                )
            if n == "79":
                trim(m, w * 0.474, 0.179, z - 0.11, 0.11, h + 0.064, WHITE, 0.141)
                trim(m, w * 0.474, 0.209, z + h - 0.382, 0.199, 0.176, SILL, 0.168)
        return
    raise ValueError(n)


def hollow_arm(m, key, s):
    """Low links cross plot lines. Clip each body in the shared No 2 frame."""
    from west_gate import prism

    datum = STUDY["way/809622048"]["design"]
    _, mid, axes = locality(datum)
    frame(m, datum["a"], datum["b"])
    site = sh.Polygon(
        (np.array(STUDY[key].get("solid_ring", outlines()[key])) - mid) @ axes
    )
    n = s["arm"]
    z = s["ground"]
    colour = (173, 82, 56)
    tile = (124, 78, 61)
    if n == 1:
        tall = site.intersection(sh.box(-12, 1.422, -4.093, 12))
        ridge, rise = 5.901, 0.588
    elif n in (2, 3):
        tall = site.intersection(sh.box(-1.44, 0.0, 6.656, 11))
        ridge, rise = 4.391, 0.585
    else:
        tall = site.intersection(
            sh.box(10.205, 1.07, 18, 11).union(sh.box(14.06, 0.1, 18, 2))
        )
        ridge, rise = 5.032, 0.589
    tall = sh.set_precision(tall, 0.001)
    low = sh.set_precision(site, 0.001).difference(tall)
    prism(m, tall, z - 0.65, s["ridge"], colour, "brick", 1, ridge, rise, tile)
    north = n <= 2
    prism(
        m,
        low.intersection(sh.box(-12, -2, 19, 6.47)),
        z - 0.65,
        15.323 if north else 14.703,
        RED,
        "brick",
        1,
        2.94 if north else 3.035,
        0.581 if north else 0.596,
        tile,
    )
    prism(
        m,
        low.intersection(sh.box(-12, 6.47, 19, 12)),
        z - 0.65,
        13.2 if north else 12.61,
        RED,
        "brick",
        roof=SLATE,
    )

    def light(x, h, w, d, p=2, height=1.033):
        win(m, x, h, w, height, p, 1, WHITE, d)
        panel(m, x, d + 0.005, h + height * 0.748, w, 0.043, WHITE)

    def shutter(x, z, w, d, c):
        trim(m, x, d, z - 0.204, w + 0.114, 2.317, DARK, 0.151)
        panel(m, x, d + 0.011, z - 0.106, w, 2.134, c)
        for a in range(1, 9):
            panel(
                m,
                x,
                d + 0.019,
                z - 0.106 + a * 0.231,
                w,
                0.015,
                tuple(max(1, q - 35) for q in c),
            )
        trim(m, x, d + 0.046, z + 1.009, 0.132, 0.037, INK, 0.044)

    def doorway(x, d, h, c):
        trim(m, x, d, h - 0.048, 0.972, 2.22, INK, 0.163)
        trim(m, x, d + 0.025, h, 0.9, 2.122, c, 0.073)
        panel(m, x, d + 0.045, h + 0.861, 0.653, 1.128, LIGHT, "glass")
        for a in (-0.109, 0.109):
            panel(m, x + a, d + 0.054, h + 0.861, 0.022, 1.128, c)
        for a in range(1, 4):
            panel(m, x, d + 0.056, h + 0.861 + 0.282 * a, 0.653, 0.021, c)
        trim(m, x - 0.348, d + 0.09, h + 0.92, 0.057, 0.148, OAK, 0.069)
        trim(m, x, d + 0.376, h - 0.291, 1.083, 0.292, GREY, 0.426)

    if n == 1:
        light(-8.624, 14.516, 1.218, -1.264)
        light(-6.43, 14.516, 1.92, -1.271, 3)
        light(-7.352, 12.184, 0.873, -1.28, 1)
        doorway(-9.476, -1.283, 11.225, WHITE)
        shutter(-5.312, 11.107, 2.212, 0.287, WHITE)
        trim(m, -4.019, 0.451, 10.525, 0.286, 2.844, RED, 0.593, "brick")
        trim(m, -7.46, -1.234, 16.128, 6.622, 0.141, WHITE, 0.275)
        trim(m, -5.318, 0.366, 13.322, 2.482, 0.149, WHITE, 0.451)
    elif n in (2, 3):
        left = n == 2
        if left:
            shutter(-2.603, 10.629, 2.184, 0.401, (49, 71, 129))
            trim(m, -2.699, 0.438, 13.264, 2.738, 0.128, WHITE, 0.545)
            trim(m, 1.181, 0.129, 10.486, 0.061, 5.137, WHITE, 0.099)
        for x in (-0.51, 1.69) if left else (3.312, 5.412):
            light(x, 14.035, 1.046, 0.129 if left else 0.067)
        trim(
            m,
            0.463 if left else 4.472,
            0.173,
            15.491,
            3.811 if left else 4.297,
            0.132,
            WHITE,
            0.226,
        )
        trim(
            m,
            0.463 if left else 4.472,
            0.211,
            15.591,
            3.811 if left else 4.297,
            0.065,
            DARK,
            0.124,
        )
        light(
            1.778 if left else 3.179, 11.822 if left else 11.71, 0.845, 0.126, 1, 0.944
        )
        h = 10.791 if left else 10.695
        doorway(-0.035 if left else 5.482, 0.118 if left else 0.058, h, WHITE)
        rooflet(
            m,
            -0.359 if left else 5.513,
            h + 2.269,
            2.211 if left else 2.31,
            0.827,
            0.335,
            tile,
        )
        trim(
            m,
            -1.054 if left else 6.194,
            0.761,
            z - 0.417,
            0.741,
            2.819,
            RED,
            0.881,
            "brick",
        )
        if not left:
            trim(m, 4.612, 0.607, h - 0.207, 0.073, 2.501, DARK, 0.074)
            trim(m, 4.392, 0.129, 10.394, 0.064, 5.131, DARK, 0.174)
            shutter(8.117, 10.379, 2.365, 0.471, WHITE)
            trim(m, 8.037, 0.522, 12.595, 2.525, 0.128, WHITE, 0.742)
    else:
        light(11.832, 13.437, 1.794, -0.961, 3, 1.139)
        light(15.412, 13.437, 1.284, -0.078, 2, 1.139)
        trim(m, 12.115, -0.863, 15.261, 3.979, 0.145, DARK, 0.282)
        trim(m, 15.437, -0.032, 14.821, 2.779, 0.138, DARK, 0.312)
        trim(m, 10.11, 0.418, 10.116, 1.042, 2.403, RED, 0.726, "brick")
        trim(m, 10.092, 0.454, 10.159, 0.871, 2.181, (155, 103, 80), 0.132)
        for x in np.arange(9.735, 10.52, 0.106):
            panel(m, x, 0.464, 10.192, 0.014, 2.101, (126, 83, 65))
        trim(m, 10.417, 0.51, 11.145, 0.081, 0.076, INK, 0.072)
        trim(m, 11.667, 0.513, 12.595, 4.847, 0.128, WHITE, 0.811)
        light(11.919, 11.27, 1.777, 0.032, 3)
        light(15.573, 11.385, 1.228, -0.068)
        doorway(13.557, 0.073, 10.36, (159, 196, 184))
        trim(m, 14.222, 0.037, 10.183, 0.064, 4.702, DARK, 0.329)
        # Continue the shallow linked tiled plane across the boarded store.
        m.poly(
            [
                (10.188, -0.468, 12.65),
                (14.065, -0.468, 12.65),
                (14.065, 0.278, 13.095),
                (10.188, 0.278, 13.095),
            ],
            tile,
            "tile",
        )
    m.angles.pop()
    if n == 1:
        north_hollow_garden(m, s)
        return
    edge = np.argmin(np.diff((outlines()[key] - mid) @ axes, axis=0)[:, 0])
    a, b = outlines()[key][edge : edge + 2]
    width = frame(m, a, b)
    for x in (-width * 0.214, width * 0.214):
        light(x, z + 0.955, 1.212, 0.135)
        light(x, z + 3.124, 1.164, 0.135)
    m.angles.pop()


def swift_bend(m, key, s):
    """Nos 86-90, looking uphill from Swift Gardens."""
    from west_gate import prism

    n = s["number"]
    z, e, ridge = s["ground"], s["eave"], s["ridge"]
    w, mid, axes = locality(s)
    frame(m, s["a"], s["b"])
    site = sh.Polygon((outlines()[key] - mid) @ axes)
    b = s["split"]
    front = site.intersection(sh.box(-5, -1, 5, b))
    back = site.intersection(sh.box(-5, b, 5, 17))
    wall = WHITE if n == "86" else (211, 195, 158) if n == "88" else (168, 77, 49)
    tile = (101, 74, 65) if n != "88" else (141, 85, 60)
    zone(
        m,
        front,
        (-5, -1, 5, b + 0.01),
        z - 0.57,
        e,
        e,
        wall,
        "brick" if n == "90" else "paint",
    )
    # The rear ranges drop to a single storey, separately fitted to the cloud.
    if n == "86":
        prism(
            m,
            back,
            z - 0.57,
            s["rear"],
            RED,
            "brick",
            axis=1,
            ridge=b + 0.018,
            rise=0.481,
            roof=tile,
        )
    else:
        prism(m, back, z - 0.57, s["rear"], RED, "brick", roof=SLATE)
    end = -w * 0.5 - 0.17
    party = w * 0.5 + (0.008 if n == "86" else 0.169)
    a = (end, -0.168, e)
    b1 = (party, -0.168, e)
    c = (party, b + 0.148, e)
    d = (end, b + 0.148, e)
    peak, lo, hi = {
        "86": (2.437, 4.925, 5.398),
        "88": (0.247, 2.654, 7.263),
        "90": (0.772, 3.551, 6.016),
    }[n]
    p = (peak, lo, ridge)
    q = (peak, hi, ridge)
    for tri in ([a, b1, p], [b1, c, q, p], [c, d, q], [d, a, p, q]):
        m.poly(tri, tile, "tile")
    m.box(
        peak, (lo + hi) * 0.5, ridge - 0.041, 0.132, hi - lo + 0.09, 0.111, tile, "tile"
    )
    trim(m, 0, 0.192, e - 0.129, w + 0.25, 0.138, WHITE, 0.271)
    trim(m, 0, 0.251, e + 0.007, w + 0.285, 0.062, DARK, 0.148)
    for x in (end, party):
        if n == "86" and x > 0:
            continue
        m.box(x, b * 0.5, e - 0.118, 0.098, b + 0.372, 0.136, WHITE, "paint")

    def chimney(x, y, z):
        m.box(x, y, z, 0.599, 0.748, 1.733, BRICK, "brick")
        m.box(x, y, z + 1.724, 0.752, 0.816, 0.104, (161, 139, 115), "paint")
        for t in (-0.164, 0.164):
            m.box(x, y + t, z + 1.809, 0.201, 0.221, 0.261, (142, 74, 56), "brick")

    if n == "86":
        trim(m, 0, 0.039, z - 0.472, w, 3.114, RED, 0.084, "brick")
        chimney(2.212, 3.927, 24.261)
        trim(m, end + 0.274, 0.132, z - 0.307, 0.082, e - z + 0.301, WHITE, 0.149)
        # Side entrance separated from the street-facing red hanging tiles.
        frame(m, (-2.542, 9.243), (-2.542, 0.15))
        entrance(m, 0.461, z + 0.078, 0.938, WHITE, False)
        win(m, -1.638, z + 3.722, 0.642, 0.842, 2, 1, WHITE)
        m.angles.pop()
    if n == "88":
        trim(m, 0, 0.043, z - 0.439, w, 1.047, BRICK, 0.106, "brick")
        for sign in (-1, 1):
            for row in range(16):
                width = 0.342 if row % 2 else 0.503
                trim(
                    m,
                    sign * (w * 0.5 - width * 0.5),
                    0.049,
                    z + 0.583 + row * 0.302,
                    width,
                    0.299,
                    RED,
                    0.198,
                    "brick",
                )
        chimney(2.182, 2.967, 22.284)
        frame(m, (2.613, 0.041), (2.613, 9.836))
        entrance(m, -0.619, z + 0.023, 0.893, (100, 79, 57), False)
        win(m, 0.536, z + 3.479, 0.657, 0.961, 1, 1, WHITE)
        m.angles.pop()
    if n == "90":
        doorway = -1.891
        trim(m, doorway, 0.076, z - 0.317, 1.097, 2.52, DARK, 0.092)
        entrance(m, doorway, z - 0.122, 0.857, (59, 66, 64), False)
        arch(m, doorway, z + 2.081, 1.08, 0.49, 0.186, (164, 82, 52), DARK, 0.159)
        win(m, doorway, e - 1.617, 0.896, 1.25, 2, 1, WHITE, 0.154)
    # Separate mid-floor treatments: tile hanging, roughcast and pale boards.
    x = {"86": -0.128, "88": -0.063, "90": 1.089}[n]
    span = {"86": 2.782, "88": 2.938, "90": 2.779}[n]
    depth = 0.365 if n == "88" else 0.509
    bl = x - span * 0.5
    br = x + span * 0.5
    outline = [(bl, 0), (bl + 0.494, -depth), (br - 0.494, -depth), (br, 0)]
    finish = {"86": (145, 69, 53), "88": (217, 204, 167), "90": (163, 123, 83)}[n]
    for idx, (a, b2) in enumerate(pairwise(outline)):
        width = frame(m, a, b2)
        trim(m, 0, 0.017, z - 0.403, width + 0.027, e - z + 0.403, finish, 0.062)
        trim(m, 0, 0.049, z - 0.359, width + 0.047, 1.069, RED, 0.069, "brick")
        if n != "88":
            for j in range(11):
                h = (e - z - 4.027) / 11
                trim(
                    m,
                    0,
                    0.068,
                    z + 2.203 + h * j,
                    width + 0.062,
                    h - 0.008,
                    finish,
                    0.061,
                    "tile",
                )
        for h in (z + 0.783, e - 1.691):
            widthlight = width - 0.117
            win(m, 0, h, widthlight, 1.31, 1, 1, WHITE, 0.121)
            panel(m, 0, 0.132, h + 1.012, widthlight, 0.057, WHITE)
            if idx == 1:
                panel(m, 0, 0.134, h + 1.022, 0.053, 0.285, WHITE)
        m.angles.pop()
    m.poly([(*q0, e) for q0 in outline], SLATE, "tile")
    if n != "90":
        trim(m, x, depth + 0.081, e - 0.114, span - 0.787, 0.112, WHITE, 0.243)
    if n == "90":
        # Ridge above the projecting bay dies into the front pitch.
        triangle(m, x, 0.623, e - 0.102, 3.641, 1.609, (223, 220, 211))
        prism(
            m,
            sh.box(x - 1.743, -0.575, x + 1.743, 3.426),
            e - 0.193,
            e + 1.525,
            WHITE,
            "paint",
            axis=0,
            ridge=x,
            rise=0.91,
            roof=tile,
        )
    m.angles.pop()
    ring = outlines()[key]
    j = np.diff((ring - mid) @ axes, axis=0)[:, 0].argmin()
    width = frame(m, *ring[j : j + 2])
    win(m, 0, z + 0.943, min(1.561, width * 0.642), 1.161, 2, 1, WHITE)
    m.angles.pop()
    # The first floor returns to the main back wall.
    frame(m, mid + axes @ [w * 0.5, s["split"]], mid + axes @ [-w * 0.5, s["split"]])
    for off in (-1.102, 1.102):
        win(m, off, e - 1.874, 1.251, 1.25, 2, 1, WHITE)
    m.angles.pop()


def terrace_insets(m, s):
    """Details visible across both adjoining views in the sale galleries."""
    z = s["ground"]
    if s["number"] == "17":
        blue = (37, 53, 101)
        trim(m, -0.684, 0.089, z + 3.467, 1.347, 1.822, blue, 0.112)
        win(m, -0.684, z + 3.633, 0.905, 1.311, 1, 1, WHITE, 0.213)
        panel(m, -0.684, 0.224, z + 4.697, 0.918, 0.041, WHITE)
        for x in (-1.273, -0.093):
            trim(m, x, 0.176, z + 3.478, 0.097, 1.743, blue, 0.093)
        trim(m, -0.682, 0.239, z + 3.443, 1.34, 0.106, blue, 0.189)
        trim(m, -0.667, 0.65, z - 0.421, 2.493, 2.805, WHITE, 0.685)
        win(m, -0.667, z + 0.794, 2.214, 1.412, 2, 1, WHITE, 0.746)
        panel(m, -0.667, 0.755, z + 1.924, 2.212, 0.079, WHITE)
        rooflet(m, -0.671, z + 2.369, 2.736, 0.854, 0.436, (94, 68, 55))
        entrance(m, 1.438, z + 0.079, 0.895, WHITE, False)
        arch(m, 1.438, z + 2.041, 0.984, 0.473, 0.185, WHITE, (83, 83, 82))
        for sign in (-1, 1):
            trim(m, 1.438 + sign * 0.533, 0.205, z - 0.137, 0.116, 2.202, blue, 0.212)
        trim(m, 1.453, 0.209, z + 2.057, 1.15, 0.074, blue, 0.134)
    else:
        trim(m, -0.733, 0.553, z - 0.472, 2.556, 2.829, WHITE, 0.601)
        win(m, -0.733, z + 0.698, 2.412, 1.525, 3, 1, WHITE, 0.672)
        panel(m, -0.733, 0.681, z + 1.913, 2.399, 0.058, WHITE)
        win(m, -0.743, z + 3.6, 1.336, 1.412, 1, 2, WHITE, 0.131)
        rooflet(m, -0.046, z + 2.423, 4.222, 0.81, 0.324, (137, 84, 54))
        entrance(m, 1.287, z + 0.166, 0.974, (60, 49, 44), False)
        arch(m, 1.287, z + 2.151, 1.006, 0.193, 0.171, WHITE, DARK, 0.08)
        for col in (-1, 0, 1):
            for row in (0, 1):
                panel(
                    m,
                    1.287 + col * 0.218,
                    0.141,
                    z + 1.27 + row * 0.277,
                    0.178,
                    0.223,
                    (113, 123, 128),
                    "glass",
                )
        trim(m, 0.545, 0.138, z + 1.519, 0.092, 0.45, DARK, 0.191)
        trim(m, 0.535, 0.147, z + 1.014, 0.313, 0.152, (99, 70, 55), 0.15)
        trim(m, 1.998, 0.744, z - 0.447, 0.082, 2.877, (81, 53, 44), 0.82)


def seventy_end(m, key, s):
    """Clip only the exposed flank. Preserve the shared wall with No 70E."""
    from west_gate import prism

    _, mid, axes = locality(s)
    frame(m, s["a"], s["b"])
    site = sh.Polygon((np.array(STUDY[key]["solid_ring"]) - mid) @ axes)
    z = s["ground"]
    e = s["eave"]
    ridge = s["ridge"]
    prism(m, site, z - 0.587, e, RED, "brick", roof=None)
    # Match the existing roof profile along the party wall.
    j = 2.712
    a = (-1.412, -0.112, e)
    b = (j, -0.112, e)
    c = (j, 11.627, e)
    d = (-1.412, 11.627, e)
    p = (j, 5.775, ridge)
    for face in ([a, b, p], [p, c, d], [d, a, p]):
        m.poly(face, SLATE, "tile")
    trim(m, 0.675, 0.198, e - 0.123, 4.101, 0.143, WHITE, 0.242)
    trim(m, 0.674, 0.244, e - 0.017, 4.127, 0.067, DARK, 0.133)
    x = -0.504
    entrance(m, x, z + 0.071, 0.975, (62, 57, 54), False)
    trim(m, x, 0.083, z - 0.079, 1.378, 2.244, (65, 52, 44), 0.111)
    arch(m, x, z + 2.101, 1.375, 0.555, 0.191, (173, 88, 58), DARK, 0.141)
    win(m, x, z + 3.583, 0.919, 1.288, 2, 1, WHITE, 0.128)
    coated_bay(m, 1.494, z, 2.048, e - z, True)
    for j in range(10):
        trim(
            m,
            1.494,
            0.671,
            z + 2.211 + j * 0.15,
            1.427,
            0.143,
            (114, 76, 65),
            0.239,
            "tile",
        )
    trim(m, 1.494, 0.685, e - 0.093, 2.337, 0.105, WHITE, 0.275)
    for row in range(8):
        trim(
            m,
            1.494,
            0.691,
            e + 0.014 + 0.107 * row,
            2.022 - 0.238 * row,
            0.103,
            (127, 56, 42),
            0.142,
        )
    m.angles.pop()


def corner_houses(m, key, s):
    """Two ends with independent roof axes and lower returns."""
    from west_gate import prism

    _, mid, axes = locality(s)
    frame(m, s["a"], s["b"])
    site = sh.Polygon((outlines()[key] - mid) @ axes)
    z = s["ground"]
    if s["number"] == "2":
        # Short cross ridge, then return to the narrow party-side tail.
        front = site.intersection(sh.box(-4, -1, 4, 7.741))
        prism(m, front, z - 0.714, 16.712, BRICK, "brick", roof=SLATE)
        l, r = -2.161, 2.379
        p = (0.115, 3.676, 18.741)
        a, b, c, d = (
            (l, -0.199, 16.712),
            (r, -0.199, 16.712),
            (r, 7.873, 16.712),
            (l, 7.873, 16.712),
        )
        e = (l, 3.676, 18.741)
        for face in ([a, b, p, e], [p, b, c], [p, c, d, e], [a, e, d]):
            m.poly(face, SLATE, "tile")
        prism(
            m,
            site.intersection(sh.box(-4, 7.741, 4, 11.741)),
            z - 0.684,
            16.994,
            BRICK,
            "brick",
            0,
            -1.489,
            0.542,
            SLATE,
        )
        prism(
            m,
            site.intersection(sh.box(-4, 11.741, 4, 19)),
            z - 0.684,
            13.586,
            BRICK,
            "brick",
            roof=SLATE,
        )
        trim(m, 0, 0.182, 16.558, 4.366, 0.221, WHITE, 0.234)
        entrance(m, -1.589, z + 0.017, 0.883, WHITE)
        # Thin dark leaves wind up the shared pier beside the rendered neighbour.
        for i in range(11):
            x = -2.021 + 0.094 * np.cos(i * 0.895)
            trim(m, x, 0.26, z + 0.285 + i * 0.428, 0.083, 0.553, (70, 87, 43), 0.188)
            for sign in (-1, 1):
                trim(
                    m,
                    x + sign * 0.109,
                    0.29,
                    z + 0.505 + i * 0.429 + sign * 0.087,
                    0.173,
                    0.139,
                    LEAF,
                    0.123,
                )
        x = 0.577
        for a, b in pairwise(
            [
                (x - 1.204, 0.01),
                (x - 0.749, -0.526),
                (x + 0.749, -0.526),
                (x + 1.204, 0.01),
            ]
        ):
            width = frame(m, a, b)
            trim(m, 0, 0.034, z - 0.442, width + 0.021, 6.471, RED, 0.094, "brick")
            for u in (z + 0.833, z + 3.923):
                win(m, 0, u, width - 0.179, 1.463, 1, 1, WHITE, 0.122)
                panel(m, 0, 0.133, u + 1.194, width - 0.137, 0.047, WHITE)
                trim(m, 0, 0.112, u + 1.543, width, 0.188, WHITE, 0.153)
            m.angles.pop()
        triangle(m, x, 0.681, 16.512, 2.951, 1.175, (156, 71, 51))
        prism(
            m,
            sh.box(x - 1.373, -0.562, x + 1.373, 2.839),
            16.416,
            17.628,
            RED,
            "brick",
            0,
            x,
            0.781,
            SLATE,
        )
        m.box(0.171, 3.667, 18.373, 0.526, 0.869, 1.436, BRICK, "brick")
        m.box(0.171, 3.667, 19.785, 0.619, 0.968, 0.122, SILL, "paint")
        for y in (3.43, 3.86):
            m.box(0.171, y, 19.897, 0.206, 0.204, 0.268, (158, 109, 76), "brick")
        frame(m, (2.151, 0.032), (2.151, 7.915))
        win(m, 0.315, z + 3.841, 0.723, 1.118, 1, 2, WHITE)
        m.angles.pop()
        frame(m, (0.566, 14.57), (-2.17, 14.57))
        win(m, 0, z + 0.742, 1.459, 1.314, 2, 1, WHITE)
        m.angles.pop()
    else:
        # 101. The higher transverse wing sits behind a single-storey garage.
        tan = (190, 163, 119)
        tile = (143, 83, 58)
        garage = site.intersection(sh.box(-6, -1, 5, 1.849))
        prism(m, garage, z - 0.809, 20.172, tan, "paint", 1, 1.849, 0.511, tile)
        right = site.intersection(sh.box(3.116, 1.849, 6, 11))
        prism(m, right, z - 0.737, 19.106, tan, "paint", roof=SLATE)
        # Front gable and transverse ridge meet at a pair of pitched valleys.
        main = sh.set_precision(site.intersection(sh.box(-6, 1.849, 3.116, 11)), 0.001)
        cross = main.intersection(
            sh.set_precision(
                sh.Polygon(
                    [
                        (-6, 2.788),
                        (-2.601, 2.788),
                        (0.398, 7.044),
                        (-1.558, 10.491),
                        (-6, 10.48),
                    ]
                ),
                0.001,
            )
        )
        prism(m, cross, z - 0.786, 24.051, tan, "paint", 1, 7.044, 0.76, tile)
        prism(
            m,
            main.difference(cross),
            z - 0.786,
            24.473,
            tan,
            "paint",
            0,
            0.924,
            0.972,
            tile,
        )
        trim(m, 0, 0.036, z - 0.277, 2.826, 2.563, BRICK, 0.126, "brick")
        trim(m, 0, 0.118, z - 0.133, 2.546, 2.304, WHITE, 0.154)
        for j in range(12):
            panel(m, 0, 0.127, z + 0.072 + j * 0.167, 2.469, 0.017, (161, 158, 149))
        trim(m, 0, 0.11, z + 2.193, 2.926, 0.162, BRICK, 0.126, "brick")
        trim(m, 0, 0.097, z + 2.632, 3.631, 0.102, WHITE, 0.157)
        frame(m, (-1.764, 1.865), (3.112, 1.865))
        x = 0.251
        win(m, x, z + 4.315, 1.583, 1.167, 2, 1, WHITE, 0.138)
        triangle(m, x, 0.205, z + 5.602, 2.078, 0.861, (166, 77, 49))
        trim(m, x, 0.273, z + 4.111, 1.978, 0.164, BRICK, 0.337, "brick")
        m.angles.pop()
        frame(m, (-4.435, 3.318), (-1.784, 3.318))
        entrance(m, -0.224, z + 0.167, 0.885, (74, 60, 47), False)
        win(m, 0.256, z + 3.714, 1.121, 1.134, 2, 1, WHITE, 0.121)
        m.angles.pop()
        frame(m, (3.087, 9.737), (-4.422, 9.737))
        for x in (-2.12, 0.098, 2.262):
            for y in (z + 0.757, z + 3.866):
                win(m, x, y, 1.223, 1.115, 2, 1, WHITE, 0.119)
        m.angles.pop()
    m.angles.pop()


def eighty_two(m, s):
    # No 86's forecourt view looks past the semi to the first detached
    # house. Both floors of its splayed bay are in pale render, not tiles.
    z, e = s["ground"], s["eave"]
    bayline = [(-2.355, 0), (-1.922, -0.481), (-0.096, -0.481), (0.358, 0)]
    for a, b in pairwise(bayline):
        w = frame(m, a, b)
        trim(m, 0, 0.021, z - 0.386, w + 0.028, e - z + 0.336, COLOURS["pale"], 0.067)
        trim(m, 0, 0.045, z - 0.613, w + 0.03, 1.269, (129, 70, 52), 0.089, "brick")
        trim(m, 0, 0.064, e - 0.142, w + 0.038, 0.124, WHITE, 0.113)
        for t in [z + 0.778, e - 1.689]:
            win(m, 0, t, w - 0.083, 1.292, 1, 1, WHITE, 0.112)
            panel(m, 0, 0.132, t + 0.991, w - 0.111, 0.053, WHITE)
            trim(m, 0, 0.149, t - 0.056, w + 0.033, 0.078, WHITE, 0.169)
        m.angles.pop()
    m.poly([(*q, e - 0.008) for q in bayline], (126, 89, 66), "tile")
    x = 1.573
    win(m, x, e - 1.815, 0.923, 1.282, 1, 1, WHITE, 0.121)
    panel(m, x, 0.144, e - 0.817, 0.904, 0.057, WHITE)
    entrance(m, x, z + 0.034, 0.953, WHITE, False)
    for a, b in [(-3.009, -2.329), (0.337, 1.078), (2.068, 3.009)]:
        trim(
            m,
            (a + b) / 2,
            0.036,
            z - 0.613,
            b - a,
            1.269,
            (129, 70, 52),
            0.074,
            "brick",
        )
    rooflet(m, x, z + 2.266, 1.724, 0.851, 0.423, (95, 68, 54))
    for u in (x - 0.683, x + 0.683):
        trim(m, u, 0.127, z + 1.646, 0.091, 0.631, WHITE, 0.151)
        for dx in [u - 0.041, u + 0.041]:
            m.poly(
                [
                    (dx, -0.146, z + 1.659),
                    (dx, -0.146, z + 2.155),
                    (dx, -0.695, z + 2.155),
                ],
                WHITE,
                "paint",
            )
        trim(m, u, 0.457, z + 2.124, 0.103, 0.129, WHITE, 0.808)
    # The main rear transom appears just above the shed roof. The
    # return below the low tiled gable is obscured in the same shot.
    frame(m, (3.01, 8.233), (-3.02, 8.233))
    win(m, 1.167, z + 0.913, 1.621, 1.344, 2, 2, WHITE, 0.174)
    m.angles.pop()
    frame(m, (3.003, 10.061), (0.315, 10.061))
    entrance(m, -0.496, z + 0.081, 0.861, WHITE, False)
    win(m, 0.589, z + 1.017, 0.816, 1.034, 1, 2, WHITE, 0.117)
    m.angles.pop()


# Detached houses on the uphill north frontage and the small bungalow
# in the gap at 68. Eaves and peak above the local datum, return start,
# lower return, depthwise ridge X, front gable X and gable peak.
CROSS_ROOFS = {
    "56": (5.694, 7.975, 10.211, 3.141, -0.649, 0.087, 7.193),
    "58": (5.551, 7.751, 9.841, 2.431, -0.614, 0.348, 7.157),
    "60": (5.668, 7.853, 9.356, 2.967, -0.427, 0.377, 7.156),
    "62": (5.419, 7.835, 9.64, 2.817, -0.948, -0.141, 6.57),
    "66": (5.381, 8.024, 9.526, 2.843, 1.148, 0.294, 6.384),
    "68": (2.681, 4.685, 9.967, 2.334, -1.27, 0.114, 3.565),
}


def under(plane):
    # Intersect a roof region with ax + by + c <= 0. Coordinates in
    # this block lie well within the local 50 metre clipping extent.
    a, b, c = plane
    r = math.hypot(a, b)
    if r < 1e-9 or abs(c) > r * 49:
        return sh.box(-50, -50, 50, 50) if c <= 0 else sh.Polygon()
    outward = np.array([a, b]) / r
    tangent = np.array([-b, a]) / r
    o = -c / r * outward
    return sh.Polygon(
        [
            o + u * tangent - v * outward
            for u, v in [(-60, 0), (60, 0), (60, 240), (-60, 240)]
        ]
    )


def slopes(shape, planes):
    # Lower envelope of the four roof slopes and the ridge cap.
    for i, p in enumerate(planes):
        part = shape
        for j, q in enumerate(planes):
            if i != j:
                part = part.intersection(under(p - q))
        if part.area > 0.00003:
            yield p, part


def crossing(m, shape, z, eave, first, second, wall, tile, finish=None):
    """Trim both roofs along their actual valley. No coincident top covers."""
    from west_gate import prism

    prism(
        m,
        shape,
        z - 0.861,
        eave - 0.691,
        wall,
        finish or ("brick" if wall == BRICK else "paint"),
        roof=None,
    )

    def emit(p, area):
        def height(x, y):
            return z + p[0] * x + p[1] * y + p[2]

        for face in sh.get_parts(sh.set_precision(area, 0.0005)):
            if face.area < 0.00002:
                continue
            face = sh.orient_polygons(face)
            for t in sh.get_parts(sh.constrained_delaunay_triangles(face)):
                if t.area > 0.00001:
                    m.poly(
                        [
                            (x, y, height(x, y))
                            for x, y in sh.orient_polygons(t).exterior.coords[:-1]
                        ],
                        tile,
                        "tile",
                    )
            for a, b in pairwise(face.exterior.coords):
                if math.dist(a, b) < 0.001:
                    continue
                if not all(
                    shape.boundary.distance(sh.Point(x)) < 0.001
                    for x in (a, b, np.mean([a, b], axis=0))
                ):
                    continue
                m.poly(
                    [
                        (*a, eave - 0.691),
                        (*b, eave - 0.691),
                        (*b, height(*b)),
                        (*a, height(*a)),
                    ],
                    wall,
                    finish or ("brick" if wall == BRICK else "paint"),
                )

    for p, a in slopes(shape, first):
        for q, b in slopes(a, second):
            emit(p, b.intersection(under(q - p)))
            emit(q, b.intersection(under(p - q)))


def crossed(m, key, s):
    from west_gate import prism

    n = s["number"]
    z = s["ground"]
    e, ridge, limit, return_h, rx, bx, g = CROSS_ROOFS[n]
    w, mid, axes = locality(s)
    q = (outlines()[key] - mid) @ axes
    plot = sh.Polygon(q)
    frame(m, s["a"], s["b"])
    front = plot.intersection(sh.box(-10, -1, 10, limit))
    tail = plot.intersection(sh.box(-10, limit, 10, 18))
    step = {
        "56": 0.957,
        "58": 0.921,
        "60": 0.71,
        "62": 0.646,
        "66": 1.089,
        "68": 1.313,
    }[n]
    left, right = front.bounds[0], front.bounds[2]
    wall = {
        "56": (213, 203, 175),
        "58": (181, 187, 151),
        "60": (224, 222, 216),
        "62": (217, 207, 190),
        "66": BRICK,
        "68": WHITE,
    }[n]
    cap = SLATE if n not in ("68", "62", "56") else (109, 77, 61)
    fl = (ridge - e) / max(0.741, rx - left)
    fr = (ridge - e) / max(0.734, right - rx)
    fp = (ridge - e) / (2.89 if n == "68" else 3.641)
    bp = (ridge - e) / (2.795 if n != "66" else 3.129)
    first = np.array(
        [
            (fl, 0, e - fl * left),
            (-fr, 0, e + fr * right),
            (0, fp, e - fp * step),
            (0, -bp, e + bp * limit),
            (0, 0, ridge),
        ]
    )
    # Fall quickly behind the front ridge to avoid a second exposed gable
    # through the rear face. The lower entrance to 68 has its own hip.
    slope = (g - e) / (w * 0.5 - 0.164)
    other = [
        (slope, 0, g - slope * bx),
        (-slope, 0, g + slope * bx),
        (0, -1.28, g + 1.28 * 3.471),
    ]
    if n == "68":
        other.append((0, 0.782, e + 0.012))
    crossing(m, front, z, z + e, first, np.array(other), wall, cap)
    prism(
        m,
        tail,
        z - 0.673,
        z + return_h,
        wall,
        "brick" if n == "66" else "paint",
        roof=SLATE,
    )
    # Street eaves above the setback and down each long side.
    trim(
        m,
        (left - w * 0.5) * 0.5,
        -step + 0.112,
        z + e - 0.134,
        -w * 0.5 - left + 0.184,
        0.132,
        WHITE,
        0.29,
    )
    for x in (left, right):
        m.box(
            x,
            (limit + step) * 0.5,
            z + e - 0.129,
            0.118,
            limit - step + 0.197,
            0.138,
            WHITE,
            "paint",
        )
    if n != "68":
        for side in (-1, 1):
            u = bx + side * w * 0.526
            if n in ("58", "60"):
                u = np.clip(u, -w * 0.5 - 0.106, w * 0.5 + 0.107)
            points = [
                (bx, -0.412, z + g + 0.079),
                (u, -0.412, z + g + 0.079 - abs(u - bx) * slope),
            ]
            m.poly(
                [*points, (u, 0.054, points[1][2]), (bx, 0.054, points[0][2])][::side],
                cap,
                "tile",
            )
            if n in ("58", "60"):
                # Close the underside and end of the overhang. Otherwise
                # from the adjacent drive only a thin sloping line survives.
                a0, a1 = points[0][2] - 0.18, points[1][2] - 0.18
                m.poly(
                    [
                        (bx, -0.443, a0),
                        (u, -0.443, a1),
                        (u, 0.019, a1),
                        (bx, 0.019, a0),
                    ][::-side],
                    WHITE,
                    "paint",
                )
                m.poly(
                    [
                        (u, -0.443, a1),
                        (u, 0.031, a1),
                        (u, 0.031, a1 + 0.181),
                        (u, -0.443, a1 + 0.181),
                    ][::side],
                    WHITE,
                    "paint",
                )
            for x, y, w0, c in [
                (-0.441, 0.101, 0.168, WHITE),
                (-0.463, 0.127, 0.046, cap),
            ]:
                m.poly(
                    [(a, x, b + y - 0.121) for a, _, b in points]
                    + [(a, x, b + y - 0.121 - w0) for a, _, b in points[::-1]],
                    c,
                    "paint",
                )
    if n == "68":
        # Red entrance projection to the right of a rendered window wall.
        trim(m, 0, 0.048, z - 0.41, 2.641, e + 0.412, BRICK, 0.117, "brick")
        trim(m, 0, 0.122, z + e - 0.102, 2.831, 0.081, WHITE, 0.225)
        win(m, 0.08, z + 1.153, 0.679, 0.79, 1, 1, WHITE, 0.174)
        m.angles.append((0, 0, step))
        win(m, -2.728, z + 0.968, 1.903, 1.171, 3, 1, WHITE, 0.114)
        m.angles.pop()
        m.angles.append((-math.pi / 2, -1.339, 0.657))
        entrance(m, 0, z + 0.026, 0.784, WHITE, False)
        m.angles.pop()
        trim(m, 1.161, 0.129, z - 0.476, 0.078, e + 0.416, WHITE, 0.086)
    else:
        crossed_lights(m, n, wall, w, bx, step, z, e, g)
    # Exposed low back wall only, away from either party edge.
    for a, b in pairwise(q):
        if a[0] - b[0] > 2.174 and min(a[1], b[1]) > limit + 0.152:
            width = frame(m, a, b)
            win(m, 0, z + 0.786, min(width - 0.551, 1.907), 1.214, 2, 2, WHITE, 0.068)
            m.angles.pop()
    m.angles.pop()


def crossed_lights(m, n, wall, w, bx, step, z, e, g):
    # Boarded gable above a square hanging bay. No. 58 has visible
    # white vertical battens. No. 60 has narrow horizontal courses.
    pale = WHITE if n == "60" else (206, 205, 189)
    frame_c = WHITE
    x = bx * 0.527
    side = {"56": 1.213, "58": 1.341, "60": 1.364, "62": 1.304, "66": 1.205}[n]
    z0 = z + 0.736
    upper = z + e - 1.714
    plinth = BRICK if n != "60" else (61, 66, 71)
    trim(m, 0, 0.039, z - 0.516, w - 0.048, 1.197, plinth, 0.104, "brick")
    if n in ("56", "58", "60", "62"):
        m.angles.append((0, 0, -0.19))
        trim(m, x, 0.147, z - 0.494, 2 * side + 0.281, 1.163, plinth, 0.407, "brick")
        trim(m, x, 0.094, z + 0.661, 2 * side + 0.277, e - 0.728, wall, 0.329)
        trim(m, x, 0.161, z + e - 0.102, 2 * side + 0.371, 0.14, WHITE, 0.421)
        for hand in (-1, 1):
            trim(
                m,
                x + hand * (side + 0.071),
                0.156,
                z + 0.636,
                0.094,
                e - 0.744,
                WHITE,
                0.157,
            )
    for t in (z0, upper):
        win(
            m,
            x,
            t,
            side * 2,
            1.433 if n != "66" else 1.323,
            4 if n != "66" else 3,
            1,
            frame_c,
            0.147,
        )
        panel(m, x, 0.153, t + 1.073, 2 * side, 0.061, frame_c)
        trim(m, x, 0.204, t - 0.083, side * 2 + 0.158, 0.094, frame_c, 0.19)
    if n in ("56", "58", "60", "62"):
        m.angles.pop()
        for j in range(4):
            u = x + (j - 1.5) * side * 0.508
            rise = (g - e) * max(0.1, 1 - abs(u - x) / (w * 0.5 - 0.178))
            if n in ("56", "58"):
                trim(m, u, 0.074, z + e + 0.005, 0.077, rise * 0.791, WHITE, 0.116)
        if n in ("60", "62"):
            for j in range(9):
                width = (w * 0.778) * (1 - j / 9)
                trim(
                    m,
                    x,
                    0.058,
                    z + e - 0.091 + j * (g - e) * 0.102,
                    width,
                    0.079,
                    pale,
                    0.13,
                )
    # The front door belongs in the set-back left reveal rather than
    # underneath the high bay.
    dx = {"56": -3.191, "58": -3.271, "60": -3.109, "62": -3.269, "66": -3.014}[n]
    m.angles.append((0, 0, step))
    if n == "56":
        win(m, dx, z + e - 1.768, 0.951, 1.212, 2, 1, WHITE, 0.143)
        trim(m, dx, 0.22, z + e - 1.873, 1.161, 0.11, DARK, 0.17)
        win(m, dx, z + 0.849, 0.975, 1.217, 2, 1, WHITE, 0.145)
    else:
        shade = {
            "58": (119, 129, 81),
            "60": (36, 42, 51),
            "62": WHITE,
            "66": (65, 64, 61),
        }[n]
        trim(m, dx, 0.076, z - 0.343, 1.551, 2.261, DARK, 0.123)
        entrance(m, dx, z + 0.014, 0.911, shade, False)
        for hand in [-1, 1]:
            win(m, dx + hand * 0.611, z + 0.662, 0.201, 1.137, 1, 1, WHITE, 0.152)
        arch(
            m,
            dx,
            z + 1.963,
            1.45,
            0.723,
            0.164,
            BRICK if n in ("58", "66") else wall,
            DARK,
            0.155,
        )
        win(m, dx, z + e - 1.674, 0.631, 1.232, 1, 2, WHITE, 0.121)
    m.angles.pop()
    for end in (-w * 0.5 + 0.113, w * 0.5 - 0.097):
        trim(
            m,
            end,
            0.119,
            z - 0.349,
            0.061,
            e + 0.179,
            DARK if n == "60" else WHITE,
            0.117,
        )


def north_hollow_garden(m, s):
    """The roof beyond the mapped wall is visible from No 2's rear garden."""
    from west_gate import prism

    w, _, _ = locality(s)
    frame(m, s["a"], s["b"])
    z = s["ground"]
    brown = (154, 78, 56)
    x0, x1 = -0.134, 3.119
    reach = 11.272
    body = sh.box(x0, 9.312, x1, reach)
    prism(m, body, z - 0.241, 14.728, brown, "brick", 1, 9.159, 0.3083, (121, 73, 59))
    frame(m, (1, 9.36), (-1, 9.36))
    trim(m, 0, 0.169, 16.025, w + 0.111, 0.179, (90, 61, 53), 0.229)
    trim(m, -2.874, 0.133, z - 0.151, 0.083, 5.172, DARK, 0.163)
    for u, span, k in ((-1.692, 1.716, 3), (0.785, 1.178, 2)):
        win(m, u, 14.839, span, 1.072, k, 1, WHITE, 0.123)
        c = u if k == 3 else u + 0.283
        trim(m, c, 0.143, 15.609, span / k, 0.049, WHITE, 0.065)
    # Raised TV aerial over the tripartite opening.
    trim(m, -1.737, 0.202, 16.012, 0.032, 1.762, SLATE, 0.252)
    trim(m, -1.939, 0.236, 17.721, 0.827, 0.035, GREY, 0.094)
    for k in range(6):
        trim(m, -2.326 + 0.137 * k, 0.277, 17.574, 0.018, 0.218, GREY, 0.096)
    win(m, 1.648, z + 0.911, 1.587, 1.168, 2, 1)
    m.angles.pop()
    frame(m, (x1, reach), (x0, reach))
    trim(m, 0, 0.084, 13.979, 3.344, 0.107, GREY, 0.165)
    win(m, 0.084, z + 0.973, 1.864, 1.173, 2, 1)
    m.angles.pop()
    frame(m, (x1, 9.336), (x1, reach))
    trim(m, -0.851, 0.127, z - 0.139, 0.068, 3.579, DARK, 0.167)
    m.angles.pop()
    m.angles.pop()


def swift_seventy(m, s, site, w):
    from city_obelisk import hipped
    from west_gate import prism

    # Shared hips run across each pair. Keep the original party limits.
    n = s["number"]
    z = s["ground"]
    side = s["door"]
    e, top, cut, low = (
        (20.109, 23.426, 10.35, 17.746)
        if n in ("70A", "70B")
        else (20.275, 23.563, 10.63, 17.851)
    )
    # The party line falls on the long slope, not on the measured peak.
    # Use the same reference across each pair. The outer ground-floor
    # limit remains at the original outline, including the shoulder.
    shoulder = -1.111 if side < 0 else -6.539
    first = site.intersection(sh.box(shoulder, -0.12, 0.048 if side > 0 else 3.0, cut))
    hipped(
        m,
        first,
        (shoulder, -0.036, shoulder + 10.947, cut),
        z - 0.654,
        e,
        top,
        COLOURS["orange"],
        "brick",
        hip_run=5.041,
    )
    if side < 0:
        prism(
            m,
            site.intersection(sh.box(-3, -0.12, shoulder, cut)),
            z - 0.654,
            e,
            COLOURS["orange"],
            "brick",
            roof=SLATE,
        )
    else:
        hipped(
            m,
            site.intersection(sh.box(0.048, -0.12, 3.0, cut)),
            (-7.548, -0.036, 2.763, cut),
            z - 0.654,
            e,
            top,
            COLOURS["orange"],
            "brick",
            hip_run=2.518,
        )
    prism(
        m,
        site.intersection(sh.box(-3, cut, 3, 11.66)),
        z - 0.497,
        low,
        BRICK,
        "brick",
        roof=SLATE,
    )
    if side > 0:
        trim(m, -1.404, -4.322, top - 1.112, 0.687, 1.591, BRICK, 0.941, "brick")
        trim(m, -1.404, -4.304, top + 0.467, 0.77, 0.118, SILL, 0.987)
        for off in (-0.188, 0.188):
            trim(
                m,
                -1.404,
                -4.652 + off,
                top + 0.573,
                0.205,
                0.273,
                BRICK,
                0.212,
                "brick",
            )
    x = -side * 1.289
    u = side * 1.361
    trim(m, 0, 0.162, e - 0.154, w, 0.156, WHITE, 0.218)
    trim(m, 0, 0.202, e - 0.014, w, 0.069, INK, 0.132)
    trim(
        m,
        -side * (w / 2 - 0.06),
        0.156,
        z - 0.178,
        0.073,
        e - z + 0.127,
        (104, 61, 46),
        0.161,
    )
    entrance(m, u, z + 0.104, 0.959, (52, 48, 42), False)
    for sign in (-1, 1):
        trim(m, u + sign * 0.586, 0.127, z - 0.137, 0.214, 2.062, INK, 0.152)
    arch(m, u, z + 1.889, 1.393, 0.616, 0.189, (145, 70, 49), INK, 0.175)
    win(m, u, e - 1.732, 0.918, 1.228, 2, 1, WHITE, 0.13)
    if n == "70B":
        trim(m, u, 0.167, z + 2.797, 0.291, 0.184, SLATE, 0.213)
        trim(m, u, 0.209, z + 2.811, 0.204, 0.136, (154, 162, 155), 0.088)
    if n == "70C":
        trim(m, u + 0.228, 0.209, z + 1.075, 0.313, 0.306, (160, 153, 61), 0.116)
    shape = [
        (x - 1.215, 0.021),
        (x - 0.812, -0.533),
        (x + 0.812, -0.533),
        (x + 1.215, 0.021),
    ]
    for j, (a, b) in enumerate(pairwise(shape)):
        span = frame(m, a, b)
        trim(m, 0, 0.037, z - 0.491, span + 0.014, e - z + 0.456, WHITE, 0.081)
        trim(m, 0, 0.052, z - 0.436, span + 0.018, 1.037, BRICK, 0.107, "brick")
        win(m, 0, z + 0.693, span - 0.139, 1.446, 2 if j == 1 else 1, 1)
        win(m, 0, e - 1.489, span - 0.139, 1.318, 2 if j == 1 else 1, 1)
        trim(
            m,
            0,
            0.063,
            z + 2.213,
            span + 0.019,
            e - z - 3.839,
            (76, 54, 45),
            0.074,
            "tile",
        )
        for v in range(10):
            dy = (e - z - 3.862) / 10
            trim(
                m,
                0,
                0.076,
                z + 2.217 + v * dy,
                span + 0.021,
                dy - 0.006,
                (98 + v % 3 * 5, 66, 60),
                0.096,
                "tile",
            )
        m.angles.pop()
    triangle(m, x, 0.706, e - 0.051, 2.719, 0.956, (150, 56, 43))
    for i in range(7):
        panel(
            m, x, 0.738, e + 0.052 + i * 0.108, 1.969 - 0.285 * i, 0.019, (116, 48, 39)
        )
    for sign in (-1, 1):
        m.poly(
            [
                (x, -0.768, e + 0.916),
                (x + sign * 1.371, -0.768, e - 0.049),
                (x + sign * 1.371, 0.652, e - 0.049),
                (x, 0.652, e + 0.916),
            ],
            SLATE,
            "tile",
        )
    # Individual low piers leave each arch and the paved drive accessible.
    a, span, d = wall(s, w)
    trim(m, a, d, z - 0.756, span, 1.472, BRICK, 0.233, "brick")
    trim(m, a, d + 0.038, z + 0.694, span + 0.036, 0.091, (126, 61, 46), 0.272, "brick")
    for i in range(6):
        trim(
            m,
            a + (i - 2.5) * span * 0.164,
            d + 0.044,
            z + 0.717,
            span * 0.191,
            0.413 + 0.055 * (i % 2),
            (72 + 4 * (i % 3), 97, 43),
            0.457,
        )
    frame(m, (1, cut), (-1, cut))
    win(m, 0.611, e - 1.883, 1.446, 1.264, 2, 2)
    m.angles.pop()
    frame(m, (1, 11.551), (-1, 11.551))
    win(m, -0.802, z + 0.727, 1.703, 1.177)
    m.angles.pop()


def sunroom(m, s):
    # Oblique interior view, with full height garden doors between white casements.
    z = s["ground"]
    frame(m, (1, 8.8), (-1, 8.8))
    for u in (-1.493, 1.493):
        win(m, u, z + 3.526, 1.226, 1.377, 2, 1)
    m.angles.pop()
    frame(m, (1, 11.302), (-1, 11.302))
    trim(m, 0, 0.075, z + 2.213, 6.326, 0.117, WHITE, 0.151)
    for sign in (-1, 1):
        win(m, sign * 0.444, z + 0.218, 0.792, 1.862, 1, 1, WHITE, 0.138)
        win(m, sign * 1.619, z + 0.918, 1.403, 1.161, 1, 1, WHITE, 0.138)
        trim(m, sign * 1.619, 0.16, z + 1.792, 1.412, 0.055, WHITE, 0.147)
    m.angles.pop()


def church_road_yard(s):
    """Paired positions in the street photograph. Distances run towards the pavement."""
    n = int(s["number"])
    sign = -s["door"]
    if n in (2, 4, 8, 16):
        yield "wall" if n < 6 else "picket", sign * 0.728, 2.493, 2.872
    if n == 6:
        for x in (-0.118, 0.711, 1.52):
            yield "plant", x, 0.54, 2.564
    if n in (8, 10, 14, 18):
        yield "bin", sign * 1.551, 0.354, 2.122
    if n == 10:
        yield "palm", 0.663, 0.374, 1.739
    if n == 14:
        yield "bin", 1.005, 0.348, 2.141


def church_road_lot(m, s):
    from city_bryanston import survey
    from city_manor import shrub

    # Drape gravel and grass to the same triangulated surface as the car.
    heights = survey()[1]
    w, mid, axes = locality(s)

    def point(x, d):
        east, north = mid + axes @ [x, -d]
        u, v = (east + 2240) / 8, (1600 - north) / 8
        i, j = int(u), int(v)
        u -= i
        v -= j
        h = (
            heights[j, i] * (1 - max(u, v))
            + heights[j + 1, i + 1] * min(u, v)
            + heights[j, i + 1] * max(0, u - v)
            + heights[j + 1, i] * max(0, v - u)
        )
        return (x, -d, h + 0.072)

    def surface(a, b, col):
        for x0, x1 in pairwise(np.linspace(a, b, 5)):
            for d0, d1 in pairwise(np.linspace(0.041, 2.888, 6)):
                p = point(x0, d1)
                q = point(x1, d1)
                r = point(x1, d0)
                t = point(x0, d0)
                m.poly([p, q, r], col, "plain")
                m.poly([p, r, t], col, "plain")

    side = s["door"]
    edge = w / 2 - 0.041
    aggregate = (173, 156, 123)
    turf = (93, 104, 58)
    colour = aggregate if s["number"] in ("2", "4", "16", "20") else turf
    if side < 0:
        surface(-edge, -0.699, (131, 123, 110))
        surface(-0.699, edge, colour)
    else:
        surface(-edge, 0.699, colour)
        surface(0.699, edge, (131, 123, 110))
    base = point(side * (w / 2 - 0.65), 1.262)[2]
    h = s["ground"] - base
    offset = 0.816 if s["number"] == "4" else 0
    if h > 0.149:
        trim(
            m,
            side * (w / 2 - 0.65),
            0.573 + offset,
            base - 0.218,
            1.162,
            h + 0.09,
            GREY,
            0.346,
        )
        trim(
            m,
            side * (w / 2 - 0.65),
            0.311 + offset,
            base - 0.219,
            1.144,
            h + 0.223,
            GREY,
            0.346,
        )
    n = int(s["number"])
    z = s["ground"]
    q = WHITE if n == 16 else (101, 72, 49)
    for kind, x, b, d in church_road_yard(s):
        if kind == "picket":
            for y in (0.074, 0.583):
                trim(m, x, d, z + y, b, 0.074, q, 0.078)
            for u in np.linspace(x - b * 0.5, x + b * 0.5, 16):
                trim(m, u, d + 0.044, z - 0.444, 0.082, 1.196, q, 0.068)
                m.poly(
                    [
                        (u - 0.041, -d - 0.044, z + 0.752),
                        (u + 0.041, -d - 0.044, z + 0.752),
                        (u, -d - 0.044, z + 0.811),
                    ],
                    q,
                    "paint",
                )
        elif kind == "wall":
            trim(
                m, x, d, z - 1.029, b, 0.897 if n == 4 else 1.192, BRICK, 0.201, "brick"
            )
            trim(
                m,
                x,
                d + 0.029,
                z + (-0.141 if n == 4 else 0.145),
                b + 0.022,
                0.082,
                SILL,
                0.25,
            )
            for t in (-1, 1):
                u = x + t * (b * 0.5 - 0.129)
                trim(m, u, d + 0.05, z - 0.996, 0.266, 1.294, BRICK, 0.284, "brick")
                trim(m, u, d + 0.072, z + 0.294, 0.308, 0.07, SILL, 0.331)
        elif kind == "bin":
            trim(m, x, d + 0.27, z - 0.383, 0.493, 1.232, (42, 78, 57), 0.54)
            trim(
                m,
                x,
                d + 0.301,
                z + 0.838,
                0.526,
                0.068,
                (54, 135, 153) if n == 14 and x > 1.2 else (42, 83, 51),
                0.601,
            )
        elif kind == "plant":
            shrub(m, x, d, z - 0.452, b, 0.994 + 0.164 * math.sin(x * 5))
        elif kind == "palm":
            trim(m, x, d, z - 0.419, 0.096, 1.166, OAK, 0.105)
            for j in range(17):
                a = j * math.pi * 2 / 17
                c = math.cos(a)
                v = math.sin(a)
                m.poly(
                    [
                        (x - 0.044 * v, -d + 0.044 * c, z + 0.55),
                        (
                            x + 0.389 * c,
                            -d + 0.389 * v,
                            z + 1.127 + 0.226 * math.sin(a * 5),
                        ),
                        (x + 0.044 * v, -d - 0.044 * c, z + 0.55),
                    ],
                    (94, 68, 42),
                    "plain",
                )


def church_road_bay(m, n, x, z):
    # Roof skirts and three sashes share the same turn points. The
    # upper floor stays flush with its neighbours throughout this row.
    points = np.array(
        [(-1.138, 0.056), (-0.646, -0.852), (0.646, -0.852), (1.138, 0.056)]
    ) + [x, 0]
    for j, (a, b) in enumerate(pairwise(points)):
        span = frame(m, a, b)
        trim(m, 0, 0.026, z - 0.555, span + 0.043, 3.122, WHITE, 0.226)
        w = span - 0.131
        win(m, 0, z + 0.793, w, 1.571, 1, 1, WHITE, 0.108)
        trim(
            m,
            0,
            0.127,
            z + (0.793 + (1.158 if n in (2, 6) else 0.768)),
            w,
            0.054,
            WHITE,
            0.043,
        )
        if n == 2:
            for u in (-1, 0, 1):
                panel(m, u * w * 0.25, 0.104, z + 0.793, 0.018, 1.571, WHITE)
            for v in (0.206, 0.43, 0.654, 0.878, 1.393):
                panel(m, 0, 0.105, z + 0.793 + v, w, 0.021, WHITE)
        trim(m, 0, 0.128, z + 2.487, span + 0.077, 0.099, WHITE, 0.185)
        m.angles.pop()
    low = (points - [x, 0]) * 1.117 + [x, 0]
    high = (points - [x, 0]) * [0.7, 0.064] + [x, 0.139]
    tile = (72, 65, 55) if n in (2, 10, 12, 16) else (90, 62, 48)
    for j in range(3):
        a, b = low[j : j + 2]
        d, c = high[j : j + 2]
        m.poly(
            [(*a, z + 2.582), (*b, z + 2.582), (*c, z + 3.451), (*d, z + 3.451)],
            tile,
            "tile",
        )
        m.poly(
            [(*a, z + 2.508), (*b, z + 2.508), (*b, z + 2.582), (*a, z + 2.582)],
            DARK,
            "paint",
        )
        if j == 1 and n in (6, 14, 20):
            for x0 in np.arange(a[0] + 0.025, b[0], 0.13):
                trim(m, x0, 0.967, z + 2.468, 0.056, 0.105, SILL, 0.157)
    m.poly([(*p, z + 2.57) for p in low[::-1]], DARK, "paint")


def church_road(m, key, s):
    """The ten 2?20 Church Road plots were catalogued under Swift Road."""
    from west_gate import prism

    n = int(s["number"])
    z = s["ground"]
    w, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    site = sh.Polygon(q)
    frame(m, s["a"], s["b"])
    wall = COLOURS[s["colour"]]
    role = "paint" if n in (2, 4) else "brick"
    peak = s["peak"]
    ridge = s["ridge"]
    e = s["eave"]
    split = s["split"]
    prism(
        m,
        site.intersection(sh.box(-4, -1, 4, split)),
        z - 0.924,
        ridge,
        wall,
        role,
        1,
        peak,
        (ridge - e) / peak,
        SLATE,
    )
    wing = site.intersection(sh.box(-4, split, 4, s["step"]))
    prism(m, wing, z - 0.927, s["rear"], wall, role, roof=SLATE)
    tail = site.intersection(sh.box(-4, s["step"], 4, 17))
    prism(m, tail, z - 0.933, s["tail"], wall, role, roof=GREY)
    side = s["door"]
    x = -side * 0.711
    door = side * (w / 2 - 0.657)
    trim(m, 0, 0.197, e - 0.111, w, 0.144, WHITE if n < 6 else DARK, 0.236)
    if n in (2, 6, 10, 14, 18):
        trim(
            m,
            w * 0.5 - 0.082,
            0.118,
            z - 0.389,
            0.076,
            e - z + 0.31,
            WHITE if n == 2 else DARK,
            0.143,
        )
    if n == 4:
        # No 4 alone has a full-width enclosed porch and brick plinth.
        trim(m, 0, 0.766, z - 0.792, w - 0.048, 3.22, RED, 0.809, "brick")
        trim(m, 0, 0.812, z + 0.681, w - 0.046, 1.699, WHITE, 0.083)
        win(m, -0.578, z + 0.81, 2.656, 1.396, 5, 1, WHITE, 0.873)
        trim(m, -0.578, 0.893, z + 1.831, 2.662, 0.057, WHITE, 0.069)
        frame(m, (-2, -0.799), (2, -0.799))
        entrance(m, 1.363, z, 0.924, WHITE, False)
        win(m, 1.363, z + 2.091, 0.926, 0.274, 1, 1, WHITE, 0.091)
        m.angles.pop()
        m.poly(
            [
                (a, b, z + c)
                for a, b, c in [
                    (-2.047, -0.957, 2.528),
                    (2.047, -0.957, 2.528),
                    (2.047, 0.089, 3.384),
                    (-2.047, 0.089, 3.384),
                ]
            ],
            (84, 77, 62),
            "tile",
        )
        trim(m, 0, 0.965, z + 2.405, 4.119, 0.143, SILL, 0.942)
        for t in (-1, 1):
            m.poly(
                [
                    (t * 2.042, -0.959, z + 2.516),
                    (t * 2.042, 0.013, z + 3.333),
                    (t * 2.042, 0.013, z + 2.517),
                ][::t],
                WHITE,
                "paint",
            )
        win(m, -0.68, e - 2.074, 1.874, 1.294, 3, 1, WHITE, 0.089)
        trim(m, -0.68, 0.107, e - 1.137, 1.874, 0.054, WHITE, 0.045)
    else:
        church_road_bay(m, n, x, z)
        door_c = {
            2: (78, 53, 44),
            8: (171, 144, 107),
            10: (144, 43, 36),
            14: (49, 61, 82),
            18: (59, 53, 66),
        }.get(n, WHITE)
        entrance(m, door, z + 0.046, 0.881, door_c, False)
        arch(
            m,
            door,
            z + 2.094,
            1.018,
            0.481,
            0.139,
            wall if n == 2 else WHITE,
            DARK,
            0.143,
        )
        if n == 10:
            trim(m, door, 0.172, z + 0.323, 0.691, 1.588, DARK, 0.075)
        if n == 12:
            trim(m, door - 0.741, 0.123, z + 1.384, 0.232, 0.162, INK, 0.169)
            trim(m, door - 0.741, 0.125, z + 1.078, 0.149, 0.232, GREY, 0.175)
        win(m, x, e - 2.085, 1.207, 1.49, 1, 1, WHITE, 0.092)
        trim(
            m,
            x,
            0.113,
            e - (0.979 if n in (6, 14, 16, 18) else 1.352),
            1.209,
            0.049,
            WHITE,
            0.044,
        )
        head = WHITE if n in (6, 14, 20) else (158, 133, 93) if n != 2 else wall
        for i in range(9):
            t = (i - 4) * 0.155
            trim(
                m,
                x + t,
                0.089,
                e - 0.539 - 0.044 * (t / 0.625) ** 2,
                0.15,
                0.155,
                head,
                0.114,
                "paint" if head == WHITE else role,
            )
        if n in (6, 14):
            for i in range(9):
                for sign in (-1, 1):
                    trim(
                        m,
                        x + sign * 0.751,
                        0.084,
                        e - 2.06 + i * 0.174,
                        0.197 if i % 2 else 0.096,
                        0.163,
                        WHITE,
                        0.119,
                    )
    # Chimney centres resolved from May 2024 last returns.
    if "stack" in s:
        a, b, top = s["stack"]
        m.box(a, b, ridge - 0.806, 0.611, 0.806, top - ridge + 0.756, BRICK, "brick")
        m.box(a, b, top - 0.155, 0.684, 0.855, 0.154, SILL, "paint")
        for u in (-0.175, 0.175):
            m.box(a, b + u, top - 0.011, 0.205, 0.186, 0.273, RED, "brick")
    # Use the surveyed far wall, never the continuation of the party line.
    a, b = min(pairwise(q), key=lambda p: p[1][0] - p[0][0] if p[0][1] > 13 else 0)
    span = frame(m, a, b)
    if span > 1.201:
        win(m, 0, z + 0.955, min(span - 0.362, 1.159), 0.748, 2, 1, WHITE, 0.097)
    m.angles.pop()
    church_road_lot(m, s)
    m.angles.pop()


def build(m, key):
    s = survey_detail(STUDY[key]["design"])
    if s["style"] == "church":
        return church_road(m, key, s)
    if s.get("crossed"):
        return crossed(m, key, s)
    if s.get("arm"):
        return hollow_arm(m, key, s)
    if s.get("bend"):
        return swift_bend(m, key, s)
    if s.get("flank"):
        return seventy_end(m, key, s)
    if s.get("corner_view"):
        return corner_houses(m, key, s)
    w, mid, axes = locality(s)
    q = (outlines()[key] - mid) @ axes
    site = sh.Polygon(q)
    n = s["number"]
    style = s["style"]
    z = s["ground"]
    colour = COLOURS[s["colour"]]
    brick = s["colour"] in ("red", "buff", "orange")
    mat = "brick" if brick else "paint"
    if n in ("H13", "H14"):
        # Cut opposing side walls, retaining original porch and fence datum.
        site = site.intersection(
            sh.box(
                -w / 2 + 0.349 if n == "H14" else -10,
                -2,
                w / 2 - 0.588 if n == "H13" else 10,
                18,
            )
        )
    if n == "35A":
        site = site.intersection(sh.box(-w * 0.5 + 0.398, -0.11, w * 0.5 + 0.1, 20))
    x, y, r, t = site.bounds
    split = s["split"] if s["split"] < t - 0.015 else t + 0.001
    eave = s["eave"]
    ridge = s["ridge"]
    h = eave - z
    # A street body with its own centre ridge, and, where the 1 m EA
    # samples fall away, an independently measured lower return.
    frame(m, s["a"], s["b"])
    bounds = (x - 0.01, y - 0.001, r + 0.01, split)
    base = z - 0.783
    if n in ("70A", "70B", "70C", "70D"):
        swift_seventy(m, s, site, w)
        m.angles.pop()
        return
    if n == "81":
        base = z + 2.804
        zone(
            m,
            site.intersection(sh.box(-1.181, y - 0.003, r + 0.02, t + 0.02)),
            (x - 0.01, y - 0.01, r + 0.01, t + 0.01),
            z - 0.778,
            base + 0.015,
            base + 0.015,
            colour,
            mat,
        )
        m.box(-2.409, 3.928, base - 0.109, 2.48, 7.94, 0.162, DARK, "plain")
    if n in ("80", "82"):
        longitudinal_hip(m, site, bounds, base, s, colour, mat)
    elif n in ("72", "74"):
        shared_hip(m, site, bounds, base, s, colour, mat, w)
    elif n == "92":
        side_hip(m, site, bounds, base, eave, ridge, colour, mat, n, w)
    else:
        fitted_zone(m, site, bounds, base, eave, ridge, colour, mat)
    if split < t:
        fitted_zone(
            m,
            site,
            (x - 0.01, split, r + 0.01, t + 0.013),
            base if n == "81" else z - 0.786,
            s["rear"],
            s["rear"],
            colour,
            mat,
        )
    if style in ("hip", "double") and s["colour"] != "red" and n != "80":
        trim(m, 0, 0.042, z - 0.442, w - 0.017, 3.104, BRICK, 0.073, "brick")
    if n in ("H13", "H14", "H15"):
        sloping_porch(m, s, w, h)
    elif n in ("23", "31A", "57", "74", "77", "79", "80", "91"):
        revisited(m, s, w, h)
    elif n == "82":
        eighty_two(m, s)
    elif s.get("inset_view"):
        terrace_insets(m, s)
    elif style == "hollow":
        hollow(m, s, w, h)
    elif style == "modern":
        modern(m, s, w, h)
    elif n == "119":
        end_villa(m, w, z, h)
    elif style in ("care", "villa"):
        villa(m, s, w, h)
    elif style == "bungalow":
        entrance(m, 0, z, 0.809, WHITE, False)
        win(m, -2.377, z + 0.719, 1.645, 1.196, 3, 2, WHITE, -1.148)
    elif style == "wings":
        width_steps(m, s, w, h)
    else:
        heritage(m, s, w, h)
    if n == "84":
        # Small roof light on the pitch, above the square two-storey bay.
        slope = (s["ridge"] - s["eave"]) * 2 / s["split"]
        for radius, c, rise in [(0.683, WHITE, 0.047), (0.57, SLATE, 0.062)]:
            pts = [
                (
                    u * radius,
                    v * radius + 2.571,
                    z + h + slope * (v * radius + 2.571) + rise,
                )
                for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ]
            m.poly(pts, c, "plain")
    inset = 0.398 if n == "35A" else 0
    if n in ("H13", "H14", "H15"):
        lo = -w / 2 + (0.349 if n == "H14" else 0)
        hi = w / 2 - (0.588 if n == "H13" else 0)
        trim(
            m, (lo + hi) / 2, 0.291, z + h - 0.204, hi - lo + 0.188, 0.186, WHITE, 0.298
        )
        trim(
            m, (lo + hi) / 2, 0.321, z + h - 0.063, hi - lo + 0.207, 0.111, DARK, 0.298
        )
    else:
        trim(m, inset / 2, 0.196, z + h - 0.107, w - inset, 0.127, DARK, 0.226)
        trim(m, inset - w * 0.481, 0.169, z - 0.117, 0.078, h + 0.098, SLATE, 0.096)
    if n in {
        "7",
        "13",
        "19",
        "29",
        "37",
        "41",
        "49",
        "55",
        "61",
        "69",
        "75",
        "83",
        "89",
        "10",
        "16",
        "92",
        "113",
        "119",
    }:
        cx = -w * 0.417 if s["door"] == 1 else w * 0.417
        sy = (y + split) * 0.5
        m.box(cx, sy, ridge - 0.472, 0.517, 0.688, 1.417, BRICK, "brick")
        m.box(cx, sy, ridge + 0.917, 0.636, 0.842, 0.123, SILL, "paint")
        for sign in (-1, 1):
            m.box(
                cx,
                sy + sign * 0.191,
                ridge + 1.037,
                0.207,
                0.207,
                0.295,
                BRICK,
                "brick",
            )
    if n == "95":
        sunroom(m, s)
    m.angles.pop()
    if n in ("82", "95"):
        return
    # Keep rear openings on exposed back walls, not internal party walls.
    edges = np.diff(q, axis=0)
    index = np.argmin(edges[:, 0])
    a, b = outlines()[key][index : index + 2]
    if q[index, 1] < t - 2.019 or np.linalg.norm(b - a) < 1.452:
        return
    span = frame(m, a, b)
    high = s["rear"] if split < t else eave
    for i in range(max(1, int(span / 2.494))):
        count = max(1, int(span / 2.494))
        u = span * ((i + 0.5) / count - 0.5)
        if high - z > 2.526:
            win(m, u, z + 0.811, 1.127, 1.201, 2, 2, WHITE, 0.129)
        if high - z > 5.097:
            win(m, u, high - 1.802, 1.092, 1.188, 2, 2, WHITE, 0.119)
    m.angles.pop()
