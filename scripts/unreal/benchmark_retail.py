"""Additional Above Bar fittings in surveyed wall coordinates, metres ENU.

Photo epochs follow highstreet-research.json and the northern terrace study.
Signs use plain type, not copied artwork. Small display layouts, joinery and
hardware are interpreted. All geometry remains separate from Centre.
"""

import json
import math
from pathlib import Path

import numpy as np
from centre_export import letters
from centre_parade import Wall

WHITE = (232, 228, 211)
BLACK = (35, 36, 39)
BRASS = (192, 148, 81)
STEEL = (155, 158, 153)
BLUE = (25, 62, 99)
RED = (163, 51, 39)
OAK = (110, 65, 40)
TEAL = (30, 126, 142)


def ink(w, text, x, d, z, width, height, colour=WHITE):
    """Centred printed letters. Undo centre_export's shop sign margins."""
    parts = w.m.parts["plain"]
    start = len(parts)
    w.name(text, x, d, z, width + 0.45, height)
    for i in range(start, len(parts)):
        parts[i] = parts[i][0], colour


def blade(w, x, d, z, width, height, paint, label, colour=WHITE):
    """Two reading directions on an overhead bracket projecting from the fascia."""
    for fraction in (0.18, 0.82):
        w.box(x, d + 0.06, z + height * fraction, 0.06, 0.23, 0.045, BLACK)
    centre = d + 0.15 + width / 2
    w.box(x, centre, z, 0.094, width, height, BLACK)
    for sign in (-1, 1):
        w.m.angles.append((sign * math.pi / 2, x, -centre))
        w.box(0, 0.048, z + 0.017, width - 0.034, 0.018, height - 0.034, paint)
        if height > 2 * width:
            for i, c in enumerate(label):
                ink(
                    w,
                    c,
                    0,
                    0.063,
                    z + height * (1 - (i + 1) / (len(label) + 1)),
                    width * 0.78,
                    0.16,
                    colour,
                )
        else:
            ink(w, label, 0, 0.063, z + height / 2, width - 0.08, height * 0.62, colour)
        w.m.angles.pop()


def floodlight(w, x, d, z):
    b = w.box
    b(x, d, z, 0.084, 0.11, 0.15, BLACK)
    b(x, d + 0.124, z + 0.08, 0.031, 0.22, 0.035, STEEL)
    b(x, d + 0.232, z - 0.014, 0.161, 0.096, 0.115, BLACK)
    b(x, d + 0.232, z - 0.044, 0.235, 0.162, 0.044, (53, 55, 56))
    b(x, d + 0.232, z - 0.052, 0.194, 0.117, 0.012, WHITE)


def poster(w, x, d, z, width, h, colour, title, accent=BRASS):
    """A small framed display, suspended in front of one pane only."""
    b = w.box
    b(x, d, z, width, 0.034, h, STEEL)
    b(x, d + 0.021, z + 0.017, width - 0.034, 0.015, h - 0.034, WHITE)
    b(x, d + 0.031, z + h * 0.29, width - 0.057, 0.012, h * 0.68, colour)
    ink(w, title, x, d + 0.041, z + h * 0.75, width - 0.092, h * 0.25)
    for i, f in enumerate((0.57, 0.78, 0.48)):
        b(x, d + 0.033, z + h * (0.085 + 0.055 * i), width * f, 0.009, 0.018, BLACK)
    b(x, d + 0.041, z + h * 0.38, width * 0.57, 0.01, h * 0.12, accent)


def canopy(w, x, d, z, width, reach, drop, colour, trim):
    # Painted metal cartridge and hinged rails. Alternate woven panels and
    # narrow piping across the sloped canvas. Valance clears the footway.
    w.box(x, d, z - 0.064, width + 0.08, 0.145, 0.133, trim)
    for s in (-1, 1):
        w.box(
            x + s * (width / 2 - 0.055),
            d + reach / 2,
            z - drop - 0.046,
            0.036,
            reach,
            0.042,
            BLACK,
        )
    w.box(x, d + reach, z - drop - 0.062, width, 0.044, 0.054, trim)
    n = 2 * round(width / 0.37) + 1
    for i in range(n):
        a = x - width / 2 + i * width / n
        b = a + width / n
        shade = colour if i % 2 == 0 else trim
        w.m.poly(
            [
                (a, -d, w.z + z),
                (a, -d - reach, w.z + z - drop),
                (b, -d - reach, w.z + z - drop),
                (b, -d, w.z + z),
            ],
            shade,
            "paint",
        )
        w.box(
            (a + b) / 2, d + reach + 0.023, z - drop - 0.152, b - a, 0.015, 0.157, shade
        )


