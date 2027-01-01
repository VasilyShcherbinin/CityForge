"""Retain both v2 churches. Dress the entrances and the Pear Tree churchyard."""

import json
import math
from itertools import pairwise
from pathlib import Path


REGISTER = json.loads(Path("studies/city-pass/parish.json").read_bytes())
KEYS = set(REGISTER)
REPLACE = set()
IRON = (46, 47, 44)
EDGE = (163, 157, 143)
SLATE = (122, 122, 118)
PALE = (194, 189, 170)


def steps(m, width, z):
    for j in range(3):
        m.box(
            0,
            -0.714 - j * 0.317,
            z - 0.648,
            width + j * 0.17,
            1.435 - j * 0.012,
            0.643 - j * 0.109,
            EDGE,
            "stone",
        )
        m.box(
            0,
            -1.431 - j * 0.31,
            z - 0.061 - j * 0.109,
            width + j * 0.17,
            0.051,
            0.047,
            PALE,
            "ashlar",
        )


def notice(m, x, y, z, width, paper):
    m.box(x, y, z, width, 0.14, 1.03, (74, 59, 49), "paint")
    m.box(x, y - 0.077, z + 0.049, width - 0.093, 0.025, 0.928, (39, 54, 68), "paint")
    for sign in (-1, 1):
        m.box(
            x + sign * width * 0.233,
            y - 0.092,
            z + 0.211,
            width * 0.391,
            0.017,
            0.576,
            paper if sign > 0 else (193, 194, 183),
            "paint",
        )
    m.box(x, y - 0.013, z + 1.019, width + 0.073, 0.22, 0.044, IRON, "paint")


def mary(m):
    from precinct_north import rod

    # West portal and south tower steps are registered to the local axes in
    # cityforge.ocean.itchen.church, including its west-face midpoint.
    a = -math.atan2(0.98, 11.93)
    m.angles.append((a, -363.96, 818.335))
    m.angles.append((-math.pi / 2, 0, 0))
    steps(m, 3.47, 4.94)
    for sign in (-1, 1):
        notice(
            m,
            sign * 2.685,
            -0.193,
            5.96,
            1.277,
            (208, 193, 151) if sign < 0 else (92, 111, 126),
        )
    # Swan-neck lantern beside the entrance, not on the road.
    x, y = -2.116, -2.491
    for r, z, h in [
        (0.133, 4.246, 5.845),
        (0.091, 5.779, 9.831),
        (0.156, 5.822, 5.981),
        (0.113, 9.417, 9.52),
    ]:
        rod(m, (x, y, z), (x, y, h), r, IRON, 9)
    pts = [
        (x, y, 9.755),
        (x - 0.14, y, 10.325),
        (x - 0.079, y, 10.876),
        (x + 0.137, y, 11.118),
        (x + 0.467, y, 11.215),
        (x + 0.861, y, 11.207),
        (x + 1.035, y, 11.061),
        (x + 1.035, y, 10.819),
    ]
    for u, v in pairwise(pts):
        rod(m, u, v, 0.04, IRON)
    rod(m, (x + 1.035, y, 10.299), (x + 1.035, y, 10.761), 0.189, (219, 208, 166), 8)
    rod(m, (x + 1.035, y, 10.752), (x + 1.035, y, 10.842), 0.239, IRON, 8)
    m.angles.pop()
    m.angles.append((0, 5.25, -14.8))
    steps(m, 3.854, 4.945)
    m.angles.pop()
    m.angles.pop()


def memorial(m, x, y, z, width, h, style, colour):
    from precinct_north import rod

    m.box(x, y, z - 0.326, 0.537, width + 0.19, 0.496, SLATE, "stone")
    m.box(x, y, z + 0.151, 0.319, width + 0.099, 0.108, colour, "ashlar")
    if style == 0:
        m.box(x, y, z + 0.211, 0.198, width * 0.27, h, colour, "stone")
        m.box(x, y, z + h * 0.78, 0.214, width, 0.186, colour, "stone")
        return
    m.box(x, y, z + 0.226, 0.158, width, h - 0.22, colour, "stone")
    if style == 1:
        rod(
            m,
            (x - 0.078, y, z + h),
            (x + 0.078, y, z + h),
            width * 0.49,
            colour,
            16,
            "stone",
        )
    else:
        m.box(x, y, z + h, 0.185, width + 0.052, 0.087, colour, "stone")
    m.box(
        x - 0.081,
        y,
        z + 0.379,
        0.016,
        width * 0.77,
        h * 0.42,
        tuple(c - 17 for c in colour),
        "stone",
    )


def pear(m):
    # West door and glazed upper roundel are in the original mesh.
    m.angles.append((-math.pi / 2 - 0.049, 1118.529, 962.85))
    notice(m, 1.461, -0.218, 29.738, 0.671, (191, 125, 73))
    for x in (-1.92, 1.92):
        m.box(x, -0.215, 28.217, 0.547, 0.829, 4.97, EDGE, "stone")
        for z in (29.318, 31.84, 33.161):
            m.box(x, -0.231, z, 0.598, 0.884, 0.102, PALE, "ashlar")
    for i in range(4):
        m.box(
            0,
            -0.594 - i * 0.583,
            28.228,
            2.384,
            0.576,
            0.436 + i * 0.044,
            SLATE,
            "stone",
        )
    m.angles.pop()
    # Keep the curved path to the west porch clear. Individual memorials
    # are anonymous and illustrative, with no inscriptions or claimed IDs.
    for j, (x, y, z) in enumerate(
        [
            (1113.3, 965.83, 29.1),
            (1116.13, 966.59, 28.98),
            (1114.67, 968.03, 29.13),
            (1116.14, 969.91, 29.07),
            (1115.97, 973.21, 29.18),
            (1110.65, 966.87, 29.18),
            (1112.27, 971.15, 29.27),
            (1120.13, 975.65, 29.23),
            (1118.57, 976.61, 29.26),
            (1112.53, 956.33, 29.04),
            (1113.89, 957.68, 28.934),
            (1116.25, 951.07, 28.806),
            (1117.45, 949.84, 28.83),
            (1111.04, 953.18, 29.01),
            (1114.13, 949.37, 28.94),
            (1114.19, 952.77, 28.99),
            (1129.18, 944.52, 28.3),
            (1131.65, 944.06, 28.14),
            (1135.91, 943.92, 28.13),
            (1133.76, 942.27, 28.13),
        ]
    ):
        memorial(
            m,
            x,
            y,
            z,
            0.58 + 0.051 * (j % 5),
            1.63 if j % 8 == 0 else 0.76 + (j * 7 % 9) * 0.061,
            [1, 2, 1, 1, 2, 0, 1, 2, 0][j % 9],
            (EDGE, SLATE, PALE)[j % 3],
        )
    # Small cross finials on the paired gables facing the south path.
    for x, y, z in [(1127.6, 948.64, 37.55), (1134.22, 948.32, 37.15)]:
        m.box(x, y, z - 0.092, 0.101, 0.107, 0.749, EDGE, "ashlar")
        m.box(x, y, z + 0.365, 0.501, 0.102, 0.097, EDGE, "ashlar")


def build(m, key):
    if key == "way/185281223":
        mary(m)
    elif key == "way/66084295":
        pear(m)
    else:
        raise KeyError(key)
