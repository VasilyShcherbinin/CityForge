"""Exterior studies from the photographs in photos/civic-check.json."""

from itertools import pairwise

import numpy as np
import shapely as sh

from .district import BASE, edges, polygons, sheet
from .landmarks import _round_head
from .roofs import _pitch
from .streets import DARK, WHITE, drawing, panel, window
from .venues import _letters

BAND = "way/100410612"
CLOCK = "way/251430771"
HALL = "way/185279822"
GATE = "way/519439070"
WEST = "way/27341565"
TUDOR = "way/27341611"
FLANKS = "way/251430777"
IDS = {BAND, FLANKS, CLOCK, HALL, GATE, WEST, TUDOR}
LEAD = (78, 82, 90)
LIME = (203, 188, 156)
BRICK = (150, 77, 57)


def _band(m, p):
    xy = np.asarray(p.exterior.coords)[:-1]
    center = xy.mean(axis=0)
    m.group = "Joinery"
    for v in xy:
        m.drum(*v, 0.1, BASE, 0.074, BASE + 2.45, (128, 37, 40))
        for h in [0, 0.5, 2.19]:
            m.drum(*v, 0.12, BASE + h, 0.12, BASE + h + 0.12, (165, 54, 44))

    def ring(scale, z):
        return [(*(center + (v - center) * scale), BASE + z) for v in xy]

    m.group = "Cladding"
    for a, b in zip([1.13, 0.69, 0.32], [0.69, 0.32, 0.02], strict=True):

        def height(r):
            return 2.37 + 1.91 * (1 - r / 1.13) ** 1.6

        m.loft(ring(a, height(a)), ring(b, height(b)), (107, 116, 122))
    m.drum(*center, 0.065, BASE + 4.19, 0.02, BASE + 4.75, DARK)
    return 4.75


def _clock(m, p):
    center = np.array(p.centroid.coords[0])
    for a, u, w in edges(p.exterior):
        f = drawing(m, a + u * w / 2, u)
        f.origin[2] = BASE
        m.group = "Stonework"
        # The dial faces sit flush with the surrounding H-shaped buttresses.
        f.rect(0, 0, w, 47, -0.25, 0.25, LIME)
        depth = 3.52 if abs(u[1]) > 0.5 else 3.1
        f.rect(0, 0, w, 47, 0, depth, LIME)
        f.origin = f.pos(0, 0, depth)
        for x in (-1, 1):
            f.rect(x * (w / 2 - 0.21), 0, 0.42, 52.8, 0, 0.18, WHITE)
            for z in range(17, 43, 6):
                panel(f, x * w * 0.23, z, 0.23, 1.36, 0.04, DARK)
        for z in (41.9, 46.65, 52.5):
            f.rect(0, z, w + 0.58, 0.36, -0.32, 0.73, WHITE)
        r = min(1.97, w * 0.39)
        f.circle(0, 44.4, r, 0.04, 0.12)
        for angle in np.arange(12) * np.pi / 6:
            v = np.array([np.sin(angle), np.cos(angle)])
            f.line(
                v * r * 0.77 + [0, 44.4], v * r * 0.97 + [0, 44.4], 0.2, 0.085, WHITE
            )
        for x, y in [(-0.5, 0.34), (0.57, 0.49)]:
            f.line((0, 44.4), (x * r, 44.4 + y * r), 0.23, 0.13, WHITE)
        for x in (-0.5, 0.5):
            f.rect(x * w * 0.55, 47, 0.27, 5.5, 0, 0.12, LIME)

    def top(scale, z):
        return [
            (*(center + (v - center) * scale), BASE + z)
            for v in np.asarray(p.exterior.coords)[:-1]
        ]

    m.loft(top(1, 46.9), top(1, 47.05), DARK)
    m.loft(top(2.55, 52.8), top(0.06, 54.75), (83, 112, 107))
    return 54.75


