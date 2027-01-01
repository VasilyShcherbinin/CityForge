"""Winkle Street, ODN metres. Survey geometry, photos and caveats in winkle.json."""

import math
from itertools import pairwise

import numpy as np
from old_west import arch, lights
from precinct_north import frame, logo, panel, rod

CHAPEL = "way/183691408"
BOWLING = "way/543776223"
VICTORIAN = "way/183691404"
REPLACE = {CHAPEL, BOWLING}
KEYS = REPLACE | {VICTORIAN}

STONE = (184, 175, 155)
RUBBLE = (157, 150, 133)
LIME = (207, 197, 173)
IRON = (49, 46, 44)
TILE = (95, 69, 55)
COPPER = (109, 145, 130)
BRICK = (161, 128, 85)
IVORY = (220, 214, 200)


def blockers():
    # All details attached to building envelopes. No separate kerb furniture.
    return []


def arc(radius, rise):
    return [
        (radius * math.cos(t), rise * math.sin(t))
        for t in np.linspace(0, math.pi / 2, 9)
    ]


def blockwork(m, x, d, z, width, height, salt):
    """Scattered individual facing stones. The rest of the wall uses the stone shader."""
    rng = np.random.default_rng(salt)
    for j in range(int(height / 0.205)):
        x0 = x - width / 2 + 0.03
        while x0 < x + width / 2 - 0.38:
            w = min(rng.uniform(0.35, 0.87), x + width / 2 - x0)
            if rng.uniform() > 0.72:
                panel(
                    m,
                    x0 + w / 2,
                    d + 0.017,
                    z + 0.205 * j,
                    w - 0.011,
                    0.19,
                    (RUBBLE, LIME, STONE)[rng.integers(0, 3)],
                    "stone",
                )
            x0 += w


def lancet(m, x, z, width, h, rise, d=0.08):
    # Recessed coloured glass, reveal, roll moulding, slender stone shaft and lead lattice.
    w = width / 2
    t = z + h
    c = arc(w, rise)
    arch(m, x, d, z, t, c, 0.164)
    panel(m, x, d + 0.013, z, width, h, (72, 56, 69), "glass")
    m.poly(
        [(x + u, -d - 0.014, t + v) for u, v in c]
        + [(x - u, -d - 0.014, t + v) for u, v in c[-2::-1]],
        (88, 60, 69),
        "glass",
    )
    for a in (-1, 1):
        rod(
            m,
            (x + a * (w + 0.047), -d - 0.107, z),
            (x + a * (w + 0.047), -d - 0.107, t),
            0.049,
            LIME,
            8,
            "ashlar",
        )
        m.box(
            x + a * (w + 0.06),
            -d - 0.079,
            t - 0.072,
            0.205,
            0.214,
            0.137,
            LIME,
            "ashlar",
        )
        for p, q in pairwise(arc(w + 0.05, rise + 0.035)):
            rod(
                m,
                *[(x + a * u, -d - 0.123, t + v) for u, v in (p, q)],
                0.041,
                LIME,
                5,
                "ashlar",
            )
        # z=b+a*1.5*u, clipped to the rectangular part.
        for b in np.arange(-1.5 * w, h + 1.5 * w, 0.295):
            u, v = max(-w, -b / 1.5), min(w, (h - b) / 1.5)
            if v - u > 0.015:
                m.poly(
                    [
                        (x + a * s, -d - 0.031, z + b + 1.5 * s + k)
                        for s, k in ((u, 0), (v, 0), (v, 0.024), (u, 0.024))
                    ][::a],
                    (117, 113, 106),
                    "plain",
                )
    for ratio in (0, 0.45, 0.92):
        m.box(x, -d - 0.041, z + h * ratio, width, 0.042, 0.043, IRON, "paint")
    m.box(x, -d, z - 0.127, width + 0.36, 0.33, 0.125, STONE, "ashlar")


