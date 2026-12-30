"""Revised roof plates and service floors for the large commercial buildings."""

import itertools
import math

import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate
from survey_blocks import Elevation, rect


def plates(m, r, j):
    if j == 210:
        # Narrow street block below the taller rear residential wings.
        levels = [
            (12.18, None, 3, "bar"),
            (
                18.41,
                sh.box(-989, 1364.5, -960, 1373.15).union(
                    sh.box(-976, 1358, -952, 1365)
                ),
                2,
                "bar",
            ),
            (
                29.96,
                sh.box(-975.2, 1364, -961, 1371.8).union(
                    sh.box(-975.2, 1358, -954, 1365)
                ),
                3,
                "bar",
            ),
            (33.87, sh.box(-972.4, 1358, -954, 1365), 1, "bar"),
        ]
    else:

        def q(x, y, w, d):
            return translate(
                rotate(rect(x, y, w, d), 7.55, origin=(0, 0)), -1209.27, 1224.86
            )

        levels = [
            (29.55, None, 8, "quilter"),
            (34.08, q(-4, 0, 34.5, 64).union(q(0, 0, 34.5, 24)), 1, "quilter"),
            (38.42, q(-5.35, 0, 15, 65).union(q(-0.5, 0, 25, 20.6)), 1, "quilter"),
            (
                40.95,
                q(-2.3, 0, 20.7, 16.7).union(
                    q(-7.5, 0, 9.1, 57).difference(q(-7.5, 0, 11, 46))
                ),
                0,
                "plant",
            ),
        ]
    block = Elevation()
    block.rng = np.random.default_rng(int(r["id"].split("/")[1]))
    base = r["ground"]
    shape = sh.Polygon(r["outline"][0])
    last = 0
    for h, mask, floors, style in levels:
        if mask is not None:
            shape = shape.intersection(mask)
        for poly in sh.get_parts(shape):
            if poly.area > 1:
                block.plate(
                    sh.orient_polygons(poly.simplify(0.04)),
                    base + last,
                    base + h,
                    floors,
                    style,
                    last == 0,
                )
        last = h
    for role, faces in block.parts.items():
        m.parts[role].extend(faces)


