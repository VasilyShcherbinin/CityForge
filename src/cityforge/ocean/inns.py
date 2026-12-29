"""Hotel and pub frontages from the three Commons views in inn-check.json."""

import numpy as np
import shapely as sh

from cityforge.scene.details import dark, glass, slate

from .landmarks import _light
from .streets import DARK, WHITE, drawing, panel, window
from .venues import _letters

IBIS = "way/100024764"
PREMIER = "way/143064779"
BERRY = "way/184120200"
IDS = {IBIS, PREMIER, BERRY}
SAND = (167, 148, 104)
BAND = (70, 63, 66)


def _ibis(f, w):
    for z, h in ((0, 1), (3.61, 0.55), (6.3, 0.61), (9, 0.62), (12.19, 0.66)):
        f.rect(0, z, w, h, 0, 0.061, BAND)
    if w < 16:
        f.rect(0, 5.28, 2.45, 7.07, 0, 0.94, BAND)
        panel(f, 0, 5.37, 2.25, 6.94, 0.96, glass, "Glass")
        f.rect(0, 5.31, 0.08, 7, 0.96, 0.09, dark)
        f.rect(-w * 0.30, 10.96, 1.87, 1.86, 0.075, 0.18, (179, 29, 38))
        _letters(f, "IBI", -w * 0.30 - 0.15, 12, 0.28, 0.142, WHITE)
        for z in (12, 12.285, 12.57):
            panel(f, -w * 0.30 + 0.51, z, 0.29, 0.05, 0.28, WHITE)
        for x, z in ((0.38, 12.285), (0.64, 12)):
            panel(f, -w * 0.30 + x, z, 0.05, 0.285, 0.28, WHITE)
        for side in (-1, 1):
            window(f, side * w * 0.32, 5.21, 0.68, 2.13, 0.07, BAND)
        return
    for x in np.linspace(-w / 2 + 1.65, w / 2 - 1.65, 16):
        for z in (1.26, 4.23, 6.92, 9.73):
            window(f, x, z, 1.41, 1.83, 0.066, BAND)
        f.line((x - 0.69, 11.56), (x, 12.04), 0.2, 0.11, BAND)
        f.line((x, 12.04), (x + 0.69, 11.56), 0.2, 0.11, BAND)


def _premier(f, w):
    nx, ny = f.axes[1, :2]
    panel(f, 0, 0, w, 3.5, 0.025, (169, 168, 165))
    if nx < -0.5 and ny < -0.6:
        panel(f, w * 0.29, 12.2, w * 0.42, 5.89, 0.042, (116, 95, 128))
        f.rect(w * 0.32, 13.2, 6.5, 4.12, 0.06, 0.22, (70, 36, 96))
        _letters(f, "PRE", w * 0.32 - 1.2, 14.05, 0.32, 0.14, WHITE)
        _letters(f, "IER INN", w * 0.32 + 1.01, 14.05, 0.32, 0.14, WHITE)
        for a, b in [
            ((-0.61, 0), (-0.61, 4)),
            ((-0.61, 4), (0.39, 2)),
            ((0.39, 2), (1.39, 4)),
            ((1.39, 4), (1.39, 0)),
        ]:
            f.line(
                (w * 0.32 - 0.42 + a[0] * 0.14, 14.05 + a[1] * 0.14),
                (w * 0.32 - 0.42 + b[0] * 0.14, 14.05 + b[1] * 0.14),
                0.32,
                0.063,
                WHITE,
            )
        return
    n = max(2, round(w / 3.52))
    f.rect(0, 17.02, w, 1.07, 0, 0.14, slate)
    for j in range(5):
        z = 4.32 + j * 2.73
        panel(f, 0, z, w, 1.46, 0.045, DARK)
        if j < 4:
            panel(f, (-1) ** j * w * 0.26, z, 1.17, 1.46, 0.06, WHITE)
        for i in range(n):
            x = ((i + 0.5) / n - 0.5) * w
            panel(f, x, z, 1.19, 1.46, 0.082, (82, 114, 137), "Glass")
            panel(f, x, z, 0.069, 1.46, 0.096, slate)
    if nx > 0.5:
        panel(f, 0, 0, w, 3.18, 0.06, glass, "Glass")
        f.rect(0, 3.11, w, 0.3, 0, 1.25, DARK)
        for x in np.linspace(-w / 2, w / 2, n * 2 + 1):
            f.rect(x, 0, 0.09, 3.12, 0.061, 0.12, DARK)


