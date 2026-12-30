"""Surveyed ENU sites. Dimensions above datum, not above pavement.
The interval removal list in REPLACE is separate from the additive trims.
"""

import itertools
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
import trimesh
from empress import FRAME, SLATE, SOFFIT, ZINC, Block
from frontages import rectangles

V2 = Path("runs/v2/glb/CityForge")
BRICK = (141, 71, 53)
BUFF = (167, 130, 88)
PLASTER = (212, 187, 142)
WHITE = (226, 221, 205)
DARK = (36, 38, 41)
STONE = (183, 173, 151)
BRASS = (203, 164, 91)
BRIDGE = (185004165, 185004158, 185004163, 185004150, 185004160)
SHOP = (368699160, 368697853, 184354990, 509295082)
REPLACE = {
    f"way/{k}"
    for k in (
        *BRIDGE,
        *SHOP,
        97466152,
        184997476,
        184340963,
        184359514,
        185004152,
        184359508,
        185004147,
        184354980,
    )
}
TRIM = (185004148, 184359504, 184354998)


def shell(m, site, z, top, shade, role="brick"):
    m.angles = [0]
    m.mass(list(site.exterior.coords)[:-1], z, top, shade, role)


def edge(m, site, direction):
    p = np.array(sh.orient_polygons(site).exterior.coords)
    v = np.diff(p, axis=0)
    i = np.argmax(v @ direction)
    return m.side(p[i], p[i + 1])


def arch(m, x, z, r, c, face):
    for i in range(17):
        a, b = np.pi * np.array([i, i + 1]) / 17

        def curve(t, radius, x=x, z=z):
            return x + radius * math.cos(t), -face, z + radius * math.sin(t)

        m.poly([curve(a, r), curve(a, r + 0.105), curve(b, r + 0.105), curve(b, r)], c)
        m.poly([(x, -face + 0.03, z), curve(a, r), curve(b, r)], DARK, "glass")


def door(m, x, z, w=1, c=DARK):
    p = m.panel
    p(x, z, w, 2.18, 0.13, 0.12, c, "paint")
    for dx in [-0.25, 0.25]:
        for dz in [0.15, 1.15]:
            p(x + dx * w, z + dz, 0.39 * w, 0.81, 0.05, 0.144, FRAME, "paint")
            p(x + dx * w, z + dz + 0.04, 0.32 * w, 0.73, 0.065, 0.159, c, "paint")
    p(x, z + 0.97, 0.33, 0.069, 0.06, 0.19, BRASS, "paint")
    p(x + w * 0.39, z + 1.08, 0.06, 0.095, 0.09, 0.21, BRASS, "paint")


def shop(m, site, i):
    # EA transitions in the 1 m profile fall at northings 189 and 191.
    rear = (189, 191, 190, 190)[i]
    top = (13.87, 13.58, 14.05, 13.98)[i]
    front = sh.intersection(site, sh.box(-400, 160, 0, rear))
    color = (WHITE, BUFF, SOFFIT, WHITE)[i]
    if i < 2:
        shell(m, site, 2.71, 6.46, BRICK)
        shell(m, front, 6.46, top, color, "buff" if i else "plain")
    else:
        shell(m, site, 2.17, top, color, "plain")
    w = edge(m, site, [1, -0.02])
    p = m.panel
    wood = [(23, 57, 60), (103, 36, 32), (42, 58, 79), (35, 36, 40)][i]
    p(w / 2, 3, w, 3.61, 0.16, 0.14, wood, "paint")
    x = 0.87 if i % 2 == 0 else w - 0.87
    m.window(x, 3.17, 1.13, 2.55, 0.14, 1, True, (47, 62, 70), wood)
    p(x + 0.35, 3.91, 0.04, 0.51, 0.09, 0.35, BRASS)
    m.window(
        w / 2 + (0.65 if i % 2 == 0 else -0.65),
        3.61,
        w - 2.02,
        2.11,
        0.14,
        3,
        True,
        (65, 84, 88),
        wood,
    )
    for a in [0.17, w - 0.17]:
        p(a, 3, 0.29, 3.04, 0.32, 0.3, wood)
        for z in [3.22, 5.68, 5.76]:
            p(a, z, 0.35, 0.05, 0.36, 0.35, BRASS)
    for z in [5.85, 6.42]:
        p(w / 2, z, w, 0.041, 0.18, 0.28, BRASS)
    for z in [6.57, top - 0.42, top - 0.18]:
        p(w / 2, z, w, 0.13, 0.29, 0.27, WHITE)
    for x in np.arange(0.12, w - 0.08, 0.215):
        p(x, top - 0.315, 0.1, 0.16, 0.145, 0.15, STONE)
    if i == 0:
        p(w / 2, top - 0.07, w, 0.47, 0.28, 0.14, color)
        p(w / 2, top + 0.4, w, 0.09, 0.42, 0.21, STONE)
    for x in [w * 0.26, w * 0.74]:
        for j in [0, 1]:
            z = 7.22 + j * 3.12
            h = 2.09 - 0.29 * j
            m.window(x, z, 1.27, h, trim=WHITE)
            p(x, z + h, 1.51, 0.19, 0.21, 0.17, STONE)
            p(x, z + h - 0.06, 0.23, 0.31, 0.24, 0.21, WHITE)
            p(x, z + h / 2, 1.24, 0.047, 0.04, 0.126, WHITE)
    p(w - 0.09, 6.7, 0.076, top - 7.17, 0.14, 0.23, FRAME)
    edge(m, front, [-1, 0])
    for z in [7.38, 10.52]:
        for x in [1.26, 3.52]:
            m.window(x, z, 1.12, 1.51, trim=WHITE)


