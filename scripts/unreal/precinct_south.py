"""Westquay South, C049. See studies/city-centre/precinct-south.md.

Local east/north axes in metres, heights ODN. Retain SurveyCentre10 roof
plates. Replace the walls, glazing and painted metal of way/465660355.
"""

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from centre_export import letters
from centre_large import shopping
from union_castle import Geometry

ID = "way/465660355"
V2 = Path("runs/v2/glb/CityForge/report.json")
WHITE = (224, 219, 206)
SAND = (190, 179, 156)
BROWN = (117, 79, 57)
SLATE = (55, 55, 59)
BLACK = (29, 30, 33)
TUBE = (203, 207, 208)
BRASS = (193, 158, 96)
GLASS = (61, 90, 110)
HALO = (234, 210, 172)
SOFFIT = 19.64
DECK = 6.48


def obstacles():
    return [sh.box(-1144, 726, -1134.5, 785)]


def floor(m, shape, z, rgb, up=True):
    for t in sh.get_parts(sh.constrained_delaunay_triangles(shape)):
        ring = sh.orient_polygons(t, exterior_cw=not up).exterior
        m.poly([(*p, z) for p in ring.coords[:-1]], rgb, "plain")


def face(m, a, b, z, top, colour, role="plain"):
    m.poly([(*a, z), (*b, z), (*b, top), (*a, top)], colour, role)


def segment(m, a, b):
    x, y = np.subtract(b, a)
    m.angles.append((math.atan2(y, x), *np.mean([a, b], 0)))
    return math.hypot(x, y)


def label(m, text, w, z, h, front, color=WHITE):
    # Dimension in metres of the cap height, not the font em.
    part = m.parts["plain"]
    i = len(part)
    letters(m, text, w + 0.45, z, h * 1.5, front)
    for j in range(i, len(part)):
        part[j] = part[j][0], color


def box(m, x, y, z, w, d, h, c=BLACK, role="paint"):
    m.box(x, y, z, w, d, h, c, role)


def pipes(m, paths, normals, sides, role):
    """Rings joined at shared stations, with narrow bright crowns in daylight."""
    # Each path is a row of 3D pipe centres. The return side is recessed
    # against the building, so only the outer 240 degrees need geometry.
    theta = np.linspace(-2.12, 2.12, sides + 1)
    radius = 0.038 if role == "plain" else 0.063
    sections = paths[:, :, None, :] + radius * (
        np.cos(theta)[None, None, :, None] * normals[None, :, None, :]
        + np.sin(theta)[None, None, :, None] * [0.0, 0.0, 1.0]
    )
    a = sections[:, :, :-1]
    b = sections[:, :, 1:]
    xyz = np.stack(
        [
            a,
            np.roll(a, -1, axis=1),
            np.roll(b, -1, axis=1),
            a,
            np.roll(b, -1, axis=1),
            b,
        ],
        3,
    )
    m.parts[role].extend((tri, TUBE) for tri in xyz.reshape(-1, 3, 3))


