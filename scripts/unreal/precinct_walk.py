"""The Watermark amphitheatre, dry splash pad and southern rain garden in ENU metres."""

import itertools
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh

DECK = 6.48
INSET = -1134.5
FIRST, LAST = 726, 785
STONE = (169, 166, 158)
BRIGHT = (194, 192, 185)
IRON = (72, 72, 68)
STEEL = (174, 178, 174)
GRID = Path("unreal/CityForge/Content/CityForge/SurveyGrove04/ground.bin")


@lru_cache
def grid():
    return np.fromfile(GRID, "<f4", offset=4120 * 6880).reshape(259, 431)


def paving(x, y):
    """Follow the two terrain facets and existing SurveyAreas paving lift."""
    u, v = (2240 + x) / 8, (1600 - y) / 8
    i, j = int(u), int(v)
    u, v = u - i, v - j
    h = grid()
    return 0.039 + float(
        (1 - max(u, v)) * h[j, i]
        + min(u, v) * h[j + 1, i + 1]
        + max(u - v, 0) * h[j, i + 1]
        + max(v - u, 0) * h[j + 1, i]
    )


def riser(y):
    # The upper edge bows around the arena, returning towards the restaurants.
    return (
        -1125.5
        + 1.38 * math.sin((y - FIRST) * math.pi / 30)
        - 1.42 * math.sin((y - FIRST) * math.pi / 59)
    )


def landing(y):
    return -1114.1 + 1.0 * math.sin((y - FIRST) * math.pi / 20) - max(y - 778, 0) * 0.41


def step(i, y):
    return riser(y) + (landing(y) - riser(y)) * i / 16


def elevation(i):
    return DECK - 0.158 * i


def rod(m, p, q, r, tint=STEEL):
    a, b = np.array(p), np.array(q)
    axis = (b - a) / np.linalg.norm(b - a)
    u = np.cross(axis, [0, 1, 0])
    u = u * (r / np.linalg.norm(u))
    v = np.cross(axis, u)
    t = np.arange(9) * math.pi / 4
    ring = np.outer(np.cos(t), u) + np.outer(np.sin(t), v)
    for left, right in itertools.pairwise(ring):
        m.poly([a + left, a + right, b + right, b + left], tint, "paint")
    m.poly((a + ring[:8])[::-1], tint, "paint")
    m.poly(b + ring[:8], tint, "paint")


