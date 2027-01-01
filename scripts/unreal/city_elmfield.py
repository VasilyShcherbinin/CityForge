"""Elmfield's two half-timbered accommodation wings off Millbrook Road East."""

import json
from pathlib import Path
import math
import numpy as np
import shapely as sh
from city_point import plain
from precinct_north import frame, rod
from port_canal import trim
from west_high import win


SITES = json.loads(Path("studies/city-pass/elmfield.json").read_bytes())
KEYS = REPLACE = set(SITES)
PALE = (201, 198, 185)
TIMBER = (52, 44, 41)
BRICK = (145, 85, 58)
STONE = (163, 151, 137)
GREY = (82, 83, 81)
SLATE = (109, 83, 70)
SLATE2 = (107, 106, 92)


def brace(m, x1, z1, x2, z2, d=0.153, w=0.123):
    vec = np.array([x2 - x1, z2 - z1])
    off = vec[::-1] * [-0.5, 0.5] * w / np.linalg.norm(vec)
    m.poly(
        [
            (x + side * off[0], -d, z + side * off[1])
            for x, z, side in [(x1, z1, -1), (x2, z2, -1), (x2, z2, 1), (x1, z1, 1)]
        ],
        TIMBER,
        "paint",
    )


def window(m, x, z, w=1.87, d=0.216):
    win(m, x, z, w, 1.534, max(2, round(w / 0.451)), 1, PALE, d, (76, 86, 89))
    for h in [0.52, 1.071]:
        trim(m, x, d + 0.039, z + h, w, 0.034, PALE, 0.043)
    trim(m, x, d + 0.146, z - 0.093, w + 0.164, 0.12, STONE, 0.212, "stone")


def porch(m, x, z):
    trim(m, x, 0.285, z - 0.355, 3.388, 4.517, PALE, 0.407, "ashlar")
    trim(m, x, 0.344, z + 4.046, 3.599, 0.264, STONE, 0.392, "stone")
    trim(m, x, 0.342, z + 0.031, 1.844, 2.654, TIMBER, 0.396)
    win(m, x, z + 0.477, 1.539, 1.663, 2, 1, TIMBER, 0.401)
    angles = np.linspace(0, np.pi, 15)

    def arc(t, r):
        return (x + r * math.cos(t), -0.412, z + 2.681 + r * math.sin(t))

    for a, b in zip(angles[:-1], angles[1:]):
        m.poly([arc(a, 0), arc(a, 0.926), arc(b, 0.926)], TIMBER, "glass")
        m.poly(
            [arc(a, 0.926), arc(a, 1.171), arc(b, 1.171), arc(b, 0.926)], STONE, "stone"
        )
    for a in angles[::2]:
        brace(
            m,
            x,
            z + 2.681,
            x + 0.926 * math.cos(a),
            z + 2.681 + 0.926 * math.sin(a),
            0.431,
            0.064,
        )
    for s in [-1, 1]:
        trim(m, x + s * 1.044, 0.411, z - 0.272, 0.24, 2.991, STONE, 0.498, "stone")


def timber(m, x, z, w, height, panes):
    trim(m, x, 0.081, z, w, height, PALE, 0.183)
    for u in np.linspace(x - w / 2, x + w / 2, panes + 1):
        trim(m, u, 0.145, z, 0.113, height, TIMBER, 0.136)
    for h in [0, height - 0.136, 1.168]:
        trim(m, x, 0.163, z + h, w + 0.099, 0.137, TIMBER, 0.163)


