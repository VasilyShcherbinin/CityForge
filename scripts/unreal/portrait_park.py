"""Park House in the Savills marketing period, fitted to OSM way 386398219.

See studies/city-centre/portrait-park.md for the viewing angles and limits.
Coordinates on each wall are metres along, outward from and above the OSM ring.
"""

import itertools
import json
from pathlib import Path

import numpy as np
from benchmark_retail import ink
from centre_export import letters
from centre_parade import Wall

SILVER = (189, 187, 171)
ALLOY = (153, 148, 134)
CREAM = (211, 201, 176)
EDGE = (72, 69, 64)
SEAL = (48, 49, 47)
BLUE = (69, 148, 185)


def panel(w, x, depth, base, width, height, colour, role="paint"):
    left, right = x - width / 2, x + width / 2
    w.panel(
        [(left, base), (right, base), (right, base + height), (left, base + height)],
        depth,
        colour,
        role,
    )


def upper(w, length):
    # Behind the projecting tiled bay. Outer face of the old top windows
    # lies at -1.358. Enclose those in a recessed eight-window skin.
    b = w.box
    clay = (153, 72, 51)
    margin = length / 8
    opening = 1.231
    sill = 11.794
    head = 13.728
    for base, top in ((11.285, sill), (head, 14.43)):
        b(length / 2, -1.44, base, length, 0.492, top - base, clay, "brick")
    for i in range(9):
        width = margin - opening
        x = i * margin
        if i == 0:
            x += width / 4
            width /= 2
        if i == 8:
            x -= width / 4
            width /= 2
        b(x, -1.442, sill, width, 0.496, head - sill, clay, "brick")
    for i in range(8):
        x = (i + 0.5) * margin
        panel(w, x, -1.329, sill, opening, head - sill, (72, 91, 108), "glass")
        # A narrow aluminium reveal, inner gasket, weather lip and lintel.
        for side in (-1, 1):
            dx = x + side * (opening / 2 - 0.029)
            b(dx, -1.283, sill, 0.063, 0.136, head - sill, CREAM)
            b(dx - side * 0.039, -1.298, sill, 0.017, 0.091, head - sill, SEAL)
            b(dx + side * 0.064, -1.19, sill, 0.078, 0.045, head - sill, ALLOY)
        b(x, -1.269, sill, 0.059, 0.137, head - sill, SILVER)
        b(x, -1.258, sill, opening, 0.188, 0.09, SILVER)
        b(x, -1.198, sill - 0.06, opening + 0.167, 0.21, 0.065, ALLOY)
        b(x, -1.242, head - 0.066, opening, 0.21, 0.068, SILVER)
        b(x, -1.215, head, opening + 0.216, 0.247, 0.095, CREAM)
        b(x, -1.111, head - 0.015, opening + 0.17, 0.033, 0.022, EDGE)
    # Continue the coping beyond the blind corner panel.
    b(length / 2, -1.443, 14.375, length + 0.096, 0.617, 0.116, CREAM)
    b(length / 2, -1.117, 14.368, length + 0.084, 0.052, 0.049, ALLOY)
    b(length / 2, -0.49, 11.329, length, 0.83 * 2, 0.041, (109, 106, 96), "plain")


def tiles(w, x, width, lo, hi, rng):
    # Light ceramic spandrel tiles and darker joints. Soil concentrates on
    # vertical edges and at the parapet. Single face per small tile.
    w.box(x, 0.235, lo, width, 0.16, hi - lo, (128, 121, 103), "plain")
    nx = round(width / 0.234)
    nz = round((hi - lo) / 0.235)
    dx, dz = width / nx, (hi - lo) / nz
    for i in range(nx):
        wet = rng.uniform(0.048, 0.167) if i in (0, nx - 1) else rng.uniform(0, 0.054)
        for j in range(nz):
            factor = (
                1 - wet - rng.uniform(-0.044, 0.044) - (0.087 if j == nz - 1 else 0)
            )
            col = tuple(np.rint(np.array(CREAM) * factor).astype(int))
            panel(
                w,
                x - width / 2 + (i + 0.5) * dx,
                0.326,
                lo + j * dz + 0.006,
                dx - 0.012,
                dz - 0.012,
                col,
                "plain",
            )


