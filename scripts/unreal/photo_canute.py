"""Canute Road additive photo details. Dimensions are metres ODN."""

import itertools
import json

import numpy as np
import shapely as sh
from empress import FRAME, ZINC, Block
from marina_street import BRICK, BRIDGE, DARK, STONE, V2, WHITE, edge

# Upright strokes viewed from the pavement, positive x to the right.
FONT = {
    "A": "00 39 49 70/15 65",
    "B": "00 09 59 77 76 54 04/54 72 50 00",
    "C": "78 69 19 08 01 10 60 71",
    "D": "00 09 49 77 72 40 00",
    "E": "79 09 00 70/04 54",
    "G": "78 69 19 08 01 10 60 71 74 44",
    "H": "00 09/70 79/04 74",
    "I": "19 59/39 30/10 50",
    "K": "00 09/03 79/34 70",
    "L": "09 00 70",
    "N": "00 09 70 79",
    "O": "20 02 07 29 59 77 72 50 20",
    "R": "00 09 59 77 76 54 04/34 70",
    "S": "78 69 19 08 06 73 71 60 10 01",
    "T": "09 89/49 40",
    "U": "09 02 20 50 72 79",
    "W": "09 10 34 44 60 79",
    "&": "80 16 18 29 49 58 56 03 01 10 40 74",
}


def line(m, a, b, width, face, color):
    v = np.subtract(b, a)
    n = np.array([-v[1], v[0]]) * width / (2 * np.linalg.norm(v))
    m.poly([(x, -face, z) for x, z in (a - n, b - n, b + n, a + n)], color, "paint")


def letters(m, text, x, z, h, face, color):
    s = h / 9
    start = x - (len(text) * 11 - 4) * s / 2
    for i, c in enumerate(text):
        if c == " ":
            continue
        for path in FONT[c].split("/"):
            pts = [
                np.array([start + s * (11 * i + int(t[0])), z + s * int(t[1])])
                for t in path.split()
            ]
            for a, b in itertools.pairwise(pts):
                line(m, a, b, s * 1.45, face, color)


def consulate(m, w):
    navy = (44, 61, 79)
    p = m.panel
    for x in [w / 6, w / 2, w * 5 / 6]:
        # Clear the inherited white sashes which previously crossed the doors.
        p(x, 1.68, 3.24, 4, 0.75, 0.708, navy, "paint")
        p(x, 2.82, 1.76, 2.29, 0.05, 0.741, DARK, "paint")
        for side in [-1, 1]:
            a = x + side * 0.417
            p(a, 2.87, 0.797, 2.18, 0.04, 0.772, FRAME, "paint")
            p(a, 3.18, 0.65, 1.75, 0.04, 0.785, (78, 91, 93), "glass")
            p(a, 2.9, 0.76, 0.09, 0.04, 0.792, ZINC, "paint")
            p(x + side * 0.091, 3.58, 0.036, 0.44, 0.09, 0.859, STONE, "metal")
            p(x + side * 1.244, 2.78, 0.735, 2.83, 0.178, 0.871, navy, "paint")
            p(x + side * 1.25, 1.66, 0.42, 1.62, 1.32, 1.29, BRICK, "brick")
            p(x + side * 1.25, 3.28, 0.46, 0.075, 1.39, 1.34, STONE)
        p(x, 5.09, 3.236, 0.56, 0.18, 0.877, navy, "paint")
        if x == w / 2:
            p(x, 5.16, 3.07, 0.4, 0.055, 0.916, WHITE)
            letters(m, "CONSULATE HOUSE", x, 5.28, 0.145, 0.928, DARK)
        for i in range(4):
            depth = 1.82 - 0.24 * i
            p(
                x,
                1.65 if i == 0 else 2.20 + 0.16 * i,
                2.065,
                0.71 if i == 0 else 0.16,
                depth,
                depth,
                STONE,
            )
    for x in (w * 0.286, w * 0.714):
        p(x, 1.66, 2.68, 1.1, 0.99, 0.906, navy, "paint")
        for z in (3.73, 6.13, 9.31, 11.97):
            p(x, z - 0.126, 1.95, 0.07, 0.255, 1.157, ZINC, "paint")
            p(x, z + 1.61, 2.68, 0.029, 0.042, 0.937, DARK, "paint")
    for x in (0.133 * w, 0.4 * w, 0.6 * w, 0.867 * w):
        p(x, 1.71, 0.103, 9.91, 0.17, 0.167, DARK, "paint")
        for z in (3.25, 5.78, 8.6, 11.35):
            p(x, z, 0.149, 0.06, 0.21, 0.192, FRAME, "metal")


