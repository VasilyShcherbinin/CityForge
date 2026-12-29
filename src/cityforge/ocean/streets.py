"""Street families. Keep observed dimensions separate from inferred openings."""

import itertools
import math

import numpy as np

from cityforge.scene.details import Face

from .review import cells

WHITE = (233, 229, 216)
DARK = (49, 56, 61)
BLUE = (39, 70, 107)
RED = (163, 77, 48)
OCHRE = (186, 134, 83)
TILE = (88, 84, 83)
GLASS = [(47, 72, 86), (72, 90, 98), (38, 57, 69), (75, 99, 112)]
BASE = 2.6
TERRACES = {
    "Andes Close",
    "Alcantara Crescent",
    "Pacific Close",
    "Atlantic Close",
    "Captains Place",
}
PIERS = {"Pacific Close", "Atlantic Close", "Tasman Close", "Channel Way"}


def panel(f, x, z, w, h, d, c, group="Joinery"):
    """Low-cost rectangle for thin trim. Depth is measured from the street wall."""
    f.assembly.group = group
    f.assembly.put(
        [
            f.pos(x + dx * w, z + dy * h, d)
            for dx, dy in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))
        ],
        [[0, 1, 2], [0, 2, 3]],
        c,
    )


def window(f, x, z, w, h, d=0, trim=WHITE):
    panel(f, x, z, w + 0.12, h + 0.12, d + 0.033, trim)
    panel(f, x, z + 0.06, w, h, d + 0.047, f.assembly.rng.choice(GLASS), "Glass")
    panel(f, x, z + 0.06, 0.049, h, d + 0.06, trim)
    panel(f, x, z + h * 0.65, w, 0.045, d + 0.06, trim)
    f.assembly.group = "Stonework"
    f.rect(x, z - 0.065, w + 0.22, 0.09, d, 0.17, trim)


def balcony(f, x, z, w, depth=1.0):
    m = f.assembly
    m.group = "Balconies"
    f.rect(x, z, w, 0.14, 0, depth, WHITE)
    f.rect(x, z + 1.04, w, 0.055, depth - 0.06, 0.06, DARK)
    panel(f, x, z + 0.15, w, 0.88, depth - 0.045, (89, 125, 135), "Balustrades")
    m.group = "Joinery"
    for side in (-1, 1):
        f.rect(x + side * (w / 2 - 0.03), z, 0.06, 1.09, depth - 0.06, 0.06, DARK)
        f.rect(x + side * (w / 2 - 0.03), z + 1.04, 0.06, 0.055, 0, depth, DARK)


def drawing(m, a, u):
    return Face(m, *a, math.degrees(math.atan2(u[1], u[0])))


