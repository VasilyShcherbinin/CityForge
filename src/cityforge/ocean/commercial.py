"""Facade studies of Southampton hotels, shops and transport buildings."""

import numpy as np

from .streets import BASE, DARK, GLASS, WHITE, drawing, panel

CITY = "way/10522950"
INN = "way/115678552"
IBIS = "way/143105854"
HANOVER = "way/153725122"
SHOP = "way/191972364"
COURT = "way/1314700029"
STATION = "way/1452334288"
CONCRETE = (180, 165, 140)
BUFF = (194, 164, 100)
BLUE = (35, 110, 162)
PALETTE = {
    CITY: (176, 180, 178),
    SHOP: (177, 180, 185),
    COURT: CONCRETE,
    STATION: (213, 214, 209),
    INN: (151, 64, 42),
    IBIS: WHITE,
    HANOVER: (123, 74, 60),
}
# Both shops occupy only the base of the residential slab. Ground offsets
# relative to the court are from the pinned Southampton terrain report.
COURT_SHOPS = {"way/734773348": 0.96, "way/734773356": 1.75}
IDS = set(PALETTE) | COURT_SHOPS.keys()
SOFFIT = 4.55
BOARD = (172, 171, 161)
PALE = (203, 202, 192)


def _tenant(m, p, key):
    from .district import edges, sheet

    h = SOFFIT - COURT_SHOPS[key]
    m.group = "Roofs"
    sheet(m, p, BASE + h - 0.015, DARK)
    for a, u, w in edges(p.exterior):
        f = drawing(m, a, u)
        panel(f, w / 2, BASE, w, h, 0, BOARD, "Stonework")
        if w < 2 or (u[0] > -0.75 and u[1] > -0.75):
            continue
        panel(f, w / 2, BASE + 0.12, w - 0.18, h - 0.73, 0.045, GLASS[0], "Glass")
        panel(f, w / 2, BASE + h - 0.54, w - 0.08, 0.5, 0.085, DARK)
        n = max(2, round(w / 1.65))
        for i in range(1, n):
            panel(f, w * i / n, BASE + 0.1, 0.085, h - 0.63, 0.08, WHITE)
    return h


