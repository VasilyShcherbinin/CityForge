"""Captured Captains Place bay arrangements. Coordinates relative to the original wall."""

import math

from marina_homes import DARK, IVORY, WHITE, strip

BRICK = (165, 84, 60)
PALE = (223, 211, 182)
BLUE = (41, 66, 108)
RED = (160, 45, 50)


def lights(m, x, z, width, h, d, arched=False):
    strip(m, x, z, width + 0.116, h + 0.09, d, IVORY)
    strip(m, x, z + 0.042, width, h, d + 0.012, (55, 72, 82), "glass")
    for u in [-0.5, 0, 0.5]:
        m.box(
            x + width * u, -d - 0.025, z + 0.01, 0.049, 0.048, h + 0.055, WHITE, "paint"
        )
    strip(m, x, z + 0.67 * h, width, 0.05, d + 0.052, WHITE)
    m.box(x, -d - 0.055, z - 0.047, width + 0.17, 0.153, 0.066, IVORY, "stone")
    if arched:
        radius = width / 2 + 0.058
        spring = z + h + 0.084
        m.poly(
            [
                (
                    x + radius * math.cos(i * math.pi / 20),
                    -d,
                    spring + radius * math.sin(i * math.pi / 20),
                )
                for i in range(21)
            ],
            PALE,
            "paint",
        )
        for j in range(18):
            m.poly(
                [
                    (x + r * math.cos(t), -d - 0.009, spring + r * math.sin(t))
                    for t, r in [
                        (j * math.pi / 18, radius),
                        (j * math.pi / 18, radius + 0.16),
                        ((j + 0.96) * math.pi / 18, radius + 0.16),
                        ((j + 0.96) * math.pi / 18, radius),
                    ]
                ],
                (149 + j % 3 * 8, 71, 50),
                "brick",
            )


def canopy(m, x, z, w, d):
    m.box(x, -d, z, w + 0.13, 0.105, 0.149, IVORY, "paint")
    for j in range(9):
        m.box(
            x,
            -d + 0.137 * j,
            z + 0.085 + j * 0.071,
            w + 0.123,
            0.172,
            0.066,
            (108, 78 + j % 2 * 6, 62),
            "tile",
        )
    m.box(x, -d - 0.06, z + 0.106, w + 0.163, 0.109, 0.083, DARK, "metal")


def door(m, x, z, d, tint):
    m.box(x, -d, z, 1.01, 0.09, 2.135, IVORY, "paint")
    strip(m, x, z + 0.021, 0.899, 2.049, d + 0.056, tint)
    for sign in [-1, 1]:
        strip(m, x + sign * 0.182, z + 0.182, 0.302, 0.712, d + 0.061, DARK)
        strip(m, x + sign * 0.182, z + 0.208, 0.245, 0.66, d + 0.069, tint)
        strip(
            m,
            x + sign * 0.182,
            z + 1.21,
            0.302,
            0.693,
            d + 0.071,
            (56, 69, 76),
            "glass",
        )
    m.box(x, -d - 0.083, z + 0.978, 0.259, 0.053, 0.066, (166, 140, 82), "metal")
    m.box(x + 0.365, -d - 0.102, z + 1.099, 0.102, 0.098, 0.036, IVORY, "metal")
    m.box(x, -d - 0.079, z - 0.055, 1.104, 0.3, 0.084, (152, 144, 135), "stone")


