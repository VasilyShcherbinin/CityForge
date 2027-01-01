"""Harbour House and the two offices framing its east court, Town Quay.

The listed office is the western part of O015. The roof survey locates the
cupola independently of the tenant name. See studies/old-port/harbour.json.
"""

import math
from itertools import pairwise

import numpy as np
from old_holyrood import beam
from old_landmarks import gable, strip, tube
from special_sites import Site

HOUSE = "way/78306579"
SEVEN = "way/128360612"
THREE = "way/128360613"
KEYS = REPLACE = {HOUSE, SEVEN, THREE}

PORTLAND = (213, 202, 180)
ASH = (183, 171, 152)
PALE = (226, 220, 205)
TRIM = (222, 210, 187)
RED = (152, 77, 54)
IRON = (52, 52, 48)
COPPER = (94, 91, 82)
LEAD = (125, 123, 120)
GLAZING = (73, 89, 94)
MESH = (165, 170, 162)
BROWN = (89, 53, 41)
SLATE = (75, 78, 78)
BLUE = (48, 74, 126)


def opening(m, x, d, z, w, h, n, r, c=PALE, glass=GLAZING):
    """Frame, glazing, individual bars and a projecting sill."""
    m.box(x, -d, z - 0.075, w + 0.154, 0.166, h + 0.15, c)
    m.poly(
        [
            (x + a * w, -d - 0.096, z + b * h)
            for a, b in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))
        ],
        glass,
        "glass",
    )
    for q in np.linspace(x - w / 2, x + w / 2, n + 1):
        m.box(q, -d - 0.117, z, 0.038, 0.047, h, c)
    for q in np.linspace(z, z + h, r + 1)[1:-1]:
        m.box(x, -d - 0.117, q - 0.018, w, 0.05, 0.036, c)
    m.box(x, -d - 0.064, z - 0.092, w + 0.216, 0.267, 0.074, c)


def dial(m):
    for r, t, y, c in [
        (0.03, 0.594, 0.056, PALE),
        (0.58, 0.65, 0.097, IRON),
        (0.496, 0.527, 0.104, IRON),
        (0.65, 0.746, 0.046, ASH),
    ]:
        m.ring(0, -y, 15.91, r, t, c, 48)
    for a in np.arange(12) * math.pi / 6:
        for delta in (-0.044, 0.044):
            u = a + delta
            strip(
                m,
                (0.405 * math.sin(u), 15.91 + 0.405 * math.cos(u)),
                (0.562 * math.sin(u), 15.91 + 0.562 * math.cos(u)),
                0.122,
                0.029,
                IRON,
            )
    for angle, length in ((0.655, 0.456), (-1.289, 0.317)):
        strip(
            m,
            (0, 15.91),
            (length * math.sin(angle), 15.91 + length * math.cos(angle)),
            0.151,
            0.053,
            IRON,
        )
    m.ring(0, -0.161, 15.91, 0.004, 0.067, IRON, 16)


