"""Albert Road South, based on the 2018 Geograph view and EA roof samples."""

from itertools import pairwise
from math import atan2, degrees, pi

import numpy as np
import shapely as sh

from cityforge.scene.details import Assembly, Face

BRICK = (157, 130, 86)
CREAM = (231, 222, 207)
TRIM = (247, 242, 229)
JOINT = (175, 165, 149)
IRON = (49, 48, 51)
GLASS = (44, 54, 66)
RED = (125, 38, 32)


def _face(m, a, u):
    from .district import BASE

    f = Face(m, *a, degrees(atan2(u[1], u[0])))
    f.origin[2] = BASE
    return f


def _sash(f, x, z, w, h):
    f.rect(x, z, w + 0.2, h + 0.09, 0.05, 0.08, TRIM)
    f.rect(x, z + 0.03, w, h, 0.13, 0.025, GLASS)
    f.rect(x, z - 0.06, w + 0.33, 0.11, 0.05, 0.16, CREAM)
    for dx in (-w / 6, w / 6):
        f.rect(x + dx, z, 0.031, h, 0.155, 0.04, TRIM)
    for k in range(1, 4):
        f.rect(x, z + h * k / 4, w, 0.067 if k == 2 else 0.029, 0.155, 0.04, TRIM)


def _arch(f, x, z, w, h, rise):
    def arc(t):
        return [
            (x + (w / 2 + t) * np.cos(a), z + h - rise + (rise + t) * np.sin(a))
            for a in np.linspace(0, pi, 17)
        ]

    f.shape([(x - w / 2, z), (x + w / 2, z), *arc(0)], 0.064, 0.025, GLASS)
    f.shape(arc(0.175) + arc(0)[::-1], 0.05, 0.135, TRIM)
    for s in (-1, 1):
        f.rect(x + s * (w / 2 + 0.08), z, 0.16, h - rise, 0.05, 0.135, TRIM)
        f.rect(x + s * (w / 2 + 0.08), z + h - rise, 0.27, 0.086, 0.05, 0.18, CREAM)
    f.rect(x, z, 0.044, h, 0.089, 0.04, CREAM)
    f.rect(x, z + h - rise - 0.1, w, 0.065, 0.089, 0.04, TRIM)


def _base(f, w):
    f.rect(w / 2, 0, w, 3.62, 0, 0.055, CREAM)
    for z in np.arange(0.29, 3.58, 0.43):
        f.rect(w / 2, z, w, 0.032, 0.055, 0.007, JOINT)
    f.rect(w / 2, 3.62, w, 0.29, -0.02, 0.22, RED)
    f.rect(w / 2, 3.91, w, 0.065, 0, 0.24, TRIM)


def _front(f, w):
    _base(f, w)
    _sash(f, 2.19, 1.04, 1.33, 1.94)
    _arch(f, 6, 0.11, 2.25, 3.11, 0.53)
    f.rect(6, 0.11, 1.14, 2.47, 0.13, 0.034, (85, 51, 43))
    f.rect(6, 0.11, 0.038, 2.48, 0.164, 0.03, IRON)
    _arch(f, 9.75, 1.33, 1.26, 1.84, 0.55)
    f.rect(9.75, 1.23, 1.66, 0.1, 0.05, 0.175, CREAM)
    for x in (0.42, 3.96, 8.04, w - 0.42):
        f.rect(x, 3.96, 0.61, 5.35, 0, 0.18, CREAM)
        for z, b, h, d in [
            (9.18, 0.7, 0.13, 0.21),
            (9.32, 0.86, 0.19, 0.25),
            (9.51, 0.93, 0.09, 0.29),
        ]:
            f.rect(x, z, b, h, 0, d, TRIM)
    for x in (5.02, 6.98):
        for z in (4.02, 6.84):
            _arch(f, x, z, 0.67, 2.36, 0.385)
            f.rect(x, z + 0.9, 0.67, 0.038, 0.1, 0.04, TRIM)
            f.rect(x, z - 0.06, 1.05, 0.085, 0.05, 0.2, TRIM)
    for x in (2.15, 9.85):
        _sash(f, x, 4.14, 1.3, 2.14)
        _sash(f, x, 7.44, 1.31, 1.54)
        f.rect(x, 6.39, 1.79, 0.16, 0, 0.25, CREAM)
        f.rect(x, 9.05, 1.76, 0.23, 0, 0.19, CREAM)
        f.shape([(x - 0.98, 6.55), (x + 0.98, 6.55), (x, 7.14)], 0.03, 0.105, JOINT)
        for sign in (-1, 1):
            f.line((x + sign * 0.98, 6.55), (x, 7.14), 0.19, 0.113, TRIM)
    f.rect(w / 2, 9.6, w + 0.2, 0.28, 0, 0.27, CREAM)
    for x in np.arange(0.1, w, 0.24):
        f.rect(x, 9.78, 0.107, 0.14, 0.265, 0.125, TRIM)
    f.rect(w / 2, 9.92, w + 0.38, 0.13, 0, 0.45, TRIM)
    for x in (2.15, 6, 9.85):
        _sash(f, x, 10.27, 1.27, 0.95)


