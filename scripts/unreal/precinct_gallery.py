"""Above Bar entrances to the two halves of Studio 144. East, north, ODN."""

import itertools
import math

import numpy as np
import shapely as sh
from centre_export import glyph

GALLERY = "way/396969423"
STUDIO = "way/704358239"
# Exact intersection of modern.gallery's cutback with the two exterior edges.
A = (-982.5834172469202, 1386.4165827530796)
B = (-988.9059609120521, 1380.094039087948)
NW = (-989.32, 1386.37)
SW = (-988.56, 1374.85)
MAST_N = (-990.52, 1404.32)
MAST_S = (-989.88, 1394.54)

BLACK = (28, 29, 30)
ZINC = (72, 72, 71)
STEEL = (175, 180, 178)
PALE = (232, 227, 213)
PAPER = (240, 238, 226)
GOLD = (199, 147, 69)
WOOD = (155, 111, 69)
SLATE = (52, 74, 86)
CARMINE = (154, 52, 56)
GLASS = (55, 80, 94)
POSTS = [
    (-997.75, y + 0.25)
    for y in (1375, 1377, 1379, 1381, 1383, 1385, 1387, 1392, 1394, 1396, 1398)
]
POTS = [(-983.25, 1388.25), (-977.25, 1388.25), (-973.25, 1392.75)]


def obstacles():
    return [sh.Point(x, y).buffer(0.23) for x, y in POSTS] + [
        sh.box(x - 0.52, y - 0.52, x + 0.52, y + 0.52) for x, y in POTS
    ]


def start(m, p, q):
    dx, dy = np.subtract(q, p)
    m.angles.append((math.atan2(dy, dx), *np.mean([p, q], axis=0)))
    return math.hypot(dx, dy)


def b(m, x, t, z, w, d, h, c=BLACK, r="paint"):
    m.box(x, -t, z, w, d, h, c, r)


def face(m, x, t, z, w, h, c, r="plain"):
    m.poly(
        [
            (x - w / 2, -t, z),
            (x + w / 2, -t, z),
            (x + w / 2, -t, z + h),
            (x - w / 2, -t, z + h),
        ],
        c,
        r,
    )


def sign(m, text, x, t, z, width, height, c=PAPER):
    """Plain lettering in the original capitalisation using Blender's Bfont."""
    glyphs = []
    cursor = 0.0
    for char in text:
        if char == " ":
            cursor += 0.3
            continue
        vertices, w = glyph(char)
        glyphs.append(vertices + [cursor, 0])
        cursor += w - 0.049
    scale = min(height / 0.69, width / cursor)
    for tri in np.concatenate(glyphs):
        p = (tri - [cursor / 2, 0.35]) * scale
        u, v = p[1:] - p[0]
        area = u[0] * v[1] - u[1] * v[0]
        if abs(area) > 4e-5:
            m.poly(
                [(x + dx, -t, z + dz) for dx, dz in (p if area > 0 else p[::-1])],
                c,
                "plain",
            )


def panels(m, x0, x1, z0, z1, t, rng):
    """Pale, staggered stone facing. Backing shows through the narrow joints."""
    w = x1 - x0
    b(m, (x0 + x1) * 0.5, t - 0.035, z0, w, 0.062, z1 - z0, (149, 143, 135), "plain")
    h = (z1 - z0) / round((z1 - z0) / 0.555)
    for i, z in enumerate(np.arange(z0, z1 - 0.05, h)):
        stops = [x0, *np.arange(x0 + (0.415 if i % 2 else 0.83), x1 - 0.09, 0.83), x1]
        for a, q in itertools.pairwise(stops):
            colour = np.array((216, 209, 195)) * rng.uniform(0.939, 1.028)
            face(m, (a + q) * 0.5, t, z, q - a - 0.011, h - 0.012, colour)


