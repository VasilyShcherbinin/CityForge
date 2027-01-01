"""Chapel Mills, Thomas Blake Avenue, Old Mill Lane and Nelson Street.
The numbered views in chapelquay.json describe the material evidence.
Dimensions in metres, roof levels ODN.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap, door, patch, rain, shutter, span
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/chapelquay.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in data["buildings"] + data["extension"]
        if r["id"] in KEYS
    }


BUFF = (185, 152, 108)
CREAM = (215, 196, 165)
WHITE = (224, 222, 210)
CHARCOAL = (65, 71, 79)
LIGHT = (167, 175, 178)
GLASS = (69, 92, 106)
GREY = (117, 120, 125)
WOOD = (123, 82, 57)
BRICK = (141, 68, 46)
CLAY = (168, 92, 59)
GOLD = (197, 147, 53)
DARK = (40, 45, 49)
BLUE = (40, 67, 91)
IRON = (68, 74, 79)
GREEN = (41, 82, 75)
TILE = (140, 70, 52)
FELT = (116, 104, 91)
SEA = (108, 147, 155)


def light(m, x, z, w, h, n=2, d=0.127, c=DARK):
    win(m, x, z, w, h, n, 1, c, d, GLASS)


def mill(m, p, q, g):
    # Profile from discrete EA ridges, the old steam mill
    # stands lower than the later grain store. Four mini-hips meet the quay.
    old = p.intersection(sh.box(-16, -1, 0.27, 13.561))
    for j in range(4):
        a = -15.17 + j * 3.86
        b = a + 3.86
        x = (a + b) / 2
        part = old.intersection(sh.box(a, -1, b, 14))
        hip = sh.Polygon([(a, -1), (b, -1), (b, 0.095), (x, 1.93), (a, 0.095)])
        roof(
            m,
            part.intersection(hip),
            g - 0.983,
            lambda x, y: 10.282 + y * 0.683,
            BRICK,
            TILE,
            "brick",
        )
        span(m, part.difference(hip), g, x, 11.602, 0.684, BRICK, TILE)
        for z in (4.198, 6.568, 8.568):
            light(m, x, z, 0.968, 1.046, 2, 0.158, WHITE)
        trim(m, x, 0.114, 10.147, b - a, 0.096, WOOD, 0.149)
    east = p.intersection(sh.box(0.27, -1, 19, 13.561))
    roof(m, east, g - 1.047, 10.491, BRICK, GREY, "brick")
    for x in (1.907, 5.343, 8.783, 12.435):
        for z in (4.283, 6.612, 8.573):
            light(m, x, z, 1.116, 1.089, 2, 0.174, WHITE)
    trim(m, 9.128, 0.666, 7.25, 2.073, 3.281, WOOD, 0.726)
    for z in (7.414, 8.901):
        trim(m, 9.128, 0.689, z, 1.578, 1.302, GREEN, 0.072)
    strip(m, 9.128, -0.518, 10.451, 2.298, 1.813, 0.117, TILE)
    # Tiled slopes around a shallow, nearly level upper deck.
    mass = p.intersection(sh.box(-20, 13.561, 26, 40))
    wing = sh.box(15.13, 21.584, 26, 38)
    span(m, mass.intersection(wing), g, 19.39, 13.992, 0.576, BRICK, TILE)
    main = mass.difference(wing)
    planes = [
        (sh.box(-18, 13.42, 15.13, 16.114), lambda x, y: 11.762 + (y - 13.56) * 0.893),
        (
            sh.Polygon(
                [
                    (-12.583, 16.114),
                    (-8.516, 16.114),
                    (-8.516, 30.466),
                    (-12.584, 34.221),
                    (-16, 35),
                    (-16, 16.114),
                ]
            ),
            lambda x, y: 13.948 + (x + 8.516) * 0.779,
        ),
        (sh.box(-16, 30.466, 15.132, 38), lambda x, y: 14.092 - (y - 30.466) * 0.704),
    ]
    for shape, top in planes:
        bit = main.intersection(shape)
        roof(
            m,
            bit,
            g - 1.087,
            top,
            WHITE if shape.bounds[3] > 36 else BRICK,
            TILE,
            "brick",
        )
        main = main.difference(shape)
    roof(m, main, g - 1.078, 14.157, BRICK, FELT, "brick")
    # West elevation. Dormer faces, boarded hoist doors and iron ties.
    w = frame(m, q[5], q[6])
    trim(m, -11.936, 0.072, g - 0.544, 8.64, 8.547, (181, 177, 159), 0.131, "brick")
    for x in (-13.998, -11.848, -9.698):
        for z in (6.298, 8.833):
            win(m, x, z, 1.039, 1.249, 3, 2 if z < 8 else 1, WHITE, 0.169, DARK)
    shutter(m, -11.852, g, 2.989, 2.948, (88, 71, 64), GREY, 0.228)
    for x in (-2.598, 9.176):
        m.poly(
            [
                (x - 2.819, -0.148, 10.768),
                (x + 2.819, -0.148, 10.768),
                (x, -0.148, 14.234),
            ],
            WHITE,
            "brick",
        )
        for h in (-1, 1):
            c = x + h * 2.846
            m.poly(
                [
                    (x, -0.323, 14.292),
                    (c, -0.323, 10.913),
                    (c, 4.76, 10.913),
                    (x, 4.76, 14.292),
                ][::h],
                TILE,
                "paint",
            )
            rod(m, (x, -0.334, 14.32), (c, -0.334, 10.9), 0.107, (180, 175, 165), 6)
        trim(m, x, 0.17, g - 0.416, 5.592, 8.428, WHITE, 0.197, "brick")
        trim(m, x, 0.194, g - 0.314, 2.433, 2.674, GREEN, 0.097)
        trim(m, x, 0.269, g + 2.333, 2.918, 0.199, GREY, 0.281)
        for z in (6.329, 8.789, 11.138):
            trim(m, x, 0.185, z, 1.261, 1.629, (175, 171, 155), 0.133, "brick")
            for v in (-0.53, 0.53):
                trim(m, x + v, 0.216, z + 0.843, 0.172, 0.058, DARK, 0.039)
        for u in (-2.093, 2.093):
            for z in (5.488, 8.27):
                trim(m, x + u, 0.202, z, 0.397, 0.043, DARK, 0.067)
                trim(m, x + u, 0.202, z - 0.194, 0.048, 0.413, DARK, 0.073)
    for x in (-6.636, 1.312, 5.463, 13.174):
        for z in (6.092, 8.661):
            light(m, x, z, 1.013, 0.877, 2, 0.157, WHITE)
    m.angles.pop()
    for i in (6, 7, 9):
        w = frame(m, q[i], q[i + 1])
        for x in np.linspace(-w * 0.247, w * 0.247, 2):
            for z in [4.155, 6.426, 8.668]:
                win(m, x, z, 1.094, 1.123, 2, 2, WHITE, 0.127, GLASS)
        rain(m, 0.451 * w, g, 10.29, IRON)
        m.angles.pop()
    for i in [1, 2, 4]:
        w = frame(m, q[i], q[i + 1])
        if i != 2:
            for x in (-2.78, 0, 2.781):
                for z in (6.269, 8.849):
                    light(m, x, z, 1.147, 1.172, 2, 0.173, WHITE)
            door(m, 0, g, WOOD)
        m.angles.pop()


def yellow(m, p, q, g):
    level = span(m, p, g, 10.477, 10.817, 0.117, BRICK, FELT, 1)
    cap(m, level, -16.037, 10.477, 16.067, 10.477, IRON)
    for x in (-12.037, -4.235, 5.031, 12.275):
        patch(m, level, x, 5.133, 1.583, 5.99, (141, 125, 98))
        patch(m, level, x, 16.111, 1.671, 6.918, (147, 130, 104))
    trim(m, 0, 0.127, 5.917, 32.303, 3.539, GOLD, 0.172)
    for x in (-12.72, -5.3, 2.24, 10.553):
        light(m, x, 7.217, 5.521, 0.866, 4, 0.213)
    for x in [-13.221, -5.741, 2.379, 10.973]:
        shutter(m, x, g, 5.461, 3.166, CHARCOAL, DARK, 0.174, 0.449)
    for a, b in [(q[0], q[1]), (q[3], q[4])]:
        w = frame(m, a, b)
        trim(m, 0, 0.124, 5.889, w, 3.636, GOLD, 0.178)
        m.poly(
            [(-w / 2, -0.11, 9.441), (w / 2, -0.11, 9.441), (0, -0.11, 10.853)],
            GOLD,
            "paint",
        )
        for x in (-8.529, -2.691, 3.072, 8.394):
            light(m, x, 7.263, 3.738, 0.766, 3, 0.219)
        board(m, 0, 8.364, 6.846, 1.181, BLUE, 0.218)
        trim(m, 0, 0.239, 8.811, 4.822, 0.189, LIGHT, 0.077)
        for x in [-8.17, -2.428, 3.513, 8.446]:
            shutter(m, x, g, 4.234, 3.169, DARK, IRON, 0.186, 0.52)
        m.angles.pop()
    rod(m, (-13.917, 2.225, 8.994), (-13.917, 2.225, 11.116), 0.336, LIGHT, 9)
    rod(m, (-13.917, 2.225, 10.936), (-13.917, 13.264, 10.936), 0.244, LIGHT, 9)


def deck(m, x, z, w, d=1.318, clear=False, slab=DARK):
    strip(m, x, -0.477 * d, z - 0.183, w, d + 0.046, 0.182, slab)
    strip(m, x, -d, z - 0.052, w + 0.041, 0.079, 0.065, IRON)
    strip(m, x, -d, z + 1.065, w + 0.056, 0.043, 0.051, IRON)
    if clear:
        trim(m, x, d + 0.014, z + 0.023, w, 1.026, SEA, 0.044, "glass")
        for t in (-1, 1):
            m.box(x + t * 0.497 * w, -d * 0.5, z, 0.032, d, 1.073, SEA, "glass")
    for u in np.linspace(
        -w * 0.49, w * 0.49, max(3, round(w / (1.22 if clear else 0.282)))
    ):
        strip(m, x + u, -d, z, 0.031, 0.031, 1.098, IRON)
    for t in (-1, 1):
        strip(m, x + t * 0.493 * w, -d * 0.5, z + 1.062, 0.049, d, 0.059, IRON)
        if not clear:
            for v in np.arange(0.271, d, 0.338):
                strip(m, x + t * 0.493 * w, -v, z, 0.032, 0.035, 1.085, IRON)


def front_tree(m, x, d, g):
    rod(m, (x, -d, g - 0.517), (x, -d, g + 3.723), 0.121, WOOD, 7)
    for a, b, z in ((-1.0, 0.0, 2.691), (0.918, 0.175, 2.735), (0.063, -0.585, 3.536)):
        rod(m, (x, -d, g + 1.579), (x + a, -d + b, g + z + 0.318), 0.067, WOOD, 5)
        shrub(m, x + a, d - b, g + z, 1.478, 2.597)


def stacks(m, w, g, n, doorbay, plant=False):
    # Four floors, narrow standing-seam stair hoods, white balconies.
    trim(m, 0, 0.046, g - 0.296, w, 2.922, CHARCOAL, 0.092, "brick")
    dim = w / n
    for j in range(n):
        x = dim * (j + 0.5 - n / 2)
        isdoor = j in doorbay
        trim(m, x, 0.097, 15.825, dim - 0.166, 0.147, LIGHT, 0.266)
        strip(m, x, -0.672, 15.821, dim - 0.156, 1.572, 0.132, WHITE)
        trim(m, x, 0.088, g + 0.51, 3.627, 10.819, WOOD, 0.121)
        if isdoor:
            edge = 1 if j < n / 2 else -1
            t = x + edge * dim * 0.368
            trim(m, t, 0.115, g - 0.369, 1.884, 12.467, (106, 101, 91), 0.156, "brick")
            door(m, t, g, DARK)
            trim(m, t, 0.463, 6.347, 1.267, 9.421, LIGHT, 0.509)
            for i in range(3):
                light(m, t, 6.635 + 2.936 * i, 1.023, 2.356, 2, 0.511, IRON)
            x -= 0.427 * edge
        for i in range(4):
            z = g + 2.914 * i
            light(m, x + 0.445, z + 0.677, 2.551, 1.903, 2, 0.187, LIGHT)
            light(m, x - 1.487, z + 0.311, 0.951, 2.228, 1, 0.187, LIGHT)
            if i:
                deck(m, x, z + 0.174, 4.447, 1.165, False, WHITE)
            elif plant:
                for v in (0, 1.127):
                    strip(m, x, -1.946, z + v, 4.468, 0.063, 0.055, IRON)
                for u in np.arange(-2.196, 2.222, 0.211):
                    strip(m, x + u, -1.946, g - 0.173, 0.032, 0.037, 1.308, IRON)
                for a in (-1.023, 0.013, 0.941):
                    shrub(m, x + a, 0.73, g - 0.125, 0.557, 0.913)
        if not isdoor:
            light(m, x + dim * 0.398, g + 4.423, 0.669, 1.161, 1)
        trim(m, x + dim * 0.5 - 0.064, 0.119, g - 0.23, 0.066, 12.296, LIGHT, 0.153)


def back(m, q, idx, g, floor=2.915, rows=4):
    for i in idx:
        w = frame(m, q[i], q[i + 1])
        n = max(1, round(w / 3.93))
        for j in range(n):
            for h in range(rows):
                light(
                    m,
                    w * ((j + 0.5) / n - 0.5),
                    g + h * floor + 0.75,
                    min(w * 0.61, 1.573),
                    1.487,
                    2,
                )
        m.angles.pop()


def panels(m, x, y, w, d, z):
    strip(m, x, y, z, w, d, 0.062, CHARCOAL)
    for t in np.arange(x - w / 2, x + w / 2 + 0.073, 1.098):
        strip(m, t, y, z + 0.052, 0.037, d, 0.039, LIGHT)
    for v in np.arange(y - d / 2, y + d / 2, 0.937):
        strip(m, x, v, z + 0.053, w, 0.039, 0.04, GREY)


def north(m, p, q, g):
    arm = sh.box(10.999, 13.047, 30, 56)
    roof(m, p.difference(arm), g - 1.282, lambda x, y: 15.959 - 0.086 * y, WHITE, GREY)
    roof(
        m,
        p.intersection(arm),
        g - 1.282,
        lambda x, y: 15.956 - 0.097 * (23.773 - x),
        WHITE,
        GREY,
    )
    stacks(m, 47.698, g, 6, (1, 4), True)
    w = frame(m, q[0], q[1])
    stacks(m, w, g, 6, (1, 4), False)
    m.angles.pop()
    back(m, q, [2, 4, 7, 11, 12], g)
    for x in (-14.41, 0, 14.34):
        panels(m, x, 6.1, 11.214, 3.989, 15.824)
    for y in (20.112, 34.65):
        panels(m, 18.58, y, 4.55, 10.81, 15.816)


def south(m, p, q, g):
    roof(m, p, g - 1.323, lambda x, y: 15.921 - 0.095 * y, WHITE, GREY)
    stacks(m, 43.469, g, 6, (0, 2, 5), True)
    back(m, q, [2, 4, 6, 8, 9], g)
    for x in (-14.388, 0.099, 14.383):
        panels(m, x, 5.546, 10.807, 3.82, 15.784)
    for x in (-12.421, 1.997, 16.811):
        front_tree(m, x, 2.996, g)


def slot(m, x, g, w, count=3, depth=1.27):
    for j in range(count):
        z = g + 3.001 * (j + 1) + 0.183
        light(m, x, z + 0.045, w * 0.754, 2.121, 3)
        deck(m, x, z, w, depth)
    for u in (x - w * 0.5, x + w * 0.5):
        trim(
            m,
            u,
            depth + 0.152,
            g - 0.517,
            0.578,
            count * 3.001 + 3.724,
            BUFF,
            depth + 0.311,
            "brick",
        )
    trim(
        m,
        x,
        depth + 0.153,
        g + count * 3.001 + 2.786,
        w + 0.433,
        0.412,
        BUFF,
        depth + 0.336,
        "brick",
    )


def shops(m, p, q, g):
    roof(m, p, g - 1.12, 14.924, BUFF, GREY, "brick")
    for a, b in [(q[1], q[2]), (q[0], q[1])]:
        w = frame(m, a, b)
        trim(m, 0, 0.037, g - 0.351, w, 3.261, (158, 130, 92), 0.125, "brick")
        for x in (-w * 0.335, 0, w * 0.335):
            light(m, x, g - 0.18, w * 0.225, 2.977, 3, 0.171, IRON)
        trim(m, 0, 0.113, 14.816, w, 0.149, DARK, 0.161)
        if w > 20:
            slot(m, -9.43, g, 5.601)
            for j in range(3):
                z = g + 3.197 + 3 * j
                for x in (-4.015, -0.635):
                    light(m, x, z + 0.274, 1.304, 1.867, 1)
                trim(m, 6.507, 0.047, z + 0.181, 7.221, 2.09, CHARCOAL, 0.096)
                for x in (3.526, 9.388):
                    light(m, x, z + 0.156, 1.263, 2.074, 1, 0.195)
                deck(m, 6.369, z, 7.017, 1.369)
        else:
            for j in range(3):
                z = g + 3.236 + 3 * j
                light(m, 0.059, z + 0.082, 3.844, 2.047, 3)
                deck(m, 0, z, 4.474, 1.265)
                for x in (-5.928, 5.875):
                    trim(m, x, 0.061, z + 0.144, 3.935, 1.907, CHARCOAL, 0.109)
                    for t in (-1, 1):
                        light(m, x + t * 1.419, z + 0.142, 0.977, 1.872, 1, 0.208)
        rain(m, -w * 0.201, g, 14.633, DARK)
        m.angles.pop()
    back(m, q, [0, 3], g, 3.05)
    strip(m, -13.829, -0.627, g - 0.491, 0.083, 0.083, 3.424, IRON)
    strip(m, -13.829, -0.627, g + 2.35, 0.476, 0.081, 0.549, LIGHT)


def lane(m, p, q, g):
    # Two recessed end loggias lie inside the west wall, clear of the traffic lane.
    inset = sh.union_all(
        [sh.box(x - 2.452, -0.23, x + 2.452, 1.265) for x in (-15.449, 19.226)]
    )
    roof(m, p.difference(inset), g - 1.143, 15.448, BUFF, GREY, "brick")
    roof(m, p.intersection(inset), 14.927, 15.448, BUFF, GREY, "brick")
    strip(m, 5.238, 4.811, 15.43, 3.878, 2.659, 0.954, GREY)
    frame(m, (-18.714, 1.265), (18.714, 1.265))
    slot(m, -15.449, g, 4.589, 3, 1.072)
    slot(m, 19.226, g, 4.687, 3, 1.072)
    m.angles.pop()
    trim(m, 2.531, 0.107, g - 0.316, 3.311, 12.421, CHARCOAL, 0.125)
    for j in range(4):
        for x in (-10.866, -7.783, -4.864, -1.768, 6.044, 9.057, 11.73, 14.314):
            light(m, x, g + 0.799 + 3.004 * j, 1.296, 1.783, 1)
        light(m, 2.581, g + 0.411 + 3.002 * j, 1.707, 2.092, 2, 0.247)
    strip(m, 2.382, -0.745, g + 2.678, 3.968, 1.561, 0.183, DARK)
    back(m, q, [3, 4, 5, 6, 8, 9, 10], g, 3.02)
    frame(m, q[11], q[0])
    for j in range(4):
        for x in (-8.774, -4.73, -1.77, 1.336, 4.354, 7.936):
            light(
                m,
                x,
                g + 0.721 + 3.007 * j,
                2.689 if abs(x) > 7 else 1.267,
                1.879,
                2 if abs(x) > 7 else 1,
            )
    m.angles.pop()


def tall_lights(m, x, g, n, w=1.217, cols=1, d=0.154):
    for i in range(n):
        light(m, x, g + 3.863 + 3.01 * i, w, 1.832, cols, d)


def iron_stack(m, x, g, n, w=3.041, clear=False, base=0):
    for j in range(base, n):
        z = g + 3.412 + 3.008 * j
        light(m, x, z + 0.084, w * 0.773, 2.142, 2, 0.149)
        deck(m, x, z, w, 1.408, clear, LIGHT if clear else DARK)


def courses(m, w, g):
    for y in np.arange(0.227, 2.836, 0.19):
        trim(m, 0, 0.047, g + y, w, 0.031, (150, 117, 78), 0.077)


def podium_gate(m, x, g):
    # Open sliding leaves lie against the pavement outside the vehicle path.
    for y in [0, 0.668, 2.216]:
        trim(m, x, 2.911, g + y, 5.397, 0.064, IRON, 0.083)
    for u in np.arange(-2.639, 2.696, 0.158):
        trim(m, x + u, 2.902, g - 0.186, 0.031, 2.403, IRON, 0.051)
    for u in (-2.697, 2.697):
        trim(m, x + u, 2.951, g - 0.327, 0.106, 2.87, DARK, 0.116)


def entry_lamp(m, x, g):
    rod(m, (x, -2.777, g - 0.261), (x, -2.777, g + 4.742), 0.047, IRON, 6)
    for hand in (-1, 1):
        rod(
            m,
            (x, -2.777, g + 4.639),
            (x + hand * 0.314, -2.777, g + 5.147),
            0.019,
            IRON,
            5,
        )
    rod(m, (x, -2.777, g + 5.137), (x, -2.777, g + 5.237), 0.373, GREY, 12)


def houses(m, p, q, g, riverside):
    # On the parking court the mapped Riverside House boundary includes a
    # narrow strip of podium. Retain the full plan at grade with upper setback.
    setback = 2.397 if riverside else 0.0
    u = sh.box(-20, -1, 20, setback)
    if riverside:
        roof(m, p.intersection(u), g - 1.023, 5.851, BUFF, GREY, "brick")
        p = p.difference(u)
    roof(m, p, g - 1.031, 18.195, BUFF, GREY, "brick")
    if riverside:
        w = frame(m, (-13.791, setback), (13.704, setback))
    else:
        w = frame(m, q[0], q[1])
    courses(m, w, g)
    if riverside:
        frame(m, (-13.791, -setback), (13.704, -setback))
        for t in (-10.379, -5.768, -1.157, 3.454, 8.065, 11.729):
            light(m, t, g + 0.128, 2.736, 2.357, 2, 0.177)
        m.angles.pop()
    x = -w * 0.351 if riverside else w * 0.351
    trim(m, x, 0.046, 14.932, w * 0.293, 3.281, CHARCOAL, 0.147)
    iron_stack(m, x, g, 3, 5.652)
    tall_lights(m, x, g + 9.03, 1, 1.189, 1, 0.207)
    side = 1 if riverside else -1
    iron_stack(m, side * -2.256, g, 3, 2.862)
    iron_stack(m, side * 7.342, g, 4, 3.146)
    for t in [0.739, 3.394, 11.149]:
        tall_lights(m, t * side, g, 4, 1.196)
    trim(m, -side * 5.433, 0.139, g - 0.262, 0.089, 14.729, DARK, 0.167)
    door(m, side * 7.345, g, DARK)
    m.angles.pop()
    if riverside:
        frame(m, q[0], q[2])
        for x in (-10.456, -7.63, 1.101, 6.467, 9.947):
            tall_lights(m, x, g, 4)
        iron_stack(m, -3.7, g, 4)
        m.angles.pop()
        w = frame(
            m, q[2], q[3] + (q[2] - q[3]) * (setback / np.linalg.norm(q[2] - q[3]))
        )
        gate = 3.57
    else:
        frame(m, q[2], q[3])
        for x in (-10.484, -6.986, -3.154, 0.187, 8.618, 11.837):
            tall_lights(m, x, g, 4)
        iron_stack(m, 4.297, g, 4, 3.445)
        m.angles.pop()
        w = frame(m, q[1], q[2])
        gate = -4.783
    courses(m, w, g)
    trim(m, 0, 0.049, 15.027, w, 3.183, CHARCOAL, 0.151)
    for x in (-5.741, -2.355, 2.076, 5.428):
        tall_lights(m, x, g, 4, 1.209, 1, 0.219)
    for x in (-4.181, 0, 4.289):
        light(m, x, g + 0.646, 1.886, 1.709, 2)
    podium_gate(m, gate, g)
    entry_lamp(m, gate, g)
    m.angles.pop()
    if not riverside:
        back(m, q, [3], g, 3.018, 5)


def riverhouse(m, p, q, g):
    houses(m, p, q, g, True)


def elmhouse(m, p, q, g):
    houses(m, p, q, g, False)


def terracotta(m, w, z, h, tone):
    # Wider modular courses at soffit and end panels to break up the broad
    # runs. A staggered change of tone without reproducing a photo texture.
    palette = [
        tone,
        tuple(min(255, int(t * 1.142)) for t in tone),
        tuple(int(t * 0.861) for t in tone),
    ]
    for i, y in enumerate(np.arange(z, z + h - 0.29, 0.461)):
        offset = 1.313 * (i % 3)
        for j, x in enumerate(np.arange(-w * 0.5 - 4.061 + offset, w * 0.5, 4.061)):
            a, b = max(-w * 0.5, x), min(w * 0.5, x + 4.048)
            if b - a > 0.044:
                m.poly(
                    [
                        (a, -0.029, y),
                        (b, -0.029, y),
                        (b, -0.029, y + 0.448),
                        (a, -0.029, y + 0.448),
                    ],
                    palette[(i * 3 + j + (i // 2) + j * i) % 3],
                    "paint",
                )


def quay(m, p, q, g, elm):
    high = 27.144 if elm else 24.136
    low = high - 3.002
    x0 = -10.791 if elm else -5.459
    step = 2.842 if elm else 2.259
    limit = q[:, 0].max() - 0.11
    apron = sh.box(-20, -1, 20, step)
    raised = sh.box(9.65, 5.889, 17.23, 16.509)
    lowblock = sh.box(-21, -1, x0, 22)
    roof(m, p.intersection(apron), g - 1.067, 5.87, BUFF, GREY, "brick")
    for x in (-12.481, -6.813, -1.145, 4.523, 10.191):
        shutter(m, x, g, 4.715, 2.61, IRON, DARK, 0.147, 0.68)
    trim(m, 0, 0.18, 5.678, 2 * limit, 0.163, CHARCOAL, 0.202)
    p = p.difference(apron)
    c = CLAY if elm else (180, 112, 75)
    roof(m, p.intersection(raised), g - 1.047, high + 3.014, c if elm else WHITE, GREY)
    roof(m, p.intersection(lowblock), g - 1.047, low, c, GREY)
    roof(m, p.difference(raised).difference(lowblock), g - 1.047, high, c, GREY)
    # Distinct eastern cladding treatments flanking the public open space.
    frame(m, (-limit, step), (limit, step))
    if elm:
        terracotta(m, 2 * limit, g + 0.42, low - g - 0.49, c)
        trim(m, -5.63, 0.067, g - 0.414, 1.789, high - g + 0.393, DARK, 0.098)
        tall_lights(m, -5.635, g, 7, 0.566, 1, 0.216)
        for x in (-14.538, -11.897, -8.829):
            tall_lights(m, x, g, 6, 1.264)
        for x in (-2.968, 0.39, 8.428, 14.568):
            tall_lights(m, x, g, 7, 1.3)
        iron_stack(m, 4.007, g, 7, 3.201)
        iron_stack(m, 11.521, g, 6, 2.842)
    else:
        trim(m, -0.387, 0.068, g - 0.33, 7.032, high - g + 0.363, CREAM, 0.184)
        for x in (-14.197, -10.709, -6.728):
            tall_lights(m, x, g, 5, 1.304)
        for x in (-2.93, 2.028, 5.067, 8.121):
            tall_lights(m, x, g, 6, 1.226, 1, 0.218)
        iron_stack(m, -0.416, g, 6)
        iron_stack(m, 12.063, g, 6, 5.943, True)
        iron_stack(m, -8.766, g, 5, 2.034)
        strip(m, -0.521, -0.686, g + 2.868, 4.616, 1.574, 0.218, IRON)
    for x in [-12.091, 5.909]:
        door(m, x, g, DARK)
    m.angles.pop()
    # The opposite side is measured in the reverse direction.
    w = frame(m, q[0], q[1] if elm else q[2])
    if not elm:
        trim(m, -0.096, 0.063, g - 0.113, 6.918, high - g + 0.147, CREAM, 0.124)
        iron_stack(m, -0.181, g, 6, 2.741)
        for x in [-6.887, -2.791, 2.495, 4.727]:
            tall_lights(m, x, g, 6, 1.233, 1, 0.227)
        iron_stack(m, -11.731, g, 6, 6.091, True)
        light(m, -11.746, g + 0.274, 5.122, 2.352, 4)
        light(m, 8.263, g + 0.341, 3.748, 2.381, 3)
        door(m, 1.068, g, IRON)
        iron_stack(m, 8.624, g, 5, 2.938)
        for x in (11.113, 13.979):
            tall_lights(m, x, g, 5)
    else:
        terracotta(m, w, g + 0.447, low - g - 0.533, c)
        for x in (-14.226, -10.748, -7.652, -0.922, 2.712, 9.785):
            tall_lights(m, x, g, 7)
        iron_stack(m, -4.072, g, 7)
        iron_stack(m, 6.123, g, 6, 2.716)
        iron_stack(m, 13.564, g, 6, 3.063)
    m.angles.pop()
    # River front with glass rails below a set-back top flat.
    frame(m, (limit + 0.151, step), (limit + 0.039, 18.246))
    for x in (-6.224, 4.048, 6.168):
        tall_lights(m, x, g, 7 if elm else 6)
    iron_stack(m, -1.158, g, 7 if elm else 6, 6.991, True)
    m.angles.pop()
    frame(m, (limit + 0.111, 5.889), (limit + 0.111, 16.509))
    for x in (-2.876, 0.004, 3.142):
        light(m, x, high + 0.343, 1.986, 2.059, 2)
    m.angles.pop()
    if elm:
        w = frame(m, q[1], q[2] + (q[1] - q[2]) * (step / np.linalg.norm(q[1] - q[2])))
        terracotta(m, w, g + 0.494, low - g - 0.607, c)
        for x in (-5.512, -1.373, 2.836):
            tall_lights(m, x, g, 6)
        m.angles.pop()
        for x in (-10.948, -6.823, 0.243, 7.961):
            shrub(m, x, 0.928, g - 0.114, 0.872, 1.282)


def riverquay(m, p, q, g):
    quay(m, p, q, g, False)


def elmquay(m, p, q, g):
    quay(m, p, q, g, True)


BUILDERS = {
    "mill": mill,
    "yellow": yellow,
    "north": north,
    "south": south,
    "shops": shops,
    "lane": lane,
    "riverhouse": riverhouse,
    "elmhouse": elmhouse,
    "riverquay": riverquay,
    "elmquay": elmquay,
}


def blockers():
    out = []
    for k, item in STUDY.items():
        d = item["design"]
        _, mid, ax = locality(d)

        def post(x, y, r=0.137, mid=mid, ax=ax):
            out.append((*(mid + ax @ np.array([x, y])), r))

        match d["style"]:
            case "north" | "south":
                length = 47.698 if d["style"] == "north" else 43.469
                doors = (1, 4) if d["style"] == "north" else (0, 2, 5)
                for i in range(6):
                    x = length / 6 * (i - 2.5)
                    if i in doors:
                        x += 0.427 * (1 if i >= 3 else -1)
                    for j in np.arange(-2.172, 2.183, 0.261):
                        post(x + j, -1.946, 0.173)
                    for u in (-1.023, 0.013, 0.941):
                        post(x + u, -0.73, 0.463)
                if d["style"] == "south":
                    for x in (-12.421, 1.997, 16.811):
                        post(x, -2.996, 0.187)
            case "shops":
                post(-13.829, -0.627)
                for x in (-12.231, -6.629):
                    post(x, -1.177, 0.396)
            case "elmquay":
                for x in (-10.948, -6.823, 0.243, 7.961):
                    post(x, -0.928, 0.752)
            case "riverhouse" | "elmhouse":
                ring = outlines()[k]
                i, x = (2, 2.372) if d["style"] == "riverhouse" else (1, -4.783)
                a, b = ring[i : i + 2]
                u = (b - a) / np.linalg.norm(b - a)
                for v in np.arange(-2.691, 2.706, 0.237):
                    out.append(
                        (
                            *(
                                (a + b) / 2
                                + (v + x) * u
                                - 2.91 * np.array([-u[1], u[0]])
                            ),
                            0.166,
                        )
                    )
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
