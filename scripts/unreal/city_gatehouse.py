"""Gatehouse Apartments on East Street.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See gatehouse.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap, rain, shutter
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/gatehouse.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in data["buildings"] + data["extension"]
        if r["id"] in KEYS
    }


BRICK = (153, 78, 52)
BUFF = (186, 117, 86)
SOOT = (108, 58, 49)
INK = (45, 48, 53)
BLACK = (28, 34, 40)
GREY = (91, 88, 83)
IRON = (109, 119, 124)
LIGHT = (209, 208, 198)
PALE = (177, 183, 184)
BLUE = (31, 66, 117)
RED = (159, 47, 40)
OCHRE = (210, 159, 63)
DARK = (47, 64, 78)
PINE = (89, 104, 65)
FELT = (108, 99, 94)
TILE = (91, 81, 77)


MOSS = (112, 107, 74)
METAL = (192, 186, 166)
GREEN = (55, 93, 74)
SAGE = (134, 148, 111)
ICE = (213, 216, 212)
NEAR = (83, 90, 96)
DUST = (102, 95, 88)


def slice_plan(p, x0=-65, y0=-65, x1=65, y1=65):
    return p.intersection(sh.box(x0, y0, x1, y1))


def row(m, x, z, w, h, n=3, c=LIGHT):
    win(m, x, z, w, h, n, 1, c, 0.138, DARK)
    trim(m, x, 0.195, z - 0.127, w + 0.177, 0.103, c, 0.247)


def raking(m, level, lo, hi, peak, c):
    cap(m, level, lo, -0.061, peak, -0.061, c, 0.166)
    cap(m, level, peak, -0.061, hi, -0.061, c, 0.166)


REDWALL = (153, 69, 57)
GOLD = (181, 149, 65)
GREYBRICK = (114, 92, 75)
CONCRETE = (177, 174, 160)
ASH = (130, 139, 142)
SLATE = (86, 83, 81)
SOFT = (210, 204, 190)
NAVY = (54, 66, 82)


def hipform(m, lo, hi, front, back, ridge, eave, top, clad=SLATE):
    a = (lo, front, eave)
    b = (hi, front, eave)
    c = (hi, back, eave)
    d = (lo, back, eave)
    u = (lo + ridge - front, ridge, top)
    v = (hi + front - ridge, ridge, top)
    for face in [[a, b, v, u], [b, c, v], [c, d, u, v], [d, a, u]]:
        m.poly(face, clad, "paint")
    for x, y in [(a, u), (b, v), (c, v), (d, u), (u, v)]:
        rod(m, x, y, 0.089, TILE)


def pilaster(m, x, g, z, c, w=0.166, d=0.172):
    trim(m, x, d, g, w, z - g, c, d + 0.035)
    for v in (g, z - 0.187):
        trim(m, x, d + 0.068, v, w + 0.136, 0.184, c, d + 0.104)


WHITE = (228, 224, 214)
STOCK = (191, 151, 100)
SAND = (166, 138, 102)
MALT = (144, 110, 77)
RUSSET = (150, 68, 51)
BRONZE = (83, 72, 65)
BLACK = (34, 40, 44)
SEA = (72, 94, 108)
ZINC = (71, 78, 83)
GREEN = (82, 111, 52)


def light(m, x, z, w, h=2.012, d=0.133):
    # One broad pane beside a narrow opening light and deep charcoal reveal.
    win(m, x, z, w, h, 1, 1, BLACK, d, SEA)
    trim(m, x - 0.114 * w, d + 0.009, z, 0.051, h, BLACK, 0.058)
    trim(m, x - 0.303 * w, d + 0.015, z + h * 0.621, w * 0.399, 0.048, INK, 0.054)
    trim(m, x, d + 0.064, z - 0.093, w + 0.142, 0.089, BLACK, 0.195)


def rail(m, x, z, width, d, depth):
    trim(m, x, d, z, width, 0.064, ZINC, 0.082)
    trim(m, x, d, z + 1.112, width, 0.071, INK, 0.086)
    posts = max(8, round(width / 0.149))
    for u in np.linspace(x - 0.5 * width, x + 0.5 * width, posts):
        m.poly(
            [
                (u - 0.019, -d, z),
                (u + 0.019, -d, z),
                (u + 0.019, -d, z + 1.155),
                (u - 0.019, -d, z + 1.155),
            ],
            BLACK,
            "paint",
        )
    for side in (-0.5, 0.5):
        xx = x + side * width
        strip(m, xx, -d + depth / 2, z + 1.092, 0.054, depth, 0.063, ZINC)
        for y in np.arange(0.192, depth, 0.168):
            m.poly(
                [
                    (xx, -d + y - 0.021, z),
                    (xx, -d + y + 0.021, z),
                    (xx, -d + y + 0.021, z + 1.116),
                    (xx, -d + y - 0.021, z + 1.116),
                ],
                INK,
                "paint",
            )


def balcony_stack(m, x, base, width, framed):
    if framed:
        for hand in [-1, 1]:
            m.box(
                x + hand * (width * 0.5 + 0.326),
                -0.836,
                base - 0.419,
                0.671,
                1.688,
                17.438,
                STOCK,
                "brick",
            )
        m.box(x, -0.836, base + 16.014, width + 0.094, 1.692, 1.005, STOCK, "brick")
        strip(m, x, -0.851, base + 17.019, width + 1.435, 1.79, 0.109, INK)
    for j in range(4):
        z = base + 3.493 + j * 3.013
        strip(m, x, -0.822, z, width + 0.158, 1.681, 0.312, ZINC)
        strip(m, x, -0.817, z - 0.058, width + 0.106, 1.559, 0.093, MALT)
        light(m, x, z + 0.316, width - 0.435, 2.345)
        rail(m, x, z + 0.305, width - 0.111, 1.53, 1.491)


def street(m, a, b, count, z, framed, entry=None, mirror=False):
    width = frame(m, a, b)
    pitch = width / count
    trim(m, 0, 0.136, z + 16.294, width + 0.091, 0.095, ZINC, 0.254)
    for i in range(count):
        c = width * ((i + 0.5) / count - 0.5)
        hand = -1 if mirror else 1
        centre = c - hand * pitch * 0.265
        bw = min(3.611, pitch * 0.324)
        balcony_stack(m, centre, z, bw, i in framed)
        for j in range(4):
            v = z + 4.245 + j * 3.015
            for dx, w in [(0.081, 1.053), (0.344, 1.826)]:
                light(m, c + hand * pitch * dx, v, w)
        for dx, w in [(-0.266, bw - 0.362), (0.081, 1.775), (0.343, 2.039)]:
            x = c + hand * pitch * dx
            win(m, x, z + 0.026, w, 3.121, 2, 1, INK, 0.158, DARK)
            trim(m, x, 0.19, z + 2.636, w + 0.123, 0.487, BLACK, 0.194)
        if i == entry:
            trim(m, c, 0.181, z + 2.588, pitch * 0.837, 0.612, INK, 0.219)
            sign(m, "GATEHOUSE", c, 0.321, z + 2.895, 3.475, 0.277, WHITE)
            trim(m, c - 1.113, 0.185, z + 1.091, 0.436, 0.675, RED, 0.203)
            strip(m, c - 1.114, -0.223, z + 1.268, 0.275, 0.193, 0.288, IRON)
        if i % 2:
            rain(m, c - 0.488 * pitch, z, 20.399)
    m.angles.pop()


def arm_end(m, a, b, z, n):
    w = frame(m, a, b)
    for j in range(4):
        for x in np.linspace(-w / 2 + 1.772, w / 2 - 1.77, n):
            light(m, x, z + 4.275 + j * 3.011, 1.545)
    trim(m, 0, 0.104, z + 16.269, w + 0.074, 0.129, INK, 0.254)
    for x in np.linspace(-w * 0.37, w * 0.37, n):
        win(m, x, z, 2.264, 3.151, 2, 1, INK, 0.141, NAVY)
    m.angles.pop()


def tower(m, p, q):
    # Fifteen levels. The northern and southern ends have different
    # cladding. The west face steps from red to grey at the crown.
    south = slice_plan(p, y0=26.837, x1=-11.32)
    roof(m, slice_plan(south, y0=37.797), 3.67, 49.364, STOCK, SLATE, "brick")
    roof(
        m,
        slice_plan(south, y1=37.797, x0=-19.215),
        3.622,
        46.308,
        RUSSET,
        FELT,
        "brick",
    )
    roof(
        m, slice_plan(south, y1=37.797, x1=-19.215), 3.621, 46.308, STOCK, FELT, "brick"
    )
    roof(m, slice_plan(south, y1=37.797), 46.279, 49.381, SAND, FELT, "brick")
    # Suppress thin surface joins at the stair end with a dark cap.
    for a, b in [(q[6], (-25.058, 26.84)), ((-11.385, 26.841), q[5])]:
        width = frame(m, a, b)
        trim(m, 0, 0.142, 49.259, width + 0.183, 0.125, INK, 0.291)
        # Two deep balcony strips either side of a pair of narrow lights.
        for i in range(14):
            z = 7.967 + i * 2.934
            for cx in (-4.943, 4.943):
                trim(m, cx, 0.068, z + 0.081, 3.285, 2.816, BLACK, 0.157)
                win(m, cx, z + 0.273, 2.886, 2.173, 2, 1, BRONZE, 0.176, NAVY)
                strip(m, cx, -0.393, z, 3.343, 0.972, 0.223, IRON)
                rail(m, cx, z + 0.205, 3.231, 0.767, 0.654)
            for x in (-9.118, -1.324, 1.324, 9.132):
                light(m, x, z + 0.674, 1.398, 1.837)
        for x in np.linspace(-8.868, 8.868, 5):
            win(m, x, 4.191, 2.319, 3.292, 2, 1, BLACK, 0.158, DARK)
        for cx in (-4.943, 4.943):
            for hand in [-1, 1]:
                m.box(
                    cx + 1.786 * hand,
                    -0.44,
                    3.845,
                    0.323,
                    0.929,
                    45.429,
                    STOCK if a[0] < -20 else RUSSET,
                    "brick",
                )
        m.angles.pop()
    for j, (a, b) in enumerate([((-25.051, 26.857), (-11.369, 26.857)), (q[5], q[6])]):
        w = frame(m, a, b)
        for i in range(14):
            z = 7.968 + i * 2.935
            if j or i >= 4:
                light(m, -4.079, z + 0.637, 2.447 if i % 2 == 0 else 1.243, 1.836)
                win(m, 1.625, z + 1.124, 1.059, 0.887, 1, 1, INK, 0.13, SEA)
                light(m, 4.398, z + 0.629, 1.113, 1.781)
        if j:
            win(m, 0, 4.176, 4.219, 3.296, 3, 1, IRON, 0.138, NEAR)
        trim(m, 0, 0.113, 49.251, w + 0.16, 0.136, INK, 0.216)
        rain(m, w / 2 - 0.491, 4.131, 49.365, INK)
        m.angles.pop()


def terrace(m):
    # Stone pavers, a slender pergola on four uprights and inset lawns.
    strip(m, -18.319, 13.308, 20.624, 11.231, 21.882, 0.197, SOFT)
    for x in [-21.386, -15.312]:
        for y in [6.662, 15.996]:
            strip(m, x, y, 20.783, 4.946, 5.453, 0.079, GREEN)
            for hand in (-1, 1):
                shrub(m, x + hand * 1.814, -y, 20.814, 0.428, 0.872)
    for y in np.arange(2.28, 24.556, 1.761):
        strip(m, -24.472, y, 20.556, 0.074, 0.074, 1.925, BLACK)
    m.box(-24.47, 13.487, 20.639, 0.046, 22.597, 1.787, NAVY, "glass")
    strip(m, -24.472, 13.501, 22.421, 0.087, 22.6, 0.053, BLACK)
    for x in (-21.982, -17.811):
        for y in (10.032, 14.238):
            strip(m, x, y, 20.729, 0.156, 0.156, 2.753, BLACK)
        strip(m, x, 12.135, 23.452, 0.147, 4.601, 0.173, INK)
    for y in np.linspace(9.954, 14.371, 8):
        strip(m, -19.894, y, 23.585, 4.565, 0.138, 0.137, BLACK)
    strip(m, -19.898, 12.089, 21.478, 1.319, 2.811, 0.12, MALT)
    for x in [-20.398, -19.398]:
        for y in (10.949, 13.197):
            strip(m, x, y, 20.782, 0.097, 0.097, 0.742, IRON)
    for x in (-12.722, -9.061):
        strip(m, x, 6.74, 20.717, 2.568, 6.972, 3.177, SAND)
        strip(m, x, 6.74, 23.794, 2.678, 7.111, 0.139, INK)


def gatehouse(m, p, q, g):
    # The west shoulder falls to service height before Bell Street.
    roof(m, slice_plan(p, x1=-11.339, y1=26.837), 3.486, 20.699, STOCK, FELT, "brick")
    roof(m, slice_plan(p, x0=-11.339, y1=40.377), 3.49, 20.866, STOCK, FELT, "brick")
    roof(m, slice_plan(p, x0=7.91, y0=40.377), 3.478, 11.113, MALT, SLATE, "brick")
    tower(m, p, q)
    street(m, q[7], q[0], 5, 4.537, {1, 2, 3}, 3)
    street(m, q[0], (25.045, 40.371), 4, 4.492, {1, 3})
    street(m, (-25.05, 26.791), q[7], 3, 4.263, {0, 1, 2}, mirror=True)
    arm_end(m, (8.68, 40.378), q[3], 4.377, 5)
    arm_end(m, q[3], q[4], 4.315, 4)
    arm_end(m, q[4], (-11.385, 26.828), 4.292, 2)
    frame(m, q[1], q[2])
    for x in (-5.388, 0.067, 5.388):
        shutter(m, x, 4.073, 4.269, 3.257, NEAR, INK)
    trim(m, 0, 0.122, 10.957, 16.329, 0.162, IRON, 0.21)
    m.angles.pop()
    terrace(m)


BUILDERS = {"gatehouse": gatehouse}


def blockers():
    s = next(iter(STUDY.values()))["design"]
    _, mid, ax = locality(s)
    q = (next(iter(outlines().values())) - mid) @ ax
    out = []
    for a, b, count, framed, hand in [
        (q[7], q[0], 5, [1, 2, 3], 1),
        (q[0], np.array([25.045, 40.371]), 4, [1, 3], 1),
        (np.array([-25.05, 26.791]), q[7], 3, [0, 1, 2], -1),
    ]:
        width = np.linalg.norm(b - a)
        pitch = width / count
        u = (b - a) / width
        v = np.array([u[1], -u[0]])
        for i in framed:
            for side in (-1, 1):
                x = pitch * (i + 0.5 - hand * 0.265) + side * (
                    min(3.611, pitch * 0.324) * 0.5 + 0.326
                )
                for d in [0.221, 0.627, 1.044, 1.452]:
                    out.append((*(mid + ax @ (a + x * u + d * v)), 0.443))
    for a, b in [
        (q[6], np.array([-25.058, 26.84])),
        (np.array([-11.385, 26.841]), q[5]),
    ]:
        u = (b - a) / np.linalg.norm(b - a)
        v = np.array([u[1], -u[0]])
        for x in (-6.729, -3.157, 3.157, 6.729):
            for d in [0.196, 0.553, 0.818]:
                out.append((*(mid + ax @ ((a + b) * 0.5 + x * u + d * v)), 0.321))
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
