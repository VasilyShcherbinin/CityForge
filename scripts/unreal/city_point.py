"""Commercial Road and Morris Road. Independent outlines in metres above ODN."""

import json
from pathlib import Path
from itertools import pairwise
import numpy as np
import shapely as sh
from precinct_gallery import sign
from precinct_north import frame, rod, panel
from port_canal import trim
from west_high import win
from west_bugle import zone

STUDY = json.loads(Path("studies/city-pass/point.json").read_bytes())
KEYS = REPLACE = set(STUDY)
WHITE = (197, 197, 190)
GREY = (132, 134, 133)
ZINC = (65, 72, 75)
INK = (42, 45, 46)
GLASS = (75, 95, 103)
MINT = (149, 175, 45)
BLUE = (53, 142, 184)
TEAL = (29, 73, 85)
SAND = (178, 135, 92)
LIME = (182, 182, 170)


def store(m):
    # Left door, deep blue kickboard and paired banks of upstairs lights.
    plum = (86, 32, 95)
    honey = (223, 174, 34)
    m.box(0, 4, 4.36, 5.631, 8, 6.95, (108, 78, 62), "brick")
    trim(m, 0, 0.092, 8.64, 5.638, 2.553, WHITE, 0.116)
    for x in [-1.32, 1.32]:
        win(m, x, 8.966, 2.473, 1.725, 3, 1, WHITE, 0.212, (117, 127, 131))
        trim(m, x, 0.228, 10.25, 2.524, 0.059, WHITE)
        for side in (-1, 1):
            trim(m, x + side * 1.147, 0.218, 8.966, 0.127, 1.27, (131, 128, 134))
    trim(m, 0, 0.193, 11.079, 5.694, 0.285, ZINC, 0.242)
    trim(m, 0, 0.289, 11.287, 5.742, 0.101, GREY, 0.25)
    win(m, -1.786, 5.166, 1.226, 2.298, 1, 1, WHITE, 0.057)
    trim(m, -1.823, 0.105, 6.261, 1.21, 0.083, plum)
    trim(m, -0.967, 0.353, 5.036, 0.309, 2.597, plum, 0.405)
    win(m, 0.939, 5.476, 3.584, 2.01, 2, 1, INK, 0.31)
    trim(m, 0.929, 0.368, 5.08, 3.719, 0.413, (57, 55, 86), 0.4)
    for j in range(6):
        x = -0.561 + j * 0.608
        panel(m, x, 0.361, 6.883, 0.575, 0.482, (150, 42, 75))
        panel(m, x, 0.367, 6.939, 0.409, 0.128, honey if j % 2 else WHITE)
        panel(m, x - 0.048, 0.37, 7.117, 0.299, 0.198, WHITE)
    for j, col in enumerate([(128, 39, 70), (172, 79, 57), (214, 174, 65)]):
        panel(m, -0.25 + j * 1.19, 0.362, 5.522, 1.139, 1.284, col)
        for a in range(4):
            panel(
                m,
                -0.25 + j * 1.19,
                0.372,
                6.438 - a * 0.176,
                0.684 - a * 0.091,
                0.064,
                WHITE,
            )
    trim(m, 0, 0.416, 7.482, 5.64, 1.103, honey, 0.451)
    trim(m, -1.411, 0.437, 7.488, 2.822, 1.093, plum, 0.161)
    sign(m, "Premier", -1.697, 0.458, 8.046, 1.902, 0.312, WHITE)
    sign(m, "Express", -0.465, 0.462, 7.975, 0.787, 0.139, honey)
    for j, t in enumerate(["Commercial", "Convenience"]):
        sign(m, t, 1.415, 0.443, 8.178 - j * 0.266, 2.129, 0.198, plum)
    rod(m, (-2.948, -0.792, 4.832), (-2.948, -0.792, 9.105), 0.051, GREY)
    trim(m, -2.948, 0.841, 7.466, 0.397, 0.668, (93, 95, 90))


