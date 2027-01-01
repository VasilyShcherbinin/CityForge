"""The Orchard Centre, Lime Street return and corner shop.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See limeyard.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap, door, rain
from city_swift import locality
from city_westplots import frame, rod, roof, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/limeyard.json").read_bytes())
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


GREEN = (45, 85, 64)
WHITE = (229, 226, 216)
PLUM = (114, 51, 46)
BROWN = (134, 67, 47)
RUST = (148, 66, 48)
PANEL = (185, 87, 73)
CLAY = (114, 81, 63)
CREAM = (211, 194, 162)


def nursery_board(m, x, z, w, h, d):
    board(m, x, z, w, h, WHITE, d)
    sign(m, "PAINT POTS", x, d + 0.106, z + h * 0.649, w * 0.857, h * 0.219, BLUE)
    sign(m, "NURSERY", x, d + 0.104, z + h * 0.315, w * 0.576, h * 0.13, RED)
    trim(m, x, d + 0.107, z + 0.072, w * 0.8, 0.028, BLUE, 0.066)


def nursery(m, p, q, g):
    def level(x, y):
        return 9.643 - 0.246 * abs(x + 0.288)

    for x0, x1 in [(-9, -0.288), (-0.288, 8)]:
        roof(m, slice_plan(p, x0=x0, x1=x1), g - 0.368, level, BROWN, SLATE, "brick")
    for a, b in [(2, 3), (4, 5), (0, 1)]:
        w = frame(m, q[a], q[b])
        offset = q[a, 0] + w / 2

        def L(x, offset=offset):
            return level(x + offset, 0)

        for left, right in (
            [(-w / 2 - 0.099, -0.288), (-0.288, w / 2 + 0.099)]
            if a == 2
            else [(-w / 2 - 0.086, w / 2 + 0.097)]
        ):
            m.poly(
                [
                    (left, -0.16, L(left) - 0.184),
                    (right, -0.16, L(right) - 0.184),
                    (right, -0.16, L(right) + 0.072),
                    (left, -0.16, L(left) + 0.072),
                ],
                WHITE,
                "paint",
            )
            rod(
                m,
                (left, -0.169, L(left) + 0.077),
                (right, -0.169, L(right) + 0.077),
                0.063,
                GREY,
            )
        if a == 2:
            trim(m, -2.348, 0.107, 5.393, 0.093, 1.872, WHITE, 0.151)
            trim(m, -2.354, 0.111, 6.744, 1.107, 0.091, WHITE, 0.148)
            strip(m, 1.433, -0.389, 4.114, 4.831, 1.287, 0.577, PLUM)
            strip(m, 1.451, -0.954, 4.126, 4.814, 0.439, 0.301, SOOT)
            win(m, 1.451, 4.681, 3.247, 2.125, 3, 1, WHITE, 0.133, NAVY)
            trim(m, 1.485, 0.197, 4.757, 0.069, 2.164, WHITE, 0.097)
            trim(m, 1.446, 0.201, 6.517, 3.251, 0.066, LIGHT, 0.132)
            trim(m, -0.356, 0.191, 4.349, 0.234, 4.456, BROWN, 0.381, "brick")
            trim(m, 3.264, 0.207, 4.347, 0.279, 4.288, BROWN, 0.396, "brick")
            nursery_board(m, 1.46, 6.853, 3.358, 1.62, 0.166)
        elif a == 4:
            win(m, -0.127, 6.059, 1.224, 0.825, 2, 1, WHITE, 0.136, DARK)
        else:
            win(m, 0.026, 5.314, 1.556, 1.41, 2, 1, WHITE, 0.159, NAVY)
        m.angles.pop()
    for a, b in [(3, 4), (5, 6), (7, 0)]:
        w = frame(m, q[a], q[b])
        eave = level(q[a][0], 0)
        trim(m, 0, 0.125, eave - 0.17, w + 0.238, 0.224, WHITE, 0.224)
        trim(m, 0, 0.185, eave + 0.063, w + 0.241, 0.069, SLATE, 0.256)
        if a == 3:
            win(m, 0.173, 5.608, 2.054, 1.611, 2, 1, WHITE, 0.139, DARK)
            trim(m, 0.171, 0.148, 6.765, 2.131, 0.069, WHITE, 0.086)
            nursery_board(m, 0.176, 7.245, 2.116, 1.081, 0.128)
        elif a == 5:
            for x in (-5.063, -3.698, -2.277):
                row(m, x, 5.911, 0.534, 0.911, 1)
            for x in (1.857, 3.059):
                row(m, x, 4.938, 0.606, 1.917, 1)
            rain(m, -w / 2 + 0.077, g, 7.461, WHITE)
        else:
            for x in np.linspace(-5.323, 5.434, 5):
                row(m, x, 5.748, 1.085, 0.984, 2)
            m.box(0, -0.512, 3.941, w - 0.53, 0.109, 2.348, DUST, "paint")
            for x in np.arange(-6.723, 6.657, 0.266):
                strip(m, x, -0.58, 4.187, 0.041, 0.027, 2.073, GREYBRICK)
        m.angles.pop()
    rod(m, (4.687, 1.01, 4.036), (4.687, 1.01, 5.433), 0.067, BLACK)
    for z in (4.682, 4.937, 5.242):
        rod(m, (4.687, 1.01, z), (4.687, 1.01, z + 0.113), 0.073, OCHRE)


def stack(m, x, y):
    strip(m, x, y, 11.367, 0.641, 0.866, 1.985, SOOT)
    strip(m, x, y, 13.27, 0.753, 0.997, 0.155, TILE)
    rod(m, (x, y, 13.383), (x, y, 13.655), 0.123, GREY)
    rod(m, (x, y, 13.632), (x, y, 13.699), 0.202, INK)


def gable(m, p, q, g):
    def top(x, y):
        return 12.463 - 0.779 * abs(y - 4.032)

    for a, b in [(-2, 4.032), (4.032, 7)]:
        roof(m, slice_plan(p, y0=a, y1=b), 4.076, top, BROWN, CLAY, "brick")
    rod(m, (-4.527, 4.032, 12.456), (4.492, 4.032, 12.456), 0.077, CLAY)
    stack(m, -2.647, 4.789)
    stack(m, 2.617, 4.093)
    trim(m, 0, 0.065, 9.17, 8.817, 0.199, INK, 0.143)
    trim(m, 0, 0.054, 7.006, 8.725, 2.119, CREAM, 0.106)
    trim(m, 0, 0.065, 4.327, 8.691, 2.797, PANEL, 0.131)
    door(m, -3.194, 4.487, PLUM)
    for x in [-0.953, 2.487]:
        win(m, x, 7.503, 2.024, 1.203, 3, 1, WHITE, 0.162, DARK)
        win(m, x, 4.976, 2.413, 1.562, 3, 1, WHITE, 0.184, DARK)
    rain(m, 4.178, 4.429, 9.35)
    frame(m, q[1], q[2])
    rain(m, -0.446, g, 10.526, PALE)
    rod(m, (-0.443, -0.121, 10.465), (-1.065, -0.121, 10.895), 0.061, PALE)
    rod(m, (-1.064, -0.121, 10.861), (-1.063, -0.121, 11.679), 0.061, PALE)
    trim(m, 0, 0.045, 4.401, 6.744, 0.248, SOOT, 0.11)
    for x in (1.44, 2.133):
        strip(m, x, -0.401, 4.342, 0.614, 0.662, 1.039, GREEN)
        strip(m, x, -0.401, 5.35, 0.666, 0.718, 0.108, INK)
    m.angles.pop()
    frame(m, q[0], q[1])
    for x in (-2.668, 0, 2.642):
        win(m, x, 7.711, 1.411, 1.263, 2, 1, LIGHT, 0.139, DARK)
        if x:
            win(m, x, 5.169, 1.411, 1.227, 2, 1, LIGHT, 0.14, NEAR)
        else:
            door(m, 0, 4.472, BLUE)
    m.angles.pop()


def turn(m, p, q, g):
    for y0, y1 in ((-0.5, 4.118), (4.118, 6.177)):
        for x0, x1 in [(-3, 0.252), (0.252, 3)]:
            roof(
                m,
                slice_plan(p, x0, y0, x1, y1),
                4.026,
                lambda x, y: max(
                    12.455 - 0.766 * abs(y - 4.118),
                    12.529 - 1.135 * abs(x - 0.252) if y > 4 else 0,
                ),
                SOOT,
                CLAY,
                "brick",
            )
    for x0, x1 in [(-3, 0.252), (0.252, 3)]:
        roof(
            m,
            slice_plan(p, x0, 6.177, x1, 14),
            4.029,
            lambda x, y: 12.529 - 1.135 * abs(x - 0.252),
            SOOT,
            CLAY,
            "brick",
        )
    trim(m, 0, 0.075, 9.169, 5.232, 0.157, INK, 0.141)
    for x in [-1.475, 0.016, 1.482]:
        for z in [4.953, 7.434]:
            win(m, x, z, 0.934, 1.361, 2, 2, CREAM, 0.138, DARK)
        trim(m, x, 0.061, 8.839, 1.127, 0.156, BROWN, 0.121, "brick")
    rain(m, 2.427, 4.29, 9.292)
    strip(m, 7.677, 0.256, 4.183, 0.541, 0.568, 1.067, GREEN)
    strip(m, 7.677, 0.252, 5.231, 0.563, 0.589, 0.092, INK)
    infill(m)
    for a, b in [(3, 4), (4, 0)]:
        w = frame(m, q[a], q[b])
        for i in np.linspace(-w / 2 + 1.504, w / 2 - 1.52, round(w / 3.442)):
            win(m, i, 7.645, 1.337, 1.082, 2, 1, ICE, 0.136, NEAR)
        rain(m, w / 2 - 0.213, g, 9.66)
        m.angles.pop()


def nick(m, p, q, g):
    roof(m, p, 3.589, 11.395, BROWN, FELT, "brick")
    for a, b in ((7, 8), (8, 0), (0, 1)):
        w = frame(m, q[a], q[b])
        trim(m, 0, 0.108, 11.314, w + 0.093, 0.119, TILE, 0.223)
        trim(m, 0, 0.102, g - 0.182, w, 0.741, INK, 0.165)
        if a:
            board(m, 0, 6.849, w, 0.873, RED)
            if a == 7:
                for x in (-2.816, -0.019, 2.789):
                    win(m, x, 8.472, 1.058, 1.512, 1, 1, WHITE, 0.153, NEAR)
                    trim(m, x, 0.179, 9.684, 1.078, 0.066, ICE, 0.086)
                for x in (-2.04, 2.047):
                    win(m, x, 4.56, 3.766, 2.206, 2, 1, INK, 0.149, DARK)
                    trim(m, x, 0.198, 4.815, 3.635, 0.415, SOFT, 0.116)
                strip(m, -3.883, -0.689, 7.815, 0.122, 1.357, 0.738, RED)
                trim(m, -3.88, 1.44, 7.859, 0.132, 0.63, RED, 0.147)
                for x in (-2.76, 2.997):
                    rod(m, (x, -1.19, 3.801), (x, -1.19, 5.013), 0.079, INK)
            else:
                win(m, 0, 4.203, 1.881, 2.511, 2, 1, INK, 0.168, DARK)
        else:
            trim(m, -0.452, 0.103, 4.481, 4.413, 2.505, DUST, 0.168)
            for t in range(11):
                trim(m, -0.456, 0.153, 4.664 + t * 0.187, 4.214, 0.068, NEAR, 0.071)
            door(m, 2.636, g, BLACK)
            rain(m, -3.069, g, 11.365)
        m.angles.pop()


def infill(m):
    # Distinct building in the Geograph photograph crossing a gap in OSM.
    # Preserve the original roof test sites on both adjoining plots.
    entry = STUDY["way/184267141"]
    _, mid, ax = locality(entry["design"])
    ring = (np.array(entry["additional_solid_rings"][0]) - mid) @ ax
    body = sh.Polygon(ring)

    def line(x, y):
        main = 12.234 - 0.821 * abs(y - 3.903)
        return main if y <= 3.903 else max(main, 11.776 - 0.797 * abs(x - 5.491))

    for a, b in [(2, 5.491), (5.491, 9)]:
        for i, j in [(-1, 3.903), (3.903, 6.861), (6.861, 12)]:
            roof(m, slice_plan(body, a, i, b, j), 3.872, line, BROWN, CLAY, "brick")
    rod(m, (2.611, 3.903, 12.259), (8.452, 3.903, 12.259), 0.073, CLAY)
    rod(m, (5.491, 4.391, 11.794), (5.491, 11.644, 11.794), 0.082, CLAY)
    w = frame(m, ring[0], ring[1])
    for x in [-1.083, 1.464]:
        win(m, x, 4.935, 0.987, 1.286, 1, 2, (81, 75, 71), 0.106, DARK)
        win(
            m,
            x,
            7.09 if x > 0 else 7.508,
            1.006,
            1.808 if x > 0 else 1.39,
            1,
            2,
            (81, 75, 71),
            0.139,
            DARK,
        )
        trim(m, x, 0.066, 8.936, 1.18, 0.111, SOOT, 0.123, "brick")
    for z in [7.111, 7.769]:
        trim(m, 1.464, 0.267, z, 1.244, 0.047, INK, 0.06)
    for x in np.linspace(0.895, 2.04, 10):
        trim(m, x, 0.274, 7.123, 0.034, 0.639, INK, 0.034)
    rain(m, 2.651, 4.211, 9.461)
    rod(m, (-w / 2, -0.089, 9.089), (w / 2, -0.089, 9.617), 0.08, INK)
    m.angles.pop()
    frame(m, ring[2], ring[3])
    for x in [-1.343, 1.367]:
        win(m, x, 7.415, 1.063, 1.177, 2, 1, LIGHT, 0.144, DARK)
    door(m, -1.424, 4.318, NAVY)
    m.angles.pop()


def clothing(m, p, q, g):
    # Geograph 6733303. Facade lettering only, no reproduction of the mark.
    roof(m, p, g - 1.04, 8.238, (140, 133, 118), FELT, "brick")
    trim(m, 0, 0.066, g - 0.438, 9.963, 4.821, (208, 202, 188), 0.144, "brick")
    trim(m, 0, 0.088, 8.341, 10.061, 0.093, GREY, 0.192)
    trim(m, -2.812, 0.158, 4.149, 2.606, 2.939, SOFT, 0.137)
    trim(m, -2.81, 0.234, 4.151, 0.036, 2.788, IRON, 0.047)
    trim(m, -2.81, 0.247, 5.171, 0.227, 0.062, INK, 0.068)
    trim(m, -2.811, 0.269, 6.226, 2.692, 0.765, WHITE, 0.083)
    sign(m, "WORKWEAR", -2.811, 0.327, 6.738, 2.073, 0.143, INK)
    sign(m, "EMBROIDERY", -2.811, 0.327, 6.455, 1.912, 0.126, INK)
    for x in [0.517, 2.845]:
        win(m, x, 5.281, 1.933, 1.894, 3, 4, (138, 148, 135), 0.198, (66, 83, 81))
    trim(m, 1.731, 0.212, 5.112, 4.831, 0.116, IRON, 0.249)
    trim(m, 0, 0.155, 7.207, 9.654, 0.812, WHITE, 0.113)
    sign(
        m,
        "Corporate Clothing Solutions",
        -0.331,
        0.243,
        7.719,
        6.665,
        0.311,
        (33, 58, 93),
    )
    sign(m, "CORPORATE CLOTHING", -0.329, 0.244, 7.414, 4.162, 0.138, NEAR)
    trim(m, -4.247, 0.138, 6.926, 0.223, 0.144, LIGHT, 0.251)
    trim(m, 3.667, 0.188, 6.976, 0.241, 0.158, INK, 0.178)
    strip(m, -1.126, 12.482, 8.188, 0.776, 0.943, 0.884, IRON)
    strip(m, -1.126, 12.482, 9.061, 0.913, 1.016, 0.121, LIGHT)
    w = frame(m, q[2], q[3])
    trim(m, 0, 0.114, 8.123, w, 0.132, GREY, 0.22)
    for x, h in [(-7.419, 1.4), (-7.877, 2.73), (-3.441, 1.142), (-7.081, 1.186)]:
        trim(m, x, 0.034, 8.181 - h, 0.241, h, (114, 110, 94), 0.043, "brick")
    trim(m, -6.914, 0.076, g - 0.032, 3.07, 2.111, (38, 58, 111), 0.11)
    m.angles.pop()


BUILDERS = {
    "cloth": clothing,
    "nursery": nursery,
    "gable": gable,
    "turn": turn,
    "nick": nick,
}


def blockers():
    out = []
    for it in STUDY.values():
        s = it["design"]
        _, mid, ax = locality(s)
        pts = {
            "turn": [(7.677, 0.256, 0.311)],
            "nursery": [(4.687, 1.01, 0.277)]
            + [(-8.664, y, 0.341) for y in np.arange(3.643, 17.886, 0.374)],
            "gable": [(-4.859, 1.981, 0.352), (-4.861, 1.269, 0.352)],
            "nick": [(-2.76, -1.19, 0.293), (2.997, -1.19, 0.293)],
        }
        out.extend(
            (*(mid + ax @ np.array([x, y])), r) for x, y, r in pts.get(s["style"], ())
        )
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
