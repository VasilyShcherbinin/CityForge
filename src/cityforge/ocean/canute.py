"""Canute Road elevation from east/canute.jpg and two roof zones in the EA raster."""

from itertools import pairwise
from math import atan2, degrees

import numpy as np

from cityforge.scene.details import Face

BRICK = (155, 64, 47)
RED = (132, 49, 37)
STONE = (209, 195, 173)
CAP = (158, 147, 135)
SLATE = (72, 65, 69)
GLASS = (42, 55, 62)
SASH = (231, 223, 207)
OAK = (73, 46, 34)


def _arc(x, z, r, h):
    return [(x + r * np.cos(t), z + h * np.sin(t)) for t in np.linspace(np.pi, 0, 17)]


def _arch(f, x, z, r, h, d, trim, fill=GLASS, rim=STONE):
    curve = _arc(x, z, r, h)
    f.shape(curve, d, 0.044, fill)
    f.shape(_arc(x, z, r + trim, h + trim) + curve[::-1], d, 0.14, rim)


def _name(f, x, z, scale):
    # Inset lettering on both stone fascias, readable from Canute Road.
    letters = {
        "C": "24040020",
        "A": "001420 0222",
        "N": "00042024",
        "U": "04002024",
        "T": "0424 1410",
        "E": "20000424 0222",
        "H": "0004 0222 2024",
        "M": "0004122420",
        "B": "000414231202 12211000",
        "R": "0004242202 1220",
        "S": "240402222000",
    }
    for i, c in enumerate("CANUTE CHAMBERS"):
        for stroke in letters.get(c, "").split():
            points = [
                (x + scale * (int(a) + 3 * i - 22), z + scale * int(b))
                for a, b in zip(stroke[::2], stroke[1::2])
            ]
            for a, b in pairwise(points):
                f.line(a, b, 0.315, 0.43 * scale, (33, 31, 34))


def _entrance(f):
    u = 1.35
    for i in range(4):
        f.rect(u, 0.15 * i, 1.95, 0.15, 0.01, 1.13 - 0.25 * i, CAP)
    f.rect(u, 0.6, 1.64, 2.73, 0.065, 0.055, OAK)
    for side in (-1, 1):
        f.rect(u + 0.92 * side, 0.59, 0.17, 2.82, 0.03, 0.21, STONE)
        x = u + 0.4 * side
        for z, h in ((0.72, 0.91), (1.79, 1.19), (3.04, 0.19)):
            f.rect(x, z, 0.68, h, 0.122, 0.043, (48, 30, 25))
            f.rect(x, z + 0.055, 0.57, h - 0.11, 0.166, 0.03, OAK)
    f.rect(u, 3.34, 2.04, 0.18, 0.02, 0.24, STONE)
    f.rect(u, 3.52, 2.04, 0.65, 0.02, 0.09, STONE)
    for x in (0.76, u, 1.94):
        f.rect(x, 3.54, 0.36, 0.23, 0.11, 0.04, GLASS)
        _arch(f, x, 3.77, 0.18, 0.22, 0.11, 0.091)
    f.rect(u, 4.2, 2.65, 0.39, 0.016, 0.28, STONE)
    _name(f, u, 4.28, 0.051)
    f.rect(u, 4.59, 2.73, 0.1, 0, 0.36, CAP)
    f.shape([(0.08, 4.69), (u, 5.17), (2.62, 4.69)], 0.03, 0.18, STONE)
    _arch(f, u, 4.99, 0.25, 0.24, 0.19, 0.09, CAP)


