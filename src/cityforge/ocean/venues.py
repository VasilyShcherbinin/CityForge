"""Canute Road public house and converted dock sheds. See venues.md."""

from itertools import pairwise
from math import atan2, degrees

import numpy as np

from cityforge.scene.details import Face

PUB = "way/185004142"
BACARO = "way/217751346"
IDS = {PUB, BACARO, "way/217751059"}
RED = (161, 78, 50)
INK = (40, 42, 42)
SLATE = (79, 77, 79)
WHITE = (227, 223, 207)
CREAM = (207, 199, 178)
GREEN = (60, 90, 49)


def _letters(f, word, x, z, d, s, color):
    shapes = {
        "A": "001420 0222",
        "B": "000414231202 12211000",
        "C": "24040020",
        "E": "24040020 0212",
        "F": "000424 0212",
        "G": "240400202212",
        "I": "1410 0020 0424",
        "L": "040020",
        "N": "00042024",
        "O": "0004242000",
        "R": "0004242202 0220",
        "T": "0424 1410",
    }
    for i, c in enumerate(word):
        for line in shapes.get(c, "").split():
            pts = [
                (
                    x
                    + (-s if d < 0 else s) * (3 * i + int(a) - (len(word) * 3 - 1) / 2),
                    z + s * int(b),
                )
                for a, b in zip(line[::2], line[1::2])
            ]
            for start, end in pairwise(pts):
                f.line(start, end, d, s * 0.42, color)


def _sash(f, x, z, w, h, c=INK, d=0):
    f.assembly.group = "Glass"
    f.rect(x, z, w, h, d + 0.012, 0.045, (44, 62, 73))
    f.assembly.group = "Joinery"
    for i in (-0.5, 0.5):
        f.rect(x + i * w, z, 0.055, h, d + 0.04, 0.08, c)
    for i in (0, 0.5, 1):
        f.rect(x, z + h * i, w + 0.055, 0.05, d + 0.04, 0.08, c)
    f.rect(x, z - 0.09, w + 0.21, 0.09, d + 0.03, 0.17, CREAM)


def _pub(f, end, w):
    m = f.assembly
    m.group = "Stonework"
    f.rect(w / 2, 0, w, 12, -13.09, 13.09, WHITE)
    f.rect(w / 2, 0, w, 9.76, -17.68, 4.59, WHITE)
    # Step the rear down to the lower extension.
    # The upper side walls and pitched roof stop short of the back court.
    m.group = "Roof_tiles"
    end.shape([(0, 12), (8.9, 12), (4.5, 14.32)], -w, w, SLATE)
    m.group = "Masonry"
    for x in (0.61, w - 0.55):
        f.rect(x, 13.35, 0.59, 1.47, -4.8, 0.8, RED)
        f.rect(x, 14.82, 0.7, 0.14, -4.85, 0.9, INK)
        for dx in (-0.145, 0.145):
            f.rect(x + dx, 14.96, 0.16, 0.36, -4.5, 0.16, RED)
    m.group = "Stonework"
    for z, t in [(12, 0.23), (12.23, 0.09), (3.59, 0.21)]:
        f.rect(w / 2, z, w + 0.15, t, 0, 0.26, CREAM)
    for x in (1.69, 3.37):
        _sash(f, x, 7.91, 0.84, 1.63, WHITE)
        _sash(f, x, 10.78, 0.79, 0.99, WHITE)
    _letters(f, "FROG FRIGATE", w / 2, 10.06, 0.08, 0.108, (121, 120, 96))
    for x in (0.46, 2.45, 4.43):
        f.rect(x, 7.37, 0.15, 0.33, 0.02, 0.22, INK)
    # Projecting rectangular oriel, bracket and cornice.
    f.rect(w / 2, 4.31, 2.34, 2.76, 0, 0.61, WHITE)
    f.rect(w / 2, 7.07, 2.72, 0.15, 0, 0.83, CREAM)
    f.rect(w / 2, 4.13, 2.54, 0.18, 0, 0.69, CREAM)
    _sash(f, w / 2, 4.42, 1.41, 2.47, WHITE, 0.62)
    f.rect(w / 2, 3.8, 1.73, 0.33, 0, 0.4, CREAM)
    f.rect(w / 2, 0, w, 3.57, 0, 0.18, GREEN)
    for i in range(39):
        f.rect(0.1 + i * 0.132, 0.06, 0.032, 3.47, 0.18, 0.033, (47, 74, 42))
    _sash(f, 1.54, 1.16, 1.88, 1.24, GREEN, 0.23)
    f.rect(1.54, 1.16, 0.055, 1.27, 0.28, 0.06, INK)
    f.rect(3.91, 0.42, 1.22, 2.2, 0.22, 0.05, INK)
    f.rect(3.91, 0.46, 1.09, 1.94, 0.275, 0.055, (70, 94, 49))
    for i in range(3):
        f.rect(3.91, 0.14 * i, 1.57, 0.14, 0.18, 1.14 - 0.28 * i, CREAM)
    return 15.32


