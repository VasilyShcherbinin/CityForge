"""Queensway, Bernard Street and Back of the Walls. ENU metres above OD."""

import itertools
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from port_canal import trim
from precinct_north import frame, logo, panel, rod
from west_bugle import zone

SITES = {
    "way/184267150": 168,
    "way/183772303": 171,
    "way/243994326": 187,
    "way/184267146": 193,
    "way/96923106": 198,
    "way/184267135": 217,
    "way/27236416": 221,
}
KEYS = REPLACE = set(SITES)
BUFF = (185, 153, 101)
INK = (34, 42, 47)
WHITE = (216, 215, 201)
BLUE = (48, 91, 139)
TEAL = (28, 107, 62)
RED = (186, 44, 37)
YELLOW = (212, 188, 48)
STONE = (149, 145, 134)
DARK = (51, 53, 54)
RED_B = (131, 80, 59)


@lru_cache
def plans():
    return {
        v["id"]: np.array(v["outline"][0])
        for v in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if v["id"] in KEYS
    }


def light(m, x, z, w, h, d=0.123, c=INK, split=True):
    trim(m, x, d, z, w, h, c, d + 0.018)
    tint = [(69, 84, 93), (130, 140, 139), (83, 102, 118), (112, 120, 122)][
        round(x * 5 + z * 13) % 4
    ]
    panel(m, x, d + 0.007, z + 0.086, w - 0.146, h - 0.158, tint, "glass")
    if split:
        panel(m, x, d + 0.014, z + h * 0.674, w, 0.059, c)
    if w > 1.85:
        panel(m, x, d + 0.022, z, 0.064, h, c)


def body(m, poly, rect, top, c=BUFF):
    zone(m, poly, rect, 3.33, top, top, c, "paint" if c == WHITE else "brick")


def low(m, p, poly):
    body(m, poly, (-20, -8, 42, 30), 14.34, RED_B)
    for a, b, n in [
        (4, 5, 1),
        (5, 6, 1),
        (6, 7, 8),
        (3, 4, 4),
        (7, 8, 3),
        (1, 2, 2),
        (2, 3, 2),
        (0, 1, 7),
    ]:
        w = frame(m, p[a], p[b])
        trim(m, 0, 0.193, 14.12, w, 0.229, WHITE, 0.245)
        trim(m, 0, 0.204, 8.38, w, 0.204, WHITE, 0.23)
        if a != 5:
            for i in range(n):
                x = w * ((i + 0.5) / n - 0.5)
                trim(m, x, 0.091, 8.59, 1.332, 5.46, WHITE, 0.101)
                for z in [9.34, 12.12]:
                    light(m, x, z, 1.281, 1.789, 0.124, WHITE)
                if a in [6, 3, 4, 1]:
                    span = w / n - 0.32
                    trim(m, x, 0.099, 4.78, span, 3.581, INK, 0.122)
                    for j in [-1, 0, 1]:
                        light(m, x + span * j / 3, 5.34, span / 3, 2.967, 0.125, BLUE)
        m.angles.pop()


def office(m, p, poly):
    for r, t in [
        ((-10.7, -1, -5.1, 15), 21.78),
        ((-5.1, -1, 20.87, 15), 18.14),
        ((20.87, -14, 34.91, 19), 27.08),
        ((34.91, -1, 45, 15), 18.06),
    ]:
        body(m, poly, r, t, WHITE)
    m.box(27.9, 4.98, 27.08, 12.3, 5.33, 4.764, STONE, "paint")
    m.box(27.9, 4.98, 31.844, 12.72, 5.7, 0.164, WHITE, "paint")
    for a, b, levels in [
        (7, 9, 4),
        (9, 10, 7),
        (12, 13, 7),
        (13, 14, 7),
        (15, 16, 7),
        (16, 17, 4),
        (26, 27, 4),
        (34, 35, 7),
        (38, 39, 4),
        (30, 31, 7),
    ]:
        w = frame(m, p[a], p[b])
        count = round(w / 1.61)
        for i in range(count):
            x = w * ((i + 0.5) / count - 0.5)
            trim(m, x, 0.129, 5.59, w / count, levels * 3.03, (167, 153, 114), 0.156)
            for j in range(levels):
                light(m, x, 6.34 + 2.998 * j, w / count, 1.95, 0.19, LEAD)
            trim(m, x - w / count / 2, 0.332, 5.34, 0.109, levels * 3.05, LEAD, 0.342)
        for j in range(levels + 1):
            trim(m, 0, 0.248, 5.65 + 2.998 * j, w, 0.11, LEAD, 0.278)
        if a == 12:
            logo(m, "Jobcentre Plus", 0, 0.435, 8.99, 5.6, 0.73, WHITE, TEAL)
        m.angles.pop()


