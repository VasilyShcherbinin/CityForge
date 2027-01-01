"""Industrial frontage and roof profiles between Victoria and Wilson streets.

Axes derived from the three blocks, heights in m ODN from EA flight P_13093.
Street-facing finishes at Victoria follow Acuitus lots 50 and 51.
"""

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_marine import paved
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/northamworks.json").read_bytes())
KEYS = REPLACE = set(STUDY)
BRICK = (151, 81, 56)
BUFF = (183, 147, 105)
PANEL = (179, 181, 178)
IRON = (67, 68, 68)
DARK = (44, 47, 46)
SHEET = (125, 126, 122)
WHITE = (220, 219, 212)
GLASS = (66, 88, 99)
PV = (53, 64, 72)
RUST = (122, 90, 74)
RED = (167, 34, 42)


def shed(m, shape, ridge, top, rise, wall=BRICK, roof=SHEET, axis=0):
    if shape.is_empty:
        return
    prism(
        m,
        shape,
        1.394,
        top,
        wall,
        "brick" if wall in (BRICK, BUFF) else "paint",
        axis,
        ridge,
        rise,
        roof=None,
    )
    for side in [-1, 1]:
        lo, hi = (-90, ridge) if side == -1 else (ridge, 90)
        mask = sh.box(lo, -90, hi, 90) if not axis else sh.box(-90, lo, 90, hi)
        for tri in sh.get_parts(
            sh.constrained_delaunay_triangles(shape.intersection(mask))
        ):
            if tri.area > 0.0001:
                m.poly(
                    [
                        (*p, top - abs(p[axis] - ridge) * rise)
                        for p in sh.orient_polygons(tri).exterior.coords[:-1]
                    ],
                    roof,
                    "paint",
                )


def shutter(m, x, d, z, w, h):
    m.box(x, -d, z - 0.23, w + 0.282, 0.216, h + 0.327, IRON)
    m.box(x, -d - 0.12, z - 0.20, w, 0.073, h + 0.21, PANEL, "paint")
    for y in np.arange(z, z + h, 0.181):
        m.box(x, -d - 0.169, y, w, 0.032, 0.021, SHEET)


def portmere(m, plan):
    prism(m, plan, 1.481, 9.162, BRICK, "brick", roof=IRON)
    # Red spandrels and white verticals continue around the narrow entrance.
    b = m.box
    b(31.043, 0.171, 9.163, 16.381, 0.322, 0.126, IRON)
    b(31.046, 0.211, 5.41, 15.147, 0.209, 1.414, RED, "paint")
    opening(m, 31.046, -0.111, 6.774, 14.946, 1.974, 17, 1, WHITE, GLASS)
    for x in np.linspace(23.565, 38.528, 18):
        b(x, 0.064, 5.451, 0.041, 0.103, 1.302, WHITE)
    for x in np.linspace(23.998, 38.088, 17):
        b(x, -0.018, 8.293, 0.855, 0.039, 0.052, WHITE)
    opening(m, 33.107, -0.114, 3.734, 10.846, 1.628, 12, 1, WHITE, GLASS)
    opening(m, 25.546, -0.062, 2.577, 3.861, 2.736, 4, 2, (88, 61, 50), GLASS)
    for x in (24.728, 24.927):
        b(x, -0.167, 3.231, 0.036, 0.086, 0.627, WHITE)
    b(25.536, -0.143, 5.024, 4.025, 0.638, 0.083, IRON)
    for x, y, z, w, h in [
        (25.552, 0.485, 5.184, 4.29, 0.349),
        (31.127, -0.056, 8.992, 4.27, 0.33),
    ]:
        logo(m, "Portmere Rubber Ltd", x, y, z, w, h, WHITE, DARK)
    b(23.42, 0.037, 8.248, 0.173, 0.188, 0.158, WHITE)
    m.pole(22.872, 3.533, 0.071, 2.17, 9.15, IRON, 8)
    # Sectioned low link to the rear workshop.
    shed(m, sh.box(22.972, 12.526, 39.132, 20.938), 31.136, 7.413, 0.24, BRICK, IRON)


