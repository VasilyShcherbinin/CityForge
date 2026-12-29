"""Commercial front elevations observed in photos/shop-check.json."""

import math

from .district import BASE, edges, sheet
from .streets import DARK, WHITE, drawing, panel, window

POUND, RUSH, BURGER, CAFE, HALL, TAVERN, KING, OXFORD = [
    "way/" + str(i)
    for i in (
        153481042,
        153481051,
        162608556,
        162608558,
        183492586,
        190393756,
        185317826,
        183447688,
    )
]
BRICK = (130, 82, 61)
INK = (32, 35, 44)
GOLD = (167, 126, 80)
GREEN = (41, 78, 72)
# Finish, fascia, upper rows and observed front directions (degrees from east).
PLANS = {
    POUND: (BRICK, (16, 115, 138), 2, {-87: 10}),
    RUSH: (WHITE, (26, 41, 70), 1, {-97: 9, -179: 1}),
    BURGER: ((111, 67, 51), (169, 34, 39), 2, {0: 3, 89: 1}),
    CAFE: (BRICK, (105, 31, 46), 1, {15: 2}),
    HALL: (DARK, INK, 1, {171: 8}),
    TAVERN: (WHITE, INK, 1, {6: 2, -40: 1, 55: 1}),
    KING: ((238, 224, 195), GREEN, 1, {-82: 6, -10: 1, 52: 5}),
    OXFORD: (GOLD, (89, 65, 45), 1, {-152: 3, -59: 3, 145: 1}),
}
IDS = set(PLANS)


def _arches(f, x, w, z, c):
    for i in range(10):
        a = math.pi * i / 10
        b = a + math.pi / 10
        f.line(
            (x + w * math.cos(a), z + w * math.sin(a)),
            (x + w * math.cos(b), z + w * math.sin(b)),
            0.17,
            0.092,
            c,
        )


def build(m, p, h, tags, eye):
    k = tags["osm_id"]
    wall, sign, rows, directions = PLANS[k]
    for ring in (p.exterior, *p.interiors):
        for a, u, w in edges(ring):
            f = drawing(m, a, u)
            panel(
                f,
                w / 2,
                BASE,
                w,
                h,
                0,
                wall,
                "Masonry" if wall in (GOLD, BRICK, PLANS[BURGER][0]) else "Cladding",
            )
            angle = math.degrees(math.atan2(-u[0], u[1]))
            bays = next(
                (
                    n
                    for d, n in directions.items()
                    if abs((angle - d + 180) % 360 - 180) < 5
                ),
                0,
            )
            if not bays or w < 1.75 or ring != p.exterior:
                continue
            mid = w / 2
            cornice = GOLD if k == OXFORD else WHITE
            panel(f, mid, BASE + h - 0.23, w, 0.21, 0.08, cornice)
            split = BASE + (h * 0.50 if k in (KING, OXFORD) else 3.85)
            step = (BASE + h - split) / rows
            for i in range(bays):
                x = (i + 0.5) * w / bays
                for j in range(rows):
                    width = w / bays * (0.92 if k in (RUSH, HALL) else 0.46)
                    window(
                        f,
                        x,
                        split + step * (j + 0.19),
                        min(width, 2.85),
                        step * 0.59,
                        trim=DARK if k == RUSH else WHITE,
                    )
            if k in (KING, OXFORD):
                f.rect(mid, split - 0.15, w, 0.23, 0, 0.26, cornice)
                if bays == 1:
                    panel(f, mid, BASE, w * 0.68, 3.15, 0.08, INK)
                    for side in (-1, 1):
                        f.rect(
                            mid + side * w * 0.39,
                            BASE,
                            0.32,
                            split - BASE,
                            0,
                            0.36,
                            cornice,
                        )
                    if k == KING:
                        _arches(f, mid, w * 0.32, BASE + 3.1, GREEN)
                else:
                    for i in range(bays):
                        x = (i + 0.5) * w / bays
                        window(f, x, BASE + 0.91, 1.22, split - BASE - 1.79, trim=sign)
                        if k == KING:
                            _arches(f, x, 0.64, split - 0.77, WHITE)
                continue
            if k == HALL:
                panel(f, mid, BASE, w, 2.6, 0.02, (163, 139, 99))
                panel(f, mid, BASE + 2.6, w, 1.6, 0.045, INK)
                for i in range(19):
                    panel(f, (i + 0.5) * w / 19, BASE + 2.6, 0.052, 1.6, 0.06, DARK)
                panel(f, mid, BASE, 3.2, 2.59, 0.07, INK)
                panel(f, mid, BASE + 2.49, 5.4, 2, 0.15, WHITE)
                panel(f, mid, BASE + 2.61, 5.11, 1.75, 0.17, INK)
                continue
            count = 4 if k == TAVERN and bays == 2 else max(1, round(w / 1.65))
            panel(f, mid, BASE, w, 3.15, 0.02, GREEN if k == TAVERN else DARK)
            for i in range(count):
                x = (i + 0.5) * w / count
                if k == TAVERN:
                    panel(
                        f, x, BASE + 0.51, w / count * 0.68, 1.64, 0.08, (159, 156, 152)
                    )
                    _arches(f, x, w / count * 0.34, BASE + 2.16, WHITE)
                else:
                    panel(
                        f,
                        x,
                        BASE + 0.13,
                        w / count - 0.11,
                        2.72,
                        0.063,
                        (38, 57, 67),
                        "Glass",
                    )
            panel(f, mid, BASE + 2.97, w, 0.84, 0.115, sign)
            if k == POUND:
                panel(f, mid, BASE + 2.96, w, 0.09, 0.13, (239, 194, 51))
            if k == CAFE:
                f.rect(mid, BASE + 2.61, w, 0.29, 0, 1.15, sign)
                panel(f, mid, BASE + 2.63, w, 0.064, 1.16, WHITE)
    m.group = "Roofs"
    sheet(m, p, BASE + h, DARK)
    return h