def bank(m, w):
    p = m.panel
    x = w / 2
    letters(m, "WILTS & DORSET BANK", x, 7.421, 0.233, 0.501, (99, 88, 74))
    p(x, 8.28, 2.71, 0.55, 0.063, 0.387, (147, 135, 114))
    p(x, 8.33, 2.6, 0.45, 0.069, 0.414, STONE)
    for a in (w * 0.227, x, w * 0.773):
        for i in range(-2, 3):
            dx = i * 0.114
            m.poly(
                [
                    (a + dx - 0.052, -0.192, 6.96),
                    (a + dx + 0.052, -0.192, 6.96),
                    (a + 1.57 * dx + 0.083, -0.192, 7.34),
                    (a + 1.57 * dx - 0.083, -0.192, 7.34),
                ],
                STONE,
            )
        p(a, 6.425, 1.218, 0.385, 0.049, 0.192, (77, 83, 82), "glass")
        p(a, 6.28, 1.43, 0.14, 0.09, 0.228, DARK, "paint")
        if a == x:
            p(x, 5.52, 1.36, 0.75, 0.055, 0.19, DARK, "paint")
            continue
        p(a, 4.37, 1.244, 1.89, 0.063, 0.201, (126, 128, 124), "glass")
        p(a, 4.16, 1.75, 0.124, 0.4, 0.359, STONE)
        for sign in [-1, 1]:
            p(a + sign * 0.667, 3.78, 0.167, 0.38, 0.305, 0.279, STONE)
            for j in range(7):
                p(
                    a + sign * (0.285 + 0.047 * j),
                    4.39,
                    0.013,
                    1.85,
                    0.015,
                    0.212,
                    (102, 105, 101),
                    "paint",
                )
        p((a + x) / 2, 4.89, 0.278, 0.155, 0.14, 0.324, (81, 70, 63), "metal")


def fan(m, x, z, r, face):
    # Jointed arch with radial glazing bars.
    def point(t, d):
        return np.array([x + np.cos(t) * d, z + np.sin(t) * d])

    for i in range(15):
        a, b = np.pi * np.array([i, i + 1]) / 15
        m.poly(
            [(x, -face, z), *((u, -face, v) for u, v in (point(a, r), point(b, r)))],
            (62, 78, 89),
            "glass",
        )
        if i % 3 == 0 and i:
            line(m, np.array([x, z]), point(a, r), 0.033, face + 0.019, STONE)
        depth = 0.19 if i == 7 else 0.121
        m.poly(
            [
                (u, -face - 0.04, v)
                for u, v in (
                    point(a + 0.004, r),
                    point(a + 0.004, r + depth),
                    point(b - 0.004, r + depth),
                    point(b - 0.004, r),
                )
            ],
            WHITE if i % 2 else STONE,
        )
    m.panel(x, z - 0.05, 2 * r + 0.075, 0.071, 0.082, face + 0.065, WHITE)


