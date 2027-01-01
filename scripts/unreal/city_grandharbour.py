"""Grand Harbour, West Quay Road. Dimensions in metres ODN from the 2024 EA flight."""

import json
import math
from itertools import pairwise

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

KEYS = REPLACE = {"way/30063400"}
STONE = (178, 155, 130)
TOP = (126, 125, 117)
BAND = (62, 53, 49)
TRIM = (207, 205, 190)
IRON = (73, 81, 82)
GLASS = (56, 83, 94)
ORIGIN = (-1213, 466)
AXIS = 0.648
APEX = (-22.4, -19.0)
GROUND = 3.48


def front(m):
    # The glazed triangular face is inclined in both survey axes. Its sill
    # follows the long straight boundary by the lawn. A second skin inside
    # the reveal gives the lobby doors and glazing actual depth.
    m.angles.append((-0.707, *APEX))
    tip = np.array([0, 0, 32.88])

    def point(x, y):
        return tip * y + (1 - y) * np.array([x, -13.509, GROUND])

    rows = 11
    for j in range(rows):
        a = j / rows
        b = (j + 1) / rows
        for l in range(18):
            x = -13.55 + 27.1 * l / 18
            u = x + 27.1 / 18
            q = [point(x, a), point(u, a), point(u, b)]
            if j + 1 < rows:
                q.append(point(x, b))
            m.poly(
                q,
                (74 + j * 3, 116 + j * 3 + (l % 4) * 4, 135 + j * 3 + (l % 4) * 4),
                "glass",
            )
        beam(m, point(-13.55, a), point(13.55, a), 0.047, IRON)
    for j, x in enumerate(np.linspace(-13.55, 13.55, 19)):
        beam(
            m,
            point(x, 0),
            tip,
            0.104 if j in (0, 18) else 0.046,
            IRON if j % 3 else TRIM,
        )
    for s in (-1, 1):
        a = point(s * 13.55, 0)
        m.poly([a, tip, (0, 0, GROUND)], GLASS, "glass")
        # Narrow infill between the stepped end and the sloping glass.
        for f in (0.24, 0.49, 0.74):
            beam(
                m,
                point(s * 13.55, f),
                [a[0] * (1 - f), a[1] * (1 - f), GROUND],
                0.061,
                IRON,
            )
    # Small pointed garden entrance and slim outer rail.
    m.box(1.36, -13.671, 3.291, 4.45, 0.363, 2.73, BAND)
    opening(m, 1.36, 13.858, 3.579, 4.281, 2.458, 4, 1, TRIM, GLASS)
    m.poly(
        [(-0.925, -13.97, 5.978), (3.645, -13.97, 5.978), (1.36, -13.97, 9.021)],
        GLASS,
        "glass",
    )
    for s in (-1, 1):
        a = (1.36 + s * 3.088, -14.031, 3.389)
        b = (1.36, -14.031, 9.19)
        beam(m, a, b, 0.148, TRIM)
        m.poly([a, b, (1.36, -10.752, 9.19)], IRON, "paint")
        for x in np.linspace(3.926, 14.321, 8):
            m.pole(1.36 + s * x, -15.526, 0.034, 3.124, 4.404, IRON, 6)
        for z in (3.686, 4.393):
            beam(
                m,
                (1.36 + s * 3.926, -15.526, z),
                (1.36 + s * 14.321, -15.526, z),
                0.032,
                IRON,
            )
    m.angles.pop()


def rooms(m, x0, x1, y, z0, n):
    count = max(1, round((x1 - x0) / 3.61))
    w = (x1 - x0) / count
    for j in range(n):
        z = z0 + 3.026 * j
        m.box((x0 + x1) / 2, y - 0.096, z - 0.086, x1 - x0, 0.251, 0.608, BAND, "paint")
        for i in range(count):
            x = x0 + (i + 0.5) * w
            opening(m, x, 0.134 - y, z + 0.657, w * 0.798, 1.878, 2, 1, IRON, GLASS)


