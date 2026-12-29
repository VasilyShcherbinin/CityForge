"""Individual outlying civic buildings, churches and public houses. See landmarks.md."""

from itertools import pairwise

import numpy as np

from cityforge.scene.details import ashlar, brass, dark, glass, slate, stone

from .streets import BLUE, RED, WHITE, drawing, panel, window
from .venues import _letters

NICHOLAS = "way/235660297"
MARK = "way/808901163"
PATRICK = "way/772944396"
MOSQUE = "way/98281103"
BANK = "way/184359514"
STATION = "way/143097883"
GRAPES = "way/183440543"
JOINERS = "way/190393815"
LONDON = "way/183445905"
STAR = "way/183446606"
CHAPEL = "way/185010580"
GREEN = (25, 78, 66)
# Eaves, roof rise, wall finish, compass direction towards entrance.
PLANS = {
    NICHOLAS: (7.8, 1.8, RED, (-0.18, -1)),
    MARK: (5.3, 3.7, stone, (0.46, 0.9)),
    PATRICK: (9.6, 3.6, (167, 142, 113), (-0.2, -1)),
    MOSQUE: (9.6, 0, (209, 175, 127), (-1, 0)),
    BANK: (4.6, 0, ashlar, (0, 1)),
    STATION: (7.55, 1.75, (215, 201, 179), (0.04, -1)),
    GRAPES: (12.2, 0, (186, 155, 98), (0.27, 1)),
    JOINERS: (6.9, 2.7, RED, (-1, 0)),
    LONDON: (7.94, 3.86, (183, 163, 137), (1, -0.32)),
    STAR: (9.9, 2.4, RED, (-0.3, -1)),
    CHAPEL: (6.2, 3, RED, (1, -0.12)),
}
IDS = set(PLANS)
PUBS = {
    GRAPES: ("THE GRAPES", dark),
    JOINERS: ("THE JOINERS", dark),
    LONDON: ("LONDON HOTEL", GREEN),
    STAR: ("WHITE STAR", BLUE),
    CHAPEL: ("CHAPEL ARMS", dark),
}


def _sign(f, text, w):
    extra = {
        "H": "0004 2024 0222",
        "P": "0004242202",
        "J": "0424200001",
        "S": "240402222000",
        "D": "00041423211000",
        "W": "0400122024",
        "M": "0004122420",
    }
    s = min(0.117, w / (3 * len(text) + 2))
    for i, c in enumerate(text):
        x = 3 * s * (i - (len(text) - 1) / 2)
        if c not in extra:
            _letters(f, c, x, 2.66, 0.28, s, brass)
        else:
            for stroke in extra[c].split():
                pts = [
                    (x + (int(a) - 1) * s, 2.66 + int(b) * s)
                    for a, b in zip(stroke[::2], stroke[1::2])
                ]
                for a, b in pairwise(pts):
                    f.line(a, b, 0.28, s * 0.42, brass)