def victoria(m, plan, n):
    if n == 4106:
        portmere(m, plan)
    elif n == 4103:
        shed(m, plan, 46.61, 9.969, 0.425, BUFF, WHITE)
        for x, z in [(40.481, 7.361), (54.52, 6.647)]:
            beam(m, (x, -0.146, z), (46.61, -0.146, 10.071), 0.128, WHITE)
        opening(m, 41.789, 0.117, 2.569, 1.139, 2.806, 1, 2, WHITE, GLASS)
        for x in (46.534, 48.132, 51.327, 52.912):
            opening(m, x, 0.119, 3.552, 1.177, 0.987, 2, 1, PANEL, GLASS)
        m.box(41.807, -0.271, 5.706, 0.321, 0.294, 0.218, IRON)
        m.pole(54.267, -0.12, 0.074, 2.221, 6.676, IRON, 8)
    elif n == 4096:
        # The west third of this map outline is an open yard.
        bay = plan.intersection(sh.box(60.941, -3, 78, 21))
        shed(m, bay, 67.84, 10.749, 0.389, BRICK, RUST)
        for x, z in [(60.947, 8.102), (75.897, 7.614)]:
            beam(m, (x, -0.194, z), (67.84, -0.194, 10.78), 0.088, IRON)
        for x in (63.478, 67.916):
            shutter(m, x, 0.152, 2.361, 3.824, 4.119)
        opening(m, 72.006, 0.19, 2.472, 1.161, 2.382, 1, 1, WHITE, GLASS)
        m.box(72.467, -0.247, 5.868, 4.785, 0.214, 1.211, WHITE, "paint")
        for x in (63.49, 67.93):
            m.box(x, -0.217, 6.711, 3.912, 0.164, 0.356, WHITE)
        for y in (4.182, 8.624, 13.337):
            m.poly(
                [
                    (x, u, 10.816 - abs(x - 67.84) * 0.389)
                    for x, u in [
                        (62.116, y),
                        (66.854, y),
                        (66.854, y + 1.281),
                        (62.116, y + 1.281),
                    ]
                ],
                PANEL,
                "paint",
            )
    elif n == 4132:
        for lo, hi, peak, z in [
            (39, 53.298, 46.61, 9.969),
            (53.298, 62.61, 57.982, 8.891),
            (62.61, 76, 66.67, 8.81),
        ]:
            shed(
                m,
                plan.intersection(sh.box(lo, 16, hi, 41)),
                peak,
                z,
                0.423,
                BUFF if lo == 39 else BRICK,
            )
        m.angles.append((math.pi, 51.823, 39.041))
        shutter(m, 4.73, 0.36, 2.374, 4.078, 3.687)
        opening(m, -6.209, 0.41, 4.389, 5.648, 1.12, 4, 1, PANEL, GLASS)
        m.angles.pop()
    elif n == 4138:
        shed(
            m,
            plan.intersection(sh.box(-10, -4, 13.929, 40)),
            2.717,
            10.91,
            0.214,
            PANEL,
            WHITE,
        )
        shed(
            m,
            plan.intersection(sh.box(13.929, 18, 44, 42)),
            29.812,
            10.278,
            0.033,
            BRICK,
            SHEET,
            1,
        )
        shutter(m, 2.85, 2.149, 2.624, 5.76, 4.834)
        for x in (-5.611, 10.6):
            opening(m, x, 2.18, 3.839, 2.658, 1.526, 2, 1, IRON, GLASS)
        m.angles.append((math.pi, 26.929, 38.594))
        for x in (-8.48, 8.48):
            shutter(m, x, 0.101, 2.651, 5.124, 4.115)
        m.angles.pop()
    elif n == 4019:
        shed(
            m,
            plan.intersection(sh.box(17.855, -31, 60, -14)),
            -21.865,
            11.72,
            0.338,
            PANEL,
            WHITE,
            1,
        )
        for lo, hi, h in [(-45, -31.045, 7.074), (-31.045, -15, 8.978)]:
            prism(
                m,
                plan.intersection(sh.box(8, lo, 17.855, hi)),
                1.564,
                h,
                BRICK,
                "brick",
                roof=SHEET,
            )
        for a in (18.833, 28.59, 38.347, 48.104):
            for row in range(6):
                x = a + row * 1.589
                for y in (-28.769, -20.965):
                    m.poly(
                        [
                            (u, v, 11.824 - abs(v + 21.865) * 0.338)
                            for u, v in (
                                (x, y),
                                (x + 1.472, y),
                                (x + 1.472, y + 4.228),
                                (x, y + 4.228),
                            )
                        ],
                        PV,
                        "paint",
                    )
        m.angles.append((math.pi, 38.149, -16.002))
        for j in range(8):
            x = (j - 3.5) * 4.801
            if j in (1, 5):
                shutter(m, x, 0.191, 2.631, 3.988, 4.714)
            else:
                opening(m, x, 0.202, 6.412, 4.471, 1.764, 4, 1, IRON, GLASS)
        m.angles.pop()