def cupola(m):
    # Octagonal belfry, clock faces on the cardinal axes and glazed diagonals.
    cx, cy = 16.08, 5.38
    m.angles.append((math.pi / 8, cx, cy))
    tube(
        m,
        0,
        0,
        [
            (9.31, 3.477),
            (11.48, 3.477),
            (11.51, 3.663),
            (11.69, 3.663),
            (11.71, 3.404),
            (13.24, 3.404),
            (13.37, 3.231),
            (17.51, 3.231),
            (17.63, 3.32),
            (17.81, 3.32),
            (17.92, 3.47),
            (18.059, 3.47),
        ],
        PORTLAND,
        8,
        "ashlar",
    )
    m.angles.pop()
    for j in range(8):
        a = j * math.pi / 4
        m.angles.append((a, cx + 2.985 * math.sin(a), cy - 2.985 * math.cos(a)))
        for h in (13.47, 13.83, 14.18, 14.54, 14.92, 16.91, 17.25):
            m.box(0, -0.022, h, 2.451, 0.063, 0.026, ASH)
        if j % 2:
            opening(m, 0, 0.058, 13.96, 1.407, 2.79, 5, 7, ASH, (58, 63, 61))
            for side in (-1, 1):
                m.box(
                    side * 0.894, -0.108, 13.85, 0.175, 0.251, 3.124, PORTLAND, "ashlar"
                )
        else:
            dial(m)
            for sign in (-1, 1):
                # Deep paired scroll brackets below each clock.
                for k in range(7):
                    t = k / 7
                    m.box(
                        sign * 1.064,
                        -0.278 * (1 - t * t),
                        11.74 + 0.317 * k,
                        0.341 + 0.21 * (1 - t),
                        0.71 - 0.23 * t,
                        0.337,
                        PORTLAND,
                        "ashlar",
                    )
                m.ring(sign * 0.943, -0.656, 13.267, 0.332, 0.486, ASH, 28)
                m.ring(sign * 0.943, -0.667, 13.267, 0.012, 0.341, PORTLAND, 28)
                m.ring(sign * 0.943, -0.681, 13.267, 0.016, 0.144, ASH, 22)
                m.box(
                    sign * 0.975, -0.119, 14.12, 0.223, 0.24, 3.34, PORTLAND, "ashlar"
                )
        m.box(0, -0.046, 17.044, 2.531, 0.169, 0.221, PORTLAND, "ashlar")
        m.angles.pop()

    # Metal dome laid up in narrow gores. Ribs follow the elliptic meridian.
    def point(a, h, dr=0):
        r = 3.071 * math.cos(h) + dr
        return (
            cx + r * math.cos(a),
            cy + r * math.sin(a),
            18.058 + 4.348 * math.sin(h),
        )

    for i in range(32):
        a, b = [(i + k) * math.tau / 32 for k in (0, 1)]
        c = LEAD if i % 4 in (1, 2) else (110, 107, 100)
        for h, k in pairwise(np.linspace(0, 1.439, 13)):
            m.poly([point(a, h), point(b, h), point(b, k), point(a, k)], c, "paint")
            if i % 2 == 0:
                beam(
                    m,
                    point(a, h, 0.038),
                    point(a, k, 0.038),
                    0.076 if i % 4 == 0 else 0.044,
                    COPPER,
                    5,
                )
    tube(m, cx, cy, [(18.06, 3.101), (18.34, 3.092)], COPPER, 32)
    tube(
        m,
        cx,
        cy,
        [
            (22.248, 0.584),
            (22.43, 0.68),
            (22.56, 0.68),
            (22.98, 0.262),
            (23.43, 0.12),
            (23.62, 0.067),
            (26.537, 0.043),
        ],
        COPPER,
        16,
    )
    # Open iron globe and tiny ship weathervane.
    for a in np.arange(4) * math.pi / 4:

        def hoop(u, angle=a):
            return (
                cx + 0.55 * math.cos(angle) * math.cos(u),
                cy + 0.55 * math.sin(angle) * math.cos(u),
                24.351 + 0.55 * math.sin(u),
            )

        for u, v in pairwise(np.linspace(0, math.tau, 19)):
            beam(m, hoop(u), hoop(v), 0.027, IRON, 4)
    for u, v in pairwise(np.linspace(0, math.tau, 19)):
        beam(
            m,
            (cx + 0.55 * math.cos(u), cy + 0.55 * math.sin(u), 24.351),
            (cx + 0.55 * math.cos(v), cy + 0.55 * math.sin(v), 24.351),
            0.027,
            IRON,
            4,
        )
    m.box(cx, cy, 25.686, 1.049, 0.061, 0.039, IRON)
    m.box(cx, cy, 26.186, 1.133, 0.108, 0.162, (133, 109, 57))
    for offset in [-0.392, 0, 0.392]:
        m.box(cx + offset, cy, 26.338, 0.031, 0.055, 0.498, IRON)
        m.box(cx + offset + 0.108, cy, 26.488, 0.23, 0.042, 0.192, (158, 128, 61))


