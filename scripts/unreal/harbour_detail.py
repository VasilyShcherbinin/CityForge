"""Additive hotel glazing, balcony and jetty study in the v2 GLB frame."""

from math import ceil, cos, pi, radians, sin

import numpy as np
from union_castle import Geometry

ORIGIN = np.array([-115.1, -36.68, 4.16])
YAW = radians(6.5)
FRAME = (46, 53, 58)
CAP = (133, 146, 150)
WHITE = (225, 223, 213)
WOOD = (143, 110, 82)
CURTAINS = [(197, 186, 165), (143, 147, 141), (104, 118, 128), (170, 165, 151)]
# Storey face limits, half-width and exposed heights from the released hotel mesh.
LEVELS = [
    (-47.45, 41.2, 8.08, 0, 3.59),
    (-48.45, 41.35, 8.08, 4.2, 10.29),
    (-48.45, 32.35, 9.3, 10.9, 13.49),
    (-48.45, 27.35, 9.3, 14.1, 16.69),
    (-47.45, 22.35, 9.3, 17.3, 19.89),
    (-17.45, 17.35, 8.8, 20.5, 23.29),
]


def elevations(m):
    b = m.box
    rng = np.random.default_rng(508688901)
    for level, (a, end, w, z, top) in enumerate(LEVELS):
        bays = ceil((end - a - 2) / 3.9)
        step = (end - a - 2) / bays
        for side in [-1, 1]:
            # Head and sill channels just clear the existing tinted spandrels.
            for h in [z + 0.07, top - 0.14]:
                b(
                    (a + end) / 2,
                    side * (w + 0.105),
                    h,
                    end - a - 1.46,
                    0.092,
                    0.09,
                    CAP,
                    "paint",
                )
            for j in range(bays):
                x = a + 1 + j * step
                # Split the large commercial panes. Keep the two original
                # extrusion lines at the beginning and middle of each bay.
                if level in (0, 1, 5):
                    for f in [0.26, 0.76]:
                        b(
                            x + step * f,
                            side * (w + 0.133),
                            z + 0.07,
                            0.044,
                            0.084,
                            top - z - 0.14,
                            FRAME,
                            "paint",
                        )
                    if level == 1 and j % 3 == 0:
                        b(
                            x + 0.11,
                            side * (w + 0.19),
                            z,
                            0.29,
                            0.24,
                            top - z,
                            CAP,
                            "paint",
                        )
                    if level == 0:
                        b(
                            x + step / 2,
                            side * (w + 0.132),
                            z + 2.52,
                            step,
                            0.086,
                            0.088,
                            FRAME,
                            "paint",
                        )
                # Pleated blackout drapes visible behind guest-room glazing.
                if level in [2, 3, 4] and rng.random() < 0.64:
                    tone = np.array(CURTAINS[int(rng.integers(4))])
                    right = x + step - 0.18
                    width = float(rng.choice([0.41, 0.72, 1.13, 1.47]))
                    b(
                        right - width / 2,
                        side * (w + 0.102),
                        z + 0.17,
                        width,
                        0.036,
                        top - z - 0.36,
                        tone,
                        "plain",
                    )
                    for dx in np.arange(0.04, width, 0.145):
                        b(
                            right - dx,
                            side * (w + 0.132),
                            z + 0.17,
                            0.05,
                            0.04,
                            top - z - 0.36,
                            tone * 0.83,
                            "paint",
                        )
                if level == 5 or (level == 1 and x > 30):
                    b(
                        x + step * 0.17,
                        side * (w + 0.088),
                        z + 0.15,
                        step * 0.25,
                        0.05,
                        top - z - 0.34,
                        (96, 122, 135),
                        "glass",
                    )
            if level == 1:
                for x in [0, 9.3, 38.2]:
                    b(x, side * 9.13, 0, 0.38, 0.42, 10.23, WHITE, "plain")
                    b(x, side * 9.13, 0.01, 0.51, 0.53, 0.27, CAP, "paint")
        # Bow ballroom and penthouse curtain wall. More closely spaced
        # mullions on the curved end than on the guest room elevations.
        pitch = (2 * w - 2) / 11
        for j in range(11):
            y = 1 - w + pitch * (j + 0.5)
            if level in (0, 1, 5):
                b(end + 0.106, y, z + 0.08, 0.083, 0.034, top - z - 0.16, CAP, "paint")
            elif j in (1, 3, 6, 9):
                b(
                    end + 0.089,
                    y + 0.37,
                    z + 0.14,
                    0.065,
                    0.38,
                    top - z - 0.27,
                    CURTAINS[j % 4],
                    "plain",
                )
        for h in [z + 0.1, top - 0.18] + ([z + 1.28, z + 4.64] if level == 1 else []):
            b(end + 0.101, 0, h, 0.094, 2 * w - 1.42, 0.094, FRAME, "paint")
    for roof, front, width in [
        (4.24, 50, 10.54),
        (10.94, 43, 11),
        (14.14, 34, 11),
        (17.34, 29, 11),
        (20.54, 24, 11),
    ]:
        # Bases for the existing glass-guard stanchions and deck separation.
        b(front - 0.23, 0, roof, 0.132, 2 * width - 4.1, 0.125, CAP, "paint")
        for side in (-1, 1):
            aft = 37.1 if roof == 4.24 else -46.8
            tip = front - 2.1
            b(
                (aft + tip) / 2,
                side * (width - 0.23),
                roof,
                tip - aft,
                0.134,
                0.106,
                CAP,
                "paint",
            )
        for y in np.linspace(-width + 2.1, width - 2.1, 14):
            b(
                front - 0.224,
                y,
                roof + 0.125,
                0.042,
                0.024,
                0.87,
                (155, 168, 171),
                "paint",
            )
    # Vent covers over the existing four-by-four cooling array.
    for x in [6, 9, 12, 15]:
        for y in [-4, -1.4, 1.4, 4]:
            for t in np.linspace(-0.58, 0.58, 8):
                b(
                    x + t,
                    y,
                    25.003,
                    0.046,
                    2 * (0.66**2 - t * t) ** 0.5,
                    0.024,
                    CAP,
                    "paint",
                )


