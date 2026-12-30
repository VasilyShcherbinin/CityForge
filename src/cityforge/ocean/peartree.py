"""Pear Tree Church and the converted Woolston library, eastern survey sector."""

from itertools import pairwise

import numpy as np

from cityforge.scene.details import pointed

from .district import BASE, QUAD, edges, sheet, surface
from .streets import DARK, RED, WHITE, drawing, panel, window
from .venues import _letters

CHURCH = "way/66084295"
LIBRARY = "way/810251096"
IDS = {CHURCH, LIBRARY}
FLINT = (159, 152, 139)
TRIM = (207, 199, 180)
ROOF = (81, 80, 81)
PANE = (41, 55, 61)


def lancet(f, x, height, count):
    width = 0.58 * count + 0.18
    for c, w, h, d, group in [
        (TRIM, width + 0.31, height + 0.24, 0.015, "Stonework"),
        (PANE, width, height, 0.085, "Glass"),
    ]:
        f.assembly.group = group
        f.shape([(x + u, BASE + 1.42 + z) for u, z in pointed(w, h)], d, 0.06, c)
    for i in range(1, count):
        panel(
            f,
            x + width * (i / count - 0.5),
            BASE + 1.42,
            0.078,
            height - width * 0.54,
            0.16,
            TRIM,
        )
    # Branching heads above the individual mullions.
    f.assembly.group = "Stonework"
    spring = BASE + 1.42 + height - width * 0.54
    for bay in range(count):
        centre = x + width * ((bay + 0.5) / count - 0.5)
        for side in (-1, 1):
            f.line(
                (centre + side * width / (2 * count), spring),
                (centre, spring + 0.32),
                0.16,
                0.069,
                TRIM,
            )
    if count >= 3:
        radius = width * 0.118
        for a, b in pairwise(np.linspace(0, 2 * np.pi, 13)):
            f.line(
                (x + radius * np.cos(a), spring + 0.34 + radius + radius * np.sin(a)),
                (x + radius * np.cos(b), spring + 0.34 + radius + radius * np.sin(b)),
                0.16,
                0.064,
                TRIM,
            )
    f.rect(x, BASE + 1.28, width + 0.42, 0.16, 0, 0.24, TRIM)


def gable(f, width, depth, high):
    # Gable front at depth zero, rear against a crossing or another range.
    m = f.assembly
    e = BASE + 5.0
    top = BASE + high
    m.group = "Stonework"
    m.put([f.pos(0, e), f.pos(width, e), f.pos(width / 2, top)], [[0, 1, 2]], FLINT)
    m.put(
        [f.pos(0, e, -depth), f.pos(width / 2, top, -depth), f.pos(width, e, -depth)],
        [[0, 1, 2]],
        FLINT,
    )
    m.group = "Roof_tiles"
    for x, y, h, k in [(0, width / 2, e, top), (width / 2, width, top, e)]:
        m.put(
            [
                f.pos(x, h, 0.065),
                f.pos(y, k, 0.065),
                f.pos(y, k, -depth),
                f.pos(x, h, -depth),
            ],
            QUAD,
            ROOF,
        )
        f.line((x, h), (y, k), 0.08, 0.18, TRIM)
    m.beam(f.pos(width / 2, top), f.pos(width / 2, top, -depth), 0.13, (147, 96, 72))