def _shed(f, end, w, office):
    m = f.assembly
    start = 9.23 if office else 0
    length = w - start
    m.group = "Masonry"
    f.rect(start + length / 2, 0, length, 3.6, -11.09, 11.09, RED)
    if office:
        f.rect(start / 2, 0, start, 5.46, -5.44, 5.44, RED)
        m.group = "Roof_tiles"
        end.shape([(0, 5.46), (5.44, 5.46), (2.72, 6.98)], -w, start, SLATE)
        m.group = "Masonry"
        for x, y in ((0.46, 2.72), (6.73, 0.82)):
            f.rect(x, 5.47, 0.65, 2.53, -y - 0.36, 0.72, RED)
            f.rect(x, 8, 0.79, 0.15, -y - 0.43, 0.86, (104, 57, 44))
        for x in (1.12, 2.64, 5.11, 7.49):
            _sash(f, x, 3.69, 0.84, 1.53)
            _sash(f, x, 1.13, 1.35 if x > 7 else 0.84, 1.06 if x > 7 else 1.55)
        for x in (23.45, 26.61):
            _sash(f, x, 1.08, 1.4, 1.47)
            f.rect(x, 1.08, 0.058, 1.49, 0.061, 0.065, INK)
        f.rect(14.44, 2.47, 3.51, 0.83, 0, 0.14, INK)
        _letters(f, "BACARO", 14.44, 2.75, 0.16, 0.07, WHITE)
    else:
        for x in (22.5, 24.71):
            _sash(f, x, 1.04, 1.06, 1.57)
        f.rect(8.4, 3.15, 6.6, 0.47, 0, 0.22, INK)
        _letters(f, "OCEAN GRILL", 8.4, 3.23, 0.27, 0.08, (217, 62, 32))
    m.group = "Roof_tiles"
    end.shape(
        [(0, 3.6), (11.09, 3.6), (7.16, 5.93), (3.93, 5.93)], -length, length, SLATE
    )
    # The shared clerestory ends short of both outside gables in the DSM.
    offset = 3.7
    if office:
        start += offset
    length -= offset
    m.group = "Glass"
    f.rect(start + length / 2, 5.93, length, 1.11, -7.16, 3.23, (43, 54, 58))
    m.group = "Roof_tiles"
    end.shape([(3.76, 7.04), (7.33, 7.04), (5.545, 7.94)], start - w, length, SLATE)
    m.group = "Joinery"
    n = round(length / 0.58)
    for x in np.linspace(start, start + length, n + 1):
        for depth in (3.89, 7.19):
            f.rect(x, 5.93, 0.055, 1.11, -depth - 0.035, 0.07, INK)
    for depth in (3.93, 7.16):
        f.rect(start + length / 2, 6.99, length, 0.105, -depth - 0.13, 0.26, INK)
    start = 9.23 if office else 0
    length = w - start
    # Marina-facing doors and factory glazing.
    for x in np.linspace(start + 1.82, w - 1.82, round(length / 3.55)):
        f.rect(x, 0.24, 3.27, 3, -11.22, 0.13, INK)
        m.group = "Glass"
        f.rect(x, 0.53, 3.1, 2.62, -11.26, 0.04, (56, 86, 94))
        m.group = "Joinery"
        for a in (-0.79, 0, 0.79):
            f.rect(x + a, 0.5, 0.055, 2.68, -11.31, 0.065, INK)
        f.rect(x, 2.58, 3.1, 0.07, -11.31, 0.065, INK)
    if not office:
        f.rect(13.6, 3.88, 5.51, 2.68, -11.5, 0.19, (153, 89, 61))
        for i, word in enumerate(("GRILL", "OCEAN")):
            _letters(f, word, 13.6, 4.14 + i * 1.15, -11.56, 0.16, INK)
    return 8.15 if office else 7.94


def build(m, p, h, tags, raster):
    from .district import BASE, edges

    key = tags["osm_id"]
    a, u, w = min(edges(p.exterior), key=lambda e: -e[1][0] if key == PUB else e[1][0])
    angle = degrees(atan2(u[1], u[0]))
    f = Face(m, *a, angle)
    end = Face(m, *(a + w * u), angle + 90)
    f.origin[2] = end.origin[2] = BASE
    if key == PUB:
        return _pub(f, end, w)
    return _shed(f, end, w, key == BACARO)
