"""Bespoke elevation elements in local wall coordinates. Negative Y faces the viewer."""

import math

import numpy as np

PALE = (228, 223, 208)
METAL = (39, 48, 55)
SKY = (53, 88, 104)
SLATE = (77, 80, 81)


def details(m, j, w, z, h, bar, letters):
    def strut(a, b, thickness, col, y=0.365, role="paint"):
        a, b = np.array(a), np.array(b)
        u = (b - a) / np.linalg.norm(b - a)
        v = u[::-1] * [1, -1] * thickness / 2
        m.poly([(x, -y, z + r) for x, r in (a + v, b + v, b - v, a - v)], col, role)

    def gable(x, width, base, height, timber):
        a = (x - width / 2, base)
        b = (x, base + height)
        c = (x + width / 2, base)
        m.poly(
            [(u, -0.32, z + t) for u, t in (a, c, b)],
            PALE if timber else (156, 80, 51),
            "plain" if timber else "brick",
        )
        for side in [a, c]:
            strut(side, b, 0.19, METAL if timber else PALE)
        bar(x, 0.32, base - 0.14, width, 0.2, 0.155, METAL if timber else PALE)
        if timber:
            for dx in np.linspace(-0.4, 0.4, 7):
                bar(
                    x + dx * width,
                    0.35,
                    base,
                    0.125,
                    0.08,
                    height * (1 - 2 * abs(dx)),
                    METAL,
                )

    def balcony(x, width, bottom):
        bar(x, 0.36, bottom, width, 0.64, 0.135, PALE)
        bar(x, 0.649, bottom + 1.01, width, 0.052, 0.057, METAL)
        for dx in np.linspace(-width / 2, width / 2, round(width / 0.17)):
            bar(x + dx, 0.65, bottom + 0.12, 0.026, 0.026, 0.9, METAL)

    if j in (108, 112, 115, 118, 121):
        balcony(0, w * 0.89, h * 0.253)
        for side in (-1, 1):
            bar(side * (w / 2 - 0.18), 0.185, 0, 0.35, 0.21, h, PALE)
        bar(0, 0.2, h * 0.74, w, 0.31, 0.19, PALE)
    if j in (0, 15):
        for x in np.linspace(-w / 2 + 1.66, w / 2 - 1.66, max(1, round(w / 4.6))):
            bar(x, 0.51, 0.06, 2.32, 0.94, 2.98, PALE)
            for dx in (-0.68, 0, 0.68):
                bar(x + dx, 1.0, 0.65, 0.58, 0.073, 1.84, SKY, "glass")
                bar(x + dx, 1.05, 1.56, 0.61, 0.042, 0.06, PALE)
            bar(x, 0.6, 3.03, 2.58, 1.18, 0.16, SLATE)
        bar(0, 0.21, h - 0.4, w, 0.29, 0.14, PALE)
        # Shed dormers just behind the parapet. Keep the existing main pitches.
        for x in np.linspace(-w / 2 + 1.63, w / 2 - 1.63, max(2, round(w / 3.7))):
            bar(x, -1.46, h - 0.17, 1.51, 2.01, 1.69, (137, 64, 49), "brick")
            bar(x, -0.41, h + 0.18, 1.35, 0.12, 1.23, PALE)
            bar(x, -0.335, h + 0.28, 1.18, 0.055, 1.01, SKY, "glass")
            bar(x, -0.298, h + 0.24, 0.056, 0.057, 1.08, PALE)
            bar(x, -1.34, h + 1.5, 1.79, 2.21, 0.125, SLATE)
        if w > 7.8:
            bar(0, 0.265, 0.0, 1.08, 0.11, 2.15, (49, 61, 54))
            for theta in np.linspace(0, math.pi, 17)[:-1]:

                def arch(t):
                    return (0.55 * math.cos(t), 2.15 + 0.55 * math.sin(t))

                strut(arch(theta), arch(theta + math.pi / 16), 0.123, PALE, 0.356)
                m.poly(
                    [
                        (0, -0.32, z + 2.14),
                        *[
                            (x, -0.32, z + v)
                            for x, v in [arch(theta), arch(theta + math.pi / 16)]
                        ],
                    ],
                    SKY,
                    "plain",
                )
    if j == 16:
        for x in np.linspace(-w / 2, w / 2, round(w / 0.34)):
            bar(x, 0.142, h, 0.116, 0.153, 0.52, PALE)
        bar(0, 0.14, h + 0.52, w + 0.2, 0.224, 0.121, PALE)
    if j == 146:
        for x in (-w / 4, w / 4):
            gable(x, w / 2, h - 0.38, 2.05, True)
    if j in (183, 187, 185):
        gable(0, w * 0.6, h - 0.3, 1.98, False)
    if j == 192:
        for x in (-w * 0.26, w * 0.26):
            for side in (-1, 1):
                bar(x + side * 1.08, 0.8, 0, 0.22, 0.23, 3.13, PALE)
            bar(x, 0.56, 3.13, 2.7, 1.22, 0.31, PALE)
    if j == 175:
        bar(0, 1.51, h - 0.41, w + 2.9, 3.25, 0.23, PALE)
        for x in (-w * 0.43, w * 0.43):
            bar(x, 0.53, -0.4, 0.15, 0.15, h + 2.79, PALE)
            for dx in (-1, 1):
                strut((x, h + 2.2), (x + dx * 2.0, h - 0.33), 0.056, PALE, 0.54)
    if j in (53, 67, 145, 169, 230, 244):
        colour = {53: (112, 22, 44), 230: (40, 79, 54), 244: (160, 36, 42)}.get(j, PALE)
        width = min(w, 14)
        z0 = {53: 3.08, 67: 2.85, 145: 3.34, 169: 4.65}.get(j, 2.86)
        bar(0, 0.64, z0, width, 1.38, 0.11, colour)
        if j == 145:
            bar(0, 0.27, z0 + 0.11, width, 0.38, 0.74, METAL)
            letters(m, "ABOVE BAR CHURCH", width, z + z0 + 0.49, 0.58, 0.47)
    if j == 245:
        bar(0, 0.264, 0, w, 0.15, h, (207, 209, 202), "plain")
        count = max(3, round(w / 3))
        for k in range(count):
            x = -w / 2 + w * (k + 0.5) / count
            bar(x, 0.36, h * 0.13, 0.41, 0.087, h * 0.73, SKY, "glass")
        for x in np.linspace(-w / 2, w / 2 - h * 0.71, 5):
            strut((x, 0.14), (x + h * 0.71, h), 0.61, (126, 141, 145), 0.43)
    # Curved bays framed by metal ribs, sampled on a shallow circular segment.
    if j in (126, 186, 192, 208, 222):
        radius = {126: 4.1, 186: 3.9, 192: 1.77, 208: 6.6, 222: 7.7}[j]
        x0 = 0 if j != 222 else 6.1
        height = {192: h - 0.5, 208: 9.8, 222: h - 1.4}.get(j, h)
        for k in range(14):
            a, b = np.linspace(-1.18, 1.18, 15)[k : k + 2]

            def point(u, base, x0=x0, radius=radius):
                return (
                    x0 + math.sin(u) * radius,
                    -0.26 - (math.cos(u) - 0.36) * radius * 0.46,
                    z + base,
                )

            m.poly(
                [point(a, 0.31), point(b, 0.31), point(b, height), point(a, height)],
                SKY,
                "glass",
            )
            x, y, _ = point(a, 0)
            bar(x, -y, 0.31, 0.072, 0.085, height - 0.3, PALE)
            for dz in np.linspace(0.4, height, round(height / 3.45) + 1):
                m.poly(
                    [
                        (x, y - 0.041, v)
                        for x, y, v in [
                            point(a, dz - 0.26),
                            point(b, dz - 0.26),
                            point(b, dz),
                            point(a, dz),
                        ]
                    ],
                    PALE,
                    "paint",
                )
            m.poly(
                [(x0, -0.17, z + height), point(a, height), point(b, height)],
                SLATE,
                "plain",
            )
        if j == 186:
            for dx in (-4.18, 4.18):
                bar(dx, 0.53, 0, 1.12, 1.36, h + 0.71, PALE)
        if j == 208:
            bar(0, 1.59, 9.36, 15.8, 3.7, 0.21, PALE)
            for dx in range(-7, 8):
                bar(dx, 1.83, 9.59, 0.095, 3.95, 0.15, METAL)
        if j == 222:
            for k in range(18):
                a, b = np.linspace(0, math.pi, 19)[k : k + 2]
                m.poly(
                    [
                        (6.1 + 7.73 * math.cos(u), depth, z + h + 2.4 * math.sin(u))
                        for depth, u in [(-1.85, b), (-1.85, a), (9.1, a), (9.1, b)]
                    ],
                    (148, 157, 159),
                    "plain",
                )
    if j == 192:
        for dx in (-0.26 * w, 0.26 * w):
            bar(dx, 0.26, -0.06, 1.47, 0.11, 2.88, METAL)
            bar(dx, 0.33, 2.34, 1.47, 0.12, 0.11, PALE)
    if j in (132, 199):
        bar(0, 0.396, h - 0.6, w + 0.22, 0.61, 0.51, PALE)
        bar(0, 0.27, 3.55, w, 0.42, 0.33, PALE)
        for s in (-1, 1):
            bar(s * (w / 2 - 0.19), 0.23, 0, 0.38, 0.32, h, PALE)
    if j in (206, 208, 232):
        for x in np.linspace(-w / 2, w / 2, round(w / 3.15) + 1):
            bar(x, 0.22, 0, 0.22, 0.16, h, PALE)
        for end in (-1, 1):
            bar(end * (w / 2 - 1.14), 0.23, 0, 2.27, 0.26, h, (143, 78, 54), "brick")
    if j == 133:
        bar(0, 0.265, 0, w, 0.11, h, (187, 150, 98), "brick")
        for x in np.linspace(-w / 2 + 1.25, w / 2 - 1.25, 10):
            for dx in (-0.45, 0.45):
                bar(x + dx, 0.357, 4.1, 0.49, 0.12, h - 5.4, SKY, "glass")
            for z0 in np.arange(4.1, h - 1, 3.5):
                bar(x, 0.421, z0, 1.81, 0.14, 0.49, PALE)
        for x in (-6.5, 0, 6.5):
            bar(x, 0.361, 0, 5.1, 0.12, 3.65, METAL)
        bar(0, -2.4, h - 0.06, w * 0.41, 5.3, 1.71, SLATE)
    if j in (207, 210):
        bar(0, 0.43, 0, w, 0.61, 7.21, (186, 163, 134), "brick")
        for x in np.linspace(-w / 2 + 1.55, w / 2 - 1.55, 5):
            for dx in (-0.48, 0.48):
                bar(x + dx, 0.77, 0.07, 0.83, 0.054, 6.58, METAL, "glass")
        bar(0, 0.59, 7.18, w, 0.81, 0.36, PALE)
        if j == 207:
            bar(0, 0.88, 3.04, w, 0.25, 0.96, METAL)
            letters(m, "SHARKEYS", w, z + 3.54, 0.98, 1.026)
    if j == 136:
        bar(0, 0.81, 0, 6, 1.72, 3.39, METAL)
        for dx in (-2.1, -0.71, 0.71, 2.1):
            bar(dx, 1.697, 0.05, 1.31, 0.069, 3.14, SKY, "glass")
        bar(0, 1.18, 3.31, 7.94, 2.63, 0.14, PALE)
        for dx in (-1, 1):
            strut((dx * 3.94, 3.4), (0, 3.71), 0.087, PALE, 2.51)
    if j == 226:
        bar(0, 0.265, 3.86, w, 0.135, h - 3.9, (92, 115, 102))
        for x in np.linspace(-w / 2 + 0.43, w / 2 - 0.43, 7):
            bar(x, 0.4, 3.86, 0.28, 0.29, h - 3.8, PALE)
        for i in range(3):
            for x in np.linspace(-w / 2 + w / 12, w / 2 - w / 12, 6):
                for dx in (-w / 24, w / 24):
                    bar(
                        x + dx,
                        0.36,
                        4.48 + i * 2.91,
                        w / 12 - 0.15,
                        0.049,
                        1.62,
                        SKY,
                        "glass",
                    )
        bar(0, 0.42, 3.84, w, 0.52, 0.54, PALE)

    if j == 153:
        for x in np.arange(-w / 2 + 2.4, w / 2 - 2.2, 4.8):
            bar(x - 2.25, 0.23, 0, 0.42, 0.25, h, (142, 70, 53), "brick")
            for u in (-1.85, 1.85):
                bar(x + u, 0.26, 0, 0.102, 0.12, h - 2.3, (39, 97, 132))
            for v in np.linspace(0, math.pi, 14)[:-1]:
                strut(
                    *[
                        (x + 1.85 * math.cos(theta), h - 2.3 + 1.85 * math.sin(theta))
                        for theta in (v, v + math.pi / 13)
                    ],
                    0.14,
                    (39, 97, 132),
                )
    if j == 17:
        for k in range(8):
            for l in range(int(w / 1.65)):
                if (k + l * 3) % 5 in (1, 2):
                    bar(
                        -w / 2 + 0.82 + l * 1.65,
                        0.176,
                        k * h / 8,
                        1.61,
                        0.035,
                        0.63,
                        (94, 98, 99),
                    )
        for x in (-w / 2 + 0.15, w / 2 - 0.15):
            bar(x, 0.215, 0, 0.276, 0.22, h, (184, 37, 99))
        bar(0, 0.21, h - 0.32, w, 0.21, 0.28, (184, 37, 99))


