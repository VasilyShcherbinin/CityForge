"""Ocean Village additions in ENU metres. Sources and limits in marina-north.json.

Recover wall runs and openings from the released GLB face spans. All trim is
new geometry. Replacement fronts project beyond the existing 170 mm sill.
"""

import itertools
import json
import math
from pathlib import Path

import numpy as np
import trimesh
from frontages import rectangles
from union_castle import Geometry

SOURCE = Path("runs/v2/glb/CityForge")
EVIDENCE = Path("studies/ocean-village/marina-north.json")
WHITE = (214, 211, 199)
IRON = (47, 53, 56)
BLUE = (54, 90, 127)
GLASS = (78, 102, 115)
CREAM = (202, 191, 168)
RED = (157, 76, 54)
GOLD = (193, 157, 108)
ANDES = {184413646, 217855363, 217855046, 217854930, 217854874, 217854782}
ALCANTARA = {217853899, 217853978, 217853998, 217854039, 217853766}
CAPTAINS = {184307277, 184340946, 368684024, 368684124}
ATLANTIC = {188728698, 188728668, 188728672}
TRADE = {
    184997498,
    184997496,
    184997497,
    184997490,
    184997494,
    217857387,
    217857842,
    217857608,
    217857718,
}
QUAY = 184359499
ROYAL = 509285795


def align(m, a, u):
    m.angles = [0, (math.atan2(u[1], u[0]), *a[:2])]


def panel(m, x, z, w, h, d, c, role="paint"):
    l, r = x - w / 2, x + w / 2
    m.poly([(l, -d, z), (r, -d, z), (r, -d, z + h), (l, -d, z + h)], c, role)


def fanlight(m, x, z, w, rise, d, fill):
    arc = [
        (x + 0.5 * w * math.cos(t), -d, z + rise * math.sin(t))
        for t in np.linspace(0, math.pi, 10)
    ]
    m.poly(arc, fill, "glass" if fill == GLASS else "brick")
    for a, b in itertools.pairwise(arc):
        m.poly(
            [a, (a[0], -d, a[2] + 0.095), (b[0], -d, b[2] + 0.095), b], IRON, "paint"
        )


def portal(m, x, z, w, h, d=0.21, trim=IRON):
    panel(m, x, z, w, h, d, trim)
    for s in (-1, 1):
        panel(
            m,
            x + s * w * 0.243,
            z + 0.115,
            w * 0.45,
            h - 0.21,
            d + 0.014,
            GLASS,
            "glass",
        )
        panel(m, x + s * 0.092, z + 0.85, 0.026, 0.45, d + 0.028, WHITE)
    m.box(x, -0.4, z + h + 0.02, w + 0.18, 0.81, 0.125, trim, "paint")


def shutter(m, x, z, w, h, c, d=0.2):
    panel(m, x, z, w, h, d, IRON)
    panel(m, x, z + 0.065, w - 0.15, h - 0.105, d + 0.015, c)
    for t in np.arange(0.2, h - 0.065, 0.145):
        panel(m, x, z + t, w - 0.15, 0.014, d + 0.024, tuple(int(0.7 * v) for v in c))
    m.box(x, -d / 2 - 0.03, z + h, w + 0.08, d + 0.11, 0.09, IRON, "paint")


def balcony(m, x, z, w, glazed=False):
    rail = WHITE if glazed else IRON
    m.box(x, -0.525, z - 0.14, w, 1.09, 0.14, WHITE, "stone")
    if glazed:
        panel(m, x, z, w, 0.98, 1.035, (119, 149, 156), "glass")
    else:
        for t in np.linspace(-w / 2 + 0.08, w / 2 - 0.08, round(w / 0.13)):
            panel(m, x + t, z, 0.028, 1, 1.04, rail)
    m.box(x, -1.04, z + 0.98, w, 0.055, 0.055, rail, "paint")
    for s in (-1, 1):
        k = x + s * (w / 2 - 0.03)
        m.box(k, -0.52, z + 0.98, 0.052, 1.04, 0.055, rail, "paint")
        m.box(k, -1.04, z, 0.055, 0.055, 1, rail, "paint")
        if glazed:
            m.poly(
                [(k, 0, z), (k, -1.04, z), (k, -1.04, z + 0.98), (k, 0, z + 0.98)],
                (119, 149, 156),
                "glass",
            )
        else:
            for t in np.arange(0.08, 1, 0.135):
                m.poly(
                    [
                        (k, -t, z),
                        (k, -t - 0.027, z),
                        (k, -t - 0.027, z + 0.98),
                        (k, -t, z + 0.98),
                    ],
                    rail,
                    "paint",
                )


