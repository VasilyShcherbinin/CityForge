"""Facade studies of Southampton hotels, shops and transport buildings."""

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
IDS = set(PALETTE)


def build(m, p, h, tags, eye):
    from .district import edges, sheet

    k = tags["osm_id"]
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
        n = {IBIS: 5, INN: 8, HANOVER: 4, COURT: 7, STATION: 5}[k]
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
        if k == COURT and w > 30:
            m.group = "Stonework"
            f.rect(w * 0.81, BASE + h, 4, 4, -4, 4, CONCRETE)
            peak = max(peak, h + 4)
        if w < 3:
            continue
        bays = max(1, round(w / (1.65 if k in (COURT, STATION) else 3.35)))
        dx = w / bays
        for level in range(n):
            z = BASE + level * pitch
            shop = level == 0 and k != COURT
            ribbon = k in (HANOVER, COURT, STATION) or shop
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
            if k == COURT and level in (3, 5) and w > 5:
                m.group = "Stonework"
                f.rect(mid, z, w, 0.23, 0, 1.42, wall)
                f.rect(mid, z, w, 1, 1.28, 0.14, wall)
                for j in range(1, bays, 3):
                    f.rect(dx * j, z, 0.14, pitch, 0, 1.37, wall)
            if k == HANOVER and level in (2, 3) and w > 15 and abs(u[0]) > 0.8:
                m.group = "Masonry"
                x = w * (0.33 if level == 2 else 0.68)
                f.rect(x, z, w * 0.34, 0.19, 0, 1.36, CONCRETE)
                f.rect(x, z + 0.19, w * 0.34, 0.93, 1.15, 0.21, wall)
    return peak