def screen(m, poly):
    # Keep the surveyed roof break at the east end. The architectural
    # drawings show a smooth steel edge in front of the steps in the roof.
    line = poly.simplify(0.17).exterior
    count = 120
    pts = sh.get_coordinates(
        sh.line_interpolate_point(line, np.arange(count) / count, normalized=True)
    )
    pts = 0.58 * pts + 0.21 * (np.roll(pts, 1, axis=0) + np.roll(pts, -1, axis=0))
    tx = np.roll(pts, -1, axis=0) - np.roll(pts, 1, axis=0)
    n = tx[:, ::-1] * [1, -1] / np.linalg.norm(tx, axis=1, keepdims=True)
    x, y = pts.T
    ztop = 34.13 - 2.58 * np.clip((x + 1166) / 12, 0, 1) * np.clip((y - 714) / 10, 0, 1)
    # The spacing opens up towards a sweeping diagonal fold. Its apex
    # climbs from the plaza corner towards the link to Westquay North.
    apex = np.clip(0.18 + 0.009 * (y - 722), 0.12, 0.77)
    band = np.linspace(0, 1, 39)[:, None]
    warp = np.sin(band * np.pi) * np.tanh(4 * (band - apex)) * 0.121
    t = band + warp
    projection = 0.58 + 1.68 * np.maximum(
        0, 1 - np.abs(t - apex) / np.maximum(apex, 1 - apex)
    )
    centres = pts[None, :, :] + n[None, :, :] * projection[:, :, None]
    z = SOFFIT + 0.08 + (ztop - SOFFIT - 0.14) * t
    paths = np.dstack([centres, z])
    normals = np.column_stack([n, np.zeros(count)])
    pipes(m, paths, normals, 5, "paint")
    # Black support ribs closely behind the tubes, attached to the outer skin.
    for j in range(count):
        a = paths[:, j, :] - 0.085 * normals[j]
        across = np.array([-n[j, 1], n[j, 0], 0]) * 0.054
        for k, l in pairwise(sorted({0, int(np.searchsorted(t[:, j], apex[j])), 38})):
            m.poly(
                [a[k] - across, a[k] + across, a[l] + across, a[l] - across],
                SLATE,
                "plain",
            )
            m.poly(
                [a[k], a[l], a[l] - 0.22 * normals[j], a[k] - 0.22 * normals[j]],
                BLACK,
                "plain",
            )
        for k in [0, 38]:
            q = a[k]
            p = q - 2.65 * normals[j]
            m.poly([p - across, q - across, q + across, p + across], SLATE, "plain")

    # Shaded underside. A second family of smaller tubes turns under the
    # overhang above the esplanade and the southern entrance.
    for j in range(count):
        i = (j + 1) % count
        m.poly(
            [
                (*pts[j], SOFFIT),
                (*pts[i], SOFFIT),
                (*centres[0, i], SOFFIT),
                (*centres[0, j], SOFFIT),
            ],
            BLACK,
            "plain",
        )
    # Orient pipe cross-sections towards the pavement rather than outward.
    soffit_paths = np.stack([pts - d * n for d in np.arange(0.17, 3, 0.245)])
    theta = np.linspace(-np.pi / 2, np.pi / 2, 4)
    prof = (
        soffit_paths[:, :, None, :]
        + 0.038 * np.sin(theta)[None, None, :, None] * n[None, :, None, :]
    )
    levels = np.broadcast_to(SOFFIT - 0.049 - 0.038 * np.cos(theta), prof.shape[:-1])
    ring = np.concatenate([prof, levels[..., None]], axis=-1)
    for j, (px, py) in enumerate(pts):
        if px < -1162 and py > 712:
            continue
        i = (j + 1) % count
        for row in ring:
            for h in range(3):
                m.poly(
                    [row[j, h], row[i, h], row[i, h + 1], row[j, h + 1]],
                    (162, 161, 154),
                    "plain",
                )
        if j % 2 == 0:
            xy = pts[j] - 1.82 * n[j]
            box(m, *xy, SOFFIT - 0.19, 0.28, 0.28, 0.18)
            box(m, *xy, SOFFIT - 0.205, 0.184, 0.184, 0.027, HALO, "lamp")