def cylinder(m, z):
    m.angles.append((0, -966.67, 1051.83))
    for i in range(3):
        base = z + i * 3.8
        m.lathe(0, 0, [(3.22, base), (3.22, base + 3.82)], SKY, 36)
        m.lathe(0, 0, [(3.36, base + 3.42), (3.36, base + 3.8)], METAL, 36)
        m.lathe(0, 0, [(3.42, base + 3.78), (3.42, base + 3.87)], PALE, 36)
    for angle in np.linspace(0, 2 * math.pi, 30, endpoint=False):
        m.box(
            3.24 * math.cos(angle),
            3.24 * math.sin(angle),
            z,
            0.064,
            0.064,
            11.4,
            METAL,
            "paint",
        )
    m.angles.pop()


def guildhall(m):
    """Guildhall Square front. JThomas 7330319. Base follows square, not basement."""
    m.angles.append((math.pi / 2 - 0.012, -1096.1, 1386.6))
    stone = (196, 188, 166)
    base = 16.82

    def box(x, out, z, w, d, h, c=stone, role="ashlar"):
        m.box(x, -out, z + base, w, d, h, c, role)

    def face(points, c, role="ashlar"):
        m.poly([(x, -out, base + h) for x, h, out in points], c, role)

    # Elevated entrance, five axes, three recessed double doors.
    box(0, 0, 0, 22.2, 0.42, 12.15)
    for x in [-7.1, 0, 7.1]:
        box(x, 0.23, 0.86, 2.4, 0.19, 3.86, PALE)
        for dx in (-0.48, 0.48):
            box(x + dx, 0.36, 0.89, 0.942, 0.12, 3.43, (42, 36, 33), "paint")
            box(x + dx * 0.31, 0.46, 1.69, 0.055, 0.06, 0.59, (172, 134, 67), "paint")
    for x in np.linspace(-7.1, 7.1, 5):
        box(x, 0.28, 8.83, 1.54, 0.22, 1.74, PALE)
        box(x, 0.435, 9, 1.24, 0.09, 1.44, METAL, "glass")
    for k in range(7):
        box(
            0,
            2.41 + k * 0.157,
            -0.62,
            22.4,
            5.38 + k * 0.34,
            1.54 - 0.173 * k,
            stone,
            "plain",
        )
    for side in (-1, 1):
        box(side * 11.37, 1.58, 0, 2.46, 4.11, 12.43)
        box(side * 11.37, 1.82, 0.64, 2.78, 4.37, 0.57, PALE)
        box(side * 11.37, 3.74, 1.43, 1.96, 0.24, 9.86, stone)
        # Flanking returns with high windows, parapet and service openings.
        box(side * 20.34, -8.57, -1.65, 19.6, 0.66, 11.05)
        box(side * 20.34, -8.29, 8.96, 19.65, 0.58, 0.34, PALE)
        for x in [15.1, 21.1, 27.1]:
            for z in (2.34, 6.57):
                box(side * x, -8.14, z, 1.05, 0.14, 1.51, SLATE, "glass")
                box(side * x, -8.05, z - 0.13, 1.34, 0.29, 0.13, PALE)
    for x in np.linspace(-8.9, 8.9, 6):
        m.lathe(
            x,
            -2.86,
            [
                (r, base + h)
                for h, r in [
                    (0.85, 0.84),
                    (1.16, 0.79),
                    (1.24, 0.67),
                    (1.35, 0.74),
                    (1.47, 0.62),
                    (11.29, 0.52),
                    (11.39, 0.68),
                    (11.66, 0.77),
                    (11.79, 0.83),
                ]
            ],
            PALE,
            24,
        )
        box(x, 2.86, 11.7, 1.84, 1.81, 0.32, PALE)
        for side in (-1, 1):
            for theta, next_angle in zip(
                np.arange(0, 6.27, 0.31416), np.arange(0.31416, 6.59, 0.31416)
            ):
                face(
                    [
                        (x + side * 0.65, 11.51, 3.74),
                        *[
                            (
                                x + side * 0.65 + 0.247 * math.cos(k),
                                11.51 + 0.247 * math.sin(k),
                                3.74,
                            )
                            for k in [theta, next_angle]
                        ],
                    ],
                    stone,
                )
    m.parts["ashlar"].extend(m.parts.pop("Castle"))
    for z, w, d, h, color in [
        (11.98, 25.5, 4.3, 0.42, PALE),
        (12.39, 25.6, 4.39, 1.22, stone),
        (13.59, 26, 4.62, 0.27, PALE),
        (13.86, 26.5, 4.81, 0.33, stone),
        (14.19, 26.85, 5.09, 0.16, SLATE),
        (14.35, 25, 4.38, 0.86, stone),
    ]:
        box(0, d * 0.5 - 0.32, z, w, d, h, color)
    face([(-8.36, 15.18, 3.91), (8.36, 15.18, 3.91), (0, 18.64, 3.91)], PALE)
    for side in (-1, 1):
        x = 8.36 * side
        face(
            [(0, 18.64, 3.91), (x, 15.18, 3.91), (x, 15.18, -3), (0, 18.64, -3)],
            SLATE,
            "plain",
        )
        face(
            [(0, 18.57, 4.04), (x, 15.13, 4.04), (x, 15.59, 4.04), (0, 19.04, 4.04)],
            SLATE,
            "plain",
        )
        box(10.38 * side, 2.13, 15.17, 4.18, 4, 0.35, SLATE, "plain")
    box(0, 1.25, 18.55, 0.083, 0.083, 4.5, PALE, "paint")
    m.angles.pop()