def prudential(w):
    # Marco Harris photo. Terracotta arch, flush paired doors under a fanlight.
    c = w.start(13, 0) / 2
    x = 2.013
    b = w.box
    for side in (-1, 1):
        u = x + side * 0.469
        for z, h in ((0.25, 0.58), (1.1, 1.28)):
            b(u, 0.355, z, 0.71, 0.034, h, OAK)
            b(u, 0.377, z + 0.041, 0.63, 0.018, h - 0.082, (61, 36, 25))
            b(u, 0.388, z + 0.079, 0.56, 0.014, h - 0.158, (93, 53, 32))
        b(u, 0.365, 0.02, 0.78, 0.027, 0.111, BRASS)
        b(x + side * 0.11, 0.376, 0.89, 0.066, 0.066, 0.335, BRASS)
        b(u, 0.381, 0.914, 0.34, 0.035, 0.071, BRASS)
        b(u, 0.402, 0.942, 0.27, 0.011, 0.024, BLACK)
    # Radial glazing bars match the arch ellipse in centre_parade.
    b(x, 0.328, 2.64, 2.23, 0.095, 0.082, OAK)
    for angle in np.linspace(0.25, math.pi - 0.25, 9):
        dx = math.cos(angle) * 1.111
        dz = math.sin(angle) * 1.4
        w.panel(
            [
                (x - 0.017, 2.69),
                (x + 0.017, 2.69),
                (x + dx + 0.017, 2.69 + dz),
                (x + dx - 0.017, 2.69 + dz),
            ],
            0.328,
            OAK,
        )

    # Fit over the existing *opaque* signboards. Window and door pitches from
    # Wall.shop, keep continuous glazing visible between the display frames.
    u = c - 1.72
    v = c + 5.36
    b(u, 0.519, 3.47, 7.018, 0.059, 0.99, WHITE)
    ink(w, "KANOO", u, 0.564, 4.13, 3.0, 0.62, BLUE)
    ink(w, "TRAVEL & FOREIGN EXCHANGE", u, 0.564, 3.697, 5.95, 0.276, TEAL)
    b(v, 0.519, 3.47, 7.018, 0.059, 0.99, (62, 79, 93))
    b(v, 0.594, 3.51, 3.86, 0.128, 0.741, (29, 139, 188))
    ink(w, "GREGGS", v, 0.672, 3.894, 3.48, 0.69)
    blade(w, v + 3.175, 0.543, 3.51, 0.65, 0.62, (33, 118, 161), "GREGGS")
    for shop in (u, v):
        b(shop, 0.498, 3.41, 7.035, 0.315, 0.084, STEEL)
        b(shop, 0.557, 4.414, 7.022, 0.113, 0.055, WHITE)
        for side in (-1, 1):
            b(shop + side * 3.423, 0.387, -0.12, 0.087, 0.184, 3.531, STEEL)
            b(shop + side * 0.541, 0.515, 0.021, 0.95, 0.042, 0.083, STEEL)
            for k in range(5):
                b(
                    shop + side * (0.31 + 0.14 * k),
                    0.478,
                    1.416,
                    0.063,
                    0.012,
                    0.056,
                    WHITE,
                )
    pitch = (7.018 - 0.3) / 6
    for offset, title, hue in (
        (-2.5, "TRAVEL", BLUE),
        (-1.5, "SUN", TEAL),
        (1.5, "RATES", BLUE),
    ):
        a = u + pitch * offset
        for side in (-1, 1):
            b(a + side * 0.35, 0.341, 0.296, 0.013, 0.012, 2.041, STEEL)
        poster(w, a, 0.351, 0.561, 0.82, 1.34, hue, title)
    poster(w, v - 2.5 * pitch, 0.337, 0.639, 0.73, 1.12, (109, 62, 37), "COFFEE")
    poster(w, v + 1.5 * pitch, 0.337, 1.069, 0.829, 1.11, RED, "LUNCH", TEAL)
    w.m.angles.pop()


