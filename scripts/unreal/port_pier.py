"""Town Quay office ranges. East / north horizontal survey, absolute ODN heights.

Divide the long plan along the breaks in the one-metre surface model. End walls
join the individual slopes directly. Vertical load paths down to the water are
separate from the street side of the inherited low driving deck.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from precinct_north import frame, logo, panel, rod

IDS = (
    "way/128360618",
    "way/677239936",
    "way/128360615",
    "way/128360616",
    "way/128360614",
    "way/677239939",
    "way/78348527",
    "way/128360622",
)
KEYS = REPLACE = set(IDS)
A = np.array([-1062.9, -61.58])
U = np.array([0.878, -0.479])
U /= np.linalg.norm(U)
R = np.stack([U, U[::-1] * [-1, 1]])
WALL = (224, 222, 209)
IVORY = (234, 232, 222)
CLAY = (156, 75, 60)
TRIM = (174, 168, 148)
SLATE = (57, 56, 54)
DARK = (37, 45, 46)
STEEL = (99, 117, 116)
BLUE = (39, 77, 83)
GLASS = (96, 122, 124)
RED = (162, 45, 38)
GOLD = (186, 157, 106)
CONCRETE = (145, 142, 132)
DECK = 3.72


@lru_cache
def outlines():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        b["id"]: np.array(b["outline"][0]) for b in data["extension"] if b["id"] in KEYS
    }


# (start and end station, start and end offset, eaves and ridge z).
# Valley cuts are shared between neighbouring roofs.
ROOFS = {
    5: [(-80, -39, -11, 4, 12.26, 15.77)],
    6: [(-80, -39, -11, 4, 12.26, 15.77)],
    7: [(-38, -20, 11, 29, 15.42, 18.97), (-20, 3, 12, 28, 12.14, 16.26)],
    8: [(-35, -13, -5, 9, 15.21, 19.27), (-13, 3, -5, 9, 11.88, 15.23)],
    9: [
        (-35, -20, 5, 14, 15.8, 18.41),
        (-20, 0, -6, 23, 11.93, 12.95),
        (0, 6, -6, 23, 11.84, 13.11),
    ],
    10: [
        (-2, 31, -1, 13, 11.97, 15.22),
        (-1, 31, 13, 28, 11.99, 15.96),
        (31, 54, -1, 14, 8.44, 11.43),
        (31, 54, 14, 28, 8.25, 10.78),
        (31, 54, 28, 39, 8.37, 13.85),
        (54, 77, -1, 13, 15.05, 19.25),
        (54, 77, 13, 31, 8.29, 11.06),
        (77, 89, -9, 9, 14.26, 17.02),
        (77, 89, 9, 33, 8.11, 10.98),
        (89, 121, -9, 8, 12.36, 15.56),
        (89, 121, 8, 34, 7.94, 9.85),
    ],
    11: [(91, 116, 6, 34, 8.12, 11.09)],
}


def railing(m, x, d, z, w, h=1.02):
    for b in (0.16, 0.53, h):
        m.box(x, -d, z + b, w, 0.045, 0.049, STEEL, "paint")
    for t in np.linspace(-w / 2, w / 2, math.ceil(w / 1.8) + 1):
        m.box(x + t, -d, z, 0.048, 0.05, h, STEEL, "paint")


def screen(m, x, d, z, w, h, fan=False):
    panel(m, x, d, z, w, h, BLUE if fan else GLASS, "glass")
    count = max(2, round(w / 0.81))
    for k in range(count + 1):
        m.box(x + w * (k / count - 0.5), -d - 0.035, z, 0.073, 0.092, h, IVORY, "paint")
    for b in (0, 0.71 * h, h - 0.056):
        m.box(x, -d - 0.06, z + b, w, 0.055, 0.064, IVORY, "paint")


def dormer(m, x, w, z, glazed):
    # Small glazed gables project from the longer pitched roof.
    h = min(2.53, w * 0.52)
    m.poly(
        [(x - w / 2, -0.29, z), (x + w / 2, -0.29, z), (x, -0.29, z + h)],
        BLUE if glazed else WALL,
        "glass" if glazed else "paint",
    )
    for side in [-1, 1]:
        a = x + side * w / 2
        m.poly(
            [(a, -0.4, z), (a, 2.62, z), (x, 2.62, z + h), (x, -0.4, z + h)][::side],
            SLATE,
            "tile",
        )
        rod(m, (a, -0.37, z), (x, -0.37, z + h), 0.094, IVORY)
        if glazed:
            rod(m, (x + side * w * 0.125, -0.337, z), (x, -0.337, z + h), 0.042, IVORY)
    if glazed:
        m.box(x, -0.313, z, 0.072, 0.067, h, IVORY, "paint")
    m.box(x, -0.31, z - 0.04, w, 0.18, 0.092, IVORY, "paint")


def front(m, a, b, eave, n):
    w = frame(m, a, b)
    sea = (b[1] - a[1]) > 0.53 * w
    street = (b[1] - a[1]) < -0.65 * w
    if n == 4:
        sea, street = street, sea
    top = eave - 0.17
    if sea:
        # Deck on the seaward side. Leave the quay road at its inherited elevation.
        m.box(0, -0.91, DECK - 0.46, w, 2.04, 0.45, CONCRETE, "plain")
        m.box(0, -1.89, DECK - 0.36, w, 0.17, 0.22, SLATE, "paint")
        if w > 1:
            railing(m, 0, 1.84, DECK, w)
            for x in np.linspace(-w / 2 + 0.27, w / 2 - 0.27, math.ceil(w / 3.16) + 1):
                m.box(x, -1.54, -1.13, 0.31, 0.37, DECK + 1, DARK, "plain")
                m.box(x, -1.58, 2.82, 0.44, 0.43, 0.31, CONCRETE, "plain")
    else:
        for j in (1.13, 2.07, 3.04):
            m.box(0, -0.029, j, w, 0.095, 0.178, TRIM, "paint")
        if w > 4:
            for x in np.linspace(-w / 2 + 0.92, w / 2 - 0.92, max(1, round(w / 3))):
                panel(m, x, 0.08, 1.28, 1.31, 0.72, DARK)
                for j in range(4):
                    panel(m, x, 0.09, 1.36 + 0.17 * j, 1.3, 0.036, STEEL)
    for z in [DECK - 0.12, top]:
        m.box(0, -0.061, z, w, 0.24, 0.19, TRIM, "paint")
    if w < 2:
        m.angles.pop()
        return
    levels = max(1, round((top - DECK) / 3.44))
    dz = (top - DECK) / levels
    bays = max(1, round(w / (5.1 if sea else 4.34)))
    pitch = w / bays
    for j in range(bays):
        x = pitch * (j + 0.5) - w / 2
        gable = pitch > 3.1 and (
            (n == 4 and street and levels == 3)
            or (n != 4 and (sea or street and n in (5, 6, 8, 10)) and j % 5 != 4)
        )
        glazed = sea and gable and j % 5 in (1, 2)
        m.box(
            x - pitch / 2 + 0.085, -0.081, DECK, 0.174, 0.218, top - DECK, TRIM, "paint"
        )
        for k in range(levels):
            sill = DECK + k * dz
            curtain = (k == 0 and sea) or glazed and k == levels - 1
            u = pitch * (0.88 if curtain else 0.62)
            h = min(3.08, dz - 0.34) if curtain else min(2.22, dz - 0.85)
            bottom = sill + (0.18 if curtain else 0.69)
            m.box(x, -0.084, bottom - 0.1, u + 0.21, 0.2, h + 0.19, IVORY, "paint")
            screen(m, x, 0.19, bottom, u, h, curtain)
            m.box(x, -0.152, bottom - 0.09, u + 0.28, 0.31, 0.11, TRIM, "paint")
            if k and not curtain and j % 3 == 0 and n != 4:
                m.box(x, -0.42, sill, u + 0.32, 0.85, 0.13, CONCRETE, "paint")
                railing(m, x, 0.82, sill + 0.13, u + 0.28)
        if gable:
            dormer(m, x, pitch - 0.08, top + 0.16, glazed)
        if (j % 2 == 0 or j == bays - 1) and not sea:
            m.box(
                x + pitch * 0.457, -0.155, 0.41, 0.096, 0.107, top - 0.4, STEEL, "paint"
            )
    if street and w > 10 and n in (5, 6, 10):
        for x in (-1.59, 1.59):
            m.box(x, -0.92, 0.34, 0.12, 0.12, 2.8, STEEL, "paint")
        m.box(0, -0.79, 2.98, 4.94, 1.68, 0.182, SLATE, "paint")
        screen(m, 0, 0.178, 0.39, 3.21, 2.52, True)
        if n == 6:
            logo(m, "RED JET", 0, 1.644, 3.08, 4.8, 0.62, IVORY, RED)
    m.angles.pop()


def shell(m, ring, n):
    poly = sh.orient_polygons(sh.Polygon(ring))
    # The southern office wing runs diagonally across the pier.
    if n == 4:
        zones = [
            (-13, 1, -24, 1, 11.67, 12.34),
            (1, 23, -14, 1, 15.66, 19.24),
            (1, 23, -24, -14, 11.56, 12.38),
            (23, 37, -20, 1, 11.86, 12.36),
        ]
    else:
        zones = ROOFS[n]
    covered = 0
    for s, e, l, r, low, high in zones:
        mid = (l + r) / 2
        for left, right in ((l, mid), (mid, r)):
            cut = poly.intersection(sh.box(left, s, right, e))
            for piece in sh.get_parts(cut):
                if piece.area < 0.00001:
                    continue
                piece = sh.orient_polygons(piece)
                covered += piece.area

                def roof(p, c=mid, h=high, slope=(high - low) * 2 / (r - l)):
                    return h - slope * abs(p[0] - c)

                for tri in sh.get_parts(sh.constrained_delaunay_triangles(piece)):
                    if tri.area > 0.00001:
                        m.poly(
                            [
                                (*p, roof(p))
                                for p in list(sh.orient_polygons(tri).exterior.coords)[
                                    :3
                                ]
                            ],
                            SLATE,
                            "tile",
                        )
                for a, b in pairwise(piece.exterior.coords):
                    if math.dist(a, b) < 0.002:
                        continue
                    m.poly(
                        [
                            (*a, low - 0.03),
                            (*b, low - 0.03),
                            (*b, roof(b)),
                            (*a, roof(a)),
                        ],
                        WALL,
                        "paint",
                    )
    if abs(covered - poly.area) > 0.08:
        raise ValueError((n, covered, poly.area))
    for a, b in pairwise(poly.exterior.coords):
        a, b = np.array(a), np.array(b)
        steps = {0.0, 1.0}
        for s, e, l, r, _, _ in zones:
            for dim, val in [(0, l), (0, r), (1, s), (1, e)]:
                if abs(b[dim] - a[dim]) > 0.01:
                    t = (val - a[dim]) / (b[dim] - a[dim])
                    if 0.001 < t < 0.999:
                        steps.add(t)
        for i, j in pairwise(sorted(steps)):
            u, v = a + i * (b - a), a + j * (b - a)
            if math.dist(u, v) < 0.01:
                continue
            x, y = (u + v) / 2
            low = next(
                (
                    lo
                    for s, e, l, r, lo, _ in zones
                    if l - 0.001 <= x <= r + 0.001 and s - 0.001 <= y <= e + 0.001
                ),
                None,
            )
            if not low:
                raise ValueError((n, x, y))
            m.poly(
                [(*u, -0.86), (*v, -0.86), (*v, DECK), (*u, DECK)],
                CLAY
                if (v[1] < u[1]) != (n == 4) or n == 4 and abs(v[1] - u[1]) < 0.2
                else DARK,
                "brick",
            )
            m.poly([(*u, DECK), (*v, DECK), (*v, low), (*u, low)], WALL, "paint")
            front(m, u, v, low, n)
    # Close the vertical steps between intersecting roof ranges.
    for s, e, l, r, low, high in zones:
        for edge in (s, e):
            for line in sh.get_parts(
                poly.intersection(sh.LineString([(l, edge), (r, edge)]))
            ):
                if line.length > 0.02:
                    u, v = line.coords[0], line.coords[-1]
                    m.poly(
                        [(*u, 7.78), (*v, 7.78), (*v, low), (*u, low)], WALL, "paint"
                    )
        for edge in (l, r):
            for line in sh.get_parts(
                poly.intersection(sh.LineString([(edge, s), (edge, e)]))
            ):
                if line.length > 0.02:
                    u, v = line.coords[0], line.coords[-1]
                    m.poly(
                        [(*u, 7.78), (*v, 7.78), (*v, low), (*u, low)], WALL, "paint"
                    )


def build(m, key):
    if key == IDS[0]:
        q = outlines()[key]
        t = q[2] - q[1]
        t /= np.linalg.norm(t)
        tangent = t[::-1] * [1, -1]
        m.angles.append((math.atan2(tangent[1], tangent[0]), *q[1]))
        shell(m, (q - q[1]) @ np.stack([tangent, t]).T, 4)
        m.angles.pop()
        return
    m.angles.append((math.atan2(U[1], U[0]), *A))
    shell(m, (outlines()[key] - A) @ R.T, 4 + IDS.index(key))
    if key == IDS[3]:
        landing(m)
    m.angles.pop()


def landing(m):
    """Floating pontoon and falling white-sided passenger brow at the ferry pier."""
    # Locations follow the terminal opening. The displayed tide is static.
    m.box(38, -7, 0.06, 9.6, 29.2, 0.82, SLATE, "plain")
    m.box(38, -7, 0.88, 9.51, 29.18, 0.14, CONCRETE, "plain")
    for y in np.arange(-20, 7, 3.65):
        m.box(42.78, y, 0.11, 0.16, 0.74, 1.14, DARK, "paint")
        rod(m, (42.05, y, 1), (42.05, y, 1.42), 0.12, STEEL)
        rod(m, (42.05, y, 1.38), (42.05, y, 1.46), 0.17, DARK)
    for x in (34.4, 41.7):
        for y in (-19.4, 5.59):
            rod(m, (x, y, -1), (x, y, 5.08), 0.247, SLATE, 10)
            rod(m, (x, y, 4.7), (x, y, 5.12), 0.257, IVORY, 10)
    for x in (35.7, 37.41, 39.08):
        m.box(x, 2.1, 1.03, 1.5, 0.89, 1.23, RED, "paint")
        m.box(x, 2.1, 2.26, 1.54, 0.94, 0.07, IVORY, "paint")
    w = frame(m, (29.23, -28), (37.2, -10.7))

    # Local x runs from the pier toward the pontoon.
    def z(x):
        return DECK - (x / w + 0.5) * (DECK - 1.02)

    for i in [-1, 1]:
        y = i * 1.53
        m.poly(
            [
                (x, y, z(x) + dz)
                for x, dz in [
                    (-w / 2, -0.18),
                    (w / 2, -0.18),
                    (w / 2, 1.2),
                    (-w / 2, 1.2),
                ]
            ][::-i],
            IVORY,
            "paint",
        )
        for h in (1.23, 2.46):
            rod(m, (-w / 2, y, z(-w / 2) + h), (w / 2, y, z(w / 2) + h), 0.057, STEEL)
        for x in np.linspace(-w / 2, w / 2, 14):
            m.box(x, y, z(x) - 0.12, 0.08, 0.08, 2.65, STEEL, "paint")
    for h, c in [(0, CONCRETE), (2.5, SLATE)]:
        m.poly(
            [
                (x, y, z(x) + h)
                for x, y in [
                    (-w / 2, -1.62),
                    (w / 2, -1.62),
                    (w / 2, 1.62),
                    (-w / 2, 1.62),
                ]
            ],
            c,
            "paint",
        )
    m.angles.pop()
