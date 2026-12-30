"""Street-level corrections from the ten-sector photo audit."""

import itertools

import numpy as np

from .district import BASE, QUAD, edges, sheet, surface
from .roofs import _pitch
from .streets import DARK, GLASS, RED, WHITE, drawing, panel, window
from .venues import _letters

CHAPEL = "way/760026636"
BEESTONS = "way/760501791"
SHOPS = {
    "way/815018153": ("SOUTHERN AQUATICS", (13, 85, 146), (215, 213, 203), 1),
    "way/815054449": ("FLAME GRILL", (46, 38, 48), (222, 186, 102), 3),
    "way/815054450": ("SUBLIME TANNING", (176, 34, 42), WHITE, 2),
    "way/815018164": ("SUPERDRUG", (73, 58, 55), WHITE, 4),
    "way/814982177": ("OLAFS TUN", (29, 32, 34), (217, 207, 183), 1),
}
IDS = set(SHOPS) | {CHAPEL, BEESTONS}


def lettering(f, text, x, z, d, size, color):
    extra = {
        "H": "0004 2024 0222",
        "P": "0004242202",
        "S": "240402222000",
        "D": "00041423211000",
        "M": "0004122420",
        "U": "04002024",
        "Q": "0004242000 1120",
        "Y": "041224 1210",
    }
    f.assembly.group = "Joinery"
    for i, ch in enumerate(text):
        a = x + size * 3 * (i - (len(text) - 1) / 2)
        if ch not in extra:
            _letters(f, ch, a, z, d, size, color)
            continue
        for stroke in extra[ch].split():
            pts = [
                (a + size * (int(u) - 1), z + size * int(v))
                for u, v in zip(stroke[::2], stroke[1::2])
            ]
            for start, end in itertools.pairwise(pts):
                f.line(start, end, d, size * 0.36, color)


def reception(m, a, u, w, h):
    # Kingsland (west) and Itchen (east) elevations. Main entrance on Itchen side.
    east = u[1] > 0
    f = drawing(m, a, u)
    for x in np.arange(3, w - 1, 7):
        panel(f, x, BASE, 5.86, 4.05, 0.24, (142, 70, 50), "Masonry")
        for dx in [-0.77, 0.77]:
            panel(f, x + dx, BASE, 1.39, 2.46, 0.27, (174, 43, 37))
            panel(f, x + dx, BASE + 1.1, 0.3, 0.07, 0.31, WHITE)
    span = min(w * 0.65, 64 if east else 40)
    left = (w - span) / 2
    m.group = "Cladding"
    f.rect(w / 2, BASE, span, h, 0.33, 0.10, (183, 189, 192))
    for dx in [-1, 1]:
        x = w / 2 + dx * span * 0.41
        panel(f, x, BASE, span * 0.04, h * 0.71, 0.47, RED, "Masonry")
    width = span * 0.74
    count = round(width / 2)
    for i in range(count):
        x = w / 2 + width * ((i + 0.5) / count - 0.5)
        panel(
            f,
            x,
            BASE + 0.15,
            width / count - 0.07,
            h * 0.72,
            0.49,
            GLASS[i % 4],
            "Glass",
        )
        m.group = "Joinery"
        f.rect(x - width / count / 2, BASE + 0.12, 0.075, h * 0.72, 0.47, 0.12, WHITE)
    for z in np.arange(2.85, h * 0.72, 2.38):
        panel(f, w / 2, BASE + z, width, 0.085, 0.56, WHITE)
    for x in np.linspace(left + 0.1, left + span - 0.1, 9):
        m.group = "Joinery"
        f.rect(x, BASE, 0.21, h * 0.74, 0.52, 0.23, WHITE)
    if east:
        lettering(
            f,
            "SOUTHAMPTON FOOTBALL CLUB",
            w / 2,
            BASE + h * 0.85,
            0.6,
            0.38,
            (173, 34, 38),
        )
        lettering(f, "ST MARYS STADIUM", w / 2, BASE + h * 0.755, 0.6, 0.29, DARK)


def threshold(f, w, h, ground, datum):
    if ground is None:
        return 0.0
    pts = np.asarray([f.pos(x, 0, 0.23)[:2] for x in np.linspace(0.3, w - 0.3, 13)])
    rise = float(np.percentile(ground(pts), 85)) - datum
    if rise < 0.38 or h - rise < 2.10:
        return 0.0
    return round(rise + 0.04, 2)