def carved_bay(m, x):
    # Rusticated surrounds and alternating projecting voussoirs.
    for u in (-1, 1):
        for j in range(6):
            m.box(
                x + u * 0.798,
                -0.144,
                0.774 + j * 0.437,
                0.231 + 0.092 * (j % 2),
                0.274 + 0.129 * (j % 2),
                0.418,
                PORTLAND,
                "ashlar",
            )
        m.box(x + u * 0.779, -0.133, 4.675, 0.214, 0.271, 3.961, PALE, "ashlar")
    opening(m, x, 0.143, 0.89, 1.24, 2.319, 5, 7, ASH, (108, 113, 108))
    opening(m, x, 0.139, 4.814, 1.285, 3.59, 6, 10, PALE, MESH)
    for i in (-1, 1):
        # Oval grille detail across the upper muntins.
        for a, b in pairwise(np.linspace(0, math.tau, 25)):
            p, q = [
                (x + 0.377 * math.cos(t), 7.418 + 0.706 * math.sin(t)) for t in (a, b)
            ]
            strip(m, p, q, 0.301, 0.052, PALE)
        m.box(x + i * 0.523, -0.229, 3.52, 0.258, 0.386, 0.493, ASH, "ashlar")
        m.ring(x + i * 0.523, -0.43, 3.911, 0.046, 0.138, PORTLAND, 14)
    for z, w, d, h in [
        (3.273, 1.89, 0.34, 0.176),
        (3.968, 2.01, 0.59, 0.147),
        (4.552, 1.909, 0.503, 0.183),
        (8.493, 1.933, 0.347, 0.124),
    ]:
        m.box(x, -d / 2, z, w, d, h, PORTLAND, "ashlar")


def courses(m, w, centres):
    for h in np.arange(0.631, 3.998, 0.465):
        m.box(w / 2, -0.038, h, w, 0.113, 0.427, PORTLAND, "ashlar")
    for h in np.arange(0.598, 4.11, 0.465):
        m.box(w / 2, -0.042, h, w, 0.049, 0.025, (123, 114, 100))
    for h in (4.49, 5.84, 7.123, 8.46):
        m.box(w / 2, -0.064, h, w, 0.14, 0.259, PALE, "ashlar")
    for j in range(round(w / 0.404)):
        m.box((j + 0.5) * 0.404, -0.109, 9.061, 0.198, 0.276, 0.213, ASH, "ashlar")
    for z, d, h, c in [
        (0.245, 0.183, 0.291, ASH),
        (4.172, 0.132, 0.325, PORTLAND),
        (8.841, 0.183, 0.268, PORTLAND),
        (9.242, 0.298, 0.199, PALE),
        (9.442, 0.351, 0.116, ASH),
        (9.562, 0.182, 0.513, PORTLAND),
        (10.068, 0.201, 0.121, ASH),
    ]:
        m.box(w / 2, -d * 0.5, z, w + 0.087, d, h, c, "ashlar")
    for x in centres:
        carved_bay(m, x)