def porthole(m, x, z):
    for d, r, c, role in [
        (0.325, 0.56, CREAM, "stone"),
        (0.347, 0.463, WHITE, "paint"),
        (0.355, 0.411, GLASS, "glass"),
    ]:
        m.poly(
            [
                (x + r * math.cos(t), -d, z + r * math.sin(t))
                for t in np.linspace(0, math.tau, 20, endpoint=False)
            ],
            c,
            role,
        )


def quay(m, w, z, h):
    """Buff offices with slate attic, brick spandrels and dark arched surrounds."""
    count = max(1, round(w / 4))
    step = h / 4
    panel(m, w / 2, z, w, h, 0.19, GOLD, "buff")
    if w > 5:
        panel(m, w / 2, z + 3 * step, w, step, 0.205, (92, 95, 98), "tile")
        m.box(w / 2, -0.18, z + 3 * step - 0.1, w, 0.57, 0.19, IRON, "paint")
    for j in range(count):
        x = (j + 0.5) * w / count
        b = min(1.87, 0.68 * w / count)
        if b < 0.75:
            continue
        for i in range(4):
            t = z + i * step + 0.62
            panel(m, x, t, b, 2.45, 0.235, IRON)
            panel(m, x, t + 0.18, b - 0.23, 2.14, 0.25, GLASS, "glass")
            panel(m, x, t + 1.86, b, 0.075, 0.266, IRON)
            if i in (0, 2) and w > 5:
                fanlight(
                    m,
                    x,
                    t + 2.45,
                    b,
                    0.38 if i == 0 else 0.89,
                    0.235,
                    RED if i else GLASS,
                )
            if i == 1:
                panel(m, x, t + 2.45, b, step - 2.45, 0.235, IRON)
                panel(m, x, t + 2.47, b - 0.22, step - 2.51, 0.25, RED, "brick")
            if i == 3:
                m.box(x, -0.255, t + 2.45, b + 0.21, 0.42, 0.145, IRON, "paint")


