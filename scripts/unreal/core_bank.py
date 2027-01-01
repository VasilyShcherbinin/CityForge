"""St Michael's Street junction. Measured stepped volumes, heights in metres ODN."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from old_west import lights
from precinct_north import frame, rod
from west_bugle import door, zone

BANK = "way/183692908"
FISH = "way/183691889"
CORNER = "way/183691886"
RED_ROW = "way/183691884"
BUFF_ROW = "way/183691885"
KEYS = REPLACE = {BANK, FISH, CORNER, RED_ROW, BUFF_ROW}
STONE = (191, 171, 144)
PALE = (220, 206, 179)
EDGE = (161, 139, 110)
LIME = (224, 218, 203)
BUFF = (174, 137, 81)
RED = (148, 69, 48)
IRON = (39, 40, 38)
SHADE = (78, 69, 64)
INK = (44, 54, 56)


@lru_cache
def plans():
    return {
        a["id"]: np.array(a["outline"][0])
        for a in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if a["id"] in KEYS
    }


def strip(m, x, z, w, h, d=0.19, c=PALE):
    m.box(x, -d * 0.5, z, w, d + 0.02, h, c, "ashlar")


def round_light(m, x, z, w, spring, rise, d=0.18, c=PALE):
    r = w / 2
    lights(m, x, d, z, w, spring - z, 4, 5, IRON)
    arc = [
        (x + r * math.cos(t), -d, spring + rise * math.sin(t))
        for t in np.linspace(0, math.pi, 13)
    ]
    for a, b in pairwise(arc):
        m.poly([(x, -d, spring), a, b], INK, "glass")
        rod(m, a, b, 0.1, c, 5, "ashlar")
    for u in (-1, 1):
        m.box(x + u * (r + 0.024), -d, z, 0.149, 0.19, spring - z, c, "ashlar")
        m.box(x + u * r, -d, spring - 0.15, 0.328, 0.316, 0.155, c, "ashlar")
    for t in np.linspace(0.38, math.pi - 0.38, 6):
        rod(
            m,
            (x, -d - 0.035, spring),
            (x + r * math.cos(t), -d - 0.035, spring + rise * math.sin(t)),
            0.025,
            IRON,
            4,
        )
    strip(m, x, z - 0.135, w + 0.4, 0.144, d + 0.181, c)


def parapet(m, x, z, r):
    # Shallow segmental pediment and plain recessed attic light.
    strip(m, x, z, 2 * r, 0.99, 0.257, STONE)
    lights(m, x, 0.283, z + 0.07, r * 1.12, 0.89, 2, 2, EDGE)
    for s in [-1, 1]:
        strip(m, x + s * r * 0.87, z, 0.24, 1.11, 0.38)
    for a, b in pairwise(np.linspace(-1, 1, 13)):

        def point(u):
            return (x + u * r * 1.21, -0.386, z + 1.08 + 0.54 * (1 - u * u))

        m.poly(
            [
                (point(a)[0], -0.386, z + 1.02),
                (point(b)[0], -0.386, z + 1.02),
                point(b),
                point(a),
            ],
            STONE,
            "ashlar",
        )
        rod(m, point(a), point(b), 0.128, PALE, 6, "ashlar")


def bank_face(m, w, front):
    xs = [-3.37, 0, 3.37] if front else np.linspace(-w / 2 + 2, w / 2 - 2, 7)
    for z, h, d, c in [
        (7.1, 1.58, 0.162, STONE),
        (8.58, 0.149, 0.29, EDGE),
        (9.51, 0.232, 0.31, PALE),
        (14.61, 0.235, 0.227, STONE),
        (18.62, 0.169, 0.26, PALE),
        (18.95, 0.63, 0.27, EDGE),
        (19.57, 0.16, 0.43, STONE),
        (19.93, 0.245, 0.583, PALE),
        (20.17, 0.23, 0.657, STONE),
        (20.44, 1.06, 0.158, PALE),
        (21.52, 0.159, 0.267, STONE),
    ]:
        strip(m, 0, z, w + 0.161, h, d, c)
    for x in np.arange(-w * 0.5 + 0.15, w * 0.5, 0.395):
        strip(m, x, 19.7, 0.17, 0.246, 0.515, EDGE)
    for x in np.arange(-w * 0.5 + 0.25, w * 0.5, 0.596):
        # Pierced parapet shadows.
        rod(m, (x, -0.15, 21.036), (x, -0.19, 21.036), 0.196, EDGE, 10, "ashlar")
        rod(m, (x, -0.184, 21.036), (x, -0.204, 21.036), 0.128, SHADE, 10)
    for j, x in enumerate(xs):
        if not (front and j == 1):
            round_light(m, x, 9.82, 1.72, 13.35, 1.02, 0.233)
            strip(m, x, 15.23, 1.68, 2.99, 0.206, PALE)
            lights(m, x, 0.234, 15.38, 1.31, 2.52, 2, 3, EDGE)
            strip(m, x, 15.17, 1.96, 0.194, 0.353)
            strip(m, x, 18, 1.79, 0.176, 0.29, STONE)
            if j % 2 == 0:
                strip(m, x, 18.19, 1.94, 0.104, 0.363)
        if not front:
            if j in (1, 2, 3):
                parapet(m, x, 20.49, 0.97)
            if j in (0, 5):
                parapet(m, x, 20.49, 1.37)
        if front and j == 1:
            parapet(m, x, 20.49, 1.37)
    div = (
        [-4.97, -2.016, 2.016, 4.97]
        if front
        else [
            -w / 2 + 0.41,
            -w / 2 + 3.92,
            -w / 2 + 7.72,
            w / 2 - 7.72,
            w / 2 - 3.92,
            w / 2 - 0.41,
        ]
    )
    for x in div:
        for j in range(20):
            strip(
                m,
                x,
                9.71 + j * 0.455,
                0.796 if j % 2 else 0.928,
                0.432,
                0.366,
                STONE if j % 3 else PALE,
            )
        strip(m, x, 18.71, 0.968, 0.281, 0.46)
        strip(m, x, 20.28, 0.598, 1.34, 0.344)
    if not front:
        return
    round_light(m, 0, 7.99, 2.83, 13.57, 1.43, 0.337)
    for k in range(6):
        top = 7.99 - (5 - k) * 0.175
        depth = 0.802 + (5 - k) * 0.365
        m.box(
            0,
            -depth / 2,
            5.93,
            3.18,
            depth,
            top - 5.93,
            EDGE if k % 2 else STONE,
            "ashlar",
        )
    door(m, 0, 0.503, 8, 2.06, 2.81)
    for s in [-1, 1]:
        x = s * 1.838
        strip(m, x, 7.56, 1.12, 2.07, 0.79, STONE)
        rod(m, (x, -0.518, 9.56), (x, -0.518, 15.11), 0.338, PALE, 16, "ashlar")
        for z, width in [
            (9.54, 0.998),
            (9.72, 0.88),
            (14.62, 0.83),
            (14.88, 0.97),
            (15.13, 1.072),
        ]:
            m.box(x, -0.522, z, width, width, 0.208, PALE, "ashlar")
        # Raised scrolls flanking the shield. The fine civic heraldry is unresolved.
        for k in range(5):
            u = s * (0.763 + 0.132 * k)
            rod(
                m,
                (u, -0.56, 15.73),
                (u, -0.557, 18.12 - 0.21 * k),
                0.162,
                STONE,
                9,
                "ashlar",
            )
        for k in range(2):
            rod(
                m,
                (s * 0.91, -0.61, 17.46 + k * 0.35),
                (s * 0.91, -0.89, 17.46 + k * 0.35),
                0.214,
                PALE,
                10,
                "ashlar",
            )
    strip(m, 0, 15.33, 5.64, 0.25, 1.051, PALE)
    strip(m, 0, 15.58, 5.89, 0.181, 1.124, STONE)
    m.poly(
        [
            (-0.74, -0.83, 17.84),
            (-0.59, -0.83, 16.55),
            (0, -0.83, 16.06),
            (0.59, -0.83, 16.55),
            (0.74, -0.83, 17.84),
        ],
        PALE,
        "ashlar",
    )
    strip(m, 0, 17.88, 1.41, 0.187, 0.888)
    for x in [-0.49, 0, 0.49]:
        rod(m, (x, -0.78, 18.06), (x, -0.78, 18.33), 0.103, PALE)


def bank(m, poly):
    zone(m, poly, (-0.2, -0.1, 9.56, 11), 6.68, 14.91, 15.45, STONE, "ashlar", axis=1)
    zone(
        m, poly, (9.56, -0.1, 31.25, 10.9), 6.68, 19.94, 23.65, STONE, "ashlar", axis=1
    )
    # Hip behind the High Street parapet.
    m.box(33.95, 5.39, 6.68, 5.4, 10.78, 13.26, STONE, "ashlar")
    for a, b in pairwise([(31.25, 0), (36.65, 0), (36.65, 10.78), (31.25, 10.78)]):
        m.poly([(*a, 19.94), (*b, 19.94), (31.25, 5.39, 23.65)], SHADE, "tile")
    w = frame(m, (9.56, 0), (36.65, 0))
    bank_face(m, w, False)
    m.angles.pop()
    w = frame(m, (36.65, 0), (36.66, 10.78))
    bank_face(m, w, True)
    m.angles.pop()
    for x in [2.18, 5.12, 8.03]:
        lights(m, x, 0.089, 10.01, 1.23, 2.59, 3, 4, EDGE)
    for x in [10.31, 24.05, 31.6]:
        m.box(x, 6.68, 21.07, 1.59, 0.82, 2.81, STONE, "ashlar")
        m.box(x, 6.68, 23.88, 1.78, 0.948, 0.2, PALE, "ashlar")
    w = frame(m, (9.56, 10.78), (9.56, 0))
    for x in [-3, 0, 3]:
        lights(m, x, 0.11, 15.77, 1.22, 2.18, 2, 3, EDGE)
    m.angles.pop()


def fish(m, poly):
    # DSM separates the historic front from a lower court and a flat rear wing.
    zone(m, poly, (-1, -0.1, 19, 7.2), 6.33, 19.03, 22.67, RED, axis=1)
    for y, rear, level in [
        (7.2, 11.04, 15.92),
        (11.04, 14.53, 11.63),
        (14.53, 18.38, 13.93),
    ]:
        zone(m, poly, (-1, y, 19, rear), 6.32, level, level, RED)
    zone(m, poly, (-1, 18.38, 19, 31.4), 6.31, 16.73, 16.73, (156, 120, 95))
    for z in [11.29, 11.67, 15.47, 15.92, 18.33, 19.01]:
        strip(m, 8.04, z, 16.08, 0.18, 0.32, STONE)
    for i in range(8):
        x = 1.18 + i * 1.965
        for off in [-0.348, 0.348]:
            round_light(m, x + off, 16.42, 0.596, 17.76, 0.35, 0.185, STONE)
        lights(m, x, 0.184, 12.03, 1.38, 3.08, 2, 3, LIME)
        strip(m, x, 14.17, 1.49, 0.134, 0.279, PALE)
        strip(m, x, 15.13, 1.61, 0.22, 0.37)
        if i == 0:
            door(m, x, 0.23, 7.41, 1.3, 2.88)
            strip(m, x, 10.37, 1.9, 0.61, 0.389, EDGE)
        else:
            lights(m, x, 0.173, 8.11, 1.66, 2.67, 2, 2, IRON)
            m.poly(
                [
                    (x - 0.896, -0.85, 9.14),
                    (x + 0.896, -0.85, 9.14),
                    (x + 0.896, -0.18, 10.65),
                    (x - 0.896, -0.18, 10.65),
                ],
                (139, 145, 86),
                "paint",
            )
    strip(m, 8.75, 10.71, 14.42, 0.637, 0.337, SHADE)
    for x in [0.241, 4.145, 11.98, 15.85]:
        rod(m, (x, -0.072, 11.23), (x, -0.072, 19.61), 0.244, RED, 10, "brick")
        for z in [11.34, 11.71, 13.01, 14.25, 15.83, 16.24, 17.24, 18.61, 19.09]:
            rod(m, (x, -0.074, z), (x, -0.074, z + 0.166), 0.288, PALE, 10, "ashlar")
        rod(m, (x, -0.077, 19.53), (x, -0.077, 19.98), 0.138, STONE, 9)
        m.box(x, -0.18, 7.37, 0.32, 0.4, 3.87, STONE, "ashlar")
    for x in [4.48, 11.62]:
        m.box(x, 1.64, 19.13, 1.54, 2.18, 1.85, EDGE, "ashlar")
        lights(m, x, -0.514, 19.42, 0.89, 1.42, 2, 2, LIME)
        for s in [-1, 1]:
            m.poly(
                [
                    (x + s * 0.938, 0.45, 20.93),
                    (x + s * 0.938, 3, 20.93),
                    (x, 3, 21.51),
                    (x, 0.45, 21.51),
                ][::s],
                SHADE,
                "tile",
            )
    for x in [1.51, 8, 14.7]:
        m.box(x, 4.12, 21.85, 0.613, 1.31, 2.68, RED, "brick")
        for u in [3.88, 4.34]:
            rod(m, (x, u, 24.51), (x, u, 24.98), 0.138, RED, 9)


def range_face(m, w, count, z, colour, shop):
    step = w / count
    for h, c in [
        (3.54, STONE),
        (7.18, PALE),
        (7.39, RED),
        (10.49, EDGE),
        (10.76, PALE),
    ]:
        strip(m, 0, z + h, w, 0.15, 0.28, c)
    for j in range(count):
        x = -w / 2 + step * (j + 0.5)
        for s in [-1, 1]:
            m.box(
                x + s * (step / 2 - 0.079),
                -0.078,
                z + 3.72,
                0.153,
                0.274,
                7.067,
                colour,
                "brick",
            )
            strip(m, x + s * (step * 0.33), z + 10.39, 0.154, 0.313, 0.462, STONE)
        round_light(m, x, z + 4.1, 1.316, z + 5.92, 0.785, 0.169, STONE)
        lights(m, x, 0.128, z + 7.86, 1.266, 1.965, 2, 2, LIME)
        strip(m, x, z + 9.87, 1.58, 0.151, 0.253)
        if shop:
            lights(m, x, 0.127, z + 0.186, step - 0.29, 2.31, 2, 2, IRON)
            strip(m, x, z + 2.523, step, 0.748, 0.211, SHADE)
        elif j == count - 1:
            door(m, x, 0.148, z - 0.11, 1.23, 2.98)
        else:
            round_light(m, x, z + 0.32, 1.44, z + 2.31, 0.57, 0.139, PALE)


def street(m, poly, key):
    w = {CORNER: 12.994, RED_ROW: 14.227, BUFF_ROW: 11.19}[key]
    z = {CORNER: 7.23, RED_ROW: 8.19, BUFF_ROW: 7.83}[key]
    top = {CORNER: 21.41, RED_ROW: 21.14, BUFF_ROW: 20.54}[key]
    colour = RED if key == RED_ROW else BUFF
    if key == CORNER:
        # Terminate the ridge behind the splayed bay rather than running
        # a blank triangular end wall right out to High Street.
        hip = 2.16
        zone(m, poly, (hip, -0.11, 15, 9.99), z - 1.78, z + 10.94, top, colour, axis=1)
        end = sh.orient_polygons(poly.intersection(sh.box(-3.4, -0.11, hip, 9.99)))
        eave = z + 10.94
        for a, b in pairwise(end.exterior.coords):
            if min(a[0], b[0]) >= hip - 0.0001:
                continue
            m.poly(
                [(*a, z - 1.78), (*b, z - 1.78), (*b, eave), (*a, eave)],
                colour,
                "brick",
            )
            m.poly([(*a, eave), (*b, eave), (hip, 4.94, top)], SHADE, "tile")
    else:
        zone(m, poly, (-3.4, -0.11, 15, 9.99), z - 1.78, z + 10.94, top, colour, axis=1)
    m.angles.append((0, w / 2, 0))
    range_face(m, w, 4 if key == BUFF_ROW else 5, z, colour, key == CORNER)
    m.angles.pop()
    if key == CORNER:
        for a, b, n in [((-3.07, 7.62), (-2.59, 2.09), 1), ((-2.59, 2.09), (0, 0), 1)]:
            width = frame(m, a, b)
            range_face(m, width, n, z, colour, True)
            m.angles.pop()
        for x in [1.07, 10.53]:
            m.box(x, 5, 20.25, 0.628, 0.93, 1.66, RED, "brick")
            m.box(x, 5, 21.91, 0.753, 1.05, 0.21, STONE, "ashlar")


SIGN = (-949.42, 449.74)


def blockers():
    return [(*SIGN, 0.26)] + [
        (x, y, 0.59)
        for x in [-949.98, -949.05, -948.4]
        for y in [454.61, 455.65, 456.69]
    ]


def build(m, key):
    if key == BANK:
        x, y = SIGN
        rod(m, (x, y, 6.15), (x, y, 9.95), 0.052, IRON, 8)
        rod(
            m,
            (x + 0.021, y, 9.58),
            (x + 0.096, y, 9.58),
            0.355,
            (183, 25, 30),
            24,
            "paint",
        )
        m.box(x + 0.1, y, 9.516, 0.021, 0.514, 0.128, (239, 238, 229), "paint")
        m.box(x + 0.061, y, 8.91, 0.049, 0.55, 0.232, PALE, "paint")
    ring = plans()[key]
    i = {BANK: 2, FISH: 2, CORNER: 2, BUFF_ROW: 1, RED_ROW: 1}[key]
    a, b = ring[i : i + 2]
    u = b - a
    u /= np.linalg.norm(u)
    m.angles.append((math.atan2(u[1], u[0]), *a))
    local = (ring - a) @ np.stack([u, [-u[1], u[0]]]).T
    poly = sh.Polygon(local)
    if key == BANK:
        bank(m, poly)
    elif key == FISH:
        fish(m, poly)
    else:
        street(m, poly, key)
    m.angles.pop()
