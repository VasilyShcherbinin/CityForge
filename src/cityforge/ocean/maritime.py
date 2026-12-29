"""Two adjacent Canute Road frontages. See studies/ocean-village/maritime.md."""

import itertools
from math import atan2, degrees

import numpy as np

from cityforge.scene.details import Face

WIGHT = "way/184356097"
IDS = {WIGHT, "way/184356109"}
BUFF = (196, 162, 119)
GREY = (155, 141, 119)
STONE = (223, 213, 197)
IRON = (49, 52, 53)
OAK = (86, 56, 45)
SLATE = (84, 87, 92)


def _sash(f, x, z, w, h):
    f.rect(x, z, w + 0.14, h + 0.07, 0.01, 0.08, STONE)
    f.rect(x, z + 0.04, w, h - 0.04, 0.09, 0.034, (52, 66, 71))
    f.rect(x, z + 0.49 * h, w, 0.065, 0.125, 0.044, STONE)
    f.rect(x, z - 0.085, w + 0.28, 0.115, 0.02, 0.21, STONE)


def _pediment(f, x, z, w, r, d):
    f.shape([(x - w / 2, z), (x + w / 2, z), (x, z + r)], d, 0.095, STONE)
    f.rect(x, z - 0.16, w + 0.2, 0.2, d, 0.28, STONE)
    for k in (-1, 1):
        f.line((x + k * w / 2, z), (x, z + r), d + 0.15, 0.16, STONE)
        f.line((x + k * w * 0.32, z + 0.09), (x, z + r - 0.28), d + 0.113, 0.07, GREY)


def _door(f, x, z, w, h):
    f.rect(x, z, w, h, 0.01, 0.085, OAK)
    for a in (-0.24, 0.24):
        for i in range(3):
            f.rect(
                x + a * w,
                z + 0.18 + i * h / 3,
                0.385 * w,
                h * 0.24,
                0.095,
                0.048,
                (66, 40, 33),
            )
    f.rect(x, z + h, w + 0.2, 0.18, 0.04, 0.25, STONE)


def _maritime(f, w, z):
    pitch = w / 7
    x = w / 2
    for j in range(7):
        for floor in range(3):
            a = (j + 0.5) * pitch
            if j == 3 and floor == 0:
                _door(f, a, z + 0.15, 1.72, 3.13)
            else:
                _sash(f, a, z + 1.1 + 4.24 * floor, 1.36, 2.19)
    for j in range(8):
        a = 0.51 + (w - 1.02) * j / 7
        f.rect(a, z, 0.52, 12.54, 0, 0.18, BUFF)
        for b in (4.06, 12.27):
            f.rect(a, z + b, 0.78, 0.32, 0.12, 0.17, STONE)
        if j in (0, 7):
            for k in range(25):
                f.rect(a, z + k * 0.5, 0.92, 0.45, 0.18, 0.075, BUFF)
    for b, h in ((0.06, 0.22), (4.36, 0.56), (12.54, 0.48), (13.62, 0.16)):
        f.rect(x, z + b, w + 0.15, h, 0, 0.38, STONE)
    _pediment(f, x, z + 12.98, 10.2, 1.48, 0.33)
    for k in (-1, 1):
        a = x + k * 1.69
        f.rect(a, z, 0.53, 4.25, 0.19, 1.42, BUFF)
        f.rect(a, z + 4.05, 0.7, 0.29, 0.17, 1.54, STONE)
        for j in range(34):
            f.rect(a + k * (0.28 + j * 0.295), z, 0.041, 1.14, 1.1, 0.04, IRON)
        f.rect(x + k * 6.86, z + 1.14, 9.82, 0.06, 1.09, 0.07, IRON)
    f.rect(x, z + 4.34, 4.12, 0.56, 0, 1.7, STONE)
    _pediment(f, x, z + 4.93, 4.24, 1.2, 1.66)


def _wight(m, f, w, z, h):
    x = w / 2
    for j in range(5):
        a = (j + 0.5) * w / 5
        for floor in range(2):
            b = z + 0.84 + floor * 3.95
            if j == 2 and not floor:
                _door(f, a, z + 0.11, 1.46, 2.68)
                f.rect(a, b + 2.15, 0.94, 0.96, 0.11, 0.21, STONE)
            else:
                _sash(f, a, b, 1.23, 2.41)
                points = [
                    (a + u, b + 2.57 + 0.16 * (1 - (u / 0.79) ** 2))
                    for u in np.linspace(-0.79, 0.79, 9)
                ]
                for pt, q in itertools.pairwise(points):
                    f.line(pt, q, 0.21, 0.122, STONE)
    for b in (0.26, 4.1, 7.93, 8.25):
        f.rect(x, z + b, w + 0.2, 0.18, 0, 0.36, STONE)
    for a in (0.22, w * 0.4, w * 0.6, w - 0.22):
        f.rect(a, z, 0.4, 8.6, 0, 0.3, GREY)
        for k in range(17):
            f.rect(a, z + 0.5 * k, 0.47, 0.094, 0.29, 0.08, STONE)
    for a in (w * 0.26, w * 0.74):
        f.rect(a, z + 8.32, 1.53, 1.67, -1, 1.02, SLATE)
        _sash(f, a, z + 8.43, 1.01, 1.29)
    c = f.pos(x, z + 8.32, -0.87)
    m.drum(*c[:2], 0.91, z + 8.32, 0.23, z + h + 0.12, SLATE, n=18)
    m.drum(*c[:2], 0.19, z + h + 0.12, 0.025, z + h + 0.89, IRON)


def build(m, p, h, tags, raster):
    from .district import BASE, edges, sheet

    wight = tags["osm_id"] == WIGHT
    z = BASE
    top = 8.33 if wight else 14.58
    for a, u, w in edges(p.exterior):
        f = Face(m, *a, degrees(atan2(u[1], u[0])))
        m.group = "Maritime_brick"
        f.rect(w / 2, z, w, top, -0.11, 0.11, GREY if wight else BUFF)
        m.group = "Maritime_joinery"
        if u[0] < -0.98 and w > 10:
            if wight:
                _wight(m, f, w, z, h)
            else:
                _maritime(f, w, z)
        elif u[0] < -0.98 and w > 4:
            _door(f, w / 2, z + 0.1, 1.78, 3.22)
            f.rect(w / 2, z + 4.4, w, 0.37, 0, 0.38, STONE)
            for i in range(2):
                for k in (-1, 1):
                    _sash(f, w / 2 + k * 0.58, z + 5.4 + 4.15 * i, 0.66, 2.14)
        elif u[0] > 0.98:
            n = max(1, round(w / 3.4))
            for i in range(2 if wight else 3):
                for j in range(n):
                    _sash(f, w * (j + 0.5) / n, z + 1 + 4 * i, 1.28, 2)
    m.group = "Roofs"
    if wight:
        inner = p.buffer(-1.32, join_style="mitre")
        for a, u, w in edges(p.exterior):
            b = a + u * w
            # Corresponding corners of the inset roof rectangle.
            corners = np.asarray(inner.exterior.coords)
            c, d = [
                corners[np.linalg.norm(corners - point, axis=1).argmin()]
                for point in (b, a)
            ]
            m.put(
                [[*a, z + top], [*b, z + top], [*c, z + h], [*d, z + h]],
                [[0, 1, 2], [0, 2, 3]],
                SLATE,
            )
        sheet(m, inner, z + h, SLATE)
        return round(h + 0.89, 2)
    sheet(m, p, z + top, SLATE)
    return top
