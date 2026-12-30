"""Tudor House Museum. Street and garden studies keyed to the mapped outline."""

import numpy as np
import shapely as sh

from .district import BASE, QUAD, edges, polygons, sheet, surface
from .streets import drawing, panel, window

IDS = {"way/184120201"}
OAK = (53, 39, 32)
LIME = (235, 230, 214)
BRICK = (154, 86, 62)
CREAM = (224, 204, 155)
TILE = (137, 79, 54)
LEAD = (138, 139, 130)


def lights(f, x, z, w, h, d, n):
    """Mullioned lights and clipped diagonal lead cames."""
    panel(f, x, z - 0.07, w + 0.16, h + 0.14, d, OAK)
    panel(f, x, z, w, h, d + 0.012, (58, 73, 79), "Glass")
    f.assembly.group = "Joinery"
    for slope in (1, -1):
        for start in np.arange(-h + 0.08, w, 0.19):
            lo = max(0, start)
            hi = min(w, start + h)
            if hi - lo < 0.025:
                continue
            a = x + slope * (lo - w / 2)
            b = x + slope * (hi - w / 2)
            f.line((a, z + lo - start), (b, z + hi - start), d + 0.022, 0.014, LEAD)
    for u in np.linspace(x - w / 2, x + w / 2, n + 1):
        panel(f, u, z, 0.073, h, d + 0.045, OAK)
    panel(f, x, z + h * 0.65, w, 0.08, d + 0.052, OAK)
    f.rect(x, z - 0.14, w + 0.33, 0.10, d - 0.07, 0.24, OAK)


def street(f, w):
    m = f.assembly
    m.group = "Joinery"
    f.rect(w / 2, BASE + 3.10, w, 3.94, 0, 0.61, LIME)
    for z, d in [(3.05, 0.77), (3.91, 0.82), (6.85, 0.87)]:
        f.rect(w / 2, BASE + z, w + 0.15, 0.18, 0.54, d - 0.54, OAK)
    for x in np.linspace(0.11, w - 0.11, 32):
        panel(f, x, BASE + 3.26, 0.105, 0.64, 0.633, OAK)
        panel(f, x, BASE + 4, 0.11, 2.87, 0.634, OAK)
    for x in np.linspace(0.18, w - 0.18, 12):
        m.group = "Joinery"
        m.beam(f.pos(x, BASE + 2.5, 0), f.pos(x, BASE + 3.1, 0.68), 0.105, OAK)
    # Side doors flank the glazed brick ground floor.
    for x in [1.07, w - 1.12]:
        panel(f, x, BASE, 1.99, 3, 0.03, OAK)
        panel(f, x, BASE + 0.12, 1.59, 2.48, 0.05, (97, 73, 53))
        lights(f, x, BASE + 1.31, 1.32, 1.08, 0.11, 3)
        for dx in np.linspace(-0.65, 0.65, 5):
            panel(f, x + dx, BASE + 0.25, 0.19, 0.79, 0.08, OAK)
    for x in np.linspace(3.41, w - 3.41, 5):
        lights(f, x, BASE + 0.75, 1.47, 1.73, 0.09, 3)
        panel(f, x - 1.43, BASE, 0.145, 3, 0.06, OAK)
    for i in range(4):
        x = w * (i + 0.5) / 4
        span = w / 4
        m.group = "Joinery"
        panel(f, x - span / 2 + 0.09, BASE + 3.99, 0.18, 2.91, 0.72, OAK)
        lights(f, x, BASE + 4.31, span - 0.98, 1.97, 0.77, 6)
        top = BASE + 9.57
        e = BASE + 6.98
        m.group = "Stonework"
        m.put(
            [
                f.pos(x - span / 2, e, 0.67),
                f.pos(x + span / 2, e, 0.67),
                f.pos(x, top, 0.67),
            ],
            [[0, 1, 2]],
            LIME,
        )
        m.group = "Joinery"
        for dx in np.linspace(-span * 0.4, span * 0.4, 7):
            panel(f, x + dx, e, 0.135, (top - e) * (1 - abs(dx) * 2 / span), 0.7, OAK)
        for sign in (-1, 1):
            f.line((x + sign * span / 2, e), (x, top), 0.81, 0.205, OAK)
        if i in (1, 2):
            lights(f, x, e + 0.12, 1.03, 1.22, 0.78, 2)
    # Projecting corner oriel.
    x = w - 1.46
    m.group = "Joinery"
    f.rect(x, BASE + 3.6, 2.92, 3.33, 0.61, 0.73, LIME)
    for dx in np.linspace(-1.4, 1.4, 6):
        panel(f, x + dx, BASE + 3.62, 0.115, 3.32, 1.36, OAK)
    lights(f, x, BASE + 4.3, 2.62, 1.91, 1.41, 5)
    f.rect(x, BASE + 6.94, 3.02, 0.12, 0.57, 0.92, OAK)