def tower(m):
    frame(m, (-932.73, 111.34), (-927.58, 108.99))
    # Square western tower, through arch over the gated passage. The west face
    # is blank, with battered masonry below the weathering course.
    w = 5.66
    depth = 6.94
    bottom = 3.53
    spring = 6.08
    apex = 7.16
    radius = 1.58
    for s in (-1, 1):
        m.box(
            s * (w / 2 + radius) / 2,
            depth / 2,
            bottom,
            w / 2 - radius,
            depth,
            apex - bottom,
            STONE,
            "stone",
        )
    m.box(0, depth / 2, apex, w, depth, 8.74, STONE, "stone")
    c = [
        (1.58, 0),
        (1.51, 0.26),
        (1.38, 0.47),
        (1.16, 0.65),
        (0.89, 0.78),
        (0.5, 0.9),
        (0, 1.02),
    ]
    for s in (-1, 1):
        for p, q in pairwise(c):
            x, z = s * p[0], spring + p[1]
            y, v = s * q[0], spring + q[1]
            # Inner vault faces point down, out into the passage.
            m.poly(
                [(x, 0, z), (y, 0, v), (y, depth, v), (x, depth, z)][::s],
                RUBBLE,
                "stone",
            )
            for back in (False, True):
                d = depth if back else 0
                m.poly(
                    [(y, d, v), (x, d, z), (x, d, apex), (y, d, apex)][
                        :: (-s if back else s)
                    ],
                    STONE,
                    "stone",
                )
    for side in (False, True):
        m.angles.append((math.pi if side else 0, 0, depth if side else 0))
        arch(m, 0, 0.066, bottom, spring, c, 0.298)
        for i in (-1, 1):
            m.box(i * 1.95, -0.063, 3.66, 0.15, 0.22, 3.77, LIME, "ashlar")
            m.box(i * 2.71, -0.04, 3.58, 0.245, 0.17, 11.21, STONE, "ashlar")
        m.box(0, -0.09, 7.43, 4.07, 0.26, 0.15, LIME, "ashlar")
        blockwork(m, 0, 0, 7.71, 5.22, 6.56, 476 + side)
        for x in (-0.251, 0.251):
            lancet(m, x, 9.41, 0.274, 0.98, 0.191)
        m.angles.pop()
    # Double iron gates slightly inside the opening.
    for x in np.linspace(-1.54, 1.54, 25):
        m.box(x, 0.24, 3.73, 0.027, 0.034, 2.57 - 0.17 * abs(x), IRON, "paint")
    for h in (3.84, 4.24, 5.84):
        m.box(0, 0.218, h, 3.16, 0.05, 0.047, IRON, "paint")
    m.box(0, 0.192, 3.74, 0.087, 0.1, 2.62, IRON, "paint")
    m.box(0, depth / 2, 3.46, 3.17, depth, 0.318, RUBBLE, "stone")
    # Inner door into the church and the adjacent French-language plaque.
    m.angles.append((math.pi / 2, radius, depth * 0.5))
    panel(m, 0.4, 0.026, 3.78, 1.14, 1.93, (149, 140, 116), "paint")
    arch(m, 0.4, 0.035, 3.78, 5.71, arc(0.57, 0.337), 0.129)
    for x in np.arange(-0.14, 0.98, 0.15):
        m.box(x, -0.043, 3.78, 0.021, 0.026, 1.91, IRON, "paint")
    m.box(-0.68, -0.069, 4.55, 0.684, 0.16, 1.16, (118, 117, 106), "ashlar")
    logo(m, "ST JULIEN", -0.68, 0.16, 5.42, 0.73, 0.12, IRON, None)
    m.angles.pop()
    m.angles.append((-math.pi / 2, -w / 2, depth / 2))
    m.box(0, -0.184, 3.36, depth, 0.445, 5.54, RUBBLE, "stone")
    m.poly(
        [
            (-depth / 2, -0.407, 8.9),
            (depth / 2, -0.407, 8.9),
            (depth / 2, 0, 10.12),
            (-depth / 2, 0, 10.12),
        ],
        RUBBLE,
        "stone",
    )
    for s in (-1, 1):
        m.poly(
            [
                (s * depth / 2, -0.407, 8.9),
                (s * depth / 2, 0, 8.9),
                (s * depth / 2, 0, 10.12),
            ][::s],
            RUBBLE,
            "stone",
        )
    blockwork(m, 0, 0.409, 3.52, 6.88, 5.31, 198)
    blockwork(m, 0, 0.006, 10.17, 6.85, 4.06, 199)
    m.angles.pop()
    for z, offset, h, c in (
        (14.39, 0.095, 0.23, RUBBLE),
        (14.62, 0.16, 0.094, LIME),
        (15.72, 0.16, 0.18, RUBBLE),
        (15.9, 0.21, 0.076, LIME),
    ):
        m.box(0, depth / 2, z, w + 2 * offset, depth + 2 * offset, h, c, "ashlar")
    m.angles.pop()


