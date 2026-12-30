"""Shop interiors, west-side awnings and the former White House, Above Bar."""

import math

import numpy as np
from benchmark_retail import BLACK, STEEL, WHITE, canopy, ink
from centre_export import OUT, letters
from centre_parade import Wall

OAK = (158, 107, 67)
BONE = (210, 201, 181)
PAPER = (228, 227, 217)
COAL = (40, 37, 37)
BLUE = (21, 88, 127)


def rooms(m, row):
    w = Wall(m, row, letters)
    c = w.start(13, 0) / 2
    # Reclose the removed full-height brick backing above and beside the shops.
    w.box(c, 0.048, 3.36, 2 * c, 0.178, 12.50, (178, 89, 58), "brick")
    for lo, hi in [(-c, -5.068), (1.628, 2.012), (8.708, c)]:
        w.box(
            c + (lo + hi) / 2,
            0.048,
            -0.18,
            hi - lo,
            0.178,
            3.54,
            (178, 89, 58),
            "brick",
        )
    for offset, bakery in [(-1.72, False), (5.36, True)]:
        m.angles.append((0, c + offset, 0))
        room(w, bakery)
        m.angles.pop()
    m.angles.pop()


def room(w, bakery):
    # Negative depth goes into the shop. Preserve the original metal frames,
    # doors, hanging signs and handles on the street side.
    b = w.box

    def box(x, d, z, width, thick, h, color):
        b(x, d, z, width, thick, h, color, "room")

    accent = BLUE if bakery else (39, 121, 139)
    w.panel(
        [(-3.36, 0), (3.36, 0), (3.36, 3.414), (-3.36, 3.414)],
        0.319,
        (42, 58, 65),
        "pane",
    )
    b(0, 0.205, -0.18, 6.75, 0.217, 0.31, COAL)
    for side in (-1, 1):
        box(3.35 * side, -2.18, 0, 0.092, 4.978, 3.43, BONE)
        box(3.28 * side, -2.19, 0.04, 0.072, 4.946, 0.145, COAL)
        b(3.362 * side, 0.24, 0.0, 0.08, 0.159, 3.43, STEEL)
        b(side * 1.046, 0.392, 0.12, 0.116, 0.158, 2.377, STEEL)
        b(side * 0.063, 0.392, 0.12, 0.091, 0.158, 2.377, STEEL)
    box(0, -4.65, 0, 6.73, 0.109, 3.46, BONE)
    box(0, -2.15, 3.38, 6.72, 5.02, 0.123, (169, 165, 159))
    # A dark ceiling edge and gasket just inside the mullions.
    box(0, 0.15, 3.178, 6.58, 0.067, 0.203, COAL)
    for i in range(7):
        box((i - 3) * 1.119, 0.296, 0.123, 0.084, 0.029, 3.279, (40, 44, 46))
    for i in range(11):
        box(
            (i - 5) * 0.61,
            -2.15,
            -0.05,
            0.606,
            5,
            0.135,
            (104 + i % 3 * 6, 91 + i % 3 * 5, 82),
        )
    for d in [-0.56, -2.04, -3.6]:
        for x in [-2.4, -0.8, 0.8, 2.4]:
            box(x, d, 3.334, 1.08, 0.215, 0.046, COAL)
            b(x, d, 3.31, 1.032, 0.158, 0.025, (255, 236, 202), "lamp")
    box(0, -4.57, 0.0, 6.59, 0.041, 1.4, OAK)
    box(0, -4.56, 2.69, 6.59, 0.065, 0.674, accent)
    rng = np.random.default_rng(119)
    if bakery:
        # Rear menu lightboxes and a glass-fronted servery.
        for x in (-2.3, -1.1, 0.1, 1.3):
            box(x, -4.48, 1.87, 1.12, 0.15, 1.04, COAL)
            box(x, -4.39, 1.91, 1.05, 0.043, 0.952, BLUE)
            for j in range(8):
                box(
                    x - 0.097,
                    -4.35,
                    2.03 + j * 0.096,
                    rng.uniform(0.47, 0.744),
                    0.02,
                    0.022,
                    PAPER,
                )
                box(x + 0.407, -4.35, 2.03 + j * 0.096, 0.082, 0.02, 0.025, PAPER)
        box(-0.633, -2.12, 0.08, 4.328, 0.845, 0.916, OAK)
        for j in range(54):
            box(
                -2.73 + j * 0.079,
                -1.679,
                0.132,
                0.063,
                0.063,
                0.76,
                (133 + j % 4 * 11, 90, 58),
            )
        for z in [0.977, 1.24, 1.49]:
            box(-0.64, -2.13, z, 4.39, 0.89, 0.055, STEEL)
            if z > 1.4:
                break
            for j in range(17):
                box(-2.629 + j * 0.25, -1.912, z + 0.07, 0.226, 0.335, 0.037, COAL)
                for k in range(2):
                    box(
                        -2.682 + j * 0.25 + k * 0.105,
                        -1.85,
                        z + 0.117,
                        0.089,
                        0.217,
                        0.074,
                        (int(rng.integers(171, 238)), 135, 54),
                    )
        for x in np.linspace(-2.8, 1.52, 5):
            box(x, -1.723, 0.99, 0.028, 0.047, 0.516, COAL)
        for x in (2.41, -3.0):
            box(x, -1.67, 0.09, 0.69, 1.79, 2.1, COAL)
            for k in range(5):
                box(x, -0.742, 0.481 + k * 0.332, 0.658, 0.08, 0.044, PAPER)
                for side in [-1, 1]:
                    for j in range(3):
                        box(
                            x + side * (0.048 + j * 0.098),
                            -0.754,
                            0.529 + k * 0.332,
                            0.078,
                            0.092,
                            0.204,
                            [BLUE, (156, 49, 28), (235, 195, 96)][(j + k) % 3],
                        )
        # Backlit menu headers and paper bags by the till.
        for x in (-2.3, -1.1, 0.1, 1.3):
            b(x, -4.296, 2.736, 0.91, 0.031, 0.041, (254, 221, 161), "lamp")
        for i in range(8):
            box(
                -2.58 + 0.118 * i,
                -1.895,
                1.577,
                0.096,
                0.156,
                0.17 + i % 3 * 0.017,
                (192, 148, 96),
            )
        for x in (-0.44, 0.85):
            box(x, -2.064, 1.549, 0.089, 0.11, 0.22, COAL)
            box(x, -2.033, 1.669, 0.41, 0.121, 0.262, COAL)
            box(x, -1.956, 1.704, 0.356, 0.037, 0.193, BLUE)
        for dx in [-0.22, 0.04]:
            b(dx - 1.43, 0.671, 3.77, 0.21, 0.029, 0.21, (225, 142, 41))
            b(dx - 1.43, 0.671, 4.01, 0.21, 0.029, 0.21, (225, 142, 41))
    else:
        for x in (-2.09, 0, 2.09):
            box(x, -2.54, 0.137, 1.586, 0.733, 0.732, OAK)
            box(x, -2.54, 0.87, 1.721, 0.82, 0.066, PAPER)
            box(x, -2.63, 0.919, 0.115, 0.115, 0.26, COAL)
            box(x, -2.654, 1.04, 0.603, 0.079, 0.38, COAL)
            box(x, -3.236, 0.47, 0.57, 0.392, 0.67, BLUE)
            box(x, -4.46, 1.433, 1.48, 0.121, 1.562, WHITE)
            box(x, -4.37, 1.621, 1.27, 0.042, 1.184, (91, 165, 198))
            box(x, -4.337, 1.608, 1.27, 0.043, 0.394, (206, 186, 132))
            for j in range(4):
                box(x, -4.29, 2.506 + j * 0.071, 0.814 - j * 0.048, 0.032, 0.021, PAPER)
        # Brochure carousel and an illuminated exchange-rate board.
        box(2.73, -0.43, 0.094, 0.684, 0.454, 1.414, COAL)
        for i in range(4):
            for j in range(3):
                box(
                    2.73 + 0.195 * (j - 1),
                    -0.18,
                    0.383 + i * 0.276,
                    0.166,
                    0.079,
                    0.247,
                    [PAPER, BLUE, (190, 116, 53), accent][(i + j) % 4],
                )
            box(2.73, -0.115, 0.36 + i * 0.276, 0.65, 0.042, 0.061, STEEL)
        box(1.49, -1.213, 1.62, 0.947, 0.071, 1.072, COAL)
        for side in (-1, 1):
            box(1.49 + side * 0.33, -1.2, 2.69, 0.015, 0.025, 0.701, STEEL)
        for k in range(7):
            for j in (-1, 1):
                b(
                    1.49 + j * 0.208,
                    -1.16,
                    1.786 + k * 0.118,
                    0.19,
                    0.023,
                    0.018,
                    (254, 201, 98),
                    "lamp",
                )
        for j in range(17):
            box(-3.11 + j * 0.389, -0.51, 3.025, 0.355, 0.085, 0.039, STEEL)