def stone(m, rng):
    w = start(m, NW, SW)
    panels(m, -w / 2, w / 2, 26.60, 28.60, 0.114, rng)
    # Retain the slit window through the terminal pier at the south end.
    slit = w / 2 - 1.736
    left = -w / 2 + math.dist(NW, B)
    panels(m, left, slit - 0.625, 16.26, 26.60, 0.114, rng)
    panels(m, slit + 0.625, w / 2, 16.26, 26.60, 0.114, rng)
    panels(m, slit - 0.625, slit + 0.625, 25.0, 26.60, 0.114, rng)
    face(m, slit, 0.139, 16.39, 1.25, 8.61, GLASS, "glass")
    for j in (-1, 1):
        b(m, slit + j * 0.597, 0.152, 16.38, 0.073, 0.139, 8.62)
    for z in (16.53, 19.23, 22.30, 24.97):
        b(m, slit, 0.159, z, 1.24, 0.096, 0.055)
    m.angles.pop()
    # North return, joint lines around the canopy and blank service panels.
    w = start(m, (-951.72, 1386.63), NW)
    edge = w / 2 - math.dist(NW, A)
    panels(m, edge - 5.81, w / 2, 26.60, 28.60, 0.122, rng)
    panels(m, edge - 5.81, edge, 16.34, 26.60, 0.122, rng)
    for j in range(2):
        x = edge - 8.12 - j * 4.69
        b(m, x, 0.161, 16.89, 1.26, 0.121, 2.22)
        face(m, x, 0.227, 16.98, 1.12, 2.04, PALE)
        face(m, x, 0.234, 17.43, 1.07, 1.03, SLATE if j else CARMINE)
        sign(m, "City Eye" if j else "Gallery", x, 0.252, 18.74, 0.92, 0.151, BLACK)
    m.angles.pop()

    w = start(m, MAST_N, MAST_S)
    panels(m, -w / 2, w / 2, 30.71, 32.36, 0.312, rng)
    panels(m, -w / 2, -w * 0.35, 16.35, 30.71, 0.312, rng)
    panels(m, w * 0.35, w / 2, 16.35, 30.71, 0.312, rng)
    m.angles.pop()


def posters(m, x, width, floor, height, t, mast, j):
    # Contemporary exhibition graphics are temporary. Use original abstract
    # colour studies in place of reproducing a commissioned work.
    colours = (
        ((84, 87, 124), (132, 52, 68), (181, 118, 86))
        if not mast
        else ((51, 51, 62), (49, 46, 48), (37, 53, 53))
    )
    for i in (0, 1):
        z = floor + i * height / 2
        base = colours[(j + i) % 3]
        face(m, x, t, z, width, height / 2 - 0.058, base)
        if mast:
            for k in range(9):
                side = (-1) ** (k + i + j)
                a = z + 0.06 + k * 0.448
                c = (GOLD, CARMINE, SLATE, BLACK, PAPER)[(i + j + k) % 5]
                m.poly(
                    [
                        (x - side * 0.432 * width, -t - 0.007, a),
                        (x + side * 0.426 * width, -t - 0.007, a + 0.36),
                        (x + side * 0.426 * width, -t - 0.007, a + 0.091),
                    ],
                    c,
                    "plain",
                )
        else:
            # Tonal border lines echo the printed backlit displays.
            for k in range(5):
                q = np.array(base) * (0.74 + 0.092 * k)
                face(m, x, t + 0.006, z + 0.087 + k * 0.086, 0.88 * width, 0.064, q)
            if not i:
                sign(
                    m,
                    ("Art", "Film", "City")[j],
                    x,
                    t + 0.015,
                    z + height * 0.29,
                    width * 0.78,
                    0.245,
                )