def gabled(m, x, g, w=4.83):
    z = g + 9.441
    trim(m, x, 0.773, g - 0.42, w, 9.932, BRICK, 1.013, "brick")
    for k in (0, 1, 2):
        win(
            m,
            x,
            g + 0.994 + k * 3.074,
            w - 0.699,
            1.605,
            7,
            3,
            PALE,
            0.981,
            (72, 88, 96),
        )
    trim(m, x, 0.815, g + 2.893, w, 6.669, PALE, 0.329)
    for k in range(5):
        u = x + w * (k * 0.25 - 0.5)
        trim(m, u, 0.857, g + 2.894, 0.145, 6.677, TIMBER, 0.174)
        if k < 4:
            for s in [-1, 1]:
                brace(
                    m,
                    u,
                    g + 3.388 + s * 0.393,
                    u + w * 0.25,
                    g + 3.388 - s * 0.393,
                    0.933,
                    0.092,
                )
    for h in (2.892, 3.867, 5.633, 6.222, 8.927, 9.378):
        trim(m, x, 0.915, g + h, w + 0.119, 0.145, TIMBER, 0.142)
    e = z + 2.296
    m.poly([(x - w / 2, -0.81, z), (x + w / 2, -0.81, z), (x, -0.81, e)], PALE, "paint")
    for k in range(-2, 3):
        u = k * w / 6
        trim(m, x + u, 0.91, z, 0.129, (1 - abs(k) / 3) * 2.296, TIMBER, 0.168)
    for s in [-1, 1]:
        edge = x + s * (w / 2 + 0.17)
        brace(m, edge, z - 0.137, x, e + 0.052, 0.984, 0.166)
        pts = [
            (edge, -0.976, z - 0.086),
            (x, -0.976, e + 0.057),
            (x, 3.81, e + 0.057),
            (edge, 3.81, z - 0.086),
        ]
        m.poly(pts if s < 0 else pts[::-1], SLATE, "tile")


def front(m, width, g, entrance=False):
    # Local x increases towards the cross wing. The courtyard side mirrors it.
    direction = 1 if entrance else -1
    mid = width * 0.5
    left = -mid
    trim(m, 0, 0.052, g - 1.62, width, 1.812, PALE, 0.135, "stone")
    trim(m, 0, 0.071, g + 2.858, width, 0.131, TIMBER, 0.133)
    trim(m, 0, 0.098, g + 6.061, width, 0.154, TIMBER, 0.158)
    timber(m, 0, g + 6.148, width, 3.517, 25)
    trim(m, 0, 0.342, g + 9.614, width + 0.232, 0.173, TIMBER, 0.471)
    m.angles.append((0, direction * (8.249 - mid), 0))
    gabled(m, 0, g)
    m.angles.pop()
    for t, w in [
        (3.022, 2.539),
        (13.661, 2.318),
        (17.49, 1.387),
        (20.207, 1.361),
        (23.836, 2.216),
    ]:
        x = direction * (left + t)
        for k in range(3):
            if k == 0 and t > width - 5.2:
                continue
            if k == 1 and t > width - 5.2:
                x = direction * (mid - 1.981)
            window(
                m,
                x,
                g
                + 0.881
                + (
                    3.536
                    if k == 1 and t > width - 5.2
                    else 3.123
                    if k == 1
                    else 6.317
                    if k == 2
                    else 0
                ),
                w,
            )
        for s in (-1, 1):
            brace(m, x, g + 7.27, x + s * 0.856, g + 6.277, 0.173, 0.112)
    for t in (5.533, 10.976, width - 3.673):
        x = direction * (left + t)
        rod(m, (x, -0.205, g - 0.312), (x, -0.205, g + 9.725), 0.071, TIMBER)
    if entrance:
        porch(m, mid - 1.981, g)
    for x in np.linspace(-mid + 3.2, mid - 3.2, 8):
        win(m, x, g + 11.7, 1.6 if x < 0 else 1.318, 0.788, 3, 1, PALE, -2.831)


def end(m, w, g, stack):
    trim(m, 0, 0.049, g - 1.55, w, 1.725, PALE, 0.137, "stone")
    timber(m, 0, g + 6.228, w, 3.418, round(w / 1.172))
    trim(m, 0, 0.064, g + 2.89, w, 0.135, TIMBER, 0.113)
    trim(m, 0, 0.395, g + 9.622, w + 0.413, 0.177, TIMBER, 0.514)
    if stack:
        x = w * 0.237
        timber(m, x, g + 2.97, w * 0.43, 6.583, 5)
        for h in (3.04, 6.213):
            trim(m, x, 0.156, g + h, 2.123, 0.943, BRICK, 0.098, "brick")
            for t in [-0.659, 0, 0.659]:
                trim(m, x + t, 0.193, g + h, 0.089, 0.965, TIMBER, 0.113)
    count = round(w / 5.643)
    for x in np.linspace(-w * 0.5 + w / (2 * count), w * 0.5 - w / (2 * count), count):
        for j in range(3):
            window(m, x, g + 0.962 + 3.145 * j, 2.21)
        for s in [-1, 1]:
            brace(m, x, g + 7.33, x + s * 0.965, g + 6.279, 0.199)