def office(w, x, width, z, index):
    # Five casements across each bay. Three slim opening lights are flanked
    # by two wide panes. Clear the existing 0.273 m frame projection.
    b = w.box
    edges = x + width * np.array([-0.5, -0.357, -0.071, 0.071, 0.357, 0.5])
    shade = ((69, 89, 99), (61, 78, 87), (75, 91, 103), (56, 82, 91))
    h = 2.116
    b(x, 0.329, z - 0.071, width + 0.044, 0.22, 0.086, EDGE)
    b(x, 0.403, z - 0.014, width + 0.05, 0.118, 0.039, SILVER)
    b(x, 0.35, z + h - 0.034, width + 0.04, 0.144, 0.066, ALLOY)
    for u in edges:
        b(u, 0.34, z, 0.089, 0.09, h, SEAL)
        b(u, 0.391, z, 0.057, 0.082, h, SILVER)
    for i, (a, c) in enumerate(itertools.pairwise(edges)):
        mid = (a + c) / 2
        panel(w, mid, 0.312, z, c - a, h, shade[(index + i) % 4], "glass")
        if i % 2 == 0:
            b(mid, 0.368, z + 0.511, c - a, 0.098, 0.046, SILVER)
            b(mid, 0.366, z + h - 0.468, c - a, 0.114, 0.05, SILVER)
            b(mid, 0.356, z + 0.462, c - a, 0.055, 0.026, SEAL)
            b(a + 0.064, 0.431, z + 0.583, 0.017, 0.042, 0.126, EDGE)
        else:
            b(mid, 0.389, z + h - 0.116, c - a, 0.065, 0.034, ALLOY)
            if index in (1, 3, 4):
                # Slightly lowered roller blind, behind mullion lips.
                drop = 0.29 + 0.09 * ((i + index) % 3)
                panel(
                    w,
                    mid,
                    0.333,
                    z + h - drop,
                    c - a - 0.045,
                    drop - 0.022,
                    (152, 152, 141),
                    "plain",
                )
                b(mid, 0.35, z + h - drop, c - a - 0.055, 0.031, 0.022, (113, 115, 107))


def projection(w):
    length = w.start(3, 6)
    step = length / 3
    b = w.box
    rng = np.random.default_rng(386398219)
    upper(w, length)
    for i in range(3):
        x = step * (i + 0.5)
        width = step - 0.296
        for lo, hi in ((4.303, 4.868), (7.044, 8.203), (10.384, 11.221)):
            tiles(w, x, width, lo, hi, rng)
        for j, z in enumerate((4.913, 8.253)):
            office(w, x, width, z, i * 2 + j)
    for i in range(4):
        x = np.clip(i * step, 0.132, length - 0.132)
        # Encased concrete edge with recessed seam and coping cap.
        b(x, 0.353, 4.285, 0.283, 0.233, 6.975, ALLOY, "stone")
        b(x, 0.447, 4.289, 0.212, 0.113, 6.967, (193, 184, 165), "stone")
        b(x, 0.423, 4.28, 0.304, 0.25, 0.082, EDGE)
        b(x, 0.407, 11.177, 0.348, 0.266, 0.15, CREAM)
    b(length / 2, 0.393, 11.188, length + 0.07, 0.264, 0.138, (185, 176, 150), "stone")
    b(length / 2, 0.412, 11.315, length + 0.114, 0.292, 0.042, CREAM)
    b(length / 2, 0.482, 11.148, length, 0.083, 0.054, EDGE)
    # Narrow metal pipe, saddle brackets and shoe on the party pier.
    x = 2 * step + 0.035
    for j in range(10):
        a, c = np.pi * np.array([j, j + 1]) / 5

        def point(t, z, x=x):
            return (x + 0.051 * np.cos(t), -0.564 - 0.051 * np.sin(t), z + w.z)

        w.m.poly(
            [point(a, 0.297), point(a, 11.275), point(c, 11.275), point(c, 0.297)],
            EDGE,
            "paint",
        )
    for z in (0.391, 1.48, 3.12, 4.393, 6.5, 8.56, 10.85):
        b(x, 0.526, z, 0.14, 0.211, 0.057, (100, 95, 83))
    b(x, 0.576, 0.262, 0.123, 0.176, 0.164, SEAL)
    # The last bay was shuttered in the portfolio photograph.
    x = 2.5 * step
    b(x, 0.444, 0.227, step - 0.298, 0.105, 3.005, (153, 135, 104), "plain")
    for i in range(6):
        u = x + (i - 2.5) * (step - 0.33) / 6
        panel(
            w,
            u,
            0.507,
            0.258,
            (step - 0.33) / 6 - 0.015,
            2.928,
            (207 - 6 * (i % 3), 182, 142),
            "plain",
        )
    b(x, 0.469, 3.258, step - 0.354, 0.107, 0.942, (198, 191, 169), "plain")
    b(x, 0.542, 3.442, step - 0.468, 0.129, 0.097, EDGE)
    b(x, 0.554, 3.531, step - 0.462, 0.106, 0.049, ALLOY)
    # Charity and currency exchange window transoms sit below their fascias.
    for i in (0, 1):
        x = step * (i + 0.5)
        b(x, 0.357, 3.067, step - 0.295, 0.12, 0.155, CREAM)
        if not i:
            b(x, 0.411, 2.817, step - 0.38, 0.108, 0.419, (228, 226, 211))
            ink(w, "CHANGE BUREAU", x, 0.488, 3.024, 4.418, 0.453, (77, 137, 134))
    w.m.angles.pop()