def _bays(f):
    for z in (1.93, 2.92, 3.9):
        f.rect(5.1, z, 10.19, 0.21, 0.002, 0.045, STONE)
    _entrance(f)
    for x in (4.67, 8.12):
        f.rect(x, 1.45, 2.27, 1.84, 0.055, 0.05, (85, 101, 99))
        _arch(f, x, 3.29, 1.14, 0.58, 0.06, 0.22, rim=RED)
        for j in range(-2, 3):
            top = 0.58 * np.sqrt(1 - (j * 0.306) ** 2)
            f.rect(x + j * 0.349, 3.29, 0.038, top, 0.12, 0.055, SASH)
        for s in (-1, 1):
            f.rect(x + s * 1.23, 1.4, 0.19, 1.99, 0.03, 0.2, STONE)
            f.rect(x + s * 0.511, 1.44, 0.068, 1.84, 0.112, 0.067, SASH)
        f.rect(x, 1.34, 2.68, 0.13, 0.02, 0.28, CAP)
        f.rect(x, 3.17, 2.36, 0.14, 0.096, 0.106, SASH)
        f.shape(
            [(x - 0.085, 3.87), (x + 0.085, 3.87), (x + 0.15, 4.2), (x - 0.15, 4.2)],
            0.05,
            0.21,
            STONE,
        )
    f.rect(6.4, 4.19, 7.57, 0.12, 0.01, 0.38, CAP)
    f.rect(6.4, 4.31, 6.48, 0.76, 0.01, 0.29, STONE)
    _name(f, 6.4, 4.47, 0.094)
    f.rect(6.4, 5.07, 6.7, 0.11, 0.03, 0.3, CAP)


def _sash(f, x, z, h):
    f.rect(x, z, 1.15, h + 0.11, 0.02, 0.07, RED)
    f.rect(x, z, 0.89, h, 0.091, 0.03, GLASS)
    f.rect(x, z + h * 0.44, 0.88, 0.56 * h, 0.124, 0.025, (177, 186, 179))
    for s in (-1, 1):
        f.rect(x + s * 0.46, z, 0.064, h, 0.09, 0.104, SASH)
        f.rect(x + s * 0.569, z, 0.123, h + 0.11, 0.082, 0.139, BRICK)
    f.rect(x, z + h * 0.43, 0.92, 0.055, 0.136, 0.07, SASH)
    f.rect(x, z + h, 1.28, 0.16, 0.02, 0.225, RED)
    f.rect(x, z - 0.07, 1.21, 0.07, 0.031, 0.243, STONE)


def _bond(f, start, top, d, limits):
    """Flush stretcher courses with mortar gaps, batched as coloured quads."""
    buckets = [[] for _ in range(4)]
    for i, z in enumerate(np.arange(start, top - 0.08, 0.08)):
        left, right = limits(z + 0.08)
        for j in range(46):
            x = 0.225 * j + 0.1125 * (i % 2)
            if x < left or x + 0.219 > right:
                continue
            buckets[(17 * i + 13 * j + i * j % 7) % 4].extend(
                [
                    (x, d, z),
                    (x + 0.219, d, z),
                    (x + 0.219, d, z + 0.073),
                    (x, d, z + 0.073),
                ]
            )
    for coords, color in zip(
        buckets, [(142, 61, 45), (150, 65, 50), (134, 56, 44), (139, 60, 47)]
    ):
        vertices = np.array(coords) @ f.axes + f.origin
        faces = np.arange(0, len(coords), 4)[:, None] + [0, 1, 2, 0, 2, 3]
        f.assembly.put(vertices, faces.reshape(-1, 3), color)


def _gable(f):
    x = 6.4
    # Concave shoulders lead into the arched blind niches and round date tablet.
    edge = [(3.78, 8.55), (3.78, 9.02)]
    for t in np.linspace(0.08, 1, 15):
        edge.append((3.78 - 1.47 * (3 * t * t - 2 * t**3), 9.02 + 2.35 * t))
    edge.extend([(2.31, 11.54), (2.12, 11.56)])
    edge.extend(
        (1.17 + 0.95 * (1 - t) ** 2, 11.56 + 1.38 * t) for t in np.linspace(0.1, 1, 10)
    )
    contour = [(x - a, z) for a, z in edge] + [(x + a, z) for a, z in reversed(edge)]
    f.shape(contour, -0.42, 0.46, BRICK)

    def limits(z):
        r = np.interp(z, *np.asarray(edge).T[::-1]) - 0.085
        return x - r, x + r

    _bond(f, 8.6, 12.84, 0.046, limits)
    for side in (-1, 1):
        for (a, z), (b, y) in pairwise(edge):
            f.line((x + side * a, z), (x + side * b, y), 0.068, 0.125, CAP)
        u = x + side * 0.96
        _sash(f, u, 8.62, 1.63)
        f.rect(u, 10.37, 0.14, 0.31, 0.12, 0.19, STONE)
        _arch(f, x + side * 0.535, 12.02, 0.465, 0.49, 0.048, 0.086, BRICK, RED)
    for z, w in [(8.41, 7.78), (11.29, 4.91), (12.87, 2.56)]:
        f.rect(x, z, w, 0.14, -0.42, 0.71, STONE)
        f.rect(x, z + 0.14, w + 0.07, 0.085, -0.44, 0.79, CAP)
    crown = _arc(x, 13.07, 0.88, 0.89)
    f.shape(crown, -0.4, 0.46, BRICK)
    f.shape(_arc(x, 13.07, 1.01, 1.02) + crown[::-1], -0.42, 0.64, CAP)
    f.rect(x, 13.15, 0.83, 0.4, 0.069, 0.077, STONE)


