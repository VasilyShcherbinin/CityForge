"""Contemporary Southampton buildings with photographed entrances."""

import itertools

import numpy as np
import shapely as sh

from .streets import BASE, DARK, drawing, panel

HORIZON = "way/1237218979"
IDS = {HORIZON, "way/396969423"}
GLASS = (45, 68, 86)
STEEL = (37, 42, 49)


def curtain(f, w, h, n):
    panel(f, w / 2, BASE, w, h, 0.04, GLASS, "Glass")
    for j in range(n + 1):
        panel(f, w * j / n, BASE, 0.13, h, 0.07, STEEL)
    for z in np.arange(3, h, 3.4):
        panel(f, w / 2, BASE + z, w, 0.13, 0.08, STEEL)
    for x in [w / 2 - 1, w / 2 + 1]:
        panel(f, x, BASE, 1.85, 2.95, 0.09, (27, 42, 49), "Glass")
        panel(f, x, BASE, 0.07, 2.95, 0.11, STEEL)


def gallery(m, p, h):
    from .district import edges, sheet

    # Clip back the double-height lobby facing Guildhall Square.
    cut = sh.Polygon([(-992, 1377), (-992, 1390), (-979, 1390)])
    body = sh.orient_polygons(p.difference(cut))
    stone = (184, 177, 167)
    m.group = "Roof_tiles"
    sheet(m, p, BASE + h, (99, 95, 93))
    sheet(m, p.difference(body), BASE + h - 2, DARK)
    for a, u, w in edges(body.exterior):
        f = drawing(m, a, u)
        panel(f, w / 2, BASE, w, h, 0, stone, "Stonework")
        if u[0] < -0.45 and u[1] < -0.45:
            curtain(f, w, h - 2, 4)
        elif u[0] < -0.9:
            panel(f, w * 0.38, BASE, w * 0.76, 4, 0.02, DARK)
            for j in range(6):
                panel(
                    f,
                    (j + 0.5) * w * 0.76 / 6,
                    BASE,
                    w * 0.115,
                    3.9,
                    0.05,
                    GLASS,
                    "Glass",
                )
            for j in range(4):
                panel(f, (j + 0.5) * w / 5, BASE + 6, 0.96, 5, 0.04, GLASS, "Glass")
            for z in np.arange(4, h, 0.77):
                panel(f, w / 2, BASE + z, w, 0.025, 0.012, (135, 131, 125), "Stonework")
        elif u[1] < -0.9:
            panel(f, w * 0.67, BASE + 0.4, 1.25, h - 4, 0.045, GLASS, "Glass")
    for a, u, w in edges(p.exterior):
        if u[0] < -0.9 or u[1] < -0.9:
            panel(drawing(m, a, u), w / 2, BASE + h - 2, w, 2, 0.02, stone, "Stonework")
    return h


def terminal(m):
    # Local quay axes. The mapped roof extends across the vehicle lanes.
    ux = np.array([0.889, -0.458])
    uy = np.array([0.458, 0.889])

    def point(x, y, z):
        return [*(np.array([-2061.6, 690.8]) + x * ux + y * uy), BASE + z]

    def height(x, y):
        return 12.7 + 1.55 * np.cos(x * np.pi / 28.4) + 0.0011 * (y - 37) ** 2

    def quad(v, c):
        m.put(v, [[0, 1, 2], [0, 2, 3]], c)

    timber = (190, 141, 94)
    grid = np.linspace(0, 113.6, 33).tolist()
    rows = np.linspace(0, 106, 17).tolist()
    for x, X in itertools.pairwise(grid):
        for y, Y in itertools.pairwise(rows):
            corners = [(x, y), (X, y), (X, Y), (x, Y)]
            m.group = "Roof_tiles"
            quad([point(i, j, height(i, j)) for i, j in corners], (88, 99, 108))
            if y >= 66:
                m.group = "Joinery"
                quad(
                    [point(i, j, height(i, j) - 0.6) for i, j in reversed(corners)],
                    timber,
                )
                m.beam(
                    point(x, y, height(x, y) - 0.8),
                    point(x, Y, height(x, Y) - 0.8),
                    0.3,
                    timber,
                    0.52,
                )
            for a, b in (
                [(0, 1)] * (y == 0)
                + [(1, 2)] * (X == 113.6)
                + [(2, 3)] * (Y == 106)
                + [(3, 0)] * (x == 0)
            ):
                A, B = corners[a], corners[b]
                m.group = "Joinery"
                quad(
                    [
                        point(*k, height(*k) - d)
                        for k, d in [(A, 1), (B, 1), (B, 0), (A, 0)]
                    ],
                    timber,
                )
                if y < 66 and Y < 106:
                    m.group = "Cladding"
                    quad(
                        [
                            point(*k, z)
                            for k, z in [
                                (A, 0),
                                (B, 0),
                                (B, height(*B) - 1),
                                (A, height(*A) - 1),
                            ]
                        ],
                        STEEL,
                    )
        f = drawing(m, point(X, 66.25, 0)[:2], -ux)
        panel(f, 1.775, BASE, 3.55, height(x, 66.25) - 0.3, 0, STEEL, "Cladding")
        if 26 < x < 88:
            curtain(f, 3.55, 10, 2)
        else:
            panel(f, 1.775, BASE, 3.55, 3.6, 0.03, (138, 130, 116), "Stonework")
    m.group = "Joinery"
    for x in grid[2:-1:3]:
        tip = point(x, 96, height(x, 96) - 0.7)
        for y in (85, 96):
            m.beam(point(x, y, 0), tip, 0.32, STEEL)
    return height(0, 106)


def build(m, p, h, tags, eye):
    return terminal(m) if tags["osm_id"] == HORIZON else gallery(m, p, h)