LEAD = (91, 87, 80)


def station(m, p, shop):
    if shop:
        body(m, sh.Polygon(p), (-30, -30, 35, 35), 9.21, WHITE)
        for i in [3, 4, 5, 6]:
            w = frame(m, p[i], p[i + 1])
            n = max(2, round(w / 1.4))
            for j in range(n):
                x = w * ((j + 0.5) / n - 0.5)
                light(m, x, 4.66, w / n - 0.063, 2.93, 0.173, WHITE)
                if j != 1:
                    panel(
                        m,
                        x,
                        0.202,
                        5.01,
                        w / n - 0.184,
                        1.68,
                        [RED, YELLOW, TEAL][j % 3],
                    )
                    # Printed offers with small contrast headers and price bands.
                    panel(m, x, 0.211, 6.36, w / n - 0.27, 0.146, WHITE)
                    for t in [-1, 1]:
                        panel(
                            m,
                            x + t * 0.208,
                            0.212,
                            5.57,
                            0.27,
                            0.519,
                            [YELLOW, WHITE, RED][j % 3],
                        )
                    panel(m, x, 0.215, 5.119, w / n - 0.311, 0.127, WHITE)
                else:
                    trim(m, x, 0.269, 5.58, 0.037, 0.661, WHITE)
            trim(m, 0, 0.23, 7.56, w, 1.031, TEAL, 0.247)
            trim(m, 0, 0.289, 8.59, w, 0.196, WHITE, 0.32)
            if i in [4, 5]:
                logo(m, "Londis", 0, 0.295, 8.084, 3.511, 0.79, WHITE, None)
            m.angles.pop()
        return
    poly = sh.Polygon(p)
    zone(m, poly, (-30, -30, 35, 35), 9.071, 9.87, 9.87, RED, "paint")
    for face in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
        m.poly(
            [(*a, 9.069) for a in list(sh.orient_polygons(face).exterior.coords)[:3]][
                ::-1
            ],
            WHITE,
            "paint",
        )
    for a, b in [(1, 2), (2, 3), (3, 4)]:
        w = frame(m, p[a], p[b])
        trim(m, 0, 0.056, 9.08, w, 0.114, INK)
        logo(m, "TEXACO", 0, 0.064, 9.559, 4.72, 0.592, WHITE, None)
        m.angles.pop()
    for y in [3.12, 9.187]:
        m.box(3.27, y, 4.19, 2.16, 3.84, 0.58, WHITE, "plain")
        m.box(3.27, y, 4.744, 0.737, 0.815, 4.361, INK, "paint")
        for s in [-1, 1]:
            m.box(3.26, y + s * 1.239, 4.77, 0.819, 0.852, 1.013, RED, "paint")
            m.box(3.26, y + s * 1.239, 5.78, 0.752, 0.858, 0.856, INK, "paint")
            m.box(3.26, y + s * 1.239, 6.636, 0.861, 0.902, 0.223, WHITE, "paint")
            for t in [-1, 1]:
                m.angles.append((t * math.pi / 2, 3.26, y + s * 1.239))
                panel(m, 0, 0.428, 6.14, 0.394, 0.137, (84, 117, 112))
                for i, colour in enumerate([TEAL, RED, INK]):
                    x = (i - 1) * 0.211
                    trim(m, x, 0.489, 5.794, 0.107, 0.162, colour)
                    rod(
                        m,
                        (x, -0.467, 5.794),
                        (x + 0.041, -0.543, 5.638),
                        0.037,
                        colour,
                        6,
                    )
                for v in [-1, 1]:
                    x = v * 0.336
                    hose = [
                        (x, -0.422, 6.656),
                        (x + v * 0.172, -0.475, 6.219),
                        (x + v * 0.167, -0.517, 5.214),
                        (x + v * 0.09, -0.593, 5.126),
                        (x - v * 0.115, -0.598, 5.181),
                        (x - v * 0.127, -0.552, 5.676),
                    ]
                    for a, b in itertools.pairwise(hose):
                        rod(m, a, b, 0.023, INK, 5)
                m.angles.pop()
                m.box(
                    3.27 + t * 0.384,
                    y + s * 1.239,
                    6.12,
                    0.033,
                    0.518,
                    0.288,
                    WHITE,
                    "paint",
                )
                rod(
                    m,
                    (3.27 + t * 0.97, y + s * 1.69, 4.57),
                    (3.27 + t * 0.97, y + s * 1.69, 5.51),
                    0.108,
                    WHITE,
                    8,
                )
    # Set the freestanding pylon beyond the canopy fascia.
    m.angles.append((math.pi / 2, 7.825, 3.016))
    m.box(0, 0, 4.16, 1.78, 0.537, 6.653, INK, "paint")
    for t in [-1, 1]:
        m.box(t * 0.811, -0.24, 4.45, 0.052, 0.14, 6.281, WHITE, "paint")
    rod(m, (0, -0.241, 10.133), (0, -0.291, 10.133), 0.596, RED, 22)
    for k in range(5):
        a = k * math.tau / 5
        m.poly(
            [
                (0, -0.313, 10.133),
                (
                    0.207 * math.sin(a - 0.714),
                    -0.313,
                    10.133 + 0.207 * math.cos(a - 0.714),
                ),
                (0.508 * math.sin(a), -0.313, 10.133 + 0.508 * math.cos(a)),
                (
                    0.207 * math.sin(a + 0.714),
                    -0.313,
                    10.133 + 0.207 * math.cos(a + 0.714),
                ),
            ][::-1],
            WHITE,
            "paint",
        )
    logo(m, "T", 0, 0.332, 10.144, 0.309, 0.416, RED, None)
    trim(m, 0, 0.33, 5.251, 1.476, 0.647, RED)
    trim(m, 0, 0.338, 5.129, 1.421, 0.067, WHITE)
    for z, label, c in [
        (9.32, "TEXACO", RED),
        (8.24, "Londis", TEAL),
        (7.321, "DIESEL", DARK),
        (6.56, "PETROL", DARK),
    ]:
        logo(m, label, 0, 0.331, z, 1.474, 0.69, WHITE, c)
    m.angles.pop()