def banner(w, mid):
    # The photograph shows a tall, warm white, wire-fixed banner above
    # the corner. Use new lettering and a geometric studio illustration.
    b = w.box
    paper = (230, 222, 197)
    navy = (51, 83, 113)
    panel(w, mid, 0.238, 5.421, 6.573, 7.16, paper, "plain")
    for side in (-1, 1):
        u = mid + side * 3.287
        b(u, 0.174, 5.413, 0.027, 0.151, 7.18, (158, 149, 132))
        for v in np.linspace(5.464, 12.533, 14):
            b(u - side * 0.045, 0.24, v, 0.047, 0.029, 0.046, EDGE)
        b(mid, 0.159, 9 + side * 3.581, 6.589, 0.198, 0.028, ALLOY)

    # Simplified perspective drawing of a studio with bed and wall shelves.
    def shape(points, col, dist):
        w.panel([(mid + x, z) for x, z in points], dist, col, "plain")

    shape(
        [(-3.249, 9.203), (3.248, 9.203), (3.248, 12.532), (-3.249, 12.532)],
        (192, 174, 145),
        0.252,
    )
    shape(
        [(-3.24, 9.67), (-0.489, 10.674), (-0.489, 12.525), (-3.24, 12.525)],
        (216, 210, 182),
        0.264,
    )
    shape(
        [(-0.482, 10.674), (3.233, 9.67), (3.233, 12.525), (-0.482, 12.525)],
        (201, 202, 170),
        0.264,
    )
    shape(
        [(0.308, 10.436), (2.761, 9.78), (2.761, 11.249), (0.308, 11.671)],
        (174, 184, 135),
        0.275,
    )
    shape(
        [(-2.74, 10.285), (-2.044, 10.561), (-2.044, 12.198), (-2.74, 12.443)],
        (167, 187, 199),
        0.277,
    )
    shape(
        [(-1.563, 9.551), (0.71, 9.212), (2.56, 10.225), (0.448, 10.737)],
        (236, 224, 196),
        0.292,
    )
    shape(
        [(-1.563, 9.551), (0.71, 9.212), (1.671, 9.742), (-0.56, 10.15)],
        (190, 107, 86),
        0.306,
    )
    shape([(1.594, 12.525), (3.23, 10.806), (3.23, 12.525)], (107, 162, 182), 0.285)
    ink(w, "ULTIMATE STUDENT LIVING", mid, 0.282, 8.717, 6.159, 0.639, navy)
    ink(
        w,
        "ALL INCLUSIVE STUDIO APARTMENTS",
        mid,
        0.282,
        8.074,
        6.223,
        0.424,
        (90, 134, 146),
    )
    ink(w, "PARK HOUSE", mid - 1.598, 0.282, 7.237, 2.943, 0.439, (165, 90, 85))
    ink(w, "ABOVE BAR STREET", mid - 1.564, 0.282, 6.743, 3.019, 0.329, navy)
    ink(w, "UNILIFE", mid + 1.931, 0.282, 6.094, 2.265, 0.527, navy)
    for j, length in enumerate([2.43, 2.05, 2.36, 1.974]):
        panel(
            w,
            mid - 3.017 + length / 2,
            0.262,
            6.247 - 0.121 * j,
            length,
            0.035,
            ALLOY,
            "plain",
        )


def corner(w):
    short = w.start(1, 2)
    mid = short / 2
    b = w.box
    banner(w, mid)
    for z in (3.28, 4.319):
        b(mid, 0.376, z, short + 0.123, 0.179, 0.071, BLUE)
        b(mid, 0.455, z + 0.056, short + 0.126, 0.04, 0.021, (154, 186, 191))
    # Blue metal casings and low black plinths along the two folding doors.
    for x in (0.16, 1.145, 3.34, 5.54, short - 0.145):
        b(x, 0.363, 0.21, 0.133, 0.194, 3.065, BLUE)
        b(x, 0.39, 0.211, 0.189, 0.206, 0.182, SEAL)
    for x in (2.243, 4.442):
        b(x, 0.416, 2.684, 2.178, 0.083, 0.097, BLUE)
        b(x, 0.423, 0.284, 0.078, 0.097, 2.404, BLUE)
        b(x, 0.418, 0.322, 2.169, 0.083, 0.119, BLUE)
        for s in (-1, 1):
            b(x + s * 0.097, 0.48, 1.15, 0.031, 0.049, 0.314, ALLOY)
    for x in (mid - 1.705, mid, mid + 1.705):
        b(x, 0.35, 4.383, 0.072, 0.529, 0.035, EDGE)
        b(x, 0.613, 4.379, 0.132, 0.089, 0.071, SEAL)
        b(x, 0.613, 4.364, 0.116, 0.078, 0.017, CREAM)
    # Ventilation panel and wall lights beneath the shop sign.
    b(0.51, 0.44, 3.438, 0.774, 0.123, 0.728, ALLOY)
    for j in range(10):
        b(0.51, 0.518, 3.471 + j * 0.067, 0.681, 0.071, 0.031, SILVER)
    for x in (1.146, 5.547):
        b(x, 0.484, 2.491, 0.109, 0.13, 0.323, EDGE)
        b(x, 0.491, 2.479, 0.093, 0.111, 0.025, CREAM)
    w.m.angles.pop()


def build(m):
    rows = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
        "extension"
    ]
    row = next(r for r in rows if r["id"] == "way/386398219")
    front = Wall(m, row, letters)
    projection(front)
    corner(front)
