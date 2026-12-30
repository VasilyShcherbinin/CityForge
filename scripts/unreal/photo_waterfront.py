"""Ocean Village photographic corrections in ENU metres, based on real v2 panel planes."""

import json
from math import atan2, cos, pi, sin

import harbour_detail as hd
import numpy as np
import tower_detail as td
import trimesh
from union_castle import Geometry

BRONZE = (105, 71, 57)
SHADOW = (39, 44, 49)
SILVER = (170, 178, 176)
WHITE = (231, 230, 222)


def projecting_core(m, panels, moresby):
    """Follow the narrow terracotta stack beside each projecting balcony stack."""
    rows = {}
    for a, b, c in panels:
        if moresby:
            match = 77.8 < a[1] < 78.1 and -147.1 < a[0] < -142.9
        else:
            match = 110 < a[1] < 112 and -126.35 < a[0] < -124.7
        if match:
            rows.setdefault(a[2], []).append((a, b, c))

    if len(rows) != (21 if moresby else 11):
        raise ValueError("Changed Admirals Quay panel layout")

    for i, (_, row) in enumerate(sorted(rows.items())):
        row.sort(key=lambda p: p[0][0])
        w, z, h = m.along((row[0][0], *row[-1][1:]))
        # Keep within the balcony depth, leaving the adjacent door and handrail clear.
        depth = 1.17 if moresby else 1.10
        m.box(w / 2, -depth / 2, z, w, depth, h, BRONZE, "plain")
        if i:
            m.box(
                w / 2,
                -depth / 2,
                z - 0.021,
                w - 0.014,
                depth - 0.012,
                0.024,
                SHADOW,
                "metal",
            )
        if i == len(rows) - 1:
            m.box(
                w / 2,
                -depth / 2,
                z + h - 0.02,
                w + 0.064,
                depth + 0.084,
                0.064,
                SHADOW,
                "metal",
            )

        # Small stair lights and a continuous strip of narrow lights. The strip
        # lies away from the balconies on Hawkins and beside them on Moresby.
        x = w * 0.345 if moresby else w * 0.39
        window_w = w * 0.237
        strip = w * 0.873
        for xx, ww, zz, hh in (
            (x, window_w, z + 0.29 * h, 0.45 * h),
            (strip, 0.125 * w, z + 0.04, h - 0.08),
        ):
            m.box(xx, -depth - 0.019, zz, ww, 0.062, hh, SHADOW, "metal")
            m.box(
                xx,
                -depth - 0.051,
                zz + 0.058,
                ww - 0.115,
                0.014,
                hh - 0.116,
                (74, 96, 110),
                "glass",
            )
            m.box(
                xx,
                -depth - 0.07,
                zz - 0.022,
                ww + 0.04,
                0.162,
                0.045,
                td.SILVER,
                "metal",
            )

        # Recessed joints between narrow rainscreen boards, interrupted at openings.
        for t in np.arange(0.08, w, 0.165):
            if abs(t - strip) < 0.063 * w + 0.022:
                continue
            spans = [(0.006, h - 0.012)]
            if abs(t - x) < window_w * 0.5 + 0.022:
                spans = [(0.006, 0.29 * h - 0.03), (0.74 * h + 0.018, 0.26 * h - 0.024)]
            for offset, length in spans:
                m.poly(
                    [
                        (t + dx, -depth - 0.005, z + offset + dz)
                        for dx, dz in ((0, 0), (0.023, 0), (0.023, length), (0, length))
                    ],
                    (57, 42, 36),
                    "plain",
                )


def tower(scene, row, moresby):
    m = td.Detail()
    projecting_core(m, td.panels(scene, row, "Terracotta"), moresby)
    for panel in td.panels(scene, row, "Balustrades"):
        w, z, h = m.along(panel)
        m.box(w / 2, -0.034, z - 0.151, w + 0.012, 0.135, 0.185, SHADOW, "metal")
        m.box(w / 2, -0.026, z + h - 0.023, w + 0.015, 0.083, 0.051, td.FRAME, "metal")
    # Dry joints in the silver panels behind the west ribbon windows.
    for panel in td.panels(scene, row, "Cladding"):
        w, z, h = m.along(panel)
        for x0, x1, z0, z1 in [(0, 0.026, z, z + h), (0.026, w, z, z + 0.028)]:
            m.poly(
                [(x0, -0.01, z0), (x1, -0.01, z0), (x1, -0.01, z1), (x0, -0.01, z1)],
                (92, 98, 101),
                "metal",
            )
    m.angles = [0]
    return m