def park(w):
    # Park House photograph, 102-108. Pale corner fascia, turquoise exchange,
    # navy charity front and a simple shuttered unit to the right.
    b = w.box
    step = w.start(3, 6) / 3
    x = step / 2
    b(x, 0.387, 3.289, step - 0.045, 0.092, 0.989, (49, 162, 159))
    ink(w, "EUROCHANGE", x, 0.449, 3.91, 4.84, 0.545)
    ink(w, "FOREIGN CURRENCY", x, 0.449, 3.502, 4.9, 0.21)
    blade(w, 0.23, 0.414, 3.397, 0.68, 0.61, TEAL, "FX")
    blade(w, step + 0.467, 0.35, 3.363, 0.64, 0.689, RED, "RBL")
    for i in range(3):
        mid = x + step * i
        b(mid, 0.347, 3.232, step - 0.034, 0.233, 0.072, WHITE)
        b(mid, 0.359, 4.245, step - 0.034, 0.113, 0.059, STEEL)
        for side in (-1, 1):
            b(mid + side * (step / 2 - 0.123), 0.247, 0.22, 0.155, 0.205, 3.031, WHITE)
        for j in (-1, 1):
            floodlight(w, mid + j * step * 0.33, 0.369, 4.233)
    pitch = (step - 0.34) / 5
    poster(w, x - 2 * pitch, 0.212, 0.657, 0.858, 1.825, BLUE, "RATES", TEAL)
    poster(w, x + 2 * pitch, 0.212, 1.091, 0.754, 1.14, (37, 135, 77), "EURO")
    poster(w, x + step - pitch, 0.212, 1.003, 0.714, 1.118, RED, "POPPY")
    w.m.angles.pop()
    mid = w.start(1, 2) / 2
    b(mid, 0.38, 3.32, mid * 2, 0.066, 0.99, WHITE)
    ink(w, "EBB & FLOW", mid, 0.431, 3.804, 5.303, 0.646, BLACK)
    canopy(
        w,
        mid * 2 - 1.114,
        0.34,
        3.302,
        2.14,
        1.013,
        0.42,
        (157, 75, 48),
        (215, 177, 141),
    )
    b(mid, 0.315, 3.249, mid * 2, 0.281, 0.072, BLUE)
    poster(w, mid - 3.41, 0.207, 1.11, 0.596, 0.72, BLUE, "MENU")
    # Printed lines and plan partitions on the UniLife student housing banner.
    ink(w, "STUDENT LIVING", mid, 0.18, 7.528, 5.723, 0.553, BLUE)
    for sign in (-1, 1):
        u = mid + sign * 1.612
        b(u, 0.193, 9.821, 0.071, 0.018, 2.626, WHITE)
        b(u - 0.78, 0.193, 10.847, 1.527, 0.018, 0.066, WHITE)
        b(u + 0.674, 0.193, 11.596, 1.314, 0.018, 0.066, WHITE)
        for p in (-0.806, 0.806):
            b(u + p, 0.199, 10.117, 1.179, 0.015, 0.446, (211, 187, 159))
    w.m.angles.pop()