def build(m, p, h, tags):
    """The north face reads left to right from east to west. Heights above grade."""
    from .district import BASE, edges

    start, axis, width = max(
        (e for e in edges(p.exterior) if e[1][0] < -0.98), key=lambda e: e[2]
    )
    east = width - 10.2
    angle = degrees(atan2(axis[1], axis[0]))
    f = Face(m, *(start + east * axis), angle)
    f.origin[2] = BASE
    m.group = "Canute_wings"
    # Lower eastern zone and its recessed roof. The photo only covers its edge.
    f.rect(-east / 2, 0, east, 6.14, -16.9, 16.9, (178, 159, 136))
    f.rect(-east / 2, 6.14, east, 3.07, -16.9, 14.13, (162, 147, 128))
    f.rect(-east / 2, 9.21, east, 0.17, -16.9, 14.13, SLATE)
    for i in range(4):
        x = -east * (i + 0.5) / 4
        f.rect(x, 0.44, 1.45, 3.79, 0.015, 0.05, GLASS)
        _arch(f, x, 4.23, 0.725, 0.41, 0.02, 0.14)
        for z in (2.09, 4.17):
            f.rect(x, z, 1.46, 0.094, 0.07, 0.11, SASH)
        f.rect(x, 6.71, 1.13, 1.7, -2.77, 0.05, GLASS)
    f.rect(-east / 2, 5.84, east, 0.22, -0.03, 0.32, CAP)
    # West return behind the main elevation.
    f.rect(12.36, 0, 4.32, 9.42, -16.32, 5.39, BRICK)
    f.rect(12.36, 9.42, 4.32, 0.15, -16.32, 5.39, SLATE)
    m.group = "Canute_roofs"
    f.rect(5.1, 0, 10.2, 8.49, -16.9, 16.9, BRICK)
    f.shape([(0, 8.49), (6.16, 13.62), (10.2, 8.49)], -16.9, 14.43, SLATE)
    f.shape(
        [(2.68, 8.49), (2.68, 10.722), (6.16, 13.62), (10.2, 8.49)], -2.47, 2.12, SLATE
    )
    # Cross pitch behind the doorway with a round-headed dormer.
    side = Face(m, *f.origin[:2], angle - 90)
    side.origin[2] = BASE
    side.shape([(-8.33, 8.49), (-4.19, 13.07), (-0.05, 8.49)], -6.32, 6.32, SLATE)
    f.rect(1.35, 9.12, 1.34, 1.21, -2.43, 1.81, SASH)
    _arch(f, 1.35, 10.33, 0.58, 0.54, -0.63, 0.116, CAP)
    for x in (1.07, 1.63):
        f.rect(x, 9.26, 0.453, 0.95, -0.62, 0.051, GLASS)
        f.rect(x, 9.26, 0.035, 0.95, -0.565, 0.04, SASH)
    f.rect(6.16, 12.85, 0.91, 1.62, -3.6, 0.64, BRICK)
    f.rect(6.16, 14.47, 1.09, 0.23, -3.71, 0.88, CAP)
    m.group = "Canute_front"
    _bond(f, 0, 8.4, 0.007, lambda z: (0, 10.2))
    _bays(f)
    _sash(f, 1.34, 5.84, 1.23)
    for x in (4, 5.34, 7.46, 8.8):
        _sash(f, x, 5.18, 1.76)
    for x in (4.67, 8.13):
        f.rect(x, 7.18, 2.78, 0.1, 0.02, 0.29, RED)
        f.rect(x, 7.28, 2.91, 0.066, 0.02, 0.33, SLATE)
    for x in (2.74, 10.03):
        f.rect(x, 7.97, 0.31, 0.44, 0.015, 0.235, CAP)
        f.rect(x, 8.19, 0.39, 0.22, 0.017, 0.298, STONE)
    _gable(f)
    return 14.7
