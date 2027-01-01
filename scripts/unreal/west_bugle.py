"""Bugle Street. Build in local facade axes in metres ODN, clipping to mapped corners."""

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from old_west import lights
from port_winkle import blockwork, lancet
from precinct_north import frame, panel, rod

HOUSE = "way/184121076"
REGISTER = "way/48775316"
PAIR = "way/184121080"
COACH = "way/184121090"
WHITE = "way/184121087"
KEYS = REPLACE = {HOUSE, REGISTER, PAIR, COACH, WHITE}
CREAM = (230, 226, 215)
TRIM = (202, 197, 185)
RED = (152, 78, 54)
DARK = (41, 45, 46)
STONE = (179, 168, 145)
TILE = (80, 63, 56)


def zone(m, poly, bounds, z, eave, ridge, colour, role="brick", axis=0):
    """Closed steps. Split the roof at the ridge before triangulating."""
    x, y, r, t = bounds
    mid = (bounds[axis] + bounds[axis + 2]) / 2
    slope = 2 * (ridge - eave) / (bounds[axis + 2] - bounds[axis])

    def height(pt):
        return ridge - abs(pt[axis] - mid) * slope

    for bounds2 in (
        [(x, y, mid, t), (mid, y, r, t)]
        if not axis
        else [(x, y, r, mid), (x, mid, r, t)]
    ):
        for part in sh.get_parts(poly.intersection(sh.box(*bounds2))):
            if part.area < 0.001:
                continue
            part = sh.orient_polygons(part)
            for a, b in pairwise(part.exterior.coords):
                if abs(a[axis] - mid) + abs(b[axis] - mid) < 0.0001:
                    continue
                m.poly(
                    [(*a, z), (*b, z), (*b, height(b)), (*a, height(a))], colour, role
                )
            for face in sh.get_parts(sh.constrained_delaunay_triangles(part)):
                m.poly(
                    [
                        (*q, height(q))
                        for q in list(sh.orient_polygons(face).exterior.coords)[:3]
                    ],
                    TILE if ridge != eave else (90, 88, 85),
                    "tile" if ridge != eave else "plain",
                )


def band(m, z, w, d=0.14, h=0.14, c=CREAM):
    m.box(0, -d / 2, z, w, d + 0.02, h, c, "paint")


def door(m, x, d, z, w, h):
    # Recess six panels under a shallow frame and add a brass letter plate.
    m.box(x, -d + 0.047, z, w, 0.094, h, DARK, "paint")
    for r in [-1, 1]:
        for off, rise in [(0.06, 0.21), (0.33, 0.4), (0.79, 0.145)]:
            centre = x + r * w * 0.224
            m.box(
                centre,
                -d - 0.012,
                z + h * off,
                w * 0.362,
                0.032,
                h * rise,
                (68, 64, 57),
                "paint",
            )
            m.box(
                centre,
                -d - 0.03,
                z + h * off + 0.045,
                w * 0.362 - 0.09,
                0.024,
                h * rise - 0.09,
                (43, 42, 39),
                "paint",
            )
    m.box(x, -d - 0.038, z + h * 0.29, 0.32, 0.052, 0.073, (178, 145, 82), "paint")
    rod(
        m,
        (x + w * 0.38, -d - 0.042, z + 1.08),
        (x + w * 0.38, -d - 0.114, z + 1.08),
        0.052,
        (171, 143, 79),
        9,
    )


def sash(m, x, z, w=1.23, h=2.15, d=0.079):
    m.box(x, -d * 0.4, z - 0.09, w + 0.26, d, h + 0.19, TRIM, "paint")
    lights(m, x, d + 0.023, z, w, h, 3, 4, CREAM)
    m.box(x, -d, z - 0.14, w + 0.36, 0.3, 0.13, CREAM, "ashlar")
    m.box(x, -d - 0.064, z + h * 0.49, w, 0.074, 0.06, CREAM, "paint")


def arc(m, x, d, z, r):
    for a, b in pairwise(np.linspace(0, math.pi, 15)):
        rod(
            m,
            *[(x + r * math.cos(v), -d, z + r * math.sin(v)) for v in (a, b)],
            0.065,
            CREAM,
        )
    for angle in np.linspace(0.25, math.pi - 0.25, 8):
        rod(
            m,
            (x, -d, z),
            (x + r * math.cos(angle), -d, z + r * math.sin(angle)),
            0.025,
            TRIM,
        )