def church(m, p):
    # ENU edge midpoints pin the roof runs without depending on ring order.
    sides = list(edges(p.exterior))
    for a, u, w in sides:
        m.group = "Stonework"
        m.put(surface(a, u, w, BASE, 5), QUAD, FLINT)
        f = drawing(m, a, u)
        f.rect(w / 2, BASE, w, 0.38, 0, 0.15, (121, 117, 110))
        if w > 5 and (abs(u[0]) > 0.98 or (1123 < a[0] < 1126 and u[1] < -0.98)):
            for x in np.linspace(1.7, w - 1.7, max(2, round(w / 3.6))):
                lancet(f, x, 2.81, 2)
        if w > 5:
            for x in [0.25, w - 0.25]:
                m.group = "Stonework"
                f.rect(x, BASE, 0.47, 4.27, 0, 0.5, FLINT)
                f.rect(x, BASE + 4.22, 0.53, 0.17, 0, 0.53, TRIM)

    def elevation(x, y):
        a, u, w = min(
            sides, key=lambda e: np.linalg.norm(e[0] + e[1] * e[2] / 2 - [x, y])
        )
        return drawing(m, a, u), w

    # Measured twin east-west ridges, a south transverse pair, and the porch.
    f, w = elevation(1122, 969)
    gable(f, w, 16, 9.28)
    lancet(f, w / 2, 3.9, 3)
    f, w = elevation(1149, 961)
    gable(f, w, 28, 10.15)
    lancet(f, w / 2, 4.85, 5)
    f, w = elevation(1146, 954)
    gable(f, w, 8.5, 9.31)
    lancet(f, w / 2, 3.93, 3)
    f, w = elevation(1146, 967)
    gable(f, w, 8.7, 7.22)
    lancet(f, w / 2, 2.9, 2)
    f, w = elevation(1131, 949)
    for i in (0, 1):
        face = drawing(m, f.pos(w * i / 2, 0)[:2], f.axes[0, :2])
        gable(face, w / 2, 13.5, 9.07 if not i else 8.67)
        lancet(face, w / 4, 3.76, 3)
    f, w = elevation(1118, 963)
    gable(f, w, 5.35, 7.26)
    f.rect(w / 2, BASE, 2.48, 3.13, 0, 0.24, TRIM)
    panel(f, w / 2, BASE, 1.98, 2.84, 0.27, (68, 49, 41))
    f.line((w / 2, BASE), (w / 2, BASE + 2.84), 0.29, 0.05, DARK)
    for radius, d, c in [(0.58, 0.05, TRIM), (0.42, 0.11, PANE)]:
        f.shape(
            [
                (w / 2 + radius * np.cos(t), BASE + 4.38 + radius * np.sin(t))
                for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)
            ],
            d,
            0.05,
            c,
        )
    # A low continuous deck closes the narrow valleys along the mapped eaves.
    m.group = "Roofs"
    sheet(m, p, BASE + 5, ROOF)
    # Open bellcote on the western end of the nave.
    b = drawing(m, f.pos(w / 2, 0, -3.25)[:2], f.axes[0, :2])
    m.group = "Stonework"
    for dx in [-0.52, 0.52]:
        b.rect(dx, BASE + 9.30, 0.27, 1.86, -0.35, 0.75, TRIM)
        b.line((dx * 1.5, BASE + 11.16), (0, BASE + 11.91), 0, 0.27, TRIM)
    b.rect(0, BASE + 11, 1.55, 0.2, -0.4, 0.84, TRIM)
    b.rect(0, BASE + 10.42, 0.5, 0.59, -0.23, 0.46, DARK)
    return 12.05