def portico(m, x):
    m.angles.append((0, x, 0))
    # Low portico steps and double leaf door beneath a glazed fanlight.
    for i in range(3):
        m.box(
            0,
            -0.627,
            -0.28,
            3.179 - 0.148 * i,
            1.97 - 0.307 * i,
            0.387 + 0.104 * i,
            ASH,
            "ashlar",
        )
    m.box(0, -0.223, 0.255, 2.378, 0.208, 3.393, ASH, "ashlar")
    m.box(0, -0.356, 0.28, 1.962, 0.109, 3.079, IRON)
    for i in (-1, 1):
        m.box(i * 0.46, -0.428, 0.297, 0.901, 0.067, 2.106, BROWN, "paint")
        for a in range(2):
            for b in range(2):
                m.box(
                    i * (0.247 + a * 0.424),
                    -0.473,
                    0.46 + 0.98 * b,
                    0.314,
                    0.048,
                    0.832,
                    (119, 71, 51),
                    "paint",
                )
        m.box(i * 0.142, -0.542, 1.092, 0.036, 0.084, 0.437, (186, 153, 89))
        for s in (-1, 1):
            strip(
                m, (i * 0.451, 2.488), (i * 0.451 + s * 0.427, 2.916), 0.51, 0.053, ASH
            )
            strip(
                m, (i * 0.451, 3.34), (i * 0.451 + s * 0.427, 2.916), 0.51, 0.053, ASH
            )
        opening(m, i * 2.931, 0.295, 1.062, 1.438, 1.928, 5, 6, ASH)
        opening(m, i * 2.63, 0.187, 4.653, 1.284, 2.273, 4, 5, ASH)
        m.ring(i * 2.63, -0.301, 7.774, 0.041, 0.399, MESH)
        m.ring(i * 2.63, -0.317, 7.774, 0.395, 0.512, ASH)
    opening(m, 0, 0.214, 4.624, 1.95, 2.995, 8, 8, ASH, MESH)
    m.ring(0, -0.272, 7.44, 0.011, 0.948, MESH)
    m.ring(0, -0.281, 7.44, 0.955, 1.068, ASH)
    for i, (z, w, d, h) in enumerate(
        (
            (3.452, 2.79, 0.542, 0.218),
            (3.777, 8.988, 1.392, 0.234),
            (4.027, 9.352, 1.513, 0.263),
            (5.149, 9.197, 1.44, 0.151),
            (8.701, 9.413, 1.602, 0.247),
            (8.948, 9.498, 1.542, 0.638),
            (9.561, 9.717, 1.738, 0.169),
        )
    ):
        m.box(0, -d / 2, z, w, d, h, PORTLAND, "ashlar")
    for q in np.linspace(-4.339, 4.339, 29):
        tube(
            m,
            q,
            -1.231,
            [
                (4.287, 0.112),
                (4.39, 0.11),
                (4.528, 0.064),
                (4.692, 0.103),
                (5.04, 0.062),
                (5.149, 0.118),
            ],
            TRIM,
            7,
            "ashlar",
        )
    for u in (-4.087, -3.342, -1.218, 1.218, 3.342, 4.087):
        tube(
            m,
            u,
            -1.012,
            [
                (4.285, 0.39),
                (4.473, 0.39),
                (4.572, 0.328),
                (4.673, 0.307),
                (8.179, 0.265),
                (8.28, 0.299),
                (8.43, 0.332),
                (8.5, 0.388),
                (8.71, 0.388),
            ],
            PORTLAND,
            16,
            "ashlar",
        )
        m.box(u, -1.012, 8.554, 0.753, 0.771, 0.173, TRIM, "ashlar")
    gable(m, 0, -1.659, 0.773, 4.716, 9.684, 11.771, PORTLAND, "ashlar", LEAD)
    for i in (-1, 1):
        strip(m, (i * 4.851, 9.678), (0, 11.862), 1.774, 0.201, ASH)
        strip(m, (i * 4.489, 9.691), (0, 11.66), 1.789, 0.093, TRIM)
        for j in range(8):
            m.ring(
                i * (0.691 + 0.181 * j),
                -1.722,
                10.31 + 0.136 * math.sin(0.76 * j),
                0.034,
                0.218 - 0.016 * j,
                ASH,
                11,
            )
    m.ring(0, -1.72, 10.499, 0.053, 0.529, ASH, 24)
    m.ring(0, -1.74, 10.499, 0.411, 0.502, TRIM, 24)
    m.box(0, -1.72, 11.149, 0.604, 0.189, 0.156, ASH)
    m.angles.pop()