def cinema(m, row):
    # Reuse the actual intersections with the upper wings, including
    # internal risers and all rooftop plant. Horizontal plain plates remain
    # in the parent mesh and must not be drawn a second time.
    source = Geometry()
    shopping(source, row, 49, letters)
    for xyz, _ in source.parts["plain"]:
        if np.ptp(xyz[:, 2]) > 0.01:
            xyz[np.isclose(xyz[:, 2], row["ground"] + 10.98), 2] = SOFFIT
            m.parts["plain"].append((xyz, (35, 38, 42)))
    # Each box has twelve triangles. Plant boxes protrude above their own
    # deck, while the coping stops just 50 mm above it.
    paint = source.parts["paint"]
    for i in range(0, len(paint), 12):
        group = paint[i : i + 12]
        low = min(v[:, 2].min() for v, _ in group)
        if any(abs(low - z) < 0.01 for z in (31.51, 34.15, 35.78, 32.47, 35.11, 36.74)):
            m.parts["paint"].extend(group)
    poly = sh.orient_polygons(sh.Polygon(row["outline"][0]))
    floor(m, poly, SOFFIT, BLACK, False)
    screen(m, poly)
    # Short observation window behind the veil above Casa Brasil.
    xy = np.array(row["outline"][0])
    for a, b in pairwise(xy):
        if min(a[0], b[0]) < -1156 or min(a[1], b[1]) < 715 or max(a[1], b[1]) > 733:
            continue
        w = segment(m, a, b)
        face(m, (-w / 2, -0.051), (w / 2, -0.051), 20.05, 22.72, GLASS, "glass")
        box(m, 0, -0.076, 20.05, w, 0.074, 0.106)
        box(m, 0, -0.076, 22.68, w, 0.074, 0.106)
        box(m, -w / 2, -0.079, 20.05, 0.074, 0.096, 2.66)
        m.angles.pop()


# Plan interpretation in ENU from ACME L2, L3 and the recorded outline.
# The wide cinema floor overhangs the occupied spaces below it. Preserve
# a mouth on the NW corner for the 11.84 m cross-street link.
PODIUM = [
    (-1215.5, 765),
    (-1215.5, 728),
    (-1214.4, 724),
    (-1212, 721.5),
    (-1207.5, 719.2),
    (-1200.5, 717.1),
    (-1188, 714.6),
    (-1169, 718.9),
    (-1158, 721.8),
    (-1152, 723.3),
    (-1149, 725.3),
    (-1147.1, 728.2),
    (-1146.2, 732.9),
    (-1146.7, 746.3),
    (-1147.1, 754),
    (-1146.4, 762.1),
    (-1144.5, 774),
    (-1143.5, 780.1),
    (-1143.9, 783.1),
    (-1145.3, 785.6),
    (-1148.6, 786.9),
    (-1152.3, 787),
    (-1165, 784.4),
    (-1188, 777.4),
    (-1211.5, 769.5),
    (-1211.5, 765),
    (-1215.5, 765),
]
# Lower level follows a shallower, straighter line than the upper glazing.
LOWER = [
    (-1215.5, 765),
    (-1215.5, 728),
    (-1214.4, 724),
    (-1212, 721.5),
    (-1207.5, 719.2),
    (-1200.5, 717.1),
    (-1188, 714.6),
    (-1169, 718.9),
    (-1158, 721.8),
    (-1152, 723.3),
    (-1144, 726),
    (-1144, 785),
    (-1152.3, 787),
    (-1165, 784.4),
    (-1188, 777.4),
    (-1211.5, 769.5),
    (-1211.5, 765),
    (-1215.5, 765),
]