def _court(m, p, h):
    """Board-marked concrete, pilotis, two access decks and a raised court."""
    from cityforge.scene.details import unit

    from .district import edges, sheet

    # Use original vertices for horizontal caps and merge nearly collinear
    # boundaries only for the façade rhythm.
    m.group = "Roofs"
    sheet(m, p, BASE + h, (111, 112, 107))
    m.group = "Stonework"
    start = len(m.parts[m.group])
    sheet(m, p, BASE + SOFFIT, BOARD)
    for i in range(start, len(m.parts[m.group])):
        vertices, triangles, c = m.parts[m.group][i]
        m.parts[m.group][i] = (vertices, triangles[:, ::-1], c)
    step = (h - SOFFIT - 0.2) / 6
    for a, u, w in edges(p.exterior):
        f = drawing(m, a, u)
        panel(f, w / 2, BASE + SOFFIT, w, h - SOFFIT, 0, BOARD, "Stonework")
        if w < 1.2:
            continue
        m.group = "Stonework"
        for x in (
            np.linspace(0.5, w - 0.5, max(1, round(w / 5.9)), endpoint=False) + 0.35
        ):
            center = a + u * x
            if center[1] > 1440 and (center[0] < -1540 or -1524 < center[0] < -1516):
                continue
            f.rect(x, BASE - 3.4, 0.59, SOFFIT + 3.4, -1.55, 1.26, BOARD)
        bays = max(1, round(w / 1.5))
        dx = w / bays
        for level in range(6):
            z = BASE + SOFFIT + 0.2 + step * level
            for j in range(bays):
                x = (j + 0.5) * dx
                panel(
                    f,
                    x,
                    z + 0.76,
                    dx * 0.92,
                    step - 0.99,
                    0.045,
                    m.rng.choice(GLASS),
                    "Glass",
                )
                panel(f, x, z + 0.76, 0.04, step - 0.99, 0.066, WHITE)
            if level < 2:
                continue
            # Open slots in the access parapets alternate with solid fronts.
            access = level in (2, 4)
            depth = 1.55 if access else 1.25
            m.group = "Stonework"
            f.rect(w / 2, z - 0.16, w, 0.19, 0, depth, BOARD)
            f.rect(w / 2, z, w, 0.45 if access else 1, depth - 0.13, 0.13, PALE)
            if access:
                f.rect(w / 2, z + 0.94, w, 0.11, depth - 0.13, 0.13, PALE)
                for j in range(bays):
                    f.rect(
                        (j + 0.5) * dx, z + 0.45, 0.08, 0.49, depth - 0.1, 0.08, BOARD
                    )
            else:
                for j in range(0, bays, 3):
                    f.rect(j * dx + 0.07, z, 0.13, step, 0, depth, BOARD)
    m.group = "Stonework"
    # Approximate core positions from the high cells of the local DSM.
    for x, y, rise in [
        (-1545, 1451, 6.6),
        (-1549, 1406, 6.2),
        (-1499, 1403, 5.4),
        (-1461, 1448, 5.3),
        (-1460, 1386, 6),
    ]:
        m.box((x, y, BASE + h + rise / 2), (4.8, 5.4, rise), BOARD)
        m.box((x, y, BASE + h + rise), (5.05, 5.65, 0.23), PALE)
    # Courtyard platform and sloping return to ground. Inferred dimensions.
    m.block(-1541.6, -1502.4, 1407.2, 1445.3, BASE - 3, BASE + 2.12, BOARD)
    m.block(-1502.5, -1492.4, 1429.6, 1436, BASE - 3, BASE + 2.12, BOARD)
    for y, width, extra in [(1432.8, 4, 0), (1430.8, 0.16, 0.86), (1434.8, 0.16, 0.86)]:
        v = unit.vertices * [16, width, 0.2 + extra]
        v[:, 2] -= v[:, 0] * 0.13
        m.put(v + [-1484.4, y, BASE + 0.98 + extra / 2], unit.faces, PALE)
    m.group = "Joinery"
    m.box((-1537, 1444.5, BASE + 3.32), (4, 1.1, 2.4), BOARD)
    m.box((-1537, 1443.91, BASE + 3.28), (2.2, 0.10, 2.32), (22, 113, 179))
    for x in (-1537.53, -1536.47):
        m.box((x, 1443.84, BASE + 3.49), (0.82, 0.048, 1.3), GLASS[1])
    return h + 6.715


