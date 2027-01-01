"""St Mary's campus. Workhouse and theatre court, new entrance range, workshops.
All levels in m ODN. Plan coordinates in local building frames.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swift import locality
from city_westplots import GREY, PALE, SILVER, frame, rod, roof, strip, trim, win
from precinct_gallery import sign

STUDY = json.loads(Path("studies/city-pass/stmarycampus.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


BRICK = (137, 90, 69)
BROWN = (110, 79, 68)
SEA = (88, 112, 118)
GLAZE = (59, 80, 88)
DARK = (46, 51, 54)
PLATE = (131, 149, 161)
BLUEGREY = (72, 87, 102)


def bands(m, a, b, z, n, count, h=3.47, panel=SEA):
    w = frame(m, a, b)
    bay = w / count
    trim(m, 0, 0.042, z, w, n * h, panel, 0.098)
    for i in range(count):
        x = bay * (i + 0.5 - count * 0.5)
        for j in range(n):
            win(
                m,
                x,
                z + j * h + 0.765,
                bay - 0.172,
                h - 0.991,
                max(2, round(bay / 1.32)),
                2,
                SILVER,
                0.137,
                GLAZE,
            )
    for x in np.linspace(-w * 0.5, w * 0.5, count + 1):
        trim(m, x, 0.163, z - 0.046, 0.156, n * h + 0.077, PALE, 0.221)
    trim(m, 0, 0.178, z + n * h - 0.015, w + 0.146, 0.155, PALE, 0.192)
    m.angles.pop()


def plant(m, x, y, z, w, d, h):
    strip(m, x, y, z, w, d, h, BLUEGREY)
    for t in np.arange(0.142, h, 0.181):
        strip(m, x, y, z + t, w + 0.072, d + 0.073, 0.059, SILVER)
    strip(m, x, y, z + h, w + 0.083, d + 0.083, 0.093, PLATE)


HONEY = (209, 163, 109)
FIRE = (145, 44, 39)
WARM = (164, 113, 81)
STONE = (210, 195, 164)
WHITE = (228, 225, 216)
INK = (38, 45, 51)
METAL = (99, 105, 109)


def bollard(m, x, y, z):
    rod(m, (x, y, z - 0.451), (x, y, z + 0.874), 0.092, INK, 8)
    rod(m, (x, y, z + 0.688), (x, y, z + 0.801), 0.096, SILVER, 8)


def rail(m, a, b, z):
    rod(m, (*a, z), (*b, z), 0.035, PALE)
    for x, y in np.linspace(a, b, round(np.linalg.norm(np.subtract(a, b)) / 1.786) + 1):
        rod(m, (x, y, z - 1.062), (x, y, z), 0.027, SILVER)


def blade(m, x, d, z, w, h, c=METAL):
    trim(m, x, d, z, w, 0.103, c, h)
    for xx in np.linspace(x - 0.477 * w, x + 0.477 * w, max(2, round(w / 2.59))):
        rod(m, (xx, -d - h * 0.419, z), (xx, -d + h * 0.473, z + 0.514), 0.028, c)


def austen(m, p, q, g):
    # The mapped access road overlaps 1.6 m of the surveyed west stair.
    # Recess the tower by that amount to keep the carriageway unobstructed.
    for i, j in ((-13, 0.322), (0.322, 13)):
        roof(
            m,
            p.intersection(sh.box(i, -1, j, 76)),
            g - 1.36,
            lambda x, y: 18.354 - 0.409 * abs(x - 0.322),
            PALE,
            SILVER,
        )
    for a, b in [(q[0], q[1]), (q[1], q[2])]:
        bands(m, a, b, 3.384, 3, round(np.linalg.norm(b - a) / 5.237), 3.497, SILVER)
    for t, u in [(0, 19.912), (36.239, 74.282)]:
        w = frame(m, (-10.189, u), (-10.294, t))
        for z in (7.137, 10.761):
            win(m, 0, z, w - 0.374, 2.431, round(w / 1.387), 2, PALE, 0.152, GLAZE)
            trim(m, 0, 0.581, z - 0.489, w, 0.208, SILVER, 1.433)
            rail(m, (-w * 0.5, -1.219), (w * 0.5, -1.219), z + 0.754)
        for x in np.linspace(-w * 0.5, w * 0.5, round(w / 4.832) + 1):
            trim(m, x, 1.141, 6.721, 0.092, 7.483, WHITE, 0.102)
        trim(m, 0, 0.637, 13.924, w, 0.269, PALE, 1.709)
        for z in np.arange(4.947, 6.483, 0.195):
            trim(m, 0, 0.162, z, w, 0.087, SILVER, 0.261)
        win(m, 0, 3.361, w - 0.411, 1.391, round(w / 1.383), 1, GREY, 0.127, GLAZE)
        m.angles.pop()
    m.box(-11.452, 28.071, 1.928, 3.162, 16.487, 13.216, BROWN, "brick")
    frame(m, (-13.027, 36.279), (-13.027, 19.856))
    win(m, -4.469, 3.197, 1.655, 11.766, 2, 6, WHITE, 0.173, GLAZE)
    trim(m, 1.627, 0.164, 9.297, 9.167, 3.379, WHITE, 0.348)
    sign(m, "SOLENT", 1.617, 0.393, 11.532, 6.063, 1.019, FIRE)
    sign(m, "UNIVERSITY", 1.634, 0.394, 10.467, 5.648, 0.552, FIRE)
    m.angles.pop()
    for a, b in [(q[4], q[0]), (q[2], q[3])]:
        frame(m, a, b)
        for t in np.arange(-9.436, 10.17, 1.315):
            trim(m, t, 0.099, 6.943, 0.047, 11.214 - 0.408 * abs(t), GREY, 0.118)
        trim(m, 0, 0.173, 6.473, 20.591, 0.297, PALE, 0.459)
        win(m, -6.115, 3.178, 5.291, 2.778, 4, 2, PALE, 0.184, GLAZE)
        trim(m, -6.112, 0.888, 6.037, 6.012, 0.22, SILVER, 1.862)
        m.angles.pop()
    # Glazed stair shaft and curved outer wall.
    m.box(2.562, -2.295, 1.981, 8.624, 5.47, 12.767, BROWN, "brick")
    rod(m, (-1.455, -2.649, 2.124), (-1.455, -2.649, 14.768), 2.624, PALE, 20)
    win(m, -1.484, 3.518, 0.704, 10.756, 1, 8, DARK, 5.333, GLAZE)
    win(m, 5.795, 5.233, 1.142, 7.628, 1, 4, SILVER, 5.094, GLAZE)
    strip(m, -1.294, 76.799, 2.134, 10.933, 5.951, 12.144, PALE)
    strip(m, 2.895, 77.361, 2.174, 2.492, 5.234, 12.159, BROWN)


def hub(m, p, q, g):
    stage = sh.box(-36, 12, -15.794, 26.49)
    back = sh.box(-28, 28.068, -13.741, 40)
    tower = sh.box(-15.756, 15.917, -4.352, 28.062)
    view = sh.box(-16.912, -0.264, -5.142, 13.396)
    foyer = p.difference(stage).difference(back).difference(tower).difference(view)
    roof(m, foyer, g - 1.172, 17.613, GREY, PLATE)
    roof(m, p.intersection(stage), g - 1.114, 14.37, BRICK, GREY, "brick")
    roof(m, p.intersection(back), g - 1.24, 12.918, WHITE, PLATE)
    roof(m, p.intersection(tower), g - 1.253, 18.812, PALE, SILVER)
    roof(m, p.intersection(view), 11.352, 16.401, HONEY, SILVER)
    roof(
        m,
        p.intersection(view).intersection(sh.box(-19, 1.733, -5, 14)),
        g - 1.111,
        11.433,
        WHITE,
    )
    # Timber box and dark projecting reveal.
    trim(m, -10.013, 0.094, 11.398, 10.132, 4.947, HONEY, 0.31)
    for z in np.arange(11.556, 16.402, 0.224):
        trim(m, -10.025, 0.25, z, 10.117, 0.026, WARM, 0.058)
    trim(m, -9.462, 0.337, 12.017, 8.741, 3.539, INK, 0.569)
    win(m, -9.481, 12.258, 8.178, 3.042, 6, 2, DARK, 0.679, GLAZE)
    win(m, -10.373, 4.409, 9.616, 3.968, 7, 1, DARK, -1.622, GLAZE)
    win(m, -10.248, 9.692, 4.372, 0.738, 4, 1, DARK, -1.642, GLAZE)
    for x in (-14.766, -10.018, -5.337):
        rod(m, (x, -0.128, 3.718), (x, -0.128, 11.484), 0.114, GREY, 8)
    trim(m, -10.063, 0.411, 8.365, 10.286, 0.161, DARK, 4.469)
    # Lobby curtain wall and deep vertical columns under perforated shade.
    win(m, 4.981, 4.448, 19.804, 12.722, 13, 6, DARK, 0.164, GLAZE)
    for z in (8.647, 12.885):
        trim(m, 4.956, 0.198, z, 20.021, 0.254, GREY, 0.268)
    for x in (-3.231, 0.314, 3.836):
        win(m, x, 4.428, 3.116, 3.171, 2, 2, GREY, 0.288, GLAZE)
        trim(m, x, 0.324, 5.532, 3.117, 0.092, FIRE, 0.077)
    for x in np.linspace(-5.063, 10.472, 5):
        rod(m, (x, -3.536, 3.794), (x, -3.536, 18.262), 0.149, GREY, 8)
        strip(m, x, -2.062, 18.127, 0.227, 4.861, 0.171, DARK)
    for y in np.arange(-4.388, 0.019, 0.224):
        strip(m, 2.496, y, 18.229, 16.941, 0.091, 0.103, METAL)
    strip(m, 2.47, -4.397, 18.138, 17.083, 0.178, 0.268, DARK)
    for x in (-4.872, 0.625, 6.253, 11.221):
        bollard(m, x, -5.484, 4.444)
    bands(m, q[5], q[6], 5.07, 2, 3, 3.951, BROWN)
    bands(m, q[0], q[1], 4.36, 2, 10, 3.979, GREY)
    for x in (-9.273, 2.771, 8.554):
        plant(m, x, 25.36, 17.522, 4.118, 3.314, 0.902)


def aspire(m, p, q, g):
    shaft = sh.box(25.021, 12.949, 33, 16.975)
    roof(m, p.difference(shaft), g - 1.167, 16.291, WARM, PLATE, "brick")
    # Angled wing, gold-brown vertical louvre blades separate from the glazing.
    w = frame(m, q[7], q[8])
    win(m, -0.118, 4.337, w - 0.493, 11.103, 19, 6, DARK, 0.158, GLAZE)
    for x in np.linspace(-w * 0.5 + 0.173, w * 0.5 - 0.174, 25):
        trim(m, x, 0.398, 4.07, 0.104, 11.859, HONEY, 0.708)
    for z in (7.751, 11.622, 15.345):
        trim(m, 0, 0.442, z, w, 0.135, METAL, 0.892)
    m.angles.pop()
    # Projecting east end seen from the south path.
    w = frame(m, q[9], q[10])
    for z in (4.281, 8.182, 12.167):
        for x in (-4.281, 1.118):
            win(m, x, z, 4.991, 3.278, 3, 2, INK, 0.152, GLAZE)
        trim(m, 5.48, 0.122, z, 3.162, 3.306, HONEY, 0.142)
        for t in np.arange(z + 0.229, z + 3.37, 0.268):
            trim(m, 5.481, 0.201, t, 3.155, 0.025, WARM, 0.055)
        blade(m, -1.539, 0.521, z + 3.325, 11.344, 1.243, HONEY)
    for x in (-6.96, -1.574, 3.799):
        trim(m, x, 0.267, 3.715, 0.384, 12.583, WARM, 0.639, "brick")
    m.angles.pop()
    for i, j, count in [(10, 11, 2), (14, 15, 1)]:
        w = frame(m, q[i], q[j])
        for x in np.linspace(-w * 0.5, w * 0.5, count + 1)[:-1] + w * 0.5 / count:
            for z in (4.229, 8.199, 12.139):
                trim(m, x - 1.147, 0.056, z, w / count - 2.645, 3.273, WHITE, 0.175)
                win(
                    m,
                    x + w * 0.5 / count - 1.343,
                    z,
                    1.852,
                    3.282,
                    1,
                    2,
                    METAL,
                    0.139,
                    GLAZE,
                )
        m.angles.pop()
    roof(m, p.intersection(shaft), g - 1.087, 18.879, WHITE, PALE)
    plant(m, 21.885, 13.157, 16.227, 7.724, 9.652, 2.689)
    plant(m, -1.177, 3.873, 16.214, 7.388, 4.759, 2.207)
    bands(m, q[1], q[2], 4.226, 3, 5, 3.896, WARM)
    bands(m, q[15], q[16], 4.226, 3, 3, 3.898, WARM)
    for x, y in [(14.788, -5.624), (22.416, -4.169), (29.399, -2.984)]:
        bollard(m, x, y, 3.951)


def watts(m, p, q, g):
    workshop = sh.box(18.617, -1, 38, 15.561)
    east = sh.box(18.616, 15.56, 38, 31)
    north = sh.box(-44, 20.739, 18.619, 29)
    tower = sh.box(11.649, 0.11, 18.616, 8.493)
    roof(
        m,
        p.difference(east).difference(workshop).difference(north).difference(tower),
        g - 1.24,
        15.627,
        PALE,
        PLATE,
    )
    roof(m, p.intersection(workshop), g - 1.145, 10.374, WHITE, SILVER)
    roof(m, p.intersection(north.union(east)), g - 1.132, 7.661, PALE, SILVER)
    roof(m, p.intersection(tower), g - 1.191, 18.355, WHITE, GREY)
    # Semi-circular return against the lift blade.
    rod(m, (14.426, 1.673, 2.603), (14.426, 1.673, 18.541), 2.547, WHITE, 32)
    trim(m, 17.448, 0.016, 3.694, 2.67, 15.383, DARK, 1.572)
    win(m, 17.452, 4.063, 2.459, 14.766, 1, 14, INK, 0.875, GLAZE)
    win(m, 11.499, 3.963, 1.77, 14.178, 1, 11, INK, -0.763, GLAZE)
    frame(m, q[11], q[12])
    for z in (4.525, 8.127, 11.786):
        win(m, -1.586, z, 23.982, 2.563, 18, 2, DARK, 0.148, GLAZE)
        if z > 8:
            for y in np.arange(0.268, 1.581, 0.167):
                trim(m, -1.625, y, z + 2.612, 24.164, 0.075, METAL, 0.086)
            for x in np.arange(-13.573, 11.097, 2.405):
                trim(m, x, 0.828, z + 2.553, 0.094, 0.109, METAL, 1.651)
    m.angles.pop()
    bands(m, q[8], q[9], 4.039, 3, 4, 3.653, WHITE)
    bands(m, q[14], q[15], 4.353, 1, 3, 3.675, WHITE)
    frame(m, (18.673, 0.294), q[14])
    for x in (-6.598, -3.052, 2.144, 5.61):
        win(m, x, 4.861, 1.726, 1.623, 1, 1, DARK, 0.128, GLAZE)
    for z in np.arange(4.11, 10.377, 0.8):
        trim(m, 0, 0.043, z, 17.796, 0.03, SILVER, 0.084)
    m.angles.pop()
    for x in (-10.747, -4.237, 2.312, 8.835):
        bollard(m, x, -1.625, 3.875)
    for x in (-21.979, -4.561):
        plant(m, x, 17.422, 15.606, 3.051, 2.135, 0.578)


def spitfire(m, p, q, g):
    for a, b in [(-1, 15.543), (15.543, 34)]:
        roof(
            m,
            p.intersection(sh.box(-27, a, 27, b)),
            g - 1.219,
            lambda x, y: 12.361 - 0.172 * abs(y - 15.543),
            SILVER,
            PALE,
        )
    # The 0.23 m change in EA section follows the central raised light.
    for hand in (-1, 1):
        for x in np.linspace(-18.078, -2.482, 12):
            rod(
                m,
                (x, 15.543, 12.611),
                (x, 15.543 + hand * 2.913, 12.113),
                0.051,
                SILVER,
                4,
            )
        m.poly(
            [
                (-18.112, 15.543, 12.598),
                (-2.427, 15.543, 12.598),
                (-2.427, 15.543 + hand * 2.922, 12.087),
                (-18.112, 15.543 + hand * 2.922, 12.087),
            ],
            GLAZE,
            "glass",
        )
        strip(m, -10.265, 15.543 + hand * 2.925, 11.795, 15.775, 0.111, 0.351, METAL)
    for x in (-18.121, -2.432):
        for hand in (-1, 1):
            y = 15.543 + hand * 2.915
            m.poly(
                [
                    (x, 15.543, 12.329),
                    (x, 15.543, 12.579),
                    (x, y, 12.082),
                    (x, y, 11.817),
                ],
                METAL,
                "paint",
            )
    for i, j in [(2, 3), (4, 5)]:
        w = frame(m, q[i], q[j])
        for x in np.linspace(-24.738, 24.732, 11):
            trim(m, x, 0.086, 3.271, 0.186, 6.644, PALE, 0.261)
        for x in np.linspace(-22.278, 22.283, 10):
            win(m, x, 7.623, 4.382, 1.638, 3, 1, DARK, 0.132, GLAZE)
            if x > 12 or x < -17:
                trim(m, x, 0.174, 3.462, 3.969, 3.808, METAL, 0.127)
                for z in np.arange(3.757, 7.161, 0.29):
                    trim(m, x, 0.248, z, 3.787, 0.078, PLATE, 0.073)
            else:
                win(m, x, 4.661, 3.772, 1.598, 3, 1, DARK, 0.131, GLAZE)
        trim(m, 0, 0.119, 9.794, w, 0.221, BLUEGREY, 0.317)
        m.angles.pop()
    for a, b in [(q[3], q[4]), (q[0], q[2])]:
        frame(m, a, b)
        for x in np.arange(-15.667, 15.984, 0.746):
            trim(m, x, 0.05, 3.587, 0.067, 8.749 - 0.172 * abs(x), GREY, 0.132)
        win(m, 0, 7.424, 25.317, 1.801, 17, 2, DARK, 0.134, GLAZE)
        win(m, 0, 3.738, 2.934, 2.662, 2, 1, DARK, 0.154, GLAZE)
        m.angles.pop()


def palmerston(m, p, q, g):
    end = sh.box(-8, -1, 17, 5.464)
    roof(m, p.intersection(end), g - 1.213, 7.126, BRICK, PLATE, "brick")
    for a, b in [(-8, 4.218), (4.218, 17)]:
        roof(
            m,
            p.difference(end).intersection(sh.box(a, 5.341, b, 70)),
            g - 1.213,
            lambda x, y: 12.628 - 0.134 * abs(x - 4.218),
            PALE,
            PALE,
        )
    for y in np.linspace(9.789, 63.363, 9):
        for x in (-1.115, 9.225):
            z = 12.628 - 0.134 * abs(x - 4.218)
            rod(m, (x, y, z - 0.213), (x, y, z + 0.158), 0.132, DARK, 8)
            strip(m, x, y, z + 0.127, 0.4, 0.4, 0.067, SILVER)
    for a, b in [(q[4], q[5]), (q[0], (-4.217, 5.534))]:
        bands(m, a, b, 3.728, 2, 13, 3.791, PALE)
        w = frame(m, a, b)
        for x in np.linspace(-w * 0.5, w * 0.5, 14):
            trim(m, x, 0.157, 3.157, 0.324, 8.344, METAL, 0.341)
        m.angles.pop()
    bands(m, q[5], q[0], 3.687, 2, 4, 3.796, PALE)
    bands(m, q[3], q[4], 3.691, 2, 2, 3.791, PALE)
    win(m, 0, 3.672, 4.737, 2.846, 4, 1, DARK, 0.143, GLAZE)
    trim(m, 0, 0.417, 6.521, 6.462, 0.224, SILVER, 1.169)


def mall(m, p, q, g):
    roof(m, p, g - 1.419, 9.498, PALE, PALE)
    for x in np.arange(-19.124, 20.544, 5.755):
        rod(m, (x, 4.221, 9.469), (x, 4.221, 9.616), 0.098, GREY, 6)
    bands(m, q[1], q[4], 5.147, 1, 12, 4.176, GREY)
    bands(m, q[9], q[0], 5.143, 1, 13, 4.161, PALE)
    frame(m, q[9], q[0])
    for x in (-10.224, 12.415):
        win(m, x, 5.046, 3.363, 3.188, 3, 1, DARK, 0.352, GLAZE)
        trim(m, x, 0.554, 8.271, 4.224, 0.162, METAL, 1.31)
    m.angles.pop()
    strip(m, 3.464, 7.794, 9.431, 44.739, 0.239, 0.246, METAL)


def head(m, x, d, z, r, c):
    arc = np.linspace(0, np.pi, 19)
    pts = [(x + r * np.cos(t), -d, z + r * np.sin(t)) for t in arc]
    m.poly(pts, GLAZE, "glass")
    for a, b in pairwise(pts):
        rod(m, a, b, 0.071, c, 4)
    for a, b in [(-0.647, 0), (0.647, 0), (0, 0.632)]:
        loop = [
            (x + a - dx, -d - 0.048, z + b + dz)
            for dx, dz in [
                (0.341 * np.cos(t), 0.34 * np.sin(t))
                for t in np.linspace(0, 2 * np.pi, 13)
            ]
        ]
        for i, j in pairwise(loop):
            rod(m, i, j, 0.023, PALE, 4)


def mary(m, p, q, g):
    # Long parallel ranges at different eaves. Third range bridges the central court.
    west = sh.Polygon([(-52, -2), (-34.635, -2), (-32.738, 55), (-52, 55)])
    east = sh.Polygon([(-7.143, -2), (11, -2), (11, 55), (-4.049, 55)])
    for side, pitch, x0, slope, ridge in [
        (west, 0.067, -42.471, 0.534, 16.793),
        (east, 0.051, -0.017, 0.591, 20.673),
    ]:
        x1, x2 = x0 - 3 * pitch, x0 + pitch * 56
        for boundary in (-55, 15):
            half = sh.Polygon([(x1, -3), (x2, 56), (boundary, 56), (boundary, -3)])
            roof(
                m,
                p.intersection(side).intersection(half),
                g - 1.443,
                lambda x, y, ridge=ridge, slope=slope, x0=x0, pitch=pitch: (
                    ridge - slope * abs(x - x0 - pitch * y)
                ),
                BRICK,
                METAL,
                "brick",
            )
    mid = p.difference(west).difference(east)
    hall = sh.box(-38, 21.668, -17.371, 33.861)
    for r, y0, top in [
        (mid.intersection(hall), 27.73, 15.067),
        (mid.intersection(sh.box(-17.371, 22.639, -2, 32.971)), 27.73, 11.993),
    ]:
        for i, j in [(19, y0), (y0, 35)]:
            roof(
                m,
                r.intersection(sh.box(-38, i, 0, j)),
                g - 1.159,
                lambda x, y, y0=y0, top=top: top - 0.613 * abs(y - y0),
                WARM,
                METAL,
                "brick",
            )
    roof(
        m,
        mid.difference(hall).difference(sh.box(-17.371, 22.639, -2, 32.971)),
        g - 1.278,
        8.891,
        STONE,
        GREY,
    )
    # Three-storey red brick wings with sash lights and horizontal lintels.
    for a, b, n, count, delta in [
        (q[6], q[7], 3, 14, 2.566),
        (q[7], q[8], 3, 4, 2.557),
        (q[8], q[9], 3, 5, 2.551),
        (q[12], q[13], 3, 4, 3.416),
        (q[13], q[14], 3, 4, 3.429),
        (q[14], q[15], 3, 15, 3.421),
        (q[4], q[5], 3, 4, 2.556),
    ]:
        w = frame(m, a, b)
        for i in range(count):
            x = (i + 0.5 - count * 0.5) * w / count
            for z in np.arange(n) * delta + 5.942:
                win(m, x, z, 1.311, delta - 0.856, 3, 4, STONE, 0.115, GLAZE)
                trim(m, x, 0.104, z + delta - 0.749, 1.666, 0.172, WARM, 0.184, "brick")
            if i % 3 == 0:
                trim(
                    m,
                    x - w * 0.5 / count,
                    0.132,
                    5.174,
                    0.273,
                    n * delta + 0.189,
                    BROWN,
                    0.319,
                    "brick",
                )
        trim(m, 0, 0.088, 5.052 + n * delta, w, 0.208, BROWN, 0.344, "brick")
        m.angles.pop()
    # Auditorium. Keep the four roof oculi aligned to the four traceried windows.
    for x in np.linspace(-31.469, -19.871, 4):
        trim(m, x, -21.728, 8.852, 2.174, 1.607, DARK, 0.227)
        win(m, x, 8.942, 1.961, 1.493, 3, 2, PALE, -21.472, GLAZE)
        head(m, x, -21.435, 10.426, 1.004, STONE)
        trim(m, x - 1.877, -21.624, 8.766, 0.318, 3.411, BRICK, 0.234, "brick")
        v = [(x - 1.148, 23.23, 12.147), (x + 1.148, 23.23, 12.147), (x, 23.23, 13.488)]
        m.poly(v, PALE, "paint")
        for end in (v[0], v[1]):
            m.poly([end, v[2], (x, 26.693, 14.218)], GREY, "paint")
        rod(m, (x, 23.318, 12.604), (x, 23.082, 12.604), 0.34, DARK, 12)
        strip(m, x, 23.054, 12.314, 0.047, 0.068, 0.58, SILVER)
    # Extend the upper wall to the eaves behind the dentil course.
    strip(m, -25.541, 22.176, 11.254, 15.979, 1.178, 0.819, WARM)
    strip(m, -25.541, 21.757, 12.046, 16.048, 0.821, 0.131, BRICK)
    for x in np.arange(-33.496, -17.61, 0.354):
        strip(m, x, 21.517, 11.903, 0.179, 0.218, 0.206, BRICK)
    frame(m, q[9], q[10])
    win(m, 0, 5.517, 16.042, 3.139, 13, 1, DARK, 0.158, GLAZE)
    trim(m, 0, 0.173, 8.721, 16.551, 0.181, GREY, 0.61)
    trim(m, 0, 0.192, 8.214, 16.051, 0.074, PALE, 0.122)
    for x in np.linspace(-7.983, 7.983, 9):
        trim(m, x, 0.211, 5.465, 0.096, 3.262, SILVER, 0.142)
    m.angles.pop()
    # Cupola sits on the ridge of the west range.
    strip(m, -40.883, 27.073, 15.441, 4.336, 4.318, 3.269, PALE)
    strip(m, -40.883, 27.073, 18.637, 4.732, 4.729, 0.216, WHITE)
    for a, b in [
        ((-42.994, 24.913), (-38.765, 24.913)),
        ((-38.729, 24.976), (-38.729, 29.159)),
    ]:
        frame(m, a, b)
        for x in (-1.247, 0, 1.236):
            win(m, x, 16.583, 0.831, 1.645, 2, 1, STONE, 0.154, GLAZE)
        m.angles.pop()
    for x in (-43.382, -38.384):
        for y in (24.554, 29.592):
            m.poly(
                [(x, y, 18.794), (-40.883, y, 18.794), (-40.883, 27.073, 20.461)],
                GREY,
                "paint",
            )
            m.poly(
                [(x, y, 18.794), (x, 27.073, 18.794), (-40.883, 27.073, 20.461)],
                GREY,
                "paint",
            )
    m.box(-15.317, 12.784, 4.683, 4.271, 1.659, 1.677, WARM, "brick")
    w = frame(m, q[11], q[12])
    win(m, 0, 5.738, w - 0.683, 2.721, 6, 1, DARK, 0.133, GLAZE)
    trim(m, 0, 0.189, 8.621, w, 0.221, STONE, 0.561)
    m.angles.pop()
    for x in (-16.776, -15.697, -14.618, -13.538):
        shrub(m, x, -12.878, 6.294, 0.609, 0.737)


def blockers():
    out = []
    for entry in STUDY.values():
        s = entry["design"]
        _, mid, ax = locality(s)

        def point(x, y, r, mid=mid, ax=ax):
            out.append((*(mid + ax @ np.array([x, y])), r))

        def pad(a, b, x, y, point=point):
            for u in np.arange(a + 0.189, x, 0.432):
                for v in np.arange(b + 0.198, y, 0.433):
                    point(u, v, 0.316)

        match s["style"]:
            case "austen":
                pad(-13.028, 19.839, -10.202, 36.264)
                pad(-4.134, -5.081, 6.915, 0)
                pad(-6.772, 74.29, 4.099, 79.788)
            case "mary":
                pad(-17.424, 11.961, -13.156, 13.654)
            case "watts":
                pad(12.785, -0.833, 18.592, 0.555)
                for x in (-10.747, -4.237, 2.312, 8.835):
                    point(x, -1.625, 0.141)
            case "hub":
                for x in (-14.766, -10.018, -5.337):
                    point(x, -0.128, 0.153)
                for x in np.linspace(-5.063, 10.472, 5):
                    point(x, -3.536, 0.191)
                for x in (-4.872, 0.625, 6.253, 11.221):
                    point(x, -5.484, 0.143)
            case "aspire":
                for x, y in [(14.788, -5.624), (22.416, -4.169), (29.399, -2.984)]:
                    point(x, y, 0.143)
    return out


BUILDERS = {
    "austen": austen,
    "mary": mary,
    "aspire": aspire,
    "watts": watts,
    "spitfire": spitfire,
    "hub": hub,
    "mall": mall,
    "palmerston": palmerston,
}


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