def flats(m, p, poly):
    for a, b, high in [
        (-15, 0.05, 1),
        (0.05, 20.31, 0),
        (20.31, 32.55, 1),
        (32.55, 54.22, 0),
        (54.22, 66.91, 1),
        (66.91, 88.47, 0),
        (88.47, 102, 1),
    ]:
        body(m, poly, (a, -4, b, 13), 19.24 if high else 11.23)
    for i in [1, 5, 9]:
        w = frame(m, p[i], p[i + 1])
        for j in range(4):
            x = w * ((j + 0.5) / 4 - 0.5)
            light(m, x, 4.789, w / 4 - 0.15, 3.286, 0.219, BLUE)
            trim(m, x - w / 8, 0.269, 4.57, 0.188, 3.87, BLUE, 0.314)
            if i == 5 and j == 1:
                logo(m, "HIGH MIGHTY", x, 0.27, 7.927, 4.933, 0.614, WHITE, INK)
            else:
                trim(m, x, 0.265, 7.868, w / 4, 0.504, WHITE, 0.277)
        trim(m, 0, 2.051, 8.372, w, 0.463, WHITE, 2.063)
        trim(m, 0, 2.047, 8.833, w, 0.958, (149, 163, 161), 0.118)
        trim(m, 0, 2.107, 9.788, w, 0.089, RED_B, 0.213)
        for x in np.linspace(-w / 2, w / 2, 17):
            trim(m, x, 2.095, 8.776, 0.058, 1.018, WHITE, 0.193)
        m.angles.pop()
    for i in [27, 3, 7, 11, 13, 17, 21, 25]:
        w = frame(m, p[i], p[(i + 1) % len(p)])
        trim(m, 0, 0.215, 18.76, w, 0.421, WHITE, 0.241)
        for j in range(5):
            for x in np.linspace(-w * 0.358, w * 0.358, 4):
                light(m, x, 5.94 + j * 2.71, 1.73, 1.547, 0.146, WHITE)
                if abs(x) > w * 0.25:
                    trim(m, x, 0.589, 4.934 + j * 2.71, 2.31, 1.054, WHITE, 0.617)
                    light(m, x, 6.03 + j * 2.71, 2.202, 1.456, 0.632, WHITE)
        m.angles.pop()


