"""The Compass, Chapel Road. Five mapped sites in separate local frames.
Heights in metres ODN. Photos, camera positions and observations in compass.json.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/compass.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in data["buildings"] + data["extension"]
        if r["id"] in KEYS
    }


BRICK = (155, 68, 50)
INK = (49, 54, 59)
GREY = (88, 91, 95)
ALLOY = (135, 142, 143)
ROOF = (92, 98, 101)
PALE = (215, 214, 206)
BOARD = (178, 199, 201)
SILVER = (184, 185, 179)
GLASS = (69, 91, 99)
SEA = (111, 148, 142)
WOOD = (151, 125, 85)
BLACK = (39, 46, 51)
POST = (105, 92, 75)


def sill(m, x, z, w, h, n=2, d=0.133, t=INK):
    win(m, x, z, w, h, n, 1, t, d, GLASS)


def guard(m, x, z, w, d=0.309):
    # Juliet and projecting clear guards share the same dark metal edge.
    trim(m, x, d, z + 0.069, w, 0.947, SEA, 0.036, "glass")
    trim(m, x, d, z + 1.024, w + 0.07, 0.041, INK, 0.057)
    for t in (-0.5, 0.5):
        trim(m, x + t * w, d, z, 0.049, 1.052, INK, 0.063)


def balcony(m, x, z, w, depth=1.441):
    strip(m, x, -depth * 0.48, z - 0.147, w + 0.041, depth + 0.035, 0.128, INK)
    strip(m, x, -depth * 0.483, z - 0.021, w - 0.08, depth - 0.053, 0.046, POST)
    guard(m, x, z, w - 0.087, depth - 0.054)
    for s in (-1, 1):
        t = x + s * (0.5 * w - 0.04)
        strip(m, t, -depth * 0.49, z - 0.117, 0.068, depth, 0.152, INK)
        m.box(t, -depth * 0.49, z + 0.024, 0.039, depth - 0.027, 0.981, SEA, "glass")
        strip(m, t, -depth * 0.49, z + 1.014, 0.056, depth, 0.051, INK)
        strip(m, t, -0.197, z, 0.062, 0.062, 1.059, INK)
    for t in np.arange(x - 0.5 * w + 0.312, x + 0.5 * w - 0.05, 0.66):
        strip(m, t, -depth * 0.48, z - 0.219, 0.071, depth, 0.089, INK)


def stack(m, x, w, bottom, n, floor, d=1.433):
    for i in range(n):
        z = bottom + floor * i
        sill(m, x, z + 0.087, w * 0.745, 2.143, 3)
        balcony(m, x, z, w, d)
    for hand in (-1, 1):
        for y in (-0.246, 0.058 - d):
            strip(
                m,
                x + hand * (w * 0.5 - 0.05),
                y,
                bottom - 0.238,
                0.087,
                0.087,
                (n - 1) * floor + 1.297,
                INK,
            )


def tube(m, x, d, z, h, r):
    # Rounded blue glass stair tower. Narrow metal fins divide the bands.
    colours = [
        (58, 84, 120),
        (88, 147, 153),
        (80, 109, 142),
        (100, 155, 151),
        (56, 73, 108),
    ]
    for i in range(16):
        rod(
            m,
            (x, -d, z + h * i / 16),
            (x, -d, z + h * (i + 1) / 16),
            r,
            colours[i % 5],
            16,
            "glass",
        )
        rod(
            m,
            (x, -d, z + h * i / 16),
            (x, -d, z + h * i / 16 + 0.054),
            r + 0.028,
            ALLOY,
            16,
        )
    for t in np.linspace(0, np.pi, 9):
        strip(m, x + r * np.cos(t), -d - r * np.sin(t), z, 0.066, 0.061, h, GREY)
    rod(m, (x, -d, z + h - 0.082), (x, -d, z + h + 0.128), r + 0.291, INK, 20)


def boards(m, x, d, z, w, h, c=BOARD):
    trim(m, x, d, z, w, h, c, 0.133)
    for t in np.arange(z + 0.233, z + h - 0.069, 0.237):
        trim(m, x, d + 0.065, t, w, 0.019, tuple(int(i * 0.83) for i in c), 0.049)


def cornice(m, x, d, z, w):
    trim(m, x, d, z, w, 0.14, INK, 0.426)
    trim(m, x, d + 0.082, z + 0.119, w, 0.095, GREY, 0.361)


def bollard(m, x, y, z):
    rod(m, (x, y, z - 0.348), (x, y, z + 0.731), 0.104, WOOD, 8)
    for dz in (0.493, 0.572, 0.661):
        rod(m, (x, y, z + dz), (x, y, z + dz + 0.042), 0.113, POST, 8)


def rail(m, a, b, z):
    for x, y in np.linspace(
        a, b, max(2, round(np.linalg.norm(np.subtract(a, b)) / 1.337))
    ):
        strip(m, x, y, z - 0.121, 0.043, 0.043, 1.164, INK)
    rod(m, (*a, z + 1.034), (*b, z + 1.034), 0.031, INK, 5)


def houses(m, a, b, n, g, parking=False):
    # Frontage on the shared green, recessed doors at grade on some lots
    # and deeper carports on the east side of the loop.
    w = frame(m, a, b)
    bay = w / n
    for j in range(n):
        x = bay * (j + 0.5 - 0.5 * n)
        if parking:
            trim(m, x - bay * 0.286, -0.452, g - 0.451, 0.271, 3.448, ALLOY, 1.198)
            trim(m, x + bay * 0.465, -0.452, g - 0.451, 0.263, 3.448, ALLOY, 1.198)
            sill(m, x + bay * 0.304, g + 0.03, 0.817, 2.174, 1, -3.37)
        else:
            trim(m, x, 0.016, g - 0.538, bay - 0.024, 3.434, GREY, 0.149, "brick")
            trim(m, x + bay * 0.292, 0.095, g - 0.162, 1.108, 2.416, INK, 0.148)
            trim(m, x + bay * 0.298, 0.17, g - 0.148, 0.917, 2.325, PALE, 0.107)
            sill(m, x + bay * 0.292, g + 1.332, 0.185, 0.525, 1, 0.246)
            sill(m, x - bay * 0.199, g + 0.868, 0.947, 1.346)
        boards(m, x, 0.049, g + 2.871, bay - 0.024, 5.453)
        trim(m, x - bay * 0.156, 0.147, g + 2.821, bay * 0.539, 5.486, PALE, 0.202)
        sill(m, x - bay * 0.156, g + 3.254, 1.449, 1.928, 2, 0.266)
        guard(m, x - bay * 0.156, g + 3.221, 1.596, 0.491)
        sill(m, x - bay * 0.156, g + 6.787, bay * 0.548, 1.116, 4, 0.267)
        for z in (g + 3.991, g + 6.851):
            sill(m, x + bay * 0.274, z, 0.496, 1.061, 1, 0.187)
        trim(m, x - bay * 0.468, 0.156, g - 0.119, 0.063, 8.392, GREY, 0.138)
    cornice(m, 0, 0.129, g + 8.336, w + 0.077)
    m.angles.pop()


def rear(m, a, b, n, g, red=True):
    w = frame(m, a, b)
    for i in range(n):
        x = w / n * (i + 0.5 - 0.5 * n)
        for t in (g + 3.841, g + 6.612):
            sill(m, x - 0.756, t, 1.227, 1.225)
            sill(m, x + 1.026, t, 0.579, 0.962, 1)
        sill(m, x - 0.341, g + 0.087, 1.722, 2.137)
        trim(
            m,
            x - w / n * 0.449,
            0.073,
            g + 0.023,
            0.092,
            7.993,
            INK if red else GREY,
            0.126,
        )
    cornice(m, 0, 0.115, g + 7.974, w + 0.04)
    m.angles.pop()


def curve(m, q, lo, hi, g):
    for i in range(lo, hi):
        a, b = q[i : i + 2]
        w = frame(m, a, b)
        cornice(m, 0, 0.068, g + 8.028, w + 0.066)
        if w > 1.25:
            for z in (g + 0.896, g + 3.691, g + 6.513):
                sill(m, 0, z, min(1.392, w - 0.372), 1.243, 2 if w > 1.9 else 1)
        m.angles.pop()


def garden(m, p, q, g):
    roof(m, p, g - 1.166, lambda x, y: 13.199 - 0.073 * y, BRICK, ROOF, "brick")
    houses(m, q[0], q[1], 7, g)
    rear(m, q[13], q[14], 7, g)
    curve(m, q, 6, 13, g)
    for i in (14, 5):
        frame(m, q[i], q[i + 1])
        cornice(m, 0, 0.13, 12.613, np.linalg.norm(q[i + 1] - q[i]) + 0.126)
        if i == 14:
            # At right in the Hawke frontage photograph the exposed
            # eastern return is uninterrupted brick to the eaves.
            m.angles.pop()
            continue
        trim(m, -1.407, 0.132, 4.113, 1.172, 2.395, PALE, 0.217)
        for z in (5.215, 8.016, 10.805):
            for x in (-3.309, 2.828):
                sill(m, x, z, 0.838, 1.184, 1)
        m.angles.pop()
    for x in np.arange(-13.988, 12.878, 4.405):
        shrub(m, x, 1.041, 4.064, 0.633, 0.768)
        shrub(m, x + 0.954, 1.037, 4.049, 0.561, 0.651)


def arc_end(m, x, z):
    trim(m, x, 0.197, z - 0.194, 1.921, 2.652, INK, 0.194)
    sill(m, x, z + 0.057, 1.524, 2.208, 2, 0.365)
    m.box(x, -0.773, z + 2.451, 2.961, 1.688, 0.087, SEA, "glass")
    for sign in (-1, 1):
        strip(m, x + 1.344 * sign, -0.761, z + 2.427, 0.098, 1.794, 0.085, INK)
        rod(
            m,
            (x + 1.344 * sign, -0.123, z + 3.108),
            (x + 1.344 * sign, -1.434, z + 2.495),
            0.028,
            INK,
            5,
        )


def hawke(m, p, q, g):
    # Nine narrow parking mouths below a long very shallow single roof.
    # A change in level at the corner separates the stair and flat block.
    court = sh.box(-22.589, 7.518, 22.588, 12.211)
    core = sh.box(-52, 5.337, -31.518, 30.517)
    body = p.intersection(core)
    # The building outline extends to the footway behind the loading end.
    patio = sh.box(-46, 27.943, -31, 32).union(sh.box(-53, 20.068, -45.912, 23.841))
    roof(m, body.intersection(patio), g - 0.549, 4.731, ALLOY, GREY)
    body = body.difference(patio)
    porch = p.difference(core).intersection(court)
    roof(
        m,
        p.difference(core).difference(court),
        g - 1.224,
        lambda x, y: 12.594 + 0.042 * y,
        BRICK,
        ROOF,
        "brick",
    )
    roof(m, porch, 7.093, lambda x, y: 12.594 + 0.042 * y, PALE, ROOF)
    for u in np.linspace(-20.181, 20.181, 9):
        strip(m, u, 7.49, 3.117, 5.064, 0.163, 3.982, GREY)
    strip(m, 0, 9.203, 7.061, 44.994, 3.536, 0.138, INK)
    roof(m, body, g - 1.541, 16.177, PALE, ROOF)
    houses(m, q[13], q[14], 9, 4.019, True)
    rear(m, q[10], q[11], 9, g)
    curve(m, q, 5, 9, g)
    # Canted corner between the ground-floor entries at the south end.
    for i in range(15, 22):
        a, b = q[i], q[i + 1]
        frame(m, a, b)
        w = np.linalg.norm(b - a)
        trim(m, 0, 0.043, g - 0.562, w, 3.374, GREY, 0.163, "brick")
        trim(m, 0, 0.056, 7.066, w, 5.872, PALE if i % 2 else BOARD, 0.184)
        if i % 2:
            for z in (4.893, 7.944, 10.764):
                sill(m, 0, z, 0.848, 1.254, 1, 0.21)
        m.angles.pop()
    # White entrance blade at the inside of the bend, dark base and sloped eaves.
    w = frame(m, q[22], (-31.581, 27.945))
    trim(m, 0, 0.056, g - 1.046, w, 3.981, GREY, 0.225, "brick")
    boards(m, -3.671, 0.112, 7.064, 4.187, 8.963, SILVER)
    trim(m, -1.931, 0.281, g - 0.846, 2.677, 13.776, PALE, 0.543)
    trim(m, -1.937, 0.651, 17.219, 3.511, 0.201, INK, 1.921)
    sill(m, -1.936, 4.132, 1.821, 2.275, 2, 0.701)
    trim(m, -1.936, 1.016, 6.553, 2.819, 0.117, INK, 1.282)
    for i, z in enumerate((7.591, 10.542, 13.624)):
        sill(m, -1.939, z + 0.308, 1.018, 1.198, 1, 0.701)
        for x in (0.469, 1.796):
            sill(m, x, z + 0.197, 0.478, 1.331, 1, 0.231)
        for x in (-4.496, 4.46):
            if i == 2:
                sill(m, x, z + 0.466, 2.105, 1.141, 3, 0.244)
            else:
                sill(m, x, z - 0.153, 1.447, 2.074, 2, 0.238)
                guard(m, x, z - 0.143, 1.633, 0.502)
    trim(m, 1.631, 0.163, 4.182, 5.226, 2.941, INK, 0.224)
    for x in (0.824, 2.725):
        sill(m, x, 5.212, 0.744, 1.137, 1, 0.291)
    cornice(m, 0, 0.104, 16.028, w + 0.315)
    m.angles.pop()
    for i, (a, b) in enumerate(
        [
            ((-31.586, 27.943), (-45.819, 27.943)),
            ((-45.819, 27.943), (-45.774, 20.068)),
            ((-45.774, 20.068), (-51.243, 20.068)),
            ((-51.243, 20.068), q[27]),
        ],
        start=23,
    ):
        w = frame(m, a, b)
        trim(m, 0, 0.051, g - 1.117, w, 3.981, GREY, 0.179, "brick")
        n = max(1, round(w / 4.662))
        for j in range(n):
            x = w / n * (j + 0.5 - n * 0.5)
            for z in (7.944, 10.838, 13.869):
                sill(m, x, z, 1.523, 1.267)
            if i == 23:
                trim(m, x, 0.143, 4.112, 1.473, 2.282, PALE, 0.179)
        cornice(m, 0, 0.077, 16.012, w)
        m.angles.pop()
    for u in (-18.786, -13.375, -8.302, -3.333, 1.641, 6.641, 11.637, 14.934):
        bollard(m, u, 18.313, g)
    for t in (19.597, 21.716, 24.182, 26.775, 28.692):
        bollard(m, -30.811, t, 4.247)
    for t in (18.063, 18.854, 25.635, 26.611):
        shrub(m, -30.942, -t, 4.037, 0.616, 0.727)


def east(m, p, q, g):
    # The Raleigh House photographs show a four-storey return, a higher
    # stair, two lower voids and grey boarding between white cheeks.
    court = sh.box(3.056, -1, 11.366, 3.485)
    roof(m, p.difference(court), g - 1.215, 16.081, PALE, ROOF)
    roof(m, p.intersection(court), 6.921, 16.081, PALE, ROOF)
    strip(m, 6.935, 1.768, 6.883, 7.941, 3.453, 0.136, ALLOY)
    for x in (3.192, 7.115, 10.663):
        strip(m, x, 0.269, g - 0.868, 0.339, 0.382, 3.961, PALE)
    for x in (5.231, 8.739):
        trim(m, x, -3.362, 3.857, 2.969, 2.719, INK, 0.166)
    boards(m, 0.581, 0.104, 6.932, 6.834, 8.973, SILVER)
    for x in (-0.886, 1.293):
        sill(m, x, 4.769, 0.809, 1.206, 1, 0.231)
    trim(m, 0.392, 0.214, 4.401, 3.349, 0.119, ALLOY, 0.332)
    trim(m, -4.249, 0.217, 6.553, 4.377, 10.164, PALE, 0.562)
    rail(m, (-6.835, -0.241), (-1.953, -0.241), 16.913)
    rail(m, (-6.833, -0.241), (-6.833, 8.733), 16.913)
    trim(m, -4.233, 0.059, 3.087, 4.393, 3.503, PALE, 0.139)
    strip(m, -4.39, 4.38, 16.029, 4.912, 9.465, 0.773, SILVER)
    strip(m, -4.39, 4.38, 16.77, 5.376, 10.022, 0.167, INK)
    trim(m, -8.83, 0.121, 2.923, 4.153, 3.784, GREY, 0.136, "brick")
    trim(m, 0.532, 0.117, 2.975, 5.367, 3.869, GREY, 0.137, "brick")
    arc_end(m, -4.211, 3.781)
    for x in (-8.729, -6.95):
        sill(m, x, 4.883, 1.096, 1.205, 1, 0.233)
    for z in (7.268, 10.225, 13.229):
        sill(m, -4.325, z + 0.316, 0.964, 1.338, 1, 0.598)
        for x in (-1.159, 2.143, 9.427):
            sill(m, x, z + 0.392, 0.714, 1.232, 1, 0.207)
        for x in (-8.877, 5.462):
            if z > 12:
                sill(m, x, z + 0.46, 2.077, 1.294, 3, 0.197)
            else:
                sill(m, x, z + 0.044, 1.533, 2.135, 2, 0.188)
                guard(m, x, z + 0.063, 1.873, 0.458)
    cornice(m, 0, 0.122, 15.958, 21.868)
    frame(m, q[4], q[5])
    for z in (7.872, 10.849, 13.812):
        sill(m, -3.913, z, 0.737, 1.27, 1)
        sill(m, 2.718, z, 1.472, 1.27)
    trim(m, 0, 0.078, 2.737, 11.078, 4.049, GREY, 0.162, "brick")
    cornice(m, 0, 0.112, 15.941, 11.392)
    m.angles.pop()
    frame(m, q[3], q[4])
    for x in np.linspace(-8.661, 8.678, 6):
        for z in (4.516, 7.856, 10.763, 13.712):
            sill(m, x, z, 1.377, 1.291)
    cornice(m, 0, 0.133, 15.925, 22.026)
    m.angles.pop()


def columbus(m, p, q, g):
    # North side is the taller Chapel Road address. X positive towards west.
    stem = sh.box(-9, 61.887, 0.071, 70)
    pent = sh.box(-10.361, -1, 10.321, 19.332)
    roof(m, p.difference(stem).difference(pent), g - 1.248, 19.41, PALE, ROOF)
    roof(m, p.intersection(stem), g - 1.191, 16.489, PALE, ROOF)
    for a, b in ((-10.361, 0), (0, 10.321)):
        roof(
            m,
            p.intersection(pent).intersection(sh.box(a, -1, b, 8.754)),
            g - 1.273,
            lambda x, y: 22.943 + abs(x) * 0.087,
            PALE,
            ROOF,
        )
    roof(
        m,
        p.intersection(pent).intersection(sh.box(-11, 8.754, 11, 21)),
        g - 1.277,
        22.328,
        PALE,
        ROOF,
    )
    for y in (44.116, 57.249):
        strip(m, 0.521, y, 19.376, 17.062, 5.454, 1.062, SILVER)
        strip(m, 0.521, y, 20.415, 17.379, 5.563, 0.134, ROOF)
    # The raised entrance and two lateral flights leave the cellar lights visible.
    trim(m, 0, 0.043, 2.537, 20.611, 5.492, GREY, 0.163, "brick")
    boards(m, -11.596, 0.069, 5.095, 2.523, 14.129, SILVER)
    boards(m, 11.724, 0.069, 5.095, 2.622, 14.129, SILVER)
    for x in (-11.572, 11.844):
        for z in (5.958, 8.766, 11.576, 14.381, 17.159):
            sill(m, x, z, 1.074, 1.281, 2, 0.228)
    for hand in (-1, 1):
        # Open parking grilles and low painted infill under the return balconies.
        trim(m, hand * 14.894, 0.082, 2.861, 3.841, 2.253, GREY, 0.172, "brick")
        trim(m, hand * 14.894, 0.202, 3.744, 2.594, 0.844, BLACK, 0.117)
        for z in np.arange(3.793, 4.538, 0.136):
            trim(m, hand * 14.894, 0.269, z, 2.574, 0.039, ALLOY, 0.047)
        trim(m, hand * 7.579, 0.114, 3.251, 1.821, 0.823, BLACK, 0.147)
        for x in (-0.232, 0.21, 0.654, 1.09, 1.534):
            trim(m, hand * (6.925 + x), 0.202, 3.252, 0.073, 0.817, GREY, 0.067)
        stack(m, hand * 15.041, 3.362, 5.217, 4, 2.854, 1.412)
        for v in (-1, 1):
            strip(m, 15.041 * hand + v * 1.614, -1.325, 2.427, 0.116, 0.127, 2.728, INK)
        sill(m, hand * 15.062, 17.383, 2.226, 1.238, 3)
        for i in range(5):
            z = 5.362 + i * 2.849
            sill(m, hand * 8.074, z, 1.644, 2.129, 2, 0.164)
            guard(m, hand * 8.074, z + 0.049, 1.856, 0.389)
            for x in (2.087,):
                sill(m, hand * x, z + 0.151, 0.491, 1.036, 1, 0.159)
            trim(m, hand * 5.023, 0.187, z + 0.141, 1.572, 2.169, SEA, 0.093)
            sill(m, hand * 5.514, z + 0.298, 0.554, 1.922, 1, 0.257)
            for j in range(5):
                trim(
                    m,
                    hand * 4.786,
                    0.253,
                    z + 0.393 + j * 0.335,
                    0.837,
                    0.032,
                    ALLOY,
                    0.044,
                )
        trim(m, hand * 4.565, 0.143, 19.544, 8.702, 3.004, SILVER, 0.235)
        sill(m, hand * 4.764, 19.73, 6.976, 2.656, 5, 0.307)
        guard(m, hand * 4.783, 19.697, 7.197, 0.547)
        # V-shaped metal penthouse coping runs down towards the stair.
        m.poly(
            [
                (hand * 0.04, 0.029, 22.898),
                (hand * 10.517, 0.028, 23.824),
                (hand * 10.517, -0.671, 23.826),
                (hand * 0.04, -0.671, 22.897),
            ],
            GREY,
            "paint",
        )
        rod(
            m,
            (hand * 0.039, -0.672, 22.911),
            (hand * 10.517, -0.672, 23.818),
            0.114,
            INK,
            4,
        )
    for z in (8.082, 10.959, 13.824, 16.696, 19.574):
        sill(m, 0, z, 1.966, 2.495, 2, 0.214)
        trim(m, 0, 0.259, z - 0.114, 2.349, 0.179, DARKBLUE, 0.193)
    cornice(m, 0, 0.151, 19.182, 34.344)
    arc_end(m, 0, 5.321)
    m.box(0, -0.856, 2.705, 2.546, 1.828, 2.678, GREY, "brick")
    for hand in (-1, 1):
        for i in range(9):
            strip(
                m,
                hand * (1.344 + 0.284 * i),
                -0.85,
                2.877,
                0.289,
                1.766,
                2.358 - 0.178 * i,
                ALLOY,
            )
        rod(m, (hand * 1.181, -1.692, 6.278), (hand * 3.873, -1.692, 4.656), 0.04, INK)
        for i in range(5):
            x = 1.194 + i * 0.662
            rod(
                m,
                (hand * x, -1.692, 5.262 - i * 0.405),
                (hand * x, -1.692, 6.289 - i * 0.405),
                0.031,
                INK,
            )
    rail(m, (-1.184, -1.692), (1.184, -1.692), 5.343)
    for hand in (-1, 1):
        for j in range(5):
            shrub(
                m,
                hand * (6.557 + j * 0.821),
                0.511,
                3.314,
                0.498,
                0.614 + 0.139 * (j % 2),
            )
    # Avenue sign and a no-entry blade on separate poles.
    x = 15.754
    rod(m, (x, -2.082, 2.944), (x, -2.082, 6.291), 0.042, GREY, 8)
    rod(m, (x, -2.083, 5.928), (x, -2.171, 5.928), 0.336, (166, 46, 41), 20)
    trim(m, x, 2.195, 5.859, 0.529, 0.133, PALE, 0.061)
    # Balcony stacks and blue-glass stair at the western lawn.
    for i in (9, 13):
        w = frame(m, q[i], q[i + 1])
        stack(m, 0.044, 4.744, 5.357, 5, 2.881, 1.404)
        for x in (-w * 0.5 + 1.071, -3.351, 3.738, w * 0.5 - 1.439):
            for j in range(5):
                z = 5.873 + 2.875 * j
                sill(m, x, z, 1.094 if abs(x) > 4 else 0.698, 1.301, 1)
        trim(m, 0, 0.051, 2.322, w, 2.732, GREY, 0.146, "brick")
        cornice(m, 0, 0.108, 19.239, w + 0.192)
        m.angles.pop()
    frame(m, q[11], q[12])
    tube(m, -0.36, 0.024, 4.685, 16.636, 1.741)
    trim(m, 2.212, 0.116, 3.188, 1.338, 16.377, SILVER, 0.276)
    for j in range(5):
        sill(m, 2.237, 5.647 + j * 2.887, 0.724, 1.289, 1, 0.317)
    m.angles.pop()
    strip(m, 8.17, 39.703, 19.393, 5.371, 5.341, 1.822, GREY)
    # Short wing ends and eastern face across the second green.
    for a, b, n, levels in [
        (q[3], q[4], 3, 5),
        (q[5], q[6], 4, 5),
        (q[16], q[17], 2, 5),
        (q[18], q[19], 2, 4),
        (q[0], q[2], 13, 5),
    ]:
        w = frame(m, a, b)
        for i in range(n):
            x = (i + 0.5 - 0.5 * n) * w / n
            if n > 5 and i in (2, 6, 9):
                stack(m, x, 3.276, 4.626, 5, 2.927, 1.257)
            else:
                for j in range(levels):
                    sill(
                        m,
                        x,
                        5.156 + j * 2.966,
                        1.344 if i % 3 else 0.879,
                        1.386,
                        2 if i % 3 else 1,
                    )
        cornice(m, 0, 0.125, 19.214 if levels == 5 else 16.337, w + 0.159)
        m.angles.pop()


DARKBLUE = (58, 84, 99)


def raleigh(m, p, q, g):
    # This one source polygon also includes the lower townhouses. Keep the
    # sharp height change where the rear gardens meet the four-storey return.
    # The source western edge includes the paved strip beyond the curving wall.
    # Keep the footprint and follow May 2024 roof returns above this strip.
    line = [
        (-24.229, 9.014),
        (-22.548, 7.423),
        (-20.777, 5.347),
        (-18.913, 3.71),
        (-16.873, 2.963),
        (-14.825, 2.531),
        (-12.656, 2.536),
        (-9.961, 2.55),
    ]
    front = sh.Polygon([*line, (9.984, 2.55), (9.984, -4.12), (-24.229, -4.12)])
    roof(m, p.intersection(front), g - 1.024, 4.263, ALLOY, GREY)
    p = p.difference(front)
    terrace = sh.box(9.985, 6.734, 54, 22.249)
    upper = sh.box(-27, -4, -3.178, 26.411)
    stair = sh.box(-15.663, 16.693, -9.787, 25)
    low = sh.box(-26, 17.993, -15.663, 26)
    east = sh.box(-25, -3.691, -11.364, 17.993)
    cap = upper.difference(stair).difference(low)
    roof(
        m,
        p.intersection(terrace),
        g - 1.379,
        lambda x, y: 12.107 + y * 0.054,
        BRICK,
        ROOF,
        "brick",
    )
    roof(m, p.difference(terrace).difference(upper), g - 1.367, 16.729, PALE, ROOF)
    roof(m, p.intersection(low), g - 1.243, 16.684, PALE, ROOF)
    roof(m, p.intersection(stair), g - 1.12, 21.444, PALE, ROOF)
    roof(m, p.intersection(cap).intersection(east), g - 1.127, 20.418, PALE, ROOF)
    roof(m, p.intersection(cap).difference(east), g - 1.114, 19.526, PALE, ROOF)
    # The stepped west return has a solid end wall above the roof of no. 29.
    houses(m, q[29], q[0], 7, 4.392)
    rear(m, q[15], q[16], 7, 4.315)
    curve(m, q, 17, 22, 4.217)
    frame(m, q[22], q[23])
    for z in (5.079, 7.778, 10.753):
        for x in (-3.384, 2.535):
            sill(m, x, z, 1.412 if x > 0 else 0.836, 1.331, 2 if x > 0 else 1)
    trim(m, -1.163, 0.094, 4.112, 1.171, 2.353, PALE, 0.176)
    cornice(m, 0, 0.16, 12.536, 11.643)
    m.angles.pop()
    w = frame(m, q[0], q[1])
    trim(m, 0, 0.033, 3.363, w, 1.197, GREY, 0.132, "brick")
    stack(m, -7.549, 2.922, 6.821, 3, 2.927, 1.385)
    stack(m, 1.794, 3.922, 6.819, 4, 2.957, 1.385)
    boards(m, -4.433, 0.082, 4.405, 2.129, 11.983, SILVER)
    for x in (-4.515, -2.319, 5.118, 8.121):
        for j in range(4 if x < 6 else 5):
            sill(m, x, 4.999 + j * 2.94, 1.067, 1.232, 1, 0.217)
    cornice(m, -3.397, 0.131, 16.572, 12.863)
    cornice(m, 6.776, 0.152, 19.354, 7.291)
    m.angles.pop()
    frame(m, q[1], q[2])
    trim(m, 0, 0.092, 3.683, 5.464, 1.577, GREY, 0.276, "brick")
    for z in (5.438, 8.617, 11.881, 15.102, 18.004):
        sill(m, -0.714, z, 0.949, 1.46, 1, 0.155)
        sill(m, 1.314, z, 0.792, 1.232, 1, 0.155)
    strip(m, -2.434, -0.108, 4.177, 0.109, 0.143, 16.057, GREY)
    cornice(m, 0, 0.072, 21.272, 5.599)
    m.angles.pop()
    # The projecting blue curtain wall sits at the bend, over a dark base.
    frame(m, q[2], q[3])
    tube(m, -4.013, 0.038, 4.306, 17.184, 1.534)
    trim(m, -1.527, 0.083, 3.628, 1.858, 12.975, SILVER, 0.261)
    for x in (-1.625, 2.249, 5.155):
        for z in (4.927, 7.876, 10.826, 13.753):
            sill(m, x, z, 1.289, 1.439, 2, 0.234)
    cornice(m, 2.197, 0.144, 16.571, 9.022)
    m.angles.pop()
    # Rounded street frontage and courtyard recesses share a darker ground level.
    for i, (a, b) in enumerate(pairwise(line), 5):
        w = frame(m, a, b)
        trim(m, 0, 0.083, 3.026, w, 3.744, GREY, 0.154, "brick")
        for j in range(4):
            sill(m, 0, 7.111 + 3.165 * j, min(2.059, w - 0.351), 1.834, 2)
            if i in (7, 9, 11):
                guard(m, 0, 7.152 + j * 3.165, 1.892, 0.447)
        cornice(m, 0, 0.118, 20.212 if i < 11 else 19.357, w + 0.066)
        m.angles.pop()
    frame(m, (-9.961, 2.55), (9.976, 2.55))
    for x in (-8.73, -5.925, -2.278, 1.361, 4.958, 8.637):
        for j in range(5 if x < -3.6 else 4):
            sill(m, x, 5.165 + j * 3.06, 1.332, 1.421)
    trim(m, 0, 0.139, 3.101, 19.937, 1.284, GREY, 0.23)
    cornice(m, -6.549, 0.106, 19.353, 6.951)
    cornice(m, 3.414, 0.128, 16.562, 13.398)
    m.angles.pop()
    for x in (-7.871, -5.613, -2.946, 0.154, 3.363, 5.657):
        shrub(m, x, -19.123, 3.918, 0.697, 0.698)
    for t in np.arange(12.381, 37.367, 4.227):
        for a in (0, 0.827, 1.662):
            shrub(m, t + a, -19.094, 4.016, 0.503, 0.791)
        bollard(m, t, 20.124, 4.121)


BUILDERS = {
    "columbus": columbus,
    "raleigh": raleigh,
    "garden": garden,
    "hawke": hawke,
    "east": east,
}


def blockers():
    out = []
    for entry in STUDY.values():
        d = entry["design"]
        _, mid, ax = locality(d)

        def post(x, y, r=0.137, mid=mid, ax=ax):
            out.append((*(mid + ax @ np.array([x, y])), r))

        def area(a, b, x, y, post=post):
            for u in np.arange(a + 0.146, x, 0.449):
                for v in np.arange(b + 0.144, y, 0.442):
                    post(u, v, 0.328)

        match d["style"]:
            case "garden":
                for x in np.arange(-13.988, 12.878, 4.405):
                    post(x, -1.041, 0.564)
                    post(x + 0.954, -1.037, 0.517)
            case "hawke":
                for u in (
                    -18.786,
                    -13.375,
                    -8.302,
                    -3.333,
                    1.641,
                    6.641,
                    11.637,
                    14.934,
                ):
                    post(u, 18.313)
                for t in (19.597, 21.716, 24.182, 26.775, 28.692):
                    post(-30.811, t)
                for t in (18.063, 18.854, 25.635, 26.611):
                    post(-30.942, t, 0.49)
                area(-31.602, 19.811, -30.778, 21.946)
            case "raleigh":
                for x in (-7.871, -5.613, -2.946, 0.154, 3.363, 5.657):
                    post(x, 19.123, 0.644)
                for t in np.arange(12.381, 37.367, 4.227):
                    for a in (0, 0.827, 1.662):
                        post(t + a, 19.094, 0.509)
                    post(t, 20.124)
            case "columbus":
                post(15.754, -2.082)
                area(-3.699, -1.804, 3.695, -0.033)
                for hand in (-1, 1):
                    for v in (-1, 1):
                        post(15.041 * hand + v * 1.614, -1.325, 0.126)
                    for i in range(5):
                        post(hand * (6.557 + i * 0.821), -0.511, 0.461)

    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