def harbour(m):
    # Two-storey listed range. Keep the attached later club building separate.
    m.angles.append((0, 1.84, 0.52))
    m.box(13.981, 5.173, -0.891, 27.962, 10.346, 5.134, PORTLAND, "ashlar")
    m.box(13.981, 5.173, 4.211, 27.962, 10.346, 5.119, RED, "brick")
    m.box(13.981, 5.173, 9.319, 27.962, 10.346, 0.138, LEAD, "paint")
    courses(m, 27.962, [2.202, 6.697, 21.265, 25.76])
    portico(m, 13.981)
    for i in (-1, 1):
        m.angles.append(
            (i * math.pi / 2, 27.962 if i == 1 else 0, 0 if i == 1 else 10.346)
        )
        courses(m, 10.346, [2.578, 5.173, 7.768])
        m.angles.pop()
    m.angles.pop()
    m.box(15.242, 15.749, -0.846, 29.076, 11.15, 3.319, ASH, "ashlar")
    m.box(15.242, 15.749, 2.472, 29.076, 11.15, 7.544, (134, 71, 51), "brick")
    m.box(15.242, 15.749, 11.661, 27.776, 9.65, 0.184, SLATE)
    for i in range(4):
        a, b = 14.54, 5.575
        if i % 2:
            a, b = b, a
        m.angles.append((i * math.pi / 2, 15.242, 15.749))
        m.poly(
            [
                (-a, -b, 9.983),
                (a, -b, 9.983),
                (a - 0.648, -b + 0.724, 11.812),
                (-a + 0.648, -b + 0.724, 11.812),
            ],
            SLATE,
            "tile",
        )
        m.angles.pop()
    m.angles.append((-math.pi / 2, 0.704, 15.749))
    m.box(0, -0.055, 0.071, 3.642, 0.352, 7.82, IRON)
    # Concealed service door and canopy with projecting wall lights.
    for side in (-1, 1):
        m.box(side * 2.392, -0.096, 2.957, 0.084, 0.26, 0.323, IRON)
        m.box(side * 2.392, -0.276, 2.989, 0.105, 0.097, 0.275, PALE)
    for j in range(3):
        opening(m, (j - 1) * 1.075, 0.256, 0.198, 0.974, 2.361, 1, 2, IRON)
    m.box(0, -0.252, 2.694, 5.511, 0.821, 0.246, ASH, "ashlar")
    for x in (-3.823, 3.823):
        opening(m, x, 0.083, 3.549, 0.78, 4.49, 2, 6, IRON)
    m.angles.pop()
    m.angles.append((math.pi, 15.242, 21.324))
    for i in range(-3, 4):
        m.box(i * 3.842, -0.039, 3.71, 2.823, 0.141, 4.971, (123, 62, 45), "brick")
    m.box(6.311, -0.051, 0.114, 2.328, 0.242, 2.481, IRON, "paint")
    m.angles.pop()
    cupola(m)


def pipes(m, x, top):
    tube(m, x, -0.11, [(-0.17, 0.076), (top, 0.076)], BLUE, 7)
    m.box(x, -0.123, top - 0.178, 0.338, 0.306, 0.327, BLUE)
    for z in np.arange(1, top, 2.14):
        m.box(x, -0.092, z, 0.196, 0.213, 0.043, SLATE)


def grille(m, x, w):
    # Recessed car-park openings below the offices, with low segmental heads.
    z = 0.191
    m.box(x, -0.033, z, w, 0.105, 2.611, (40, 42, 39), "paint")
    for j in range(4):
        m.box(x, -0.102, z + 0.633 * j, w, 0.093, 0.071, PALE)
    for q in np.linspace(-w / 2, w / 2, max(3, round(w / 1.24))):
        m.box(x + q, -0.104, z, 0.057, 0.092, 2.654, PALE)
    for a, b in pairwise(np.linspace(-1, 1, 15)):
        p = [
            (x + 0.5 * w * t, -0.102, h)
            for t, h in (
                (a, 2.753),
                (b, 2.753),
                (b, 3.186 - 0.366 * b * b),
                (a, 3.186 - 0.366 * a * a),
            )
        ]
        m.poly(p, IRON)
        strip(
            m,
            (x + 0.5 * w * a, 3.193 - 0.366 * a * a),
            (x + 0.5 * w * b, 3.193 - 0.366 * b * b),
            0.139,
            0.084,
            PALE,
        )


def bow(m, x, w, levels):
    # Three facets of the projecting white oriel on a shallow curve.
    stations = [
        (x + w * u, d)
        for u, d in [(-0.5, -0.28), (-0.168, -0.657), (0.168, -0.657), (0.5, -0.28)]
    ]
    for (l, p), (r, q) in pairwise(stations):
        angle = math.atan2(q - p, r - l)
        span = math.hypot(q - p, r - l)
        m.angles.append((angle, (l + r) / 2, (p + q) / 2))
        m.box(0, 0.196, 3.578, span + 0.085, 0.459, levels * 3.438, PALE, "paint")
        for j in range(levels):
            opening(m, 0, 0.089, 4.247 + 3.438 * j, span - 0.147, 1.743, 2, 3, PALE)
            m.box(
                0, -0.04, 3.757 + 3.438 * j, span + 0.039, 0.097, 0.079, (192, 189, 175)
            )
        m.box(0, -0.011, 3.579 + levels * 3.438, span + 0.121, 0.53, 0.193, PALE)
        m.angles.pop()