def residence(m, p, poly):
    for rect, height, col in [
        ((-1, -1, 41.62, 28), 27.59, BUFF),
        ((41.62, 9.59, 51.66, 28), 24.68, WHITE),
        ((51.66, 9.59, 62.23, 28), 22.42, WHITE),
        ((62.23, -1, 76, 28), 22.43, BUFF),
    ]:
        body(m, poly, rect, height, col)
    # Ground of the inset east court is included in the OSM survey polygon.
    m.box(51.925, 4.801, 4.428, 20.61, 9.576, 0.397, STONE, "plain")
    # Survey resolves the second courtyard within this single ring.
    faces = [
        (p[0], p[1], 8),
        (p[1], (41.62, 0), 8),
        ((41.62, 0), (41.62, 9.59), 8),
        ((41.62, 9.59), (51.66, 9.59), 7),
        ((51.66, 9.59), (62.23, 9.59), 6),
        ((62.23, 9.59), (62.23, 0), 6),
        ((62.23, 0), p[2], 6),
        (p[2], p[3], 6),
        (p[3], p[4], 6),
        (p[4], p[5], 6),
        (p[5], (51.66, 26.1), 6),
        ((51.66, 26.1), (41.62, 26.1), 7),
        ((41.62, 26.1), p[6], 8),
        (p[6], p[7], 8),
        (p[7], p[8], 8),
        (p[8], p[9], 8),
        (p[9], p[10], 8),
    ]
    for i, (a, b, count) in enumerate(faces):
        w = frame(m, a, b)
        if i == 14:
            trim(m, 0, 0.072, 5.173, w, 22.24, WHITE, 0.086)
        slots = max(2, round(w / 2.76))
        base = {8: 5.071, 7: 5.043, 6: 5.568}[count]
        trim(m, 0, 0.158, base + 2.81 * count - 0.17, w, 0.118, INK, 0.18)
        trim(m, 0, 0.096, base + 2.81 * (count - 1), w, 2.657, WHITE, 0.114)
        for j in range(slots):
            x = w * ((j + 0.5) / slots - 0.5)
            if i == 15 and j == slots - 1:
                continue
            for f in range(count):
                z = base + f * 2.81
                trim(m, x, 0.154, z, 1.212, 2.81, INK, 0.178)
                light(m, x, z + 0.712, 1.128, 1.902, 0.194, INK)
                if j % 3 == 1 and f in [1, 4]:
                    trim(
                        m,
                        x,
                        0.198,
                        z + 0.052,
                        1.179,
                        0.634,
                        YELLOW if f == 1 else STONE,
                    )
        if i == 15:
            for j, c in enumerate("AUSTEN HOUSE"):
                if c != " ":
                    logo(
                        m,
                        c,
                        w * 0.415,
                        0.216,
                        23.4 - j * 1.223,
                        0.899,
                        0.97,
                        WHITE,
                        None,
                    )
        m.angles.pop()
    m.box(12.735, 17.21, 5.27, 4.817, 17.689, 3.98, INK, "paint")
    m.box(13.09, 17.19, 9.25, 5.91, 17.94, 0.209, LEAD, "paint")
    w = frame(m, (15.15, 8.8), (15.15, 26))
    for j in range(11):
        x = ((j + 0.5) / 11 - 0.5) * w
        light(m, x, 5.822, w / 11 - 0.053, 3.29, 0.184)
        if j not in [5, 6]:
            trim(m, x, 0.215, 5.965, w / 11 - 0.079, 0.831, YELLOW)
    m.angles.pop()
    # Glazed return to the street with matching safety band.
    w = frame(m, (15.16, 26.06), (10.45, 26.06))
    for j in range(3):
        x = (j - 1) * 1.514
        light(m, x, 5.804, 1.52, 3.271, 0.092)
        trim(m, x, 0.131, 5.97, 1.427, 0.744, YELLOW)
        panel(m, x, 0.112, 6.79, 1.319, 1.106, (110, 127, 132), "glass")
    logo(m, "AUSTEN HOUSE", 0, 0.117, 9.056, 3.7, 0.26, WHITE, None)
    m.angles.pop()
    # The western wing includes broad grouped windows over the court.
    w = frame(m, p[6], p[7])
    for z in [8.42, 16.811]:
        trim(m, -4.88, 0.242, z, 5.187, 2.769, INK, 0.296)
        for j in range(4):
            x = -4.88 + (j - 1.5) * 1.267
            light(m, x, z + 0.039, 1.264, 2.672, 0.311)
            if z < 10:
                trim(m, x, 0.341, z + 0.23, 1.129, 0.584, YELLOW)
    m.angles.pop()
    for x in [19.2, 25.47]:
        m.box(x, 22.24, 5.14, 3.212, 1.12, 1.156, RED_B, "brick")
        rod(m, (x, 22.24, 6.25), (x, 22.24, 8.41), 0.066, RED_B, 7)
        for u, v in [(-0.27, 0.17), (0.44, 0.24), (0.02, -0.24)]:
            rod(
                m,
                (x + u, 22.24 + v, 7.31),
                (x + u * 0.74, 22.24 + v, 8.79),
                0.583,
                (71, 88, 44),
                7,
                "plain",
            )
    for x in np.linspace(22.98, 30.92, 43):
        rod(m, (x, 25.03, 5.128), (x, 25.03, 7.219), 0.032, INK, 5)
    m.box(26.95, 25.03, 7.204, 7.789, 0.065, 0.078, INK, "paint")