def _escape(m, side):
    # The stair is visible above the annex. Landings and rise are inferred.
    m.group = "Albert_ironwork"
    center = side.pos(4.45, 0, 1)
    m.drum(*center[:2], 0.082, center[2] + 4, 0.082, center[2] + 11, IRON)
    for z in (6.8, 9.95):
        side.rect(3.93, z, 1.87, 0.11, 0, 1.04, IRON)
        side.rect(3.93, z + 0.95, 1.87, 0.052, 1, 0.052, IRON)
        for x in np.linspace(3.03, 4.83, 11):
            side.rect(x, z, 0.032, 0.95, 1, 0.032, IRON)
    prev = None
    for i in range(35):
        a = i * 2 * pi / 17
        z = center[2] + 4.13 + i * 0.17
        pt = center[:2] + 0.81 * np.array([np.cos(a), np.sin(a)])
        step = Face(m, *center[:2], degrees(a))
        step.rect(0.415, z, 0.83, 0.045, -0.15, 0.3, IRON)
        m.beam((*pt, z), (*pt, z + 0.92), 0.024, IRON)
        if prev is not None:
            m.beam(prev, (*pt, z + 0.92), 0.046, IRON)
        prev = (*pt, z + 0.92)


def build(m, p, h, tags):
    from .district import BASE, edges

    a, u, w = min(edges(p.exterior), key=lambda edge: edge[1][1])
    house = Assembly()
    f = _face(house, a, u)
    side = _face(house, a + w * u, [-u[1], u[0]])
    d = p.area / w
    eave = 11.52
    house.group = "Albert_house"
    f.rect(w / 2, 0, w, eave, -d, d, BRICK)
    _front(f, w)
    side.rect(d / 2, 3.98, d, eave - 3.98, 0, 0.042, (120, 117, 116))
    for z in (4.22, 7.1, 10.17):
        for x in (3.3, 4.91):
            _sash(side, x, z, 0.79, 1.29 if z > 10 else 2.02)
    _escape(house, side)

    # Fit the upper storeys to the estimated hip while retaining a continuous
    # horizontal band across the separately mapped, low sign wing.
    band = BASE + 3.975
    scale = (10.85 - 3.975) / (eave - 3.975)
    for group, parts in house.parts.items():
        m.group = group
        for vertices, faces, colour in parts:
            vertices[:, 2] += np.maximum(vertices[:, 2] - band, 0) * (scale - 1)
            m.put(vertices, faces, colour)
    f = _face(m, a, u)
    eave = 10.85
    m.group = "Albert_roof"
    e = [
        f.pos(x, eave, y)
        for x, y in [
            (-0.11, 0.11),
            (w + 0.11, 0.11),
            (w + 0.11, -d - 0.11),
            (-0.11, -d - 0.11),
        ]
    ]
    r = [f.pos(x, h, -d * 0.585) for x in (4.9, w - 1.11)]
    m.put(
        e + r,
        [[0, 1, 5], [0, 5, 4], [1, 2, 5], [2, 3, 4], [2, 4, 5], [3, 0, 4]],
        (64, 63, 67),
    )
    for i in range(4):
        m.beam(e[i], e[(i + 1) % 4], 0.108, IRON)
        m.beam(e[i], r[int(i in (1, 2))], 0.091, (89, 86, 80))
    m.beam(*r, 0.112, IRON)
    f.rect(w - 3.1, 12, 0.71, 2.02, -d / 2 - 1.25, 2.5, CREAM)
    f.rect(w - 3.1, 14.02, 0.86, 0.18, -d / 2 - 1.34, 2.68, BRICK)
    for t in np.linspace(-1, 1, 5):
        x, y, z = f.pos(w - 3.1, 14.2, t - d / 2)
        m.drum(x, y, 0.14, z, 0.127, z + 0.33, (157, 88, 58))
    return 14.53