def signworks(m, plan):
    for i in range(2):
        peak = 6.713 + i * 13.564
        shed(
            m,
            plan.intersection(
                sh.box(-1 if i == 0 else 13.487, -2, 13.487 if i == 0 else 29, 30)
            ),
            peak,
            10.232,
            0.099,
            PANEL,
            (157, 155, 147),
        )
        for x in (peak - 3.6, peak + 3.6):
            for j in (5.9, 13.842, 21.241):
                m.poly(
                    [
                        (u, v, 10.318 - abs(u - peak) * 0.099)
                        for u, v in (
                            (x - 1.06, j),
                            (x + 1.06, j),
                            (x + 1.06, j + 3.568),
                            (x - 1.06, j + 3.568),
                        )
                    ],
                    SHEET,
                    "paint",
                )
    shutter(m, 6.051, 0.063, 2.962, 4.956, 4.513)
    opening(m, 15.574, 0.121, 4.176, 7.284, 1.576, 5, 1, IRON, GLASS)
    m.angles.append((math.pi / 4, 24.664, 3.041))
    opening(m, 0, 0.136, 2.948, 6.267, 3.814, 5, 2, IRON, GLASS)
    m.angles.pop()


def works(m, plan):
    # High, slightly barrelled southern hall. The larger central vault
    # rises from a lower roof, with its crest perpendicular to Wilson St.
    def part(l, b, r, t):
        return plan.intersection(sh.box(l, b, r, t))

    shed(
        m,
        part(-1, -12.413, 54.57, 22.227).difference(sh.box(-2, 10.61, 7.526, 22.227)),
        4.021,
        15.94,
        0.108,
        PANEL,
        (155, 154, 147),
        1,
    )
    shed(m, part(-1, 10.61, 7.526, 22.227), 10.746, 14.57, 0.632, BRICK, SHEET, 1)
    prism(m, part(6, -16, 54.57, -12.413), 1.433, 6.129, BRICK, "brick", roof=IRON)
    for j in range(19):
        x = 7.41 + 2.389 * j
        for y in (-7.568, 8.417):
            if y > 0 and x > 24:
                continue
            m.poly(
                [
                    (u, v, 16.039 - abs(v - 4.021) * 0.108)
                    for u, v in (
                        (x, y),
                        (x + 1.057, y),
                        (x + 1.057, y + 4.667),
                        (x, y + 4.667),
                    )
                ],
                SHEET,
                "paint",
            )
    prism(
        m, part(24.897, 15.2, 54.57, 36.823), 1.433, 15.686, BRICK, "brick", roof=IRON
    )

    def arc(y):
        return 20.676 - 0.0241 * (y - 21.42) ** 2

    for a, b in pairwise(np.linspace(6.75, 36.02, 29)):
        m.poly(
            [
                (x, y, arc(y))
                for x, y in [(24.897, a), (54.57, a), (54.57, b), (24.897, b)]
            ],
            WHITE,
            "paint",
        )
        for x in (24.897, 54.57):
            m.poly(
                [(x, a, 15.12), (x, b, 15.12), (x, b, arc(b)), (x, a, arc(a))],
                PANEL,
                "paint",
            )
    for x in np.linspace(25.024, 54.351, 7):
        for a, b in pairwise(np.linspace(6.75, 36.02, 15)):
            beam(m, (x, a, arc(a) + 0.018), (x, b, arc(b) + 0.018), 0.057, PANEL, 6)
    prism(m, part(54.57, -13, 69, 35.534), 1.431, 10.061, PANEL, "paint", roof=SHEET)
    prism(
        m, part(24.897, 36.823, 27.281, 40.53), 1.433, 10.23, BRICK, "brick", roof=IRON
    )
    prism(
        m, part(43.997, 36.823, 54.57, 42.498), 1.433, 9.65, PANEL, "paint", roof=SHEET
    )
    for lo, hi, b, t, peak, z, rise in [
        (-1, 24.897, 22.227, 41.43, 31.667, 14.56, 0.46),
        (-1, 25.238, 41.43, 58.973, 50.216, 12.88, 0.32),
        (25.238, 33.897, 40.53, 58.973, 49.752, 10.766, 0.3),
        (33.897, 70, 42.498, 58.973, 46.652, 8.948, 0.196),
        (-1, 69, 58.973, 68, 59.18, 7.79, 0.143),
    ]:
        shed(m, part(lo, b, hi, t), peak, z, rise, BRICK, SHEET, 1)
        if lo < 0 and b < 58:
            for x in np.arange(4, 23, 3.022):
                for y in (peak - 5.786, peak + 2.619):
                    m.poly(
                        [
                            (u, v, z + 0.087 - abs(v - peak) * rise)
                            for u, v in [
                                (x, y),
                                (x + 0.87, y),
                                (x + 0.87, y + 3.03),
                                (x, y + 3.03),
                            ]
                        ],
                        IRON,
                        "paint",
                    )
    shed(m, part(21, -40, 55.251, -16), -26.41, 8.317, 0.095, BRICK, SHEET, 1)
    shed(m, part(55.251, -40, 68, -13), -30.836, 9.446, 0.084, PANEL, PANEL, 1)
    # Solar field faces Rochester Street, parallel to the chamfered plot.
    for x in np.arange(24.883, 53, 1.949):
        for y in [-33.41, -31.3]:
            m.poly(
                [
                    (u, v, 8.396 - abs(v + 26.41) * 0.095)
                    for u, v in (
                        (x, y),
                        (x + 1.84, y),
                        (x + 1.84, y + 1.99),
                        (x, y + 1.99),
                    )
                ],
                PV,
                "paint",
            )
    m.angles.append((-math.pi / 2, 0, 0))
    for y in (6.051, 31.66, 50.084):
        shutter(m, -y, 0.063, 2.516, 5.266, 5.169)
        opening(m, -y, 0.141, 8.338, 11.288, 1.728, 9, 1, IRON, GLASS)
    m.angles.pop()


def build(m, key):
    n = STUDY[key]["plot"]
    raw = json.loads(REPORT.read_bytes())
    ring = next(r["outline"][0] for r in raw["extension"] if r["id"] == key)
    anchor, angle = (
        ([53.92, 1447.7], -0.1187)
        if n == 4329
        else (ring[1], 0.246667)
        if n == 4229
        else ([43.73, 1367.42], -0.254)
    )
    u = [math.cos(angle), math.sin(angle)]
    plan = sh.Polygon((np.array(ring) - anchor) @ np.array([u, [-u[1], u[0]]]).T)
    site = Site(*anchor, 0, angle)
    if n == 4096:
        paved(
            m,
            sh.Polygon(ring).intersection(sh.Polygon(STUDY[key]["clearance"])),
            (106, 105, 99),
            0.073,
        )
    if n == 4329:
        works(site, plan)
    elif n == 4229:
        signworks(site, plan)
    else:
        victoria(site, plan, n)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
