"""Bugle Street, from the Duke to the Catholic church.

Street address groupings, views and remaining uncertainty in studies/old-core/bugle.json.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from old_holyrood import beam
from old_landmarks import arch, lancet, strip, tube
from port_harbour import opening
from special_sites import Site
from west_gate import prism

CHURCH = "way/184117628"
EVENS = ("way/184117631", "way/184117657", "way/184117651")
TERRACE = "way/184120204"
RED_HOUSE = "way/184120217"
SCROLL = "way/184120212"
GABLE = "way/184120213"
START = {
    CHURCH: 0,
    EVENS[0]: 11,
    EVENS[1]: 6,
    EVENS[2]: 5,
    TERRACE: 15,
    RED_HOUSE: 3,
    SCROLL: 4,
    GABLE: 4,
}
KEYS = REPLACE = set(START)

WHITE = (228, 224, 211)
STONE = (195, 180, 155)
CREAM = (213, 207, 180)
BUFF = (191, 164, 112)
ASH = (168, 155, 132)
LEAD = (76, 75, 71)
IRON = (39, 40, 39)
SLATE = (72, 71, 69)
OAK = (102, 60, 45)
RED = (142, 77, 53)
SAGE = (118, 150, 117)
SAND = (160, 128, 91)


@lru_cache(maxsize=1)
def survey():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in data["extension"] if r["id"] in KEYS}


def region(shape, x0=-40, x1=60, y0=-40, y1=60):
    return shape.intersection(sh.box(x0, y0, x1, y1))


def sphere(m, x, y, z, r, c):
    tube(
        m,
        x,
        y,
        [
            (z + v * r, k * r)
            for v, k in [
                (-0.94, 0.287),
                (-0.72, 0.69),
                (-0.32, 0.949),
                (0.21, 0.987),
                (0.71, 0.706),
                (0.949, 0.341),
            ]
        ],
        c,
        10,
        "ashlar",
    )


def figure(m, x, z):
    # 1962 memorial above the south porch. Model the stone drapery and two
    # heads in relief rather than the original block silhouette.
    tube(
        m,
        x,
        -0.239,
        [
            (z - 0.338, 0.196),
            (z - 0.194, 0.36),
            (z - 0.132, 0.36),
            (z - 0.097, 0.442),
            (z, 0.442),
        ],
        ASH,
        14,
        "ashlar",
    )
    tube(
        m,
        x,
        -0.251,
        [
            (z, 0.32),
            (z + 0.182, 0.316),
            (z + 0.876, 0.19),
            (z + 1.302, 0.264),
            (z + 1.493, 0.159),
        ],
        STONE,
        14,
        "ashlar",
    )
    for i in range(-3, 4):
        beam(
            m,
            (x + 0.082 * i, -0.511 + abs(i) * 0.018, z + 0.09),
            (x + 0.041 * i - 0.079, -0.421, z + 1.126),
            0.046,
            WHITE if i % 2 else STONE,
        )
    sphere(m, x - 0.037, -0.254, z + 1.61, 0.166, STONE)
    sphere(m, x - 0.038, -0.211, z + 1.69, 0.141, ASH)
    sphere(m, x - 0.045, -0.393, z + 1.594, 0.037, STONE)
    for s in (-1, 1):
        beam(
            m,
            (x + 0.209 * s, -0.271, z + 1.341),
            (x + 0.271 * s, -0.409, z + 0.992),
            0.097,
            STONE,
        )
        beam(
            m,
            (x + 0.271 * s, -0.409, z + 0.992),
            (x + 0.062, -0.544, z + 1.19 + 0.092 * s),
            0.081,
            WHITE,
        )
    tube(
        m,
        x + 0.163,
        -0.481,
        [(z + 0.977, 0.134), (z + 1.293, 0.081), (z + 1.408, 0.102)],
        STONE,
        8,
        "ashlar",
    )
    sphere(m, x + 0.153, -0.482, z + 1.476, 0.091, STONE)


def mullioned(m, x, sill, w, h, index):
    # Nested archivolts, two narrow lights with trefoils and a pierced head.
    for j, c in enumerate([ASH, WHITE, STONE, (127, 117, 101), CREAM, IRON]):
        r = (5 - j) * 0.048
        arch(m, x, 0.021 + 0.023 * j, sill, w + 2 * r, h + r, c, "ashlar")
    spring = h - 0.61 * w
    for sign in (-1, 1):
        q = x + sign * w * 0.239
        arch(m, q, 0.147, sill, w * 0.478, spring + 0.332, WHITE, "ashlar")
        arch(m, q, 0.162, sill, w * 0.41, spring + 0.214, (49, 56, 59), "glass")
        for z in np.linspace(sill + 0.458, sill + spring - 0.157, 6):
            strip(m, (q - 0.196 * w, z), (q + 0.196 * w, z), 0.178, 0.027, LEAD)
        strip(m, (q, sill), (q, sill + spring + 0.166), 0.179, 0.019, LEAD)
        m.box(
            x + sign * (w / 2 + 0.082),
            -0.073,
            sill,
            0.107,
            0.189,
            spring,
            STONE,
            "ashlar",
        )
        sphere(m, x + sign * (w / 2 + 0.143), -0.174, sill + spring + 0.058, 0.102, ASH)
        for d in (-1, 1):
            strip(
                m,
                (q + d * 0.168 * w, sill + spring - 0.306),
                (q, sill + spring + 0.183),
                0.187,
                0.041,
                CREAM,
            )
    m.box(x, -0.117, sill, 0.094, 0.208, spring + 0.263, STONE, "ashlar")
    centre = sill + spring + 0.491
    lobes = 3 + (index % 2)
    for j in range(lobes):
        a = math.pi / 2 + j * math.tau / lobes
        m.ring(
            x + 0.152 * math.cos(a),
            -0.197,
            centre + 0.154 * math.sin(a),
            0.081,
            0.157,
            CREAM,
            14,
        )
    for s in (-1, 1):
        strip(
            m,
            (x + s * w * 0.217, sill + spring + 0.249),
            (x, sill + h - 0.092),
            0.188,
            0.06,
            STONE,
        )


def church(m, shape, w):
    # West-facing Bugle Street elevation. Liturgical east points north.
    # Three-bay lowered sanctuary and narrow aisles precede the seven-bay nave.
    choir = region(shape, x1=9.91)
    prism(
        m,
        region(choir, y1=10.46),
        -0.816,
        11.624,
        BUFF,
        "brick",
        axis=1,
        ridge=4.82,
        rise=0.917,
    )
    prism(
        m,
        region(choir, y0=10.46),
        -0.816,
        5.211,
        BUFF,
        "brick",
        axis=1,
        ridge=12.71,
        rise=0.282,
    )
    prism(
        m,
        region(shape, x0=9.91, x1=30.691),
        -0.881,
        13.569,
        BUFF,
        "brick",
        axis=1,
        ridge=5.23,
        rise=0.872,
    )
    prism(
        m,
        region(shape, x0=30.691),
        -0.869,
        12.347,
        BUFF,
        "brick",
        axis=1,
        ridge=5.23,
        rise=0.894,
    )
    # Low sanctuary aisle and paired clerestory lights.
    m.box(4.931, 0.766, -0.621, 9.846, 1.832, 5.018, BUFF, "brick")
    m.poly(
        [
            (0, -0.241, 4.397),
            (9.892, -0.241, 4.397),
            (9.892, 2.718, 5.88),
            (0, 2.718, 5.88),
        ],
        SLATE,
        "tile",
    )
    for q in [1.514, 4.651, 7.853]:
        arch(m, q, 0.188, 1.447, 1.019, 2.081, STONE, "ashlar")
        arch(m, q, 0.209, 1.447, 0.811, 1.928, (58, 59, 58), "glass")
        for s in [-1, 1]:
            opening(m, q + s * 0.462, 0.052, 5.634, 0.583, 1.022, 2, 2, STONE)
    m.angles.append((-math.pi / 2, 0, 5.179))
    lancet(m, 0, 2.568, 4.102, 5.968, 5)
    m.angles.pop()
    for face in (0, 1):
        m.angles.append((face * math.pi, 20.301, face * 10.475))
        for j, q in enumerate(np.linspace(-8.867, 8.867, 7)):
            mullioned(m, q, 1.748, 1.26, 4.889, j)
        for z, d, h in [
            (0, 0.201, 0.284),
            (1.543, 0.287, 0.174),
            (8.388, 0.189, 0.156),
            (8.739, 0.223, 0.164),
            (8.943, 0.286, 0.119),
        ]:
            m.box(0, -0.082, z, 20.813, d, h, STONE, "ashlar")
        for q in np.linspace(-9.96, 9.96, 22):
            m.box(q, -0.163, 8.481, 0.236, 0.272, 0.288, STONE, "ashlar")
            sphere(m, q, -0.282, 8.562, 0.112, CREAM)
        for q in (-10.293, 10.293):
            tube(
                m,
                q,
                -0.014,
                [
                    (-0.58, 0.246),
                    (0.36, 0.246),
                    (0.55, 0.174),
                    (8.378, 0.174),
                    (8.718, 0.243),
                    (8.942, 0.243),
                ],
                STONE,
                12,
                "ashlar",
            )
        m.angles.pop()
    # Deep chamfered stone portal, panelled timber door and statue on a corbel.
    x = 32.182
    for j, c in enumerate([ASH, STONE, WHITE, ASH, CREAM, STONE, IRON, OAK]):
        r = 0.373 - j * 0.053
        arch(
            m,
            x,
            0.061 + j * 0.031,
            -0.081,
            1.662 + 2 * r,
            3.819 + r,
            c,
            "ashlar" if j < 6 else "paint",
        )
    for s in (-1, 1):
        for j in range(3):
            q = x + s * (0.909 + 0.123 * j)
            tube(
                m,
                q,
                -0.194 + j * 0.031,
                [
                    (-0.231, 0.086),
                    (0.299, 0.086),
                    (0.384, 0.059),
                    (2.682, 0.059),
                    (2.797, 0.091),
                    (2.883, 0.091),
                ],
                STONE,
                8,
                "ashlar",
            )
        m.box(x + s * 0.371, -0.301, 0.451, 0.527, 0.048, 0.562, (75, 46, 37))
        m.box(x + s * 0.385, -0.303, 1.211, 0.41, 0.063, 0.78, (156, 148, 125))
    m.box(x, -0.303, 0, 0.032, 0.032, 3.609, IRON)
    m.box(x, -0.198, -0.19, 2.192, 0.453, 0.211, STONE, "ashlar")
    figure(m, x, 4.529)
    for q in (30.918, 33.837):
        tube(m, q, -0.106, [(-0.47, 0.063), (7.503, 0.063), (7.681, 0.107)], IRON, 8)
    # Blind south gable. Raised cross and the two roof finials.
    m.angles.append((math.pi / 2, w, 5.234))
    for s in (-1, 1):
        strip(m, (s * 5.236, 7.619), (0, 12.334), 0.142, 0.152, STONE)
    m.box(0, -0.036, 5.102, 0.175, 0.143, 4.057, BUFF, "brick")
    m.box(0, -0.04, 7.931, 2.277, 0.151, 0.178, BUFF, "brick")
    m.angles.pop()
    for q, h in ((w, 12.237), (30.662, 13.462), (9.89, 13.462)):
        m.box(q, 5.23, h, 0.124, 0.139, 0.643, STONE, "ashlar")
        m.box(q, 5.23, h + 0.432, 0.128, 0.416, 0.103, STONE, "ashlar")
    # Short garden wall and spear railing follow the church's south return.
    m.box(w + 0.161, 2.496, -0.86, 0.34, 4.971, 1.063, ASH, "stone")
    for y in (0.362, 4.848):
        m.box(w + 0.136, y, -0.852, 0.469, 0.522, 3.046, ASH, "ashlar")
        m.box(w + 0.144, y, 2.193, 0.53, 0.578, 0.157, STONE, "ashlar")
    for y in np.linspace(0.683, 4.518, 29):
        m.box(w + 0.214, y, 0.14, 0.027, 0.029, 1.891, IRON)
    for h in (1.821, 0.581):
        m.box(w + 0.189, 2.548, h, 0.064, 4.272, 0.061, IRON)
    m.box(w + 0.261, 1.932, 0.601, 0.071, 2.094, 0.807, (155, 58, 44))
    for j in range(3):
        m.box(w + 0.313, 1.886, 0.913 + 0.108 * j, 0.028, 1.1 - 0.221 * j, 0.024, WHITE)


def entry(m, x, c):
    m.box(x, -0.037, 1.841, 1.336, 0.151, 0.948, WHITE)
    m.box(x, -0.072, -0.25, 1.093, 0.107, 2.454, IRON)
    for a, b in pairwise(np.linspace(0, math.pi, 13)):
        m.poly(
            [
                (x, -0.144, 2.167),
                (x + 0.524 * math.cos(a), -0.144, 2.167 + 0.524 * math.sin(a)),
                (x + 0.524 * math.cos(b), -0.144, 2.167 + 0.524 * math.sin(b)),
            ],
            IRON,
        )
    m.box(x, -0.146, -0.23, 1.03, 0.058, 2.39, c)
    for q in (x - 0.277, x + 0.277):
        for z in (0.27, 1.189):
            m.box(q, -0.178, z, 0.388, 0.027, 0.776, c)
    m.box(x, -0.202, 0.975, 0.291, 0.042, 0.068, BUFF)
    for q in (x - 0.654, x + 0.654):
        m.box(q, -0.097, -0.296, 0.17, 0.277, 3.048, WHITE)
        m.box(q, -0.102, 2.58, 0.24, 0.329, 0.112, WHITE)
    m.box(x, -0.139, 2.754, 1.641, 0.483, 0.167, WHITE)
    m.box(x, -0.163, -0.383, 1.414, 0.48, 0.504, STONE)


def string(m, w, h):
    for dz, d, t in [(0, 0.184, 0.116), (0.139, 0.27, 0.083)]:
        m.box(w / 2, -0.028, h + dz, w, d, t, WHITE)


def even(m, key, shape, w):
    prism(m, region(shape, y1=8.88), -0.95, 11.01, CREAM, axis=1, ridge=4.12, rise=0.49)
    prism(m, region(shape, y0=8.88), -0.95, 4.639, CREAM)
    m.box(w / 2, 0.109, 8.766, w, 0.276, 0.929, CREAM)
    for z in (0.335, 3.354, 6.679, 9.492):
        string(m, w, z)
    entry(m, w * 0.226, (IRON, (197, 149, 56), IRON)[EVENS.index(key)])
    for z, h in [(1.172, 1.829), (4.21, 1.92), (7.221, 1.31)]:
        opening(m, w * 0.65, 0.052, z, 1.236, h, 3, 4, WHITE)
    tube(
        m, w - 0.096, -0.107, [(-0.42, 0.056), (9.262, 0.056), (9.398, 0.107)], IRON, 8
    )
    m.box(0.466, 4.14, 9.227, 0.748, 1.374, 2.463, RED, "brick")
    for y in (3.737, 4.148, 4.572):
        tube(m, 0.431, y, [(11.682, 0.126), (12.186, 0.132), (12.242, 0.156)], RED, 10)


def terrace(m, shape):
    prism(m, region(shape, x1=7), -0.93, 8.63, CREAM)
    prism(m, region(shape, x0=7, x1=13.42), -0.93, 8.95, WHITE)
    prism(m, region(shape, x0=13.42), -0.93, 11.94, WHITE, axis=0, ridge=17, rise=0.8)
    string(m, 6.952, 8.491)
    for z in (3.362, 6.364):
        for x in (1.71, 5.274):
            opening(m, x, 0.069, z, 1.646, 1.478, 3, 2)
    entry(m, 1.056, IRON)
    m.box(4.225, -0.06, 0, 4.319, 0.226, 2.613, LEAD)
    m.angles.append((0.009, 7.08, -0.863))
    entry(m, 5.041, IRON)
    m.box(1.93, -0.044, -0.217, 2.981, 0.15, 2.781, LEAD)
    for z in np.arange(0.116, 2.59, 0.217):
        m.box(1.932, -0.135, z, 2.931, 0.047, 0.028, IRON)
    for x in (1.523, 4.837):
        opening(m, x, 0.04, 6.721, 1.092, 1.439, 3, 4)
    m.box(3.183, -0.209, 3.027, 3.242, 0.522, 2.569, CREAM)
    for x in (2.168, 3.184, 4.2):
        opening(m, x, 0.484, 3.383, 0.831, 1.894, 2, 4)
    string(m, 6.329, 8.835)
    m.angles.pop()
    m.angles.append((0.07166, 13.42, -0.804))
    entry(m, 5.061, IRON)
    for x in (1.07, 3.062):
        opening(m, x, 0.057, 0.748, 1.163, 1.721, 3, 4)
    for x in (1.576, 4.627):
        m.box(x, -0.217, 3.124, 2.653, 0.609, 5.472, IRON)
        for z in (3.51, 6.447):
            for q in (x - 0.802, x, x + 0.802):
                opening(m, q, 0.536, z, 0.657, 1.81, 2, 4, WHITE)
            for q in (x - 0.807, x, x + 0.807):
                m.box(q, -0.524, z - 0.317, 0.701, 0.054, 0.267, WHITE)
        m.box(x, -0.284, 8.597, 2.791, 0.778, 0.149, IRON)
    string(m, 6.163, 8.814)
    m.angles.pop()


def west(m, key, shape, w):
    height, ridge, pitch, color = {
        RED_HOUSE: (10.55, 3.9, 0.64, RED),
        SCROLL: (9.08, 2.63, 0.46, CREAM),
        GABLE: (13.37, 4.9, 0.58, BUFF),
    }[key]
    prism(
        m,
        region(shape, y1=10.26),
        -0.936,
        height,
        color,
        "brick",
        ridge=ridge,
        rise=pitch,
    )
    prism(
        m,
        region(shape, y0=10.26),
        -0.936,
        5.31 if key == RED_HOUSE else 3.87,
        color,
        "brick",
    )
    if key == GABLE:
        m.box(1.963, -0.091, -0.691, 3.926, 0.294, 10.884, WHITE)
        m.angles.append((0, 0, -0.247))
        entry(m, 0.889, (42, 61, 87))
        for x, z, l in [(2.709, 0.749, 1.773), (1.938, 4.039, 3.19)]:
            opening(m, x, 0.055, z, l, 1.923, 6, 4)
        for x in (0.846, 1.922, 2.998):
            arch(m, x, 0.081, 7.235, 0.812, 1.944, LEAD if x == 1.922 else CREAM)
        opening(m, 1.922, 0.117, 7.291, 0.691, 1.39, 2, 4)
        string(m, 3.91, 9.987)
        m.angles.pop()
        entry(m, 5.148, IRON)
        for z in (0.79, 4.267, 7.639):
            for x in (5.142, 7.141, 9.089):
                if x < 6 and z < 1:
                    continue
                opening(m, x, 0.066, z, 1.107, 1.92, 3, 4)
        arch(m, 6.031, 0.112, 10.294, 1.587, 1.727, IRON)
        opening(m, 6.031, 0.149, 10.299, 1.316, 1.139, 4, 2)
        return
    red = key == RED_HOUSE
    entry(m, w * 0.818, (134, 48, 37) if red else (45, 94, 66))
    for z, h in (
        [(0.807, 1.841), (4.043, 1.759), (7.164, 1.331)]
        if red
        else [(0.772, 1.671), (3.727, 1.531)]
    ):
        for x in (w * 0.179, w * 0.502, w * 0.818):
            if z < 1 and x > w * 0.7:
                continue
            opening(m, x, 0.06, z, 1.077, h, 3, 4)
            m.box(x, -0.098, z + h + 0.057, 0.208, 0.171, 0.166, WHITE)
            if not red and z < 1:
                m.box(x, -0.19, 0.536, 1.239, 0.299, 0.183, SAGE)
                for q in np.linspace(x - 0.46, x + 0.46, 6):
                    sphere(m, q, -0.262, 0.791, 0.134, SAGE)
    if red:
        m.box(w * 0.5, 0.087, 7.874, w, 0.242, 0.862, RED, "brick")
        string(m, w, 8.581)
        for x in np.linspace(0.08, w * 0.676, 31):
            m.box(x, -0.337, -0.315, 0.028, 0.026, 1.327, IRON)
        m.box(w * 0.343, -0.336, 0.901, w * 0.682, 0.041, 0.056, IRON)
    else:
        opening(m, w * 0.5, 0.189, 6.393, 1.056, 1.369, 3, 4)
        m.box(w * 0.5, -0.041, -0.568, w, 0.153, 0.914, SAGE)
        string(m, w, 5.996)
        pts = [
            (0, 9.521),
            (0.413, 9.431),
            (0.699, 9.131),
            (0.964, 8.553),
            (1.081, 8.189),
            (1.589, 7.757),
            (2.262, 7.523),
            (2.789, 7.48),
        ]
        for s in (-1, 1):
            for a, b in pairwise(pts):
                v, t = [(w * 0.5 + s * x, z) for x, z in (a, b)]
                u, r = sorted((v, t))
                m.poly(
                    [
                        (u[0], -0.12, 6.016),
                        (r[0], -0.12, 6.016),
                        (r[0], -0.12, r[1]),
                        (u[0], -0.12, u[1]),
                    ],
                    CREAM,
                    "brick",
                )
                strip(m, v, t, 0.171, 0.181, WHITE)


def build(m, key):
    r = survey()[key]
    p = np.array(r["outline"][0])
    i = START[key]
    x, y = p[i]
    a = math.atan2(*(p[i + 1] - p[i])[::-1])
    c, s = math.cos(a), math.sin(a)
    loc = (p - [x, y]) @ np.array([[c, -s], [s, c]])
    site = Site(x, y, r["ground"], a)
    w = loc[i + 1, 0]
    shape = sh.Polygon(loc)
    if key == CHURCH:
        church(site, shape, w)
    elif key in EVENS:
        even(site, key, shape, w)
    elif key == TERRACE:
        terrace(site, shape)
    else:
        west(site, key, shape, w)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