def roof(m):
    # White parapet follows the rounded plant deck. Its height stays below
    # the tops of the existing sixteen fans.
    path = []
    for i, (x, y) in enumerate(((17, 8.5), (-17, 8.5), (-17, -8.5), (17, -8.5))):
        for a in np.linspace(i * pi / 2, (i + 1) * pi / 2, 9):
            path.append((x + 1.72 * cos(a), y + 1.72 * sin(a)))
    for (x, y), (u, v) in zip(path, path[1:] + path[:1], strict=True):
        length = np.hypot(u - x, v - y)
        m.angles.append((atan2(v - y, u - x), (x + u) / 2, (y + v) / 2))
        m.box(0, 0, 23.91, length + 0.016, 0.13, 0.40, WHITE, "paint")
        m.box(0, 0, 24.31, length + 0.019, 0.165, 0.048, SILVER, "metal")
        m.angles.pop()
    for side in [-1, 1]:
        y = 7.2 * side
        for x in np.arange(-16, 15.6, 1.5):
            m.box(x, y, 24.46, 0.068, 1.10, 0.085, td.SILVER, "metal")
        for offset in [-0.36, 0.36]:
            m.box(
                10.5, side * 5.86 + offset, 24.13, 12.2, 0.26, 0.27, td.SILVER, "metal"
            )
        for x in (6, 9, 12, 15):
            for yy in [1.4, 4]:
                m.box(x, side * (yy + 0.952), 24.27, 2.1, 0.035, 0.49, SHADOW, "metal")
                for z in [24.35, 24.45, 24.55, 24.65]:
                    m.box(
                        x, side * (yy + 0.973), z, 2.12, 0.051, 0.026, SILVER, "metal"
                    )


def hotel():
    m = Geometry()
    m.angles.append((hd.YAW, *hd.ORIGIN[:2]))
    roof(m)
    # New metal face caps on the ballroom's existing double-height curtain wall.
    for y in np.linspace(-7.08, 7.08, 12):
        m.box(41.49, y, 4.21, 0.081, 0.056, 6.07, SILVER, "metal")
    for z in (4.30, 7.35, 10.11):
        m.box(41.539, 0, z - 0.04, 0.055, 14.69, 0.08, td.SILVER, "metal")

    for x, y, rise, run in ((34, 9.55, 10.9, 17), (29, -9.55, 4.2, -7)):
        for side in [-1, 1]:
            edge = y + 0.95 * side
            # Bright handrail over the angled cheek, with fine vertical supports.
            for frac in np.linspace(0, 1, abs(run) + 1):
                m.box(
                    x - run * frac,
                    edge,
                    0.85 + (rise - 0.68) * frac,
                    0.042,
                    0.046,
                    0.61,
                    WHITE,
                    "paint",
                )
            for a, b in [
                ((-0.05, 0), (0.05, 0)),
                ((0.05, 0), (0.05, 0.075)),
                ((0.05, 0.075), (-0.05, 0.075)),
                ((-0.05, 0.075), (-0.05, 0)),
            ]:
                pts = [
                    (x - run * t, edge + dy, 1.435 + (rise - 0.68) * t + dz)
                    for t, (dy, dz) in ((0, a), (0, b), (1, b), (1, a))
                ]
                m.poly(pts if run < 0 else pts[::-1], SILVER, "metal")

    for x, z in [
        (46.5, 4.24),
        (38.5, 10.94),
        (31.5, 14.14),
        (26.5, 17.34),
        (21.5, 20.54),
    ]:
        for y in (-7.2, -3.6, 0, 3.6, 7.2):
            for offset in np.linspace(-0.76, 0.76, 9):
                m.box(
                    x + offset, y, z + 0.72, 0.181, 1.18, 0.052, (88, 68, 55), "plain"
                )
            for side in [-1, 1]:
                m.box(
                    x,
                    y + side * 1.31,
                    z + 0.82,
                    0.9,
                    0.151,
                    0.08,
                    (112, 87, 66),
                    "plain",
                )
    m.angles.pop()
    for faces in m.parts.values():
        for points, _ in faces:
            points[:, 2] += hd.ORIGIN[2]
    return m


def build():
    scene = trimesh.load_scene(td.SOURCE / "model.glb", process=False)
    rows = {
        b["id"]: b
        for b in json.loads((td.SOURCE / "report.json").read_bytes())["buildings"]
    }
    return {
        "way/508688901": hotel(),
        "way/184359510": tower(scene, rows["way/184359510"], True),
        "way/509291786": tower(scene, rows["way/509291786"], False),
    }