def terrace(m, inner):
    # From the crest down to the circular corner. Build in a local frame
    # facing the lawn. The two wings turn through ninety degrees.
    for i in range(5):
        z = 11.358 + i * 3.027
        y = -19.126 + i * 2.462
        m.box(0, y + 1.494, z, 14.58, 3.075, 3.041, STONE, "ashlar")
        rooms(m, -7.25, 7.25, y - 0.038, z, 1)
        m.box(0, y - 1.189, z - 0.411, 14.742, 2.846, 0.434, BAND)
        for q in (-7.194, -3.613, 0, 3.613, 7.194):
            m.box(q, y - 1.299, z - 0.018, 0.209, 2.584, 1.063, STONE, "ashlar")
        for h in (0.109, 1.058):
            m.box(0, y - 2.553, z + h, 14.551, 0.077, 0.063, TRIM)
        for x in np.linspace(-7.11, 7.11, 67):
            m.box(x, y - 2.557, z + 0.169, 0.033, 0.043, 0.878, IRON)
    m.box(0, -10.118, 2.108, 14.56, 14.35, 9.263, STONE, "ashlar")
    opening(m, 0, 17.365, 4.1, 14.291, 6.308, 8, 2, IRON, GLASS)
    m.box(0, -1.854, 10.886, 14.535, 6.221, 15.636, STONE, "ashlar")
    for j in range(5):
        y = -19.124 + j * 2.462
        z = 11.358 + j * 3.027
        m.box(0, (y + 1.181) / 2, z, 14.513, 1.181 - y, 3.021, STONE, "ashlar")
        m.box(0, (y + 1.181) / 2, z + 2.948, 14.708, 1.216 - y, 0.106, TOP)
        for sign in (-1, 1):
            m.box(sign * 7.306, (y + 1.18) / 2, z - 0.107, 0.109, 1.19 - y, 0.534, BAND)

    # Glass returns terminate the guest strips one bay back from the steps.
    m.angles.append((inner * math.pi / 2, inner * 7.29, 0))
    opening(m, -10.09 * inner, 0.045, 3.405, 14.16, 7.446, 9, 2, IRON, GLASS)
    for j in range(5):
        y = -19.124 + j * 2.462
        z = 11.358 + j * 3.027
        opening(
            m, (y + 1.47) * inner, 0.073, z + 0.672, 2.686, 1.938, 2, 1, IRON, GLASS
        )
    m.angles.pop()


def conservatory(m):
    centre = np.array([-41.364, -9.785])
    rings = [(5.192, 2.146), (5.192, 8.019), (2.618, 12.599), (2.618, 15.667)]

    def pt(t, r, z):
        return (*(centre + r * np.array([math.cos(t), math.sin(t)])), z)

    for j in range(24):
        a, b = math.tau * j / 24, math.tau * (j + 1) / 24
        for (r, z), (R, Z) in pairwise(rings):
            m.poly(
                [pt(a, r, z), pt(b, r, z), pt(b, R, Z), pt(a, R, Z)],
                (74, 110, 121),
                "glass",
            )
            beam(m, pt(a, r, z), pt(a, R, Z), 0.063, TRIM)
            beam(m, pt(a, R, Z), pt(b, R, Z), 0.092, IRON)
        for r, z in ((5.209, 4.121), (5.209, 7.762), (3.908, 10.312)):
            beam(m, pt(a, r, z), pt(b, r, z), 0.065, TRIM)
    m.lathe(*centre, [(2.618, 15.667), (0.02, 15.785)], TOP, 24)