def shell(m):
    floor(m, sh.Polygon(PODIUM), 10.18, (111, 110, 110), False)
    floor(m, sh.Polygon(LOWER), 10.17, (158, 149, 125))
    for a, b in pairwise(LOWER):
        if a == (-1144, 726):
            continue
        w = segment(m, a, b)
        # Blank precast plinth on the south face and punched loading bays
        # under the west glazing. The plaza side has independent shop rooms.
        harbor = a == (-1215.5, 765)
        face(m, (-w / 2, 0), (w / 2, 0), 2.6, 10.18, BLACK if harbor else WHITE)
        for center in np.linspace(-w / 2, w / 2, math.ceil(w / 2.75) + 1)[:-1]:
            box(m, center, -0.009, 3.12, 0.024, 0.03, 7.06, (126, 122, 113), "plain")
        if not harbor:
            for z in (8.74, 9.02, 9.3, 9.58, 9.86):
                box(m, 0, -0.037, z, w, 0.104, 0.201, WHITE, "plain")
        else:
            for k in range(7):
                x = -w / 2 + k * w / 7
                box(m, x, -0.17, 3.14, 0.46, 0.4, 5.07, SAND, "plain")
                if k >= 2:
                    for z in np.arange(4.08, 8.14, 0.195):
                        box(
                            m,
                            x + w / 14,
                            -0.048,
                            z,
                            w / 7 - 0.48,
                            0.078,
                            0.165,
                            (88, 91, 89),
                            "plain",
                        )
                else:
                    face(
                        m,
                        (x + 0.24, -0.031),
                        (x + w / 7 - 0.24, -0.031),
                        3.99,
                        7.5,
                        GLASS,
                        "glass",
                    )
                    for j in (-1, 0, 1):
                        box(m, x + w / 14 + j * 1.04, -0.107, 4, 0.08, 0.16, 3.5)
            for z in (8.38, 8.69, 9.00, 9.31, 9.62, 9.93):
                box(m, 0, -0.188, z, w, 0.42, 0.204, WHITE, "plain")
            m.angles.append((0, -w / 2 + 5.28, 0))
            box(m, 0, -0.255, 7.41, 9.84, 0.174, 1.29, (62, 42, 59))
            label(m, "HOLLYWOOD BOWL", 9.22, 8.01, 0.65, 0.36, (242, 142, 189))
            m.angles.pop()
        m.angles.pop()

    for a, b in pairwise(PODIUM):
        w = segment(m, a, b)
        count = max(1, math.ceil(w / 1.95))
        pitch = w / count
        for j in range(count):
            x = -w / 2 + j * pitch
            tint = np.array(GLASS) * (0.88 + 0.19 * ((j * 7 + count) % 13) / 13)
            for z, top in (
                (10.18, 13.18),
                (13.18, 15.57),
                (15.57, 18.01),
                (18.01, SOFFIT),
            ):
                face(m, (x, 0), (x + pitch, 0), z, top, tint, "glass")
            box(m, x, -0.048, 10.18, 0.063, 0.129, SOFFIT - 10.18)
        for z, h in [
            (10.18, 0.38),
            (13.18, 0.54),
            (15.57, 0.072),
            (18.01, 0.074),
            (19.39, 0.25),
        ]:
            box(m, 0, -0.068, z, w, 0.17, h, BLACK)
        # Slender bronze projecting shade over restaurant doors.
        box(m, 0, -0.43, 13.41, w, 0.84, 0.153, (149, 108, 78))
        if a == (-1211.5, 765):
            # Local +x is west, so the landing is on the north side.
            box(m, 0, -0.138, 11.84, w, 0.31, 0.056, TUBE)
            for dx in [-1.21, 0, 1.21]:
                box(m, dx, -0.189, 11.84, 0.081, 0.178, 2.49)
                box(m, dx, -0.29, 12.68, 0.046, 0.075, 0.63, TUBE)
            box(m, 0, -0.192, 14.33, 2.48, 0.197, 0.087)
        m.angles.pop()


