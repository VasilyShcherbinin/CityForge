"""Wyndham Court. Local XY in metres and elevations in ODN. See wyndham.json."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swift import DARK, WHITE
from precinct_gallery import sign
from precinct_north import frame, rod

STUDY = json.loads(Path("studies/city-pass/wyndham.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


BOARD = (172, 171, 161)
PALE = (203, 202, 192)
SHADE = (135, 134, 126)
GLASS = (60, 78, 90)
BLUE = (22, 113, 179)
BASE = 10.54
STEP = 2.712
# East end, north-east and north-west ends, western corner and inner return.
# Each paired core runs up to its own survey head, not a uniform roof datum.
CORES = [
    (-1465.2, 1382.4, -1456.7, 1385.8, "E", 34.56),
    (-1465.4, 1446.5, -1455.7, 1450.1, "E", 34.9),
    (-1544.1, 1447.7, -1540.5, 1457.3, "N", 34.56),
    (-1551.2, 1406.2, -1545.1, 1409.5, "W", 34.46),
    (-1503.3, 1399.2, -1499.4, 1409.1, "S", 34.44),
]
TENANTS = sh.union_all(
    [sh.box(-1553, 1440, -1540.8, 1458), sh.box(-1523.6, 1444.8, -1517, 1458)]
)


def blockers():
    # Concrete podium edge and the sloped access return inside the open court.
    return [
        (x, y, 0.38) for x in np.arange(-1550, -1493, 0.54) for y in [1388.23, 1393.32]
    ] + [(x, y, 0.25) for x in np.arange(-1492, -1476.3, 0.4) for y in (1430.8, 1434.8)]


def shell(m, p, z, t):
    for part in sh.get_parts(p):
        for a, b in pairwise(sh.orient_polygons(part).exterior.coords):
            m.poly([(*a, z), (*b, z), (*b, t), (*a, t)], BOARD, "stone")
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(p)):
        points = list(sh.orient_polygons(tri).exterior.coords)[:-1]
        m.poly([(*a, t) for a in points], (110, 112, 110), "plain")
        if z == BASE:
            m.poly([(*a, z) for a in points[::-1]], SHADE, "stone")


def cores(m):
    for x, y, a, b, side, top in CORES:
        cx, cy = (x + a) / 2, (y + b) / 2
        m.box(cx, cy, 24, a - x, b - y, 7.6, BOARD, "stone")
        m.box(cx, cy, 31.39, a - x + 0.09, b - y + 0.09, 0.21, SHADE, "stone")
        if side == "W":
            a = x + 3.95
        if side == "N":
            y = b - 3.94
        if side == "E":
            x = a - 3.85
        if side == "S":
            b = y + 3.93
        cx, cy = (x + a) / 2, (y + b) / 2
        m.box(cx, cy, 31.55, a - x, b - y, top - 31.55, BOARD, "stone")
        for z in (27.72, 29.58, top - 0.24):
            m.box(cx, cy, z, a - x + 0.055, b - y + 0.055, 0.084, SHADE, "stone")
        for j in range(4):
            m.box(cx, y - 0.031, 32 + 0.147 * j, 1.43, 0.07, 0.093, DARK, "paint")


def pane(m, x, d, z, w, h, c, role="paint"):
    a = x - w * 0.5
    b = x + w * 0.5
    m.poly([(a, -d, z), (b, -d, z), (b, -d, z + h), (a, -d, z + h)], c, role)


def terrace(m, a, b, left, right, upper, idx):
    # Adjacent balcony corners meet on their mitres, including the splayed ends.
    w = frame(m, a, b)

    def band(d0, d1, z, h, c):
        u, v = w / 2, w / 2
        quad = [
            (-u - left * d1, -d1),
            (v + right * d1, -d1),
            (v + right * d0, -d0),
            (-u - left * d0, -d0),
        ]
        m.poly([(*p, z) for p in quad[::-1]], SHADE, "stone")
        m.poly([(*p, z + h) for p in quad], c, "stone")
        for i, j in pairwise(quad + [quad[0]]):
            m.poly([(*i, z), (*j, z), (*j, z + h), (*i, z + h)], c, "stone")

    n = max(1, round(w / 5.822))
    pitch = w / n
    u = (b - a) / w
    for i in range(n):
        x = (i + 0.5) * pitch - w / 2
        pos = (a + b) / 2 + x * u
        high = upper.contains(sh.Point(pos + np.array([-u[1], u[0]]) * 0.6))
        if w > 2.9:
            pt = pos + np.array([-u[1], u[0]]) * 1.4
            if (
                not TENANTS.intersects(sh.Point(pt).buffer(1.05))
                and not (-1541 < pt[0] < -1491 and pt[1] > 1455)
                and not (pt[0] < -1551 and 1417 < pt[1] < 1440)
            ):
                m.box(x, 1.4, 2.45, 0.589, 1.26, BASE - 2.45, BOARD, "stone")
                m.box(x, 1.4, 10.034, 0.76, 2.264, 0.506, PALE, "stone")
        if w < 2:
            continue
        last = 5 if high else 4
        for j in range(last + 1):
            z = BASE + j * STEP
            if j == 0 and pos[1] > 1456:
                m.box(x, -0.131, z + 1.028, pitch - 0.132, 0.361, 1.298, DARK, "plain")
                m.box(x, -0.378, z + 1.021, pitch - 0.112, 0.164, 0.116, BOARD, "stone")
                continue
            enclosed = j == 5 or (j == 3 and not high)
            d = 0.235 if not enclosed else 1.164
            h = 1.1 if j == 0 else 1.373
            span = pitch * (0.65 if j == 0 else 0.936)
            sill = z + (1.1 if j == 0 else 0.862)
            if enclosed:
                m.box(x, -0.565, z + 0.948, pitch - 0.035, 1.173, 1.7, PALE, "stone")
            if not enclosed:
                m.box(
                    x,
                    0.044,
                    sill - 0.094,
                    span + 0.142,
                    0.55,
                    h + 0.189,
                    SHADE,
                    "stone",
                )
            pane(m, x, d + 0.022, sill - 0.069, span + 0.111, h + 0.141, WHITE)
            count = max(2, round(span / 1.15))
            for col in range(count):
                cx = x + (col - (count - 1) / 2) * span / count
                color = [
                    GLASS,
                    (80, 94, 101),
                    (52, 67, 79),
                    (99, 106, 107),
                    (62, 73, 82),
                ][(idx + i + j * 3 + col * 2) % 5]
                pane(m, cx, d + 0.034, sill, span / count - 0.073, h, color, "glass")
                if col == 1:
                    pane(
                        m,
                        cx,
                        d + 0.048,
                        sill + 0.682 * h,
                        span / count - 0.067,
                        0.051,
                        WHITE,
                    )
            if j >= 2 and j % 2 == 0:
                for k in (-1, 0, 1):
                    m.box(
                        x + pitch * k / 3,
                        -1.441,
                        z + 0.413,
                        0.083,
                        0.084,
                        0.551,
                        PALE,
                        "paint",
                    )
            if j == 3 or j == 5:
                m.box(
                    x - pitch * 0.46, -0.631, z + 0.06, 0.151, 1.39, 2.49, PALE, "stone"
                )
            if j == last:
                m.box(x, -0.581, z + STEP - 0.106, pitch, 1.577, 0.158, SHADE, "stone")
        if i % 2 == 1 or pos[1] > 1456:
            pipe = x + pitch * 0.47
            rod(m, (pipe, -0.498, 10.946), (pipe, -0.498, 15.82), 0.057, PALE)
            rod(m, (pipe, -0.498, 10.946), (pipe, 0.183, 10.692), 0.057, PALE)
        if high:
            t = BASE + 6 * STEP
            rod(m, (x, 0.281, t), (x, 0.281, t + 0.754), 0.032, DARK)
            for dz in (0.41, 0.749):
                rod(
                    m,
                    (x - 0.5 * pitch, 0.281, t + dz),
                    (x + 0.5 * pitch, 0.281, t + dz),
                    0.025,
                    DARK,
                )
    for j in range(2, 6):
        if j == 5 and not upper.contains(
            sh.Point((a + b) / 2 + np.array([-u[1], u[0]]) * 0.6)
        ):
            continue
        z = BASE + j * STEP
        d = 1.55 if j % 2 == 0 else 1.377
        band(-0.26, d, z - 0.19, 0.22, BOARD)
        band(d - 0.155, d, z + 0.03, 0.428 if j % 2 == 0 else 0.975, PALE)
        if j % 2 == 0:
            band(d - 0.128, d, z + 0.943, 0.111, PALE)
    m.angles.pop()


def slope(m, x, y, w, d, z, t, h):
    p = [
        (x, y - d * 0.5, z),
        (x + w, y - d * 0.5, t),
        (x + w, y + d * 0.5, t),
        (x, y + d * 0.5, z),
    ]
    m.poly(p, PALE, "stone")
    for (a, b, u), (c, e, v) in pairwise(p + [p[0]]):
        m.poly([(a, b, u - h), (c, e, v - h), (c, e, v), (a, b, u)], BOARD, "stone")
    m.poly([(a, b, u - h) for a, b, u in p[::-1]], SHADE, "stone")


def entry(m, x, y, z):
    m.box(x, y + 0.55, z, 4, 1.1, 2.4, BOARD, "stone")
    m.box(x, y - 0.04, z, 2.2, 0.1, 2.32, BLUE, "paint")
    for dx in (-0.53, 0.53):
        for base, h in ((0.18, 0.56), (0.86, 1.3)):
            m.box(x + dx, y - 0.111, z + base, 0.82, 0.048, h, GLASS, "glass")
        m.box(x + 0.25 * dx, y - 0.147, z + 0.906, 0.045, 0.064, 0.333, PALE, "paint")
    m.box(x - 1.39, y - 0.043, z + 0.898, 0.28, 0.12, 0.59, SHADE, "paint")
    for j in range(6):
        m.box(
            x - 1.39,
            y - 0.11,
            z + 0.951 + 0.069 * j,
            0.164,
            0.018,
            0.024,
            DARK,
            "plain",
        )
    sign(m, "WYNDHAM COURT", x - 1.53, -y + 0.05, z + 0.788, 0.838, 0.112, DARK)


def parade(m, a, b, colors):
    # Varied fascias over a glazed stall, single-leaf entry and occasional
    # lowered shutter. Leave the separate tenants and service lane untouched.
    w = frame(m, a, b)
    bay = w / len(colors)
    m.box(0, 3.29, 4.19, w, 6.52, 6.35, SHADE, "stone")
    for i, color in enumerate(colors):
        x = -w / 2 + (i + 0.5) * bay
        m.box(x, -0.041, 9.95, bay - 0.09, 0.169, 0.56, color, "paint")
        m.box(x, -0.071, 6.63, bay - 0.2, 0.237, 3.252, GLASS, "glass")
        if color == DARK:
            for j in range(25):
                m.box(
                    x,
                    -0.19,
                    6.63 + 0.13 * j,
                    bay - 0.264,
                    0.09,
                    0.119,
                    (62, 65, 67),
                    "paint",
                )
        else:
            for k in (-0.478, -0.276, 0.103, 0.478):
                m.box(x + k * bay, -0.207, 6.63, 0.092, 0.123, 3.328, WHITE, "paint")
            m.box(x, -0.208, 9.463, bay - 0.112, 0.133, 0.077, WHITE, "paint")
            m.box(x - bay * 0.32, -0.254, 8.932, 0.042, 0.058, 0.346, PALE, "paint")
    m.angles.pop()


def podium(m):
    # Carry over commercial._court's raised platform, ramp and door clearances.
    # Slightly inset the north-west edges to clear both full-depth shop footprints.
    m.box(-1521.575, 1426, 2.99, 38.35, 37.6, 5.12, BOARD, "stone")
    m.box(-1497.45, 1432.8, 2.99, 10.1, 6.4, 5.12, BOARD, "stone")
    for y, d, h in [(1432.8, 4, 0), (1430.8, 0.16, 0.86), (1434.8, 0.16, 0.86)]:
        slope(m, -1492.4, y, 16, d, 8.11 + h, 6.03 + h, 0.2 + h)
    entry(m, -1537, 1443.678, 8.11)
    for x, y in [(-1524, 1432), (-1513, 1414)]:
        m.box(x, y, 8.03, 5.25, 2.24, 0.681, BOARD, "stone")
        m.box(x, y, 8.693, 4.93, 1.91, 0.073, (68, 55, 44), "plain")
        for i in range(6):
            shrub(
                m,
                x - 2 + i * 0.806,
                -y,
                8.743,
                0.682 + 0.065 * (i % 3),
                0.716 + 0.132 * (i % 4),
            )
    parade(m, (-1523.68, 1457.03), (-1540.77, 1457.133), [DARK, WHITE, (169, 46, 43)])
    parade(
        m,
        (-1491.9, 1456.81),
        (-1516.866, 1456.98),
        [(99, 111, 116), (168, 123, 55), (49, 131, 173), (190, 159, 74)],
    )
    parade(
        m,
        (-1552.742, 1439.896),
        (-1553.018, 1417.516),
        [(96, 89, 76), (139, 48, 43), WHITE, DARK],
    )
    # Garage retaining wall and stepped pedestrian approach on Blechynden Terrace.
    m.box(-1522.4, 1393, 2.49, 55.2, 4.48, 3.55, SHADE, "stone")
    for a, b in [(-1550, -1515.9), (-1512.9, -1504.1), (-1501.1, -1494.8)]:
        m.box((a + b) / 2, 1389.54, 2.49, b - a, 2.74, 2.884, BOARD, "stone")
        m.box((a + b) / 2, 1390.735, 5.34, b - a, 0.314, 0.938, PALE, "stone")
        m.box((a + b) / 2, 1390.739, 6.427, b - a, 0.308, 0.442, PALE, "stone")
        for i in np.linspace(a + 0.12, b - 0.12, round((b - a) / 3) + 1):
            m.box(i, 1390.732, 6.266, 0.126, 0.194, 0.202, BOARD, "stone")
    for x in (-1514.4, -1502.6):
        for i in range(9):
            m.box(
                x,
                1388.293 + 0.292 * i,
                2.399,
                2.989,
                0.292,
                2.065 + 0.175 * i,
                BOARD,
                "stone",
            )
        for dx in (-1.408, 1.408):
            rod(m, (x + dx, 1388.26, 5.44), (x + dx, 1390.79, 6.938), 0.043, DARK)
            for y, z in [(1388.311, 5.457), (1390.662, 6.858)]:
                rod(m, (x + dx, y, z - 0.95), (x + dx, y, z), 0.037, DARK)
    m.box(-1501.9, 1397.65, 2.46, 5.08, 5.88, 8.08, BOARD, "stone")
    entry(m, -1501.9, 1394.653, 6.04)
    m.box(-1501.9, 1394.97, 5.822, 4.63, 1.01, 0.218, PALE, "stone")
    # Set the narrow eastern stair enclosure back from the tall exposed piers.
    m.box(-1460.5, 1385.4, 2.63, 6.81, 5.55, 7.91, BOARD, "stone")
    entry(m, -1460.5, 1381.6, 4.836)


def build(m, key):
    p = sh.Polygon(outlines()[key])
    upper = sh.union_all(
        [
            sh.box(-1544.22, 1391, -1503.44, 1412),
            sh.box(-1556, 1406.24, -1537, 1446.84),
            sh.box(-1544.24, 1440, -1464.41, 1460),
            sh.box(-1470, 1385.22, -1450, 1448.6),
        ]
    )
    shell(m, p, BASE, BASE + STEP * 5)
    shell(m, p.intersection(upper), BASE + STEP * 5, BASE + STEP * 6)
    cores(m)
    podium(m)
    # Split the fa?ade at the actual level breaks, keeping the full outline on the shell.
    q = np.array(p.simplify(0.24).exterior.coords)[:-1]
    tangents = np.roll(q, -1, axis=0) - q
    tangents /= np.linalg.norm(tangents, axis=1)[:, None]

    def mitre(i):
        (a, b), (c, d) = tangents[i - 1], tangents[i % len(q)]
        return (a * d - b * c) / (1 + a * c + b * d)

    for i, (a, b) in enumerate(pairwise([*q, q[0]])):
        line = sh.LineString([a, b])
        cuts = sh.get_parts(line.intersection(upper.boundary))
        marks = [
            line.project(t)
            for t in cuts
            if t.geom_type == "Point" and 0.39 < line.project(t) < line.length - 0.39
        ]
        points = [
            a,
            *[np.array(line.interpolate(t).coords[0]) for t in sorted(set(marks))],
            b,
        ]
        for j, (u, v) in enumerate(pairwise(points)):
            terrace(
                m,
                u,
                v,
                mitre(i) if j == 0 else 0,
                mitre(i + 1) if j == len(points) - 2 else 0,
                upper,
                i,
            )