def frontage(m, no, w, z, h, fronts=False):
    # Split OSM bays and the 108+ group require different sections.
    if w < 4.3 or no in {87, 90, 91, 92, 93} or no > 102:
        return False
    low = h < 6.6
    if low and no not in {86, 88, 89, 94, 95, 96, 97, 98, 99, 100, 101, 102}:
        return False
    # Locations where the full-width panel must clear the old entrance hood.
    left = no in {65, 69, 71, 75, 77, 86, 88, 99} or no == (72 if fronts else 67)
    face = 0.594 if left else 0.255
    m.box(w / 2, -face / 2, z - 0.18, w - 0.008, face, h + 0.15, BRICK, "brick")
    m.box(w / 2, -face - 0.051, z + h - 0.133, w, 0.155, 0.121, IVORY, "paint")
    m.box(0.079, -face - 0.05, z, 0.052, 0.067, h - 0.12, DARK, "metal")
    x = w * (0.254 if left else 0.746)
    other = w - x
    d = face + 0.036
    for a in (w * 0.26, w * 0.74):
        if fronts and no == 98 and a < w / 2:
            # Flat off-white infill with small dark vent in the listing.
            strip(m, a, z + h - 1.38, 1.26, 1.20, d, IVORY)
            strip(m, a + 0.36, z + h - 1.24, 0.16, 0.22, d + 0.01, DARK)
            continue
        lights(m, a, z + h - 1.374, 1.23, 1.11, d)
    if low:
        m.box(x, -face - 0.536, z - 0.12, 2.406, 1.132, 2.435, (227, 222, 204), "plain")
        canopy(m, x, z + 2.22, 2.405, face + 1.27)
        tint = {
            86: (65, 147, 153),
            95: (110, 66, 48),
            97: WHITE,
            98: (35, 58, 117),
            100: WHITE if fronts else RED,
            101: (104, 64, 53) if fronts else WHITE,
        }.get(no, (95, 66, 53))
        door(m, x + (-0.291 if left else 0.291), z, face + 1.132, tint)
        if fronts and no == 100:
            centre = x + 0.291
            strip(m, centre, z + 1.125, 0.812, 0.849, face + 1.211, WHITE)
            m.poly(
                [
                    (
                        centre + 0.234 * math.cos(j * math.pi / 16),
                        -face - 1.221,
                        z + 1.623 + 0.209 * math.sin(j * math.pi / 16),
                    )
                    for j in range(17)
                ],
                DARK,
                "glass",
            )
        m.box(
            x + (0.488 if left else -0.488),
            -face - 1.172,
            z + 1.61,
            0.12,
            0.141,
            0.219,
            DARK,
            "metal",
        )
        lights(m, other, z + 0.709, 1.27, 1.322, d, True)
    else:
        for a in (w * 0.26, w * 0.74):
            if fronts and no == 65 and a < w / 2:
                lights(m, a, z + 2.944, 1.27, 1.895, d, True)
            else:
                lights(m, a, z + 3.08, 1.27, 1.273, d, True)
        tint = RED if no in (70, 71, 78) else (76, 57, 53)
        if fronts:
            tint = {72: (89, 65, 52), 78: (105, 45, 84)}.get(no, tint)
        door(m, x, z, face + 0.093, tint)
        if not fronts or no != 65:
            canopy(m, x, z + 2.275, 2.01, face + 1.117)
        for dx in [-0.934, 0.934]:
            m.box(x + dx, -face - 0.907, z, 0.104, 0.102, 2.295, IVORY, "paint")
        if no == 65:
            # Blue steel balcony over the end doorway.
            m.box(
                x, -face - 0.63, z + 2.856, 1.99, 1.31, 0.082, (111, 119, 126), "metal"
            )
            for j in range(15):
                m.box(
                    x + (j - 7) * 0.133,
                    -face - 1.244,
                    z + 2.93,
                    0.024,
                    0.029,
                    0.94,
                    BLUE,
                    "metal",
                )
            for s in [-1, 1]:
                m.box(
                    x + s * 0.955, -face - 1.241, z, 0.069, 0.069, 3.92, BLUE, "metal"
                )
                m.box(
                    x + s * 0.955,
                    -face - 0.62,
                    z + 3.84,
                    0.065,
                    1.25,
                    0.067,
                    BLUE,
                    "metal",
                )
            m.box(x, -face - 1.25, z + 3.84, 1.99, 0.071, 0.072, BLUE, "metal")
        garage = {
            65: BLUE,
            66: BLUE,
            69: BLUE,
            70: RED,
            71: RED,
            72: (123, 55, 53) if fronts else RED,
            74: (108, 165, 180),
            75: BLUE,
            76: DARK,
            77: BLUE,
        }
        if no in garage:
            width = min(2.28, 0.46 * w)
            strip(m, other, z, width + 0.085, 2.246, d, DARK)
            strip(m, other, z + 0.03, width - 0.048, 2.156, d + 0.009, garage[no])
            for i in range(1, 24):
                strip(
                    m,
                    other + (i / 24 - 0.5) * (width - 0.05),
                    z + 0.05,
                    0.012,
                    2.125,
                    d + 0.016,
                    tuple(int(t * 0.65) for t in garage[no]),
                )
            m.box(other, -d - 0.033, z + 0.88, 0.158, 0.039, 0.038, DARK, "metal")
        elif fronts and no in (73, 78):
            if no == 73:
                strip(m, other, z + 0.06, 2.05, 0.55, d, IVORY)
            lights(m, other, z + 0.786, 1.89, 1.162, d)
            for dx in (-0.31, 0.31):
                strip(m, other + dx, z + 0.818, 0.05, 1.15, d + 0.06, WHITE)
        else:
            lights(m, other, z + 0.751, 1.544, 1.311, d)
    return True
