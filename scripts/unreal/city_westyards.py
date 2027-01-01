"""Industrial and street frontages west of Harbour Parade. See westyards.json."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import INK, WHITE, locality
from city_westplots import (
    CLAY,
    GOLD,
    GREY,
    NAVY,
    PALE,
    RED,
    SEA,
    SILVER,
    ZINC,
    roof,
    strip,
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/westyards.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


SHALE = (75, 71, 68)
BRONZE = (101, 77, 65)
BROWN = (129, 93, 70)
BRICK = (139, 71, 52)
CREAM = (207, 190, 165)


def shutter(m, x, d, g, w, h, c):
    trim(m, x, d, g - 0.271, w, h + 0.32, INK, 0.188)
    trim(m, x, d + 0.03, g - 0.019, w - 0.18, h - 0.046, c, 0.105)
    for dz in np.arange(0.156, h - 0.09, 0.181):
        trim(m, x, d + 0.077, g + dz, w - 0.18, 0.036, GREY, 0.067)


def spans(m, p, g, profiles, c, cap):
    for a, b, r, t, slope in profiles:
        for lo, hi in ((a, r), (r, b)):
            roof(
                m,
                p.intersection(sh.box(-120, lo, 120, hi)),
                g - 1.32,
                lambda x, y, r=r, t=t, slope=slope: t - slope * abs(y - r),
                c,
                cap,
            )


def showroom(m, p, q, g):
    spans(
        m,
        p,
        g,
        [
            (-1, 10.41, 4.826, 8.854, 0.399),
            (10.41, 21.862, 16.112, 8.835, 0.398),
            (21.862, 34.0, 27.67, 8.797, 0.393),
        ],
        SILVER,
        GREY,
    )
    # Bronze-wrapped lintel. Taller end panel carries the dealership name.
    trim(m, 0, 0.266, g - 0.463, 22.849, 6.203, BRONZE, 0.343)
    win(m, 0, g + 0.134, 22.232, 3.969, 16, 2, (107, 102, 96), 0.353, (120, 143, 145))
    for x in np.linspace(-11.101, 11.101, 9):
        trim(m, x, 0.479, g + 0.012, 0.103, 4.147, (70, 72, 74), 0.192)
    trim(m, 0, 0.419, g + 2.973, 22.335, 0.093, GREY, 0.112)
    trim(m, 0, 0.511, g + 4.04, 22.91, 1.937, (108, 79, 67), 0.353)
    for x in np.arange(-10.33, 10.89, 1.683):
        for side in (-1, 1):
            u = x + side * 0.837
            rod(m, (x, -0.517, g + 4.055), (u, -0.517, g + 4.994), 0.014, BRONZE, 4)
            rod(m, (u, -0.517, g + 4.994), (x, -0.517, g + 5.959), 0.014, BRONZE, 4)
    sign(m, "HYUNDAI", -6.896, 0.553, g + 4.969, 4.689, 0.583, WHITE)
    sign(m, "Richmond", 9.294, 0.554, g + 4.964, 2.676, 0.347, WHITE)
    for i in range(18):

        def oval(a):
            return (-9.966 + 0.724 * np.cos(a), -0.573, g + 4.982 + 0.373 * np.sin(a))

        rod(m, oval(i * np.pi / 9), oval((i + 1) * np.pi / 9), 0.043, PALE, 5)
    sign(m, "H", -9.966, 0.611, g + 4.971, 0.774, 0.499, WHITE)
    x = 2.296
    trim(m, x, 0.803, g - 0.349, 3.276, 3.482, BRONZE, 0.511)
    win(m, x, g + 0.083, 2.353, 2.647, 4, 1, INK, 0.874, (102, 122, 124))
    trim(m, x, 0.919, g + 2.254, 2.386, 0.087, SILVER, 0.224)
    sign(m, "Motability", -7.664, 0.524, g + 2.584, 2.552, 0.285, WHITE)
    for i, j in [(1, 2), (3, 0)]:
        w = frame(m, q[i], q[j])
        u = 9.76 if i == 1 else -9.76
        win(m, u, g + 0.131, 13.261, 3.676, 8, 2, GREY, 0.218, SEA)
        trim(m, u, 0.287, 6.734, 13.633, 2.178, BRONZE, 0.362)
        trim(m, 0, 0.093, g - 0.336, w - 0.174, 0.386, INK, 0.128)
        m.angles.pop()


def riding(m, p, q, g):
    for a, b in [(-10, 0.36), (0.36, 9)]:
        roof(
            m,
            p.intersection(sh.box(a, -1, b, 26)),
            g - 1.224,
            lambda x, y: 11.823 - 0.396 * abs(x - 0.36),
            PALE,
            (125, 128, 132),
        )
    for x in np.arange(-7.936, 7.942, 0.189):
        trim(
            m, x, 0.098, g - 0.441, 0.047, 8.743 - 0.395 * abs(x - 0.36), SILVER, 0.116
        )
    trim(m, 0, 0.172, g - 0.364, 15.996, 0.802, BROWN, 0.227, "brick")
    for side in (-1, 1):
        rod(
            m,
            (0.36, -0.177, 11.803),
            (7.963 * side, -0.177, 11.803 - 0.395 * abs(7.963 * side - 0.36)),
            0.089,
            ZINC,
        )
        trim(m, side * 4.311, 0.207, g - 0.093, 1.092, 2.526, GREY, 0.184)
        trim(m, side * 4.311 + 0.346, 0.247, g + 0.976, 0.131, 0.057, PALE, 0.106)
        trim(m, side * 3.144, 0.225, 9.603, 0.314, 0.179, INK, 0.153)
    win(m, 0.348, g + 0.092, 3.932, 2.326, 4, 2, SILVER, 0.269, SEA)
    trim(m, 0.348, 0.233, g + 2.458, 3.941, 2.509, ZINC, 0.208)
    for dz in range(19):
        trim(m, 0.348, 0.269, g + 2.528 + 0.131 * dz, 3.842, 0.107, SILVER, 0.092)
    trim(m, 0.348, 0.359, g + 4.963, 4.093, 1.614, PALE, 0.261)
    trim(m, 0.348, 0.408, g + 5.157, 3.317, 0.223, RED, 0.116)
    trim(m, 0.348, 0.409, g + 5.541, 2.22, 0.782, GOLD, 0.121)
    sign(m, "J&S", 0.348, 0.455, g + 5.967, 2.206, 0.712, NAVY)
    trim(m, -4.387, 0.218, g + 3.955, 5.973, 1.453, INK, 0.184)
    trim(m, -2.234, 0.266, g + 3.964, 1.476, 1.438, RED, 0.185)
    sign(m, "DAINESE", -5.114, 0.297, g + 4.866, 3.757, 0.364, WHITE)
    sign(m, "Pro Store Southampton", -5.114, 0.295, g + 4.418, 3.451, 0.191, PALE)
    # The two advertising panels have a low horizon with a large side-on
    # motorcycle at the left, and a pair of narrower riders on the right.
    # Original silhouettes only. No campaign artwork or photographs.
    for j, x in enumerate([3.947, 6.585]):
        trim(m, x, 0.244, g + 3.952, 2.452, 1.738, (185, 193, 196), 0.126)
        trim(
            m,
            x,
            0.259,
            g + 3.966,
            2.381,
            0.465,
            (153, 126, 87) if not j else (136, 140, 118),
            0.046,
        )
        sign(
            m,
            "J&S",
            x + (-0.872 if j == 0 else 0.869),
            0.324,
            g + 5.459,
            0.513,
            0.176,
            NAVY,
        )
        for dx, scale in [(0, 0.996)] if not j else [(-0.545, 0.53), (0.531, 0.57)]:
            mid = x + dx

            def line(a, b, r, colour=INK, mid=mid, scale=scale):
                rod(
                    m,
                    (mid + scale * a[0], -0.351, g + 4.063 + a[1]),
                    (mid + scale * b[0], -0.351, g + 4.063 + b[1]),
                    r,
                    colour,
                    6,
                )

            for u in (-0.572, 0.572):
                for r, w, c in [(0.224, 0.056, INK), (0.139, 0.021, SILVER)]:
                    for i in range(12):
                        t = i * np.pi / 6
                        v = t + np.pi / 6
                        line(
                            (u + r * np.cos(t), 0.268 + r * np.sin(t)),
                            (u + r * np.cos(v), 0.268 + r * np.sin(v)),
                            w,
                            c,
                        )
                line((u, 0.265), (0.156, 0.56), 0.059)
            line((-0.632, 0.525), (0.256, 0.621), 0.118)
            line((0.571, 0.273), (0.371, 0.869), 0.048)
            line((0.202, 0.778), (0.507, 0.853), 0.077)
            line((-0.168, 0.608), (0.033, 1.016), 0.114)
            line((0.019, 0.936), (0.384, 0.812), 0.061)
            line((0.028, 1.064), (0.103, 1.181), 0.121)
            line((0.098, 1.113), (0.191, 1.124), 0.031, PALE)
            line((-0.151, 0.61), (0.139, 0.457), 0.071)
            line((0.142, 0.46), (-0.12, 0.282), 0.056)
    # Door labels, entry transom, brick plinth, red triangular motif.
    for side in (-1, 1):
        trim(m, side * 4.311, 0.322, g + 1.577, 0.347, 0.182, PALE)
        trim(m, side * 4.311, 0.304, g + 2.452, 1.216, 0.093, WHITE, 0.235)
        trim(m, side * 5.021, 0.278, g - 0.097, 5.825, 0.418, BROWN, 0.171, "brick")
    trim(m, 0.348, 0.365, g + 1.012, 3.921, 0.093, WHITE, 0.076)
    for x in (-6.96, -2.21):
        for a, b in [
            ((-0.23, 0.165), (0.226, 0.171)),
            ((0.226, 0.171), (0.02, -0.218)),
            ((0.02, -0.218), (-0.23, 0.165)),
        ]:
            rod(
                m,
                (x + a[0], -0.383, g + 4.974 + a[1]),
                (x + b[0], -0.383, g + 4.974 + b[1]),
                0.039,
                INK if x > -4 else RED,
                4,
            )
    sign(
        m,
        "MOTORCYCLE CLOTHING & ACCESSORIES",
        0.348,
        0.47,
        g + 5.264,
        3.108,
        0.126,
        WHITE,
    )


def lodge(m, p, q, g):
    # Western stair tower and the much lower yard-side lean-to remain
    # distinct from the long brick range with a projecting centre gable.
    for a, b in [(-1, 6.937), (6.937, 11.847)]:
        roof(
            m,
            p.intersection(sh.box(-14.34, a, 16, b)),
            g - 1.386,
            lambda x, y: 13.081 - 0.483 * abs(y - 6.937),
            BRICK,
            SHALE,
            "brick",
        )
    roof(
        m,
        p.intersection(sh.box(-30, -1, -14.34, 11.847)),
        g - 1.347,
        7.139,
        CLAY,
        GREY,
        "brick",
    )
    roof(
        m,
        p.intersection(sh.box(-27, 11.847, 16, 20)),
        g - 1.349,
        lambda x, y: 7.413 - 0.053 * (y - 11.847),
        CLAY,
        GREY,
        "brick",
    )
    m.box(-22.095, 10.428, g - 0.416, 2.484, 3.182, 15.456 - g + 0.416, BRICK, "brick")
    m.box(-22.095, 10.428, 15.453, 2.656, 3.284, 0.265, CREAM, "stone")
    for side in (-1, 1):
        m.poly(
            [(0, -0.35, 13.225), (3.323 * side, -0.35, 10.572), (0, -0.35, 10.572)][
                ::side
            ],
            BRICK,
            "brick",
        )
        rod(m, (0, -0.454, 13.308), (3.498 * side, -0.454, 10.532), 0.126, CREAM)
        m.poly(
            [(0, -0.405, 13.288), (3.48 * side, -0.405, 10.539), (0, 6.87, 13.081)][
                ::side
            ],
            SHALE,
            "tile",
        )
    trim(m, 0, 0.389, g - 0.654, 6.502, 10.615 - g + 0.66, BRICK, 0.452, "brick")
    for y, h in [(g + 0.303, 0.298), (g + 3.348, 0.306), (9.601, 0.221)]:
        trim(m, 0, 0.213, y, 28.647, h, CREAM, 0.325, "stone")
        trim(m, 0, 0.518, y, 6.547, h, CREAM, 0.252, "stone")
    for i in range(9):
        x = (i - 4) * 3.101
        depth = 0.514 if abs(x) < 3.16 else 0.189
        win(m, x, 7.646, 1.367, 1.722, 2, 2, CREAM, depth, SEA)
        trim(m, x, depth + 0.059, 9.401, 1.801, 0.251, CREAM, 0.161, "stone")
        if i != 4:
            win(m, x, g + 0.705, 1.57, 2.046, 2, 2, CREAM, depth, SEA)
        else:
            trim(m, 0, 0.579, g - 0.319, 2.436, 3.288, INK, 0.238)
            win(m, 0, g + 0.081, 1.796, 2.547, 2, 1, CREAM, 0.663, SEA)
            trim(m, 0, 0.978, g + 2.745, 3.323, 0.307, CREAM, 0.933, "stone")
    for u in (-2.11, 0, 2.11):
        trim(m, u, 0.53, 10.101, 0.972, 0.501, CREAM, 0.31)
    frame(m, q[7], q[8])
    for x in (-6.878, -3.417, 0.074):
        win(m, x, g + 0.648, 1.568, 2.222, 2, 2, CREAM, 0.192, SEA)
        win(m, x, 7.618, 1.4, 1.774, 2, 2, CREAM, 0.22, SEA)
    trim(m, -3.26, 0.182, 6.917, 11.328, 0.269, CREAM, 0.213)
    m.angles.pop()


def warehouse(m, p, q, g, style):
    # Independent survey fits for the three sheds. The smaller rear unit is
    # recessed at both ends on the two northern plots.
    a, b, mid, total, peak, slope, fabric, cap, doors = {
        "dock": (
            -42.22,
            42.1,
            33.741,
            67.303,
            12.066,
            0.091,
            (202, 205, 201),
            (134, 131, 124),
            9,
        ),
        "sheds": (
            -66.415,
            66.459,
            24.93,
            49.46,
            10.813,
            0.102,
            (197, 201, 196),
            (156, 145, 124),
            12,
        ),
        "trade": (
            -45.067,
            44.98,
            18.527,
            36.92,
            9.848,
            0.103,
            (188, 182, 164),
            (127, 124, 110),
            8,
        ),
    }[style]
    profiles = [
        (-1, mid, mid * 0.5 + 0.329, peak, slope),
        (mid, total + 1, (mid + total) / 2, peak + 0.017, slope),
    ]
    if style == "dock":
        roof(
            m,
            p.intersection(sh.box(36.386, -1, 46, 69)),
            g - 1.362,
            lambda x, y: 6.871 - (x - 36.386) * 0.079,
            SILVER,
            (107, 112, 114),
        )
        p = p.intersection(sh.box(-46, -1, 36.386, 69))
        b = 36.386
    spans(m, p, g, profiles, fabric, cap)
    # Age-toned translucent strips laid along each pitched span.
    for lo, hi, ridge, t, s in profiles:
        for x in np.arange(a + 8.345, b - 8, 5.91 if style != "trade" else 4.951):
            for k in (-1, 1):
                y = ridge + k * mid * 0.136
                v = ridge + k * mid * 0.359
                z = t - abs(y - ridge) * s + 0.024
                h = t - abs(v - ridge) * s + 0.024
                m.poly(
                    [(x, y, z), (x + 0.903, y, z), (x + 0.903, v, h), (x, v, h)][::k],
                    (191, 194, 182),
                    "paint",
                )
    height = peak - slope * mid * 0.5
    for x in np.arange(a + 0.147, b - 0.094, 1.085):
        trim(m, x, 0.087, g - 0.347, 0.046, height - g + 0.264, (142, 145, 143), 0.121)
    trim(m, (a + b) / 2, 0.102, g - 0.386, b - a, 1.348, BROWN, 0.231, "brick")
    trim(m, (a + b) / 2, 0.167, height - 0.398, b - a, 0.443, SILVER, 0.267)
    for j, x in enumerate(np.linspace(a + 4.178, b - 4.129, doors)):
        if style == "trade" and j == doors - 1:
            for z in (g + 0.792, g + 3.143):
                win(m, x, z, 5.552, 1.324, 5, 1, PALE, 0.269, SEA)
            continue
        shutter(m, x, 0.171, g, 3.916, 4.218, (86, 93, 94))
        trim(m, x, 0.41, g + 4.167, 4.612, 0.187, ZINC, 0.455)
        for side in (-1, 1):
            trim(m, x + side * 2.015, 0.247, g + 0.057, 0.138, 1.339, GOLD, 0.139)
        if j % 2 == 0:
            trim(m, x + 2.882, 0.218, g - 0.12, 1.041, 2.439, NAVY, 0.259)
    if style == "dock":
        frame(m, q[3], q[4])
        for i in range(18):
            x = (i - 8.5) * 3.638
            trim(m, x, 1.132, g - 0.427, 0.143, 3.889, GREY, 0.19)
            trim(m, x, 1.187, g + 3.097, 0.152, 0.139, SILVER, 1.312)
        trim(m, 0, 1.246, g + 3.199, 66.498, 0.249, ZINC, 1.399)
        trim(m, 0, 0.12, g - 0.348, 66.411, 2.788, (106, 112, 119), 0.161)
        for x in np.linspace(-30.766, 30.766, 12):
            trim(m, x, 0.341, g + 0.148, 4.865, 2.254, (83, 86, 91), 0.365)
            trim(m, x, 0.415, g + 1.911, 4.753, 0.26, INK, 0.112)
            trim(m, x, 0.433, g + 0.243, 4.789, 0.095, PALE, 0.114)
        m.angles.pop()
        frame(m, (36.39, 0), (36.39, 67))
        for x in np.arange(-32.4, 32.7, 0.812):
            trim(m, x, 0.072, 6.607, 0.044, 3.751, SILVER, 0.169)
        m.angles.pop()
    else:
        for i, j in [(2, 3), (4, 5)] if style == "sheds" else [(0, 2), (3, 4)]:
            w = frame(m, q[i], q[j])
            trim(m, 0, 0.148, g + 0.136, w - 0.115, 0.942, CLAY, 0.24, "brick")
            for x in np.arange(-w * 0.47, w * 0.47, 0.415):
                trim(m, x, 0.119, g + 0.947, 0.049, 4.339, ZINC, 0.155)
            win(
                m, 0, g + 1.451, w * 0.637, 0.811, round(w / 2.718), 1, GREY, 0.216, SEA
            )
            m.angles.pop()


def brick(m, p, q, g):
    roof(m, p, g - 1.125, 6.969, BROWN, (64, 59, 57), "brick")
    for i, j in [(4, 0), (2, 3)]:
        w = frame(m, q[i], q[j])
        trim(m, 0, 0.124, 6.833, w + 0.173, 0.183, (94, 83, 76), 0.17)
        for u in range(7):
            x = (u - 3) * 2.498
            if u in (0, 6):
                trim(m, x, 0.121, g - 0.326, 1.294, 2.828, SHALE, 0.182)
                trim(m, x + 0.413, 0.191, g + 0.939, 0.083, 0.234, CREAM, 0.166)
            else:
                win(m, x, g + 0.926, 1.345, 1.097, 2, 1, SHALE, 0.123, INK)
        m.angles.pop()
    trim(m, 0, 0.184, g + 0.196, 18.595, 0.32, SHALE, 0.235)


def concrete(m, p, q, g):
    roof(
        m,
        p.intersection(sh.box(-18, -1, -10.33, 7)),
        g - 1.186,
        7.311,
        (163, 127, 89),
        GREY,
        "brick",
    )
    roof(
        m,
        p.intersection(sh.box(-10.33, -1, 18, 7)),
        g - 1.181,
        lambda x, y: 8.393 - 0.12 * y,
        (147, 118, 85),
        PALE,
        "brick",
    )
    trim(m, -13.365, 0.144, 4.747, 4.997, 0.761, SHALE, 0.167)
    trim(m, -11.532, 0.216, g - 0.223, 1.322, 2.899, (113, 136, 147), 0.137)
    trim(m, 2.846, 0.373, 8.175, 26.798, 0.226, PALE, 0.459)
    for i in range(12):
        x = -9.193 + i * 2.196
        trim(m, x, 0.149, 6.219, 1.942, 1.227, PALE, 0.196)
        trim(m, x, 0.164, g + 0.487, 1.944, 2.61, (126, 114, 103), 0.233)
        if i == 6:
            trim(m, x, 0.213, g - 0.293, 1.235, 2.917, (96, 130, 143), 0.227)
        trim(m, x - 1.072, 0.238, g - 0.216, 0.124, 5.284, (168, 158, 138), 0.28)
    trim(m, 2.821, 0.215, 6.092, 26.451, 0.151, SHALE, 0.231)
    frame(m, q[3], q[4])
    trim(m, 0, 0.15, 7.555, 26.376, 0.138, PALE, 0.216)
    for x in np.arange(-11.71, 12.81, 2.165):
        trim(m, x, 0.143, 5.083, 1.714, 1.343, GREY, 0.182)
    m.angles.pop()


def office(m, p, q, g):
    roof(m, p, g - 0.902, 5.575, CREAM, GREY)
    strip(m, 0, 2.091, 5.473, 6.413, 4.478, 0.172, SHALE)
    for x in (-1.12, 0.657, 2.176):
        win(m, x, g + 1.048, 0.878, 0.836, 1, 2, PALE, 0.138, INK)
    trim(m, -2.374, 0.133, g - 0.222, 0.942, 2.387, (70, 53, 41), 0.174)
    trim(m, -2.003, 0.176, g + 0.928, 0.086, 0.186, PALE, 0.071)
    trim(m, -2.342, 0.713, g + 2.119, 1.157, 0.076, GREY, 0.789)
    frame(m, q[2], q[3])
    for x in (-0.948, 0.937):
        win(m, x, g + 1.037, 0.952, 0.847, 1, 2, PALE, 0.134, INK)
    m.angles.pop()


def blockers():
    return []


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    p = sh.Polygon(q)
    frame(m, s["a"], s["b"])
    style = s["style"]
    if style in ("dock", "sheds", "trade"):
        warehouse(m, p, q, s["ground"], style)
    else:
        {
            "office": office,
            "brick": brick,
            "concrete": concrete,
            "showroom": showroom,
            "riding": riding,
            "lodge": lodge,
        }[style](m, p, q, s["ground"])
    m.angles.pop()