def chapel(m):
    tower(m)
    w = frame(m, (-927.58, 108.99), (-908.98, 103.23))
    # A slight overlap at the wall head closes the survey's non-orthogonal tower seam.
    eave, ridge = 9.95, 13.47
    m.box(-0.05, 4.105, 3.715, w + 0.12, 8.21, eave - 3.715, STONE, "stone")
    for back in (False, True):
        m.angles.append((math.pi if back else 0, 0, 8.21 if back else 0))
        blockwork(m, 0, 0.002, 3.81, w, 5.93, 127 + back)
        for x in (-7.01, -2.56, 2.03, 6.72):
            lancet(m, x, 5.74, 1.04, 1.73, 0.67)
        m.box(0, -0.085, 9.77, w + 0.44, 0.23, 0.16, IRON, "paint")
        m.box(0, -0.035, 3.67, w, 0.18, 0.34, RUBBLE, "stone")
        for x in (-0.95, 9.38):
            rod(m, (x, -0.146, 3.68), (x, -0.146, 9.84), 0.058, IRON)
        m.poly(
            [
                (-w / 2 - 0.13, -0.22, 9.93),
                (w / 2 + 0.13, -0.22, 9.93),
                (w / 2 + 0.13, 4.105, ridge),
                (-w / 2 - 0.13, 4.105, ridge),
            ],
            TILE,
            "tile",
        )
        m.angles.pop()
    m.box(0, 4.105, ridge - 0.042, w + 0.26, 0.167, 0.104, TILE, "tile")
    for sign in (1, -1):
        x = sign * w / 2
        m.poly(
            [(x, 0, eave), (x, 8.21, eave), (x, 4.105, ridge)][::sign], STONE, "stone"
        )
        if sign == 1:
            for v in (0, 8.21):
                rod(m, (x, v, eave), (x, 4.105, ridge), 0.122, LIME, 6, "ashlar")
            m.angles.append((math.pi / 2, x + 0.01, 4.105))
            for u in (-1.42, 0, 1.42):
                lancet(m, u, 6.43, 0.91, 3.47 if u == 0 else 2.87, 0.52)
            for v in (-3.85, 3.85):
                m.box(v, -0.137, 3.72, 0.56, 0.37, 5.99, RUBBLE, "ashlar")
            m.box(0, 0, ridge, 0.196, 0.18, 0.72, LIME, "ashlar")
            m.box(0, 0, ridge + 0.38, 0.53, 0.153, 0.142, LIME, "ashlar")
            m.angles.pop()
    m.angles.pop()


