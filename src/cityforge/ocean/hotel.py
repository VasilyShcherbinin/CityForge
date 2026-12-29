"""Ocean Village Harbour Hotel exterior, see studies/ocean-village/hotel.md."""

from math import ceil, cos, pi, sin

import numpy as np
import trimesh

from cityforge.scene.details import Assembly, Face

WHITE = (236, 238, 234)
PEARL = (195, 206, 210)
STEEL = (115, 132, 145)
FRAME = (53, 65, 76)
DARK = (34, 47, 58)
GLAZING = (64, 92, 111)
REFLECTIONS = (90, 120, 138)
DECK = (192, 171, 139)
CURTAIN = (220, 213, 191)


def _perimeter(a, b, w, r, z):
    """Rounded rectangular plan at height z, half-width w."""
    for k, (x, y) in enumerate(
        ((b - r, w - r), (a + r, w - r), (a + r, -w + r), (b - r, -w + r))
    ):
        for j in range(6):
            t = (k + j / 5) * pi / 2
            yield (x + r * cos(t), y + r * sin(t), z)


def _plate(m, a, b, w, r, z, top, color):
    m.loft(_perimeter(a, b, w, r, z), _perimeter(a, b, w, r, top), color)


def _guard(m, a, b, w, z):
    # Keep the view through the glass open. Only model the cap and stanchions.
    loop = list(_perimeter(a, b, w, 1.8, z + 1.04))
    for p, q in zip(loop, loop[1:] + loop[:1]):
        m.beam(p, q, 0.064, STEEL)
        length = np.linalg.norm(np.subtract(p, q))
        for x, y, _ in np.linspace(p, q, ceil(length / 2.4), endpoint=False):
            m.box((x, y, z + 0.52), (0.049, 0.049, 1.04), FRAME)


def _storey(m, a, b, w, z, top, level):
    m.group = "Hotel_glazing"
    _plate(m, a, b, w, 0.74, z, top, GLAZING if level else FRAME)
    # Tall panes over the function room. Regular guest room bays above it.
    for side in (-1, 1):
        y = side * (w + 0.055)
        bays = ceil((b - a - 2) / 3.9)
        span = (b - a - 2) / bays
        for j in range(bays):
            x = a + 1 + j * span
            full_glass = level in (0, 5) or (level == 1 and x > 30)
            if not full_glass:
                m.block(
                    x,
                    x + (0.18 if level >= 2 else 0.54),
                    y - 0.092,
                    y + 0.092,
                    z,
                    top,
                    PEARL if level >= 2 else FRAME,
                )
                # Occasional blinds sit behind the narrow white pier.
                if (j + 2 * level) % 3 == 0:
                    m.block(
                        x + (0.23 if level >= 2 else 0.57),
                        x + (0.50 if level >= 2 else 0.95),
                        y - 0.033,
                        y + 0.033,
                        z + 0.1,
                        top - 0.1,
                        CURTAIN,
                    )
            if j % 3 == level % 3:
                m.block(
                    x + span * 0.54,
                    x + span - 0.06,
                    y - 0.024,
                    y + 0.024,
                    z + 0.12,
                    top - 0.09,
                    REFLECTIONS,
                )
            for dx in (0, span * 0.52):
                m.box(
                    (x + dx, y + side * 0.09, (z + top) / 2),
                    (0.05 if level >= 2 else 0.066, 0.10, top - z),
                    FRAME,
                )
        if level == 1:
            m.box(
                ((a + b) / 2, y + side * 0.12, z + 3.15),
                (b - a - 1.2, 0.18, 0.24),
                FRAME,
            )
        if 2 <= level <= 4:
            for x in np.linspace(a + 1, b - 1, bays + 1):
                m.box(
                    (x, side * (w + 0.58), z + 0.66), (0.048, 1.09, 1.32), REFLECTIONS
                )
    for end, sign in ((b, 1), (a, -1)):
        for j, y in enumerate(np.linspace(1 - w, w - 1, 12)):
            m.box((end + sign * 0.06, y, (z + top) / 2), (0.12, 0.058, top - z), FRAME)
            if j % 3 == 1 and j < 11:
                m.box(
                    (end + sign * 0.021, y + 0.49, (z + top) / 2),
                    (0.045, 0.82, top - z - 0.23),
                    REFLECTIONS,
                )
        if level == 1:
            m.box((end + sign * 0.1, 0, z + 3.15), (0.15, w * 2 - 1.45, 0.19), FRAME)


def _terrace(m, x, z):
    m.group = "Hotel_terraces"
    for y in (-7.2, -3.6, 0, 3.6, 7.2):
        m.box((x, y, z + 0.31), (0.52, 0.52, 0.62), FRAME)
        m.box((x, y, z + 0.67), (0.94, 1.16, 0.11), DECK)
        for side in (-1, 1):
            m.box((x, y + side * 1.03, z + 0.26), (0.86, 0.69, 0.52), DARK)
            m.box((x, y + side * 1.31, z + 0.65), (0.86, 0.13, 0.36), FRAME)
            m.box((x, y + side * 1.01, z + 0.54), (0.79, 0.49, 0.12), CURTAIN)


