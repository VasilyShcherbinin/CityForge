"""Measured roof breaks in metres from the surveyed street wall.

The frame points right along the street and into the building. Heights are
relative to the release base (ODN), never to a different terrain cell per bay.
"""

import itertools
import math

import numpy as np
import shapely as sh

# Each row is height, depth of step, height ... . Ends extend to the outline.
SECTIONS = {
    16: (10.45, 7.55, 7.6, 16.5, 3.95),
    19: (6.1, 10, 3.3),
    28: (6.28, 10, 2.95),
    40: (7.72, 13, 4.4),
    46: (3.95, 4.65, 9.44),
    50: (11.55, 5, 12.48, 14, 7.1, 16, 4.2),
    53: (10.85, 8, 3.93, 25, 7.56),
    61: (12.8, 13, 4.1, 19, 7.08),
    71: (11.2, 12.7, 4.4),
    73: (9.55, 5.2, 4.47),
    84: (11.05, 12.6, 7.78),
    87: (11.48, 8.6, 8.4),
    89: (11.4, 8.55, 8.2, 14.4, 4.8),
    91: (11.28, 8.5, 8.2, 14.45, 4.5),
    99: (13.65, 29, 17.17, 73, 13.35),
    102: (11.42, 9, 13.64, 14, 8.15, 35, 11.51, 45, 14.68, 51, 11.5),
    113: (24.4,),
    123: (10.32, 5, 13.23, 13, 10.27),
    133: (15.2, 7, 23.65, 29, 19.55, 45, 23.1),
    146: (7.2, 9.55, 3.3),
    147: (11.4, 19.6, 5.2),
    149: (11.1, 19.4, 4.85),
    150: (11.14, 19.6, 4.93),
    152: (11.05, 19.3, 4.62),
    157: (11.5, 20, 8.2, 37, 6.5),
    160: (11.35, 21, 4.4, 41, 6.5),
    161: (10.55, 7.45, 7.6, 14.4, 4.22),
    169: (14.47, 96, 10.7),
    170: (11.3, 1.64, 14.43),
    173: (10.05,),
    176: (15.9, 10.6, 14.64, 17, 11.68, 25, 12.6),
    192: (12.45,),
    196: (10.2,),
    199: (7.5,),
    207: (15.23, 6, 12.2, 13, 33.86),
    208: (16.85,),
    222: (12.02,),
    223: (14.56, 5, 22.1, 33, 14.83),
    228: (8.44, 7.3, 5.96),
    238: (9.38, 6.9, 6.32),
    239: (11.84, 8.6, 3.23),
    240: (8.35, 6.8, 5.32),
    245: (11.32,),
}

# Rectangular wings clipped to the original perimeter. Last zone wins.
WINGS = {
    113: [
        (-7.6, -50, 50, 16, 32.38),
        (-50, 14, -9, 25, 5.1),
        (-7.6, 16, 50, 29, 26.75),
    ],
    123: [(-25, 16, -4, 28, 3.34)],
    133: [(-30, 7, -10, 29, 19.55)],
    173: [
        (-150, -50, -49, 60, 14.82),
        (-26, -30, 24, 24, 14.64),
        (-60, 50, 19, 62, 14.55),
        (29, 75, 52, 155, 12.5),
    ],
    196: [(2.74, -5, 15, 30, 3.2)],
    192: [(6.9, -25, 40, 40, 7.14)],
    199: [(-19, 0, 6, 42, 14.2), (-24, 23, -5, 44, 15.3)],
    208: [(-40, -30, -8, 25, 19.56), (-40, 25, -8, 75, 15.6), (-8, 19, 50, 70, 5.13)],
    222: [(-90, -30, -19, 80, 16.64)],
    245: [(-70, -15, -17.8, 43, 22.08)],
}


def partitions(poly, profile, wings=()):
    if not len(profile) % 2 or any(
        a >= b for a, b in itertools.pairwise(profile[1::2])
    ):
        raise ValueError(profile)
    limits = [poly.bounds[1] - 1, *profile[1::2], poly.bounds[3] + 1]
    blocks = [
        (poly.intersection(sh.box(poly.bounds[0] - 1, y, poly.bounds[2] + 1, Y)), h)
        for (y, Y), h in zip(itertools.pairwise(limits), profile[::2], strict=True)
    ]
    for x, y, X, Y, h in wings:
        mask = sh.box(x, y, X, Y)
        blocks = [(p.difference(mask), level) for p, level in blocks] + [
            (poly.intersection(mask), h)
        ]
    result = [
        (sh.orient_polygons(q), h)
        for p, h in blocks
        for q in sh.get_parts(p)
        if q.area > 0.0001
    ]
    if not result or abs(sum(s.area for s, h in result) - poly.area) > 0.001:
        raise ValueError("Incomplete stepped roof")
    return result