def build_bank(m, site):
    shell(m, site, 3.2, 8.17, STONE, "ashlar")
    w = edge(m, site, [-1, 0])
    p = m.panel
    for x in [0.5, w - 0.5]:
        for j in range(9):
            p(x, 3.31 + j * 0.49, 0.96, 0.46, 0.21, 0.20, SOFFIT, "ashlar")
    for x in [w * 0.227, w * 0.773]:
        m.window(x, 4.27, 1.53, 2.67, 0.07, 1, True, (55, 67, 72), DARK)
        for i in range(16):
            p(x, 4.4 + i * 0.102, 1.29, 0.029, 0.035, 0.176, ZINC)
    door(m, w / 2, 3.42, 1.46)
    p(w / 2, 5.6, 1.46, 1.36, 0.18, 0.156, DARK)
    for i in range(3):
        p(w / 2, 3.13 + i * 0.095, 1.91, 0.105, 0.91 - i * 0.22, 0.89 - i * 0.22, STONE)
    for x in [1.04, 3.18, w - 3.18, w - 1.04]:
        m.lathe(
            x,
            -0.19,
            [
                (0.31, 3.33),
                (0.31, 3.78),
                (0.23, 3.86),
                (0.255, 3.93),
                (0.205, 4.01),
                (0.18, 7.04),
                (0.29, 7.15),
                (0.31, 7.26),
            ],
            SOFFIT,
            16,
        )
        p(x, 7.23, 0.71, 0.14, 0.64, 0.56, STONE)
    for z, h, d in [
        (7.35, 0.38, 0.49),
        (7.73, 0.11, 0.59),
        (7.84, 0.11, 0.71),
        (7.95, 0.15, 0.77),
        (8.10, 0.12, 0.48),
    ]:
        p(w / 2, z, w + 0.21, h, d + 0.09, d, SOFFIT if h < 0.17 else STONE)
    for x, q in [(0.52, 0.94), (w / 2, 2.94), (w - 0.52, 0.94)]:
        p(x, 8.19, q, 0.74, 0.43, 0.34, STONE)
        p(x, 8.93, q + 0.15, 0.1, 0.6, 0.43, SOFFIT)
    for x in [w * 0.221, w * 0.779]:
        p(x, 8.76, 2.14, 0.11, 0.33, 0.31, SOFFIT)
        for u in np.linspace(x - 0.94, x + 0.94, 10):
            m.lathe(
                u,
                -0.135,
                [
                    (0.078, 8.19),
                    (0.045, 8.3),
                    (0.081, 8.43),
                    (0.048, 8.69),
                    (0.075, 8.78),
                ],
                STONE,
                8,
            )


