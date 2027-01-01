"""Britannia Road flats, west entrance elevation and six staggered rear bays."""

import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from city_millworks import pitch
from city_westplots import roof
from port_canal import trim
from precinct_gallery import sign
from precinct_north import rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/britannia.json").read_bytes())
KEYS = REPLACE = set(STUDY)
WHITE = (224, 219, 205)
CREAM = (213, 204, 183)
RED = (140, 62, 44)
DARK = (65, 49, 44)
ZINC = (94, 91, 87)
INK = (34, 33, 32)


def oriel(m, x):
    trim(m, x, 0.35, 6.62, 1.24, 1.563, WHITE, 0.41)
    win(m, x, 6.72, 0.902, 1.303, 1, 2, WHITE, 0.413)
    for s in [-1, 1]:
        a = x + s * 0.684
        b = x + s * 0.487
        m.poly(
            [
                (a, -0.059, 6.72),
                (b, -0.425, 6.72),
                (b, -0.425, 8.024),
                (a, -0.059, 8.024),
            ],
            (68, 79, 85),
            "glass",
        )
        rod(m, (b, -0.421, 6.6), (b, -0.421, 8.135), 0.042, WHITE)
    trim(m, x, 0.48, 6.534, 1.389, 0.098, ZINC, 0.5)
    m.poly(
        [
            (x - 0.694, -0.474, 8.126),
            (x + 0.694, -0.474, 8.126),
            (x + 0.463, -0.083, 8.663),
            (x - 0.463, -0.083, 8.663),
        ],
        ZINC,
        "paint",
    )


def entrance(m, x, n):
    trim(m, x, 0.096, 3.34, 1.56, 2.357, INK, 0.105)
    for side in (-1, 1):
        trim(m, x + 0.744 * side, 0.32, 3.307, 0.174, 2.352, CREAM, 0.34, "stone")
    for j in range(3):
        trim(
            m,
            x,
            0.718 - 0.18 * j,
            2.871 + 0.165 * j,
            1.598,
            0.167,
            DARK,
            0.779 - 0.18 * j,
            "brick",
        )
    trim(m, x, 0.366, 5.587, 1.714, 0.4, WHITE, 0.396)
    trim(m, x, 0.381, 5.601, 1.609, 0.343, INK)
    sign(m, "Flats " + str(n) + "-" + str(n + 5), x, 0.388, 5.77, 1.5, 0.159, WHITE)


def dormer(m, x):
    pitch(
        m,
        sh.box(x - 0.929, 0.598, x + 0.929, 3.949),
        12.418,
        x,
        14.552,
        0.484,
        WHITE,
        0,
        "paint",
    )
    win(m, x, 12.859, 1.419, 1.038, 2, 1, WHITE, -0.52)
    for s in [-1, 1]:
        rod(m, (x, 0.518, 14.563), (x + s * 0.999, 0.518, 14.063), 0.077, WHITE, 6)


def build(m, key):
    site = STUDY[key]
    q = np.array(site["outline"])
    o = q[3]
    u = q[4] - o
    u /= np.linalg.norm(u)
    p = sh.Polygon((np.array(site["solid_ring"]) - o) @ np.array([u, [-u[1], u[0]]]).T)
    m.angles.append((math.atan2(u[1], u[0]), *o))
    roof(m, p, 2.269, 3.427, DARK, ZINC, "brick")
    roof(m, p, 3.427, 6.116, CREAM, ZINC, "stone")
    pitch(m, p, 6.116, 6.091, 16.277, 0.675, RED, 1, "tile")
    for z in np.arange(6.312, 12.18, 0.207):
        trim(m, 21.349, 0.018, z, 42.702, 0.023, (116, 52, 38), 0.027)
    for z in np.arange(3.462, 6.12, 0.464):
        trim(m, 21.349, 0.02, z, 42.699, 0.025, (158, 147, 129), 0.025)
    trim(m, 21.349, 0.162, 12.019, 42.821, 0.211, WHITE, 0.254)
    trim(m, 21.349, 0.195, 12.198, 42.88, 0.106, ZINC, 0.237)
    for i, x in enumerate([7.313, 21.116, 34.968]):
        entrance(m, x, i * 6 + 1)
        for s in [-1, 1]:
            a = x + s * 2.161
            b = x + s * 5.029
            oriel(m, a)
            for z in [3.961, 6.759, 9.585]:
                if z != 6.759:
                    win(m, a, z, 0.817, 1.282, 1, 2, WHITE, 0.122)
                win(m, b, z, 1.616, 1.321, 2, 2, WHITE, 0.122)
            dx = x + s * 3.493
            rod(m, (dx, -0.093, 3.154), (dx, -0.093, 12.211), 0.049, WHITE, 8)
            for z in (4.522, 7.992, 10.827):
                trim(m, dx, 0.157, z, 0.115, 0.068, ZINC, 0.166)
            m.angles.append((math.pi, [7.53, 21.16, 34.83][i] + s * 3.07, 11.91))
            for z in (3.887, 6.779, 9.612):
                win(m, 0, z, 1.276, 1.24, 2, 2, WHITE, 0.119)
            m.angles.pop()
    for x in (2.57, 9.73, 12.74, 15.93, 18.84, 23.16, 26.07, 29.68, 32.29, 39.63):
        dormer(m, x)
    trim(m, 40.731, 0.143, 3.312, 1.502, 0.281, WHITE, 0.197)
    sign(m, "BRITANNIA ROAD", 40.731, 0.15, 3.454, 1.43, 0.127, INK)
    m.angles.pop()