def _berry(f, w):
    f.rect(0, 3.18, w, 3.38, 0, 0.13, WHITE)
    for z in (0.12, 3.01, 3.24, 6.36):
        f.rect(0, z, w, 0.18, 0, 0.29, dark)
    n = max(1, round(w / 3))
    for i in range(n):
        x = ((i + 0.5) / n - 0.5) * w
        for side in (-1, 1):
            f.rect(x + side * (w / n / 2 - 0.08), 0, 0.16, 6.52, 0, 0.23, dark)
        if w > 20 and i in (1, 4, 7):
            f.shape([(x - 1.87, 6.52), (x + 1.87, 6.52), (x, 8.56)], -3.42, 3.61, WHITE)
            for side in (-1, 1):
                f.line((x + side * 1.87, 6.52), (x, 8.56), 0.24, 0.17, dark)
            f.rect(x, 6.54, 0.16, 1.88, 0.19, 0.11, dark)
        for z in (0.85, 4.19):
            f.rect(x, z - 0.1, 2.32, 1.98, 0.135, 0.09, dark)
            for dx in (-0.69, 0, 0.69):
                # Shift the drawing plane to the projecting timber frame.
                light = drawing(f.assembly, f.pos(x + dx, 0, 0.224)[:2], f.axes[0, :2])
                light.origin[2] = f.origin[2]
                _light(light, 0, z, 0.46, 1.67)
                f.rect(x + dx, z - 0.94, 0.095, 0.84, 0.15, 0.09, dark)
        if w > 20 and i == 4:
            f.rect(x, 0, 2.25, 2.98, 0.24, 0.1, dark)
            f.rect(x, 4.21, 0.13, 1.53, 0.22, 1.47, dark)


def build(m, p, h, tags, eye):
    from .district import BASE, QUAD, edges, polygons, sheet, surface
    from .roofs import _pitch

    k = tags["osm_id"]
    top, c = {
        IBIS: (12.85, SAND),
        PREMIER: (18.09, WHITE),
        BERRY: (6.55, (130, 74, 58)),
    }[k]
    if k == IBIS:
        # Split the measured single-storey lobby off the four-storey block.
        a, u, w = max(edges(p.exterior), key=lambda e: e[2])
        inward = np.array([-u[1], u[0]])
        box = sh.Polygon(
            [
                a + u * x + inward * y
                for x, y in [(-2, -1), (w + 2, -1), (w + 2, 14.06), (-2, 14.06)]
            ]
        )
        lobby = p.difference(box)
        for part in polygons(lobby):
            sheet(m, part, BASE + 5.06, slate)
            for b, v, leng in edges(part.exterior):
                m.group = "Walls"
                m.put(surface(b, v, leng, BASE, 5.04), QUAD, SAND)
                f = drawing(m, b + v * leng / 2, v)
                f.origin[2] = BASE
                f.rect(0, 3.65, leng, 0.87, 0, 0.86, WHITE)
                panel(f, 0, 0, leng * 0.74, 3.56, 0.06, glass, "Glass")
        p = max(polygons(p.intersection(box)), key=lambda t: t.area)
    for a, u, w in edges(p.exterior):
        m.group = "Walls"
        m.put(surface(a, u, w, BASE, top), QUAD, c)
        if w < 2.5:
            continue
        f = drawing(m, a + u * w / 2, u)
        f.origin[2] = BASE
        if k == PREMIER:
            _premier(f, w)
        elif k == BERRY:
            _berry(f, w)
        elif w > 10:
            _ibis(f, w)
    m.group = "Roof_tiles"
    if k == BERRY:
        axis = np.array([-0.073, 0.9973])
        axis /= np.linalg.norm(axis)
        _pitch(
            m,
            p,
            axis,
            axis @ np.array([-1095, 621.6]),
            4,
            top,
            3,
            (79, 63, 57),
            c,
            "Roof_tiles",
        )
        return 9.55
    sheet(m, p, BASE + top, slate)
    if k == IBIS:
        m.block(-1676, -1669, 1119, 1126, BASE + top, BASE + 17.3, BAND)
        return 17.3
    return top