def plain(m, p, z, h, colour=WHITE, role="paint"):
    """Footprint extruded to a flat top or a measured single-plane roof."""
    for part in sh.get_parts(p):
        if part.area < 0.001:
            continue
        part = sh.orient_polygons(part)
        for a, b in pairwise(part.exterior.coords):
            m.poly([(*a, z), (*b, z), (*b, h(*b)), (*a, h(*a))], colour, role)
        for face in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            loop = list(sh.orient_polygons(face).exterior.coords)[:3]
            m.poly([(*a, h(*a)) for a in loop], ZINC, "paint")


def reveals(m, x, z, w, h, c, d):
    trim(m, x, d, z - 0.174, w + 0.344, h + 0.348, c, 0.246)
    win(m, x, z, w, h, 2 if w > 1.08 else 1, 1, INK, d + 0.044, GLASS)
    trim(m, x, d + 0.081, z + h * 0.381, w, 0.058, INK)


def orchard(m, p, ring):
    # Lower continuous wrapping street wall, set-back tower and rear wings.
    plain(m, p, 5.31, lambda x, y: 16.96)
    tower = (
        p.intersection(sh.box(-1, -1, 14.386, 15.135))
        .difference(sh.box(12.472, -1, 16, 3.464))
        .difference(sh.box(-1, 12.241, 3.516, 16))
    )
    plain(m, tower, 16.91, lambda x, y: 25.459 + 0.19646 * x + 0.18677 * y)
    for bounds, h, c in [
        ((14.386, 3.464, 22.36, 22.526), 25.807, WHITE),
        ((22.36, 6.104, 29, 22.526), 25.841, (164, 87, 57)),
        ((3.516, 15.135, 14.386, 22.526), 22.844, WHITE),
        ((-1, 22.526, 16.22, 45), 22.845, WHITE),
        ((16.22, 22.526, 29, 29), 19.81, MINT),
    ]:
        plain(m, p.intersection(sh.box(*bounds)), 16.917, lambda x, y: h, c)
    # Narrow facets occupy the surveyed curve. The blue reveal spans two floors.
    for j in range(1, 5):
        a, b = ring[j : j + 2]
        w = frame(m, a, b)
        for k in range(1, 6):
            z = 8.045 + k * 3.067
            accent = BLUE if j == 3 and k in (2, 3) else WHITE
            reveals(m, 0, z, w * (0.31 if j == 2 else 0.534), 1.885, accent, 0.146)
            if j == 3 and k == 2:
                trim(m, 0, 0.155, z + 1.945, w * 0.534 + 0.344, 1.034, BLUE, 0.205)
        for z in np.arange(10.591, 26.312, 0.502):
            trim(m, 0, 0.026, z, w, 0.014, (140, 144, 144), 0.044)
        win(m, 0, 7.188, w - 0.21, 2.81, 2, 1, INK, 0.128)
        trim(m, 0, 0.21, 10.05, w, 0.511, WHITE, 0.23)
        m.angles.pop()
    w = frame(m, ring[5], ring[6])
    for z in np.arange(10.592, 16.94, 0.502):
        trim(m, 0, 0.041, z, w, 0.021, (148, 144, 133), 0.062)
    for j in range(5):
        for x, width in [(-9.11, 0.731), (-7.252, 1.37), (-5.457, 0.719)]:
            if j == 2 and x < -8.5:
                trim(m, x, 0.103, 17.03, 1.327, 9.496, MINT, 0.137)
            reveals(
                m,
                x,
                11.102 + j * 3.067,
                width,
                1.893,
                MINT if j >= 2 and x < -8.5 else WHITE,
                0.193,
            )
    for j in range(5):
        x = -3.336 + j * 2.715
        reveals(m, x, 11.201, 1.461, 1.831, MINT, 0.491)
        reveals(m, x, 14.428, 1.385 if j % 2 == 0 else 0.793, 1.236, WHITE, 0.166)
    win(m, -6.968, 7.335, 5.466, 2.691, 4, 1, ZINC, 0.173)
    win(m, 3.102, 7.362, 13.611, 2.666, 10, 1, INK, 0.171)
    for x in (-9.161, -7.939, -6.715):
        trim(m, x, 0.217, 7.896, 1.051, 0.63, (117, 144, 149), 0.082)
    trim(m, -6.94, 0.235, 10.061, 5.83, 0.847, WHITE, 0.296)
    sign(m, "NISBETS", -6.98, 0.255, 10.493, 3.245, 0.452, (58, 73, 94))
    trim(m, -6.98, 0.267, 10.138, 3.326, 0.071, (138, 44, 44))
    trim(m, 3.107, 0.208, 10.043, 4.587, 0.846, (46, 49, 93), 0.269)
    sign(m, "RBS", 3.107, 0.231, 10.483, 1.544, 0.38, WHITE)
    for x in (-3.82, 4.551, 8.01):
        trim(m, x, 0.314, 7.035, 0.385, 3.932, WHITE, 0.361)
    for x in np.linspace(-4.3, 9.81, 13):
        trim(m, x, 0.079, 16.963, 0.049, 0.965, ZINC, 0.071)
    trim(m, 2.747, 0.131, 17.917, 14.271, 0.048, ZINC)
    for x in (-5.85, -4.746, 1.334, 5.41):
        trim(m, x, 0.221, 7.58, 0.123, 2.316, ZINC, 0.104)
    m.angles.pop()
    # Recessed windows in the east upper wing and the long Morris Road elevation.
    frame(m, (14.386, 3.464), (22.36, 3.464))
    for z in (17.235, 20.302, 23.369):
        for x in (-3.058, -1.466, 0.595, 2.655):
            reveals(m, x, z, 1.334 if x > 0 else 0.683, 1.922, WHITE, 0.163)
    m.angles.pop()
    w = frame(m, ring[0], ring[1])
    for j in range(5):
        for x in np.linspace(-16.84, 16.95, 18):
            if j >= 2 and -3.0 < x < 13.91 or j > 3 and x < 13.91:
                continue
            c = BLUE if x > 15.3 and j >= 2 else WHITE
            reveals(m, x, 11.096 + j * 3.067, 1.191 if x < 12 else 0.76, 1.85, c, 0.159)
    win(m, 14.451, 7.248, 7.391, 2.771, 6, 1, INK, 0.153)
    trim(m, 14.468, 0.204, 10.123, 7.617, 0.714, WHITE, 0.236)
    sign(m, "NISBETS", 14.468, 0.241, 10.515, 3.023, 0.344, ZINC)
    m.angles.pop()
    for a, b in [(ring[7], ring[8]), (ring[11], ring[12])]:
        w = frame(m, a, b)
        for x in np.linspace(1.284 - w * 0.5, w * 0.5 - 1.244, 6):
            for z in (11.13, 14.24, 17.31, 20.382):
                if a[0] > 25 and z > 16 and x < -w * 0.5 + 1.2:
                    continue
                win(m, x, z, 1.315, 1.741, 2, 1, INK)
        m.angles.pop()