def _hall(m, p):
    for a, u, w in edges(p.exterior):
        f = drawing(m, a + u * w / 2, u)
        f.origin[2] = BASE
        m.group = "Masonry"
        f.rect(0, 0, w, 9, -0.12, 0.12, BRICK)
        if w < 3:
            continue
        # Flat sashes with segmental pediments on the brick wings.
        m.group = "Stonework"
        for z, height, d in (
            (0.19, 0.41, 0.15),
            (8.04, 0.54, 0.17),
            (8.61, 0.14, 0.3),
            (8.85, 0.15, 0.38),
        ):
            f.rect(0, z, w, height, 0, d, LIME)
        n = max(1, round(w / 3.55))
        for i in range(n):
            x = w * ((i + 0.5) / n - 0.5)
            window(f, x, 5.39, 1.36, 1.97, trim=LIME)
            window(f, x, 0.99, 1.36, 2.68, trim=LIME)
            for z in (1.57, 2.13, 5.89, 6.34):
                panel(f, x, z, 1.34, 0.037, 0.08, LIME)
            f.rect(x, 3.78, 1.81, 0.16, 0, 0.31, LIME)
            t = np.linspace(0, np.pi, 13)
            f.shape(
                [(x + 0.84 * np.cos(v), 3.95 + 0.58 * np.sin(v)) for v in t],
                0,
                0.19,
                LIME,
            )
            f.shape(
                [(x + 0.62 * np.cos(v), 3.97 + 0.39 * np.sin(v)) for v in t],
                0.19,
                0.03,
                (163, 145, 112),
            )
            if i % 2 == 0:
                f.rect(x - w / (2 * n) + 0.13, 0.62, 0.29, 7.4, 0, 0.12, BRICK)
    m.group = "Roofs"
    sheet(m, p, BASE + 9, LEAD)
    for piece in polygons(p.intersection(sh.box(-492, 678, -449, 704))):
        _pitch(m, piece, np.array([0.0, 1.0]), 691, 13, 9, 6, LEAD, BRICK)
    m.group = "Stonework"
    x, y = -492, 690
    m.drum(x, y, 5.3, BASE + 8.7, 5.3, BASE + 15, LIME, 12)
    m.drum(x, y, 5.55, BASE + 14.6, 5.55, BASE + 15.1, WHITE, 12)
    for i in range(6):
        r = i * np.pi / 12
        s = r + np.pi / 12
        m.drum(
            x,
            y,
            5.2 * np.cos(r),
            BASE + 15 + 5.2 * np.sin(r),
            max(0.06, 5.2 * np.cos(s)),
            BASE + 15 + 5.2 * np.sin(s),
            LEAD,
            24,
        )
    # Dormer oculi in stone surrounds and standing ribs on the lead dome.
    for i in range(12):
        theta = i * np.pi / 6
        radial = np.array([np.cos(theta), np.sin(theta)])
        if i % 3 == 0:
            o = drawing(
                m, np.array([x, y]) + radial * 5.2, np.array([-radial[1], radial[0]])
            )
            o.origin[2] = BASE
            o.circle(0, 15.54, 0.59, 0.04, 0.24)
            for angle in np.arange(4) * np.pi / 4:
                v = 0.56 * np.array([np.cos(angle), np.sin(angle)])
                o.line([0, 15.54] - v, [0, 15.54] + v, 0.106, 0.047, LIME)
        m.group = "Roof_tiles"
        points = [
            [
                *(np.array([x, y]) + radial * 5.2 * np.cos(v)),
                BASE + 15 + 5.2 * np.sin(v),
            ]
            for v in np.linspace(0, np.pi / 2 - 0.14, 7)
        ]
        for start, end in pairwise(points):
            m.beam(start, end, 0.072, DARK)
    f = drawing(m, np.array([-499.6, 690]), np.array([0.0, -1.0]))
    f.origin[2] = BASE
    m.group = "Masonry"
    f.rect(0, 0, 13.22, 11.68, -4.47, 4.47, BRICK)
    m.group = "Stonework"
    for z, w, h, d in (
        (0.13, 13.4, 0.37, 0.22),
        (2.58, 13.35, 0.52, 0.32),
        (10.76, 13.61, 0.21, 0.39),
        (11.01, 13.79, 0.2, 0.51),
        (11.24, 13.26, 0.82, 0.23),
        (12.1, 13.56, 0.24, 0.43),
    ):
        f.rect(0, z, w, h, -0.27, d + 0.27, LIME)
    # Stone piers stand proud of the main glazing and the two outer lights.
    for side in (-1, 1):
        for dx in (3.39, 6.23):
            f.rect(side * dx, 0.46, 0.68, 10.32, 0, 0.34, LIME)
            f.rect(side * dx, 0.4, 0.82, 2.51, 0, 0.42, LIME)
            f.rect(side * dx, 10.41, 0.88, 0.28, 0, 0.47, LIME)
        x = side * 4.77
        panel(f, x, 3.58, 1.36, 5.24, 0.041, DARK, "Glass")
        _round_head(f, x, 8.82, 0.68, 0.77, 0.19, 0.28, LIME)
        f.rect(x, 3.54, 0.071, 5.97, 0.063, 0.091, LIME)
        for z in (4.7, 6.24, 7.65, 8.8):
            f.rect(x, z, 1.44, 0.075, 0.06, 0.074, LIME)
        for dx in (-0.76, 0.76):
            f.rect(x + dx, 3.23, 0.16, 5.61, 0, 0.24, LIME)
    m.group = "Glass"
    panel(f, 0, 0, 6.06, 2.56, 0.057, DARK, "Glass")
    for x in (-1.47, 0, 1.47):
        window(f, x, 0.19, 1.24, 1.73, 0.066, LIME)
    f.rect(0, 3.02, 6.04, 1.1, 0, 0.37, WHITE)
    _letters(f, "CENTRAL HALL", 0, 3.28, 0.416, 0.143, DARK)
    panel(f, 0, 4.14, 5.48, 2.84, 0.042, DARK, "Glass")
    _round_head(f, 0, 6.98, 2.74, 2.73, 0.26, 0.38, LIME, segments=23)
    for side in (-1, 1):
        f.rect(side * 2.87, 4.14, 0.26, 2.86, 0, 0.38, LIME)
        f.rect(side * 1.29, 4.11, 0.24, 5.28, 0, 0.29, LIME)
        f.rect(side * 2.03, 4.11, 0.061, 4.65, 0.08, 0.11, LIME)
    f.rect(0, 5.51, 5.55, 0.19, 0, 0.24, LIME)
    f.rect(0, 6.96, 5.52, 0.1, 0, 0.22, LIME)
    f.rect(0, 4.14, 0.11, 5.32, 0, 0.23, LIME)
    for i in range(-20, 21):
        f.rect(i * 0.32, 10.57, 0.13, 0.19, 0.03, 0.3, LIME)
    return 20.2