def _pub(f, w, k, front):
    if k == JOINERS and front:
        _joiners(f, w)
        return
    text, c = PUBS[k]
    count = 3 if front and k == GRAPES else max(1, round(w / 3))
    bay = w / count
    rows = {GRAPES: 3, JOINERS: 1, CHAPEL: 1}.get(k, 2)
    for i in range(count):
        x = (i + 0.5) * bay - w / 2
        if k == LONDON:
            f.rect(x, 7.65, bay, 0.24, 0, 0.31, ashlar)
            if front:
                f.rect(x, 8.53, 1.78, 1.92, -1.2, 1.33, slate)
                window(f, x, 8.62, 1.31, 1.53, 0.15)
        for j in range(1 if k == LONDON else rows):
            z = 3.95 + j * 2.82
            if front and k == GRAPES and i == 1:
                panel(f, x, z, 1.3, 1.85, 0.04, (149, 118, 74))
                f.rect(x, z, 1.48, 0.11, 0, 0.16, ashlar)
            else:
                window(f, x, z, min(1.2, bay * 0.54), 1.65 if j < 2 else 1.26)
        if not front:
            window(f, x, 0.68, 1.18, 1.68)
            continue
        f.rect(x, 0, bay, 2.53, 0, 0.08, c)
        if k == GRAPES:
            f.rect(x, 0, bay, 2.48, 0.081, 0.019, (95, 44, 37))
        if i == count // 2:
            f.rect(x, 0, 1.34, 2.43, 0.08, 0.06, GREEN if k == CHAPEL else dark)
            for dx in (-0.3, 0.3):
                panel(f, x + dx, 1, 0.52, 1.22, 0.16, glass, "Glass")
                panel(f, x + dx, 0.23, 0.49, 0.58, 0.16, c)
        else:
            window(
                f,
                x,
                0.5,
                bay * 0.76,
                1.75,
                0.08,
                ashlar if k in (LONDON, CHAPEL) else c,
            )
        for side in (-1, 1):
            f.rect(x + side * (bay / 2 - 0.075), 0, 0.14, 2.6, 0.08, 0.15, c)
        if k == LONDON:
            f.rect(x - bay / 2 + 0.12, 3.3, 0.24, 4.4, 0, 0.21, ashlar)
            for z in (0.19, 0.38, 2.37):
                panel(f, x, z, bay, 0.038, 0.172, brass)
    if front and k == STAR:
        for x in (-w / 3, 0, w / 3):
            f.rect(x, 2.24, w / 3 - 0.24, 0.24, 0.12, 1.15, (225, 175, 59))
    if front:
        f.rect(0, 2.51, w, 0.77, 0, 0.23, c)
        for z in (2.47, 3.25):
            f.rect(0, z, w, 0.09, 0, 0.32, brass if k == LONDON else ashlar)
        _sign(f, text, w)
        if k == GRAPES:
            for x in (-w * 0.417, w * 0.417):
                panel(f, x, 0, 1.11, 2.42, 0.19, (99, 47, 38))
                panel(f, x, 1, 0.88, 1.24, 0.20, glass, "Glass")
            for x in (-w * 0.236, w * 0.236):
                window(f, x, 0.81, w * 0.215, 1.53, 0.21, (99, 47, 38))
                for dx in (-0.69, 0.69):
                    panel(f, x + dx, 0.87, 0.055, 1.53, 0.31, (99, 47, 38))
            for i in range(7):
                f.rect((i - 3) * 0.25, 4, 0.045, 1.07, 0.05, 0.08, dark)
            f.rect(0, 5, 1.7, 0.09, 0.05, 0.15, dark)


