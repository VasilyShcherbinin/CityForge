"""Southampton apartment and student blocks. See studies/ocean-village/blocks.md."""

import numpy as np
import shapely as sh

from .streets import BASE, DARK, GLASS, RED, WHITE, drawing, panel

VANTAGE = "way/1351664650"
DUKE = "way/96995842"
MERCURY = "way/31119377"
CAPITAL = "way/48197564"
VITA = "way/31119357"
ALBION = "way/143034032"
CASTLE = "way/184117987"
OCEANA = "way/146620412"
AUSTEN = "way/391465009"
BELL = "way/677232918"
KIMBER = "way/185305606"
MAYFLOWER = {"way/290456444": 11, "way/290456445": 15, "way/290456446": 9}
HALLS = {
    KIMBER,
    MERCURY,
    CAPITAL,
    VITA,
    "way/185279843",
    "way/185281227",
    "way/185279842",
    "way/185305611",
    *MAYFLOWER,
}
PROFILES = {
    VANTAGE: "Vantage Tower",
    DUKE: "Duke’s Keep",
    MERCURY: "Mercury Point",
    CAPITAL: "Capital House",
    VITA: "Richmond House",
    ALBION: "Albion Towers",
    CASTLE: "Castle House",
    OCEANA: "Oceana Boulevard",
    AUSTEN: "Austen Heights",
    BELL: "Bell Street stepped block",
    KIMBER: "Kimber Halls",
    **{
        key: "Mayflower Halls " + letter
        for key, letter in zip(MAYFLOWER, "ABC", strict=True)
    },
}
IDS = set(PROFILES) | HALLS
COUNCIL = "https://www.southampton.gov.uk/moderngov/documents/"
SOURCES = {
    VANTAGE: COUNCIL
    + "s29983/16.148%20-%20CQ4b%20-%20Panel%20Report%20-%2012.07.16%20ed.pdf#page=5",
    DUKE: "https://www.keygrove.com/southampton-agents-get-together-at-dukes-keep-marketing-reception/",
    MERCURY: COUNCIL + "s78277/Mercury%20Point%20Panel%20report%20rev%201.pdf#page=3",
    CAPITAL: "https://www.apaconcreterepairs.co.uk/case-study/capital-house-southampton/",
    VITA: "https://www.vitastudent.com/en/cities/southampton/richmond-house/",
    ALBION: COUNCIL + "s28853/Report.pdf#page=2",
    CASTLE: "https://www.southampton.gov.uk/modernGov/Data/Cabinet/20060918/Agenda/ShowDocumentaspPKID1893.pdf#page=5",
    OCEANA: "https://www.southampton.gov.uk/media/xngbo1og/oxford_street_conservation_area_appraisal_af.pdf#page=33",
    AUSTEN: "https://www.lawtechgroup.co.uk/portfolio/centenary-quay-phase-three-principal-contractor-lawtech-group-ltd/",
    KIMBER: "https://www.solent.ac.uk/accommodation/find-a-home/kimber",
    **{
        key: "https://cdnc.heyzine.com/files/uploaded/v3/8525264c3e9ab9a37637691e742169e13d697f7b.pdf"
        for key in MAYFLOWER
    },
}


def matches(tags, p):
    kind = tags.get("building")
    return (
        tags.get("osm_id") in IDS
        or kind in {"apartments", "dormitory"}
        or (kind in {"residential", "college", "university"} and p.area >= 120)
    )


def _mercury(u, v):
    # Along the Duke Street frontage and back towards the courtyard.
    return (-396 - 0.914 * u + 0.405 * v, 471 + 0.405 * u + 0.914 * v)


def _butterfly(m):
    for a, b in [(-1, 9.5), (9.5, 20)]:
        m.put(
            [
                [*_mercury(u, v), BASE + 49.9 + 0.14 * abs(u - 9.5)]
                for u, v in ((a, -1), (a, 14), (b, 14), (b, -1))
            ],
            [[0, 1, 2], [0, 2, 3]],
            DARK,
        )