def hip(m, x, y, w, d, z, h):
    # Broad ridge and projecting eaves above the continuous clerestory.
    m.box(x, y, z - 2.463, w - 1.955, d - 1.825, 2.418, TEAL, "glass")
    for sx, sy in [(1, 1), (-1, -1)]:
        for t in np.linspace(1.083 - w / 2, w / 2 - 1.083, 17):
            m.box(
                x + t,
                y + sy * (d / 2 - 0.875),
                z - 2.452,
                0.091,
                0.148,
                2.446,
                ZINC,
                "paint",
            )
        for t in np.linspace(1.031 - d / 2, d / 2 - 1.031, 13):
            m.box(
                x + sx * (w / 2 - 0.94),
                y + t,
                z - 2.452,
                0.148,
                0.091,
                2.446,
                ZINC,
                "paint",
            )
    m.box(x, y, z - 2.534, w - 1.335, d - 1.265, 0.279, ZINC, "paint")
    m.box(x, y, z - 0.26, w, d, 0.273, ZINC, "paint")
    a, b, c, e = [
        (x + u * w / 2, y + v * d / 2, z)
        for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ]
    u, v = (x - w * 0.141, y, z + h), (x + w * 0.141, y, z + h)
    for pts in ([a, b, v, u], [b, c, v], [c, e, u, v], [e, a, u]):
        m.poly(pts, ZINC, "paint")