def south(m):
    # The public stair faces out from the southern tip of the cinema.
    # Match the entrance to the flat run in the reconstructed plinth.
    left, right = (-1188, 714.6), (-1169, 718.9)
    w = segment(m, left, right)
    box(m, 0, -0.28, 10.07, w, 0.65, 0.19, WHITE, "plain")
    box(m, 0, -0.069, 10.5, 9.84, 0.16, 3.13, BLACK)
    for j in range(6):
        x = (j - 2.5) * 1.54
        face(m, (x - 0.72, -0.165), (x + 0.72, -0.165), 10.5, 13.46, GLASS, "glass")
        for dx in [-0.112, 0.112]:
            box(m, x + dx, -0.216, 11.38, 0.038, 0.072, 0.65, TUBE)
    # Sign below projecting tube soffit. Thin gold-white lettering on a
    # dark curved silhouette. Supporting rods finish just below the pipes.
    for x in [-7.1, -4.5, 4.5, 7.1]:
        box(m, x, -4.8, 17.9, 0.068, 0.068, 1.74)
    box(m, 0, -4.8, 17.26, 16, 0.22, 1.40, (33, 29, 49))
    label(m, "SHOWCASE CINEMA DE LUX", 15.72, 17.98, 0.95, 4.93, (233, 218, 243))
    for z in (17.26, 18.58):
        box(m, 0, -4.93, z, 16, 0.064, 0.048, (131, 96, 176))
    n = 32
    run = 0.327
    rise = (10.5 - 5.03) / n
    # Single turning landing and flush shallow final step at the upper door.
    for i in range(n):
        d = 0.43 + i * run + (1.9 if i >= 16 else 0)
        depth = run + (1.9 if i == 15 else 0)
        h = 10.5 - i * rise
        box(m, 0, -d - depth / 2, 4.38, 16.64, depth, h - 4.38, WHITE, "plain")
        box(m, 0, -d - depth + 0.032, h + 0.002, 16.14, 0.055, 0.007, (112, 111, 102))
    for x in (-8.12, -2.68, 2.68, 8.12):
        for i in [0, 16]:
            d = 0.43 + i * run + (1.9 if i else 0)
            z = 10.5 - i * rise
            for j in range(0, 17, 4):
                box(m, x, -d - j * run, z - j * rise, 0.051, 0.051, 1.002, TUBE)
            for u in (-0.023, 0.023):
                m.poly(
                    [
                        (x + u, -d, z + 0.96),
                        (x + u, -d - run * 16, z + 0.96 - rise * 16),
                        (x + u, -d - run * 16, z + 1.02 - rise * 16),
                        (x + u, -d, z + 1.02),
                    ],
                    TUBE,
                    "paint",
                )
            if i == 0:
                box(
                    m,
                    x,
                    -d - run * 16 - 0.95,
                    z - rise * 16 + 0.96,
                    0.055,
                    1.90,
                    0.056,
                    TUBE,
                )
    m.angles.pop()


def floor_dining(m, x, y, z, rot, chairs=True):
    # A dark bistro table on a pedestal and two compact slatted seats.
    m.angles.append((rot, x, y))
    box(m, 0, 0, z, 0.32, 0.32, 0.046, SLATE)
    box(m, 0, 0, z, 0.075, 0.075, 0.694, SLATE)
    box(m, 0, 0, z + 0.69, 0.643, 0.621, 0.051, (157, 106, 65), "plain")
    if chairs:
        for s in (-1, 1):
            for i in (-1, 1):
                for j in (-1, 1):
                    box(m, s * 0.598 + 0.179 * i, j * 0.161, z, 0.032, 0.032, 0.44)
            box(m, s * 0.598, 0, z + 0.426, 0.371, 0.391, 0.046, BROWN, "plain")
            for j in (-1, 1):
                box(m, s * 0.775, j * 0.161, z + 0.455, 0.033, 0.033, 0.382)
            for h in (0.56, 0.68, 0.8):
                box(m, s * 0.787, 0, z + h, 0.031, 0.373, 0.079, BROWN, "plain")
    m.angles.pop()