def parfait(m, row):
    w = Wall(m, row, letters)
    w.z = row["eye_ground"] - 0.09
    a, b = w.points[:2]
    delta = b - a
    width = np.linalg.norm(delta)
    m.angles.append((math.atan2(delta[1], delta[0]), *((a + b) / 2)))
    b = w.box
    pitch = width / 5.55
    chalk = (214, 207, 187)
    dark = (43, 43, 45)
    for side in [-1, 1]:
        x = side * (width / 2 - 0.16)
        b(x, 0.207, 4.99, 0.28, 0.136, 6.09, chalk)
        b(x, 0.382, 5.02, 0.064, 0.069, 6.142, dark)
        for z in (5.15, 6.93, 8.27, 10.04):
            b(x, 0.345, z, 0.119, 0.094, 0.056, (85, 79, 70))
        b(x, 0.561, 4.598, 0.285, 0.12, 0.195, WHITE)
        b(x, 0.636, 4.627, 0.17, 0.036, 0.038, BLUE)
        b(x, 0.652, 4.438, 0.281, 0.135, 0.045, COAL)
    for z, h, d in (
        (4.995, 0.071, 0.682),
        (5.065, 0.045, 0.584),
        (10.805, 0.152, 0.387),
        (11.021, 0.091, 0.456),
    ):
        b(0, d, z, width, 0.154, h, chalk if z > 10 else (67, 65, 62))
    for i in range(-2, 3):
        x = i * pitch
        for z in (5.22, 8.48):
            for s in (-1, 1):
                b(x + s * 0.559, 0.261, z, 0.079, 0.17, 2.151, (119, 72, 56), "brick")
                b(x + s * 0.504, 0.293, z, 0.053, 0.079, 2.15, chalk)
            b(x, 0.319, z - 0.106, 1.235, 0.258, 0.084, (167, 157, 138))
            b(x, 0.386, z - 0.158, 1.13, 0.076, 0.052, (129, 120, 105))
            b(x, 0.306, z + 1.074, 1.071, 0.086, 0.065, WHITE)
            for j in range(-5, 6):
                a = j * 0.104
                u = j * 0.125
                w.panel(
                    [
                        (x + a - 0.048, z + 2.167),
                        (x + a + 0.048, z + 2.167),
                        (x + u + 0.06, z + 2.396),
                        (x + u - 0.06, z + 2.396),
                    ],
                    0.279,
                    (163 + 5 * (j % 4), 81, 52),
                    "paint",
                )
            # Partially closed pale blinds in the first-floor photograph.
            if z < 6 and i != -2:
                for k in range([12, 14, 8, 13][i + 1]):
                    for dx in (-0.337, 0, 0.337):
                        b(
                            x + dx,
                            0.218,
                            z + 2.096 - k * 0.069,
                            0.277,
                            0.012,
                            0.059,
                            (165, 164, 153),
                        )
    for i in range(-2, 2):
        x = pitch * (i + 0.5)
        for j in range(14):
            a = math.pi * j / 13
            b(
                x + 0.214 * math.cos(a),
                0.42 + 0.219 * math.sin(a),
                3.726,
                0.024,
                0.039,
                0.157,
                (72, 70, 69),
            )
        for k in range(3):
            b(x, 0.631, 3.694 + k * 0.056, 0.384, 0.037, 0.023, (70, 68, 65))
    for i in range(-2, 2):
        b(pitch * i, 0.285, 2.591, 1.451, 0.092, 0.09, dark)
        b(pitch * i, 0.265, 0.124, 1.443, 0.078, 0.134, dark)
    x = pitch * 2
    b(x, 0.371, 3.135, 1.177, 0.036, 0.009, (80, 72, 69))
    ink(w, "PROJECT", x, 0.376, 3.041, 0.514, 0.089, BLACK)
    b(x + 0.971, 0.319, 1.029, 0.407, 0.036, 0.731, PAPER)
    for k in range(9):
        b(x + 0.971, 0.346, 1.304 + k * 0.042, 0.292, 0.021, 0.012, STEEL)
    m.angles.pop()