def entrance(m, mast):
    if mast:
        length = start(m, MAST_N, MAST_S)
        w = length * 0.70
        z = 16.54
        h = 14.17
        t = 0.328
    else:
        w = start(m, A, B)
        z = 16.49
        h = 10.065
        t = 0.163
    # Seal old members immediately behind a second skin. Positions of the
    # doors and sloped glazing derive from the retained v2 wall, in metres.
    b(m, 0, t - 0.027, z - 0.17, w, 0.051, h + 0.173, BLACK)
    face(m, 0, t + 0.005, z, w - 0.081, h, GLASS, "glass")
    b(m, 0, t + 0.077, z - 0.164, w, 0.36, 0.19, STEEL)
    division = z + (5.31 if mast else 5.03)
    for j in range(3):
        x = (j - 1) * w / 3
        posters(m, x, w / 3 - 0.08, division, h + z - division, t + 0.023, mast, j)
    for dx in np.linspace(-w / 2, w / 2, 4):
        b(m, dx, t + 0.082, z, 0.083, 0.12, h, BLACK)
    for g in (
        z + 2.59,
        z + 3.27,
        division,
        division + (z + h - division) / 2,
        z + h - 0.082,
    ):
        b(m, 0, t + 0.081, g, w, 0.096, 0.074)
    # Large glazed leaves, narrow sidelights, kick plates, and pull handles.
    for j in range(3):
        x = (j - 1) * w / 3
        b(m, x, t + 0.116, z + 2.384, w / 3 - 0.04, 0.173, 0.292, (44, 45, 44))
        for i in (-1, 1):
            u = x + i * 0.45
            face(m, u, t + 0.135, z + 0.067, 0.876, 2.296, (52, 67, 66), "glass")
            for dz in (z + 0.133, z + 2.315):
                b(m, u, t + 0.155, dz, 0.88, 0.073, 0.045, STEEL)
            for k in (0, 1):
                b(
                    m,
                    x + i * (0.037 + k * 0.857),
                    t + 0.162,
                    z,
                    0.056,
                    0.088,
                    2.424,
                    ZINC,
                )
            b(m, x + i * 0.137, t + 0.245, z + 0.754, 0.033, 0.077, 0.61, STEEL)
            for dz in (0.777, 1.34):
                b(m, x + i * 0.137, t + 0.204, z + dz, 0.033, 0.105, 0.027, STEEL)
            if mast:
                for k in range(3):
                    v = x + i * (0.31 + k * 0.117)
                    m.poly(
                        [
                            (v, -t - 0.191, z + 0.78),
                            (v, -t - 0.191, z + 1.47),
                            (v + i * 0.093, -t - 0.191, z + 1.13),
                        ],
                        PALE,
                        "plain",
                    )
            else:
                for k in range(5):
                    b(
                        m,
                        u + 0.127 * k - 0.254,
                        t + 0.191,
                        z + 1.49,
                        0.034,
                        0.019,
                        0.034,
                        PALE,
                    )
        word = (
            ("Box Office", "Welcome", "Studios")[j]
            if mast
            else ("Free entry", "Open", "Free entry")[j]
        )
        sign(m, word, x, t + 0.212, z + 2.529, 1.56, 0.113)
    # Horizontal safety rails behind the physically modelled letter faces.
    for zz in np.arange(z + 3.09, division, 0.355):
        b(m, 0, t + 0.171, zz, w, 0.047, 0.032, ZINC)
    if mast:
        sign(m, "MAST", 0, t + 0.224, z + 4.35, w * 0.87, 1.125)
        sign(m, "Mayflower Studios", 0, t + 0.224, z + 3.47, w * 0.862, 0.447)
    else:
        for label, y, d in (
            ("John", 4.631, -0.361),
            ("Hansard", 4.089, -0.292),
            ("Gallery", 3.546, -0.26),
        ):
            sign(m, label, w * d, t + 0.224, z + y, w * 0.416, 0.504)
        sign(m, "CITY", w * 0.125, t + 0.224, z + 4.06, w * 0.197, 0.502)
        b(m, w * 0.344, t + 0.218, z + 3.669, w * 0.226, 0.038, 0.785, PALE)
        sign(m, "EYE", w * 0.344, t + 0.246, z + 4.06, w * 0.197, 0.502, BLACK)
    # Recessed bronze cornice, warm pin spots, glazed threshold.
    b(m, 0, t + 0.107, z + h - 0.12, w, 0.232, 0.113, (130, 98, 57))
    for k in range(6):
        b(
            m,
            (k - 2.5) * w / 6,
            t + 0.175,
            z + h - 0.15,
            0.091,
            0.102,
            0.041,
            PALE,
            "lamp",
        )
    m.angles.pop()