def shop(m, x, y, w, z, h, text, shade):
    # Local x runs north and the shop opens east. Low warm downlights
    # behind true panes read through the reflections under the deep deck.
    m.angles.append((math.pi / 2, x, y))
    b = m.box
    b(0, 3.32, z, w, 0.12, h, (67, 53, 45), "room")
    b(0, 1.62, z - 0.03, w, 3.32, 0.042, (120, 98, 72), "room")
    b(0, 1.62, z + h - 0.16, w, 3.32, 0.14, (91, 74, 58), "room")
    for side in (-1, 1):
        b(side * (w / 2 - 0.068), 1.637, z, 0.133, 3.45, h, (139, 118, 91), "room")
        for q in [-0.58, 0.72]:
            floor_dining(m, side * w * 0.289, 1.6 + q, z + 0.012, side * 0.092)
        b(side * 0.147, -0.165, z + 0.85, 0.033, 0.135, 0.672, TUBE, "paint")
    face(
        m,
        (-w / 2 + 0.106, 0),
        (w / 2 - 0.106, 0),
        z + 0.045,
        z + h - 0.81,
        GLASS,
        "pane",
    )
    for u in np.linspace(-w / 2 + 0.126, w / 2 - 0.126, 9):
        box(m, u, -0.044, z, 0.081, 0.133, h - 0.69)
    for u in [-1.144, 1.144]:
        box(m, u, -0.085, z, 0.072, 0.165, 2.44, SLATE)
    box(m, 0, -0.091, z + 2.429, 2.35, 0.171, 0.079, SLATE)
    box(m, 0, -0.043, z + h - 0.848, w, 0.19, 0.855, (40, 37, 37))
    box(m, 0, -0.126, z, w, 0.27, 0.071, SLATE)
    box(m, 0, -0.196, z + h - 0.142, w, 0.467, 0.118, BROWN)
    label(m, text, w - 0.54, z + h - 0.494, 0.483, 0.179, shade)
    for dx in np.linspace(-w * 0.394, w * 0.394, 5):
        box(m, dx, 1.054, z + h - 1.342, 0.02, 0.02, 1.309)
        box(m, dx, 1.054, z + h - 1.385, 0.278, 0.24, 0.24, BROWN)
        box(m, dx, 1.054, z + h - 1.438, 0.219, 0.201, 0.056, HALO, "lamp")
        for j in range(3):
            box(
                m,
                dx,
                3.23,
                z + 0.85 + j * 0.547,
                w * 0.19,
                0.21,
                0.11,
                (158, 108, 66),
                "room",
            )
            for a in range(4):
                colour = ((118, 70, 47), (50, 77, 58), (124, 99, 66))[(a + j) % 3]
                box(
                    m,
                    dx + (a - 1.5) * 0.211,
                    3.16,
                    z + 0.96 + j * 0.547,
                    0.103,
                    0.102,
                    0.247,
                    colour,
                    "room",
                )
    m.angles.pop()


# The upper walk rises gently onto the bridge towards Arundel Circus.
def walk(y):
    f = (y - 726) / 59
    return -1135.0 - 2.216 * np.sin(np.pi * f) ** 2, 10.42 + 1.42 * f


