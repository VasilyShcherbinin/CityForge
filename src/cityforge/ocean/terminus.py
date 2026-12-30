"""Terminus Terrace street elevations. See studies/ocean-village/terminus.md."""

import numpy as np
import shapely as sh

from .district import BASE, QUAD, edges, sheet, surface
from .roofs import _pitch
from .streets import WHITE, drawing, panel, window

KEEP = "way/183445904"
RETURN = "way/183445884"
HOTEL = "relation/2848473"
CAFE = "way/360082163"
HOUSES = {
    f"way/{k}"
    for k in (
        368687880,
        368688591,
        368688905,
        368688979,
        368689301,
        368689304,
        368689305,
        368689307,
        368690485,
        368690486,
        368690487,
        368690488,
    )
}
IDS = HOUSES | {KEEP, RETURN, HOTEL, CAFE}
DARK = (42, 49, 57)
STONE = (216, 207, 187)
SLATE = (66, 70, 78)
RED = (132, 63, 48)
GLASS = (51, 75, 88)


def partition(by_id):
    # The restaurant lies entirely inside the former hotel outline.
    site, t = by_id[HOTEL]
    wing = by_id[CAFE][0]
    if not site.covers(wing):
        raise ValueError("Check South Western House overlap")
    by_id[HOTEL] = (site.difference(wing), t | {"name": "South Western House"})


def arch(f, x, z, w, h, trim, glass=GLASS, bars=1, depth=0.05):
    r = w / 2
    spring = z + h - r
    panel(f, x, z, w, h - r, depth, glass, "Glass")
    m = f.assembly
    t = np.linspace(0, np.pi, 17)
    u = np.cos(t)
    v = np.sin(t)

    def arc(radius, d):
        return [
            f.pos(x + radius * a, spring + radius * b, d)
            for a, b in zip(u, v, strict=True)
        ]

    m.group = "Glass"
    m.put(
        arc(r, depth) + [f.pos(x, spring, depth)],
        [[17, i, i + 1] for i in range(16)],
        glass,
    )
    m.group = "Stonework"
    ring = arc(r, depth + 0.065) + arc(r + 0.10, depth + 0.065)
    m.put(
        ring,
        [[i, i + 17, i + 18] for i in range(16)]
        + [[i, i + 18, i + 1] for i in range(16)],
        trim,
    )
    for dx in (-r - 0.05, r + 0.05):
        f.rect(x + dx, z, 0.1, h - r, depth - 0.04, 0.105, trim)
    for dx in np.linspace(-r, r, bars + 2)[1:-1]:
        panel(
            f, x + dx, z, 0.054, h - r + np.sqrt(r * r - dx * dx), depth + 0.035, trim
        )
    panel(f, x, spring - 0.04, w, 0.08, depth + 0.04, trim)


def walls(m, p, h, c):
    for a, u, w in edges(p.exterior):
        m.group = "Masonry" if c == RED else "Stonework"
        m.put(surface(a, u, w, BASE, h), QUAD, c)
        yield drawing(m, a, u), w, np.array([u[1], -u[0]])


def keep(m, p, h, roof):
    if roof:
        h = roof["eave"]
    for f, w, n in walls(m, p, h, (203, 185, 145)):
        if w > 35 and n[0] > 0.8:
            # Full-height blue curtain wall behind the buff masonry arcade.
            step = (w - 1) / 8
            for i in range(8):
                x = 0.5 + (i + 0.5) * step
                arch(
                    f,
                    x,
                    BASE + 0.1,
                    step - 0.52,
                    h - 1,
                    (100, 134, 149),
                    (53, 108, 138),
                    5,
                )
                for z in (1.15, 3.5, 6.9):
                    panel(f, x, BASE + z, step - 0.52, 0.092, 0.105, (112, 145, 158))
                if i == 3:
                    for dx in (-0.6, 0.6):
                        panel(f, x + dx, BASE, 1.15, 2.42, 0.13, (137, 158, 161))
                        panel(f, x + dx, BASE + 0.15, 1.02, 2.13, 0.14, GLASS, "Glass")
        elif w > 7:
            for j in range(3):
                for x in np.arange(1.55, w - 0.8, 3.3):
                    window(f, x, BASE + 0.85 + j * 3.45, 1.55, 1.95, trim=DARK)
        panel(f, w / 2, BASE + h - 0.16, w, 0.16, 0.03, SLATE)
    m.group = "Roofs"
    if roof:
        _pitch(
            m,
            p,
            roof["axis"],
            roof["offset"],
            roof["half"],
            h,
            roof["rise"],
            SLATE,
            STONE,
        )
    else:
        sheet(m, p, BASE + h, SLATE)


