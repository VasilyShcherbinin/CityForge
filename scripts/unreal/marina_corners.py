"""Late review of the corner elevations and yard roofs. All z in m ODN."""

import itertools
import math

import numpy as np
import shapely as sh
from empress import FRAME, SLATE, Block
from marina_street import BRICK, DARK, STONE, WHITE, arch, shell

CASTLE = "way/184354994"
MARSH = "way/185004145"


def frontage(m, c, i, top, marsh, main=True):
    w = m.side(c[i], c[i + 1])
    p = m.panel
    ground = 3.13
    p(w / 2, 2.95, w, 3.47, 0.42, 0.37, WHITE)
    if main:
        p(
            w / 2,
            6.39,
            w,
            top - 6.39,
            0.38,
            0.32,
            (114, 67, 54) if marsh else (208, 204, 193),
            "brick" if marsh else "plain",
        )
        for dx in [0.31, w - 0.31]:
            p(dx, 6.39, 0.36, top - 6.39, 0.21, 0.513, STONE)
            for z in np.arange(6.52, top - 0.38, 0.43):
                p(dx, z, 0.49 if int(z * 2) % 2 else 0.33, 0.26, 0.11, 0.572, WHITE)
        for z in [6.34, top - 3.24, top - 0.36]:
            p(w / 2, z, w + 0.12, 0.22, 0.53, 0.63, WHITE)
            p(w / 2, z + 0.22, w + 0.18, 0.089, 0.6, 0.69, STONE)
        for j in range(3):
            z = 7.07 + (top - 7.13) * j / 3
            n = 3 if marsh and j > 0 else 1
            for dx in range(n):
                m.window(
                    w / 2 + (dx - (n - 1) * 0.5) * 0.84,
                    z,
                    0.82 if n == 3 else 1.72,
                    1.89,
                    0.356,
                    2,
                    trim=WHITE,
                )
            p(w / 2, z + 1.9, 2.84 if n == 3 else 2.04, 0.144, 0.24, 0.56, STONE)
            p(w / 2, z + 0.94, 2.44 if n == 3 else 1.69, 0.048, 0.069, 0.496, WHITE)
        for j in range(32):
            t = (j + 0.5) / 32
            p(
                t * w,
                top - 0.08,
                w / 32 + 0.003,
                0.24 + (0.37 if marsh else 0.83) * math.sin(math.pi * t),
                0.5,
                0.51,
                WHITE,
            )
        if not marsh:
            for x in np.linspace(w / 2 - 1, w / 2 + 1, 10):
                p(x, 6.68, 0.071, 0.49, 0.125, 0.758, STONE)
            p(w / 2, 7.15, 2.19, 0.09, 0.32, 0.816, WHITE)
            p(w / 2, 9.59, 2.01, 0.51, 0.19, 0.499, STONE)
    n = 3 if marsh else 1
    for j in range(n):
        x = w * (j + 0.5) / n
        r = min(0.67, w / n * 0.31) if marsh else 1.24
        m.window(x, ground + 0.08, 2 * r, 1.72, 0.397, 2, True, trim=FRAME)
        arch(m, x, ground + 1.8, r, STONE, 0.537)
        for dx in [r + 0.095, -r - 0.095]:
            p(x + dx, ground, 0.176, 1.9, 0.26, 0.599, WHITE)
    if not marsh:
        for h in np.arange(3.38, 6.2, 0.375):
            for dx in [0.48, w - 0.48]:
                p(dx, h, 0.88, 0.021, 0.042, 0.391, STONE)


