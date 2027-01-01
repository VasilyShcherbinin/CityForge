"""St Mary's Place. Three individual buildings, local street frames and ODN heights."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_obelisk import gable, hipped
from city_swift import DARK, WHITE, locality
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/marysplace.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


BUFF = (185, 146, 93)
RED = (150, 76, 49)
CLAY = (139, 71, 51)
SAND = (197, 178, 132)
ALLOY = (153, 156, 154)
IVORY = (204, 202, 193)
GLASS = (62, 74, 84)
SLATE = (72, 71, 65)
ASH = (146, 138, 119)
DARKRED = (117, 61, 47)


def blockers():
    s = next(v["design"] for v in STUDY.values() if v["design"]["style"] == "surgery")
    _, cen, ax = locality(s)
    return [
        (*(cen + ax @ np.array([x, y])), r)
        for x, y, r in [
            *[(x, -0.312, 0.198) for x in np.arange(3.125, 9.788, 0.39)],
            *[(9.655, y, 0.182) for y in np.arange(0.034, 4.424, 0.39)],
            (10.355, 1.947, 0.386),
        ]
    ]


def office(m, p):
    # The access lane reaches the footprint. Keep pillars on the site by
    # setting the entrance back, leaving the stair stack out in front.
    hipped(
        m, p, (-12.849, -0.048, 15.471, 14.673), 8.125, 20.431, 24.309, BUFF, "brick"
    )
    zone(
        m,
        p.difference(sh.box(-1.558, -1, 4.145, 2.17)),
        (-13, -1, 16, 16),
        3.659,
        8.141,
        8.141,
        RED,
    )
    # Open the central entrance under the stair above.
    x0 = 1.418
    for z in (8.058, 11.293, 14.508, 17.726):
        trim(m, 0, 0.068, z, 25.633, 0.197, RED, 0.119, "brick")
    trim(m, 0, 0.132, 20.271, 25.663, 0.207, WHITE, 0.227)
    for i, x in enumerate((-11.292, -8.629, -5.957, -3.285, 5.704, 8.397, 11.092)):
        for j, z in enumerate((8.437, 11.671, 14.889, 18.182)):
            top = j == 3
            width = 2.029 if top else 1.43
            win(m, x, z, width, 1.502, 2 if top else 1, 1, DARK, 0.144, GLASS)
            trim(m, x, 0.184, z + 1.569, width + 0.281, 0.206, RED, 0.217, "brick")
            if not top:
                for hand in (-1, 1):
                    trim(
                        m,
                        x + hand * 0.992,
                        0.061,
                        z - 0.149,
                        0.278,
                        1.731,
                        BUFF,
                        0.115,
                        "brick",
                    )
        win(m, x, 5.074, 1.924, 2.398, 3, 2, DARK, 0.153, GLASS)
        trim(m, x, 0.171, 7.574, 2.13, 0.189, RED, 0.241, "brick")
        for u in np.linspace(x - 0.883, x + 0.883, 9):
            trim(m, u, 0.193, 5.046, 0.024, 2.439, IVORY, 0.043)
        for z in (5.568, 6.893):
            for u in np.linspace(x - 0.77, x + 0.77, 8):
                for hand in (-1, 1):
                    rod(
                        m,
                        (u - 0.108, -0.218, z - 0.126 * hand),
                        (u + 0.108, -0.218, z + 0.126 * hand),
                        0.014,
                        IVORY,
                        4,
                    )
        if i in (0, 2, 5):
            gable(m, x, -1.21, 21.08, 1.8, 0.634, SLATE)
            win(m, x, 21.131, 0.517, 0.299, 2, 1, WHITE, -1.099, GLASS)

    # Continuous glazed stair in the gabled projection and a tiled canopy.
    trim(m, x0, 0.242, 7.836, 5.96, 12.743, BUFF, 0.438, "brick")
    for z in (8.058, 11.293, 14.508, 17.726):
        trim(m, x0, 0.309, z, 5.98, 0.184, RED, 0.114, "brick")
    gable(m, x0, 0.336, 20.517, 6.349, 1.564, BUFF)
    win(m, x0, 8.01, 1.335, 11.831, 1, 8, DARK, 0.423, GLASS)
    trim(m, x0, 0.478, 19.872, 1.608, 0.181, RED, 0.253, "brick")
    for hand in (-1, 1):
        trim(m, x0 + hand * 0.798, 0.395, 8.063, 0.136, 11.982, RED, 0.175, "brick")
    for x in (-0.967, 1.858, 3.483):
        trim(m, x, -0.328, 4.431, 0.395, 0.517, WHITE, 0.402)
        rod(m, (x, 0.538, 4.881), (x, 0.538, 7.691), 0.138, WHITE, 12)
        trim(m, x, -0.295, 7.509, 0.467, 0.248, WHITE, 0.479)
    trim(m, x0, -0.116, 7.682, 5.657, 0.217, SLATE, 2.166, "tile")
    gable(m, 2.694, -0.021, 7.73, 2.021, 0.718, WHITE)
    win(m, 2.696, 4.75, 1.608, 2.643, 2, 1, DARK, -1.956, GLASS)
    trim(m, 0.576, -1.967, 5.611, 1.128, 1.323, ASH, 0.248)
    for x in (-12.63, 12.589):
        trim(m, x, 0.163, 4.439, 0.117, 15.828, DARK, 0.162)
    for a, b, num in ((10, 11, 7), (0, 1, 2), (2, 3, 2), (6, 7, 2), (8, 9, 1)):
        q = list(p.exterior.coords)
        span = frame(m, q[a], q[b])
        for i in range(num):
            x = span * ((i + 0.5) / num - 0.5)
            for z in (5.627, 8.439, 11.673, 14.892, 18.191):
                win(m, x, z, 1.294, 1.517, 1, 1, DARK, 0.149, GLASS)
        for z in (8.058, 11.293, 14.508, 17.726):
            trim(m, 0, 0.068, z, span, 0.197, RED, 0.139, "brick")
        m.angles.pop()


def hall(m, p):
    # Detached skew ridge near the north wall and short northern slope.
    # Sightline from across the street runs into the old driving grid.
    # Recess the ramp within the surveyed frontage.
    q = p.difference(sh.box(2.332, -1, 5.716, 1.483))
    zone(m, q, (-9, -1, 9, 21), 3.743, 7.548, 7.548, DARKRED)
    zone(
        m,
        p.intersection(sh.box(-9, -1, -5.793, 22)),
        (-8.329, -1, -3.257, 21),
        7.538,
        7.951,
        10.951,
        DARKRED,
    )
    zone(
        m,
        p.intersection(sh.box(-5.793, -1, 9, 22)),
        (-19.712, -1, 8.126, 21),
        7.538,
        8.122,
        10.968,
        DARKRED,
    )
    for x in (-5.892, -2.764, 0.371):
        win(m, x, 5.427, 2.234, 1.42, 4, 3, IVORY, 0.168, GLASS)
        trim(m, x, 0.109, 4.953, 2.332, 0.44, (171, 182, 178), 0.143)
        trim(m, x, 0.201, 4.931, 2.406, 0.077, WHITE, 0.244)
    trim(m, -1.183, 0.169, 5.362, 0.78, 1.354, DARK, 0.221)
    trim(m, -1.183, 0.187, 5.441, 0.677, 1.189, (227, 142, 53), 0.072)
    for i in range(4):
        trim(
            m,
            -1.183,
            0.207,
            6.379 - 0.244 * i,
            0.601 - 0.063 * i,
            0.058,
            DARKRED,
            0.061,
        )
    trim(m, 1.956, 0.25, 5.871, 0.467, 0.382, ALLOY, 0.314)
    trim(m, 1.956, 0.279, 6.174, 0.333, 0.046, DARK, 0.052)
    sign(m, "Living Word Liberation Centre", -2.704, 0.117, 7.493, 9.313, 0.467, WHITE)
    trim(m, -3.921, 0.123, 8.272, 6.357, 0.692, IVORY, 0.188)
    sign(m, "LWLC", -3.921, 0.165, 8.621, 2.137, 0.382, (54, 71, 93))
    win(m, 4.048, 5.127, 2.093, 2.214, 2, 1, ALLOY, -1.327, GLASS)
    trim(m, 4.048, -1.275, 5.965, 2.172, 0.089, ALLOY, 0.091)
    for i in range(7):
        trim(
            m,
            4.048,
            0.039 - i * 0.236,
            4.128,
            3.412,
            0.618 + i * 0.042,
            IVORY,
            0.243,
            "plain",
        )
    for x in (2.81, 5.303):
        for y in (0.191, 1.311):
            rod(m, (x, y, 4.918), (x, y, 5.849), 0.034, ALLOY)
        for z in (5.312, 5.862):
            rod(m, (x, 0.191, z), (x, 1.311, z), 0.036, ALLOY)
    for x in (-0.459, 0.036, 0.545, 1.041):
        rod(m, (x, -0.498, 4.917), (x, -0.134, 5.292), 0.024, ALLOY)


def upper(m, p, lo, hi, alt, c):
    # Clipped strip with a sloping upper face.
    for part in sh.get_parts(p.intersection(sh.box(lo, -2, hi, 34))):
        if part.area < 0.001:
            continue
        part = sh.orient_polygons(part)
        for a, b in pairwise(part.exterior.coords):
            m.poly([(*a, 7.9), (*b, 7.9), (*b, alt(b[0])), (*a, alt(a[0]))], c, "paint")
        for face in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            m.poly(
                [
                    (*q, alt(q[0]))
                    for q in list(sh.orient_polygons(face).exterior.coords)[:3]
                ],
                ALLOY,
                "plain",
            )


def garden(m):
    for x in np.arange(3.18, 9.724, 0.344):
        for j in (-1, 1):
            rod(
                m,
                (x + j * 0.094, -0.312, 4.496),
                (x + j * 0.094, -0.312, 6.392),
                0.018,
                DARK,
                5,
            )
        rod(m, (x - 0.094, -0.312, 6.392), (x + 0.094, -0.312, 6.392), 0.019, DARK, 5)
    for y in np.arange(0.01, 4.469, 0.173):
        rod(m, (9.655, y, 4.519), (9.655, y, 6.391), 0.019, DARK, 5)
    for z in (5.039, 6.198):
        rod(m, (3.072, -0.312, z), (9.655, -0.312, z), 0.029, DARK)
        rod(m, (9.655, -0.312, z), (9.655, 4.566, z), 0.029, DARK)
    for i in range(8):
        shrub(
            m,
            6.561 + i * 0.362,
            -(0.316 + 0.446 * (i % 2)),
            4.766,
            0.332,
            0.301 + 0.062 * (i % 4),
        )
    for a, b in pairwise(np.linspace(-1.199, 1.498, 9)):

        def ring(angle):
            return [
                (
                    10.355 + 0.362 * np.cos(angle) * np.cos(t),
                    1.947 + 0.362 * np.cos(angle) * np.sin(t),
                    5.107 + 0.362 * np.sin(angle),
                )
                for t in np.linspace(0, 2 * np.pi, 13)
            ]

        u, v = ring(a), ring(b)
        for j in range(12):
            m.poly([u[j], u[j + 1], v[j + 1], v[j]], SAND, "plain")


def surgery(m, p):
    # The north annex is one storey. The main surgery has an asymmetric
    # high roof with a distinct barrel section on its southern shoulder.
    zone(m, p, (-18, -2, -6.082, 34), 3.758, 8.628, 8.996, SAND, "brick", 1)
    zone(m, p, (-6.082, -2, 11, 33), 3.723, 7.941, 7.941, SAND)

    def lean(x):
        return 12.018 + 0.245 * x

    upper(m, p, -6.082, 6.15, lean, IVORY)
    for lo, hi in pairwise(np.linspace(6.15, 9.961, 7)):
        upper(m, p, lo, hi, lambda x: 13.837 - 0.141 * (x - 7.087) ** 2, IVORY)
    a, b = -6.165, 6.073
    m.poly(
        [
            (a, -1.005, lean(a)),
            (b, -1.005, lean(b)),
            (b, 1.118, lean(b)),
            (a, 1.118, lean(a)),
        ],
        IVORY,
        "paint",
    )
    for z in (0, -0.139):
        rod(m, (a, -1.005, lean(a) + z), (b, -1.005, lean(b) + z), 0.101, WHITE, 6)
    trim(m, 0, 0.084, 7.536, 11.92, 0.196, SLATE, 0.176, "brick")
    trim(m, 0, 0.055, 7.872, 11.861, 2.804, SAND, 0.139, "brick")
    trim(m, -1.613, 0.237, 5.141, 2.184, 5.826, ALLOY, 0.426)
    win(m, -1.613, 5.19, 1.97, 5.499, 2, 7, IVORY, 0.359, GLASS)
    win(m, 1.004, 6.597, 0.791, 0.616, 2, 1, IVORY, 0.153, GLASS)
    sign(m, "ST MARYS SURGERY", 2.905, 0.142, 8.924, 5.308, 0.437, (104, 99, 86))
    for x in (-4.294, 3.511):
        trim(m, x, 0.176, 7.207, 0.174, 0.236, DARK, 0.182)
        trim(m, x, 0.211, 7.182, 0.164, 0.098, IVORY, 0.173)
    frame(m, (5.968, 0), (5.968, 4.481))
    trim(m, 0.0, 0.069, 7.536, 4.516, 0.192, SLATE, 0.128, "brick")
    trim(m, 0.0, 0.045, 7.872, 4.527, 2.798, SAND, 0.119, "brick")
    for x in (-0.392, 1.493):
        trim(m, x, 0.114, 8.156, 1.103, 2.483, ASH, 0.136, "brick")
        win(m, x, 8.319, 0.723, 2.157, 1, 3, IVORY, 0.219, GLASS)
    m.angles.pop()
    frame(m, (6.002, 4.497), (9.804, 4.497))
    trim(m, 0.0, 0.069, 7.536, 3.811, 0.192, SLATE, 0.143, "brick")
    win(m, 1.012, 5.263, 1.332, 6.153, 2, 7, IVORY, 0.188, GLASS)
    trim(m, 0, 0.781, 11.539, 4.013, 0.149, SLATE, 1.164)
    m.angles.pop()
    q = list(p.exterior.coords)
    for i, j, num in ((5, 6, 5), (7, 8, 2), (9, 10, 3), (10, 11, 5), (11, 12, 4)):
        span = frame(m, q[i], q[j])
        trim(m, 0.0, 0.086, 7.536, span, 0.198, SLATE, 0.197, "brick")
        for k in range(num):
            x = span * ((k + 0.5) / num - 0.5)
            trim(m, x, 0.104, 8.266, 1.273, 2.209, ASH, 0.205, "brick")
            win(m, x, 8.428, 0.83, 1.806, 1, 3, IVORY, 0.219, GLASS)
            trim(m, x, 0.115, 6.425, 1.193, 0.849, ASH, 0.191, "brick")
            win(m, x, 6.552, 0.829, 0.523, 2, 1, IVORY, 0.216, GLASS)
        m.angles.pop()
    garden(m)


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    {"office": office, "church": hall, "surgery": surgery}[s["style"]](m, p)
    m.angles.pop()