def rail(m, x, d, z, w, h):
    for off in [0.12, h - 0.16]:
        m.box(x, -d, z + off, w, 0.048, 0.056, DARK, "paint")
    for u in np.linspace(x - w / 2, x + w / 2, int(w / 0.146) + 1):
        m.box(u, -d, z, 0.026, 0.035, h, DARK, "paint")


def house(m, poly):
    zone(m, poly, (-8, -0.1, 10, 10.1), 4, 18.94, 19.44, CREAM, "paint", 1)
    zone(m, poly, (0, 10.1, 10, 19.1), 4, 18.92, 21.1, CREAM, "paint")
    zone(m, poly, (-14, 10.1, 0, 25), 4, 13.45, 14.87, (193, 181, 161), "paint")
    # Raised attic and paired stacks.
    m.box(0, 5.92, 19.08, 8.52, 8.19, 3.12, CREAM, "paint")
    m.box(0, 5.92, 22.2, 9, 8.65, 0.26, TRIM, "paint")
    m.angles.append((0, 0, 1.825))
    for x in [-1.67, 1.67]:
        sash(m, x, 20.25, 1.16, 1.46)
    m.angles.pop()
    for x in [-6.42, 6.4]:
        m.box(x, 7.35, 18.87, 1.1, 1.52, 3.3, CREAM, "paint")
        m.box(x, 7.35, 22.17, 1.29, 1.74, 0.17, TILE, "plain")
        for y in (6.89, 7.43, 7.89):
            rod(m, (x, y, 22.32), (x, y, 22.87), 0.18, RED, 9)
    for z, w, d, h in [
        (5.18, 15.66, 0.16, 0.68),
        (10.18, 15.89, 2.13, 0.45),
        (10.66, 16, 2.22, 0.15),
        (15.81, 15.8, 0.19, 0.17),
        (18.52, 16, 0.32, 0.19),
        (18.9, 16.45, 0.54, 0.32),
    ]:
        band(m, z, w, d, h)
    for x in np.linspace(-6.15, 6.15, 5):
        sash(m, x, 6.23, 1.34, 2.93)
        sash(m, x, 11.33, 1.33, 2.59)
        sash(m, x, 16.38, 1.19, 1.52)
        arc(m, x, 0.16, 14.11, 0.92)
        m.box(x, -0.145, 14.03, 1.99, 0.28, 0.13, CREAM, "paint")
        for side in [-1, 1]:
            m.box(x + side * 0.77, -0.162, 13.71, 0.18, 0.23, 0.36, CREAM, "paint")
    for x in np.linspace(-7.38, 7.38, 6):
        rod(m, (x, -1.64, 5.76), (x, -1.64, 10.25), 0.258, CREAM, 16)
        for z, w, h in [
            (5.61, 0.82, 0.34),
            (5.96, 0.66, 0.21),
            (9.73, 0.68, 0.26),
            (9.99, 0.79, 0.22),
        ]:
            m.box(x, -1.64, z, w, w, h, TRIM, "ashlar")
    for x in [-7.52, 7.52]:
        for j in range(23):
            m.box(
                x,
                -0.073,
                5.86 + 0.54 * j,
                0.6 if j % 2 else 0.86,
                0.18,
                0.49,
                CREAM,
                "paint",
            )
    rail(m, 0, 2.042, 10.8, 15.68, 0.85)
    # Align the return with the narrow end facing Bugle Street.
    frame(m, (9.39, 1.45), (9.82, 18.75))
    for z in (10.36, 15.77, 18.77):
        band(m, z, 17.36, 0.23, 0.21)
    for x in [-7, -4.22, -1.44, 1.34, 4.12, 6.9]:
        for z, h in [(6.93, 2.49), (11.4, 2.56), (16.44, 1.36)]:
            sash(m, x, z, 1.2, h)
    m.box(-5.65, -0.184, 5.13, 2.15, 0.45, 4.7, CREAM, "paint")
    panel(m, -5.65, 0.45, 5.92, 1.44, 2.85, DARK)
    m.angles.pop()
    # The wall returns to the west. Place ironwork on its stone coping.
    m.box(0, -2.39, 4.24, 15.77, 0.42, 1.45, STONE, "stone")
    band(m, 5.61, 15.75, 2.53, 0.22, TRIM)
    rail(m, 0, 2.45, 5.77, 15.67, 1.71)