def _west(m, p):
    _, u, length = max(edges(p.minimum_rotated_rectangle.exterior), key=lambda e: e[2])
    width = p.minimum_rotated_rectangle.area / length
    f = drawing(m, np.array(p.centroid.coords[0]), np.array([-u[1], u[0]]))
    f.origin[2] = BASE
    m.group = "Stonework"
    # Cut the through passage across the entire gatehouse.
    w = width / 2
    f.shape(
        [
            (-w, 0),
            (-1.55, 0),
            (-1.55, 2.4),
            (-1.31, 3.12),
            (-0.8, 3.68),
            (0, 4.24),
            (0.8, 3.68),
            (1.31, 3.12),
            (1.55, 2.4),
            (1.55, 0),
            (w, 0),
            (w, 9.85),
            (-w, 9.85),
        ],
        -length / 2,
        length,
        (166, 157, 137),
    )
    for sign in [-1, 1]:
        for z in (5.6, 7.82):
            f.rect(0, z, 0.53, 1.38, sign * length / 2 - 0.03, 0.06, DARK)
        for x in [-w + 0.45, 0, w - 0.45]:
            f.rect(x, 9.85, 1.05, 0.75, sign * length / 2 - 0.41, 0.85, LIME)
        for v in np.linspace(-length / 2, length / 2, 5)[1:-1]:
            f.rect(sign * (w - 0.32), 9.85, 0.7, 0.75, v - 0.5, 1, LIME)
    return 10.6


def _tudor(m, p):
    _, u, length = max(edges(p.minimum_rotated_rectangle.exterior), key=lambda e: e[2])
    axis = np.array([-u[1], u[0]])
    for a, v, w in edges(p.exterior):
        f = drawing(m, a, v)
        f.origin[2] = BASE
        m.group = "Stonework"
        f.rect(w / 2, 0, w, 2.65, -0.09, 0.09, LIME)
        f.rect(w / 2, 2.65, w, 5.2, -0.09, 0.09, WHITE)
        m.group = "Joinery"
        n = max(1, round(w / 2.25))
        for z in [2.65, 5.15, 7.68]:
            f.rect(w / 2, z, w, 0.17, 0, 0.12, DARK)
        for j in range(n):
            x = j * w / n
            f.rect(x, 2.65, 0.16, 5.18, 0, 0.13, DARK)
            f.line((x, 7.68), (x + w / n * 0.43, 5.3), 0.06, 0.105, DARK)
            for z in (3, 5.75):
                if j % 2:
                    window(f, x + w / n * 0.6, z, 0.82, 1.5, trim=DARK)
    _pitch(
        m,
        p,
        axis,
        np.array(p.centroid.coords[0]) @ axis,
        p.minimum_rotated_rectangle.area / (length * 2),
        7.85,
        3.6,
        (130, 78, 54),
        WHITE,
        group="Roof_tiles",
    )
    return 11.45


def build(m, p, h, tags, eye):
    key = tags["osm_id"]
    if key == WEST:
        return _west(m, p)
    if key == TUDOR:
        return _tudor(m, p)
    if key == BAND:
        return _band(m, p)
    if key == FLANKS:
        m.group = "Stonework"
        sheet(m, p, BASE + 47, LIME)
        for a, u, w in edges(p.exterior):
            f = drawing(m, a, u)
            f.rect(w / 2, BASE, w, 47, -0.16, 0.16, LIME)
            if w > 10:
                for x in (1, w - 1):
                    f.rect(x, BASE, 1.62, 52.8, -1.8, 2, WHITE)
                f.rect(w / 2, BASE + 52.4, w, 0.42, -2, 2.2, LIME)
        return 52.82
    if key == CLOCK:
        return _clock(m, p)
    if key == HALL:
        return _hall(m, p)
    assert key == GATE
    m.group = "Stonework"
    sheet(m, p, BASE + 12.8, LEAD)
    for a, u, w in edges(p.exterior):
        f = drawing(m, a + u * w / 2, u)
        f.origin[2] = BASE
        m.group = "Stonework"
        f.rect(0, 0, w, 13.3, -0.2, 0.2, (156, 145, 121))
        f.rect(0, 4.5, w + 0.2, 0.26, 0, 0.2, LIME)
        for sign in [-1, 1]:
            f.rect(sign * (w / 2 - 0.58), 0, 1.14, 14, -0.55, 0.74, LIME)
            panel(f, sign * 1.46, 7, 0.2, 1.13, 0.04, DARK)
        if u[0] > 0.8:
            f.arch(0.5, 0, 1.47, 2.66, 0.23)
    return 14