def window_row(m, a, b, bottom, top):
    width = math.dist(a, b)
    if width < 2.12 or top - bottom < 2.8:
        return
    dx, dy = np.subtract(b, a)
    m.angles.append((math.atan2(dy, dx), *a))
    floors = max(1, round((top - bottom) / 3.45))
    bays = max(1, round(width / 3.25))
    pitch = (top - bottom) / floors
    unit = width / bays
    for i in range(floors):
        for k in range(bays):
            u = (k + 0.5) * unit
            z = bottom + pitch * (i + 0.3)
            w = min(2.27, unit * 0.62)
            h = min(2.1, pitch * 0.54)
            for v, l, r, col, role in [
                (0.022, w + 0.15, h + 0.15, (188, 182, 169), "paint"),
                (0.034, w, h, (70, 91, 104), "glass"),
                (0.049, 0.064, h, (186, 184, 174), "paint"),
            ]:
                m.poly(
                    [
                        (u + s * l, -v, z + t * r + h / 2)
                        for s, t in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
                    ],
                    col,
                    role,
                )
    m.angles.pop()


def stepped(m, j, r, wall, colour, role):
    score, c, t, width, _, z = wall
    frame = np.array([t, [-t[1], t[0]]])
    ring = (np.array(r["outline"][0]) - c) @ frame.T
    # Release GLB and report round coordinates differently.
    ring[abs(ring[:, 1]) < 0.012, 1] = 0
    poly = sh.Polygon(ring)
    if not poly.is_valid:
        raise ValueError(j)
    parts = partitions(poly, SECTIONS[j], WINGS.get(j, ()))
    m.angles.append((math.atan2(t[1], t[0]), *c))
    for part, h in parts:
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
            m.poly(
                [(*p, z + h) for p in sh.orient_polygons(tri).exterior.coords[:-1]],
                (98, 102, 101),
                "plain",
            )
        for edge in [part.exterior, *part.interiors]:
            for a, b in itertools.pairwise(edge.coords):
                if math.dist(a, b) < 0.006:
                    continue
                # Clip vertical faces to exposed height along each shared step.
                segment = sh.LineString([a, b])
                intervals = [(0, segment.length, 0)]
                for other, level in parts:
                    if other is part:
                        continue
                    for boundary in sh.get_parts(segment.intersection(other.boundary)):
                        if boundary.length < 0.001:
                            continue
                        x, y = sorted(
                            segment.project(sh.Point(v))
                            for v in (boundary.coords[0], boundary.coords[-1])
                        )
                        intervals = [
                            (u, v, l)
                            for start, end, base in intervals
                            for u, v, l in [
                                (start, min(x, end), base),
                                (max(x, start), min(y, end), level),
                                (max(y, start), end, base),
                            ]
                            if v - u > 0.0001
                        ]
                for lo, hi, base in intervals:
                    if h <= base or hi - lo < 0.003:
                        continue
                    p, q = (segment.interpolate(v).coords[0] for v in (lo, hi))
                    m.poly(
                        [(*p, z + base), (*q, z + base), (*q, z + h), (*p, z + h)],
                        colour,
                        role,
                    )
                    if j in (170, 176) and (
                        min(p[1], q[1]) < 2 or (j == 170 and max(p[0], q[0]) < -7)
                    ):
                        continue
                    if (
                        (base or max(abs(p[1]), abs(q[1])) > 0.6)
                        and j not in (169, 173, 245)
                        and (j != 61 or min(p[1], q[1]) > 1)
                    ):
                        window_row(m, p, q, z + base, z + h)
    m.angles.pop()
    front = {113: 32.38, 133: 15.2, 173: 14.64, 199: 14.2}.get(j, SECTIONS[j][0])
    return score, c, t, width, front, z


def hanover(m, r, scene, wall):
    # Keep the bespoke projecting balconies, joinery and glazing on the north.
    c, t = wall[1:3]
    for role, (a, b) in r["faces"].items():
        if role not in ("District_Masonry", "District_Joinery", "District_Glass"):
            continue
        geo = scene.geometry[role]
        tri = geo.vertices[geo.faces[a:b]][:, :, [0, 2, 1]] * [1, -1, 1]
        take = ((tri[:, :, :2] - c) @ [-t[1], t[0]]).max(axis=1) < 1.1
        if role == "District_Masonry":
            take &= ((tri[:, :, :2] - c) @ [-t[1], t[0]]).min(axis=1) < -0.13
        for points in tri[take]:
            color, finish = {
                "District_Glass": ((68, 91, 105), "glass"),
                "District_Joinery": ((227, 220, 211), "paint"),
                "District_Masonry": ((152, 82, 57), "brick"),
            }[role]
            m.poly(points, color, finish)