def library(m, p):
    # Align the local drawing with the long Oak Road elevation.
    a, u, length = max(edges(p.exterior), key=lambda edge: edge[2])
    frame = drawing(m, a, u)

    def pt(x, y, z=0):
        return frame.pos(y, BASE + z, -x)

    # Offset the entrance across the corner, leaving the OSM ownership intact.
    outline = [
        (1.9, 0),
        (0, 1.9),
        (0, 11.8),
        (0, length),
        (5.1, length),
        (5.1, 18.2),
        (6.75, 18.2),
        (6.75, 16.3),
        (9.1, 16.3),
        (9.1, 11.8),
        (9.1, 0),
        (1.9, 0),
    ]
    for i, (a, b) in enumerate(pairwise(outline)):
        start = pt(*a)[:2]
        vec = pt(*b)[:2] - start
        w = np.linalg.norm(vec)
        f = drawing(m, start, vec / w)
        h = 8.32 if i in (0, 1, 9, 10) else 6.32
        m.group = "Stonework"
        m.put(
            surface(start, vec / w, w, BASE, h),
            QUAD,
            (230, 227, 218) if h > 7 else (180, 137, 87),
        )
        f.rect(w / 2, BASE + h - 0.21, w, 0.21, 0, 0.19, WHITE)
        if i == 0:
            x = w / 2
            for dx in (-1.1, 1.1):
                m.group = "Masonry"
                f.rect(x + dx, BASE, 0.42, 3.98, 0, 0.2, RED)
                for z in (1, 2.07, 3.18, 3.85):
                    f.rect(x + dx, BASE + z, 0.46, 0.19, 0, 0.25, WHITE)
            panel(f, x, BASE + 0.48, 1.61, 2.54, 0.05, DARK)
            panel(f, x, BASE + 3.14, 1.59, 0.47, 0.05, PANE, "Glass")
            panel(f, x, BASE + 0.55, 0.048, 3.08, 0.078, WHITE)
            for side in (-1, 1):
                panel(f, x + 0.4 * side, BASE + 2.10, 0.62, 0.75, 0.09, PANE, "Glass")
                m.group = "Stonework"
                f.rect(x + side * 1.22, BASE, 0.33, 1.01, 0.22, 1.22, WHITE)
            for j in range(4):
                f.rect(x, BASE + j * 0.13, 2.12, 0.13, 0, 1.35 - j * 0.3, TRIM)
            for t, s in pairwise(np.linspace(0, np.pi, 18)):
                f.line(
                    (x + 1.1 * np.cos(t), BASE + 3.98 + 0.87 * np.sin(t)),
                    (x + 1.1 * np.cos(s), BASE + 3.98 + 0.87 * np.sin(s)),
                    0.16,
                    0.20,
                    WHITE,
                )
            m.group = "Joinery"
            for word, z in [("PUBLIC", 4.34), ("LIBRARY", 4.01)]:
                for j, ch in enumerate(word):
                    dx = x + (j - (len(word) - 1) / 2) * 0.159
                    extra = {"P": "0004242202", "U": "04002024", "Y": "041224 1210"}
                    if ch not in extra:
                        _letters(f, ch, dx, BASE + z, 0.095, 0.047, DARK)
                    else:
                        for stroke in extra[ch].split():
                            pts = [
                                (dx + (int(u) - 1) * 0.047, BASE + z + int(v) * 0.047)
                                for u, v in zip(stroke[::2], stroke[1::2], strict=True)
                            ]
                            for s, t in pairwise(pts):
                                f.line(s, t, 0.095, 0.023, DARK)
            continue
        if w > 3.2:
            count = max(1, round(w / 2.75))
            if i in (1, 10):
                m.group = "Joinery"
                f.rect(w / 2, BASE, w, 0.28, 1.22, 0.31, TRIM)
                f.rect(w / 2, BASE + 1.19, w, 0.055, 1.33, 0.065, DARK)
                for x in np.arange(0.04, w, 0.17):
                    panel(f, x, BASE + 0.28, 0.034, 0.91, 1.38, DARK)

            for j in range(count):
                x = (j + 0.5) * w / count
                for z in (1.14, h - 2.74):
                    window(f, x, BASE + z, 1.13, 1.91, trim=WHITE)
                    panel(f, x, BASE + z + 0.58, 1.13, 0.055, 0.075, WHITE)
                    if z == 1.14:
                        panel(f, x, BASE + z + 2.04, 1.37, 0.23, 0.05, RED)
    m.group = "Roof_tiles"
    for l, r, front, back, h, rise in [
        (0, 9.1, 0, 11.8, 8.32, 2.64),
        (0, 9.1, 11.8, 16.3, 6.32, 0.84),
        (0, 5.1, 16.3, length, 6.32, 0.77),
    ]:
        corners = [pt(l, front, h), pt(l, back, h), pt(r, back, h), pt(r, front, h)]
        top = [
            pt((l + r) / 2, front + (back - front) * 0.37, h + rise),
            pt((l + r) / 2, back - (back - front) * 0.37, h + rise),
        ]
        m.put(
            corners + top,
            [[0, 1, 5], [0, 5, 4], [1, 2, 5], [2, 3, 4], [2, 4, 5], [3, 0, 4]],
            (54, 60, 71),
        )
    m.group = "Stonework"
    m.put(
        [
            pt(0, 11.8, 6.32),
            pt(9.1, 11.8, 6.32),
            pt(9.1, 11.8, 8.32),
            pt(0, 11.8, 8.32),
        ],
        QUAD,
        WHITE,
    )
    # Small soffit above the cut entrance under the square hipped roof.
    m.put([pt(0, 0, 8.32), pt(1.9, 0, 8.32), pt(0, 1.9, 8.32)], [[0, 1, 2]], WHITE)
    return 10.96


def build(m, p, t, h, roof):
    if t["osm_id"] == CHURCH:
        return church(m, p), "Pear Tree Church"
    if t["osm_id"] == LIBRARY:
        return library(m, p), "The Old Library"
    raise ValueError(t["osm_id"])