def bridge(m, site, i):
    end = i == 4
    shell(m, site, 1.5, 13.46, BUFF if end else PLASTER, "buff" if end else "plain")
    w = edge(m, site, [-1, 0])
    p = m.panel
    for z in [13.01, 13.24]:
        p(w / 2, z, w, 0.12, 0.25, 0.225, WHITE)
    p(w / 2, 2, w, 1.21, 0.103, 0.075, BRICK, "brick")
    xs = [1.6, w - 1.35] if i == 0 else [w * 0.275, w * 0.725]
    x = w - 1.02 if i in [0, 1, 3] else 1
    if i or end:
        door(m, x, 3.75)
        arch(m, x, 5.93, 0.51, DARK, 0.14)
        for j in range(4):
            p(
                x,
                3.06 + j * 0.172,
                1.31,
                0.18,
                1.04 - j * 0.215,
                1.03 - j * 0.215,
                BRICK,
                "brick",
            )
    for a in xs:
        for j, z in enumerate([4.06, 7.41, 10.64]):
            if not j and i and abs(a - x) < 1:
                continue
            bay = (end or not i) and j == 1 and a == xs[0]
            f = 0.47 if bay else 0.0
            if bay:
                p(a, z - 0.65, 1.92, 2.69, 0.54, 0.5, WHITE)
                p(a, z + 2, 2.11, 0.14, 0.63, 0.61, STONE)
            width = 1.44 if not j else 1.23
            m.window(a, z, width, 1.52, face=f, trim=WHITE, transom=j == 0)
            if not j:
                m.window(a, 2.37, width, 0.74, trim=WHITE)
                p(a, 3.95, width + 0.22, 0.09, 0.22, 0.2, WHITE)
            elif not end and not bay:
                for dx in [-0.811, 0.811]:
                    p(a + dx, z, 0.345, 1.54, 0.08, 0.067, SOFFIT)
                    for k in range(10):
                        p(
                            a + dx,
                            z + 0.079 + 0.147 * k,
                            0.252,
                            0.018,
                            0.042,
                            0.095,
                            STONE,
                        )
    p(0.07, 3.28, 0.077, 9.9, 0.102, 0.173, FRAME)
    if not i:
        p(3, 6.36, 6.14, 0.26, 1.18, 1.17, (114, 79, 62), "clay")
        for a in [0.31, 4.33, 5.82]:
            p(a, 3.07, 0.32, 3.29, 1.16, 1.12, BRICK, "brick")
    elif not end:
        a = w * 0.5 + (1 if x < 2 else -1) * 0.79
        for j in range(16):
            p(a + (j - 7.5) * 0.169, 3.11, 0.024, 0.92, 0.03, 0.64, DARK, "paint")
        p(a, 4.01, 2.59, 0.042, 0.06, 0.65, DARK)
    edge(m, site, [1, 0])
    for z in [3.7, 6.86, 10.06]:
        m.window(1.33, z, 1.19, 1.66, trim=WHITE)


def modern(m, site, small):
    # 23 Canute Road has paired dark windows and a recessed light attic.
    # Nos 6-9 step up to a fifth level on the rear half.
    n = 4 if small else 8
    z = 10.76 if small else 16.01
    shell(m, site, 2.46, z, (144, 89, 67) if small else BRICK)
    upper = (
        site.buffer(-0.63, join_style="mitre")
        if small
        else sh.intersection(site, sh.box(-300, 188.4, 0, 210))
    )
    shell(m, upper, z, z + 3.32 if small else 18.97, SOFFIT, "plain")
    for side in [1, -1]:
        direction = [side, 0.695 * side if small else 0]
        w = edge(m, site, direction)
        p = m.panel
        p(w / 2, z - 0.14, w, 0.145, 0.24, 0.2, SLATE, "paint")
        for i in range(n):
            x = (i + 0.49) * w / n
            for j in range(2 if small else 4):
                a = 3.9 + (3.26 if small else 3.05) * j
                if not j and i == n - 1:
                    door(m, x, 3.15, 1.29)
                elif small:
                    for dx in [-0.64, 0.64]:
                        m.window(x + dx, a, 0.95, 1.84, panes=1, transom=True)
                else:
                    m.window(x, a, 1.77, 1.91, trim=WHITE, transom=True)
                    if j and i % 3 == 1:
                        p(x, a - 0.1, 2.09, 0.11, 0.44, 0.39, SLATE)
                        for dx in np.linspace(-0.99, 0.99, 13):
                            p(x + dx, a, 0.032, 0.87, 0.03, 0.38, DARK)
                        p(x, a + 0.85, 2.07, 0.042, 0.055, 0.39, DARK)
        if side == 1 and small:
            for a in [0.24, w - 0.25]:
                p(a, 3.1, 0.093, 7.58, 0.13, 0.14, DARK)
        w = edge(m, upper, direction)
        for i in range(n):
            m.window((i + 0.5) * w / n, z + 0.44, 1.62, 1.76, trim=FRAME)