def gable_end(m, w, z, top):
    for s in (-1, 1):
        strip(m, (s * w / 2, z), (0, top), 0.169, 0.19, PALE)
    m.box(0, -0.052, z - 0.182, w, 0.206, 0.206, PALE)
    for q in np.linspace(-w / 2 + 0.39, w / 2 - 0.39, 9):
        m.box(q, -0.079, z, 0.041, 0.051, (1 - 2 * abs(q) / w) * (top - z), ASH)


def seven(m):
    # Gable end is confirmed by the east court and the reciprocal view from
    # Harbour House. Retain the short diagonal western boundary.
    w = 23.463
    depth = 11.17
    m.box((w + 1.34) / 2, depth / 2, -0.85, w - 1.34, depth, 4.41, RED, "brick")
    m.box(
        (w + 1.34) / 2, depth / 2, 3.56, w - 1.34, depth, 7.351, (164, 121, 73), "brick"
    )
    m.box((w + 1.34) / 2, depth / 2, 10.91, w - 1.34, depth, 3.286, PALE, "paint")
    for a, b, c in [
        (-0.85, 3.56, RED),
        (3.56, 10.91, (164, 121, 73)),
        (10.91, 14.19, PALE),
    ]:
        m.poly([(0, 0, a), (1.34, 0, a), (1.34, 0, b), (0, 0, b)], c, "brick")
        m.poly([(1.34, depth, a), (0, 0, a), (0, 0, b), (1.34, depth, b)], c, "brick")
    # Ridge aligned along the long axis. The west gable tapers with the wall.
    for x in (0, w):
        sign = 1 if x == w else -1
        m.poly(
            [
                (x, 0, 14.18),
                (x if x else 1.34, depth, 14.18),
                (x if x else 0.67, depth / 2, 17.119),
            ][::sign],
            PALE,
        )
    for a, b in pairwise([0, 0.5, 1.0]):
        m.poly(
            [
                (u, depth * v, 17.119 - abs(v - 0.5) * 5.878)
                for u, v in ((a * 1.34, a), (w, a), (w, b), (b * 1.34, b))
            ],
            SLATE,
            "tile",
        )
    m.angles.append((math.pi / 2, w, depth / 2))
    gable_end(m, depth, 14.18, 17.119)
    m.ring(0, -0.071, 14.396, 0.912, 0.987, (201, 200, 192), 40)
    for sign in (-1, 1):
        q = sign * 2.376
        grille(m, q, 4.154)
        bow(m, q, 4.121, 2)
        opening(m, q, 0.077, 11.631, 2.423, 1.783, 4, 3)
        pipes(m, sign * 5.49, 14.18)
    m.angles.pop()
    m.angles.append((math.atan2(-depth, -1.34), 0.67, depth / 2))
    gable_end(m, math.hypot(1.34, depth), 14.18, 17.119)
    for sign in (-1, 1):
        q = sign * 2.376
        grille(m, q, 4.154)
        bow(m, q, 4.121, 2)
        opening(m, q, 0.077, 11.631, 2.423, 1.783, 4, 3)
    m.angles.pop()
    for i in range(2):
        m.angles.append((i * math.pi, w if i else 0, depth * i))
        for j in range(5):
            x = 2.44 + j * 4.577
            grille(m, x, 3.434)
            for h in (4.24, 7.678, 11.631):
                opening(m, x, 0.129, h, 3.082, 1.793, 4, 3)
        m.angles.pop()