def shopping(m, r, j, letters, *, elevation=None):
    # ODN values read across flat spans, separate from gutter returns,
    # projecting atrium, service enclosures and the plaza below.
    south = j == 49
    z = r["ground"]
    poly = sh.Polygon(r["outline"][0])
    roof = 34.15 if south else 24.58
    faces = [(poly, roof)]

    def wing(mask, h):
        prev = faces[:]
        faces[:] = [(a.difference(mask), v) for a, v in prev] + [
            (poly.intersection(mask), h)
        ]

    if south:
        wing(sh.box(-1160, 719, -1100, 810), 31.51)
        wing(sh.box(-1197, 719, -1170, 769), 35.78)
    else:
        wing(sh.box(-1300, 778, -1140, 848), 22.55)
        wing(sh.box(-1300, 848, -1172, 1017), 33.25)
        wing(sh.box(-1266, 857, -1179, 910), 36.98)
        wing(sh.box(-1266, 961, -1209, 986), 36.84)
        wing(sh.box(-1172, 850, -1080, 953), 25.46)
        # The long lower band north of the glazed roof and the plant decks
        # behind the cinema follow separate ridges in the one metre sections.
        wing(sh.box(-1270, 919, -1202, 940), 28.24)
        wing(sh.box(-1270, 910, -1240, 919), 28.37)
        wing(sh.box(-1203, 910, -1174, 927), 36.28)
        wing(sh.box(-1200, 970, -1170, 1017), 28.07)
        wing(sh.box(-1240, 999, -1210, 1017), 28.16)
        wing(sh.box(-1195, 847, -1160, 858), 29.44)
        wing(sh.box(-1173, 899, -1146, 910), 28.57)
        wing(sh.box(-1049, 923, -1020, 938), 28.94)
        wing(sh.box(-1095, 914, -1068, 931), 28.74)
    if elevation:
        # Higher roof at the rounded John Lewis corner and the enclosed
        # connection above Portland Terrace, identified in the 1 m DSM.
        wing(sh.box(-1275, 990, -1254.4, 1016), 36.58)
        wing(sh.box(-1254.35, 1000, -1226, 1017), 28.55)
        wing(sh.box(-1257, 936, -1213, 945), 29.05)
        wing(sh.box(-1211, 978, -1174, 995), 28.31)
        wing(sh.box(-1237, 985, -1211, 996), 33.21)
        wing(sh.box(-1241, 960, -1214, 978), 36.48)
        wing(sh.box(-1217, 848, -1172, 856), 27.94)
        wing(sh.box(-1195, 919, -1168, 926), 36.64)
        wing(sh.box(-1186, 930, -1169, 947), 32.15)
        wing(sh.box(-1174, 866, -1166, 913), 36.98)
        wing(sh.box(-1166, 885, -1158, 908), 29.22)
        wing(sh.box(-1099, 907, -1083, 930), 30.74)
    pieces = [
        (sh.orient_polygons(g), h)
        for a, h in faces
        for g in sh.get_parts(a)
        if g.area > 0.004
    ]
    if abs(sum(g.area for g, h in pieces) - poly.area) > 0.01:
        raise ValueError(j)
    silver = (193, 200, 198)
    for g, h in pieces:
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(g)):
            m.poly(
                [(*p, h) for p in sh.orient_polygons(tri).exterior.coords[:-1]],
                (132, 137, 139),
                "plain",
            )
        for ring in (g.exterior, *g.interiors):
            for a, b in itertools.pairwise(ring.coords):
                w = math.dist(a, b)
                if w < 0.012:
                    continue
                # Upper roof risers meet the glazed podium. Keep all bays on the exterior.
                outer = (
                    poly.boundary.distance(sh.Point(np.mean([a, b], axis=0))) < 0.001
                )
                if outer and elevation:
                    elevation(m, a, b, h)
                    continue
                start = z + 10.98
                m.poly(
                    [(*a, start), (*b, start), (*b, h), (*a, h)],
                    (74, 79, 84) if south else (186, 160, 137),
                    "plain",
                )
                if not outer:
                    continue
                dx, dy = np.subtract(b, a)
                m.angles.append((math.atan2(dy, dx), *np.mean([a, b], axis=0)))
                m.poly(
                    [
                        (-w / 2, 0, z),
                        (w / 2, 0, z),
                        (w / 2, 0, z + 11),
                        (-w / 2, 0, z + 11),
                    ],
                    (54, 84, 104),
                    "glass",
                )
                for i in [z, z + 5.5, z + 10.75, h - 0.27]:
                    m.box(0, -0.12, i, w, 0.31, 0.32, silver, "paint")
                for x in np.linspace(-w / 2, w / 2, math.ceil(w / 3) + 1)[:-1]:
                    m.box(x, -0.08, z, 0.126, 0.19, 11, silver, "paint")
                if south:
                    for t in np.arange(z + 11.35, h - 0.42, 0.81):
                        m.box(0, -0.12, t, w, 0.22, 0.355, silver, "paint")

                m.angles.pop()
        # Low paired service boxes on the broad decks.
        for x in np.arange(g.bounds[0] + 8, g.bounds[2], 19):
            for y in np.arange(g.bounds[1] + 10, g.bounds[3], 26):
                if not g.contains(sh.box(x - 3, y - 3, x + 3, y + 3)):
                    continue
                if not south and -1262 < x < -1175 and 850 < y < 922:
                    continue
                if int(x + 2 * y) % 7 < 3:
                    continue
                m.box(x, y, h, 5.2, 3.25, 0.96, (166, 171, 169), "paint")
                for dx in [-1.17, 1.17]:
                    m.box(x + dx, y, h + 0.96, 1.86, 2.33, 0.12, (77, 86, 88), "paint")
    if not south:
        # Continue the original west wall sign across the subdivision.
        m.angles.append((math.atan2(-65.53, 16.81), -1246.39, 883.48))
        if not elevation:
            letters(m, "WESTQUAY", 31, 27.2, 4.06, 0.29)
        m.angles.pop()
        # Barrel roof and transverse glazing bars over the central concourse.
        for x in np.arange(-1257, -1185, 3):

            def crown(v):
                return 38.85 - 1.83 * ((v + 1221) / 36) ** 2

            a, b = crown(x), crown(x + 3)
            m.poly(
                [(x, 858, a), (x + 3, 858, b), (x + 3, 909, b), (x, 909, a)],
                (86, 133, 148),
                "glass",
            )
            m.box(x, 883.5, a - 0.12, 0.27, 51, 0.26, silver, "paint")
            for y in np.arange(858, 910, 5.1):
                m.box(x + 1.5, y, (a + b) / 2 - 0.03, 3, 0.16, 0.18, silver, "paint")
            for y in (858, 909):
                pts = [(x, y, 36.94), (x + 3, y, 36.94), (x + 3, y, b), (x, y, a)]
                m.poly(pts if y == 858 else pts[::-1], silver, "paint")