def slug(m, row):
    # C181. Match the centre frontage plane by its existing fascia.
    import json

    key = row["id"]
    width = json.loads((OUT / "index.json").read_bytes())[key]["width"]
    with np.load(OUT / "sites.npz") as f:
        a, b, c = f[key].transpose(1, 0, 2)
        ids = np.where(
            (abs(a[:, 2] - b[:, 2]) < 0.001)
            & (abs(np.linalg.norm(a[:, :2] - b[:, :2], axis=1) - width) < 0.012)
            & (b[:, 1] > a[:, 1])
            & (c[:, 2] - a[:, 2] > 0.5)
            & (c[:, 2] - a[:, 2] < 1.1)
        )[0]
        (j,) = ids
        delta = b[j, :2] - a[j, :2]
        centre = (a[j, :2] + b[j, :2]) * 0.5 - 0.30 * delta[::-1] * [1, -1] / width
        w = Wall(m, row, letters)
        w.z = a[j, 2]
    m.angles.append((math.atan2(delta[1], delta[0]), *centre))
    for i in range(3):
        x = (i - 1.39) * width * 0.235
        canopy(
            w, x, 0.435, -0.135, width * 0.225, 1.416, 0.644, (93, 45, 60), (99, 49, 64)
        )
        ink(w, "SLUG & LETTUCE", x, 1.888, -0.852, 1.188, 0.117, PAPER)
    m.angles.pop()