def bank_house(m, site):
    shell(m, site, 3.31, 11.35, BRICK)
    w = edge(m, site, [-1, -0.32])
    p = m.panel
    for z, h in [(3.42, 0.47), (7.09, 0.21), (10.77, 0.37), (11.13, 0.14)]:
        p(w / 2, z, w + 0.1, h, 0.24, 0.216, STONE)
    x = w / 3
    for j in range(6):
        a = w * (j + 0.52) / 6
        for z in [4.27, 7.75]:
            if abs(a - x) < 1.44 and z < 6:
                continue
            m.window(a, z, 1.18, 2.14, trim=WHITE)
            p(a, z + 1, 1.15, 0.05, 0.076, 0.14, WHITE)
            p(a, z + 2.12, 1.44, 0.16, 0.18, 0.17, STONE)
    for a in [0.21, w / 6, w / 2, w - 0.21]:
        for j in range(15):
            p(a, 3.4 + 0.49 * j, 0.42 if j % 2 else 0.56, 0.469, 0.25, 0.233, STONE)
    door(m, x, 3.46, 1.46)
    for a in [x - 1, x + 1]:
        p(a, 3.37, 0.44, 3.2, 0.54, 0.5, SOFFIT)
    p(x, 6.49, 2.84, 0.23, 0.64, 0.6, STONE)
    m.poly([(x - 1.48, -0.54, 6.72), (x + 1.48, -0.54, 6.72), (x, -0.54, 7.49)], SOFFIT)
    for j in range(24):
        a = (j - 11.5) * 0.18
        p(
            x + a,
            11.19,
            0.191,
            0.23 + 0.85 * math.sqrt(1 - (a / 2.18) ** 2),
            0.41,
            0.31,
            STONE,
        )
    for a in [1.21, w - 1.28]:
        m.box(a, 2.41, 11.28, 1.6, 0.92, 1.88, BRICK, "brick")
        m.box(a, 2.41, 13.15, 1.79, 1.1, 0.15, STONE, "stone")


def workshop(m, site):
    shell(m, site, 3.27, 6.53, BRICK)
    north = sh.intersection(site, sh.box(-110, 295, -30, 340))
    shell(m, north, 6.53, 10.45, (135, 87, 66))
    w = edge(m, site, [-0.79, -0.62])
    p = m.panel
    p(w / 2, 3.28, w - 0.55, 2.93, 0.16, 0.14, (65, 83, 98), "paint")
    for z in np.arange(3.42, 6.15, 0.145):
        p(w / 2, z, w - 0.62, 0.03, 0.057, 0.163, ZINC)
    p(w / 2, 6.39, w - 0.31, 0.67, 0.17, 0.141, (40, 71, 107))
    for x in [1.02, 2.63, w - 1.02]:
        m.window(x, 7.6, 1.34, 1.65, trim=WHITE, transom=True)
    p(w / 2, 10.28, w, 0.19, 0.31, 0.17, SLATE)