def townhouse(m, p, h, tags, raster, eye):
    from .district import edges

    street = tags.get("addr:street")
    high = street in ("Andes Close", "Alcantara Crescent")
    small = street == "Captains Place"
    brick = OCHRE if street in ("Andes Close", "Atlantic Close") else RED
    box = p.minimum_rotated_rectangle
    _, u, length = max(edges(box.exterior), key=lambda e: e[2])
    mid = np.array(box.centroid.coords[0])
    # Street terraces share a transverse ridge. The front is a short end even
    # when the survey eye is at the end of the entire row.
    if (eye - mid) @ u < 0:
        u = -u
    x, y, z = cells(p, raster)
    profile = 1 - np.abs((np.c_[x, y] - mid) @ u) * 2 / length
    rise = 1.7 if high else 2.25

    def error(r):
        eave = np.median(z - r * profile)
        return np.median(abs(z - eave - r * profile)) + 0.06 * abs(r - rise)

    if len(z) >= 8:
        rise = min(np.arange(1.25, 3.51, 0.25), key=error)
    eave = float(np.clip(np.median(z - rise * profile), h - 3.6, h - 0.35))
    floors = 4 if high else (2 if h < 8.8 else 3)
    step = eave / floors
    front = []
    for a, v, w in edges(p.exterior):
        n = np.array([v[1], -v[0]])
        panel(drawing(m, a, v), w / 2, BASE, w, eave, 0, brick, "Masonry")
        if abs(n @ u) > 0.82 and w >= 2.4:
            front.append((a, v, w, n @ u > 0))
    for a, v, w, street_side in front:
        f = drawing(m, a, v)
        cx = w / 2
        f.assembly.group = "Joinery"
        f.rect(cx, BASE + eave - 0.11, w, 0.15, 0, 0.15, DARK)
        garage = street_side and not small and w > 3.15
        if garage:
            panel(
                f,
                cx,
                BASE,
                w,
                step,
                0.015,
                WHITE if not high else (183, 163, 130),
                "Stonework",
            )
            gw = min(2.7, w * 0.57)
            gx = w * 0.32
            c = WHITE if high else BLUE
            panel(f, gx, BASE, gw, step * 0.92, 0.04, DARK)
            panel(f, gx, BASE + 0.03, gw - 0.12, step * 0.89, 0.06, c)
            for i in range(1, 6):
                panel(
                    f,
                    gx,
                    BASE + step * 0.15 * i,
                    gw - 0.12,
                    0.022,
                    0.07,
                    (121, 129, 135),
                )
        door_z = BASE + (step if high and garage else 0)
        if street_side:
            dx = w * 0.79
            panel(f, dx, door_z, 0.99, step * 0.84, 0.04, WHITE)
            panel(
                f,
                dx,
                door_z,
                0.86,
                step * 0.8,
                0.06,
                m.rng.choice([BLUE, DARK, (108, 63, 44)]),
            )
            panel(
                f, dx, door_z + step * 0.53, 0.63, step * 0.2, 0.08, GLASS[1], "Glass"
            )
            m.group = "Joinery"
            f.rect(dx, door_z + step * 0.85, 1.4, 0.11, 0, 0.53, TILE)
            if high and garage:
                m.group = "Stonework"
                for j in range(13):
                    f.rect(
                        dx,
                        BASE,
                        1.2,
                        step * (13 - j) / 13,
                        0.26 * j,
                        0.26,
                        (185, 164, 133),
                    )
                m.group = "Joinery"
                for s in [-0.56, 0.56]:
                    m.beam(
                        f.pos(dx + s, door_z + 0.87, 0.06),
                        f.pos(dx + s, BASE + 1.05, 3.34),
                        0.045,
                        DARK,
                    )
                    for j in (0, 4, 8, 12):
                        f.rect(
                            dx + s,
                            door_z - step * j / 13,
                            0.04,
                            0.89,
                            j * 0.26,
                            0.04,
                            DARK,
                        )
        for i in range(floors):
            if i == 0 and garage:
                continue
            at_door = street_side and (i == int(high and garage))
            z0 = BASE + step * i
            if high and i == floors - 1 and int(tags.get("addr:housenumber", "0")) % 3:
                window(f, cx, z0 + step * 0.35, w * 0.81, step * 0.53)
                continue
            if not small and not high and i == 1 and not street_side:
                window(f, cx, z0 + 0.15, w * 0.65, step * 0.75)
                balcony(f, cx, z0, w * 0.89)
            elif not small and not high and i > 0 and street_side:
                m.group = "Joinery"
                f.rect(cx, z0, w * 0.55, step, 0, 0.36, WHITE)
                window(f, cx, z0 + 0.23, w * 0.49, step * 0.76, 0.36)
            else:
                for fx in [0.32] if at_door else [0.27, 0.73]:
                    window(
                        f, w * fx, z0 + step * 0.24, min(1.35, w * 0.32), step * 0.58
                    )
                if small and at_door:
                    f.shape(
                        [
                            (
                                w * 0.32 + 0.72 * math.cos(t),
                                z0 + step * 0.83 + 0.44 * math.sin(t),
                            )
                            for t in np.linspace(0, math.pi, 12)
                        ],
                        0.025,
                        0.03,
                        WHITE,
                    )
        if high and int(tags.get("addr:housenumber", "0")) % 3 == 0:
            z0 = BASE + eave
            m.group = "Masonry"
            f.shape(
                [(0, z0 - 0.05), (w, z0 - 0.05), (cx, z0 + 1.43)], -0.31, 0.34, brick
            )
            m.group = "Joinery"
            for side in (0, w):
                f.line((side, z0), (cx, z0 + 1.43), 0.08, 0.12, TILE)
            f.shape(
                [
                    (cx + 0.31 * math.cos(t), z0 + 0.52 + 0.31 * math.sin(t))
                    for t in np.linspace(0, math.tau, 17)[:-1]
                ],
                0.04,
                0.04,
                DARK,
            )
    from .roofs import _pitch

    _pitch(m, p, u, mid @ u, length / 2, eave, rise, TILE, brick, group="Roof_tiles")
    return round(float(eave + rise), 2)