def jetty(m):
    # Aerial view 7 shows a row of recliners on the curved jetty tip,
    # low tables and turquoise banquettes at the land end of the terrace.
    b = m.box
    for side in (-1, 1):
        b(49, side * 8.42, -0.16, 5.7, 0.91, 0.57, WOOD, "plain")
        b(49, side * 8.42, 0.41, 5.7, 0.89, 0.16, (52, 155, 156), "paint")
        b(49, side * 8.79, 0.55, 5.7, 0.17, 0.48, (45, 145, 153), "paint")
        for j in range(5):
            b(
                46.8 + 1.1 * j,
                side * 8.27,
                0.56,
                0.77,
                0.29,
                0.37,
                [(48, 81, 89), WHITE][j % 2],
                "plain",
            )
    for y in (-5.3, -2.15, 1.0, 4.15, 7.3):
        for x in (47.4, 51.43):
            b(x, y, -0.12, 0.26, 0.26, 0.78, FRAME, "paint")
            b(x, y, 0.66, 1.27, 0.85, 0.092, WOOD, "plain")
            for side in (-1, 1):
                b(x, y + side * 0.865, -0.11, 0.78, 0.65, 0.49, FRAME, "paint")
                b(x, y + side * 0.865, 0.38, 0.8, 0.66, 0.14, (84, 129, 135), "plain")
                b(x, y + side * 1.14, 0.49, 0.8, 0.1, 0.41, WOOD, "plain")
    for theta in np.linspace(-0.93, 0.93, 5):
        x = 50 + 8.15 * cos(theta)
        y = 1 + 8.15 * sin(theta)
        m.angles.append((theta, x, y))
        b(0, 0, -0.16, 1.62, 1.93, 0.52, WOOD, "plain")
        b(0, 0, 0.36, 1.61, 1.91, 0.18, (206, 190, 164), "plain")
        b(0.59, 0, 0.53, 0.38, 1.63, 0.22, (222, 213, 198), "plain")
        for angle in np.linspace(-pi / 2, pi / 2, 17):
            b(
                0.69 * cos(angle),
                sin(angle),
                0.46,
                0.16,
                0.15,
                0.36 + 0.3 * cos(angle),
                WOOD,
                "plain",
            )
        m.angles.pop()


def build():
    model = Geometry()
    model.angles.append((YAW, *ORIGIN[:2]))
    elevations(model)
    jetty(model)
    model.angles.pop()
    for faces in model.parts.values():
        for points, _ in faces:
            points[:, 2] += ORIGIN[2]
    return model