def atrium(m, a, b, mirror):
    w = frame(m, a, b)
    # Signed offsets are measured from the middle of each flat reveal.
    x = mirror * 0.277
    trim(m, x, 0.435, 6.012, 8.283, 12.444, LIME, 0.531, "ashlar")
    win(m, x, 6.494, 5.147, 10.754, 4, 4, TEAL, 0.512, (32, 63, 76))
    for u in (-1.291, 0, 1.291):
        trim(m, x + u, 0.583, 6.451, 0.121, 10.927, TEAL, 0.131)
    trim(m, x, 0.641, 18.371, 8.773, 0.345, TEAL, 0.766)
    trim(m, x, 0.689, 18.703, 8.938, 0.118, INK, 0.744)
    for z in (9.175, 11.861, 14.549):
        trim(m, x, 0.607, z, 5.161, 0.138, TEAL, 0.133)
    for s in (-1, 1):
        for z in (8.323, 15.637):
            trim(m, x + s * 3.446, 0.637, z, 0.136, 0.179, INK, 0.233)
    for j in range(3):
        u = x + mirror * (4.946 + j * 1.938)
        if u * mirror + 1.013 > w * 0.5:
            break
        for k in range(3):
            win(m, u, 7.137 + 3.611 * k, 1.084, 1.789, 1, 1, TEAL, 0.167)
    for j in range(7):
        u = (j - 3) * 1.368 + x
        win(m, u, 19.045, 0.829, 1.47, 1, 1, TEAL, 0.163)
    near = -mirror * (w * 0.5 - 2.164)
    trim(m, near, 0.139, 6.104, 4.12, 7.241, LIME, 0.187, "ashlar")
    win(m, near, 6.55, 3.283, 6.498, 3, 2, TEAL, 0.189, (36, 68, 77))
    for z in [14.208, 18.63]:
        reveals(m, near, z, 1.019, 1.887, SAND, 0.156)
    for x0 in (-w * 0.5 + 0.327, w * 0.5 - 0.327):
        trim(m, x0, 0.117, 6.499, 0.084, 14.617, ZINC, 0.16)
    trim(m, 0, 0.38, 21.183, w, 0.421, TEAL, 0.465)
    trim(m, 0, 0.51, 21.637, w + 0.229, 0.118, ZINC, 0.618)
    m.angles.pop()