def promenade(m):
    box(m, -1139.25, 755.5, 3.27, 9.50, 59, DECK - 3.27, WHITE, "plain")
    for y in (726.116, 784.884):
        box(m, -1139.25, y, DECK, 9.5, 0.23, 0.71, SAND, "plain")
        box(m, -1139.25, y, DECK + 0.71, 9.5, 0.284, 0.085, WHITE, "plain")

    # Raised podium flush with the lower steps. Front edge handrail and
    # copper underside trims follow the same graded surface.
    def surface(xone, xtwo, lower, h, c, role="plain"):
        m.poly(
            [
                (xone[0], a, z + lower),
                (xone[1], b, u + lower),
                (xtwo[1], b, u + h),
                (xtwo[0], a, z + h),
            ],
            c,
            role,
        )

    for i, (a, b) in enumerate(pairwise(np.linspace(726, 785, 40))):
        x, z = walk(a)
        y, u = walk(b)
        edge = np.array([x, y])
        rear = np.array([-1149, -1149])
        surface(rear, edge, 0, 0, WHITE)
        surface(rear, edge, -0.423, -0.423, (133, 104, 79))
        surface(edge, edge, -0.424, 0, WHITE)
        for s in (1, -1):
            if s == -1 and b <= 782:
                continue
            q = edge - 0.085 if s == 1 else np.array([-1141, -1141]) + 0.073
            surface(q, q, 0.065, 1.061, (129, 153, 153), "pane")
            surface(q + 0.033, q + 0.033, 1.041, 1.117, BROWN)
            surface(q - 0.033, q + 0.033, 1.117, 1.117, (142, 99, 67))
            box(m, q[0], a, z, 0.062, 0.065, 1.093, TUBE)
        surface(edge + 0.013, edge + 0.013, -0.399, -0.312, (135, 92, 63))
        for d in (0.494, 0.78, 1.07, 1.35, 1.68, 2.03, 2.4, 2.78):
            surface(edge - d, edge - d + 0.042, -0.445, -0.445, BLACK)
        if i % 5 == 0:
            box(m, x - 1.52, a, z - 0.538, 0.143, 0.14, 0.114, HALO, "lamp")
    for y in [726.35, 738, 750, 762, 774, 784.65]:
        x, z = walk(y)
        box(m, x - 3.31, y, DECK, 0.481, 0.456, z - DECK - 0.32, WHITE, "plain")
        box(m, x - 3.31, y, DECK, 0.533, 0.518, 0.18, (103, 102, 98), "plain")
    # Closure at the end of the upper promenade facing the cinema.
    x, z = walk(726)
    box(m, -1142, 726.011, z - 0.432, 14, 0.038, 0.432, WHITE, "plain")
    for j in range(8):
        box(m, x - 1.54 * j - 0.09, 726.073, z, 0.058, 0.068, 1.08, TUBE)
    box(m, x - 5.44, 726.073, z + 1.044, 10.812, 0.086, 0.075, BROWN)
    face(
        m, (x - 10.83, 726.073), (x - 0.09, 726.073), z + 0.069, z + 1.04, GLASS, "pane"
    )
    for y in [728, 741, 746, 757, 766, 773]:
        x, z = walk(y)
        floor_dining(m, -1142.17, y, z + 0.005, np.pi / 2 + 0.16)
        floor_dining(m, -1141.41, y, DECK, np.pi / 2 - 0.04)
    # Small freestanding menu cases with bronze edging and printed rules.
    for y in (734, 753, 769, 781):
        box(m, -1140.9, y, DECK, 0.11, 0.55, 1.26, BLACK)
        box(m, -1140.829, y, DECK + 0.51, 0.052, 0.484, 0.694, BRASS)
        box(m, -1140.797, y, DECK + 0.531, 0.028, 0.446, 0.65, WHITE)
        for i in range(9):
            box(
                m,
                -1140.78,
                y,
                DECK + 0.597 + 0.059 * i,
                0.01,
                0.309 if i % 4 else 0.198,
                0.014,
                SLATE,
            )
    # South-to-north tenant order from 2017 ACME and Jack Hobhouse views.
    # Keep the changed retail epochs out of the building's name and ID.
    for a, b, text, shade in [
        (726, 737.8, "JAMIE'S", WHITE),
        (737.8, 749.7, "CAU", WHITE),
        (749.7, 761.6, "RED DOG SALOON", (241, 104, 79)),
        (761.6, 773.6, "THE REAL GREEK", WHITE),
        (773.6, 785, "FRANCO MANCA", WHITE),
    ]:
        z = walk(a)[1] - 0.475
        shop(m, -1143.95, (a + b) / 2, b - a, DECK, z - DECK, text, shade)
        # Shaded spandrel closes the wedge between restaurant and rising deck.
        face_height = walk(b)[1] - 0.407
        box(m, -1144.12, (a + b) / 2, z, 0.32, b - a, face_height - z, SLATE, "plain")
    # The upper ribbon has taller mullions and fewer visible brands.
    for x, y, z, h, w, angle, text in [
        (-1146, 731.5, 19.017, 0.73, 9, 1.37, "CASA BRASIL"),
        (-1146.22, 738.72, 15.112, 0.642, 5, 1.604, "ZIZZI"),
        (-1146.62, 747, 13.034, 0.388, 4.23, 1.607, "BYRON"),
        (-1146.53, 755, 18.814, 0.447, 6.2, 1.516, "COSMO"),
        (-1146, 760.1, 13.113, 0.437, 5.32, 1.476, "CABANA"),
    ]:
        m.angles.append((angle, x, y))
        box(m, 0, -0.345, z - h * 0.67, w, 0.103, h * 1.34, (45, 43, 43))
        label(m, text, w - 0.12, z, h, 0.414, HALO)
        m.angles.pop()


def build(m):
    row = next(x for x in json.loads(V2.read_bytes())["extension"] if x["id"] == ID)
    if row["ground"] != 4.45:
        raise ValueError(ID)
    cinema(m, row)
    shell(m)
    south(m)
    promenade(m)