def frontages(m, p, h, levels, eye, kind, colour, base=BASE):
    """Functional frontage grammar for longer blocks and service buildings."""
    from .district import edges

    step = h / levels
    all_edges = list(edges(p.exterior))

    def distance(edge):
        a, u, w = edge
        return np.linalg.norm(a + u * w / 2 - eye) + (100 if w < 2.5 else 0)

    main = min(range(len(all_edges)), key=lambda i: distance(all_edges[i]))
    for i, (a, u, w) in enumerate(all_edges):
        f = drawing(m, a, u)
        panel(
            f, w / 2, base, w, h, 0, colour, "Masonry" if kind != "service" else "Walls"
        )
        if w < 1.6:
            continue
        m.group = "Joinery"
        f.rect(w / 2, base + h - 0.16, w, 0.17, 0, 0.17, TILE)
        if kind == "service":
            if i == main and w > 3:
                gate = min(4.8, w * 0.76)
                rise = min(3.9, h * 0.8)
                panel(f, w / 2, base, gate, rise, 0.025, DARK)
                for j in range(1, 11):
                    panel(
                        f,
                        w / 2,
                        base + rise * j / 11,
                        gate,
                        0.035,
                        0.04,
                        (140, 146, 145),
                    )
            elif w > 5:
                for j in np.arange(2, w - 0.8, 3.5):
                    panel(f, j, base + h * 0.65, 1.32, h * 0.2, 0.03, GLASS[1], "Glass")
            continue
        count = max(1, round(w / (3.6 if kind == "quay" else 3)))
        bay = w / count
        for level in range(levels):
            z = base + level * step
            for j in range(count):
                x = (j + 0.5) * bay
                if level == 0 and i == main and j == count // 2:
                    panel(f, x, z, min(1.47, bay * 0.73), step * 0.82, 0.055, DARK)
                    panel(
                        f,
                        x,
                        z + 0.27,
                        min(1.23, bay * 0.62),
                        step * 0.56,
                        0.07,
                        GLASS[1],
                        "Glass",
                    )
                    m.group = "Joinery"
                    f.rect(x, z + 0.84 * step, bay * 0.85, 0.13, 0, 0.66, TILE)
                elif level == 0 and kind == "shop":
                    window(f, x, z + 0.16, bay * 0.87, step * 0.66, trim=DARK)
                    panel(f, x, z + step * 0.78, bay, 0.18 * step, 0.085, BLUE)
                elif kind == "quay" and level > 0 and w > 6 and j % 3 == 1:
                    window(f, x, z + 0.13, bay * 0.66, 0.74 * step)
                    balcony(f, x, z, bay * 0.88)
                else:
                    window(f, x, z + step * 0.23, min(1.7, bay * 0.56), step * 0.54)
    for line in p.interiors:
        for a, u, w in edges(line):
            panel(drawing(m, a, u), w / 2, base, w, h, 0, colour, "Masonry")


def family(tags, street):
    use = tags["building"]
    address = tags.get("addr:street", street)
    if (
        tags.get("leisure") == "indoor_play"
        or tags.get("addr:housename") == "AG Axton & sons"
    ):
        return "Service study"
    if use == "house" and address in TERRACES and tags.get("roof:shape") != "gabled":
        return "Terrace study"
    if (
        use == "house"
        and not tags.get("addr:street")
        and street in {"Unnamed footway", "Unnamed service"}
    ):
        return "Quayside row"
    if (
        use in ("industrial", "warehouse", "garage", "garages")
        or tags.get("name") == "Tram Workshop"
    ):
        return "Service study"
    if use in ("residential", "house", "apartments") and address in PIERS | {
        "Ocean Way",
        "Maritime Walk",
    }:
        return "Quay apartments"
    if address in ("Canute Road", "Albert Road South") and (
        tags.get("name")
        or tags.get("addr:housenumber")
        or tags.get("shop")
        or use in ("residential", "apartments")
    ):
        return "Street study"
    if use in (
        "commercial",
        "office",
        "residential",
        "apartments",
        "retail",
        "dormitory",
    ) or tags.get("building:levels"):
        return "Mapped block"
    return None


def block(m, p, h, t, eye, model, near):
    from .district import structure

    service = model == "Service study"
    shop = bool(
        t.get("shop")
        or t.get("amenity") in ("restaurant", "bar")
        or t.get("building") == "retail"
    )
    quay = model == "Quay apartments"
    kind = "service" if service else "shop" if shop else "quay" if quay else "block"
    colour = (150, 148, 141) if service else OCHRE if quay else RED
    if t.get("addr:street") in ("Alcantara Crescent", "Tasman Close", "Captains Place"):
        colour = RED
    if t.get("addr:street") == "Andes Close":
        colour = OCHRE
    if h > 18 and quay:
        colour = (203, 191, 164)

    def skin(main, levels):
        count = t.get("building:levels", "")
        if count.isdigit() and 2.15 * int(count) <= main <= 5 * int(count):
            levels = int(count)
        if t["osm_id"] in SAPPHIRE:
            courts(m, p, main, levels, BASE)
        else:
            frontages(m, p, main, levels, eye, kind, colour)

    structure(m, p, h, t, near, skin=skin)