def _sign(f, w):
    f.rect(w / 2, 4.12, w - 0.25, 1.07, 0, 0.155, TRIM)
    f.rect(w / 2, 4.23, w - 0.47, 0.85, 0.155, 0.062, RED)
    strokes = {
        "T": "0424 1410",
        "H": "0004 2024 0222",
        "E": "24040020 0222",
        "R": "0004242202 1220",
        "O": "0004242000",
        "Y": "041224 1210",
        "A": "001420 0222",
        "L": "040020",
        "B": "0004242202 222000",
    }
    for i, c in enumerate("THE ROYAL ALBERT HOTEL"):
        for path in strokes.get(c, "").split():
            pts = [
                (
                    w / 2 + (i - 10.5) * 0.248 + 0.082 * (int(x) - 1),
                    4.49 + int(y) * 0.088,
                )
                for x, y in zip(path[::2], path[1::2])
            ]
            for a, b in pairwise(pts):
                if a != b:
                    f.line(a, b, 0.227, 0.032, TRIM)


def block(m, p, h, tags):
    """The sign wing and neighbouring house occupy the outer block's street edge."""
    from .district import BASE, QUAD, edges, polygons, sheet, surface

    fronts = sorted(
        ((a, u, w) for a, u, w in edges(p.exterior) if u[1] < -0.98 and a[0] < -68),
        key=lambda v: -v[0][1],
    )
    (a, u, w), (b, v, k) = fronts[:2]
    n = np.array([-u[1], u[0]])
    m.group = "Albert_wings"

    # Cross sections behind the frontage and rear annex are inferred from the DSM.
    def section(lo, hi):
        return sh.Polygon(
            [a + u * x + n * y for x, y in [(lo, -5), (hi, -5), (hi, 25), (lo, 25)]]
        )

    for lo, hi, top in [(-20, 0, 5.54), (0, w, 3.99), (w, 45, 7.46)]:
        for part in polygons(p.intersection(section(lo, hi), grid_size=0.001)):
            sheet(m, part, BASE + top, (94, 90, 85))
            for q, t, l in edges(part.exterior):
                m.put(surface(q, t, l, BASE, top), QUAD, CREAM)
    f = _face(m, a, u)
    _base(f, w)
    f.rect(w / 2, 3.98, w, 1.34, -0.23, 0.27, CREAM)
    f.rect(w / 2, 5.31, w, 0.1, -0.29, 0.4, TRIM)
    _arch(f, 1.54, 0.08, 0.88, 2.98, 0.24)
    f.rect(w - 1.6, 0.08, 1.14, 2.37, 0.055, 0.04, JOINT)
    f.rect(w - 1.6, 0.08, 0.98, 2.29, 0.095, 0.044, CREAM)
    _sign(f, w)
    neighbor = _face(m, b, v)
    for x in (1.47, 3.92):
        _sash(neighbor, x, 4.06, 1.15, 1.59)
    _sash(neighbor, 1.47, 0.93, 1.16, 1.78)
    neighbor.rect(3.92, 0, 1.27, 2.9, 0, 0.095, TRIM)
    neighbor.rect(3.92, 0, 0.98, 2.67, 0.095, 0.065, IRON)
    neighbor.rect(3.92, 2.84, 1.65, 0.14, 0, 0.36, CREAM)
    for x in (0.2, k - 0.2):
        neighbor.rect(x, 0, 0.35, 6.59, 0, 0.115, JOINT)
    for z in (6.41, 7.39):
        neighbor.rect(k / 2, z, k, 0.13, 0, 0.2, IRON)
    return 7.52