def parfait(w, width):
    # The later photo (cafemod) has a *blank* black cornice. The signage is
    # above the door and on a tall projecting white board at its right.
    step = width / 5.55
    b = w.box
    charcoal = (56, 54, 56)
    for z, d, h in (
        (4.139, 0.553, 0.056),
        (4.246, 0.558, 0.029),
        (4.792, 0.558, 0.032),
        (4.903, 0.674, 0.054),
    ):
        b(0, d, z, width, 0.068, h, charcoal)
    for i in (-2, -1, 0, 1, 2):
        x = step * i
        floodlight(w, x, 0.555, 4.608)
        if i == 2:
            continue
        # Small return blocks at the capitals and rounded mouldings suggested
        # by three concentric colour discs at either end of the scroll.
        column = x + step / 2
        b(column, 0.436, 3.903, 0.529, 0.552, 0.128, charcoal)
        for side in (-1, 1):
            u = column + side * 0.19
            for radius, depth, c in (
                (0.1, 0.725, charcoal),
                (0.069, 0.73, BLACK),
                (0.037, 0.741, (73, 68, 64)),
            ):
                w.panel(
                    [
                        (u + radius * math.cos(t), 3.938 + radius * math.sin(t))
                        for t in np.arange(16) * math.tau / 16
                    ],
                    depth,
                    c,
                )
        for j in (-1, 0, 1):
            b(x + 0.48 * j, 0.217, 2.722, 0.023, 0.032, 1.207, charcoal)
        # Lower guard rails behind the two show cards.
        for dx in np.linspace(-0.648, 0.648, 11):
            b(x + dx, 0.294, 0.082, 0.018, 0.023, 0.876, BLACK)
        b(x, 0.295, 0.926, 1.395, 0.047, 0.049, BLACK)
    blade(w, width / 2 - 0.142, 0.499, 3.343, 0.433, 1.478, WHITE, "PARFAIT", BLACK)
    poster(w, -step, 0.333, 0.818, 0.64, 0.769, RED, "FRIDAY")
    poster(w, -step, 0.333, 1.628, 0.64, 0.797, (82, 49, 75), "LIVE")
    x = 2 * step
    # Oak stiles, lock plate and white framed menu case at the return.
    for off in (-0.601, -0.022, 0.601):
        b(x + off, 0.285, 0.058, 0.061, 0.057, 2.531, (72, 53, 42))
    for z in (0.108, 0.818, 2.497):
        b(x, 0.283, z, 1.246, 0.049, 0.071, (72, 53, 42))
    for side in (-1, 1):
        u = x + side * 0.105
        b(u, 0.324, 1.14, 0.036, 0.058, 0.329, STEEL)
        for z in (1.14, 1.457):
            b(u, 0.282, z, 0.047, 0.126, 0.034, STEEL)
    poster(w, x + 0.961, 0.246, 0.974, 0.456, 0.827, BLACK, "MENU")
    b(x + 0.961, 0.214, 0.955, 0.489, 0.072, 0.86, BLACK)


def northern(w, unit):
    # Use the same survey datum and party-wall span as centre_terrace.
    a, b = w.points[:2]
    width = np.linalg.norm(b - a)
    w.m.angles.append((math.atan2(*(b - a)[::-1]), *((a + b) / 2)))
    if unit == 239:
        parfait(w, width)
    else:
        pitch = (width - 0.18) / 4
        if unit == 238:
            canopy(w, 0, 0.273, 2.674, width - 0.074, 0.73, 0.224, (164, 55, 46), WHITE)
            poster(w, -1.5 * pitch, 0.227, 0.696, 0.787, 1.097, BLUE, "NEWS")
            poster(w, 1.5 * pitch, 0.227, 0.716, 0.786, 1.001, RED, "SPORT")
        else:
            blade(w, width / 2 - 0.272, 0.32, 2.685, 0.747, 0.583, WHITE, "CREW", BLACK)
            for k in range(8):
                w.box(
                    -width / 2 + 0.179,
                    0.364,
                    0.581 + 0.227 * k,
                    0.134,
                    0.111,
                    0.227,
                    (RED, WHITE, BLUE, WHITE)[k % 4],
                )
        # Adapt one of the four undivided panes to a door with transom.
        u = pitch * 0.5
        w.box(u, 0.268, 2.202, pitch, 0.086, 0.072, BLACK)
        w.box(u + 0.336, 0.312, 0.978, 0.038, 0.078, 0.387, STEEL)
        w.box(u, 0.283, 0.462, pitch, 0.071, 0.082, STEEL)
    w.m.angles.pop()


def west_shops(w, triangles, record, unit, key):
    # Recover the *fitted* fascia plane from Centre. OSM vertices can be
    # further back than the archived GLB, notably on the paired shop C171.
    a, b, c = triangles.transpose(1, 0, 2)
    widths = np.linalg.norm(a[:, :2] - b[:, :2], axis=1)
    match = (
        (abs(a[:, 2] - b[:, 2]) < 0.001)
        & (abs(widths - record["width"]) < 0.012)
        & (b[:, 1] > a[:, 1])
        & (c[:, 2] - a[:, 2] > 0.5)
        & (c[:, 2] - a[:, 2] < 1.1)
    )
    fronts = triangles[match]
    if len(fronts) != (2 if unit == 171 else 1):
        raise ValueError(f"Unexpected fitted fascia count at {key}: {len(fronts)}")
    for front in fronts:
        fittings(w, front, unit, key)