def stairs(m, rng):
    # Coarse seating terraces flank two double-pitch stair runs. Every pair
    # of short steps meets the corresponding timber-free seating riser.
    for y in range(FIRST, LAST):
        stride = 1 if 751 <= y < 758 or 773 <= y < 779 else 2
        for i in range(0, 16, stride):
            a, b = step(i, y), step(i, y + 1)
            c, d = step(i + stride, y), step(i + stride, y + 1)
            h = elevation(i)
            k = elevation(i + stride) if i + stride < 16 else 3.46
            top = np.array(STONE) * rng.uniform(0.95, 1.04)
            if i == 0:
                # Small warm grey granite flags on the upper walk.
                for j in range(7):
                    u = j / 7
                    v = (j + 1) / 7
                    m.poly(
                        [
                            (INSET + (a - INSET) * u, y, h),
                            (INSET + (a - INSET) * v, y, h),
                            (INSET + (b - INSET) * v, y + 1, h),
                            (INSET + (b - INSET) * u, y + 1, h),
                        ],
                        np.array(BRIGHT) * rng.uniform(0.87, 0.98),
                        "plain",
                    )
            m.poly(
                [(a, y, h), (c - 0.056, y, h), (d - 0.056, y + 1, h), (b, y + 1, h)],
                top,
                "plain",
            )
            m.poly(
                [(c - 0.056, y, h), (c, y, h), (d, y + 1, h), (d - 0.056, y + 1, h)],
                BRIGHT,
                "plain",
            )
            m.poly(
                [(c, y, k), (d, y + 1, k), (d, y + 1, h), (c, y, h)],
                top * 0.82,
                "plain",
            )
            # Intermediate half-risers meet the adjacent seating risers.
            if stride == 1 and i % 2 == 1:
                for side, Y in ((-1, y), (1, y + 1)):
                    if Y in (751, 758, 773, 779):
                        p = [
                            (step(i, Y), Y, h),
                            (step(i + 1, Y), Y, h),
                            (step(i + 1, Y), Y, h + 0.158),
                            (step(i, Y), Y, h + 0.158),
                        ]
                        m.poly(p if side > 0 else p[::-1], STONE, "plain")
            if y == LAST - 1:
                m.poly(
                    [(b, LAST, h), (d, LAST, h), (d, LAST, 3.5), (b, LAST, 3.5)],
                    STONE,
                    "plain",
                )
                if i == 0:
                    m.poly(
                        [
                            (INSET, LAST, h),
                            (b, LAST, h),
                            (b, LAST, 3.5),
                            (INSET, LAST, 3.5),
                        ],
                        STONE,
                        "plain",
                    )
    # Continuous stainless handrails on the stair lines.
    for y in (751.22, 754.5, 757.78, 773.22, 776, 778.78):

        def at(i, y=y):
            return [step(i, y), y, elevation(i) + 0.995]

        for i in range(0, 17, 4):
            x, _, z = at(i)
            base = elevation(i) - 0.04
            if i == 16:
                base = 3.52
            rod(m, [x, y, base], at(i), 0.026)
            m.box(x, y, base + 0.041, 0.138, 0.138, 0.018, IRON, "paint")
        for i in (0, 16):
            x, _, z = at(i)
            rod(m, at(i), [x + (0.39 if i else -0.39), y, z], 0.037)
        rod(m, at(0), at(16), 0.037)
    # Radial turn. The outer arc terminates the broad seating tiers.
    delta = landing(FIRST) - riser(FIRST)

    def point(q, t, h):
        return (
            riser(FIRST) + delta * q * math.cos(t),
            FIRST + delta * q * math.sin(t),
            h,
        )

    for i in range(8):
        h = elevation(i * 2)
        k = elevation(i * 2 + 2) if i < 7 else 3.5
        inner, outer = i / 8, (i + 1) / 8
        for j in range(24):
            t0, t1 = (
                -math.pi / 2 + j * math.pi / 48,
                -math.pi / 2 + (j + 1) * math.pi / 48,
            )
            pts = [point(inner, t0, h), point(outer, t0, h), point(outer, t1, h)]
            if i:
                pts.append(point(inner, t1, h))
            m.poly(pts, np.array(STONE) * rng.uniform(0.94, 1.04), "plain")
            m.poly(
                [
                    point(outer, t0, k),
                    point(outer, t1, k),
                    point(outer, t1, h),
                    point(outer, t0, h),
                ],
                np.array(STONE) * 0.84,
                "plain",
            )
        a, b = FIRST - delta * inner, FIRST - delta * outer
        x = riser(FIRST)
        m.poly([(INSET, b, h), (x, b, h), (x, a, h), (INSET, a, h)], STONE, "plain")
        m.poly(
            [(INSET, b, k), (x, b, k), (x, b, h), (INSET, b, h)],
            np.array(STONE) * 0.86,
            "plain",
        )
        m.poly(
            [(INSET, b, h), (INSET, a, h), (INSET, a, 3.48), (INSET, b, 3.48)],
            STONE,
            "plain",
        )


def fountain(m, rng):
    # The nozzles sit flush in warm granite setts when the water is off.
    x0, y0 = -1109.1, 760.0

    def mark(t, r, z=0.012):
        x, y = x0 + r * math.cos(t), y0 + 2.24 * r * math.sin(t)
        return (x, y, paving(x, y) + z)

    palette = np.array(
        [
            [152, 132, 105],
            [171, 146, 112],
            [118, 113, 102],
            [134, 129, 122],
            [142, 129, 111],
            [124, 126, 128],
            [166, 151, 130],
        ]
    )
    for j in range(25):
        ri, ro = 0.155 * j, 0.155 * (j + 1)
        n = 11 + 9 * j
        phi = rng.uniform(0, math.tau)
        for i in range(n):
            t, u = phi + i * math.tau / n, phi + (i + 1) * math.tau / n
            stone = [mark(t, ri), mark(t, ro), mark(u, ro)]
            if j:
                stone.append(mark(u, ri))
            col = palette[rng.integers(len(palette))]
            m.poly(stone, col if j < 24 else (130, 124, 111), "plain")
    for j in range(-2, 3):
        for i in range(-1, 2):
            if abs(j) == 2 and i != 0:
                continue
            x, y = x0 + i * 2.15, y0 + j * 3.34
            z = paving(x, y)
            for radius, h, color in (
                (0.138, 0.025, IRON),
                (0.111, 0.031, STEEL),
                (0.058, 0.037, (70, 68, 65)),
                (0.029, 0.041, (159, 136, 82)),
            ):
                m.poly(
                    [
                        (x + radius * math.cos(t), y + radius * math.sin(t), z + h)
                        for t in np.arange(12) * math.pi / 6
                    ],
                    color,
                    "paint",
                )