SAPPHIRE = {
    f"way/{k}"
    for k in (218460965, 218462038, 218462039, 218461147, 218458856, 218462091)
}


def courts(m, p, h, levels, base):
    """Shared white bays, recessed glass lines and blue rainscreen around the court."""
    from .district import edges

    step = h / levels
    for line in [p.exterior, *p.interiors]:
        for a, u, w in edges(line):
            f = drawing(m, a, u)
            panel(f, w / 2, base, w, h, 0, WHITE, "Cladding")
            if w < 2:
                continue
            count = max(1, round(w / 3.85))
            bay = w / count
            for j in range(count):
                x = (j + 0.5) * bay
                blue = count >= 4 and j == 1
                if blue:
                    panel(f, x, base, bay, h, 0.017, (95, 138, 167), "Cladding")
                for i in range(levels):
                    z = base + step * i
                    if i == 0 and base == BASE and w > 10:
                        panel(f, x, z, bay - 0.12, step - 0.12, 0.04, GLASS[0], "Glass")
                        m.group = "Cladding"
                        f.rect(x - bay * 0.5 + 0.14, z, 0.28, step, 0, 0.68, WHITE)
                    elif not blue and j % 3 == 0 and w > 5:
                        window(f, x, z + 0.14, bay * 0.72, step * 0.74, trim=DARK)
                        balcony(f, x, z, bay * 0.86)
                    else:
                        window(
                            f, x, z + step * 0.24, bay * 0.53, step * 0.46, trim=DARK
                        )
            m.group = "Cladding"
            f.rect(w / 2, base + h - 0.2, w, 0.2, 0, 0.31, WHITE)


def multiplex(m, p):
    """Twin halls and a lower spine measured on the 1 m surface grid."""
    import shapely as sh

    from .district import edges, polygons, sheet
    from .roofs import _pitch

    for lo, hi in [(-320, -290.7), (-284, -250)]:
        for hall in polygons(p.intersection(sh.box(lo, 65.3, hi, 120))):
            _pitch(
                m,
                hall,
                np.array([0.0, 1.0]),
                92.0,
                27.0,
                7.95,
                2.65,
                TILE,
                OCHRE,
                group="Roof_tiles",
            )
    sheet(m, p.intersection(sh.box(-290.7, 65.3, -284, 120)), BASE + 7.95, TILE)
    sheet(m, p.intersection(sh.box(-320, 60, -250, 65.3)), BASE + 8.85, TILE)
    panel(
        Face(m, -280.3, 65.3, 180), 7.8, BASE + 7.95, 15.6, 0.90, 0, TILE, "Roof_tiles"
    )
    for a, u, w in edges(p.exterior):
        f = drawing(m, a, u)
        top = 8.85 if min(a[1], (a + u * w)[1]) < 65 else 7.95
        panel(f, w / 2, BASE, w, top, 0, (182, 143, 104), "Masonry")
        for z in [1.15, 3.5, 5.8, 7.75]:
            panel(f, w / 2, BASE + z, w, 0.18, 0.038, (113, 83, 70))
        if min(a[1], (a + u * w)[1]) < 61 and w > 14:
            for j in range(10):
                panel(
                    f,
                    w * (j + 0.5) / 10,
                    BASE,
                    w / 10 - 0.07,
                    6.1,
                    0.07,
                    GLASS[j % 4],
                    "Glass",
                )
            m.group = "Joinery"
            f.rect(w / 2, BASE + 2.94, w + 1, 1.55, 0.08, 1.3, WHITE)
            for x in [w * 0.26, w * 0.74]:
                f.rect(x, BASE + 4.49, 0.63, 2.75, 0.13, 0.74, WHITE)
            for j in range(26):
                panel(
                    f,
                    w * (j + 0.5) / 26,
                    BASE + 6.2,
                    w / 26 - 0.032,
                    2.59,
                    0.06,
                    (44, 70, 74),
                    "Glass",
                )
            m.group = "Joinery"
            arc = [
                (w / 2 + 2.7 * math.cos(t), BASE + 6.2 + 2.51 * math.sin(t))
                for t in np.linspace(0, math.pi, 25)
            ]
            f.shape(arc, 0.12, 0.4, (34, 59, 69))
            for x, y in itertools.pairwise(arc):
                f.line(x, y, 0.55, 0.096, (138, 52, 42))
    return 10.6