def bowling(m):
    # Principal elevation looking onto the bowling green. The high front overhang
    # and lower terrace are distinct from the raised parapet along the rear.
    # The west seven metres return only 1 to 2 m in the height raster.
    # The eastern body has a 7.4 m depth plus a 4 m rear return.
    start = {k: len(v) for k, v in m.parts.items()}
    width = frame(m, (-804.62, 176.68), (-783.75, 177.05))
    m.box(-14.01, 3.84, 3.59, 7.14, 7.68, 2.19, BRICK, "brick")
    m.box(-0.37, 9.36, 3.59, 16.55, 4.04, 12.88, BRICK, "brick")
    m.box(-0.37, 9.36, 16.47, 16.67, 4.12, 0.14, IRON, "paint")
    a = width / 2
    # Shell with a low unoccupied parapet at roof level.
    m.box(0, 3.7, 3.59, width, 7.4, 11.46, BRICK, "brick")
    m.box(0, 3.7, 14.82, width + 0.18, 7.56, 0.268, IRON, "paint")
    m.box(0, -0.315, 7.11, width + 0.19, 1.42, 0.195, IRON, "paint")
    for row, (z, h) in enumerate(((4.22, 1.92), (7.49, 2.94), (11.61, 2.43))):
        for j, x in enumerate((-8.81, -4.32, 0, 4.32, 8.81)):
            lights(m, x, 0.074, z, 1.68, h, 3, 5 if row == 1 else 4, IVORY)
            m.box(x, -0.102, z - 0.128, 1.89, 0.287, 0.133, STONE, "ashlar")
            if row == 1:
                m.box(x, -0.179, z + h, 2.12, 0.435, 0.13, RUBBLE, "ashlar")
            if row == 1 and j in (0, 4):
                for side in (-1, 1):
                    m.box(
                        x + side * 0.25,
                        -0.18,
                        z - 0.26,
                        0.387,
                        0.08,
                        2.6,
                        IVORY,
                        "paint",
                    )
    logo(m, "WAINWRIGHT BROTHERS", 0, 0.126, 10.966, 7.9, 0.512, IVORY, None)
    m.box(0, -1.01, 8.334, width, 0.056, 0.054, IRON, "paint")
    for x in np.linspace(-a + 0.08, a - 0.08, 145):
        m.box(x, -1.012, 7.302, 0.027, 0.037, 1.03, IRON, "paint")
    for x in (-a + 0.22, a - 0.22):
        rod(m, (x, -0.153, 3.7), (x, -0.153, 15.03), 0.087, IRON)
    # Shallow seamed copper pitch over a raised flat centre. Avoid extrapolating
    # unsupported rear ornaments from a single frontal photograph.
    for back in (False, True):
        m.angles.append((math.pi if back else 0, 0, 7.4 if back else 0))
        m.poly(
            [
                (-a - 0.11, -0.25, 15.1),
                (a + 0.11, -0.25, 15.1),
                (a, 3.48, 18.21),
                (-a, 3.48, 18.21),
            ],
            COPPER,
            "paint",
        )
        for x in np.linspace(-a, a, 28):
            rod(m, (x, -0.22, 15.14), (x, 4.59, 18.24), 0.032, (79, 111, 98), 5)
        if back:
            for x in np.linspace(-9.1, 9.1, 7):
                for z in (4.28, 7.64, 11.7):
                    lights(m, x, 0.05, z, 1.423, 2.2, 3, 4, IVORY)
        m.angles.pop()
    for s in (-1, 1):
        m.poly(
            [
                (s * a, 0, 15.02),
                (s * a, 7.4, 15.02),
                (s * a, 3.92, 18.21),
                (s * a, 3.48, 18.21),
            ][::s],
            COPPER,
            "paint",
        )
        m.angles.append((s * math.pi / 2, s * a, 3.7))
        for x in (-2.46, 0, 2.46):
            for z in (4.28, 7.64, 11.7):
                lights(m, x, 0.05, z, 1.49, 2.18, 3, 4, IVORY)
        m.angles.pop()
    m.box(0, 3.7, 18.049, width, 0.46, 0.16, (82, 97, 90), "paint")
    # Lantern and weathervane on west pitch.
    m.box(0, 2.74, 16.3, 2.52, 2.41, 1.59, IVORY, "paint")
    m.box(0, 2.74, 17.89, 1.48, 1.53, 2.35, IRON, "paint")
    for t in np.linspace(0, math.tau, 12, endpoint=False):
        x, y = 1.02 * math.cos(t), 2.74 + 1.02 * math.sin(t)
        rod(m, (x, y, 17.88), (x, y, 20.36), 0.128, IVORY, 8)
    for (r, h), (r2, h2) in pairwise(
        [
            (1.235, 20.19),
            (1.235, 20.43),
            (1.112, 20.61),
            (0.933, 20.96),
            (0.58, 21.34),
            (0.117, 21.51),
        ]
    ):
        for u, v in pairwise(np.linspace(0, math.tau, 17)):
            m.poly(
                [
                    (rad * math.cos(t), 2.74 + rad * math.sin(t), z)
                    for t, rad, z in ((u, r, h), (v, r, h), (v, r2, h2), (u, r2, h2))
                ],
                COPPER if h > 20.3 else IVORY,
                "paint",
            )
    rod(m, (0, 2.74, 21.48), (0, 2.74, 22.73), 0.037, IRON)
    rod(m, (-0.69, 2.74, 22.39), (0.692, 2.74, 22.39), 0.031, IRON)
    m.poly(
        [(-0.79, 2.74, 22.39), (-0.31, 2.74, 22.2), (-0.31, 2.74, 22.58)], IRON, "paint"
    )
    m.angles.pop()
    # Calibrate the frontal proportions to the measured ridge and slab.
    for key, parts in m.parts.items():
        for xyz, _ in parts[start.get(key, 0) :]:
            xyz[:, 2] = 4.19 + (xyz[:, 2] - 3.59) * 0.708


