"""Ocean Gate and the stores bordering Central Road at the Eastern Docks."""

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_marine import paved
from city_northamworks import shed, shutter
from old_holyrood import beam
from port_harbour import opening
from precinct_north import frame, logo
from special_sites import Site
from west_gate import prism

REG = json.loads(Path("studies/city-pass/oceangate.json").read_bytes())
KEYS = REPLACE = set(REG)
BRICK = (139, 81, 62)
COURSE = (179, 155, 121)
TRIM = (204, 206, 199)
DARK = (44, 48, 51)
BLUE = (45, 67, 93)
GLASS = (54, 81, 92)
ROOF = (82, 86, 87)
SILVER = (166, 170, 170)
WHITE = (223, 219, 209)


def office(m, plan):
    # The west porch sits well below the main eaves. Preserve the irregular
    # plan at all four breakfronts rather than extruding a bounding rectangle.
    porch = plan.intersection(sh.box(-18, -5, -10.331, 5))
    body = plan.difference(porch)
    shed(m, porch, -13.221, 8.324, 0.366, COURSE, ROOF)
    prism(m, body, 2.289, 7.167, COURSE, "brick", roof=None)
    prism(m, body, 7.163, 18.141, BRICK, "brick", roof=None)
    centre = np.array([2.945, -0.103])

    def height(x, y):
        return max(18.229, 23.752 - max(abs(x - centre[0]), abs(y - centre[1])) * 0.433)

    corners = [(-21, -21), (21, -21), (21, 21), (-21, 21), (-21, -21)]
    for a, b in pairwise(corners):
        c = (0, 0)
        for tri in sh.get_parts(
            sh.constrained_delaunay_triangles(
                body.intersection(sh.Polygon(np.array([a, b, c]) + centre))
            )
        ):
            if tri.area > 0.0001:
                m.poly(
                    [
                        (*p, height(*p))
                        for p in sh.orient_polygons(tri).exterior.coords[:-1]
                    ],
                    ROOF,
                    "paint",
                )
    # Local eastern face towards the car park. Sign, drum columns, red and
    # buff brick break and glazed corner from ABP annual review p.29.
    for a, b in pairwise(sh.orient_polygons(body).exterior.coords):
        width = frame(m, a, b)
        if width > 0.03:
            beam(
                m,
                (-width / 2, 0, height(*a)),
                (width / 2, 0, height(*b)),
                0.098,
                DARK,
                6,
            )
            m.poly(
                [
                    (-width / 2, 0, 18.121),
                    (width / 2, 0, 18.121),
                    (width / 2, 0, height(*b)),
                    (-width / 2, 0, height(*a)),
                ],
                ROOF,
                "paint",
            )
        east = min(a[0], b[0]) > 16
        if east:
            opening(m, 0.068, 0.156, 4.031, 9.942, 13.921, 7, 4, DARK, GLASS)
            for x in np.linspace(-4.903, 5.036, 8):
                m.box(x, -0.298, 4.134, 0.089, 0.089, 13.798, DARK)
            m.box(-2.243, -0.958, 7.119, 5.661, 1.712, 0.217, DARK)
            m.box(-2.243, -1.765, 7.302, 5.687, 0.182, 1.947, WHITE, "paint")
            logo(m, "ABP", -4.043, 1.926, 8.56, 1.624, 0.72, BLUE, None)
            m.box(-3.178, -1.91, 8.079, 0.036, 0.042, 0.797, BLUE)
            logo(m, "SOUTHAMPTON", -1.363, 1.924, 8.431, 3.312, 0.431, BLUE, None)
            logo(m, "OCEAN GATE", -1.282, 1.924, 7.804, 3.071, 0.492, BLUE, None)
            for x in (-4.613, -0.069):
                m.pole(x, -1.414, 0.195, 3.726, 7.164, SILVER)
                m.box(x, -1.622, 5.497, 0.273, 0.056, 0.384, (147, 52, 48))
            opening(m, -2.218, 0.374, 4.076, 3.819, 2.759, 4, 1, DARK, GLASS)
            for x in (-4.08, -0.529):
                m.lathe(
                    x,
                    -0.915,
                    [(0.294, 4.044), (0.427, 4.741), (0.021, 4.752)],
                    DARK,
                    14,
                )
                for t in np.arange(11) * 2.399:
                    beam(
                        m,
                        (x, -0.915, 4.684),
                        (
                            x + 0.39 * math.cos(t),
                            -0.915 + 0.39 * math.sin(t),
                            5.115 + 0.281 * math.cos(t),
                        ),
                        0.046,
                        (87, 93, 59),
                        5,
                    )
        elif width > 4.68:
            m.box(0, -0.034, 7.127, width, 0.114, 0.21, (116, 79, 64), "brick")
            count = max(2, round(width / 2.025))
            for j in range(count):
                x = width * ((j + 0.5) / count - 0.5)
                for h in (7.783, 11.162, 14.587):
                    opening(m, x, 0.072, h, 1.164, 2.224, 1, 1, DARK, GLASS)
            if min(a[0], b[0]) > 14 and min(a[1], b[1]) < -8:
                opening(
                    m,
                    width * 0.195,
                    0.082,
                    4.026,
                    1.287,
                    2.392,
                    1,
                    1,
                    DARK,
                    (69, 57, 53),
                )
            elif max(a[0], b[0]) > -10.2:
                opening(m, 0, 0.063, 4.837, width - 0.95, 1.611, count, 1, DARK, GLASS)
        m.angles.pop()