def corners(m, c, marsh):
    p = m.panel
    for idx in [7, 5] if marsh else [2, 0]:
        w = m.side(c[idx], c[idx + 1])
        n = 3 if marsh else 1
        r = min(0.67, w / n * 0.31) if marsh else 1.24
        for j in range(n):
            a = w * (j + 0.5) / n
            fan(m, a, 4.93, r, 0.55)
            for side in [-1, 1]:
                p(a + side * (r + 0.095), 4.77, 0.251, 0.123, 0.163, 0.678, WHITE)
            if marsh:
                p(a, 3.05, 2 * r, 0.73, 0.149, 0.57, WHITE)
                p(a, 3.78, 2 * r + 0.08, 0.083, 0.21, 0.642, STONE)
        if idx in (0, 5):
            continue
        if marsh:
            for side in [-1, 1]:
                for j in range(8):
                    z = 7.05 + j * 0.78
                    a = w / 2 + side * 1.81
                    pts = [
                        (a - 0.34, z),
                        (a, z + 0.39),
                        (a + 0.34, z),
                        (a, z - 0.39),
                        (a - 0.34, z),
                    ]
                    for u, v in itertools.pairwise(pts):
                        line(m, u, v, 0.068, 0.337, (75, 53, 51))
            p(w / 2, 9.13, 2.53, 0.92, 0.13, 0.408, WHITE)
        else:
            p(w / 2, 9.64, 1.92, 0.413, 0.06, 0.541, WHITE)
            letters(m, "CANUTE", w / 2, 9.74, 0.205, 0.557, DARK)
            p(w / 2, 13.37, w, 0.79, 0.39, 0.645, WHITE)
            letters(m, "HOTEL", w / 2, 13.51, 0.45, 0.67, (149, 141, 128))
            for a in [0.48, w - 0.48]:
                p(a, 6.71, 0.52, 6.44, 0.33, 0.602, WHITE)
                for z in [6.78, 12.96, 13.18]:
                    p(a, z, 0.679, 0.124, 0.36, 0.702, STONE)
            for a in np.linspace(w / 2 - 1.24, w / 2 + 1.24, 11):
                p(a, 18.48, 0.087, 0.681, 0.171, 0.421, WHITE)
            p(w / 2, 19.13, 2.71, 0.098, 0.31, 0.503, STONE)
            # Existing horizontal band crosses the upper sash.
            p(w / 2, 14.12, 1.92, 2.04, 0.42, 0.705, WHITE)
            m.window(w / 2, 14.53, 1.58, 1.43, 0.718, 2, True, trim=WHITE)
            for u in np.linspace(0.29, w - 0.29, 18):
                p(u, 14.26, 0.131, 0.223, 0.177, 0.792, STONE)


def terrace(m, w, i):
    p = m.panel
    if i == 2:
        letters(m, "BRIDGE TERRACE", w / 2, 9.81, 0.284, 0.049, DARK)
    if i == 0:
        m.poly(
            [
                (-0.07, -1.18, 6.63),
                (6.07, -1.18, 6.63),
                (6.07, 0, 7.05),
                (-0.07, 0, 7.05),
            ],
            (118, 71, 51),
            "clay",
        )
        for x in [-0.07, 6.07]:
            m.poly([(x, -1.18, 6.62), (x, 0, 6.62), (x, 0, 7.05)], BRICK)
        p(3, 6.54, 6.21, 0.119, 0.159, 1.23, FRAME, "paint")
        return
    x = w - 1.02 if i in (1, 3) else 1
    fan(m, x, 5.93, 0.51, 0.161)
    for j in range(4):
        d = 1.03 + j * 0.215
        p(
            x,
            1.83 if j == 3 else 2.888 - 0.172 * j,
            1.308,
            0.714 if j == 3 else 0.172,
            d,
            d - 0.002,
            BRICK,
            "brick",
        )
    if i != 4:
        a = w * 0.5 + (0.79 if x < 2 else -0.79)
        p(a, 1.81, 2.61, 1.31, 0.167, 0.686, BRICK, "brick")
        p(a, 3.07, 2.65, 0.103, 0.206, 0.708, STONE)
        p(a, 3.27, 2.59, 0.035, 0.06, 0.651, DARK, "metal")


def build():
    report = json.loads((V2 / "report.json").read_bytes())
    sites = {
        row["id"]: row["outline"][0]
        for row in report["buildings"] + report["extension"]
    }
    out = {}
    for number in (185004148, 184359514, 184354994, 185004145, *BRIDGE):
        key = f"way/{number}"
        m = Block()
        site = sh.Polygon(sites[key])
        if number == 185004148:
            consulate(m, edge(m, site, [0.8, 0.61]))
        elif number == 184359514:
            bank(m, edge(m, site, [-1, 0]))
        elif number in BRIDGE:
            terrace(m, edge(m, site, [-1, 0]), BRIDGE.index(number))
        else:
            corners(m, np.array(sites[key]), number == 185004145)
        out[key] = m
    return out