def details(scene, row, m):
    start, end = row["faces"]["Glass"]
    mesh = scene.geometry["Glass"]
    key = int(row["id"][4:])
    for a, t, w, h in rectangles(mesh.vertices[mesh.faces[start:end]]):
        m.side(a[:2], (a + t)[:2])
        p = m.panel
        z = a[2]
        if w < 0.78 or h < 0.8:
            continue
        p(w / 2, z - 0.073, w + 0.27, 0.086, 0.25, 0.19, STONE)
        p(w / 2, z + h, w + 0.18, 0.119, 0.19, 0.15, WHITE)
        if key == 185004148:
            for dx in [0.23, 0.77]:
                p(w * dx, z, 0.034, h, 0.06, 0.084, WHITE)
        elif key == 184359504 and z > 5 and t[0] < -0.4:
            p(w / 2, z - 0.09, w + 0.25, 0.101, 0.41, 0.38, FRAME)
            p(w / 2, z + 0.83, w + 0.22, 0.052, 0.05, 0.38, FRAME)
            for x in np.linspace(-0.09, w + 0.09, 12):
                p(x, z, 0.027, 0.84, 0.031, 0.37, FRAME)
        else:
            for x in [0, w]:
                p(x, z, 0.097, h, 0.18, 0.149, WHITE)
        if m.rng.random() < 0.48:
            p(
                w / 2,
                z + h * 0.77,
                w - 0.124,
                h * 0.193,
                0.025,
                0.028,
                (135, 141, 140),
                "glass",
            )
    site = sh.Polygon(row["outline"][0])
    if key == 185004148:
        w = edge(m, site, [0.8, 0.61])
        navy = (44, 61, 79)
        for x in np.linspace(1.85, w - 1.85, 12):
            m.box(x, 1.9, 11.88, 1.81, 2.61, 1.59, SLATE, "tile")
            m.box(x, 1.9, 13.47, 2.04, 2.71, 0.11, ZINC, "paint")
            m.box(x, 0.559, 12.19, 1.58, 0.13, 0.95, WHITE, "paint")
            for dx in [-0.36, 0.36]:
                m.box(x + dx, 0.473, 12.26, 0.663, 0.079, 0.819, FRAME, "glass")
        for x in [w * 0.286, w * 0.714]:
            p(x, 2.75, 2.68, 10.94, 0.99, 0.91, navy)
            p(x, 13.61, 2.89, 0.19, 1.21, 1.06, SLATE)
            for z in [3.73, 6.13, 9.31, 11.97]:
                m.window(x, z, 1.69, 1.46, 0.92, trim=WHITE)
        for x in [w / 6, w / 2, w * 5 / 6]:
            p(x, 2.79, 3.22, 3.0, 0.49, 0.43, navy)
            p(x, 5.67, 3.61, 0.214, 0.97, 0.9, FRAME)
            m.window(x, 3.34, 1.41, 2.28, 0.44, 2, True, trim=ZINC)
        p(w / 2, 11.6, w, 0.136, 0.35, 0.33, DARK)
    if key == 184359504:
        coords = np.array(site.exterior.coords)
        for j in range(4, 15):
            w = m.side(coords[j], coords[j + 1])
            p(w / 2, 7.01, w, 10.79, 0.16, 0.15, WHITE)
            p(w / 2, 17.8, w, 2.95, 0.16, 0.15, (167, 127, 88))
            p(w / 2, 20.69, w + 0.42, 0.153, 1.7, 1.66, FRAME, "paint")
            for z in [7.33, 10.21, 13.09, 15.96, 18.81]:
                m.window(w / 2, z, min(w - 0.25, 1.48), 1.71, 0.163, 2)
                if 6 <= j <= 12:
                    p(w / 2, z - 0.23, w + 0.36, 0.184, 1.26, 1.19, SOFFIT)
                    p(
                        w / 2,
                        z - 0.046,
                        w + 0.32,
                        0.96,
                        0.054,
                        1.16,
                        (72, 112, 135),
                        "glass",
                    )
                    p(w / 2, z + 0.91, w + 0.36, 0.069, 0.098, 1.18, FRAME)
        w = m.side(coords[1], coords[2])
        p(w / 2, 3.51, w, 2.87, 0.19, 0.176, SOFFIT)
        for x in (w * 0.25, w * 0.63):
            m.window(x, 3.64, 4.6, 2.55, 0.18, 4, True)
        for i in range(12):
            p(w * 0.85, 3.7 + i * 0.184, 4.61, 0.146, 0.29, 0.25, FRAME)
    if key == 184354998:
        c = np.array(site.exterior.coords)
        for a, b in itertools.pairwise(c):
            w = m.side(a, b)
            for z, h in [(6.5, 0.31), (13.76, 0.35), (14.11, 0.22)]:
                p(w / 2, z, w + 0.065, h, 0.36, 0.29, WHITE)
            p(0.17, 6.63, 0.32, 7.18, 0.32, 0.224, SOFFIT)
            if w < 3:
                p(w / 2, 3.21, w, 3.32, 0.21, 0.18, WHITE)
                m.window(w / 2, 3.32, w - 0.29, 2.94, 0.19, 1, True, trim=DARK)
                m.window(w / 2, 7.49, w - 0.34, 2.51, 0.26, 2, True, trim=WHITE)
                m.poly(
                    [(0, -0.32, 10), (w, -0.32, 10), (w * 0.5, -0.32, 10.52)], SOFFIT
                )
        w = edge(m, site, [0.94, -0.21])
        p(w / 2, 3.19, w, 3.5, 0.28, 0.25, (47, 66, 80))
        m.window(w * 0.63, 3.61, w * 0.63, 2.38, 0.26, 4, True)
        m.window(w * 0.17, 3.34, 1.41, 2.65, 0.26, 1, True)
        p(w / 2, 6.57, w, 0.13, 0.47, 0.45, SOFFIT)


def build():
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    report = json.loads((V2 / "report.json").read_bytes())
    rows = {r["id"]: r for r in report["buildings"] + report["extension"]}
    result = {}
    for key in sorted(
        (REPLACE - {"way/97466152", "way/184997476", "way/184340963"})
        | {f"way/{n}" for n in TRIM}
    ):
        k = int(key[4:])
        row = rows[key]
        site = sh.orient_polygons(sh.Polygon(row["outline"][0]))
        m = Block()
        if k in SHOP:
            shop(m, site, SHOP.index(k))
        elif k in BRIDGE:
            bridge(m, site, BRIDGE.index(k))
        elif k == 184359514:
            build_bank(m, site)
        elif k == 184359508:
            bank_house(m, site)
        elif k == 185004152:
            workshop(m, site)
        elif k in TRIM:
            details(scene, row, m)
        else:
            modern(m, site, k == 185004147)
        result[key] = m
    return result