def andes(m, w, z, h):
    """Ground garages and red stair piers on the west-facing courtyard."""
    step = h / round(h / 2.8)
    bays = max(2, round(w / 3.1))
    b = w / bays
    panel(m, w / 2, z, w, h, 0.192, (191, 161, 122), "buff")
    for j in range(bays):
        x = b * (j + 0.5)
        if j == bays // 2:
            m.box(x, -0.15, z, b * 0.85, 0.31, h + 0.28, RED, "brick")
            # Provide a rear face and two sloping caps where the stair
            # gable is visible from the flat roofs along the river.
            profile = [
                (x - b * 0.425, z + h + 0.28),
                (x, z + h + 0.92),
                (x + b * 0.425, z + h + 0.28),
            ]
            face = [(q, -0.305, t) for q, t in profile]
            rear = [(q, 0.005, t) for q, t in profile]
            m.poly(face[::-1], RED, "brick")
            m.poly(rear, RED, "brick")
            for i in (0, 1):
                m.poly([face[i], face[i + 1], rear[i + 1], rear[i]], IRON, "tile")
            for k in range(round(h / step)):
                porthole(m, x, z + step * (k + 0.55))
            continue
        if j == bays // 2 - 1:
            portal(m, x, z, b * 0.76, step * 0.8, 0.22)
        else:
            shutter(m, x, z, b * 0.88, step * 0.76, WHITE, 0.211)
        for k in range(1, round(h / step)):
            t = z + step * k
            if abs(j - bays // 2) == 1:
                panel(m, x, t, b, step, 0.205, RED, "brick")
            panel(m, x, t + 0.53, 1.44, 1.73, 0.22, WHITE)
            panel(m, x, t + 0.6, 1.3, 1.59, 0.23, GLASS, "glass")
            panel(m, x, t + 0.59, 0.052, 1.63, 0.25, WHITE)
            panel(m, x, t + 1.4, 1.36, 0.05, 0.255, WHITE)
            m.box(x, -0.15, t + 0.45, 1.58, 0.32, 0.09, IRON, "stone")


def royal(m, w, z, h, u):
    panel(
        m, w / 2, z, w, h, 0.193, (162, 161, 156) if w < 4 else (218, 210, 193), "plain"
    )
    if w < 1.6:
        return
    count = max(1, round(w / 3))
    b = w / count
    levels = round(h / 3.06)
    step = h / levels
    for j in range(count):
        x = b * (j + 0.5)
        for k in range(levels):
            t = z + k * step
            v = b * (0.83 if k == 0 else 0.55)
            panel(m, x, t + 0.24, v, 2.17, 0.207, IRON)
            panel(m, x, t + 0.3, v - 0.14, 2.03, 0.22, GLASS, "glass")
            panel(m, x, t + 0.3, 0.058, 2.09, 0.235, IRON)
            if k == 0:
                fanlight(m, x, t + 2.41, v, 0.26, 0.207, GLASS)
    for k in range(1, levels):
        t = z + k * step
        panel(m, w / 2, t, w, 0.022, 0.2, (102, 100, 93))
        if w > 4 and (u[1] < -0.25 or u[0] > 0.5):
            balcony(m, w / 2, t + 0.19, w - 0.18, True)
            for j in range(count):
                m.box((j + 0.5) * b, -0.59, t - 0.045, 0.08, 0.93, 0.105, IRON, "paint")


def trade(m, ident, w, z, h, main):
    if ident in TRADE:
        panel(m, w / 2, z, w, h, 0.012, RED, "brick")
    if w > 2:
        m.box(0.18, -0.064, z, 0.088, 0.118, h, WHITE, "paint")
        m.box(w / 2, -0.06, z + h - 0.18, w, 0.21, 0.16, IRON, "paint")
    if not main or w < 2.7:
        return
    rise = min(3.9, 0.78 * h)
    gate = min(4.8, 0.76 * w)
    panel(m, w / 2, z + rise, w, h - rise, 0.11, IRON)
    for x in np.arange(0.08, w - 0.08, 0.215):
        panel(m, x, z + rise, 0.059, h - rise, 0.13, (85, 91, 99))
    shutter(
        m,
        w / 2,
        z,
        gate,
        rise,
        (194, 159, 57) if ident == 217857608 else (157, 163, 164),
    )
    if (w - gate) / 2 > 1.17:
        portal(m, (w - gate) / 4, z, 1, 2.16, 0.1, BLUE)
    for side in (-1, 1):
        x = w / 2 + side * (gate / 2 + 0.11)
        m.box(x, -0.44, z, 0.103, 0.105, 0.93, (205, 164, 49), "paint")
        m.box(x, -0.44, z + 0.62, 0.11, 0.112, 0.14, IRON, "paint")


def workshop(m, w, z, h, wide):
    """24–32 Canute Road. Broad factory and narrow three-storey neighbour."""
    panel(m, w / 2, z, w, h, 0.21, RED if wide else (154, 126, 99), "brick")
    m.box(w / 2, -0.18, z + h - 0.1, w, 0.39, 0.11, WHITE, "stone")
    m.box(w * 0.029, -0.14, z, 0.1, 0.35, h, IRON, "paint")

    def light(x, t, width, rise, n):
        panel(m, x, t, width, rise, 0.225, WHITE)
        panel(
            m, x, t + 0.084, width - 0.17, rise - 0.162, 0.243, (100, 117, 121), "glass"
        )
        for j in range(1, n):
            panel(m, x - width / 2 + j * width / n, t, 0.041, rise, 0.263, WHITE)
        if rise > 1.4:
            panel(m, x, t + rise * 0.675, width, 0.054, 0.265, WHITE)

    if wide:
        panel(m, w / 2, z, w, 0.56, 0.225, WHITE, "stone")
        for x in np.linspace(0.13 * w, 0.61 * w, 10):
            light(x, z + 2.26, 1.19, 1.32, 1)
        light(0.37 * w, z + 4.94, w * 0.52, 2.12, 30)
        light(0.705 * w, z + 1.95, 1.87, 5.07, 3)
        for j in range(1, 6):
            panel(m, 0.705 * w, z + 2 + j * 0.82, 1.81, 0.04, 0.27, WHITE)
        portal(m, 0.705 * w, z, 1.89, 2.05, 0.253, WHITE)
        shutter(m, 0.897 * w, z, 5.01, 3.47, (147, 151, 158), 0.226)
        for x in np.linspace(0.117 * w, 0.37 * w, 5):
            m.box(x, -0.143, z + 7.09, 0.076, 0.345, 1.78, IRON, "paint")
    else:
        for k in (1, 2):
            for x in np.linspace(1.49, w - 1.49, 5):
                light(x, z + 3.04 * k + 0.46, 1.22, 1.83, 2)
        portal(m, 1.18, z, 1.24, 2.47, 0.241, WHITE)


def solar(m, scene, b):
    """Follow actual pitched roof faces. Keep PV clear of the hips and annex."""
    start, end = b["faces"]["Roofs"]
    surf = scene.geometry["Roofs"]
    triangles = surf.vertices[surf.faces[start:end]][:, :, [0, 2, 1]] * [1, -1, 1]
    south = np.array([-0.343061, -0.939313])
    east = np.array([0.939313, -0.343061])
    m.angles = [0]
    ridges = {}
    for tri in triangles:
        normal = np.cross(tri[1] - tri[0], tri[2] - tri[0])
        if abs(normal[2]) < 0.01 or abs(normal[:2] @ south / normal[2]) < 0.39:
            continue
        hi = tri[np.argmax(tri[:, 2])]
        if abs(hi[2] - b["ground"] - 12.1) > 0.1:
            continue
        sign = 1 if normal[:2] @ south / normal[2] > 0 else -1
        ridges.setdefault((round(hi[:2] @ south, 1), sign), []).extend(tri)
    for (_, sign), pts in ridges.items():
        xyz = np.array(pts)
        us, vs = xyz[:, :2] @ east, xyz[:, :2] @ south * sign
        lo, hi = us.min() + 1.5, us.max() - 1.5
        if hi - lo < 8:
            continue

        def strip(x, r, t, d, c, role, sign=sign, vs=vs):
            def xyz_at(q, j):
                xy = q * east + sign * (vs.min() + j) * south
                return (*xy, b["ground"] + 12.176 - 2.1 * j / np.ptp(vs))

            corners = [xyz_at(x, t), xyz_at(r, t), xyz_at(r, d), xyz_at(x, d)]
            m.poly(corners[::-1] if sign > 0 else corners, c, role)

        strip(lo, hi, 0.25, 1.39, (152, 166, 174), "glass")
        if sign > 0:
            for x in np.arange(lo, hi - 1, 1.11):
                strip(x, x + 1.071, 1.62, 3.75, (39, 48, 69), "glass")


def goods_end(m, w, z, h):
    panel(m, w / 2, z, w, h, 0.082, RED, "brick")
    for x in (0.35, 0.255 * w, 0.61 * w, w - 0.35):
        m.box(x, -0.13, z, 0.594, 0.36, h + 0.22, RED, "brick")
        for t in (0.44, 2.34, 6.42, h - 0.12):
            m.box(x, -0.158, z + t, 0.71, 0.431, 0.204, CREAM, "stone")
    for j, (x, bay) in enumerate(
        [(0.137 * w, 0.18 * w), (0.43 * w, 0.285 * w), (0.8 * w, 0.319 * w)]
    ):
        c = (113, 57, 41)
        panel(m, x, z + 5, bay, 1.52, 0.104, c, "brick")
        m.poly(
            [
                (x - bay / 2, -0.104, z + 6.52),
                (x + bay / 2, -0.104, z + 6.52),
                (x, -0.104, z + 8.16),
            ],
            c,
            "brick",
        )
        if j == 1:
            fanlight(m, x, z + 5, bay * 0.82, 1.49, 0.143, GLASS)
            panel(m, x, z + 4.85, bay * 0.89, 0.21, 0.157, CREAM)
        else:
            panel(m, x, z, bay, 4.93, 0.134, (65, 61, 56) if not j else CREAM)
            m.box(x, -0.124, z + 4.88, bay + 0.133, 0.34, 0.325, (56, 85, 64), "paint")
            if j == 2:
                for t in np.arange(-bay * 0.49, bay * 0.5, 0.212):
                    panel(m, x + t, z, 0.017, 4.87, 0.155, (141, 120, 89))


def podium(m, w, z, h):
    """Admirals Quay. Dark inset parking openings below the raised terrace."""
    panel(m, w / 2, z, w, h, 0.20, (74, 75, 77), "brick")
    m.box(w / 2, -0.166, z + h - 0.28, w, 0.439, 0.295, (117, 117, 114), "stone")
    count = max(1, round(w / 4))
    bay = w / count
    for i in range(count):
        x = (i + 0.5) * bay
        panel(m, x, z + 0.58, bay - 0.42, h - 1.42, 0.22, (30, 34, 37))
        for t in (0.74, h - 0.97):
            panel(m, x, z + t, bay - 0.39, 0.081, 0.25, IRON)
        for t in np.arange(-bay / 2 + 0.32, bay / 2 - 0.2, 0.15):
            panel(m, x + t, z + 0.6, 0.038, h - 1.46, 0.266, (83, 85, 88))
        m.box(
            x - 0.5 * bay + 0.068, -0.12, z, 0.28, 0.36, h - 0.27, (88, 88, 90), "brick"
        )


def garages(m, ident, w, z, h, front):
    # Several mapped garages share one way. Avoid a warehouse-scale gate
    # or windows facing the back of the adjoining terrace.
    c = RED if ident in {184340963, 184997476} else (169, 126, 82)
    panel(m, w / 2, z, w, h, 0.084, c, "brick")
    m.box(w / 2, -0.088, z + h - 0.145, w, 0.243, 0.132, IRON, "paint")
    if not front:
        return
    count = max(1, round(w / 2.76)) if ident != 184340963 else 1
    bay = w / count
    for i in range(count):
        x = (i + 0.5) * bay
        width = min(2.59, bay - 0.24)
        shutter(m, x, z, width, 2.26, WHITE if ident != 184997476 else (136, 152, 156))
        panel(m, x, z + 0.86, 0.183, 0.052, 0.251, IRON)
        m.box(x, -0.126, z + 2.375, width + 0.13, 0.27, 0.133, CREAM, "stone")


def detail(scene, b):
    m = Geometry()
    ident = int(b["id"].split("/")[1])
    z = b["ground"]

    def runs(group):
        if group not in b["faces"]:
            return []
        start, end = b["faces"][group]
        mesh = scene.geometry[group]
        return list(rectangles(mesh.vertices[mesh.faces[start:end]]))

    walls = runs(
        next(
            name
            for name in [
                "Masonry",
                "Walls",
                "Campus_cladding",
                "Albert_wings",
                "Parking",
            ]
            if name in b["faces"]
        )
    )

    def score(seg):
        a, u, w, h = seg
        return np.linalg.norm((a + u * w / 2)[:2] - b["eye"]) + (
            100 if w < 2.5 or h < 3 else 0
        )

    main = min(walls, key=score)
    if ident == 31861773:
        solar(m, scene, b)
    service = b["model"] in ("Service study", "Quay shed")
    for wall in walls:
        a, u, w, h = wall
        align(m, a, u)
        # Savannah House's raised corner has its own upper wall datum.
        # Do not repeat the upper downpipes at street level.
        if ident == 53669937 and a[2] > z + 1:
            m.box(w / 2, -0.068, a[2] + h - 0.135, w, 0.2, 0.127, IRON, "paint")
            continue
        if w < 0.38:
            continue
        if ident == 509291788:
            podium(m, w, z, h)
            continue
        if b["use"] in {"garage", "garages"}:
            if ident in {188728652, 188728654}:
                front = u[1] > 0.86
            elif ident == 184997476:
                front = u[1] < -0.9
            else:
                front = wall is main
            garages(m, ident, w, z, h, front)
            continue
        if ident in (185004151, 185004167) and u[0] > 0.7 and w > 10:
            workshop(m, w, z, h, ident == 185004151)
            continue
        if ident in (184354996, 184354984):
            step = h / round(h / 3.14)
            panel(m, w / 2, z + h - step, w, step, 0.014, (190, 157, 119), "buff")
            if w > 8:
                panel(
                    m,
                    w / 2,
                    z + step,
                    w * 0.6,
                    h - 2.06 * step,
                    0.016,
                    (190, 157, 119),
                    "buff",
                )
            m.box(w / 2, -0.125, z + h - 0.16, w, 0.29, 0.149, (56, 53, 51), "paint")
        if ident == QUAY:
            quay(m, w, z, h)
            if 16 < w < 18 and u[0] > 0.9:
                portal(m, w - 1.61, z, 2.68, 3.25, 0.39)
                panel(m, w - 1.61, z + 3.4, 2.6, 9, 0.28, GLASS, "glass")
                for j in range(1, 7):
                    panel(m, w - 1.61, z + 3.4 + j * 1.45, 2.6, 0.06, 0.3, IRON)
                panel(m, w - 1.61, z + 3.4, 0.08, 9, 0.305, IRON)
            continue
        if ident == ROYAL:
            royal(m, w, z, h, u)
            continue
        if ident in ANDES and u[1] < -0.72 and w > 5.4:
            andes(m, w, z, h)
            continue
        if service:
            trade(m, ident, w, z, h, wall is main)
            continue
        if ident == 31861773:
            if 22 < w < 24 and u[0] > 0.85:
                goods_end(m, w, z, h)
                continue
            if h < 3:
                panel(m, w / 2, a[2], 0.069, h, 0.017, WHITE)
                panel(m, w / 2, a[2] + 1.07, w, 0.053, 0.018, WHITE)
            elif w > 4:
                for x in np.arange(0.26, w - 0.1, 4.55):
                    m.box(x, -0.059, z, 0.23, 0.17, h, RED, "brick")
                m.box(
                    w / 2, -0.065, z + min(6.2, h - 0.21), w, 0.18, 0.12, CREAM, "stone"
                )
                if w > 15:
                    shutter(m, w / 2, z, 4.05, 4.68, IRON)
            continue
        if ident == 185004144:
            # Leave the specifically modelled shop and sash windows intact.
            if w > 5 and u[1] > -0.5:
                m.box(w / 2, -0.071, z + h - 0.175, w, 0.18, 0.15, CREAM, "stone")
                m.box(0.17, -0.074, z, 0.094, 0.135, h - 0.12, IRON, "paint")
                if w > 9:
                    for x in np.arange(1.4, w - 0.7, 2.7):
                        panel(m, x, z + h - 1.94, 1.31, 1.37, 0.044, WHITE)
                        panel(m, x, z + h - 1.88, 1.17, 1.23, 0.06, GLASS, "glass")
                        panel(m, x, z + h - 1.28, 1.18, 0.041, 0.071, WHITE)
            continue
        if w < 2.3:
            continue
        if ident in {217780214, 184997478, 184997485, 184997481}:
            panel(
                m,
                w / 2,
                z,
                w,
                h,
                0.018,
                WHITE,
                "plain",
            )
        if ident in CAPTAINS or ident in ALCANTARA or ident == 184939112:
            for t in (0.25, h - 0.44):
                m.box(w / 2, -0.045, z + t, w, 0.117, 0.108, CREAM, "stone")
        if w > 5.1:
            m.box(0.17, -0.074, z, 0.09, 0.13, h - 0.11, IRON, "paint")
            m.box(w / 2, -0.068, z + h - 0.135, w, 0.2, 0.127, IRON, "paint")
        if ident in ATLANTIC and u[0] < -0.7 and w > 3.5:
            shutter(m, w * 0.343, z, min(w * 0.64, 2.72), 2.29, WHITE)
            portal(m, w * 0.805, z, 1, 2.18, 0.2, BLUE)
        if ident == 217780214 and w > 5:
            count = round(w / 2.25)
            for i in range(count):
                x = (i + 0.5) * w / count
                panel(m, x, z, w / count - 0.1, 2.35, 0.22, IRON)
                panel(m, x, z + 0.16, w / count - 0.21, 2.1, 0.245, GLASS, "glass")
            m.box(w / 2, -0.162, z + 2.35, w, 0.38, 0.55, WHITE, "paint")
            panel(m, w / 2, z + 2.36, w, 0.094, 0.373, BLUE)
            panel(m, w / 2, z + 2.72, w, 0.079, 0.374, RED)
        if ident in ALCANTARA and wall is main and w > 8:
            shutter(m, w * 0.19, z, 2.53, 2.42, WHITE)

    if ident not in (ROYAL, QUAY, 509291788) and b["use"] not in {"garage", "garages"}:
        for i, (a, u, w, h) in enumerate(runs("Glass")):
            align(m, a, u)
            x = w / 2
            t = a[2]
            if service or b["model"] == "Gabled":
                for side in (0, w):
                    panel(m, side, t, 0.078, h, 0.029, WHITE)
                panel(m, x, t + h, w + 0.08, 0.063, 0.03, WHITE)
                panel(m, x, t, 0.054, h, 0.035, WHITE)
                panel(m, x, t + 0.7 * h, w, 0.05, 0.039, WHITE)
                m.box(x, -0.043, t - 0.069, w + 0.16, 0.18, 0.088, CREAM, "stone")
                if t - z > 2.55 and (
                    (ident in ATLANTIC and u[0] > 0.96)
                    or (ident == 188728667 and u[0] < -0.87 and i % 2 == 0)
                ):
                    balcony(m, x, t - 0.34, w + 0.41)
                continue
            if t - z < 0.39:
                portal(
                    m,
                    x,
                    z,
                    w + 0.12,
                    h + 0.47,
                    0.133,
                    BLUE if ident in ALCANTARA else IRON,
                )
                continue
            if ident in ANDES and u[1] > 0.82 and t - z > 2.4 and i % 3 == 0:
                balcony(m, x, t - 0.24, w + 0.34)
            if ident in CAPTAINS:
                fanlight(m, x, t + h + 0.07, w + 0.17, 0.155, 0.05, (140, 63, 41))
            if ident in ALCANTARA or ident == 184939112:
                m.box(x, -0.04, t + h + 0.073, w + 0.23, 0.17, 0.119, CREAM, "stone")
            if ident in (184354996, 184354984):
                panel(
                    m, x, t + h + 0.07, w + 0.14, 0.23, 0.013, (113, 105, 90), "plain"
                )
            # Reuse the v2 central cross bar. Casement margins and fabric
            # are behind it, with individual opening variation.
            if (i * 31 + ident) % 7 < 2:
                panel(
                    m,
                    x,
                    t + h * 0.78,
                    w - 0.015,
                    h * 0.22,
                    0.006,
                    (170, 164, 150),
                    "plain",
                )
            for s in (-1, 1):
                panel(m, x + s * (w / 2 - 0.052), t, 0.034, h, 0.023, WHITE)
            panel(m, x, t + h - 0.062, w, 0.044, 0.024, WHITE)
            panel(m, x, t + 0.052, w, 0.039, 0.024, WHITE)
    if not m.parts:
        raise ValueError(b["id"])
    m.angles = [0]
    return m


def build():
    ids = json.loads(EVIDENCE.read_bytes())
    rows = json.loads((SOURCE / "report.json").read_bytes())["buildings"]
    scene = trimesh.load_scene(SOURCE / "model.glb", process=False)
    result = {b["id"]: detail(scene, b) for b in rows if b["id"] in ids}
    if result.keys() != ids.keys():
        raise ValueError("Missing Ocean Village face spans")
    return result