def register(m, poly):
    zone(m, poly, (-9, -0.1, -2, 11.6), 5.3, 10.82, 10.82, STONE, "stone")
    zone(m, poly, (-2, -0.1, 8.85, 11.6), 5.3, 11.32, 15.91, STONE, "stone")
    zone(m, poly, (-3, 11.6, 9.5, 31), 5.3, 15.31, 19.59, RED)
    blockwork(m, 0, 0.03, 6.57, 16.25, 4.13, 56)
    for x in [-7.47, -2.01, 3.13, 7.91]:
        panel(m, x, 0.092, 6.58, 0.29, 4.19, RED, "brick")
    for x, w in [(-5.16, 6.13), (3.02, 10.06)]:
        panel(m, x, 0.095, 10.49, w, 0.27, RED, "brick")
    # Three lights and a pointed outer hood, below the ridge on French Street.
    for j in [-1, 0, 1]:
        lancet(m, 3.22 + j * 1.12, 8.94, 0.86, 3.13 if j else 4.15, 0.91, 0.19)
    for s in [-1, 1]:
        pts = [
            (3.22 + s * x, -0.271, z)
            for x, z in [
                (1.82, 8.83),
                (1.82, 11.65),
                (1.61, 12.5),
                (1.24, 13.22),
                (0.64, 13.89),
                (0, 14.42),
            ]
        ]
        for a, b in pairwise(pts):
            rod(m, a, b, 0.102, TRIM, 8, "ashlar")
    m.box(3.22, -0.19, 8.69, 3.97, 0.38, 0.17, TRIM, "ashlar")
    frame(m, (-1.96, 29.82), (-2.68, 12.18))
    for z in (7.2, 12.23, 15.14):
        band(m, z, 17.75, 0.168, 0.225, (122, 71, 55))
    for x in [-7.16, -3.58, 0, 3.58, 7.16]:
        sash(m, x, 12.97, 1.26, 1.86)
        if abs(x) < 6:
            sash(m, x, 7.68, 1.19, 3.93)
        else:
            door(m, x, 0.224, 6.92, 1.4, 2.76)
            lights(m, x, 0.143, 9.84, 1.26, 1.35, 3, 3, CREAM)
            panel(m, x - 1.09, 0.12, 8.22, 0.6, 0.84, (40, 65, 88))
    m.angles.pop()