def _tiers(key, p, h, tags):
    # Nested plates in local BNG, from the first occupied floor up.
    if key == MERCURY:

        def wing(u, v):
            return p.intersection(
                sh.Polygon(
                    [_mercury(x, y) for x, y in ((-4, -4), (u, -4), (u, v), (-4, v))]
                )
            )

        return [
            (17.3, 5, p),
            (23.1, 2, wing(36, 45)),
            (26.4, 1, wing(20, 45)),
            (34.7, 3, wing(20, 23)),
            (49.9, 5, wing(19, 13)),
        ]
    if key == OCEANA:
        return [
            (17.7, 5, p),
            (26.8, 3, p.intersection(sh.box(-790, 215, -710, 270))),
            (32, 2, p.intersection(sh.box(-754, 228, -710, 270))),
            (39.7, 2, p.intersection(sh.box(-736, 240, -710, 270))),
        ]
    if key == DUKE:
        return [(10.2, 3, p), (50, 12, p.intersection(sh.box(-500, 544, 0, 700)))]
    if key == VITA:
        return [(25.1, 8, p), (40, 5, p.intersection(sh.box(-423, 400, 0, 500)))]
    if key == AUSTEN:
        return [
            (17, 5, p),
            (30, 4, p.intersection(sh.box(500, -100, 583, 0))),
            (38.6, 3, p.intersection(sh.box(500, -100, 565, 0))),
        ]
    if key == BELL:
        return [(16.4, 5, p), (44.9, 9, p.intersection(sh.box(-687, 600, -650, 660)))]
    if key == VANTAGE:
        # Lower light-clad shoulder at the east end.
        cap = p.intersection(
            sh.Polygon([(488, -100), (467, -60), (430, -60), (430, -110)])
        )
        return [(74, 23, p), (85, 4, cap)]
    if key == CAPITAL:
        return [(39.5, 13, p)]
    value = str(tags.get("building:levels", ""))
    levels = int(value) if value.isdecimal() else 0
    if levels and not tags.get("p90"):
        h = levels * 3.1
    n = {ALBION: 16, CASTLE: 12, KIMBER: 4, **MAYFLOWER}.get(key, levels)
    if not n or not 2.35 <= h / n <= 4.6:
        n = max(1, round(h / 3.15))
    return [(h, n, p)]


def _deck(f, x, z, w):
    m = f.assembly
    m.group = "Balconies"
    m.put(
        [
            f.pos(x + i * w, z, d)
            for i, d in [(-0.5, 0.92), (0.5, 0.92), (0.5, 0), (-0.5, 0)]
        ],
        [[0, 1, 2], [0, 2, 3]],
        WHITE,
    )
    panel(f, x, z - 0.13, w, 0.14, 0.92, WHITE)
    panel(f, x, z, w, 1, 0.9, (99, 135, 148), "Balustrades")
    panel(f, x, z + 1, w, 0.05, 0.92, DARK)