def _stairs(m):
    # Two open stairs on opposite elevations, rising towards the land end.
    m.group = "Hotel_stairs"
    for x, y, z, run, n in ((34, 9.55, 10.9, 17, 62), (29, -9.55, 4.2, -7, 24)):
        for i in range(n):
            m.box(
                (x - run * (i + 0.5) / n, y, z * (i + 0.5) / n),
                (run / n, 1.98, z / n),
                PEARL,
            )
        for offset in (-0.95, 0.95):
            for h, t, c in ((0.23, 1.04, WHITE), (0.82, 0.085, STEEL)):
                m.beam(
                    (x, y + offset, h + 0.34),
                    (x - run, y + offset, z + h - 0.34),
                    t,
                    c,
                    0.14,
                )
        m.box((x - run - np.sign(run), y, z - 0.23), (2, 2, 0.46), WHITE)


def _roof(m):
    m.group = "Hotel_sun_deck"
    # Louvered pergola on the lower roof, with a sweeping return of the
    # white coping up to the plant enclosure.
    for y in (-5, 5):
        for x in (-45, -39, -33, -27):
            m.box((x, y, 22.06), (0.15, 0.15, 3.12), WHITE)
        m.box((-36, y, 23.56), (18.2, 0.22, 0.24), WHITE)
    for x in np.linspace(-45, -27, 33):
        m.box((x, 0, 23.68), (0.27, 10.2, 0.16), WHITE)
    for x in (-43, -38, -32, -28):
        _terrace(m, x, 20.54)
        m.group = "Hotel_sun_deck"
        for side in (-1, 1):
            m.box((x, side * 9.5, 20.84), (4.8, 0.72, 0.6), FRAME)
            m.box((x, side * 9.5, 21.34), (4.7, 0.66, 0.41), (74, 105, 71))
    # Follow the white deck edge through a continuous S-shaped fascia.
    # Its outer face clears the sun-deck screen and laps over the upper slab.
    m.group = "Hotel_strakes"
    for side in (-1, 1):
        edge = Face(m, 0, side * 10.83, 180 if side > 0 else 0)
        curve = []
        for t in np.linspace(0, 1, 41):
            lift = t**3 * (10 + t * (-15 + 6 * t))
            curve.append((-side * (-30.5 + 15 * t), 20.5 + 3.4 * lift))
        for bottom, top, depth, color in [
            (-0.68, -0.54, 0.02, FRAME),
            (-0.54, 0.0, 0.075, WHITE),
        ]:
            section = [(x, z + bottom) for x, z in curve] + [
                (x, z + top) for x, z in reversed(curve)
            ]
            edge.shape(section, -0.83, 0.83 + depth, color)
    m.group = "Hotel_plant"
    m.box((-1, 0, 23.98), (35.4, 17.9, 0.22), STEEL)
    for y in (-7.2, 7.2):
        m.box((-0.5, y, 24.27), (32, 1.05, 0.48), PEARL)
        for x in (-16, -4, 6, 14):
            m.box((x, y * 0.68, 24.27), (1.03, 4.7, 0.47), PEARL)
    for x in (-13, -7, 0):
        m.box((x, 0, 24.35), (4.5, 6, 0.53), DECK)
        m.box((x, 0, 24.67), (3.8, 1.2, 0.14), GLAZING)
    for x in (6, 9, 12, 15):
        for y in (-4, -1.4, 1.4, 4):
            m.box((x, y, 24.49), (2.4, 1.9, 0.82), PEARL)
            m.drum(x, y, 0.68, 24.9, 0.68, 25, FRAME, 12)


def build(length: float, width: float, height: float) -> trimesh.Scene:
    """Y-up scene in metres, centred in plan. Bow +X, basin −Z, base Y=0."""
    size = np.array([length, height, width], dtype=float)
    if not np.isfinite(size).all() or min(size) <= 0:
        raise ValueError("expected positive finite hotel dimensions")
    m = Assembly()
    # Landward edge, seaward edge, half-width, elevation at top of slab.
    levels = [
        (-49, 50, 10.54, 4.2),
        (-50, 43, 11, 10.9),
        (-50, 34, 11, 14.1),
        (-50, 29, 11, 17.3),
        (-49, 24, 11, 20.5),
        (-19, 19, 10.5, 23.9),
    ]
    z = 0
    for i, (a, b, w, top) in enumerate(levels):
        start, end, half = (a + 1.55, b - 1.65, w - 1.7)
        if i == 0:
            end = 41.2
        if i <= 1:
            half = 8.08
        _storey(m, start, end, half, z, top - 0.61, i)
        m.group = "Hotel_strakes"
        if i == 0:
            # The first balcony projects only at the bow, leaving the
            # external stairs clear of the double-height glazed room.
            _plate(m, start, 37, 8.27, 1, top - 0.67, top, FRAME)
            a = 35
        _plate(m, a + 0.13, b - 0.13, w - 0.13, 2, top - 0.7, top - 0.52, FRAME)
        _plate(m, a, b, w, 2, top - 0.54, top, WHITE)
        _plate(
            m,
            a + 0.22,
            b - 0.22,
            w - 0.22,
            1.84,
            top,
            top + 0.04,
            DECK if i < 5 else STEEL,
        )
        if i < 5:
            _guard(m, a + 0.23, b - 0.23, w - 0.23, top + 0.04)
            _terrace(m, (b + levels[i + 1][1]) / 2, top + 0.04)
        z = top
    _stairs(m)
    _roof(m)
    scene = m.scene()
    scene.apply_transform(np.diag([*(size / [100, 25, 22]), 1]))
    return scene