def hotel(m, plan):
    # The cadastral envelope also encloses the veranda and the sloping glass.
    # Its full-height extrusion would bury both the drum and the lobby returns.
    lobby = sh.union_all(
        [sh.box(-47, -47, -30.18, -3.4), sh.box(-30.21, -47, -7.71, -18.936)]
    )
    prism(m, plan.intersection(lobby), 1.906, 3.326, STONE, "ashlar", roof=TOP)
    prism(m, plan.difference(lobby), 1.906, 12.242, STONE, "ashlar", roof=TOP)
    # Main guest ranges and the lower ballroom and service wings.
    bodies = [
        (-18.43, 6.28, -1.119, 28.99, 23.54),
        (-18.43, 28.99, -1.119, 33.45, 20.52),
        (-18.43, 33.45, -1.119, 43, 17.554),
        (-30.21, -19.04, -3.705, 6.28, 26.638),
        (-3.705, -10.174, 18.569, 6.28, 23.429),
        (18.569, -10.174, 30.21, 6.28, 20.487),
        (30.21, -10.174, 36.818, 6.28, 17.414),
        (36.818, -10.174, 46, 6.28, 14.431),
    ]
    for x, y, r, t, h in bodies:
        body = plan.intersection(sh.box(x, y, r, t))
        if x == -30.21:
            body = body.intersection(
                sh.Polygon(
                    [
                        (-32, -20),
                        (-10.919, -20),
                        (-3.684, -10.587),
                        (-3.68, 7),
                        (-32, 7),
                    ]
                )
            )
        prism(m, body, 12.195, h, STONE, "ashlar", roof=TOP)
    m.box(11.377, 24.321, 12.199, 12.974, 21.346, 1.908, IRON, "paint")
    m.box(-4.142, 1.403, 26.471, 10.086, 6.994, 3.91, TOP)
    m.box(-8.202, 2.143, 26.652, 9.121, 5.316, 0.882, IRON)
    m.box(-26.178, -5.884, 26.599, 3.701, 4.308, 3.22, STONE)
    m.lathe(
        44.832,
        0.647,
        [
            (6.43, 2.116),
            (6.43, 11.536),
            (5.542, 11.562),
            (3.702, 15.42),
            (0.01, 16.526),
        ],
        TOP,
        12,
    )
    for x0, x1, n in ((-3.621, 18.287, 4), (18.661, 29.915, 3), (30.651, 35.885, 2)):
        rooms(m, x0, x1, -10.183, 11.367, n)
    m.angles.append((-math.pi / 2, -18.374, 0))
    rooms(m, -28.841, -6.45, 0, 11.379, 4)
    rooms(m, -33.104, -29.164, 0, 11.379, 3)
    m.angles.pop()
    m.angles.append((math.pi / 2, -1.101, 0))
    rooms(m, 6.478, 28.931, 0, 12.449, 3)
    m.angles.pop()
    m.angles.append((math.pi, -8.77, 41.58))
    rooms(m, -7.051, 9.257, 0, 5.42, 4)
    m.angles.pop()
    # Guest terraces. The exposed flank of each stair has a continuous band.
    m.angles.append((-math.pi / 2, -22.51, -11.367))
    terrace(m, 1)
    m.angles.pop()
    m.angles.append((0, -15.02, -19.07))
    terrace(m, -1)
    m.angles.pop()
    conservatory(m)
    front(m)


def blockers():
    return [
        [-1213.31 + x, 410.02 - 0.053 * x, 0.226]
        for x in np.linspace(-2.362, 2.362, 15)
    ]


def build(m, key):
    data = json.loads(REPORT.read_bytes())
    row = next(r for r in data["extension"] + data["buildings"] if r["id"] == key)
    u = np.array([math.cos(AXIS), math.sin(AXIS)])
    v = np.array([-u[1], u[0]])
    plan = sh.Polygon((np.array(row["outline"][0]) - ORIGIN) @ np.stack((u, v)).T)
    site = Site(*ORIGIN, 0, AXIS)
    hotel(site, plan)
    lawn = Site(-1213.31, 410.02, 3.41, -0.053)
    lawn.box(0, 0, -0.345, 4.972, 0.427, 1.596, (97, 100, 94))
    lawn.box(0, -0.046, -0.318, 2.481, 0.501, 2.827, (166, 13, 29))
    for text, w, z in [
        ("LEONARDO", 2.384, 1.711),
        ("ROYAL", 1.602, 1.25),
        ("Hotel", 0.913, 0.824),
    ]:
        logo(lawn, text, 0, 0.335, z, w, 0.396, (245, 246, 243), None)
    for role, parts in lawn.parts.items():
        m.parts[role].extend(parts)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