def fittings(w, front, unit, key):
    start, end, top = front.astype(float)
    delta = (end - start)[:2]
    width = np.linalg.norm(delta)
    centre = (start[:2] + end[:2]) / 2 - 0.30 * delta[::-1] * [1, -1] / width
    w.m.angles.append((math.atan2(delta[1], delta[0]), *centre))
    floor = float(top[2] - start[2]) / 0.215
    w.z = top[2] - floor
    z = start[2] - w.z
    b = w.box
    n = round((width - 0.22) / 1.44)
    pitch = (width - 0.22) / n
    # Opaque sign casings and recessed tracks. Keep generic occupants
    # anonymous where the photographs disagree on the shop's identity.
    if unit == 181:
        b(0, 0.346, z, width - 0.023, 0.082, floor - z - 0.013, WHITE)
        ink(w, "SLUG & LETTUCE", 0, 0.403, (z + floor) / 2, 6.776, 0.642, BLACK)
        for side, word in ((-1, "TOGETHER"), (1, "SINCE 1985")):
            ink(w, word, side * 4.279, 0.402, (z + floor) / 2, 2.064, 0.225, BLACK)
            for j in (1.5, 3.5):
                b(side * j * pitch, 0.239, 0.004, 0.249, 0.199, z, WHITE)
                b(side * j * pitch, 0.254, z - 0.163, 0.344, 0.24, 0.136, WHITE)
            floodlight(w, side * 5.685, 0.392, z + 0.55)
            poster(w, side * pitch, 0.194, 0.81, 0.529, 0.829, BLACK, "MENU")
    elif unit == 174:
        # Only the words GOLD HOUSE are legible on the reference.
        ink(w, "GOLD HOUSE", 0, 0.331, z + 0.426, 4.01, 0.511, BRASS)
        for f in (0.144, 0.659):
            b(0, 0.321, z + f, width * 0.838, 0.049, 0.036, BRASS)
        for side in (-1, 1):
            b(side * (width / 2 - 0.112), 0.255, 0.042, 0.214, 0.174, z - 0.043, BLACK)
            floodlight(w, side * 2.247, 0.359, z + 0.595)
    else:
        # Continuous plinths, shopfront display vinyls and entrance details
        # break up the otherwise identical rows of black glass in B05.
        theme, caption = {
            161: (BLUE, "SALE"),
            164: (RED, "OPEN"),
            166: (BRASS, "MENU"),
            167: (BLACK, "SALE"),
            171: (TEAL, "OPEN"),
        }[unit]
        # C166 is even, C164 odd in OSM IDs. Use the actual entrance side.
        door_side = 1 if int(key.split("/")[-1]) % 2 else -1
        door = door_side * 1.5 * pitch
        b(door, 0.235, 0.112, pitch - 0.101, 0.079, 0.139, STEEL)
        b(door, 0.241, 2.137, pitch + 0.051, 0.1, 0.097, theme)
        b(door, 0.221, 1.876, 0.527, 0.019, 0.187, theme)
        ink(w, "OPEN", door, 0.239, 1.974, 0.409, 0.165)
        b(0, 0.331, z - 0.022, width - 0.034, 0.181, 0.064, theme)
        poster(w, -door, 0.195, 0.572, 0.871, 1.266, theme, caption, WHITE)
        if unit in (161, 166, 171):
            blade(
                w,
                -door_side * (width / 2 - 0.237),
                0.29,
                z + 0.018,
                0.752,
                0.628,
                theme,
                caption,
            )
        for x in np.linspace(-width * 0.38, width * 0.38, 3):
            floodlight(w, x, 0.338, floor - 0.122)
        for direction in (-1, 1):
            u = direction * pitch * 0.5
            b(u, 0.178, 0.314, pitch - 0.105, 0.021, 0.151, theme)
            for stripe in (0.884, 0.969):
                b(u, 0.183, stripe, pitch - 0.141, 0.017, 0.036, WHITE)
    w.m.angles.pop()


def build(m):
    """Overlay the survey fronts. Run after centre_export using the same v2."""
    data = Path("unreal/CityForge/Saved/Centre")
    report = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    originals = {r["id"]: r for r in report["extension"]}
    index = json.loads((data / "index.json").read_bytes())
    with np.load(data / "sites.npz") as sites:
        for key, record in index.items():
            unit = int(record["camera"][1:])
            if unit not in (161, 164, 166, 167, 170, 171, 174, 176, 181, 238, 239, 240):
                continue
            r = originals[key]
            w = Wall(m, r, letters)

            if unit == 176:
                prudential(w)
            elif unit == 170:
                park(w)
            elif unit >= 238:
                w.z = r["eye_ground"] - 0.09
                northern(w, unit)
            else:
                west_shops(w, sites[key], record, unit, key)