def hip(m, x0, x1, y0, y1, z, peak):
    # Pair of short hipped rooflets over each projecting return.
    a, b, c, d = [(x, y, z) for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
    h = min((y1 - y0) / 2 - 0.169, (x1 - x0) * 0.391)
    p = ((x0 + x1) * 0.5, y0 + h, peak)
    q = ((x0 + x1) * 0.5, y1 - h, peak)
    for loop in [[a, b, p], [b, c, q, p], [c, d, q], [d, a, p, q]]:
        m.poly(loop, SLATE, "tile")


def centre(m, ring):
    # The garden photo locates the freestanding stack against the south wall.
    # Two narrow, lower ranges join the side walls to the adjacent wings.
    o = ring[1]
    u = ring[2] - o
    u /= np.linalg.norm(u)
    p = (ring - o) @ np.stack([u, [-u[1], u[0]]]).T
    m.angles.append((math.atan2(u[1], u[0]), *o))
    shape = sh.Polygon(p)
    plain(m, shape, 9.682, lambda x, y: 18.541, BRICK, "brick")
    top = shape.buffer(-1.804, join_style="mitre")
    plain(m, top, 18.53, lambda x, y: 20.213, TIMBER)

    def roof(x, y):
        return 18.541 + 0.912 * shape.boundary.distance(sh.Point(x, y))

    for face in sh.get_parts(sh.constrained_delaunay_triangles(shape.difference(top))):
        m.poly(
            [
                (x, y, roof(x, y))
                for x, y in list(sh.orient_polygons(face).exterior.coords)[:3]
            ],
            SLATE,
            "tile",
        )
    for j in [0, 1, 2, 3]:
        w = frame(m, p[j], p[j + 1 if j < 3 else 0])
        timber(m, 0, 15.046, w, 3.419, 13)
        trim(m, 0, 0.084, 12.086, w, 0.152, PALE, 0.204, "stone")
        trim(m, 0, 0.213, 18.443, w + 0.352, 0.132, TIMBER, 0.297)
        for a in [-4.417, -2.251, 2.251, 4.417]:
            wide = 1.873 if abs(a) < 3 else 0.804
            window(m, a, 12.741, wide)
            window(m, a, 16.142, wide)
            if j != 0:
                window(m, a, 10.421, wide)
            brace(m, a, 16.162, a + 0.736, 15.169, 0.167)
        m.angles.pop()
    for y, yend in [(0, -2.71), (13.14, 15.736)]:
        w = frame(m, [-0.228, y], [-7.944, yend])
        m.box(0, 0, 9.841, w, 2.969, 4.213, BRICK, "brick")
        if y == 0:
            m.angles.append((math.pi, 0, 0))
        for x in [-1.714, 0, 1.714]:
            window(m, x, 11.937, 1.391, 1.594)
        if y == 0:
            m.angles.pop()
        for s in [-1, 1]:
            m.poly(
                [
                    (s * w / 2, -1.66, 14.02),
                    (s * w / 2, 1.66, 14.02),
                    (s * w / 2, 0, 15.397),
                ][::s],
                BRICK,
                "brick",
            )
            a = [
                (-w / 2, 1.66 * s, 14.053),
                (w / 2, 1.66 * s, 14.053),
                (w / 2, 0, 15.397),
                (-w / 2, 0, 15.397),
            ]
            m.poly(a if s < 0 else a[::-1], SLATE, "tile")
        m.angles.pop()
    m.box(6.248, -0.674, 9.769, 1.426, 1.518, 16.011, BRICK, "brick")
    for h, w in [
        (12.139, 1.763),
        (16.785, 1.564),
        (22.898, 1.722),
        (23.394, 1.695),
        (25.559, 1.79),
    ]:
        m.box(6.248, -0.674, h, w, w + 0.048, 0.224, (96, 67, 54), "brick")
    # Stone retaining wall to the lower level of the garden.
    m.box(-3.581, 5.743, 9.957, 0.324, 12.897, 2.217, PALE, "stone")
    m.box(-3.581, 5.743, 12.154, 0.397, 12.946, 0.148, GREY, "paint")
    # Pale lower wall in the garden photograph, ending at the access steps.
    trim(m, 6.225, 1.489, 10.241, 12.335, 1.864, PALE, 0.278, "stone")
    trim(m, 6.225, 1.534, 12.072, 12.481, 0.144, GREY, 0.378)
    for i in range(6):
        m.box(
            12.623 + i * 0.28,
            -0.877,
            10.381,
            0.29,
            1.171,
            1.73 - i * 0.222,
            STONE,
            "stone",
        )
    m.angles.pop()


def build(m, key):
    r = SITES[key]
    west = r["record"] == 4112
    ring = np.array(r["outline"])
    if r["record"] == 4151:
        return centre(m, ring)
    i = 8 if west else 5
    org = ring[i]
    u = ring[i + 1] - org
    u /= np.linalg.norm(u)
    t = np.stack([u, [-u[1], u[0]]])
    p = (ring - org) @ t.T
    m.angles.append((math.atan2(u[1], u[0]), *org))
    g = 10.94 if west else 11.37
    shape = sh.Polygon(p)
    plain(m, shape, g - 1.73, lambda x, y: g + 9.692, BRICK, "brick")
    a, b, c, d, e, f, k, l = [
        p[j] for j in ([8, 9, 0, 2, 3, 4, 6, 7] if west else [4, 6, 7, 9, 10, 0, 2, 3])
    ]
    for x, y, door in [(a, b, False), (c, d, True)]:
        w = frame(m, x, y)
        front(m, w, g, door)
        if not door:
            porch(m, -w / 2 + 1.926, g)
        m.angles.pop()
    for x, y, stack in [
        (b, c, False),
        (d, e, False),
        (e, f, True),
        (f, k, False),
        (k, l, True),
        (l, a, False),
    ]:
        w = frame(m, x, y)
        end(m, w, g, stack)
        m.angles.pop()
    # Use the survey's low tiled skirt, set-back flat top and split hips.
    h = g + 9.737
    x0 = f[0] - 0.293
    x1 = b[0] + 0.412
    y0 = -0.438
    y1 = c[1] + 0.528
    top = g + 13.151
    for xa, xb in [(x0, (x0 + e[0]) / 2), ((x0 + e[0]) / 2, e[0] + 0.273)]:
        hip(m, xa, xb, k[1] - 0.251, 2.931, h, g + 12.74)
        hip(m, xa, xb, 15.196, f[1] + 0.317, h, g + 12.421)
    m.box((x0 + x1) / 2, 9.26, h - 0.089, x1 - x0, 19.454, 0.112, TIMBER, "paint")
    box = [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)]
    raised = [
        (x0 + 2.195, 2.937, h + 1.628),
        (x1 - 3.286, 2.937, h + 1.628),
        (x1 - 3.286, y1 - 3.448, h + 1.628),
        (x0 + 2.195, y1 - 3.448, h + 1.628),
    ]
    for j in range(4):
        m.poly(
            [box[j - 1], box[j], raised[j], raised[j - 1]],
            SLATE if west else SLATE2,
            "tile",
        )
    high = sh.box(*raised[0][:2], *raised[2][:2])
    plain(m, high, h - 0.031, lambda x, y: top, (127, 72, 60), "tile")
    if west:
        m.box(19.766, 9.15, top - 0.047, 4.2, 3.136, 1.421, GREY, "paint")
    m.angles.pop()
