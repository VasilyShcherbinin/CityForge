"""Swift Road and Swift Hollow. Each design entry fixes a street orientation,
survey roof break, ridge, eave, rear return and observed or inferred detailing.
"""

import json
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


def build(m, key):
    s = survey_detail(STUDY[key]["design"])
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
    m.angles.pop()
    if n == "82":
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
