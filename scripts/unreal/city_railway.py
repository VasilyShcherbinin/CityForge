"""Southampton Central railway station. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import (
    DARK,
    WHITE,
    locality,
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/railway.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


STONE = (133, 129, 115)


NAVY = (31, 48, 71)
GILT = (194, 135, 50)
PLASTER = (210, 207, 196)
SMOKE = (54, 65, 77)
FROST = (87, 104, 116)
ALLOY = (154, 160, 156)
PANEL = (175, 169, 158)


def blockers():
    return []


def slab(m, p, x, y, x2, y2, z, c=PLASTER, lo=2.1):
    zone(m, p, (x, y, x2, y2), lo, z, z, c, "paint")


def rail(m, x0, x1, d, z):
    for x in np.linspace(x0, x1, round((x1 - x0) / 1.33) + 1):
        trim(m, x, d, z, 0.087, 1.025, ALLOY, 0.091)
    for h in (0.257, 0.605, 0.983):
        rod(m, (x0, -d, z + h), (x1, -d, z + h), 0.034, NAVY)


def south(m, p):
    slab(m, p, -26, -1, -2.3, 10, 7.244)
    slab(m, p, -26, 10, -2.3, 21, 6.53)
    slab(m, p, -2.3, -1, 20.4, 3.1, 7.961)
    slab(m, p, -2.3, 3.1, 20.4, 15, 10.984)
    slab(m, p, -2.3, 15, 20.4, 21, 9.41)
    # Open southeast entry and platform steps within the outline.
    slab(m, p, 20.4, -1, 24.6, 5.251, 7.394, PLASTER, 7.162)
    slab(m, p, 20.4, 5.251, 24.6, 20, 8.982)
    for a, b, z in (
        (24.6, 42.2, 7.568),
        (42.2, 54, 9.334),
        (54, 58, 6.672),
        (58, 63, 7.721),
        (63, 82, 9.364),
    ):
        slab(m, p, a, -1, b, 19, z)
    trim(m, -1.944, 0.071, 2.365, 44.545, 2.308, SMOKE, 0.135)
    for x in [-20.232, -15.312, -10.359, -5.457, -0.537, 4.409, 9.319, 14.212, 18.388]:
        win(m, x, 5.413, 3.447 if x > 17 else 4.507, 0.78, 5, 3, ALLOY, 0.145)
    for x in (-11.539, 1.74):
        trim(m, x, 0.179, 2.727, 1.414, 2.535, (132, 47, 42), 0.095)
    for x in (2.016, 9.411, 16.782):
        win(m, x, 8.359, 6.517, 1.835, 8, 3, PLASTER, -2.961, SMOKE)
    trim(m, 9.036, -2.911, 10.701, 22.992, 0.242, PLASTER, 0.307)
    trim(m, 15.253, 1.124, 6.54, 14.386, 0.252, PLASTER, 1.304)
    trim(m, 15.253, 1.154, 6.513, 14.44, 0.087, GILT, 0.19)
    trim(m, 15.253, 1.159, 6.752, 14.49, 0.099, SMOKE, 0.224)
    trim(m, 14.257, 0.126, 7.916, 12.512, 0.177, GILT, 0.253)
    for x in np.linspace(8.814, 19.685, 6):
        rod(m, (x, 0.014, 7.735), (x + 0.457, -1.054, 6.8), 0.027, ALLOY)
    # Rounded front lip to shelter the side entrance.
    for z, h, rad, c in (
        (6.512, 0.086, 1.96, GILT),
        (6.597, 0.155, 1.948, PLASTER),
        (6.752, 0.097, 1.965, SMOKE),
    ):
        pts = [
            (22.454 + rad * np.cos(a), 0.804 + rad * np.sin(a))
            for a in np.linspace(-np.pi * 0.5, 0, 12)
        ]
        for a, b in pairwise(pts):
            m.poly([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], c, "paint")
            m.poly([(22.454, 0.804, z + h), (*a, z + h), (*b, z + h)], c, "paint")
            m.poly([(22.454, 0.804, z), (*b, z), (*a, z)], c, "paint")
    trim(m, 21.437, 0.135, 6.536, 2.033, 0.22, PLASTER, 1.001)
    trim(m, 21.437, 0.159, 6.752, 2.033, 0.091, SMOKE, 0.291)
    rail(m, 15.734, 20.286, 1.241, 3.43)
    trim(m, 18.011, 1.285, 2.355, 4.696, 1.12, PLASTER, 0.191)
    frame(m, (20.4, 0), (20.4, 5.31))
    trim(m, 0, 1.814, 2.632, 5.267, 1.241, STONE, 1.821)
    for j in range(3):
        trim(m, 0.493, 2.124 + 0.312 * j, 2.84, 3.999, 0.872 - 0.189 * j, STONE, 0.337)
        trim(m, 0.493, 2.134 + 0.312 * j, 3.653 - 0.189 * j, 4.0, 0.041, GILT, 0.194)
    win(m, -1.978, 5.393, 1.017, 0.792, 3, 3, ALLOY, 0.126)
    win(m, 0.507, 3.915, 3.255, 2.402, 5, 1, ALLOY, 0.139)
    trim(m, 0.918, 3.982, 6.538, 5.536, 0.281, PLASTER, 4.023)
    trim(m, 0.918, 4.013, 6.512, 5.536, 0.089, GILT, 0.223)
    trim(m, 0.918, 4.017, 6.748, 5.536, 0.109, SMOKE, 0.235)
    trim(m, -0.012, 3.871, 7.349, 5.392, 0.176, GILT, 0.257)
    trim(m, -0.042, 3.775, 6.834, 5.305, 0.368, PLASTER, 0.344)
    trim(m, -0.042, 3.858, 6.817, 5.313, 0.062, ALLOY, 0.123)
    sign(m, "Southampton Central", 0.057, 3.927, 7.654, 5.12, 0.337, DARK)
    for x in (-1.434, -0.433, 0.625, 1.682, 2.316):
        rod(m, (x, -3.778, 7.318), (x + 0.251, -4.003, 6.815), 0.034, ALLOY)
    for x in (-1.393, 0.674, 2.436):
        rod(m, (x, -1.752, 3.834), (x, -1.752, 4.891), 0.037, NAVY)
        rod(m, (x, -2.802, 3.256), (x, -2.802, 4.361), 0.037, NAVY)
        rod(m, (x, -1.752, 4.891), (x, -2.802, 4.361), 0.042, NAVY)
    trim(m, -1.724, 3.82, 2.837, 0.656, 2.567, NAVY, 0.227)
    trim(m, -1.724, 3.851, 3.824, 0.543, 1.103, ALLOY, 0.054)
    m.angles.pop()
    q = list(p.exterior.coords)
    frame(m, q[5], q[8])
    trim(m, 0, 0.109, 2.994, 53.263, 1.316, SMOKE, 0.192)
    for x in (-24.79, -23.09, -21.37, -19.65, -17.92):
        trim(m, x, 0.135, 4.376, 1.365, 1.354, NAVY, 0.143)
        trim(m, x, 0.161, 4.408, 1.222, 1.221, ALLOY, 0.074)
    trim(m, -19.451, 2.031, 6.515, 14.486, 0.237, PLASTER, 2.109)
    rail(m, -26.414, -14.523, 1.757, 3.324)
    for x in (-12.065, -7.729, -3.463, 3.541, 14.427, 18.868, 23.443):
        win(m, x, 4.576, 3.163, 1.338, 4, 2, ALLOY, 0.192)
    m.angles.pop()


def shop(m, p):
    slab(m, p, -15, -1, 15, 8, 7.247, NAVY)
    for x, w, c in ((-7.511, 11.816, (27, 50, 112)), (6.018, 14.785, (127, 65, 39))):
        trim(m, x, 0.173, 3.087, w, 3.583, c, 0.234)
        win(m, x, 3.309, w - 0.571, 2.339, round(w / 0.916), 2, c, 0.271, FROST)
        trim(m, x, 0.397, 5.797, w - 0.584, 0.663, c if x < 0 else GILT, 0.291)
    sign(m, "WHSmith", -7.411, 0.431, 6.095, 5.337, 0.501, WHITE)
    for x in (-10.412, -2.282, 5.946, 12.876):
        trim(m, x, 2.446, 2.795, 0.249, 4.519, PLASTER, 0.267)
        trim(m, x, 2.487, 3.013, 0.314, 1.107, NAVY, 0.347)
        trim(m, x, 2.508, 4.112, 0.321, 0.081, GILT, 0.362)
        trim(m, x, 2.594, 6.867, 0.189, 0.47, SMOKE, 3.576)
    trim(m, 0, 2.671, 6.786, 27.354, 0.456, SMOKE, 0.349)
    trim(m, 0.044, 2.819, 6.191, 1.254, 0.579, NAVY, 0.176)
    sign(m, "1a", 0.044, 2.861, 6.477, 0.748, 0.352, WHITE)


def ribbon(m, x, d, z, w, h, div=1.24):
    win(m, x, z, w, h, max(1, round(w / div)), 1, DARK, d, FROST)
    trim(m, x, d + 0.035, z + h + 0.036, w + 0.126, 0.067, ALLOY, 0.186)


def north(m, p):
    q = list(p.exterior.coords)
    # Concession shares this roof footprint exactly. Put the platform
    # canopy above the lower rooms assigned to the separate shop outline.
    annex = sh.Polygon(
        q[20:26] + [(-50.921, -0.599), (-54.993, -0.706), (-58.647, -0.877)]
    )
    slab(m, annex, -62, -9, -30, 1, 7.432, ALLOY, 7.32)
    slab(m, p, -109, -8, -66.513, 20, 7.613, PANEL)
    slab(m, p.difference(annex), -66.513, -9, 34, 20, 19.026, PLASTER)
    slab(m, p, 4.636, 3.824, 16.356, 14, 23.073, NAVY, 19.011)
    # Forecourt. The office stair and second stair rise through the glazing.
    frame(m, q[28], q[0])
    trim(m, 0, 0.133, 2.767, 99.506, 4.275, (79, 65, 59), 0.212, "brick")
    for x in np.arange(-47.564, 49, 5.211):
        win(m, x, 4.363, 3.924, 1.871, 3, 1, DARK, 0.244)
        trim(m, x + 2.476, 0.397, 3.012, 0.408, 4.118, NAVY, 0.431)
    for i in range(4):
        z = 7.631 + i * 2.938
        for a, b in (
            (-49.237, -33.25),
            (-32.934, -21.173),
            (-20.82, -5.333),
            (-5.014, 11.494),
            (11.821, 27.976),
            (28.303, 34.707),
            (34.985, 40.25),
            (40.567, 49.253),
        ):
            ribbon(m, (a + b) / 2, 0.145, z, b - a, 1.487, 1.323)
            for x in np.linspace(a, b, round(b - a) * 2):
                trim(m, x, 0.063, z + 1.591, 0.031, 1.236, PANEL, 0.078)
    for x, w, top in ((-27.181, 11.742, 23.042), (37.582, 5.622, 19.122)):
        trim(m, x, 0.365, 3.07, w, top - 3.07, NAVY, 0.425)
        for i in range(4):
            ribbon(
                m,
                x + 0.511,
                0.486,
                7.625 + i * 2.938,
                w - 1.127,
                0.869 if i < 3 else 1.25,
            )
    ribbon(m, -31.652, 0.483, 19.455, 2.722, 0.741)
    trim(m, -30.913, 0.527, 3.074, 6.706, 3.332, ALLOY, 0.588)
    win(m, -30.913, 3.473, 5.762, 2.373, 6, 1, NAVY, 0.65)
    trim(m, -30.913, 2.284, 6.214, 7.609, 0.343, NAVY, 2.031)
    trim(m, -30.913, 2.325, 6.543, 7.777, 0.161, ALLOY, 2.112)
    sign(m, "Overline House", -30.913, 2.342, 6.391, 3.768, 0.209, WHITE)
    m.angles.pop()
    frame(m, q[1], q[3])
    win(m, 0, 3.413, 16.94, 2.681, 15, 1, ALLOY, 0.227)
    trim(m, 0, 1.922, 6.257, 18.675, 0.405, NAVY, 2.052)
    sign(m, "Southampton Central", 0, 1.977, 6.467, 8.934, 0.338, PLASTER)
    m.angles.pop()
    # Platform elevation.
    for a, b in ((q[27], q[28]), (q[19], q[25]), (q[25], q[27])):
        span = frame(m, a, b)
        for i in range(4):
            ribbon(
                m,
                0,
                0.202 if a != q[19] else 0.329,
                7.641 + i * 2.938,
                span - 0.514,
                1.453,
                1.257,
            )
        m.angles.pop()
    trim(m, 0, 0.124, 3.079, 65.644, 3.507, (97, 79, 61), 0.148, "brick")
    for x in np.arange(-30.41, 32.3, 4.408):
        win(m, x, 4.251, 3.934, 1.805, 4, 1, NAVY, 0.243)
    trim(m, -0.027, 5.644, 6.778, 65.714, 0.367, ALLOY, 5.698)
    trim(m, -0.027, 5.684, 7.053, 65.765, 0.131, SMOKE, 0.27)
    for i, x in enumerate(np.linspace(-31.558, 31.547, 10)):
        trim(m, x, 5.269, 2.865, 0.238, 4.003, PLASTER, 0.242)
        trim(m, x, 5.434, 3.058, 0.476, 0.526, GILT, 0.565)
        trim(m, x, 5.653, 6.568, 0.232, 0.247, PLASTER, 5.774)
        if i == 9:
            continue
        trim(m, x + 3.495, 1.792, 3.656, 3.781, 0.114, DARK, 0.584)
        for j in range(4):
            trim(m, x + 3.495, 1.262, 3.797 + j * 0.125, 3.781, 0.088, SMOKE, 0.078)
        for u in (x + 2.058, x + 4.928):
            trim(m, u, 1.477, 3.12, 0.115, 0.585, DARK, 0.142)
        trim(m, x + 3.502, 0.384, 6.087, 4.256, 0.461, NAVY, 0.446)
        sign(m, "Southampton Central", x + 3.502, 0.415, 6.317, 3.887, 0.259, WHITE)


def bands(m, a, b, z0, n, h):
    span = frame(m, a, b)
    for j in range(n):
        z = z0 + j * h
        ribbon(m, 0, 0.161, z, span - 0.548, h * 0.472, 1.681)
        trim(m, 0, 0.22, z - 0.174, span - 0.163, 0.081, DARK, 0.265)
        for x in np.linspace(
            -span * 0.5 + 0.097, span * 0.5 - 0.097, round(span / 2.068)
        ):
            trim(m, x, 0.098, z + h * 0.496, 0.049, h * 0.425, STONE, 0.122)
    m.angles.pop()


def gate(m, p):
    q = list(p.exterior.coords)
    slab(m, p, -42, -1, 20, 11.693, 20.984, PANEL)
    slab(m, p, -42, 11.693, 20, 16.41, 7.795, STONE)
    slab(m, p, -42, 16.41, 20, 36, 56.122, PANEL)
    # Projecting stair and lift core, open rooftop plant frame and lower plant pod.
    slab(m, p, -18.311, 16.425, -7.752, 30.93, 62.816, PANEL, 56.07)
    trim(m, -13.051, -16.213, 7.588, 10.448, 55.154, PANEL, 0.574)
    trim(m, -13.051, -16.071, 57.537, 1.182, 4.131, DARK, 0.23)
    for i in range(19):
        trim(m, -13.051, -16.007, 57.698 + i * 0.201, 1.284, 0.045, SMOKE, 0.125)
    for j in range(15):
        z = 8.494 + j * 3.237
        ribbon(m, -13.051, -16.063, z, 1.091, 1.415)
        trim(m, -13.051, -16.155, z - 0.127, 10.387, 0.033, STONE, 0.113)
    for x in np.linspace(-17.908, -8.267, 8):
        trim(m, x, -16.152, 7.941, 0.041, 54.093, STONE, 0.084)
    for y in (22.287, 30.155):
        trim(m, -22.687, -y, 56.051, 0.715, 6.411, PANEL, 0.687)
        trim(m, -20.48, -y, 61.813, 5.114, 0.684, PANEL, 0.718)
    trim(m, -20.575, -22.802, 56.08, 4.367, 3.912, STONE, 7.39)
    trim(m, -4.031, -3.827, 20.902, 10.86, 3.389, PANEL, 7.162)
    bands(m, q[2], q[4], 5.127, 15, 3.398)
    bands(m, q[0], q[2], 5.123, 15, 3.399)
    bands(m, q[10], q[11], 5.13, 15, 3.397)
    bands(m, q[11], q[0], 5.133, 15, 3.399)
    bands(m, q[9], q[10], 5.123, 15, 3.399)
    bands(m, q[5], q[6], 4.674, 5, 3.406)
    bands(m, q[6], q[7], 4.674, 5, 3.406)
    bands(m, q[7], q[8], 4.674, 5, 3.406)
    bands(m, (-17.756, 11.64), q[5], 8.076, 4, 3.406)
    frame(m, q[4], q[5])
    trim(m, 2.653, 0.166, 2.487, 12.716, 5.059, STONE, 0.297)
    win(m, 2.655, 3.723, 3.127, 2.589, 3, 1, DARK, 0.298)
    trim(m, 2.612, 1.854, 7.291, 12.878, 0.377, PANEL, 1.899)
    for x in (-3.513, 0.371, 4.407, 8.576):
        trim(m, x, 1.798, 2.622, 0.345, 4.788, STONE, 0.363)
    for x in np.linspace(0.636, 4.161, 13):
        trim(m, x, 1.612, 3.26, 0.046, 1.531, (27, 73, 126), 0.059)
    trim(m, 2.41, 1.632, 4.777, 3.739, 0.084, (27, 73, 126), 0.113)
    m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    p = sh.Polygon((outlines()[key] - cen) @ ax)
    frame(m, s["a"], s["b"])
    {"south": south, "north": north, "gate": gate, "shop": shop}[s["style"]](m, p)
    m.angles.pop()