def garden(t):
    # The long asymmetric swale winds past the seat pads and turns towards the steps.
    y = 691 + 23 * t
    width = 1.25 + 0.55 * math.sin(25 * t - 0.5)
    x = (
        -1125.3
        + 7.35 * t
        - 2.0 * math.sin(t * math.pi)
        + 0.82 * math.cos(6 * math.pi * t)
    )
    return x - width, x + width, y


def pad(m, x, y, z):
    old = []
    for r, h, tint in [
        (0.19, 0.015, IRON),
        (0.254, 0.04, BRIGHT),
        (0.252, 0.083, (205, 198, 180)),
    ]:
        ring = [
            (x + r * math.cos(t), y + r * math.sin(t), z + h)
            for t in np.arange(16) * math.pi / 8
        ]
        if h == 0.083:
            m.poly(ring, tint, "plain")
        else:
            m.poly(ring[::-1], tint, "plain")
        if h > 0.015:
            for j in range(16):
                m.poly([old[j - 1], old[j], ring[j], ring[j - 1]], tint, "plain")
        old = ring


def flowers(m, rng, x, y, z):
    for _ in range(7):
        a = rng.uniform(-math.pi, math.pi)
        r = rng.uniform(0.03, 0.23)
        h = rng.uniform(0.12, 0.57)
        side = rng.uniform(0.011, 0.035) * np.array([-math.sin(a), math.cos(a), 0])
        d = np.array([r * math.cos(a), r * math.sin(a), h])
        p = np.array([x, y, z])
        q = p + d * [0.61, 0.61, 0.77]
        colour = rng.choice(
            [
                [103, 114, 52],
                [127, 132, 70],
                [72, 93, 46],
                [108, 124, 62],
                [79, 111, 58],
                [153, 139, 83],
            ]
        )
        m.poly([p - side, p + side, q + side * 0.62, q - side * 0.62], colour, "plain")
        m.poly([q - side * 0.62, q + side * 0.62, p + d], colour, "plain")
    if rng.random() < 0.16:
        top = z + rng.uniform(0.43, 0.86)
        m.box(x, y, z, 0.011, 0.011, top - z, (69, 75, 33), "plain")
        for j in range(6):
            r = 0.044 - j * 0.004
            m.poly(
                [
                    (x - r, y, top + j * 0.028),
                    (x + r, y, top + j * 0.028),
                    (x, y, top + j * 0.028 + 0.069),
                ],
                (141, 60 + j * 6, 94 + j * 5),
                "plain",
            )
            m.poly(
                [
                    (x, y - r, top + j * 0.028),
                    (x, y + r, top + j * 0.028),
                    (x, y, top + j * 0.028 + 0.069),
                ],
                (151, 62 + j * 6, 104 + j * 5),
                "plain",
            )