def street(m, rng):
    # Ground heights are barycentrically interpolated from the terrain used by the driver.
    from pathlib import Path

    heights = np.fromfile(
        Path("unreal/CityForge/Content/CityForge/SurveyGrove04/ground.bin"),
        "<f4",
        offset=4120 * 6880,
    ).reshape(259, 431)

    def ground(x, y):
        u, v = (x + 2240) / 8, (1600 - y) / 8
        i, j = int(u), int(v)
        u, v = u - i, v - j
        return float(
            (1 - max(u, v)) * heights[j, i]
            + min(u, v) * heights[j + 1, i + 1]
            + max(u - v, 0) * heights[j, i + 1]
            + max(v - u, 0) * heights[j + 1, i]
        )

    for index, (x, y) in enumerate(POSTS):
        z = ground(x, y)
        steel = BLACK if index in [3, 4, 5, 6] else STEEL
        for r, lo, hi, c in [
            (0.125, -0.024, 0.055, ZINC),
            (0.056, 0.039, 0.894, steel),
            (0.057, 0.894, 0.944, PALE),
            (0.056, 0.944, 1.0, steel),
        ]:
            p = np.linspace(0, 2 * np.pi, 11)
            for t, q in itertools.pairwise(p):

                def at(v, h, x=x, y=y, z=z, r=r):
                    return (x + r * np.cos(v), y + r * np.sin(v), z + h)

                m.poly([at(t, lo), at(q, lo), at(q, hi), at(t, hi)], c, "paint")
                m.poly([(x, y, z + hi), at(t, hi), at(q, hi)], c, "paint")
    for i, (x, y) in enumerate(POTS):
        z = ground(x, y)
        m.angles.append((0.041, x, y))
        b(m, 0, 0, z - 0.06, 0.858, 0.858, 0.82, ZINC)
        for side in range(4):
            m.angles.append((side * np.pi / 2, 0, 0))
            for j in range(6):
                b(
                    m,
                    0,
                    0.443,
                    z + 0.098 + 0.11 * j,
                    0.884,
                    0.044,
                    0.097,
                    WOOD if i else SLATE,
                    "plain",
                )
            for j in (-1, 1):
                b(m, j * 0.373, 0.465, z + 0.086, 0.052, 0.033, 0.705, STEEL)
            b(m, 0, 0.42, z + 0.771, 0.923, 0.093, 0.049, ZINC)
            m.angles.pop()
        b(m, 0, 0, z + 0.731, 0.79, 0.79, 0.066, (60, 45, 33), "plain")
        if i == 0:
            b(m, 0, 0, z + 0.75, 0.065, 0.065, 0.901, WOOD, "plain")
        for j in range(280):
            xyz = rng.normal(size=3)
            xyz = xyz / np.linalg.norm(xyz) * rng.uniform(0.18, 0.527) * [1, 1, 0.79]
            if i:
                xyz[2] = abs(xyz[2]) * 0.54
            xyz[2] += z + (1.654 if not i else 0.83)
            a = rng.uniform(0, 2 * np.pi)
            u = 0.109 * np.array([np.cos(a), np.sin(a), 0.43])
            v = 0.066 * np.array([-np.sin(a), np.cos(a), -0.34])
            tint = np.array((94, 111, 42)) * rng.uniform(0.555, 1.24)
            m.poly([xyz - u, xyz + v, xyz + u, xyz - v], tint, "plain")
        m.angles.pop()


def build(m):
    rng = np.random.default_rng(7570646)
    stone(m, rng)
    entrance(m, False)
    entrance(m, True)
    street(m, rng)
