"""West Quay retail and energy plots. Coordinates in the local frontage frame, levels in m ODN."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swift import DARK, INK, WHITE, locality
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/westplots.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


SILVER = (177, 181, 185)
PALE = (214, 215, 209)
BLUE = (24, 99, 143)
GREY = (117, 126, 135)
SEA = (43, 64, 75)
COPPER = (152, 89, 57)
RED = (148, 51, 41)
ZINC = (100, 109, 112)
NAVY = (40, 61, 101)
CLAY = (124, 65, 48)
GOLD = (241, 189, 33)
PAVING = (149, 149, 139)


def roof(m, p, z, top, c=PALE, profile=GREY, role="paint"):
    # The two crossing sawtooth roofs and the plant screens are split
    # along observed ridges. All horizontal extents clipped to source lots.
    if not callable(top):
        fixed = top

        def top(x, y):
            return fixed

    for part in sh.get_parts(p):
        if part.area < 0.0005:
            continue
        for a, b in pairwise(sh.orient_polygons(part).exterior.coords):
            m.poly([(*a, z), (*b, z), (*b, top(*b)), (*a, top(*a))], c, role)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            m.poly(
                [
                    (*a, top(*a))
                    for a in list(sh.orient_polygons(tri).exterior.coords)[:3]
                ],
                profile,
                "paint",
            )


def strip(m, x, y, z, rx, ry, rz, c):
    m.box(x, y, z, rx, ry, rz, c, "paint")


def frontage(m, a, b, z, h, interval=1.34, colour=GREY):
    w = frame(m, a, b)
    for x in np.linspace(-w * 0.492, w * 0.492, round(w / interval) + 1):
        trim(m, x, 0.062, z, 0.047, h, colour, 0.113)
    m.angles.pop()


def canopy(m, x, y, z, w, d):
    # Freestanding glazing over a row of steel-framed bays.
    m.box(x, y, z, w, d, 0.056, (137, 163, 168), "glass")
    for side in (-1, 1):
        strip(m, x, y + d * 0.5 * side, z - 0.07, w + 0.156, 0.089, 0.132, SILVER)
    for u in np.linspace(x - w / 2, x + w / 2, max(2, round(w / 1.326) + 1)):
        strip(m, u, y, z - 0.064, 0.073, d + 0.072, 0.132, PALE)
        rod(m, (u, y - d * 0.5, z + 0.044), (u, y + d * 0.5, z + 0.837), 0.027, SILVER)


def ring(m, x, y, profile, c, n=24):
    for (r, z), (t, h) in pairwise(profile):
        for i in range(n):

            def pt(a, b, k):
                return (
                    x + a * math.cos(k * math.tau / n),
                    y + a * math.sin(k * math.tau / n),
                    b,
                )

            m.poly(
                [pt(r, z, i), pt(r, z, i + 1), pt(t, h, i + 1), pt(t, h, i)], c, "paint"
            )


def coin(m, x, d, z, r):
    rod(m, (x, -d, z), (x, -d - 0.199, z), r, INK, 28)
    for a, b in pairwise(np.linspace(0, math.tau, 25)):
        rod(
            m,
            (x + r * 0.86 * math.cos(a), -d - 0.208, z + r * 0.86 * math.sin(a)),
            (x + r * 0.86 * math.cos(b), -d - 0.208, z + r * 0.86 * math.sin(b)),
            0.035,
            SILVER,
            4,
        )
    sign(m, "G", x, d + 0.245, z, r * 1.172, r * 1.144, WHITE)


def casino(m, p, q, g):
    # The small northern projection carries the dome. The much taller
    # Leisure World block visible in the older photograph is a different lot.
    port = sh.box(11.9, 30.33, 24, 45)
    # Recess shelter into the return to clear the mapped parking apron.
    rack = sh.box(3.142, 35.973, 9.522, 39.13)
    roof(
        m,
        p.intersection(rack),
        g + 2.952,
        lambda x, y: 12.374 - 0.098 * abs(x + 0.625),
        SILVER,
    )
    for i, j in [(-20, -0.625), (-0.625, 18)]:
        roof(
            m,
            p.difference(port).difference(rack).intersection(sh.box(i, -1, j, 40)),
            g - 1.285,
            lambda x, y: 12.374 - 0.098 * abs(x + 0.625),
            SILVER,
        )
    # Splay the lower portal, retain the entire projecting roof.
    front = p.intersection(port)
    roof(
        m,
        front.difference(
            sh.Polygon(
                [(15.23, 41.647), (19.529, 37.35), (21, 37.35), (21, 43), (15.23, 43)]
            )
        ),
        g - 1.192,
        10.296,
        SILVER,
    )
    roof(m, front, 10.296, 10.568, INK)
    for a, b in [(q[2], q[3]), (q[3], q[4]), (q[8], q[0])]:
        w = frame(m, a, b)
        ret = a[1] > 36
        trim(
            m,
            0,
            0.125,
            g + (2.94 if ret else -0.249),
            w - 0.089,
            4.149 if ret else 7.328,
            SILVER,
            0.255,
        )
        for x in np.linspace(-w * 0.494, w * 0.494, round(w / 3.562) + 1):
            if ret and -11.474 < x < -5.15:
                continue
            trim(m, x, 0.161, g - 0.381, 0.077, 7.286, (69, 93, 111), 0.093)
        for z in (6.754, 9.245):
            trim(m, 0, 0.153, z, w - 0.078, 0.067, GREY, 0.072)
        if b[1] > 23:
            trim(m, 0, 0.326, 9.016, w - 0.28, 1.888, (52, 52, 55), 0.443)
            sign(m, "GROSVENOR  CASINO", 0, 0.379, 9.959, w - 0.97, 1.166, WHITE)
            for u in [-0.287, 0.251]:
                if ret and u < 0:
                    continue
                trim(m, w * u, 0.216, g + 0.727, 4.253, 2.628, INK, 0.115)
                trim(m, w * u, 0.269, g + 0.961, 3.978, 0.243, (114, 49, 61), 0.109)
                for v in [-1, 0, 1]:
                    trim(
                        m,
                        w * u + v * 0.969,
                        0.276,
                        g + 1.971,
                        0.674,
                        0.214,
                        PALE,
                        0.099,
                    )
        else:
            for x in (-9.13, 9.13):
                trim(m, x, 0.184, g - 0.28, 1.29, 2.588, GREY, 0.072)
                trim(m, x + 0.5, 0.242, g + 0.989, 0.084, 0.153, PALE, 0.093)
        m.angles.pop()
    # Metal-clad canopy and shallow black drum over the glazed entrance.
    ring(
        m,
        15.304,
        38.033,
        [
            (1.734, 10.481),
            (1.734, 12.42),
            (1.792, 12.54),
            (1.622, 13.128),
            (1.23, 13.626),
            (0.726, 13.912),
            (0.067, 14.031),
        ],
        (47, 50, 55),
    )
    rod(m, (15.304, 38.033, 13.951), (15.304, 38.033, 14.088), 0.106, INK)
    for t in np.arange(0, math.tau, math.tau / 18):
        x = 15.304 + 1.732 * math.cos(t)
        y = 38.033 + 1.732 * math.sin(t)
        rod(m, (x, y, 10.562), (x, y, 12.418), 0.043, INK)
    frame(m, (19.529, 37.35), (15.23, 41.647))
    trim(m, 0, 0.101, g - 0.428, 6.033, 7.011, SILVER, 0.222)
    win(m, 0, g + 0.039, 3.636, 2.813, 4, 1, PALE, 0.267, SEA)
    trim(m, 0, 0.327, g + 2.228, 3.696, 0.073, PALE, 0.136)
    win(m, 0, g + 2.914, 3.636, 2.643, 3, 1, PALE, 0.223, (106, 125, 136))
    coin(m, 0, 0.246, g + 4.256, 0.956)
    trim(m, -2.356, 0.205, g + 1.112, 0.591, 0.877, INK, 0.143)
    trim(m, -2.356, 0.223, g + 1.232, 0.523, 0.487, (100, 70, 62), 0.084)
    trim(m, 0, 2.178, 9.563, 6.35, 0.622, INK, 2.446)
    trim(m, 0, 2.199, 9.762, 6.379, 0.432, SILVER, 0.145)
    for x in (-2.274, -0.946, 0.946, 2.274):
        rod(m, (x, -2.69, g - 0.835), (x, -2.69, g + 0.761), 0.07, SILVER)
    m.angles.pop()
    frame(m, q[5], q[6])
    coin(m, -0.71, 0.093, 7.126, 1.266)
    trim(m, -0.42, 0.146, g - 0.069, 4.166, 1.206, INK, 0.216)
    trim(m, -0.439, 0.184, g + 0.704, 1.774, 0.228, GOLD, 0.065)
    m.angles.pop()
    frame(m, q[8], q[0])
    frame(m, (-1.585, 2.338), (1.585, 2.338))
    strip(m, -8.248, -1.354, g - 0.79, 5.385, 1.879, 0.48, PAVING)
    canopy(m, -8.248, -1.354, g + 2.341, 5.385, 1.88)
    for x in np.linspace(-10.861, -5.635, 6):
        rod(m, (x, -0.467, g - 0.894), (x, -0.467, g + 2.34), 0.046, SILVER)
        rod(m, (x, -1.926, g - 0.933), (x, -1.926, g + 0.917), 0.042, SILVER)
        rod(m, (x, -1.926, g + 0.917), (x, -0.476, g + 0.917), 0.042, SILVER)
    m.angles.pop()
    m.angles.pop()


def furniture_sign(m, x, z, d, w, h):
    trim(m, x, d, z, w, h, (20, 101, 148), 0.306)
    sign(m, "Furniture", x, d + 0.041, z + 0.727 * h, w * 0.871, h * 0.323, WHITE)
    sign(m, "Village", x, d + 0.049, z + 0.304 * h, w * 0.835, h * 0.372, WHITE)


def furniture(m, p, q, g):
    # The entry faces the northern bevel. A second sign hangs above the
    # east door. Low pitched return and a broad crest rather than one gable.
    for i, j in [(-30, -14.3), (-14.3, -5.07), (-5.07, 10)]:
        for y, t in [(-1.0, 22.87), (22.87, 80.0)]:

            def slope(x, y, t=t):
                return 14.116 - 0.293 * max(
                    0.0,
                    x + 5.07,
                    (-x - 14.3) * (0.218 if y < 22.89 and t < 30 else 1.0),
                )

            roof(
                m,
                p.intersection(sh.box(i, y, j, t)),
                g - 1.27,
                slope,
                PALE,
                (176, 178, 174),
            )
    for i, j in [(2, 3), (3, 4), (5, 7), (7, 8)]:
        w = frame(m, q[i], q[j])
        entry = i in (2, 5)
        center = 0 if i == 5 else w * 0.216
        tall = i == 5
        h = 8.81 if i == 5 else 6.946
        for y in range(5):
            trim(m, 0, 0.139, g + 3.876 + 0.69 * y, w - 0.061, 0.029, SILVER, 0.244)
        for x in np.linspace(-w * 0.486, w * 0.486, round(w / 3.681) + 1):
            trim(m, x, 0.157, g - 0.57, 0.088, h, SILVER, 0.279)
        trim(m, 0, 0.176, g - 0.661, w - 0.022, 1.037, (62, 67, 77), 0.318, "brick")
        # Separate displays and shallow projecting canopy, glazing divided at the lintel.
        if entry:
            spans = [(-w / 2 + 0.412, center - 3.742), (center + 3.742, w / 2 - 0.416)]
            win(m, center, g + 0.056, 4.529, 3.252, 5, 1, GREY, 0.32, SEA)
            trim(m, center, 0.343, g + 2.462, 4.589, 0.174, SILVER, 0.111)
            for k in (-1, 1):
                trim(m, center + k * 0.46, 0.398, g + 0.67, 0.051, 1.416, PALE, 0.121)
                trim(m, center + k * 2.862, 0.384, g + 1.22, 0.635, 0.573, GREY, 0.324)
                u = center + 3.106 * k
                rod(m, (u, -2.212, g - 0.738), (u, -2.212, g + 13.589), 0.089, PALE)
                rod(
                    m,
                    (u, -2.212, g + 8.183),
                    (center + 4.069 * k, -3.553, g + 4.677),
                    0.035,
                    PALE,
                )
                rod(
                    m,
                    (u, -2.212, g + 10.325),
                    (center, -2.212, g + 13.331),
                    0.022,
                    SILVER,
                )
            canopy(m, center, -1.776, g + 4.438, 8.222, 3.561)
            for level in (6.46, 9.971, 12.532):
                strip(m, center, -2.222, g + level, 6.363, 0.134, 0.111, PALE)
            furniture_sign(m, center, g + 6.749, 2.453, 6.794 if tall else 6.178, 3.188)
        else:
            spans = [(-w / 2 + 0.376, w / 2 - 0.376)]
            furniture_sign(m, 0, g + 4.26, 0.516, 6.579, 2.382)
        for a, b in spans:
            if b <= a + 1:
                continue
            x = 0.5 * (a + b)
            win(
                m,
                x,
                g + 0.456,
                b - a,
                2.254,
                round((b - a) / 1.364),
                1,
                GREY,
                0.287,
                SEA,
            )
            trim(m, x, 0.327, g + 2.114, b - a, 0.055, SILVER, 0.095)
            canopy(m, x, -1.121, g + 3.331, b - a, 2.377)
            if tall:
                trim(m, x, 0.352, g + 1.908, 2.379, 0.344, RED, 0.078)
                sign(m, "SALE", x, 0.377, g + 2.078, 1.849, 0.222, WHITE)
        if tall:
            for x in np.arange(-10.22, 10.3, 1.703):
                if abs(x) < 2.6:
                    continue
                trim(m, x, 3.067, g - 0.785, 0.165, 1.495, NAVY, 0.17)
                trim(m, x, 3.083, g + 0.564, 0.172, 0.048, RED, 0.183)
        m.angles.pop()
    for u in (0, 1):
        w = frame(m, q[u], q[u + 1])
        for x in np.arange(-w * 0.452, w * 0.457, 0.696):
            trim(m, x, 0.083, g - 0.286, 0.036, 7.334, SILVER, 0.176)
        trim(m, 0, 0.099, g - 0.46, 4.318, 4.356, ZINC, 0.171)
        for j in range(18):
            trim(m, 0, 0.137, g + 0.206 * j, 4.201, 0.046, SILVER, 0.086)
        m.angles.pop()
    for x in (-23.9, -21.7, -19.5, -17.3):
        for y in (36, 48, 60):
            z = 14.117 + 0.293 * (x + 14.3)
            m.poly(
                [
                    (x, y, z),
                    (x + 1, y, z + 0.293),
                    (x + 1, y + 7, z + 0.293),
                    (x, y + 7, z),
                ],
                (112, 133, 144),
                "glass",
            )


def arches(m, x, d, z):
    for dx in (-0.254, 0.254):
        chain = [
            (x + dx + 0.266 * math.cos(t), -d, z + 0.869 * math.sin(t))
            for t in np.linspace(0, math.pi, 15)
        ]
        for a, b in pairwise(chain):
            rod(m, a, b, 0.069, GOLD)


def restaurant(m, p, q, g):
    # Preserve the eaves line over the seating recess. The service lane
    # reaches the lot boundary so the seating stays under that overhang.
    patio = sh.box(-12.461, -1.0, 6.143, 2.892)
    roof(m, p.difference(patio), g - 1.238, 6.362, (135, 91, 69), (74, 80, 78), "brick")
    roof(m, p.intersection(patio), 6.061, 6.362, (62, 72, 68), (74, 80, 78))
    m.poly(
        [
            (6.143, 0, 6.061),
            (-11.963, 0, 6.061),
            (-11.963, 2.892, 6.061),
            (6.143, 2.892, 6.061),
        ],
        (98, 98, 95),
        "plain",
    )
    for x in (-7.446, -2.787, 5.967):
        strip(m, x, 7.438, 6.341, 2.017, 2.483, 0.772, ZINC)
        for k in range(4):
            strip(m, x, 6.216, 6.474 + 0.136 * k, 1.951, 0.086, 0.061, INK)
    for i, j in [(1, 2), (2, 3), (3, 0), (0, 1)]:
        w = frame(m, q[i], q[j])
        main = i == 1
        if main:
            frame(m, (-1, 2.892), (1, 2.892))
        trim(m, 0, 0.087, g - 0.657, w - 0.082, 1.213, (116, 66, 51), 0.189, "brick")
        if i != 2:
            left = -w / 2 + 0.393 if i != 3 else -2.31
            right = 5.674 if main else (w / 2 - 3.288 if i == 0 else w / 2 - 0.426)
            win(
                m,
                (left + right) / 2,
                g + 0.568,
                right - left,
                2.143,
                round((right - left) / 1.429),
                1,
                INK,
                0.19,
                (57, 72, 77),
            )
            trim(
                m, (left + right) / 2, 0.26, g + 2.419, right - left, 0.083, DARK, 0.145
            )
            for x in np.arange(left + 0.858, right, 2.778):
                trim(m, x, 0.297, g + 0.54, 0.087, 2.278, INK, 0.156)
            if main:
                win(m, 4.328, g + 0.048, 2.294, 2.699, 2, 1, INK, 0.314, SEA)
                trim(m, 4.328, 0.327, g + 2.22, 2.321, 0.084, DARK, 0.112)
        else:
            trim(m, 1.621, 0.138, g - 0.239, 2.075, 2.58, ZINC, 0.17)
            for v in range(9):
                trim(m, -1.995, 0.181, g + 1.189 + v * 0.091, 1.226, 0.052, DARK, 0.136)
        if main:
            m.angles.pop()
        trim(m, 0, 0.733, g + 2.835, w + 0.609, 0.357, (68, 74, 69), 0.927)
        trim(m, 0, 0.752, g + 2.885, w + 0.624, 0.127, COPPER, 0.172)
        trim(m, 0, 0.084, g + 3.112, w + 0.09, 0.836, (43, 66, 61), 0.413)
        if i == 2 or i == 3:
            trim(m, 0, 0.099, g + 3.777, w + 0.091, 0.658, (50, 74, 70), 0.598)
        if i in (1, 3):
            trim(m, -0.927, 0.188, g + 3.133, 9.67, 0.842, (105, 70, 59), 0.171)
            for j in range(7):
                trim(m, -0.927, 0.217, g + 3.207 + j * 0.111, 9.671, 0.055, DARK, 0.125)
            sign(m, "McDonald's", -0.971, 0.28, g + 3.639, 8.531, 0.755, WHITE)
            arches(m, 4.793, 0.265, g + 3.176)
        m.angles.pop()
    frame(m, (-1, 2.892), (1, 2.892))
    # The photo shows the mesh windbreak terminating at the entry path.
    for a, b in [(-10.2, -4.35), (-3.652, 2.198)]:
        for k in range(4):
            strip(
                m,
                a + (b - a) * k / 3,
                -2.41,
                g - 0.519,
                0.133,
                0.128,
                1.743,
                (168, 113, 67),
            )
        for z in (g + 0.156, g + 1.029):
            strip(m, (a + b) / 2, -2.422, z, b - a, 0.055, 0.061, SILVER)
        for x in np.arange(a + 0.1, b, 0.208):
            strip(m, x, -2.418, g + 0.178, 0.014, 0.016, 0.876, SILVER)
        for z in np.arange(g + 0.269, g + 0.983, 0.159):
            strip(m, (a + b) / 2, -2.414, z, b - a, 0.016, 0.016, SILVER)
        strip(m, (a + b) / 2, -2.413, g + 1.14, b - a, 0.111, 0.125, (182, 128, 75))
    for x in (-9.121, -5.383, -2.39, 0.892):
        strip(m, x, -1.437, g - 0.116, 0.105, 0.112, 0.829, DARK)
        strip(m, x, -1.448, g + 0.689, 1.155, 0.729, 0.088, (150, 106, 71))
    m.angles.pop()


def heat(m, p, q, g):
    # The red south lean-to stops below the glazed upper clerestory.
    # Keep the narrow open yard between the old shed and the higher blue block.
    roof(
        m,
        p.intersection(sh.box(-20, -1, 19, 5.13)),
        g - 1.147,
        lambda x, y: 7.83 + 0.146 * y,
        RED,
        (129, 126, 119),
    )
    roof(
        m, p.intersection(sh.box(-20, 5.13, 0.379, 10.725)), g - 1.133, 4.19, RED, GREY
    )
    roof(
        m,
        p.intersection(sh.box(-20, 10.725, 0.379, 20)),
        g - 1.147,
        15.444,
        BLUE,
        (66, 78, 89),
    )
    roof(
        m,
        p.intersection(sh.box(0.379, 5.13, 19, 10.654)),
        g - 1.149,
        lambda x, y: 11.441 + 0.527 * (y - 5.13),
        RED,
        RED,
    )
    roof(
        m,
        p.intersection(sh.box(0.379, 10.654, 19, 20)),
        g - 1.151,
        lambda x, y: 11.487 - 0.074 * (y - 10.654),
        RED,
        (145, 136, 128),
    )
    for v in range(3):
        for u in range(3):
            strip(
                m,
                3 + u * 5.214,
                12.181 + v * 1.935,
                11.453 - v * 0.142,
                4.726,
                1.81,
                0.107,
                (50, 72, 91),
            )
    for x in np.arange(0.9, 18.3, 0.277):
        trim(m, x, -10.588, 11.531, 0.023, 2.743, (181, 71, 63), 0.139)
    for x in np.linspace(-18.14, 18.04, 105):
        trim(m, x, 0.097, g - 0.288, 0.03, 4.938, (171, 65, 57), 0.161)
    trim(m, 7.12, 0.194, g + 0.17, 6.231, 2.963, ZINC, 0.203)
    win(m, 7.12, g + 0.298, 5.918, 2.521, 5, 1, INK, 0.268, SEA)
    trim(m, 7.12, 1.215, g + 2.947, 7.222, 0.277, RED, 1.245)
    trim(m, 9.95, 0.174, g + 3.655, 14.602, 0.852, PALE, 0.187)
    sign(
        m,
        "Southampton District Energy Scheme",
        9.95,
        0.226,
        g + 4.086,
        14.012,
        0.58,
        (108, 53, 39),
    )
    trim(m, -1.437, 0.212, g + 1.221, 1.347, 1.981, WHITE, 0.315)
    for i in range(6):
        trim(m, -1.437, 0.247, g + 1.438 + i * 0.251, 1.015, 0.099, RED, 0.113)
    frame(m, q[5], q[0])
    for x in np.arange(-8.91, 8.99, 0.318):
        trim(m, x, 0.09, g - 0.335, 0.034, 4.96, (171, 68, 55), 0.196)
    for j in range(8):
        trim(m, -0.942, 0.142, 10.028 + j * 0.192, 3.004, 0.114, DARK, 0.193)
    trim(m, -2.61, 0.242, 6.246, 6.821, 2.847, PALE, 0.304)
    sign(m, "SOUTHAMPTON", -2.61, 0.303, 8.383, 6.114, 0.599, RED)
    sign(m, "GEOTHERMAL", -2.61, 0.303, 7.596, 6.072, 0.626, RED)
    sign(m, "HEATING COMPANY", -2.61, 0.303, 6.801, 6.401, 0.596, RED)
    m.angles.pop()
    frame(m, q[0], q[1])
    for x in np.arange(-10.05, 10.09, 0.396):
        trim(m, x, 0.103, g - 0.461, 0.046, 7.888, (165, 64, 52), 0.419)
    for x in [-3.03, 1.04, 5.11]:
        win(m, x, 8.471, 3.699, 1.501, 3, 1, (71, 84, 86), 0.321, SEA)
    for k in range(7):
        trim(m, 1.04, 0.362, g + 0.774 + 0.231 * k, 2.348, 0.113, (98, 60, 49), 0.126)
    m.angles.pop()
    frame(m, q[1], q[2])
    trim(m, 0, 0.148, 7.391, 12.013, 4.311, BLUE, 0.314)
    for j in range(16):
        trim(m, 0, 0.228, 7.634 + j * 0.223, 11.906, 0.099, SILVER, 0.165)
    for u in np.linspace(-6.0, 6.0, 8):
        trim(m, u, 0.251, 7.444, 0.128, 4.039, BLUE, 0.176)
    m.angles.pop()
    # Four surveyed high points around the clustered flues are outside
    # the roof outline. Position independently of the pitched hall ridge.
    for x, y, h in [
        (3.561, 21.57, 30.353),
        (4.341, 20.851, 30.881),
        (5.152, 21.613, 31.801),
    ]:
        rod(m, (x, y, g - 0.784), (x, y, h), 0.307, RED, 12)
        rod(m, (x, y, h - 0.521), (x, y, h), 0.32, (195, 194, 184), 12)
        rod(
            m,
            (x - 0.227, y + 0.294, g + 0.063),
            (x - 0.227, y + 0.294, h - 0.158),
            0.099,
            SILVER,
        )
        for z in np.arange(5.631, 28.911, 3.387):
            rod(m, (x, y, z), (x, y, z + 0.136), 0.359, INK, 10)
    for z in np.arange(5.631, 28.911, 3.387):
        strip(m, 4.349, 21.503, z, 2.105, 0.206, 0.145, ZINC)
    for x in (-15.238, -12.413, -9.588, -6.763, -3.938, -1.113):
        strip(m, x, 13.863, 15.371, 0.117, 6.221, 0.308, SILVER)
    # Hedge at south-east end, behind the visitor sign.
    for x in np.arange(12.88, 17.882, 0.666):
        shrub(m, x, 1.444, g - 0.333, 0.717, 0.981 + 0.104 * (x % 3))


def cool(m, p, q, g):
    # Low connecting deck, two groups of heat exchangers and a tall outer
    # louvre screen. ODN levels and spacing follow the May 2024 returns.
    # The historical foreground tank no longer appears in the survey.
    for left, right, level in [
        (-12, -1.1, 9.586),
        (-1.1, 1.27, 7.056),
        (1.27, 8.536, 9.656),
    ]:
        roof(m, p.intersection(sh.box(left, -1, right, 8.167)), g - 1.305, level, BLUE)
    roof(m, p.intersection(sh.box(8.536, -1, 12, 17)), g - 1.305, 9.966, BLUE)
    roof(m, p.intersection(sh.box(5.2, 8.167, 8.536, 17)), g - 1.304, 10.189, BLUE)
    for a, b, height in [(-10.41, 8.663, 13.379), (8.714, 10.374, 10.173)]:
        trim(m, 0.5 * (a + b), 0.103, g - 0.368, b - a, height - g + 0.368, BLUE, 0.229)
        for x in np.arange(a + 0.161, b, 0.279):
            trim(
                m, x, 0.139, g - 0.205, 0.042, height - g + 0.196, (44, 113, 155), 0.177
            )
    trim(m, -1.183, 0.158, 12.87, 18.851, 0.247, (28, 83, 132), 0.356)
    # Two bands of six banks face the open yard. The service door is
    # below the first bank, clear of the neighbouring bundled chimney.
    trim(m, -1.313, 0.259, 6.845, 16.291, 3.627, INK, 0.158)
    for x in np.linspace(-9.421, 6.795, 7):
        trim(m, x, 0.386, 6.841, 0.122, 3.731, BLUE, 0.117)
    for j in range(20):
        trim(m, -1.313, 0.298, 6.926 + j * 0.178, 16.181, 0.082, SILVER, 0.142)
    trim(m, -1.313, 0.401, 8.589, 16.349, 0.132, BLUE, 0.116)
    trim(m, -5.036, 0.212, g - 0.421, 1.486, 2.991, INK, 0.233)
    trim(m, -3.622, 0.244, g + 2.843, 3.477, 0.691, (23, 72, 111), 0.146)
    frame(m, q[5], q[0])
    trim(m, 0, 0.127, g - 0.467, 7.907, 10.718, BLUE, 0.242)
    for x in np.arange(-3.838, 3.893, 0.321):
        trim(m, x, 0.2, g - 0.252, 0.048, 10.41, (42, 105, 147), 0.124)
    m.angles.pop()
    for a, b, y0, y1 in [(-10.21, -1.301, 2.736, 5.394), (3.642, 6.327, 0.32, 6.601)]:
        cx, cy = (a + b) / 2, (y0 + y1) / 2
        strip(m, cx, cy, 7.028, b - a, y1 - y0, 6.17, ZINC)
        for y in (y0, y1):
            strip(m, cx, y, 13.118, b - a, 0.139, 0.189, SILVER)
        for x in np.linspace(a, b, 4):
            strip(m, x, cy, 13.103, 0.103, y1 - y0, 0.183, BLUE)
        for t in np.linspace(0.186, 0.814, 3):
            x = a + (b - a) * t if a < 0 else cx
            y = cy if a < 0 else y0 + (y1 - y0) * t
            r = 1.074 if a < 0 else 0.809
            rod(m, (x, y, 13.11), (x, y, 13.306), r, INK, 16)
    strip(m, -5.534, 1.819, 6.922, 9.329, 1.162, 2.752, GREY)
    strip(m, 2.353, 4.825, 9.656, 2.071, 4.19, 1.077, BLUE)
    for x in [-10.298, -1.328, 3.628, 6.332]:
        strip(m, x, 3.893, 7.026, 0.101, 7.613, 6.158, BLUE)
    for x in [-5.824, 4.963]:
        for y in [0.253, 7.44]:
            strip(m, x, y, 12.965, 9.032 if x < 0 else 2.778, 0.122, 0.189, ZINC)


def toy_sign(m, x, d, z, width, h, babies=False):
    title = "BABIES R US" if babies else "TOYS R US"
    step = width / len(title)
    for j, ch in enumerate(title):
        if ch == " ":
            continue
        col = (
            (85, 64, 130)
            if babies
            else [RED, GOLD, (61, 132, 64), RED, GOLD, BLUE, BLUE, (78, 138, 70), RED][
                j
            ]
        )
        u = x + (j - (len(title) - 1) / 2) * step
        sign(m, ch, u, d, z, step * 1.04, h + (0.32 if ch == "R" else 0), WHITE)
        sign(
            m,
            ch,
            u,
            d + 0.031,
            z,
            step * 0.906,
            h - 0.125 + (0.32 if ch == "R" else 0),
            col,
        )


def toy(m, p, q, g):
    for y in (13.352, 40.419):
        for a, b in [(-18.0, 0.0), (0.0, 13.5335)]:
            if y > 20 and a < 0:
                a = -13.5335
            if y > 20 and b > 0:
                b = 16.0
            roof(
                m,
                p.intersection(sh.box(-44, y + a, 44, y + b)),
                g - 1.244,
                lambda x, t, y=y: 12.063 - abs(t - y) * 0.105,
                SILVER,
                (174, 171, 163),
            )
    # Shallow segmental fronts at the eastern doors in contrast to
    # the measured straight roof runs into the rear yard.
    for i, j, babies in [(8, 9, True), (12, 13, False)]:
        w = frame(m, q[i], q[j])
        span = w * 0.494
        t = 12.23 if babies else 14.045
        for a, b in pairwise(np.linspace(-span, span, 21)):
            u = t - 1.013 * (a / span) ** 2
            v = t - 1.013 * (b / span) ** 2
            m.poly(
                [
                    (a, -0.116, 9.826),
                    (b, -0.116, 9.826),
                    (b, -0.116, v),
                    (a, -0.116, u),
                ],
                SILVER,
                "paint",
            )
            rod(m, (a, -0.232, u), (b, -0.232, v), 0.148, NAVY)
        trim(m, 0, 0.172, g - 0.21, w - 0.115, 4.417, GREY, 0.221)
        trim(m, 0, 0.211, g + 3.886, w - 0.109, 1.553, PALE, 0.334)
        trim(m, 0, 0.234, g + 5.135, w - 0.11, 0.251, NAVY, 0.41)
        for u in np.arange(-span + 0.123, span - 0.14, 1.289):
            trim(m, u, 0.252, g - 0.386, 0.049, 4.278, ZINC, 0.186)
        if not babies:
            trim(m, 0, 0.318, g + 0.227, 6.769, 3.623, (74, 90, 103), 0.182)
            for x in np.linspace(-3.33, 3.33, 7):
                trim(m, x, 0.375, g + 0.174, 0.077, 3.716, PALE, 0.133)
            trim(m, 0, 1.181, g + 3.889, w - 0.183, 0.347, PALE, 1.281)
            for u in np.linspace(-span + 0.213, span - 0.215, 8):
                strip(m, u, -1.082, g - 0.39, 0.105, 0.126, 4.397, PALE)
        toy_sign(m, 0, 0.321, t - 1.944, min(w * 0.808, 13.922), 1.824, babies)
        m.angles.pop()
    for i, j in [(5, 6), (7, 8)]:
        w = frame(m, q[i], q[j])
        trim(m, 0, 0.138, g - 0.456, w - 0.141, 1.725, (91, 72, 69), 0.233, "brick")
        trim(m, 0, 0.157, g + 1.26, w - 0.063, 0.196, NAVY, 0.213)
        trim(m, 0, 0.161, 10.372, w - 0.047, 0.164, NAVY, 0.204)
        for u in np.arange(-w / 2 + 0.338, w / 2, 0.907):
            trim(m, u, 0.082, g + 1.419, 0.039, 5.603, GREY, 0.119)
        if i == 5:
            toy_sign(m, -11.447, 0.239, 8.185, 11.921, 1.684)
            toy_sign(m, 16.896, 0.239, 8.185, 13.57, 1.663, True)
        else:
            toy_sign(m, 0, 0.249, 8.296, 11.719, 1.63, i == 7)
        m.angles.pop()
    for x in (-12.37, 17.734):
        for u in (x - 2.543, x, x + 2.543):
            rod(m, (u, -1.748, g - 0.782), (u, -1.748, g + 0.96), 0.053, GOLD)
        rod(
            m,
            (x - 2.595, -1.748, g + 0.933),
            (x + 2.595, -1.748, g + 0.933),
            0.052,
            GOLD,
        )


def blockers():
    out = []
    for key, item in STUDY.items():
        s = item["design"]
        _, mid, ax = locality(s)
        q = (outlines()[key] - mid) @ ax

        def post(x, y, r=0.13, mid=mid, ax=ax):
            out.append([*(mid + ax @ np.array([x, y])), r])

        def line(a, b, r):
            for x, y in np.linspace(
                a, b, round(np.linalg.norm(np.subtract(a, b)) / (1.45 * r)) + 2
            ):
                post(x, y, r)

        def offset(i, j, x, d, r, q=q):
            u = q[j] - q[i]
            u = u / np.linalg.norm(u)
            point = (q[i] + q[j]) / 2 + u * x + np.array([u[1], -u[0]]) * d
            post(*point, r)

        match s["style"]:
            case "casino":
                for x in (-2.274, -0.946, 0.946, 2.274):
                    post(
                        17.379 + (x + 2.69) * 0.707, 39.499 + (-x + 2.69) * 0.707, 0.113
                    )
                line((3.696, 37.925), (8.921, 37.925), 0.233)
                line((3.696, 36.494), (8.921, 36.494), 0.233)
            case "restaurant":
                for a, b in [(-10.2, -4.35), (-3.652, 2.198)]:
                    line((a, 0.482), (b, 0.482), 0.131)
                for x in (-9.121, -5.383, -2.39, 0.892):
                    post(x, 1.455, 0.212)
            case "furniture":
                for i, j, x in [(2, 3, 7.664), (5, 7, 0)]:
                    for dx in (-3.106, 3.106):
                        offset(i, j, x + dx, 2.212, 0.11)
                for x in np.arange(-10.22, 10.3, 1.703):
                    if abs(x) >= 2.6:
                        offset(5, 7, x, 2.98, 0.127)
            case "heat":
                for x, y in [(3.561, 21.57), (4.341, 20.851), (5.152, 21.613)]:
                    post(x, y, 0.391)
                line((12.88, -1.444), (17.884, -1.444), 0.536)
            case "toy":
                for x in (-12.37, 17.734):
                    line((x - 2.543, -1.748), (x + 2.543, -1.748), 0.132)
                for x in np.linspace(-12.361, 12.354, 8):
                    offset(12, 13, x, 1.082, 0.12)
    return out


BUILDERS = {
    "toy": toy,
    "casino": casino,
    "heat": heat,
    "cool": cool,
    "restaurant": restaurant,
    "furniture": furniture,
}


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
    if "inland_basin" in STUDY[key]:
        verge_basin(m, STUDY[key]["inland_basin"])


def verge_basin(m, spec):
    """Small isolated depression off Harbour Parade. Leave the tidal mesh alone."""
    from city_marine import datum

    ring = sh.Polygon(spec["outline"])
    if not ring.is_valid or abs(ring.area - 80.902) > 0.004:
        raise ValueError("Changed Harbour Parade water edge")
    # The green margin slopes from the terrain to the inset median of 3.38 m.
    low = spec["inset_median_odn"]
    shore = ring.buffer(-0.617, join_style="mitre")
    lip = ring.buffer(0.161, join_style="mitre")

    def height(x, y):
        return low if shore.distance(sh.Point(x, y)) < 0.01 else datum(x, y) + 0.057

    for shape, colour, role in [
        (lip.difference(shore), (85, 96, 58), "plain"),
        (shore, (48, 66, 51), "glass"),
    ]:
        for t in sh.get_parts(sh.constrained_delaunay_triangles(shape)):
            m.poly(
                [
                    (x, y, height(x, y))
                    for x, y in sh.orient_polygons(t).exterior.coords[:-1]
                ],
                colour,
                role,
            )
    # Sparse clumps along the margin keep the centre open. Use an independent
    # seed so that samples for the nearby retail buildings cannot drift.
    rng = np.random.default_rng(1567208637)
    for _ in range(156):
        x, y = shore.exterior.interpolate(rng.random(), normalized=True).coords[0]
        for j in range(7):
            a = rng.uniform(0, 2 * math.pi)
            dx, dy = math.cos(a), math.sin(a)
            u, v = x + 0.075 * dx, y + 0.075 * dy
            h = rng.uniform(0.155, 0.416)
            leaf = [
                (u - 0.037 * dy, v + 0.037 * dx, low - 0.046),
                (u + 0.037 * dy, v - 0.037 * dx, low - 0.046),
                (u + 0.32 * h * dx, v + 0.32 * h * dy, low + h),
            ]
            colour = [(91, 105, 56), (74, 90, 45), (111, 119, 67), (130, 125, 79)][
                j % 4
            ]
            m.poly(leaf, colour, "plain")
            m.poly(leaf[::-1], colour, "plain")