def birch(m, rng, x, y, z):
    # Young, narrow trees in front of the perimeter walk. Short white-bark
    # stems split before the loose fan of yellow-green autumn leaves.
    h = rng.uniform(4.3, 6.1)
    foot = np.array([x, y, z])
    top = foot + np.array([0.12, 0.04, h])
    stem = (170, 162, 138)
    rod(m, foot, top, 0.048, stem)
    for i in range(16):
        angle = i * 2.4
        t = i / 16
        p = foot + (top - foot) * (0.33 + 0.58 * t)
        d = np.array([math.cos(angle), math.sin(angle), rng.uniform(0.45, 1.3)])
        q = p + d * [1.03 - 0.52 * t, 1.03 - 0.52 * t, 1.0]
        rod(m, p, q, 0.017, (100, 84, 64))
        for j in range(3):
            a = p + (q - p) * (0.46 + 0.23 * j)
            b = a + 0.29 * rng.normal(size=3) + [0, 0, 0.42]
            rod(m, a, b, 0.007, (98, 86, 69))
            for k in range(14):
                loc = a + (b - a) * rng.uniform(0.1, 1) + rng.normal(0, 0.08, 3)
                theta = rng.uniform(0, math.tau)
                along = 0.119 * np.array(
                    [math.cos(theta), math.sin(theta), rng.uniform(-0.63, 0.44)]
                )
                across = 0.059 * np.array(
                    [-math.sin(theta), math.cos(theta), rng.uniform(-0.47, 0.66)]
                )
                col = rng.choice(
                    [
                        [151, 140, 63],
                        [103, 120, 43],
                        [113, 108, 54],
                        [141, 151, 72],
                        [179, 143, 48],
                        [164, 131, 38],
                        [120, 137, 51],
                    ]
                )
                m.poly(
                    [
                        loc,
                        loc + along * 0.54 + across,
                        loc + along,
                        loc + along * 0.54 - across,
                    ],
                    col,
                    "plain",
                )


def swale(m, rng):
    def section(t):
        a, b, y = garden(t)
        return [(u, y, paving(u, y)) for u in [a - 0.21, a, b, b + 0.21]]

    for i in range(148):
        p = section(i / 148)
        q = section((i + 1) / 148)
        for j in range(3):

            def face(u, v, w):
                return (*u[v][:2], u[v][2] + w)

            h = 0.079 if j == 1 else 0.388
            tint = (
                (73, 55, 40) if j == 1 else np.array(BRIGHT) * rng.uniform(0.93, 1.03)
            )
            m.poly(
                [face(p, j, h), face(p, j + 1, h), face(q, j + 1, h), face(q, j, h)],
                tint,
                "plain",
            )
            if j == 1:
                for _ in range(7):
                    a, b, y = garden((i + rng.random()) / 148)
                    x = rng.uniform(a + 0.04, b - 0.04)
                    flowers(m, rng, x, y, paving(x, y) + 0.064)
            else:
                for idx in (j, j + 1):
                    m.poly(
                        [
                            face(p, idx, -0.03),
                            face(q, idx, -0.03),
                            face(q, idx, h),
                            face(p, idx, h),
                        ],
                        STONE,
                        "plain",
                    )
            if i in [0, 147]:
                edge = p if i == 0 else q
                m.poly(
                    [
                        face(edge, j, -0.04),
                        face(edge, j + 1, -0.04),
                        face(edge, j + 1, h),
                        face(edge, j, h),
                    ],
                    STONE,
                    "plain",
                )
    for side, t, n in [
        (1, 0.11, 5),
        (0, 0.34, 6),
        (1, 0.46, 5),
        (1, 0.69, 4),
        (0, 0.765, 6),
    ]:
        for i in range(n):
            a, b, y = garden(t)
            x = a - 0.105 if side == 0 else b + 0.105
            pad(m, x, y, paving(x, y) + 0.382)
            t += 0.575 / (
                23
                * math.sqrt(
                    1 + (((garden(t + 0.002)[side] - garden(t)[side]) / 0.046) ** 2)
                )
            )
    for t in (0.135, 0.385, 0.634, 0.889):
        a, b, y = garden(t)
        birch(m, rng, (a + b) / 2, y, paving((a + b) / 2, y))
    # Raised square drainage covers mark the walk past the planting.
    for t in (0.188, 0.45, 0.722):
        a, b, y = garden(t)
        x = b + 0.72
        z = paving(x, y)
        m.box(x, y, z + 0.021, 0.34, 0.68, 0.016, IRON, "paint")
        for j in range(12):
            m.box(
                x, y - 0.301 + j * 0.055, z + 0.037, 0.31, 0.022, 0.009, STEEL, "paint"
            )


def directory(m):
    from centre_export import letters

    x, y = -1129.0, 770.75
    # Double-sided orientation blade on the upper landing.
    m.box(x, y, DECK, 0.19, 1.14, 2.54, (58, 61, 62), "paint")
    for sign in (-1, 1):
        m.angles.append((sign * math.pi / 2, x, y))
        for i, text in enumerate(
            ("WESTQUAY", "THE TERRACE", "CINEMA", "DINING", "ESPLANADE")
        ):
            h = DECK + 2.27 - i * 0.364
            letters(m, text, 1.32, h, 0.13 if i else 0.173, 0.111)
            m.box(0, -0.104, h - 0.149, 1, 0.011, 0.015, (168, 144, 95), "paint")
        m.angles.pop()