def build(m, p, h, tags, eye):
    from .district import edges, polygons, sheet

    key = tags["osm_id"]
    halls = key in HALLS or tags.get("building") == "dormitory"
    campus = tags.get("building") in {"university", "college"}
    quay = 450 < p.centroid.x < 675 and -360 < p.centroid.y < 40
    special = key in IDS
    bands = key in {DUKE, CAPITAL, CASTLE, VANTAGE} or campus
    stone = key in {DUKE, CAPITAL, CASTLE, VANTAGE, ALBION, OCEANA, VITA}
    wall = (
        WHITE
        if stone
        else (148, 158, 167)
        if key in MAYFLOWER
        else m.rng.choice([RED, (175, 104, 77), (185, 139, 93)])
    )
    tiers = _tiers(key, p, h, tags)
    bottom = 0
    for index, (top, n, plate) in enumerate(tiers):
        pitch = (top - bottom) / n
        m.group = "Roof_tiles"
        roof = (
            plate.difference(tiers[index + 1][2]) if index + 1 < len(tiers) else plate
        )
        sheet(m, roof, BASE + top, (94, 97, 98))
        for piece in polygons(plate):
            front = list(edges(piece.exterior))
            # Nearest usable entrance in the supplied street view.
            entry = min(
                (i for i, (a, u, w) in enumerate(front) if w > 3),
                key=lambda i: np.linalg.norm(
                    front[i][0] + front[i][1] * front[i][2] / 2 - eye
                ),
                default=None,
            )
            for ring in piece.interiors:
                front.extend(edges(ring))
            for i, (a, u, w) in enumerate(front):
                f = drawing(m, a, u)
                panel(
                    f,
                    w / 2,
                    BASE + bottom,
                    w,
                    top - bottom,
                    0,
                    wall,
                    "Cladding" if stone or key in MAYFLOWER else "Masonry",
                )
                if key == VANTAGE:
                    mid = a + u * w / 2
                    bronze = mid[0] < 473
                    finish = (186, 149, 107) if bronze else (222, 217, 210)
                    panel(
                        f,
                        w / 2,
                        BASE + bottom,
                        w,
                        top - bottom,
                        0.009,
                        finish,
                        "Cladding",
                    )
                elif key == MERCURY:
                    panel(
                        f,
                        w / 2,
                        BASE + bottom,
                        w,
                        top - bottom,
                        0.008,
                        (216, 219, 218),
                        "Cladding",
                    )
                    if bottom < 17.3:
                        panel(f, w / 2, BASE, w, 3.3, 0.011, DARK, "Cladding")
                        panel(
                            f,
                            w / 2,
                            BASE + 3.3,
                            w,
                            14,
                            0.011,
                            (207, 102, 58),
                            "Cladding",
                        )
                if w < 1.85:
                    continue
                panel(
                    f,
                    w / 2,
                    BASE + top - 0.24,
                    w,
                    0.24,
                    0.015,
                    DARK if stone else WHITE,
                    "Stonework",
                )
                if key == ALBION and abs(u[0]) > 0.7:
                    if w < 6:
                        panel(f, w / 2, BASE, w, top, 0.02, (172, 47, 64), "Cladding")
                    else:
                        for x in (0.072, 0.928):
                            panel(
                                f,
                                x * w,
                                BASE,
                                w * 0.144,
                                top,
                                0.02,
                                (172, 47, 64),
                                "Cladding",
                            )
                        for floor in range(1, n, 2):
                            panel(
                                f,
                                w / 2,
                                BASE + floor * pitch,
                                0.82,
                                pitch,
                                0.04,
                                GLASS[0],
                                "Glass",
                            )
                    continue
                bays = max(1, round(w / (2.95 if halls else 3.75)))
                dx = w / bays
                for j in range(bays):
                    x = (j + 0.5) * dx
                    accent = (key in MAYFLOWER or key in {MERCURY, VITA}) and j % 4 == 1
                    if key == ALBION:
                        northing = (a + u * x)[1]
                        if northing < 1088 or northing > 1142 or 1115 < northing < 1126:
                            panel(f, x, BASE, dx, top, 0.019, (172, 47, 64), "Cladding")
                    if key == MERCURY and w > 6:
                        accent = j in (0, bays - 1)
                    if accent:
                        panel(
                            f,
                            x,
                            BASE + bottom,
                            dx * 0.86,
                            top - bottom - 0.3,
                            0.018,
                            (52, 101, 136) if key in MAYFLOWER else (93, 92, 91),
                            "Cladding",
                        )
                    for level in range(n):
                        z = BASE + bottom + level * pitch
                        if not index and not level and i == entry and j == bays // 2:
                            panel(f, x, z, dx * 0.8, 2.45, 0.03, DARK)
                            panel(
                                f, x, z + 0.04, dx * 0.63, 2.16, 0.05, GLASS[1], "Glass"
                            )
                            panel(f, x, z, 0.06, 2.22, 0.065, WHITE)
                            continue
                        deck = (
                            (level or index)
                            and not (halls or campus or key in {DUKE, ALBION})
                            and (
                                key in {VANTAGE, CASTLE}
                                or ((quay or key == OCEANA) and j % 2 == 0)
                                or (w >= 9 and j % 4 == 1 and i == entry)
                            )
                        )
                        width = dx * (
                            0.94 if bands else 0.72 if deck else 0.49 if halls else 0.57
                        )
                        if key == VANTAGE:
                            deck = level + index > 0 and abs(u[0]) < 0.55
                            width = dx * (0.9 if deck else 0.44)
                            if not deck:
                                panel(
                                    f,
                                    x,
                                    z,
                                    dx * 0.49,
                                    pitch,
                                    0.017,
                                    (121, 105, 90) if bronze else (157, 161, 163),
                                    "Cladding",
                                )
                        elif key == MERCURY:
                            width = dx * (0.82 if accent else 0.39)
                        sill = pitch * (0.09 if deck else 0.25)
                        height = pitch * 0.81 - sill
                        if key == ALBION:
                            width = dx * 0.73
                            height = pitch * 0.41
                        if key == MERCURY and not accent:
                            height = min(height, 1.19)
                        if special or quay:
                            panel(
                                f,
                                x,
                                z + sill - 0.06,
                                width + 0.12,
                                height + 0.12,
                                0.025,
                                DARK if stone else WHITE,
                            )
                        panel(
                            f,
                            x,
                            z + sill,
                            width,
                            height,
                            0.04,
                            m.rng.choice(GLASS),
                            "Glass",
                        )
                        if (special or quay) and not (key == MERCURY and not accent):
                            panel(
                                f,
                                x,
                                z + sill,
                                0.074,
                                height,
                                0.06,
                                WHITE if not bands else DARK,
                            )
                        if deck:
                            _deck(
                                f,
                                x,
                                z + 0.17,
                                dx * 0.995 if key in {VANTAGE, CASTLE} else dx * 0.9,
                            )
        bottom = top
    if key == MERCURY:
        m.group = "Roof_tiles"
        _butterfly(m)
        return 51.37
    return bottom