def _round_head(f, x, z, r, rise, trim, depth, colour, *, segments=15, alternate=None):
    """Fanlight and individual arch stones above a horizontal spring line."""

    def point(t, extra):
        return (x + (r + extra) * np.cos(t), z + (rise + extra) * np.sin(t))

    angles = np.linspace(0, np.pi, segments + 1)
    f.assembly.group = "Glass"
    f.shape([point(t, 0) for t in angles], 0.025, 0.045, glass)
    f.assembly.group = "Stonework"
    for i, (a, b) in enumerate(pairwise(angles)):
        out = trim * (1.3 if i == segments // 2 else 1)
        f.shape(
            [point(a, 0), point(a, out), point(b, out), point(b, 0)],
            0,
            depth,
            alternate if i % 2 and alternate else colour,
        )


def _joiners(f, w):
    """The two doorways flank a central noticeboard below a glazed fanlight."""
    m = f.assembly
    r = w * 0.245
    m.group = "Masonry"
    f.rect(0, 0, 2 * r, 0.93, 0, 0.19, RED)
    for side in (-1, 1):
        x = side * (w * 0.37)
        panel(f, x, 0, 1.17, 1.92, 0.035, (23, 21, 20))
        _round_head(
            f, x, 1.92, 0.57, 0.53, 0.17, 0.34, RED, alternate=ashlar, segments=7
        )
        for off in (r + 0.22, w / 2 - 0.22):
            pier = side * off
            m.group = "Masonry"
            f.rect(pier, 0, 0.44, 3.52, 0, 0.31, RED)
            m.group = "Stonework"
            for z, height, t in (
                (0.23, 0.16, 0.35),
                (1.11, 0.56, 0.36),
                (1.63, 0.13, 0.44),
                (1.83, 0.14, 0.38),
            ):
                f.rect(pier, z, 0.5, height, 0, t, ashlar)
        for dx in (-0.28, 0.28):
            f.rect(x + dx, 2.56, 0.13, 0.49, 0, 0.26, ashlar)
        f.rect(x, 3.03, 0.74, 0.12, 0, 0.31, ashlar)
    _round_head(f, 0, 2.01, r, 0.92, 0.27, 0.38, ashlar, alternate=RED)
    for x in np.linspace(-r * 0.91, r * 0.91, 11):
        f.rect(x, 2.01, 0.052, 0.92 * np.sqrt(1 - (x / r) ** 2), 0.073, 0.059, WHITE)
    f.rect(0, 2.39, 1.78 * r, 0.053, 0.08, 0.061, WHITE)
    m.group = "Joinery"
    f.rect(0, 0.93, 2 * r, 1.09, 0, 0.2, dark)
    for side in (-1, 1):
        f.rect(side * r / 2, 1.06, r - 0.19, 0.83, 0.2, 0.03, (122, 126, 124))
        for j in range(3):
            panel(
                f,
                side * r / 2 + (j - 1) * 0.48,
                1.14,
                0.41,
                0.6,
                0.236,
                (189, 176, 151),
            )
    m.group = "Stonework"
    for z, width, t in (
        (0.26, 2 * r + 0.22, 0.3),
        (0.87, 2 * r + 0.31, 0.37),
        (3.21, w, 0.41),
        (3.96, w, 0.49),
    ):
        f.rect(0, z, width, 0.13, 0, t, ashlar)
    f.rect(0, 3.34, w, 0.62, 0, 0.22, ashlar)
    f.rect(0, 3.34, 4.67, 0.62, 0.22, 0.054, dark)
    for sign in (-1, 1):
        for dx in (2.45, 2.91, 3.37, 3.77):
            f.rect(dx * sign, 3.36, 0.16, 0.59, 0.22, 0.12, WHITE)
    sign_face = drawing(m, f.origin[:2], f.axes[0, :2])
    sign_face.origin[2] = f.origin[2] + 0.76
    _sign(sign_face, "THE JOINERS", 4.67)
    for x in (-1.7, -0.61, 0.61, 1.7):
        m.group = "Masonry"
        for side in (-1, 1):
            f.rect(x + side * 0.5, 4.09, 0.15, 2.01, 0, 0.21, RED)
        window(f, x, 4.19, 0.78, 1.77, 0.01, WHITE)
        f.rect(x, 4.06, 0.98, 0.14, 0, 0.31, ashlar)
    for x in (-3.01, 3.01):
        panel(f, x, 4.11, 0.79, 1.35, 0.039, glass, "Glass")
        _round_head(f, x, 5.46, 0.4, 0.42, 0.16, 0.19, ashlar)
        f.rect(x, 4.13, 0.048, 1.69, 0.08, 0.061, WHITE)
        f.rect(x, 5.43, 0.81, 0.054, 0.08, 0.062, WHITE)
    m.group = "Stonework"
    f.rect(0, 6.05, 4.77, 0.66, 0, 0.22, ashlar)
    f.rect(0, 6.64, 4.88, 0.12, 0, 0.27, WHITE)
    # Project the street gable through the transverse roof.
    m.group = "Masonry"
    f.shape([(-2.52, 6.69), (2.52, 6.69), (0, 9.57)], -4.05, 4.11, RED)
    m.group = "Stonework"
    for z, width in ((7.13, 4.06), (7.91, 2.74), (8.63, 1.43)):
        f.rect(0, z, width, 0.115, 0.06, 0.09, ashlar)
    f.circle(0, 7.93, 0.39, 0.17, 0.17)
    for side in (-1, 1):
        f.line((side * 2.51, 6.7), (0, 9.54), 0.19, 0.16, ashlar)
        f.rect(side * 2.48, 4.06, 0.24, 2.98, 0, 0.29, RED)
        f.rect(side * 2.48, 6.74, 0.34, 0.15, 0, 0.33, ashlar)
    # Stack on the south return, behind the street gable.
    m.group = "Masonry"
    f.rect(w / 2 - 0.24, 6.3, 0.93, 4.06, -4.62, 1.09, RED)
    for z in (9.87, 10.31):
        f.rect(w / 2 - 0.24, z, 1.09, 0.15, -4.7, 1.25, dark)
    f.rect(w / 2 - 0.24, 10.46, 0.38, 0.27, -4.25, 0.36, RED)


def _bank(f, w):
    for x in (-w * 0.267, w * 0.267):
        window(f, x, 0.85, 1.33, 2.17)
        f.rect(x, 3, 1.74, 0.19, 0, 0.23, WHITE)
        for dx in (-1.04, 1.04):
            centre = f.pos(x + dx, 0.2, 0.02)
            f.assembly.drum(
                *centre[:2], 0.225, centre[2], 0.18, centre[2] + 3.19, WHITE, 12
            )
            for z in (0.15, 3.28):
                f.rect(x + dx, z, 0.56, 0.22, 0, 0.34, WHITE)
        for dx in np.linspace(-1.26, 1.26, 9):
            f.rect(x + dx, 4.18, 0.12, 0.49, 0, 0.16, WHITE)
    f.rect(0, 0, 1.51, 2.86, 0, 0.07, dark)
    for i in range(3):
        for x in (-0.33, 0.33):
            panel(f, x, 0.2 + 0.86 * i, 0.53, 0.7, 0.08, (70, 58, 48))
    f.shape([(-1.15, 2.85), (1.15, 2.85), (0, 3.43)], 0, 0.32, WHITE)
    for z in (3.53, 4.1, 4.52):
        f.rect(0, z, w + 0.12, 0.15, 0, 0.36, WHITE)
    f.rect(0, 4.25, 3.18, 0.8, 0, 0.23, ashlar)


def _station(f, w, front):
    n = max(1, round(w / 3.5))
    for i in range(n):
        x = ((i + 0.5) / n - 0.5) * w
        window(f, x, 4.33, 1.32, 1.86)
        f.rect(x, 6.24, 1.54, 0.16, 0, 0.22, WHITE)
        if front and i == n // 2:
            panel(f, x, 0, 1.52, 2.9, 0.07, dark)
        else:
            window(f, x, 0.77, 1.44, 2.13)
        f.rect(x, 2.83, 0.24, 0.35, 0, 0.21, WHITE)
    for z in (0.27, 3.65, 7.28):
        f.rect(0, z, w, 0.17, 0, 0.31, WHITE)
    for x in np.arange(0.34, w, 0.96):
        f.rect(x - w / 2, 7, 0.13, 0.28, 0, 0.4, WHITE)
    for side in (-1, 1):
        for j in range(17):
            width = 0.49 if j % 2 else 0.33
            f.rect(side * (w - width) / 2, 0.42 * j, width, 0.38, 0, 0.09, WHITE)
    if front:
        f.rect(0, 3.25, w * 0.89, 0.2, 0, 1.92, slate)
        for x in (-w * 0.4, w * 0.4):
            f.rect(x, 0, 0.12, 3.25, 1.67, 0.12, GREEN)
            f.line((x, 2.53), (x - np.sign(x) * 0.65, 3.26), 1.71, 0.11, GREEN)


def _cross(f, x, z, size, d, color):
    f.rect(x, z, size * 0.085, size, d, 0.17, color)
    f.rect(x, z + size * 0.62, size * 0.6, size * 0.08, d, 0.17, color)


def _light(f, x, z, w, h):
    """Shallow pointed opening, with two planar layers for distant elevations."""
    for trim, depth, color, group in (
        (0.115, 0.043, ashlar, "Stonework"),
        (0, 0.06, glass, "Glass"),
    ):
        a = w / 2 + trim
        top = z + h + trim
        points = [
            (-a, z),
            (a, z),
            (a, top - 1.65 * a),
            (0.82 * a, top - 0.95 * a),
            (0, top),
            (-0.82 * a, top - 0.95 * a),
            (-a, top - 1.65 * a),
        ]
        f.assembly.group = group
        f.assembly.put(
            [f.pos(x + dx, y, depth) for dx, y in points],
            [[0, i, i + 1] for i in range(1, 6)],
            color,
        )
    panel(f, x, z, 0.046, h - 0.06, 0.073, ashlar)
    panel(f, x, z + 0.56 * h, w, 0.055, 0.073, ashlar)


def _church(f, w, k, front):
    m = f.assembly
    if k == NICHOLAS and front:
        x = -w / 2 + 1.57
        f.rect(x, 0, 3, 19.66, -4.42, 4.53, RED)
        panel(f, x, 14.5, 0.64, 4, 0.14, ashlar)
        panel(f, x, 14.6, 0.45, 3.8, 0.16, dark)
        f.rect(x, 19.55, 3.13, 0.15, -4.51, 4.76, slate)
        panel(f, 1.46, 2.5, 3.54, 4.07, 0.11, glass, "Glass")
        for dx in np.arange(-1.5, 1.6, 0.5):
            f.rect(1.46 + dx, 2.5, 0.105, 4.05, 0.12, 0.13, ashlar)
        for t in np.arange(10):
            a, b = np.pi * t / 10, np.pi * (t + 1) / 10
            f.line(
                (1.46 + 1.85 * np.cos(a), 6.5 + 0.8 * np.sin(a)),
                (1.46 + 1.85 * np.cos(b), 6.5 + 0.8 * np.sin(b)),
                0.25,
                0.14,
                WHITE,
            )
        _cross(f, 1.46, 7.52, 1.28, 0.14, WHITE)
        f.rect(1.46, 0, 2.65, 2.5, 0, 0.12, dark)
        f.rect(1.46, 2.36, 3.54, 0.14, 0, 0.4, ashlar)
    elif k == PATRICK and front:
        buff = PLANS[k][2]
        f.rect(0, 0, 7.45, 14.94, -4.12, 4.23, buff)
        for side in (-1, 1):
            x, y, z = f.pos(side * 3.69, 0, -0.54)
            m.drum(x, y, 0.91, z, 0.91, z + 14.7, buff)
        window(f, 0, 4.6, 3.61, 6.38, 0.14, ashlar)
        for x in (-0.92, 0.92):
            panel(f, x, 4.66, 0.095, 6.38, 0.23, WHITE)
        for z in np.arange(5.4, 10.9, 0.8):
            panel(f, 0, z, 3.61, 0.075, 0.24, WHITE)
        for x in (-1.79, 1.79):
            f.rect(x, 0, 0.42, 3.67, 1.3, 0.24, WHITE)
        f.rect(0, 3.25, 4, 0.42, 1.3, 0.24, WHITE)
        _cross(f, 0, 11.5, 2.6, 0.14, ashlar)
        f.rect(0, 0, 5.24, 4.05, 0, 1.29, buff)
        panel(f, 0, 0, 3.17, 3.28, 1.32, dark)
        for x in np.arange(-3.5, 3.6, 0.7):
            f.rect(x, 14.84, 0.32, 0.27, 0, 0.26, buff)
    elif k == PATRICK and f.axes[1, 1] > 0.95:
        _cross(f, 0, 1, 8, 0.03, (137, 61, 39))
    else:
        n = max(1, round(w / 3.6))
        for i in range(n):
            x = ((i + 0.5) / n - 0.5) * w
            if k == MARK:
                _light(f, x, 1.18, 1.34, 3.43)
                f.rect(x - w / (2 * n) + 0.21, 0, 0.42, 4.55, 0, 0.48, stone)
            elif k == MOSQUE:
                for z in (0.96, 5.23):
                    panel(f, x, z - 0.16, 2.48, 2.78, 0.022, (137, 78, 57))
                    window(f, x, z, 2.01, 2.35, 0.04)
                    panel(f, x, z, 0.068, 2.35, 0.12, WHITE)
                f.rect(x - w / (2 * n) + 0.16, 0, 0.32, 9.6, 0, 0.13, (95, 73, 63))
                f.rect(x, 4.57, w / n, 0.28, 0, 0.12, (95, 73, 63))
                if front and i == n // 2:
                    f.portal(x, 0, 2.65, 4.36)
            elif k == PATRICK:
                panel(f, x, 1.4, 1.86, 7.53, 0.03, (132, 112, 91))
                window(f, x, 2, 0.9, 6.51, 0.045, ashlar)
            else:
                window(f, x, 2.63, 0.93, 4.06)


def _nave(m, base):
    # Four bays on the NW-SE nave, leaving the lower polygonal sanctuary visible.
    axis = np.array([0.863, -0.505])
    side = np.array([axis[1], -axis[0]])
    for sign in (1, -1):
        f = drawing(m, np.array([849.4, -265.9]) + sign * 4.1 * side, axis * sign)
        f.origin[2] = base
        m.group = "Stonework"

        for x in (-7.5, -2.5, 2.5, 7.5):
            for dx in (-0.55, 0.55):
                _light(f, x + dx, 8.17, 0.72, 1.68)
    f = drawing(m, np.array([849.4, -265.9]) + 10 * axis, -side)
    f.origin[2] = base
    m.group = "Stonework"
    f.rect(0, 5.26, 8.2, 4.99, -20, 20, stone)
    m.group = "Roof_tiles"
    f.shape([(-4.23, 10.24), (4.23, 10.24), (0, 14.5)], -20, 20, slate)
    return 14.5


def build(m, p, h, tags, eye):
    from .district import BASE, QUAD, edges, sheet, surface
    from .roofs import _pitch

    k = tags["osm_id"]
    eave, rise, wall, direction = PLANS[k]
    sides = list(edges(p.exterior))

    def score(edge):
        _a, u, w = edge
        return w * max(0, np.dot(direction, [u[1], -u[0]])) ** 4

    best = max(sides, key=score)
    for edge in sides:
        a, u, w = edge
        m.group = "Walls"
        m.put(surface(a, u, w, BASE, eave), QUAD, wall)
        if w < 2.85:
            continue
        f = drawing(m, a + u * w / 2, u)
        f.origin[2] = BASE
        front = edge is best
        if k in PUBS:
            _pub(f, w, k, front or (k in (CHAPEL, LONDON) and f.axes[1, 1] < -0.83))
        elif k == BANK:
            if front:
                _bank(f, w)
        elif k == STATION:
            _station(f, w, front)
        else:
            _church(f, w, k, front)
    m.group = "Roof_tiles"
    rect = p.minimum_rotated_rectangle
    a, u, length = max(edges(rect.exterior), key=lambda edge: edge[2])
    center = np.array(rect.centroid.coords[0])
    axis = np.array([-u[1], u[0]])
    width = rect.area / (2 * length)
    if k == JOINERS:
        import shapely as sh

        from .district import polygons

        a, u, w = best
        inward = np.array([-u[1], u[0]])
        # Limit the cross-pitch to the front range. The venue behind is lower.
        box = sh.Polygon(
            [
                a + u * x + inward * y
                for x, y in ((-1, -1), (w + 1, -1), (w + 1, 8.1), (-1, 8.1))
            ]
        )
        for piece in polygons(p.intersection(box)):
            _pitch(
                m,
                piece,
                inward,
                inward @ a + 4.05,
                4.05,
                eave,
                rise,
                slate,
                wall,
                "Roof_tiles",
            )
        sheet(m, p.difference(box), BASE + eave, slate)
        return 10.73
    if k == LONDON:
        xy = np.asarray(rect.exterior.coords[:-1])
        m.loft(
            [(*v, BASE + eave) for v in xy],
            [(*(center + 0.72 * (v - center)), BASE + 11.8) for v in xy],
            slate,
        )
    elif k == STATION:
        for offset in (-5.4, 5.4):
            x, y = center + offset * u
            m.block(
                x - 0.65, x + 0.65, y - 0.41, y + 0.41, BASE + 8, BASE + 10.62, WHITE
            )
            m.block(
                x - 0.76,
                x + 0.76,
                y - 0.49,
                y + 0.49,
                BASE + 10.56,
                BASE + 10.75,
                slate,
            )
            for dx in (-0.4, 0, 0.4):
                m.drum(x + dx, y, 0.124, BASE + 10.75, 0.124, BASE + 11.12, dark)

        def ring(x, y, z):
            return [
                (*(center + i * x * u + j * y * axis), BASE + z)
                for i in (-1, 1)
                for j in (-1, 1)
            ]

        m.loft(
            ring(length / 2 + 0.31, width + 0.31, eave),
            ring(length / 2 - width, 0.1, eave + rise),
            slate,
        )
    elif rise:
        _pitch(
            m,
            p,
            axis,
            axis @ center,
            width,
            eave,
            rise,
            (137, 81, 55) if k in (CHAPEL, PATRICK) else slate,
            wall,
            "Roof_tiles",
        )
    else:
        sheet(m, p, BASE + eave, slate)
    if k == MOSQUE:
        # Centre of high cells of the dome on the SE side, in local BNG metres.
        for (r, z), (r2, z2) in pairwise(
            [
                (5.2, 9.6),
                (5.2, 12),
                (5, 13.8),
                (4.3, 15.3),
                (3.3, 16.6),
                (1.9, 17.65),
                (0.26, 18.1),
            ]
        ):
            m.drum(-650, 1539, r, BASE + z, r2, BASE + z2, (63, 135, 111), 24)
        m.drum(-650, 1539, 0.16, BASE + 18.1, 0.05, BASE + 19, brass)
        return 19.0
    if k == MARK:
        return _nave(m, BASE)
    return {STATION: 11.12, NICHOLAS: 19.7, PATRICK: 15.11, BANK: 5.05}.get(
        k, eave + rise
    )