def enrich(key, row, model):
    m = Block()
    c = np.array(row["outline"][0])
    if key in {"way/97466152", "way/184997476", "way/184340963"}:
        model.parts.clear()
        yards(m, key, c, row["ground"])
    if key == MARSH:
        # Segmented curved frontage above three arches. The western
        # one-storey return has no upper window band.
        frontage(m, c, 7, 16.66, True)
        frontage(m, c, 5, 0, True, False)
        m.side(c[8], c[9])
        m.box(0.56, 1.08, 16.64, 1.1, 2.67, 1.39, BRICK, "brick")
    elif key == CASTLE:
        frontage(m, c, 2, 17.82, False)
        frontage(m, c, 0, 0, False, False)
        w = m.side(c[3], c[4])
        m.panel(w / 2, 3.11, w, 8.53, 0.32, 0.271, WHITE)
        for x in np.linspace(1.71, w - 1.64, 6):
            for z in [3.59, 6.57, 9.38]:
                m.window(x, z, 1.46, 1.89, 0.287, trim=FRAME)
            m.panel(x - 0.98, 6.33, 0.21, 5.31, 0.27, 0.489, STONE)
        for z in [6.11, 11.48]:
            m.panel(w / 2, z, w, 0.24, 0.56, 0.49, STONE)
    elif key in {"way/184997481", "way/184997487"}:
        # The Floating Bridge workshops have two distinct roof-light grids.
        office = key.endswith("481")
        edge = 1
        w = m.side(c[edge], c[edge + 1])
        depth = np.linalg.norm(c[1] - c[0])
        triangles = np.array(
            [tri for faces in model.parts.values() for tri, rgb in faces]
        )
        roof = triangles[:, :, 2].max()
        for x in np.linspace(w * 0.27, w * 0.73, 4 if office else 2):
            for y in (
                np.linspace(depth * 0.24, depth * 0.76, 2)
                if office
                else np.linspace(depth * 0.18, depth * 0.82, 6)
            ):
                if office:
                    m.poly(
                        [
                            (
                                x + u,
                                y + v,
                                9.68 + min(y + v, depth - y - v) * 1.87 / (depth / 2),
                            )
                            for u, v in [
                                (-0.51, -0.97),
                                (0.51, -0.97),
                                (0.51, 0.97),
                                (-0.51, 0.97),
                            ]
                        ],
                        (120, 140, 151),
                        "glass",
                    )
                    continue
                m.box(x, y, roof - 0.11, 1.19, 1.81, 0.169, SLATE, "paint")
                m.box(x, y, roof + 0.057, 1.05, 1.65, 0.037, (134, 151, 165), "glass")
    for role, parts in m.parts.items():
        model.parts[role].extend(parts)


def yards(m, key, c, z):
    """Loft the archived roof grid. Retain v2 foundations and survey date."""
    site = sh.orient_polygons(sh.Polygon(c))
    if key == "way/97466152":
        bottom = z + 4.09
        shell(m, site, z, bottom, BRICK)
        bands = []
        for i, rise in enumerate([1.97, 1.89, 1.79, 1.62]):
            start = 209.0 + 5.36 * i
            bands.extend(
                [
                    (1, start, start + 4.43, rise + 0.1, SLATE, "paint"),
                    (
                        1,
                        start + 4.43,
                        start + 5.36,
                        -rise - 0.1,
                        (131, 151, 157),
                        "glass",
                    ),
                ]
            )
        direction = 1
    elif key == "way/184997476":
        bottom = z + 2.17
        shell(m, site, z, bottom, (140, 106, 74), "brick")
        bands = [(0, 188.4, 195.1, -0.36, SLATE, "paint")]
        direction = 2
    else:
        bottom = z + 3.13
        shell(m, site, z, bottom, BRICK)
        bands = [
            (0, -340.7, -338.1, 1.14, (91, 80, 75), "tile"),
            (0, -338.1, -335.5, -1.14, (91, 80, 75), "tile"),
        ]
        direction = 0
    for axis, low, high, rise, tone, role in bands:
        clip = (
            sh.box(low, 300, high, 380) if not axis else sh.box(-260, low, -200, high)
        )
        poly = sh.orient_polygons(site.intersection(clip))
        ring = list(poly.exterior.coords)
        top = [
            (*pt, bottom + 0.1 + max(0, -rise) + (pt[axis] - low) * rise / (high - low))
            for pt in ring
        ]
        m.poly(top[:-1], tone, role)
        for a, b in itertools.pairwise(top):
            if abs(a[axis] - b[axis]) < 0.0001:
                continue
            m.poly([(*a[:2], bottom), (*b[:2], bottom), b, a], BRICK, "brick")
    # The service track runs along the east edge of the Floating Bridge bank.
    if key == "way/97466152":
        w = m.side(c[3], c[4])
        m.window(7.74, z + 0.18, 3.87, 2.71, 0.03, 4, True)
        m.panel(7.74, z + 3.01, 5.16, 0.18, 1.17, 1.12, FRAME)
        m.side(c[2], c[3])
        for x in np.linspace(1.9, 18, 7):
            m.window(x, z + 2.53, 1.61, 1.05, 0.02, 2)
    else:
        w = m.side(c[direction], c[direction + 1])
        n = 7 if direction else 1
        for x in (np.arange(n) + 0.5) * w / n:
            width = w / n - 0.31
            m.panel(x, z + 0.025, width, 2.07, 0.12, 0.11, FRAME)
            for j in range(16):
                m.panel(
                    x,
                    z + 0.077 + 0.123 * j,
                    width - 0.14,
                    0.113,
                    0.079,
                    0.147,
                    (137, 150, 154) if direction else WHITE,
                )
            m.panel(x, z + 0.83, 0.24, 0.059, 0.09, 0.201, DARK)