def shop(m, p, key, h, eye, ground, datum, tags):
    name, trim, wall, count = SHOPS[key]

    def facing(side):
        a, u, w = side
        n = np.array([u[1], -u[0]])
        return n @ ((eye - a - u * w / 2) / max(1, np.linalg.norm(eye - a - u * w / 2)))

    sides = list(edges(p.exterior))
    front = max([s for s in sides if s[2] > 3], key=facing)
    for side in sides:
        a, u, w = side
        f = drawing(m, a, u)
        panel(f, w / 2, BASE, w, h, 0, wall, "Cladding")
        if side is not front:
            if w > 5 and facing(side) > 0.3:
                for x in np.arange(1.6, w - 0.7, 3.3):
                    window(f, x, BASE + h * 0.62, 1.08, 1.35)
            continue
        shift = threshold(f, w, h, ground, datum)
        tags["street_lift"] = shift
        z = BASE + shift
        free = h - shift
        low = (
            min(3.85, free - 0.18)
            if name.startswith("SOUTHERN")
            else min(free * 0.56, 3.84)
        )
        panel(f, w / 2, z, w, low, 0.04, trim)
        panel(f, w / 2, z + 0.26, w - 0.35, low * 0.67, 0.06, GLASS[0], "Glass")
        for x in np.arange(0.14, w, 1.35):
            panel(f, x, z, 0.08, low * 0.76, 0.09, WHITE)
        dx = w * 0.22
        panel(f, dx, z, 1.31, 0.74 * low, 0.12, trim)
        panel(f, dx, z + 0.13, 1.06, 0.67 * low, 0.14, GLASS[1], "Glass")
        m.group = "Joinery"
        f.rect(w / 2, z + low * 0.76, w, low * 0.24, 0.08, 0.17, trim)
        lettering(
            f,
            name,
            w / 2,
            z + low * 0.81,
            0.29,
            min(0.15, w / (3.45 * len(name))),
            (255, 207, 67) if name.startswith("SOUTHERN") else WHITE,
        )
        if name.startswith("SOUTHERN"):
            continue
        span = w / count
        for i in range(count):
            x = (i + 0.5) * span
            wh = min(1.95, free - low - 0.52)
            if wh < 0.35:
                continue
            if name == "SUPERDRUG":
                panel(f, x, z + low + 0.19, 1.22, wh, 0.05, (191, 184, 167))
                panel(f, x, z + low + 0.19, 1.08, wh - 0.10, 0.07, WHITE)
            else:
                window(f, x, z + low + 0.26, min(span * 0.6, 1.55), wh)
        m.group = "Joinery"
        f.rect(w / 2, BASE + h - 0.14, w, 0.15, 0, 0.21, DARK)
    m.group = "Roofs"
    sheet(m, p, BASE + h, DARK)


def lancet(f, x, z, w, h, fill):
    for margin, d, c, group in [
        (0, 0.04, WHITE, "Stonework"),
        (0.14, 0.065, fill, "Glass"),
    ]:
        r = w / 2 - margin
        top = z + h - margin
        f.assembly.group = group
        f.assembly.put(
            [
                f.pos(x + dx, y, d)
                for dx, y in [
                    (-r, z + margin),
                    (r, z + margin),
                    (r, top - r),
                    (0.72 * r, top - 0.5 * r),
                    (0, top),
                    (-0.72 * r, top - 0.5 * r),
                    (-r, top - r),
                ]
            ],
            [[0, i, i + 1] for i in range(1, 6)],
            c,
        )
    panel(f, x, z + 0.15, 0.045, h - 0.34, 0.09, WHITE)