def build(m, p, h, tags, eye):
    from .district import edges, sheet

    k = tags["osm_id"]
    if k in COURT_SHOPS:
        return _tenant(m, p, k)
    if k == COURT:
        return _court(m, p, h)
    peak = h
    wall = PALETTE[k]
    shed = k in (CITY, SHOP)
    eave = h - 3 if shed else h
    m.group = "Roof_tiles"
    sheet(m, p, BASE + eave, (106, 109, 112))
    for a, u, w in edges(p.exterior):
        f = drawing(m, a, u)
        mid = w / 2
        panel(
            f,
            mid,
            BASE,
            w,
            eave,
            0,
            wall,
            "Masonry" if k in (HANOVER, INN) else "Cladding",
        )
        if w < 2:
            continue
        if shed:
            for j in range(1, int(w)):
                panel(f, j, BASE, 0.047, eave, 0.015, (125, 132, 136), "Cladding")
            if w < 10:
                continue
            front = (u[0] < -0.75 and w > 35) if k == CITY else abs(u[1]) > 0.74
            if front:
                width = min(w, 44)
                m.group = "Cladding"
                f.shape(
                    [
                        (mid - width / 2, BASE + eave - 0.1),
                        (mid, BASE + h),
                        (mid + width / 2, BASE + eave - 0.1),
                    ],
                    -0.65,
                    0.72,
                    wall,
                )
                panel(
                    f,
                    mid,
                    BASE,
                    width,
                    4.4,
                    0.03,
                    GLASS[0] if k == SHOP else DARK,
                    "Glass",
                )
                for j in range(round(width / 3)):
                    panel(f, mid - width / 2 + 3 * j, BASE, 0.22, 4.4, 0.055, WHITE)
                m.group = "Joinery"
                f.rect(mid, BASE + 4.45, width, 0.29, 0, 2.1, (85, 115, 115))
                panel(f, mid, BASE + eave - 1.45, min(width * 0.5, 9), 2.25, 0.12, BLUE)
                if k == SHOP:
                    for offset in [-3, 3]:
                        f.rect(mid + offset, BASE + eave, 0.12, 6, 0.25, 0.12, WHITE)
                    peak = max(peak, eave + 6)
                else:
                    panel(
                        f,
                        mid + width * 0.38,
                        BASE,
                        width * 0.24,
                        6,
                        0.095,
                        (139, 82, 57),
                        "Masonry",
                    )
            continue
        n = {IBIS: 5, INN: 8, HANOVER: 4, STATION: 5}[k]
        pitch = h / n
        if k == IBIS:
            panel(
                f,
                mid,
                BASE + pitch,
                w * 0.73,
                h - 2 * pitch,
                0.018,
                (223, 203, 144),
                "Cladding",
            )
            m.group = "Joinery"
            f.rect(mid, BASE + h - 0.34, w + 0.16, 0.34, 0, 0.68, DARK)
        if k == INN and w > 18:
            panel(f, mid, BASE, 3, h, 0.018, GLASS[1], "Glass")
            for x in (4, w - 4):
                m.group = "Masonry"
                f.rect(x, BASE, 6, h, 0, 1, BUFF)
                m.group = "Glass"
                f.rect(x, BASE + h, 5.95, 2.33, 0, 1, GLASS[1])
                f.rect(x, BASE + h + 2.33, 6.7, 0.35, 0, 1.6, DARK)
                peak = max(peak, h + 2.68)
                for j in range(1, n):
                    panel(
                        f,
                        x,
                        BASE + (j + 0.22) * pitch,
                        1.15,
                        1.6,
                        1.05,
                        GLASS[2],
                        "Glass",
                    )
        if w < 3:
            continue
        bays = max(1, round(w / (1.65 if k == STATION else 3.35)))
        dx = w / bays
        for level in range(n):
            z = BASE + level * pitch
            shop = level == 0
            ribbon = k in (HANOVER, STATION) or shop
            for j in range(bays):
                x = (j + 0.5) * dx
                width = dx * (0.93 if ribbon else 0.4)
                sill = 0.14 if shop else 0.29 * pitch
                height = pitch * (0.81 if shop else 0.46)
                panel(
                    f, x, z + sill, width, height, 0.038, m.rng.choice(GLASS), "Glass"
                )
                if k == HANOVER:
                    for t in (-0.27, 0, 0.27):
                        panel(f, x + t * width, z + sill, 0.07, height, 0.055, WHITE)
                    panel(f, x, z + sill + height * 0.64, width, 0.06, 0.055, WHITE)
            if shop and w > 8:
                m.group = "Joinery"
                f.rect(
                    mid,
                    z + pitch - 0.27,
                    w,
                    0.24,
                    0,
                    2 if k == STATION else 1.2,
                    DARK if k == IBIS else WHITE,
                )
            if k == HANOVER and level in (2, 3) and w > 15 and abs(u[0]) > 0.8:
                m.group = "Masonry"
                x = w * (0.33 if level == 2 else 0.68)
                f.rect(x, z, w * 0.34, 0.19, 0, 1.36, CONCRETE)
                f.rect(x, z + 0.19, w * 0.34, 0.93, 1.15, 0.21, wall)
    return peak