def build(m, p, t, h, roof):
    # The east wall runs north along the square. Derive local roof strips
    # from that wall so that the ring's first vertex is immaterial.
    sides = list(edges(p.exterior))
    a, u, w = max((s for s in sides if s[1][1] > 0.9), key=lambda s: s[2])
    v = np.array([-u[1], u[0]])
    f = drawing(m, a, u)
    for b, axis, length in sides:
        x, y = np.array([u, v]) @ (b + axis * length / 2 - a)
        side = drawing(m, b, axis)
        color = CREAM if y > 16 and x < 11 else BRICK
        m.group = "Masonry"
        m.put(surface(b, axis, length, BASE, 6.98), QUAD, color)
        if np.array_equal(b, a):
            continue
        if x > 18 and y < 15:
            panel(side, length / 2, BASE + 3, length, 3.98, 0.03, LIME)
            for pos in np.arange(0.1, length, 0.58):
                panel(side, pos, BASE, 0.125, 6.98, 0.06, OAK)
            for z in (3, 4, 6.75):
                panel(side, length / 2, BASE + z, length, 0.17, 0.09, OAK)
            for pos in (2.3, 6.4, 11.9):
                for z in (1.12, 4.46):
                    window(side, pos, BASE + z, 1.17, 1.32, 0.11)
        elif length > 1.65:
            for pos in (
                np.linspace(0.5, length - 0.5, max(1, int(length / 3)), endpoint=False)
                + 0.5
            ):
                if pos > length - 0.5:
                    continue
                for z in (1.02, 4.22):
                    window(side, pos, BASE + z, min(1.41, length - 0.5), 1.87)
    street(f, w)

    def cover(x0, x1, y0, y1, axis, mid, radius, rise):
        poly = sh.Polygon(
            [a + x * u + y * v for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
        )

        def z(points):
            return (
                BASE
                + 6.98
                + rise * np.maximum(0, 1 - abs((points - a) @ axis - mid) / radius)
            )

        for part in polygons(p.intersection(poly, grid_size=0.0001)):
            m.group = "Roof_tiles"
            sheet(m, part, z, TILE)
            for b, vec, length in edges(part.exterior):
                end = b + vec * length
                lo = BASE + 6.98
                h1, h2 = z(np.array([b, end]))
                if h1 > lo + 0.001:
                    m.put([(*b, lo), (*end, lo), (*b, h1)], [[0, 1, 2]], BRICK)
                if h2 > lo + 0.001:
                    m.put([(*b, h1), (*end, lo), (*end, h2)], [[0, 1, 2]], BRICK)

    for i in range(4):
        x = w * (i + 0.5) / 4
        for sign in (-1, 1):
            other = x + sign * w / 8
            cover(min(x, other), max(x, other), -1, 9, u, x, w / 8, 2.59)
            m.group = "Roof_tiles"
            verts = [f.pos(x, BASE + 9.57, d) for d in (0.94, -0.1)] + [
                f.pos(other, BASE + 6.98, d) for d in (-0.1, 0.94)
            ]
            m.put(verts if sign < 0 else verts[::-1], QUAD, TILE)
    for lo, hi in [(9, 14), (14, 24)]:
        cover(0, 30, lo, hi, v, 14, 5, 3.05)
    for lo, hi in [(-20, -6), (-6, 0)]:
        cover(lo, hi, -2, 24, u, -6, 6, 1.61)
    for lo, hi in [(24, 50)]:
        for left, right in [(-20, 15.5), (15.5, 30)]:
            cover(left, right, lo, hi, u, 15.5, 4, 1.28)
    for x, y in [(4, 7), (13, 8), (17, 12), (-5, 6)]:
        m.group = "Masonry"
        f.rect(x, BASE + 7, 0.89, 3.42, -y, 0.83, BRICK)
        f.rect(x, BASE + 10.35, 1.07, 0.22, -y - 0.09, 1.01, OAK)
    return 10.57, "Tudor House Museum"