def point(m, p, ring):
    plain(m, p, 4.67, lambda x, y: 21.529, SAND, "brick")
    for bounds, h in [
        ((14.241, 4.379, 35.521, 20.16), 26.843),
        ((15.98, 20.16, 30.83, 37.843), 28.932),
        ((1.107, 37.843, 32.008, 52.819), 27.332),
        ((8.23, 52.819, 15.479, 58.164), 30.441),
    ]:
        plain(m, p.intersection(sh.box(*bounds)), 21.461, lambda x, y: h, SAND, "brick")
    hip(m, 25.432, 11.765, 23.041, 18.82, 28.368, 4.882)
    for a, b in [
        ((14.247, 4.379), (35.521, 4.379)),
        ((35.521, 4.379), (35.521, 20.16)),
    ]:
        w = frame(m, a, b)
        for z, c in [(22.28, TEAL), (22.586, ZINC), (25.139, TEAL)]:
            trim(m, 0, 0.215, z, w, 0.139, c, 0.32)
        win(
            m,
            0,
            22.843,
            w - 0.49,
            2.264,
            max(2, round(w / 1.285)),
            1,
            TEAL,
            0.189,
            (32, 61, 72),
        )
        m.angles.pop()
    hip(m, 16.558, 45.427, 31.92, 16.463, 29.19, 4.152)
    zone(m, p, (15.981, 20.165, 30.821, 37.842), 28.91, 29.5, 31.09, TEAL, "paint", 0)
    atrium(m, ring[14], ring[15], -1)
    atrium(m, ring[17], ring[18], 1)
    # Arc centre inside the chamfer. Recessed glazed entrance below the drum.
    centre = np.array([34.194, 4.842])
    for j, (start, end) in enumerate(
        pairwise(np.linspace(-np.pi / 2 - 0.049, -0.039, 7))
    ):
        a, b = [centre + 4.971 * np.array([np.cos(t), np.sin(t)]) for t in (start, end)]
        w = frame(m, a, b)
        trim(m, 0, 0.294, 5.89, w + 0.042, 8.971, TEAL, 1.699)
        win(m, 0, 6.514, w - 0.155, 8.188, 1, 3, TEAL, 0.354, (45, 74, 82))
        trim(m, 0, 0.528, 14.676, w + 0.096, 6.942, LIME, 1.225, "ashlar")
        if j in (0, 2, 4):
            win(m, 0, 17.988, 0.904, 1.135, 1, 1, TEAL, 0.624)
        for zz in (9.48, 12.373):
            trim(m, 0, 0.401, zz, w + 0.056, 0.118, TEAL, 0.121)
        trim(m, 0, 0.667, 21.408, w + 0.122, 0.304, TEAL, 1.068)
        m.angles.pop()
    frame(m, centre + [0.379, -5.967], centre + [5.873, -0.553])
    trim(m, 0, 0.851, 6.109, 4.922, 3.487, TEAL, 0.978)
    win(m, 0, 6.391, 3.141, 2.826, 4, 1, INK, 0.933, GLASS)
    trim(m, 0, 2.031, 9.624, 7.673, 0.353, TEAL, 2.331)
    trim(m, 0, 2.084, 9.911, 7.835, 0.152, GREY, 2.308)
    for t in [-1, 1]:
        rod(m, (3.183 * t, -1.921, 10.004), (3.484 * t, -0.114, 11.973), 0.041, ZINC)
    trim(m, 0, 1.392, 15.731, 3.18, 1.632, LIME, 0.779, "ashlar")
    sign(m, "Quilter", 0, 1.412, 16.457, 2.774, 0.546, (22, 99, 88))
    m.angles.pop()
    # Office rows on the north wing, rear and recessed link.
    for a, b, n in [
        ((31.21, 20.71), (31.26, 38.5), 7),
        ((33.14, 38.88), (33.14, 53.54), 5),
        ((32.842, 53.667), (16.17, 53.667), 6),
        ((0.944, 53.47), (0.944, 37.96), 6),
        ((15.946, 36.957), (15.946, 20.887), 7),
        ((1.023, 37.69), (15.523, 37.169), 5),
    ]:
        w = frame(m, a, b)
        for k, z in enumerate((7.316, 11.521, 15.67, 19.354, 23.371)):
            if k == 4 and (a[0] > 31 or a[1] > 53 or a[0] < 1):
                continue
            for x in np.linspace(1.421 - w * 0.5, w * 0.5 - 1.421, n):
                win(m, x, z, 1.226, 1.655, 1, 1, TEAL, 0.129)
        trim(m, 0, 0.261, 20.984, w, 0.441, TEAL, 0.382)
        m.angles.pop()
    # Shrub beds and hoops along the south pavement.
    for x in [16.33, 27.939]:
        m.box(x, -0.131, 5.451, 3.652, 0.843, 0.975, (116, 96, 80), "brick")
        for j in range(7):
            m.box(
                x + (j - 3) * 0.496,
                -0.133,
                6.269,
                0.542,
                0.813,
                0.736 + 0.06 * (j % 3),
                (67, 90, 50),
                "paint",
            )
    for x in [21.35, 22.313, 23.276]:
        for y in [-1.619, -0.712]:
            rod(m, (x, y, 5.773), (x, y, 6.945), 0.039, INK)
        rod(m, (x, -1.619, 6.945), (x, -0.712, 6.945), 0.039, INK)


def build(m, key):
    s = STUDY[key]
    n = s["record"]
    ring = np.asarray(s["outline"])
    if n == 4493:
        frame(m, ring[1], ring[2])
        store(m)
    else:
        x, y = (-1549, 1497) if n == 4589 else (-1603, 1502)
        m.angles.append((0, x, y))
        shape = sh.Polygon(np.asarray(s.get("solid_ring", ring)) - [x, y])
        (orchard if n == 4589 else point)(m, shape, ring - [x, y])
    m.angles.pop()