def terrace(m, p, number):
    # Two runs turn at no. 54. Use a common eave and ridge along each run.
    axis = np.array([0.95, -0.312]) if number >= 54 else np.array([0.69, -0.724])
    axis /= np.linalg.norm(axis)
    coords = np.asarray(p.exterior.coords) @ axis
    half = np.ptp(coords) / 2
    offset = (max(coords) + min(coords)) / 2
    eave = 8.42
    for f, w, n in walls(m, p, eave, RED):
        if abs(n @ axis) < 0.68 or w < 3:
            continue
        front = n @ axis < 0
        x = w / 2
        if front:
            sign = 1 if number % 2 else -1
            door = x + sign * min(1.2, w * 0.26)
            panel(f, door, BASE, 1.18, 2.38, 0.04, DARK)
            panel(f, door, BASE + 0.08, 0.94, 2.08, 0.06, (68, 76, 74))
            panel(f, door, BASE + 1.24, 0.7, 0.8, 0.08, GLASS, "Glass")
            window(f, x - sign * 0.65, BASE + 0.74, 1.45, 1.44, trim=WHITE)
            arch(f, x, BASE + 3.04, 1.58, 2.51, (182, 153, 122))
            panel(f, x, BASE + 4.58, 1.58, 0.10, 0.12, WHITE)
            m.group = "Joinery"
            f.rect(x, BASE + 2.92, 2.37, 0.15, 0, 0.62, DARK)
            for dx in np.linspace(-1.1, 1.1, 13):
                panel(f, x + dx, BASE + 3, 0.045, 0.95, 0.62, DARK)
            panel(f, x, BASE + 3.9, 2.32, 0.08, 0.63, DARK)
        else:
            for z in (0.6, 3.4):
                window(f, x, BASE + z, 1.6, 1.35)
        window(f, x, BASE + 6.52, 1.02, 1.39)
        m.group = "Joinery"
        f.rect(x, BASE + eave - 0.17, w, 0.17, 0, 0.19, DARK)
    _pitch(m, p, axis, offset, half, eave, 1.65, SLATE, RED, group="Roof_tiles")
    return eave + 1.65