def chapel(m, p):
    buff = (162, 132, 89)
    # Northeast-facing gable on the high western nave. The east hall is lower.
    for a, u, w in edges(p.exterior):
        m.group = "Masonry"
        m.put(surface(a, u, w, BASE, 4.55), QUAD, buff)
    m.group = "Roofs"
    sheet(m, p, BASE + 4.55, DARK)
    a, u, w = max(edges(p.exterior), key=lambda s: -(s[0][0] + s[1][0] * s[2] / 2))
    w = 9.85
    a = a + u * w + 16.6 * np.array([-u[1], u[0]])
    f = drawing(m, a, -u)
    # Keep horizontal roof and walls on the lower wings. Bring side fills to ground.
    for d in (0.04, -16.6):
        m.group = "Masonry"
        m.put(
            [
                f.pos(x, BASE + z, d)
                for x, z in [(0, 0), (w, 0), (w, 7.65), (w / 2, 10.42), (0, 7.65)]
            ],
            [[0, 1, 2], [0, 2, 3], [0, 3, 4]],
            buff,
        )
    for x in (0, w):
        m.group = "Masonry"
        m.put(
            [
                f.pos(x, BASE + z, d)
                for z, d in [(0, 0), (0, -16.6), (7.65, -16.6), (7.65, 0)]
            ],
            QUAD,
            buff,
        )
        m.group = "Roof_tiles"
        m.put(
            [
                f.pos(xx, BASE + zz, d)
                for xx, zz, d in [
                    (x, 7.65, 0),
                    (w / 2, 10.42, 0),
                    (w / 2, 10.42, -16.6),
                    (x, 7.65, -16.6),
                ]
            ],
            QUAD,
            DARK,
        )
        m.group = "Stonework"
        f.line((x, BASE + 7.65), (w / 2, BASE + 10.42), 0.09, 0.18, WHITE)
        f.rect(x, BASE, 0.46, 7.68, -0.21, 0.46, buff)
        lancet(f, 1.86 if x == 0 else w - 1.86, BASE + 0.92, 1.28, 5.7, DARK)
        side = drawing(m, f.pos(x, 0, 0)[:2], f.axes[1, :2] * -1)
        if x == 0:
            side = drawing(m, f.pos(x, 0, -16.6)[:2], f.axes[1, :2])
        for j in range(5):
            lancet(side, 1.65 + j * 3.32, BASE + 1, 1.43, 5.38, DARK)
    lancet(f, w / 2, BASE, 2.12, 3.6, (166, 161, 150))
    lancet(f, w / 2, BASE + 4.12, 2.03, 3.89, DARK)
    for dx in [-0.32, 0.32]:
        panel(f, w / 2 + dx, BASE + 4.2, 0.09, 3.28, 0.1, WHITE)
    m.group = "Stonework"
    f.rect(w / 2, BASE + 9.65, 0.29, 2.56, -0.14, 0.34, WHITE)
    f.rect(w / 2, BASE + 11.58, 0.94, 0.16, -0.14, 0.34, WHITE)
    return 12.21


def beestons(m, p, h):
    # Three projecting window faces around the stepped front.
    eave = 5.65
    for a, u, w in edges(p.exterior):
        f = drawing(m, a, u)
        m.group = "Masonry"
        m.put(surface(a, u, w, BASE, eave), QUAD, RED)
        if u[1] > 0.4 and w > 1:
            if w > 5:
                for x in (w * 0.19, w * 0.79):
                    for z in [0.53, 3.27] if x < w / 2 else [0.53]:
                        m.group = "Stonework"
                        f.rect(x, BASE + z - 0.15, 2.07, 1.99, 0, 0.44, WHITE)
                        window(f, x, BASE + z, 1.56, 1.46, 0.44)
                panel(f, w / 2, BASE, 1.28, 2.78, 0.09, WHITE)
                panel(f, w / 2, BASE + 0.08, 1.04, 2.2, 0.12, DARK)
                panel(f, w / 2, BASE + 2.32, 1.75, 0.38, 0.26, (105, 44, 47))
                lettering(f, "BEESTONS", w / 2, BASE + 2.38, 0.3, 0.06, WHITE)
                for x in [w * 0.44, w * 0.76]:
                    window(f, x, BASE + 3.31, 0.9, 1.52)
            elif w > 1.5:
                for z in [0.55, 3.28]:
                    window(f, w / 2, BASE + z, w * 0.61, 1.54)
        m.group = "Joinery"
        f.rect(w / 2, BASE + eave - 0.12, w, 0.15, 0, 0.17, DARK)
    axis = np.array([0.306, 0.952])
    v = np.asarray(p.exterior.coords) @ axis
    _pitch(
        m,
        p,
        axis,
        (min(v) + max(v)) / 2,
        np.ptp(v) / 2,
        eave,
        1.32,
        (86, 75, 71),
        RED,
        group="Roof_tiles",
    )
    return eave + 1.32