def obstacles():
    arc = [
        (
            riser(FIRST) + (landing(FIRST) - riser(FIRST)) * math.cos(t),
            FIRST + (landing(FIRST) - riser(FIRST)) * math.sin(t),
        )
        for t in np.linspace(-math.pi / 2, 0, 25)
    ]
    stair = sh.Polygon(
        [
            (INSET, arc[0][1]),
            *arc,
            *[(landing(y), y) for y in range(FIRST + 1, LAST + 1)],
            (INSET, LAST),
        ]
    )
    lines = [garden(t) for t in np.linspace(0, 1, 149)]
    bed = sh.Polygon(
        [(a - 0.21, y) for a, b, y in lines]
        + [(b + 0.21, y) for a, b, y in lines[::-1]]
    )
    return [
        stair,
        bed,
        sh.box(-1098.42, 724, -1096.45, 744),
        sh.Polygon([rim(t) for t in np.linspace(0, math.tau, 65)[:-1]]),
    ]


def build(m):
    rng = np.random.default_rng(465660339)
    stairs(m, rng)
    fountain(m, rng)
    swale(m, rng)
    directory(m)
    walls(m, rng)
    rainbed(m, rng)


def walls(m, rng):
    # Outer face of the existing 1.8 m wall from OSM 27341209. The breaks
    # match centre.public_space, including the shallow semicircular tower.
    pts = np.array(
        [
            (-1095.46, 723.35),
            (-1094.52, 725.30),
            (-1095.02, 740.74),
            (-1095.23, 747.28),
            (-1097.82, 747.31),
            (-1099.23, 748.15),
            (-1100.12, 749.46),
            (-1100.61, 750.80),
            (-1100.20, 752.35),
            (-1099.33, 753.63),
            (-1097.34, 754.52),
            (-1095.71, 754.43),
            (-1102.04, 786.10),
        ]
    )
    for i, (a, b) in enumerate(itertools.pairwise(pts)):
        w = np.linalg.norm(b - a)
        theta = math.atan2(*(b - a)[::-1])
        m.angles.append((theta, *a))
        drum = 3 <= i <= 10
        heights = [
            12.94,
            13.46,
            13.24,
            8.92,
            8.98,
            9.27,
            9.28,
            9.28,
            9.24,
            9.05,
            9.03,
            12.02,
        ]
        high = heights[i]
        # The coloured outer skins have eased edges, leaving narrow recessed
        # joints against the older continuous masonry.
        z = 3.86
        while z < high - 0.09:
            h = min(rng.uniform(0.196, 0.313), high - z)
            x = 0
            while x < w - 0.04:
                length = min(w - x, rng.uniform(0.26, 0.69))
                if x + length > w - 0.13:
                    length = w - x
                tone = rng.choice(
                    [
                        [147, 137, 117],
                        [164, 155, 137],
                        [183, 172, 151],
                        [151, 144, 128],
                        [167, 161, 146],
                        [142, 132, 121],
                    ]
                )
                tone = (
                    tone
                    * rng.uniform(0.9, 1.09)
                    * np.interp(z, [3.86, 7, 13], [0.74, 1, 0.94])
                )
                front = rng.uniform(0.92, 0.957)
                skin = np.array(
                    [
                        [x + 0.02, front, z + 0.013],
                        [x + 0.02, front, z + h - 0.018],
                        [x + length - 0.017, front, z + h - 0.012],
                        [x + length - 0.021, front, z + 0.017],
                    ]
                )
                rear = np.array(
                    [
                        [x + 0.004, 0.895, z + 0.003],
                        [x + 0.004, 0.895, z + h - 0.002],
                        [x + length - 0.003, 0.895, z + h - 0.003],
                        [x + length - 0.003, 0.895, z + 0.002],
                    ]
                )
                m.poly(skin, tone, "stone")
                for k in range(4):
                    m.poly(
                        [skin[k - 1], rear[k - 1], rear[k], skin[k]],
                        tone * 0.91,
                        "stone",
                    )
                x += length
            z += h
        if drum:
            for x in np.arange(0.35, w, 0.72):
                m.box(x, 0.992, 8.48, 0.265, 0.32, 0.35, (165, 154, 130), "plain")
                m.box(x, 1.043, 8.83, 0.356, 0.42, 0.2, (181, 168, 145), "plain")
            m.box(w / 2, 1.039, 9.036, w + 0.1, 0.34, 0.15, (171, 157, 142), "plain")
            if i in [4, 6, 8]:
                m.box(w * 0.51, 0.97, 7.97, 0.16, 0.031, 0.48, (43, 37, 33), "plain")
        m.angles.pop()
    # Stone stair along the south curtain. Mapped to the 27340912 axis.
    # Preserve the existing wall behind this visual stair.
    for i in range(36):
        y = 744 - (i + 0.5) * 20 / 36
        h = 3.85 + (i + 1) * 0.186
        x = -1098.41
        m.box(x + 1.39, y, 3.5, 2.78, 20 / 36, h - 3.5, (139, 129, 111), "stone")
        m.box(x + 1.39, y, h, 2.78, 20 / 36, 0.079, (146, 140, 123), "plain")
        m.box(x + 0.105, y, h + 0.08, 0.21, 20 / 36, 0.216, (170, 154, 129), "plain")
        m.box(
            x + 1.39,
            y + 20 / 72,
            h + 0.032,
            2.78,
            0.053,
            0.049,
            (164, 155, 137),
            "plain",
        )
    for i in range(9):
        y = 743.75 - i * 2.4
        h = 3.85 + (744 - y) * 36 / 20 * 0.186 + 0.19
        rod(m, [-1098.30, y, h], [-1098.30, y, h + 1], 0.023, IRON)
    # A straight inclined handrail. Use box for the rail running along Y.
    for j in range(8):
        y = 743.75 - (j + 0.5) * 2.4

        def corner(x, t, h, y=y):
            return x, y + t, 3.85 + (744 - y - t) * 36 / 20 * 0.186 + 1.19 + h

        for a, b, c, d in [
            (-0.023, -0.023, 0.023, -0.023),
            (0.023, -0.023, 0.023, 0.023),
            (0.023, 0.023, -0.023, 0.023),
            (-0.023, 0.023, -0.023, -0.023),
        ]:
            m.poly(
                [
                    corner(-1098.3 + a, -1.2, b),
                    corner(-1098.3 + c, -1.2, d),
                    corner(-1098.3 + c, 1.2, d),
                    corner(-1098.3 + a, 1.2, b),
                ],
                IRON,
                "paint",
            )


