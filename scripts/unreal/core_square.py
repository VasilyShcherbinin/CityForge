"""Southampton Old Town, the square and Church Walk. World metres, ODN heights."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from old_west import lights
from precinct_north import frame, logo, panel, rod
from west_french import IRON, PALE, RED, STONE, WHITE, light, mass, pitched

HALL = "way/184117666"
FOUR = "way/184117636"
FIVE = "way/184117648"
NORTH = "way/184117988"
EAST = "way/184117993"
WEST = "way/184120206"
GARAGE = "way/184117989"
HOUSE38 = "way/184120208"
HOUSE37 = "way/184120214"
KEYS = {HALL, FOUR, FIVE, NORTH, EAST, WEST, GARAGE, HOUSE38, HOUSE37}
REPLACE = KEYS.copy()
OAK = (53, 42, 35)
TILE = (126, 69, 46)
RUSSET = (134, 75, 59)
BROWN = (115, 70, 53)
DARK = (52, 48, 44)
LEAD = (65, 65, 59)


def blockers():
    return []


@lru_cache(maxsize=1)
def footprints():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r["outline"][0] for r in data["extension"] if r["id"] in KEYS}


def roof(m, x, y, w, depth, z, rise, hip=0):
    """Ridged half-hip or gabled roof, ridge along local X."""
    left, right = x - w / 2, x + w / 2
    for s in (-1, 1):
        a = (left, y + s * depth / 2, z)
        b = (right, y + s * depth / 2, z)
        c = (right - hip, y, z + rise)
        d = (left + hip, y, z + rise)
        m.poly([a, b, c, d][::-s], TILE, "tile")
        u = x + s * w / 2
        m.poly(
            [(u, y - depth / 2, z), (u, y + depth / 2, z), (u - hip * s, y, z + rise)][
                ::s
            ],
            TILE if hip else RED,
            "tile" if hip else "brick",
        )
        m.box(x, y + s * depth / 2, z - 0.114, w + 0.09, 0.148, 0.146, LEAD, "paint")
    m.box(x, y, z + rise - 0.057, w - 2 * hip, 0.16, 0.127, TILE, "tile")


def portico(m, x, z, w=1.36, door=OAK):
    panel(m, x, 0.122, z, w, 2.32, door, "paint")
    for i in (-1, 1):
        m.box(x + i * w / 2, -0.127, z, 0.078, 0.107, 2.36, LEAD, "paint")
    m.box(x, -0.12, z + 2.3, w + 0.114, 0.09, 0.121, DARK, "paint")
    m.box(x + 0.31 * w, -0.169, z + 0.98, 0.087, 0.115, 0.082, STONE, "paint")


def woollen(m, p):
    z = 9.23
    mass(m, p, z - 0.089, 19.51, RUSSET)
    # North range follows Church Walk, second ridge runs south down Castle Way.
    w = frame(m, p[7], p[0])
    roof(m, 0, 4.97, w + 0.148, 10.28, 19.51, 3.524, 4.38)
    for i, x in enumerate(np.linspace(-9.83, 10.07, 6)):
        light(m, x, 0.072, z + 0.668, 2.75, 2.33, 5, 4, 0.53, DARK)
        # Pale interlocking stone corbels under the dark upper oriels.
        for s in (-1, 1):
            u = x + s * 1.52
            m.box(u, -0.107, z, 0.32, 0.25, 9.81, RED, "brick")
            m.box(u, -0.17, z + 3.64, 0.706, 0.49, 0.82, PALE, "ashlar")
            pts = [
                (u - 0.34, -0.42, z + 3.69),
                (u + 0.34, -0.42, z + 3.69),
                (u, -0.42, z + 3.31),
            ]
            m.poly(pts[::-1], STONE, "ashlar")
            m.box(u, -0.137, z + 8.83, 0.43, 0.31, 0.29, STONE, "ashlar")
        m.box(x, -0.204, z + 4.09, 2.54, 0.52, 4.45, BROWN, "brick")
        lights(m, x, 0.503, z + 4.18, 2.36, 4.02, 5, 5, OAK)
        m.box(x, -0.299, z + 8.26, 2.69, 0.59, 0.344, WHITE, "ashlar")
    m.box(0, -0.115, 19.316, w + 0.111, 0.39, 0.174, LEAD, "paint")
    m.angles.pop()
    for a, b, n in [(p[5], p[6], 4), (p[6], p[7], 2), (p[4], p[5], 3), (p[2], p[4], 2)]:
        w = frame(m, a, b)
        if a == p[5]:
            roof(m, 0, 6.61, w + 0.079, 13.36, 19.51, 3.33, 3.84)
        for i in range(n):
            x = w * ((i + 0.5) / n - 0.5)
            width = w / n * 0.654
            if b == p[7] and i == 1:
                portico(m, x, z, 2.69)
                m.box(x, -0.36, z + 2.61, 3.616, 0.916, 1.19, PALE, "ashlar")
                for k, t in enumerate(("WOOLLEN", "HALL")):
                    logo(m, t, x, 0.84, z + 3.429 - k * 0.387, 2.54, 0.425, OAK, None)
                lights(m, x, 0.582, z + 3.8, 3.097, 5.435, 6, 5, OAK)
                for s in (-1, 1):
                    m.box(
                        x + s * 1.641,
                        -0.341,
                        z + 3.8,
                        0.241,
                        0.741,
                        5.53,
                        RUSSET,
                        "brick",
                    )
            else:
                light(m, x, 0.082, z + 0.76, width, 2.46, 4, 4, 0.48, DARK)
                lights(m, x, 0.092, z + 4.159, width, 4.24, 5, 5, OAK)
                m.box(
                    x, -0.112, z + 8.392, width + 0.369, 0.243, 0.312, STONE, "ashlar"
                )
        m.angles.pop()


def pair(m, key, p):
    # The old list description of No 4 has no lights. The later square
    # photographs show brickwork with two tiers of small-paned windows.
    five = key == FIVE
    eave = 14.34 if five else 14.87
    z = 9.12 if five else 9.18
    mass(m, p, z - 0.063, eave, BROWN if five else RUSSET)
    w = frame(m, p[-2], p[0])
    roof(m, 0, 4.97, w + 0.135, 10.23, eave, 2.28 if five else 1.87)
    if not five:
        for x in np.linspace(-w * 0.36, w * 0.36, 4):
            for bottom in (z + 0.728, z + 3.346):
                light(m, x, 0.08, bottom, 1.196, 1.567, 3, 4, 0.146)
        m.box(0, -0.11, eave - 0.193, w, 0.233, 0.156, PALE, "ashlar")
        m.angles.pop()
        return
    # Black-and-white No 5. The projecting oriel is to the left of the doorway.
    portico(m, 0.037, z, 1.03)
    m.box(0, -0.092, z + 2.428, w, 0.31, 2.726, (213, 207, 189), "paint")
    for x in np.linspace(-w / 2 + 0.068, w / 2 - 0.068, 17):
        m.box(x, -0.254, z + 2.498, 0.115, 0.126, 2.61, OAK, "paint")
    for b in (2.407, 2.861, 4.91):
        m.box(0, -0.238, z + b, w + 0.074, 0.203, 0.173, OAK, "paint")
    for x, b, d, width, h in [
        (-2.12, 0.694, 0.119, 1.24, 1.37),
        (2.04, 0.694, 0.119, 1.48, 1.37),
        (-1.56, 3.03, 0.59, 1.85, 1.75),
        (2.06, 3.11, 0.326, 1.38, 1.342),
    ]:
        m.box(x, -d / 2, z + b - 0.085, width + 0.192, d, h + 0.165, OAK, "paint")
        lights(m, x, d + 0.012, z + b, width, h, 4, 3, OAK)
        for s in (-1, 1):
            for i in np.linspace(-0.94, 0.94, 12):
                t = max(-0.5, -0.5 - i)
                v = min(0.5, 0.5 - i)
                rod(
                    m,
                    (x + s * width * t, -d - 0.068, z + b + h * (t + i + 0.5)),
                    (x + s * width * v, -d - 0.068, z + b + h * (v + i + 0.5)),
                    0.011,
                    LEAD,
                    4,
                )
    # Projecting half-timbered dormer.
    m.poly(
        [(-2.77, -0.57, 14.08), (-0.33, -0.57, 14.08), (-1.55, -0.57, 15.74)],
        PALE,
        "paint",
    )
    for s in (-1, 1):
        u = -1.55 + s * 1.22
        rod(m, (u, -0.606, 14.09), (-1.55, -0.606, 15.73), 0.087, OAK)
        m.poly(
            [
                (-1.55, -0.57, 15.74),
                (u, -0.57, 14.08),
                (u, 0.47, 14.35),
                (-1.55, 3.24, 15.74),
            ][::s],
            TILE,
            "tile",
        )
    for i in (-1, 0, 1):
        m.box(
            -1.55 + 0.42 * i,
            -0.596,
            14.09,
            0.092,
            0.114,
            1.58 - 0.59 * abs(i),
            OAK,
            "paint",
        )
    for s in (-1, 1):
        for b in (0.11, 0.94):
            m.box(s * 2.05, -0.439, z + b, 2.874, 0.044, 0.048, DARK, "paint")
        for u in np.linspace(0.63, 3.47, 17):
            m.box(s * u, -0.44, z - 0.29, 0.032, 0.035, 1.421, DARK, "paint")
    m.angles.pop()


def terrace(m, a, b, z, n, gable=False, shops=False, colour=RED):
    w = frame(m, a, b)
    # Pale casements in otherwise plain masonry with red tile hoods.
    for i in range(n):
        pitch = w / n
        x = (i + 0.5) * pitch - w / 2
        for floor in range(3):
            u = x
            bottom = z + 0.823 + 2.797 * floor
            if floor == 0 and shops and 0 < i < n - 1:
                m.box(x, -0.083, z, pitch, 0.226, 2.653, (62, 63, 61), "paint")
                lights(m, x, 0.23, z + 0.245, pitch * 0.73, 2.132, 3, 1, PALE)
                continue
            if floor == 0 and i % 4 == 0:
                portico(m, x, z + 0.027, 1.09, (104, 44, 41))
                continue
            if gable and i % 3 == 1 and floor > 0:
                m.box(
                    x,
                    -0.431,
                    z + floor * 2.796,
                    pitch + 0.037,
                    0.92,
                    2.806,
                    colour,
                    "brick",
                )
                light(m, x, 0.963, bottom, min(pitch * 0.739, 2.21), 1.439, 2, 1)
                if floor == 2:
                    pitched(
                        m, x, -0.929, pitch + 0.082, 3.71, z + 8.418, z + 10.377, colour
                    )
            else:
                light(m, u, 0.083, bottom, min(1.783, pitch * 0.61), 1.273, 2, 1)
    m.box(0, -0.077, z + 8.247, w, 0.353, 0.181, IRON, "paint")
    if shops:
        for s in (-1, 1):
            m.poly(
                [
                    (-w * 0.292, -1.053, z + 2.674),
                    (w * 0.292, -1.053, z + 2.674),
                    (w * 0.292, 0, z + 3.404),
                    (-w * 0.292, 0, z + 3.404),
                ][::s],
                TILE,
                "tile",
            )
        m.box(0, -1.073, z + 2.541, w * 0.602, 0.134, 0.141, LEAD, "paint")
    m.angles.pop()


def housing(m, key, p):
    if key == NORTH:
        mass(m, p, 9.346, 18.58, BROWN)
        terrace(m, p[1], p[2], 9.51, 9)
        frame(m, p[1], p[2])
        m.box(0, -0.387, 12.586, 26.74, 0.87, 0.217, LEAD, "paint")
        for x in (-11.36, -5.681, 0, 5.681, 11.36):
            m.box(x, -0.51, 9.51, 0.21, 0.21, 3.134, BROWN, "brick")
        m.box(0, -0.094, 18.467, 26.938, 0.238, 0.15, LEAD, "paint")
        m.angles.pop()
        frame(m, p[3], p[0])
        for i in range(-4, 5):
            for j in range(3):
                light(m, i * 2.74, 0.054, 10.38 + j * 2.761, 1.46, 1.208, 2, 1)
        m.angles.pop()
    elif key == EAST:
        mass(m, p, 9.158, 17.691, RED)
        terrace(m, p[1], p[2], 9.34, 6, True, True)
        terrace(m, p[0], p[1], 9.34, 7, True)
        # EA ridge lines run north, with a higher back range to the east.
        w = frame(m, p[0], p[1])
        roof(m, 0, 4.38, w + 0.14, 8.92, 17.691, 3.474, 1.47)
        roof(m, 3.25, 13.281, 16.51, 9.02, 17.691, 5.132, 1.678)
        for x, y in ((7.34, 4.08), (6.65, 13.37)):
            m.box(x, y, 19.17, 0.614, 0.564, 4.13 if y > 9 else 2.601, RED, "brick")
        m.angles.pop()
    else:
        # The courtyard is open on the west. Keep the mapped perimeter. Step up
        # from the lower Blue Anchor Lane side to the square and Upper Bugle.
        # West eaves sit about two metres lower on the EA grid.
        site = sh.Polygon(p)
        for a, b, eave in (
            (-1140, -1117, 15.228),
            (-1117, -1100, 16.154),
            (-1100, -1080, 16.912),
        ):
            for wing in sh.get_parts(site.intersection(sh.box(a, 460, b, 520))):
                mass(m, list(wing.exterior.coords), 6.329, eave, RED)
        # Carry the short step at the north corner over the western return.
        frame(m, p[42], p[43])
        m.box(6.17, 4.079, 15.195, 4.16, 8.155, 0.959, RED, "brick")
        m.angles.pop()
        m.box(-1091.81, 477.44, 16.89, 6.71, 23.15, 0.814, RED, "brick")
        terrace(m, p[28], p[29], 9.13, 3, True)
        terrace(m, p[31], p[32], 9.134, 5, True)
        terrace(m, p[35], p[36], 9.013, 6, True)
        terrace(m, p[18], p[19], 6.641, 4, True)
        terrace(m, p[22], p[23], 7.392, 5, True)
        terrace(m, p[42], p[43], 7.692, 5)
        terrace(m, p[45], p[46], 6.634, 9)
        terrace(m, p[14], p[15], 7.61, 11)
        terrace(m, p[3], p[4], 7.24, 5)
        terrace(m, p[8], p[9], 7.87, 4)
        terrace(m, p[13], p[14], 8.379, 6)
        terrace(m, p[29], p[30], 9.204, 2)
        terrace(m, p[33], p[34], 9.213, 2)
        w = frame(m, p[31], p[36])
        m.box(0, 4.14, 16.85, w, 8.29, 0.662, RED, "brick")
        roof(m, -1.38, 4.14, w - 2.62, 8.56, 17.48, 1.867, 4.04)
        m.angles.pop()
        for i, j, eave, rise in (
            (18, 19, 15.228, 1.721),
            (22, 23, 16.154, 2.064),
            (38, 42, 16.154, 1.725),
            (42, 43, 16.154, 1.685),
            (45, 46, 15.228, 0.942),
        ):
            w = frame(m, p[i], p[j])
            roof(m, 0, 3.967, w + 0.12, 8.14, eave, rise, min(2.98, w * 0.336))
            m.angles.pop()


def garage(m, p):
    mass(m, p, 9.65, 11.952, (110, 70, 56))
    frame(m, p[1], p[2])
    for x in np.linspace(-6.612, 6.612, 5):
        panel(m, x, 0.045, 9.866, 3.059, 1.92, (185, 181, 166), "paint")
        for z in np.linspace(9.99, 11.649, 12):
            panel(m, x, 0.061, z, 3.054, 0.032, LEAD)
    m.box(0, 2.714, 11.93, 16.87, 5.714, 0.113, LEAD, "plain")
    m.angles.pop()


def houses(m, key, p):
    tall = key == HOUSE38
    base = 8.67
    high = 18.258 if tall else 16.925
    mass(m, p, 7.686, high, RUSSET)
    w = frame(m, p[0], p[1])
    for j in range(2):
        light(
            m,
            0,
            0.08,
            base + 3.16 + j * (2.54 if tall else 2.32),
            w * 0.648,
            1.646,
            5,
            3,
            0.214 if tall else 0,
        )
    m.box(0, -0.118, high - 0.988, w, 0.308, 0.823, WHITE if tall else RUSSET, "paint")
    m.box(0, -0.113, high - 0.143, w + 0.178, 0.383, 0.135, DARK, "paint")
    m.box(0, -0.092, base + 2.553, w, 0.316, 0.245, WHITE, "ashlar")
    m.box(0, -0.077, base - 0.298, w - 0.731, 0.265, 2.831, WHITE, "paint")
    for x in np.linspace(-1.41, 1.41, 14):
        panel(m, x, 0.221, base - 0.228, 0.013, 2.68, (166, 158, 142))
    m.box(0, -0.217, base + 0.581, 0.079, 0.032, 0.1, DARK, "paint")
    for s in (-1, 1):
        m.box(
            s * (w / 2 - 0.134),
            -0.121,
            base - 0.518,
            0.236,
            0.272,
            high - base + 0.426,
            BROWN,
            "brick",
        )
    m.angles.pop()


def build(m, key):
    p = footprints()[key]
    if key == HALL:
        woollen(m, p)
    elif key in (FOUR, FIVE):
        pair(m, key, p)
    elif key in (EAST, WEST, NORTH):
        housing(m, key, p)
    elif key == GARAGE:
        garage(m, p)
    else:
        houses(m, key, p)