def roof_sign(m):
    # The name is read from the north side. Reproject the raised lettering
    # onto the shallow north pitch without disturbing the PV array.
    letters = Site(0, 0, 0)
    logo(letters, "HUELIN-RENOUF", 0, 0, 0, 24.301, 3.063, DARK, None)
    for parts in letters.parts.values():
        for tri, col in parts:
            m.poly(
                [
                    (-x, 10.667 - z, 12.796 - 0.105 * (10.667 - z - 4.12))
                    for x, _, z in tri
                ],
                col,
                "paint",
            )


def stores(m, plan, n, r):
    axis, peak, top, rise = r["profile"]
    colour = {981: (206, 195, 151), 836: WHITE, 683: (154, 179, 188), 1079: COURSE}.get(
        n, TRIM
    )
    shed(m, plan, peak, top, rise, colour, colour, axis)
    for i, (a, c) in enumerate(pairwise(plan.exterior.coords)):
        w = frame(m, a, c)
        if w > 2:
            m.box(0, -0.044, 3.291, w, 0.146, 1.18, ROOF, "paint")
            for x in np.arange(-w / 2 + 0.367, w / 2, 0.668):
                pt = np.array(a) + (np.array(c) - a) * (x / w + 0.5)
                z = top - rise * abs(pt[axis] - peak)
                m.box(x, -0.021, 4.432, 0.033, 0.062, z - 4.54, SILVER, "paint")
            if i == r["door_edge"]:
                if n == 1079:
                    opening(m, 0, 0.083, 4.021, w - 1.165, 1.76, 3, 1, DARK, GLASS)
                else:
                    for j in range(r["bays"]):
                        x = w * ((j + 0.5) / r["bays"] - 0.5)
                        shutter(
                            m,
                            x,
                            0.141,
                            3.784,
                            min(w / r["bays"] * 0.668, 5.997),
                            4.102 if n == 1122 else 5.212,
                        )
                        m.box(
                            x,
                            -0.286,
                            8.318 if n == 1122 else 9.317,
                            0.842,
                            0.315,
                            0.192,
                            WHITE,
                        )
        m.angles.pop()
    if n == 981:
        roof_sign(m)
    if n in (836, 981, 683):
        for sign in (-1,) if n == 981 else (-1, 1):
            for j in range({981: 22, 836: 15, 683: 6}[n]):
                a, w, inner, outer = {
                    981: (-17.443 + j * 1.588, 1.497, 0.613, 16.833),
                    836: (-12.621 + j * 1.716, 1.596, 1.161, 10.151),
                    683: (-7.111 + j * 2.422, 0.622, 1.765, 6.125),
                }[n]
                corners = []
                for x, y in ((a, inner), (a + w, inner), (a + w, outer), (a, outer)):
                    xy = (x, peak + y * sign) if axis else (peak + y * sign, x)
                    corners.append((*xy, top + 0.106 - y * rise))
                m.poly(
                    corners[:: 1 if (sign > 0) == bool(axis) else -1],
                    (51, 64, 76) if n != 683 else ROOF,
                    "paint",
                )


def build(m, key):
    row = REG[key]
    n = row["plot"]
    anchor = row["origin"]
    angle = row["angle"]
    ring = next(
        v["outline"][0]
        for v in json.loads(REPORT.read_bytes())["extension"]
        if v["id"] == key
    )
    u = np.array([math.cos(angle), math.sin(angle)])
    v = np.array([-u[1], u[0]])
    plan = sh.Polygon((np.asarray(ring) - anchor) @ np.stack([u, v]).T)
    site = Site(*anchor, 0, angle)
    if n == 1074:
        office(site, plan)

        def patch(coordinates, colour, h):
            paved(
                m,
                sh.Polygon([anchor + x * u + y * v for x, y in coordinates]),
                colour,
                h,
            )

        patch(
            [
                (15.25, -10.644),
                (20.481, -10.644),
                (22.607, -8.518),
                (22.607, 5.048),
                (16.317, 5.048),
                (16.317, -5),
                (15.25, -5),
            ],
            (161, 107, 85),
            0.077,
        )
        patch(
            [
                (20.564, -10.426),
                (22.521, -8.469),
                (22.521, -6.191),
                (21.876, -6.191),
                (21.876, -8.262),
                (20.272, -9.866),
            ],
            (212, 177, 113),
            0.101,
        )
    else:
        stores(site, plan, n, row)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