def town_quay(m):
    w = frame(m, (-906.51, 88.37), (-896.24, 84.95))
    m.box(0, -0.068, 3.41, w, 0.247, 11.23, (156, 83, 59), "brick")
    for x in (-w / 2 + 0.19, w / 2 - 0.19):
        m.box(x, -0.237, 3.46, 0.34, 0.224, 10.86, STONE, "ashlar")
    for z, thick in (
        (3.49, 0.54),
        (7.65, 0.22),
        (8.04, 0.128),
        (12.76, 0.25),
        (13.16, 0.273),
    ):
        m.box(0, -0.256, z, w + 0.08, 0.347, thick, IVORY, "ashlar")
    for i, x in enumerate((-3.69, -1.23, 1.23, 3.69)):
        lights(m, x, 0.265, 8.76, 1.16, 2.62, 1, 2, IVORY)
        m.box(x, -0.28, 8.52, 1.73, 0.35, 0.19, IVORY, "ashlar")
        arch(m, x, 0.323, 8.71, 11.36, arc(0.581, 0.435), 0.179)
        panel(m, x, 0.301, 11.31, 1.15, 0.157, IRON, "glass")
        for s in (-1, 1):
            rod(
                m,
                (x + s * 0.866, -0.334, 11.59),
                (x, -0.334, 12.145),
                0.114,
                IVORY,
                4,
                "ashlar",
            )
        lights(m, x, 0.272, 4.42, 1.522, 2.44, 1, 2, IVORY)
        for u in (x - 1.01, x + 1.01):
            m.box(u, -0.316, 3.63, 0.237, 0.274, 3.95, (162, 76, 52), "brick")
            m.box(u, -0.347, 6.87, 0.432, 0.37, 0.254, IVORY, "ashlar")
    for x in np.linspace(-w * 0.49, w * 0.49, 36):
        m.box(x, -0.293, 12.494, 0.107, 0.205, 0.243, STONE, "ashlar")
    m.angles.pop()


def build(m, key):
    {CHAPEL: chapel, BOWLING: bowling, VICTORIAN: town_quay}[key](m)