def garage(m, p):
    # Grid follows the surveyed long axis of the car park.
    for z in [6.29, 8.78, 11.246, 13.714, 16.084]:
        m.box(51.04, 16.03, z - 0.206, 102.1, 32.06, 0.206, STONE, "plain")
    for i, j in [(1, 2), (2, 3), (0, 1), (3, 8)]:
        w = frame(m, p[i], p[j])
        count = round(w / 6.391)
        for k in range(count + 1):
            x = w * (k / count - 0.5)
            m.box(x, 0.439, 5.95, 0.351, 0.747, 10.163, WHITE, "plain")
            trim(m, x, 0.107, 6.241, 0.123, 10.617, BLUE, 0.126)
        for z in [8.78, 11.246, 13.714, 16.084]:
            trim(m, 0, 0.171, z - 0.84, w, 0.91, WHITE, 0.242)
            for x in np.arange(-w / 2, w / 2, 0.341):
                panel(m, x, 0.183, z - 0.84, 0.061, 0.91, (178, 183, 181))
            trim(m, 0, 0.134, z + 0.414, w, 0.089, BLUE, 0.187)
            for x in np.linspace(-w / 2, w / 2, count * 3 + 1):
                trim(m, x, 0.11, z, 0.052, 1.619 if z < 16 else 0.478, BLUE, 0.135)
        for k in range(count * 2):
            x = w * ((k + 0.5) / (2 * count) - 0.5)
            for u in np.linspace(-0.494, 0.494, 12):
                low = x + u * w / (2 * count)
                panel(m, low, 0.151, 6.127, 0.082, 1.786, BLUE)
            for s in (-1, 1):
                rod(
                    m,
                    (x + s * w / (4 * count), -0.161, 6.14),
                    (x, -0.161, 7.877),
                    0.066,
                    BLUE,
                    5,
                )
        if w > 80:
            logo(m, "EASTGATE", 0, 0.202, 8.398, 5.34, 0.693, BLUE, WHITE)
        m.angles.pop()


def build(m, key):
    n = SITES[key]
    ring = plans()[key]
    i = {168: 6, 171: 8, 187: 2, 193: 6, 198: 1, 217: 1, 221: 0}[n]
    a, b = ring[i : i + 2]
    u = b - a
    u /= np.linalg.norm(u)
    p = (ring - a) @ np.stack([u, [-u[1], u[0]]]).T
    m.angles.append((math.atan2(u[1], u[0]), *a))
    if n in (187, 193):
        station(m, p, n == 193)
    elif n == 221:
        garage(m, p)
    else:
        {168: low, 171: office, 198: residence, 217: flats}[n](m, p, sh.Polygon(p))
    m.angles.pop()


def blockers():
    """Keep the western Austen House court entrance open around fixed furniture."""
    p = plans()["way/96923106"]
    axis = p[2] - p[1]
    axis /= np.linalg.norm(axis)
    rot = np.stack([axis, [-axis[1], axis[0]]])
    posts = [(x, 25.03, 0.31) for x in np.linspace(22.98, 30.92, 17)]
    posts.extend((x + dx, 22.24, 0.61) for x in [19.2, 25.47] for dx in [-1, 0, 1])
    posts.extend(
        (x, y, 0.846)
        for x in [11.12, 12.16, 13.29, 14.47]
        for y in np.linspace(9.13, 25.43, 16)
    )
    # Forecourt pole is on the paved island side of the access lane.
    pole = plans()["way/243994326"]
    axis = pole[3] - pole[2]
    axis /= np.linalg.norm(axis)
    stand = pole[2] + [7.825, 3.016] @ np.stack([axis, [-axis[1], axis[0]]])
    return [(*map(float, p[1] + [x, y] @ rot), r) for x, y, r in posts] + [
        (*map(float, stand), 0.641)
    ]