def three(m):
    w, d = 43.945, 15.56
    m.box(w / 2, d / 2, -0.764, w, d, 4.36, (171, 127, 75), "brick")
    m.box(w / 2, d / 2, 3.587, w, d, 10.57, (159, 77, 50), "brick")
    m.angles.append((math.pi / 2, w, d / 2))
    gable(m, 0, -0.032, w + 0.045, d / 2, 14.15, 17.973, RED, "brick", SLATE)
    for i in (0, 1):
        m.angles.append((i * math.pi, 0, w * i))
        for side in (-1, 1):
            for h in (2.19, 5.178, 8.277, 11.376):
                m.ring(side * 4.898, -0.094, h, 0.348, 0.448, PALE, 24)
                m.ring(side * 4.898, -0.082, h, 0.01, 0.341, IRON, 24)
            for h in (0.466, 3.816, 7.166, 10.516):
                opening(m, side * 1.528, 0.083, h, 1.43, 2.82, 1, 3)
            strip(m, (side * d / 2, 14.15), (0, 17.973), 0.177, 0.191, PALE)
        m.angles.pop()
    m.angles.pop()
    for face in range(2):
        m.angles.append((math.pi * face, w * face, d * face))
        for j in (2.17, 3.582, 10.501):
            m.box(w / 2, -0.032, j, w, 0.074, 0.136, (97, 94, 82), "stone")
        for i in range(7):
            pipes(m, i * w / 6, 14.224)
        for j in range(6):
            x = w * (j + 0.5) / 6
            half = w / 12
            gable(m, x, -0.157, 4.932, half, 14.122, 16.813, RED, "brick", SLATE)
            for s in (-1, 1):
                strip(m, (x + s * half, 14.122), (x, 16.813), 0.205, 0.163, PALE)
            if not face and j >= 3:
                grille(m, x, 5.64)
                bow(m, x, 5.572, 3)
                # Curved upper fanlight above each bowed bay.
                for a, b in pairwise(np.linspace(-1, 1, 15)):
                    z1, z2 = 14.977 - 0.851 * a * a, 14.977 - 0.851 * b * b
                    m.poly(
                        [
                            (x + 2.78 * t, -0.474, z)
                            for t, z in ((a, 14.081), (b, 14.081), (b, z2), (a, z1))
                        ],
                        GLAZING,
                    )
                    strip(m, (x + 2.78 * a, z1), (x + 2.78 * b, z2), 0.523, 0.073, PALE)
                    strip(
                        m, (x + 2.78 * a, 14.071), (x + 2.78 * a, z1), 0.52, 0.043, PALE
                    )
            else:
                # Three paired gables with white truss strips in the Facey view.
                strip(m, (x, 14.122), (x, 16.773), 0.196, 0.117, PALE)
                strip(m, (x - half, 14.122), (x + half, 14.122), 0.196, 0.091, PALE)
                for s in (-1, 1):
                    strip(m, (x, 14.122), (x + s * 1.72, 15.529), 0.196, 0.1, PALE)
                    q = x + s * 1.619
                    grille(m, q, 2.488)
                    for h in (4.389, 7.826, 11.263):
                        opening(m, q, 0.083, h, 2.306, 1.792, 3, 2)
                        if h < 10:
                            m.box(q, -0.169, h - 0.23, 2.43, 0.144, 0.202, PALE)
                    for a, b in pairwise(np.linspace(-1, 1, 7)):
                        m.poly(
                            [
                                (q + 1.182 * t, -0.142, z)
                                for t, z in (
                                    (a, 13.062),
                                    (b, 13.062),
                                    (b, 13.448 - 0.342 * b * b),
                                    (a, 13.448 - 0.342 * a * a),
                                )
                            ],
                            GLAZING,
                            "paint",
                        )
                        strip(
                            m,
                            (q + 1.182 * a, 13.448 - 0.342 * a * a),
                            (q + 1.182 * b, 13.448 - 0.342 * b * b),
                            0.185,
                            0.041,
                            PALE,
                        )
        m.angles.pop()


def build(m, key):
    # Survey primaries are the north-west corner of O015 and the south-west
    # corners of O012 and O014. Z is the archived terrain anchor in metres ODN.
    x, y, z, yaw, builder = {
        HOUSE: (-971.05, 75.41, 3.52, -1.851839771645783, harbour),
        SEVEN: (-956.90, 21.46, 3.54, -0.07039630330623667, seven),
        THREE: (-941.91, 48.48, 3.53, -0.27070320640449425, three),
    }[key]
    site = Site(x, y, z, yaw)
    builder(site)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