def grand(m, p, cafe):
    # The lower rounded red-brick hotel and a taller set-back office wing.
    top = 29.36 if cafe else 24.6
    cornice = top if cafe else 20.6
    rings = []
    for ring in [p.exterior, *p.interiors]:
        sides = list(edges(ring))
        inset = []
        for i, (a, u, w) in enumerate(sides):
            v = sides[i - 1][1]
            shift = (u + v) / (1 + u @ v)
            inset.append(a + 1.18 * np.array([-shift[1], shift[0]]))
        rings.append(inset)
        for k, (a, u, w) in enumerate(sides):
            f = drawing(m, a, u)
            m.group = "Stonework" if cafe else "Masonry"
            m.put(surface(a, u, w, BASE, cornice), QUAD, STONE if cafe else RED)
            panel(f, w / 2, BASE, w, 6.15, 0.03, STONE, "Stonework")
            for z in [6, 19, 28.9] if cafe else [6, 10.95, 15.66, 16.12, 20.35]:
                m.group = "Stonework"
                f.rect(w / 2, BASE + z, w, 0.26, 0, 0.32, WHITE)
                f.rect(w / 2, BASE + z + 0.24, w, 0.10, 0, 0.46, STONE)
            if not cafe:
                # A receding slate skirt above the cornice.
                m.group = "Roofs"
                m.put(
                    [
                        f.pos(0, BASE + cornice),
                        f.pos(w, BASE + cornice),
                        (*inset[(k + 1) % len(sides)], BASE + top),
                        (*inset[k], BASE + top),
                    ],
                    QUAD,
                    SLATE,
                )
            if w < 2:
                continue
            count = max(1, round(w / 3.14))
            pitch = w / count
            for i in range(count):
                x = pitch * (i + 0.5)
                arch(f, x, BASE + 1, min(1.98, pitch * 0.71), 4.45, WHITE, depth=0.09)
                for z in (1.95, 3.0):
                    panel(f, x, BASE + z, min(1.98, pitch * 0.71), 0.06, 0.15, WHITE)
                if cafe and u[1] < -0.8 and i == count // 2:
                    panel(f, x, BASE, 2.1, 3.4, 0.18, DARK)
                    for dx in [-0.46, 0.46]:
                        panel(f, x + dx, BASE + 0.1, 0.81, 2.95, 0.2, GLASS, "Glass")
                    m.group = "Joinery"
                    f.rect(x, BASE + 3.4, 3, 0.17, 0, 1.55, DARK)
                for j, z in enumerate(
                    [7.1, 11.6, 15.5, 19.9, 23.9] if cafe else [7.03, 11.82, 16.85]
                ):
                    height = 2.69 if cafe else [3.07, 2.75, 2.46][j]
                    width = min(pitch * 0.55, 1.53)
                    window(f, x, BASE + z, width, height, 0.06, WHITE)
                    m.group = "Stonework"
                    f.rect(
                        x, BASE + z + height + 0.07, width + 0.48, 0.16, 0, 0.23, WHITE
                    )
                    if not cafe or j >= 3:
                        f.rect(
                            i * pitch + 0.1,
                            BASE + z - 0.59,
                            0.24,
                            height + 1.07,
                            0,
                            0.15,
                            STONE,
                        )
                    if not cafe and j == 1:
                        m.group = "Joinery"
                        f.rect(x, BASE + z - 0.16, width + 0.5, 0.14, 0, 0.55, STONE)
                        panel(f, x, BASE + z + 0.72, width + 0.42, 0.065, 0.52, DARK)
                        for dx in np.linspace(-width / 2 - 0.18, width / 2 + 0.18, 9):
                            panel(f, x + dx, BASE + z - 0.03, 0.037, 0.79, 0.51, DARK)
                if not cafe:
                    m.group = "Stonework"
                    f.rect(x, BASE + 21, width, 1.97, -0.92, 0.96, STONE)
                    window(f, x, BASE + 21.13, width - 0.38, 1.53, 0.06)
                    if i % 4 == 1 or (w > 3 and count == 1 and u[1] < -0.35):
                        m.group = "Masonry"
                        f.rect(x, BASE + 23, 1.12, 3.64, -2, 1, RED)
                        f.rect(x, BASE + 26.61, 1.32, 0.25, -2.1, 1.2, STONE)
    m.group = "Roofs"
    sheet(m, p if cafe else sh.Polygon(rings[0], rings[1:]), BASE + top, SLATE)
    if cafe:
        return top
    # Approximate 35–36 m EA cells on the inside of the north-east wing.
    wing = sh.Polygon(
        [(-450, 218), (-450, 225), (-429, 225), (-413, 200), (-425, 200), (-437, 216)]
    )
    from .district import polygons

    for part in polygons(p.intersection(wing)):
        m.group = "Roofs"
        sheet(m, part, BASE + 35.6, SLATE)
        for a, u, w in edges(part.exterior):
            m.group = "Stonework"
            m.put(surface(a, u, w, BASE + top, 35.6 - top), QUAD, STONE)
            for x in np.arange(1.4, w - 0.9, 3):
                for z in (25.2, 29, 32.6):
                    window(drawing(m, a, u), x, BASE + z, 1.22, 1.92)
    return 35.6


def build(m, p, t, h, roof):
    key = t["osm_id"]
    if key in HOUSES:
        return terrace(m, p, int(t["addr:housenumber"])), "Terminus Terrace brick row"
    if key == KEEP:
        keep(m, p, h, roof)
        return h, "College Keep"
    if key == RETURN:
        for f, w, n in walls(m, p, h, WHITE):
            if w < 3:
                continue
            for x in np.arange(1.32, w - 0.8, 2.8):
                for z in (0.78, 3.85, 6.8):
                    window(f, x, BASE + z, 1.13, 1.69)
            m.group = "Stonework"
            f.rect(w / 2, BASE + 3.12, w, 0.23, 0, 0.45, STONE)
        m.group = "Roofs"
        sheet(m, p, BASE + h, SLATE)
        return h, "London Hotel neighbour"
    return grand(m, p, key == CAFE), t["name"]