def rim(t):
    return -1111.94 + 1.06 * math.cos(t) + 0.46 * math.cos(
        2 * t
    ), 729.5 + 10 * math.sin(t)


def rainbed(m, rng):
    # A tapered island just beyond the lower seats, facing the southern garden.
    for a, b in itertools.pairwise(np.linspace(0, math.tau, 65)):
        x, y = rim(a)
        u, v = rim(b)
        z = paving(x, y)
        h = paving(u, v)
        m.poly(
            [(x, y, z - 0.08), (u, v, h - 0.08), (u, v, h + 0.28), (x, y, z + 0.28)],
            STONE,
            "plain",
        )

        def inner(t):
            x, y = rim(t)
            return x - 0.15 * math.cos(t), y - 0.16 * math.sin(t), paving(x, y) + 0.28

        c, d = inner(a), inner(b)
        m.poly([(x, y, z + 0.28), (u, v, h + 0.28), d, c], BRIGHT, "plain")
        m.poly([c, d, (-1111.9, 729.5, 4.01)], (79, 63, 43), "plain")
    for i in range(305):
        t = rng.uniform(-1.49, 1.49)
        x, y = rim(t)
        x -= rng.uniform(0.13, 0.88) * 2.12 * math.cos(t)
        flowers(m, rng, x, y, paving(x, y) + 0.256)
    for t in (-0.62, 0.08, 0.61):
        x, y = rim(t)
        x -= 1.06 * math.cos(t)
        birch(m, rng, x, y, paving(x, y))
    for t in np.linspace(-0.22, 0.19, 8):
        x, y = rim(t)
        pad(m, x, y, paving(x, y) + 0.27)