def georgian(m, poly):
    zone(m, poly, (-6.3, -0.13, 6.3, 10.9), 6.42, 13.45, 16.34, RED, axis=1)
    band(m, 7.04, 11.8, 0.13, 0.66)
    band(m, 10.37, 11.8, 0.11, 0.136, (139, 74, 53))
    band(m, 13.56, 11.8, 0.37, 0.26)
    m.box(0, 0, 13.51, 11.8, 0.24, 1.03, RED, "brick")
    band(m, 14.54, 11.8, 0.23, 0.139)
    for x in np.linspace(-4.68, 4.68, 5):
        sash(m, x, 11.11, 1.03, 1.98)
        if abs(x) > 0.2:
            sash(m, x, 8.01, 1.06, 2)
        panel(m, x, 0.125, 13.94, 0.98, 0.37, TRIM, "paint")
    for x in (-2.45, 2.45):
        m.box(x, 2.98, 14.6, 1.47, 2.66, 1.2, TRIM, "paint")
        lights(m, x, -1.6, 14.78, 0.89, 0.84, 2, 2, CREAM)
        for sign in (-1, 1):
            m.poly(
                [
                    (x + sign * 0.88, 1.44, 15.8),
                    (x + sign * 0.88, 4.1, 15.8),
                    (x, 4.1, 16.26),
                    (x, 1.44, 16.26),
                ][::sign],
                TILE,
                "tile",
            )
    for x in [-0.83, 0.83]:
        rod(m, (x, -0.327, 7.19), (x, -0.327, 10.24), 0.174, CREAM, 12)
        for z in [7.22, 9.95]:
            m.box(x, -0.33, z, 0.47, 0.46, 0.215, TRIM, "ashlar")
    door(m, 0, 0.205, 7.12, 1.34, 2.41)
    m.box(0, -0.309, 7.06, 1.44, 0.643, 0.15, TRIM, "ashlar")
    for k in range(-5, 6):
        m.box(k * 0.19, -0.562, 10.234, 0.073, 0.066, 0.205, TRIM, "ashlar")
    lights(m, 0, 0.24, 9.58, 1.12, 0.447, 6, 2, CREAM)
    band(m, 10.22, 2.29, 0.56, 0.27)
    m.poly(
        [(-1.28, -0.55, 10.49), (1.28, -0.55, 10.49), (0, -0.55, 11.09)], CREAM, "paint"
    )
    for s in [-1, 1]:
        rod(m, (s * 1.29, -0.57, 10.47), (0, -0.57, 11.087), 0.081, CREAM)
        for x in np.arange(1.19, 5.64, 1.49):
            rod(m, (s * x, -0.57, 7.16), (s * x, -0.57, 8.12), 0.045, DARK)
            if x > 1.21:
                for a, b in pairwise(np.linspace(-1, 1, 7)):
                    rod(
                        m,
                        *[
                            (s * (x - 0.745 + 0.745 * t), -0.57, 7.68 + 0.35 * t * t)
                            for t in (a, b)
                        ],
                        0.017,
                        DARK,
                        4,
                    )


def coach(m, poly):
    zone(m, poly, (-4, -0.2, 4, 11.22), 6.51, 14.15, 15.87, RED, axis=1)
    zone(m, poly, (-4, 11.22, 4, 31.3), 6.51, 10.72, 12.96, RED)
    for x in [-1.37, 0, 1.37]:
        sash(m, x, 8.03, 1, 1.96)
        sash(m, x, 11.12, 1.03, 1.93)
    band(m, 10.73, 4.38, 0.19, 0.2)
    for a, b in pairwise(np.linspace(0, math.pi, 20)):
        rod(
            m,
            *[(2.11 * math.cos(q), -0.19, 11.2 + 2.33 * math.sin(q)) for q in (a, b)],
            0.14,
            (123, 63, 47),
            8,
            "brick",
        )
    band(m, 14.02, 6.31, 0.19, 0.13)


def white(m, poly):
    zone(m, poly, (-5, -0.14, 5, 9.51), 5.3, 16.17, 16.59, CREAM, "paint", axis=1)
    for z in (9.72, 13.51, 15.98):
        band(m, z, 9.57, 0.18, 0.14)
    band(m, 16.17, 9.75, 0.33, 0.263)
    for s in (-1, 1):
        for z, h in [(6.96, 2.11), (10.52, 2.2), (14.1, 1.56)]:
            sash(m, s * 2.77, z, 1.44, h)
        x = s * 0.78
        door(m, x, 0.19, 5.99, 1.19, 2.58)
        panel(m, x, 0.21, 8.57, 1.17, 0.24, DARK)
        arc(m, x, 0.23, 8.57, 0.603)
        rail(m, s * 3.22, 0.52, 6.1, 3.09, 1.15)
    band(m, 9.18, 3.32, 0.41, 0.24)
    for x in [-1.56, 0, 1.56]:
        m.box(x, -0.23, 6.04, 0.212, 0.28, 3.15, TRIM, "ashlar")


def build(m, key):
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    q = np.array(next(a for a in data["extension"] if a["id"] == key)["outline"][0])
    i, fn = {
        HOUSE: (15, house),
        REGISTER: (4, register),
        PAIR: (2, georgian),
        COACH: (4, coach),
        WHITE: (3, white),
    }[key]
    a, b = q[i : i + 2]
    u = (b - a) / frame(m, a, b)
    poly = sh.Polygon((q - (a + b) / 2) @ np.stack([u, [-u[1], u[0]]]).T)
    fn(m, poly)
    m.angles.pop()
