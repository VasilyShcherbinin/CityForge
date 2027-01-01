"""Central Trading Estate and Chapel Road workshops.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See central.json for reference views and limitations.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/central.json").read_bytes())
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


def span(m, p, g, at, z, slope, wall=BRICK, clad=LIGHT, axis=0, role="brick"):
    # Keep two separate half planes clipped to the surveyed polygon.
    def level(x, y):
        return z - slope * abs((x, y)[axis] - at)

    for i, j in [(-120, at), (at, 120)]:
        clip = sh.box(i, -120, j, 120) if axis == 0 else sh.box(-120, i, 120, j)
        roof(m, p.intersection(clip), g - 1.042, level, wall, clad, role)
    return level


def patch(m, level, x, y, w, d, c=PALE):
    m.poly(
        [
            (u, v, level(u, v) + 0.036)
            for u, v in [
                (x - w / 2, y - d / 2),
                (x + w / 2, y - d / 2),
                (x + w / 2, y + d / 2),
                (x - w / 2, y + d / 2),
            ]
        ],
        c,
        "paint",
    )


def cap(m, level, x, y, a, b, c=PALE, w=0.124):
    # Slender folded edge, raised from the sloping deck.
    rod(m, (x, y, level(x, y) + 0.035), (a, b, level(a, b) + 0.035), w * 0.5, c, 6)


def board(m, x, z, w, h, c, d=0.16):
    trim(m, x, d, z, w, h, c, 0.16)
    trim(m, x, d + 0.041, z + h - 0.012, w + 0.059, 0.041, IRON, 0.202)
    trim(m, x, d + 0.006, z - 0.038, w, 0.041, INK, 0.22)


def shutter(m, x, g, w, h, c=BLUE, edge=INK, d=0.174, up=0.0):
    # Solid metal shutters and partly raised shutters with darkened reveals.
    trim(m, x, d - 0.101, g - 0.362, w + 0.192, h + 0.51, BLACK, 0.13)
    for u in (x - 0.5 * w - 0.071, x + 0.5 * w + 0.071):
        trim(m, u, d, g - 0.269, 0.142, h + 0.452, edge, 0.202)
    trim(m, x, d + 0.083, g + h - 0.021, w + 0.393, 0.205, edge, 0.296)
    z = g + up * h
    trim(
        m,
        x,
        d - 0.063,
        z - (0.258 if up == 0 else 0.017),
        w,
        h * (1 - up) + (0.258 if up == 0 else 0.015),
        c,
        0.083,
    )
    line = tuple(round(0.72 * t) for t in c)
    for v in np.arange(z + 0.103, g + h - 0.07, 0.181):
        trim(m, x, d - 0.039, v, w, 0.027, line, 0.048)
    trim(m, x, d - 0.018, z, w, 0.057, INK, 0.084)


def rain(m, x, g, z, c=GREY):
    rod(m, (x, -0.129, g - 0.246), (x, -0.129, z), 0.056, c, 6)
    for v in np.arange(g + 0.441, z - 0.331, 1.711):
        strip(m, x, -0.096, v, 0.166, 0.223, 0.074, INK)


def bay(m, x, z, w=1.29, h=1.2, n=2, d=0.143, c=LIGHT):
    win(m, x, z, w, h, n, 1, c, d, DARK)


def panel(m, x, z, w, h, c=IRON, d=0.133):
    trim(m, x, d - 0.031, z - 0.041, w + 0.153, h + 0.117, INK, 0.119)
    trim(m, x, d, z, w, h, c, 0.093)
    trim(m, x, d + 0.054, z - 0.079, w + 0.176, 0.083, GREY, 0.165)


def rib(m, a, b, z, h, c=PALE):
    for x in np.arange(a, b, 0.429):
        trim(m, x, 0.06, z, 0.031, h, c, 0.086)


def door(m, x, g, c=BLUE):
    trim(m, x, 0.076, g - 0.277, 1.042, 2.532, INK, 0.113)
    trim(m, x, 0.109, g - 0.243, 0.928, 2.426, c, 0.113)
    trim(m, x + 0.317, 0.156, g + 1.012, 0.137, 0.054, LIGHT, 0.089)


def lamp(m, x, z):
    trim(m, x, 0.337, z, 0.39, 0.222, INK, 0.373)
    trim(m, x, 0.352, z + 0.018, 0.332, 0.139, LIGHT, 0.097)


def central(m, p, q, g):
    # North loading elevation. Four gables. Western end is clipped on the
    # highway bend. Office bays inferred from sister units facing this row.
    for j, (a, b, c) in enumerate(
        [
            (-48, -22.96, (188, 183, 172)),
            (-22.96, 0.33, (128, 119, 108)),
            (0.33, 23.86, LIGHT),
            (23.86, 48, LIGHT),
        ]
    ):
        x = (a + b) / 2
        z = 9.841 + [0, 0.018, 0.049, 0.027][j]
        level = span(m, p.intersection(sh.box(a, -1, b, 52)), g, x, z, 0.098, BUFF, c)
        back = 47.9 if j == 0 else 42.34
        depth = 36.81 if j == 3 else back
        cap(m, level, x, 0.017, x, depth, LIGHT, 0.181)
        for u, v in [(a + 0.523, x), (x, b - 0.538)]:
            cap(m, level, u, -0.052, v, -0.052, BLUE, 0.243)
        for i in range(6):
            t = x + (i - 2.5) * 1.991
            trim(m, t, 0.078, g - 0.217, 1.021, 6.321, BLUE, 0.139)
            if i in (0, 5):
                door(m, t, g, LIGHT)
            else:
                bay(m, t, g + 0.881, 0.921, 1.238, 1)
            bay(m, t, g + 3.156, 0.928, 1.256, 1)
        board(m, x, 7.696, 8.042, 0.896, LIGHT, 0.207)
        for u in (x - 8.536, x + 8.536):
            shutter(m, u, g, 3.71, 4.85, BLUE, IRON)
            lamp(m, u, 8.019)
        for v in (-1, 1):
            trim(
                m, x + v * 11.033, 0.046, g - 0.131, 0.196, 5.992, BUFF, 0.181, "brick"
            )
        # Contrasting short insets and longer replacement rooflights.
        for u in (-1, 1):
            for y in np.arange(3.99, back - 1, 4.049 if j in (0, 1, 3) else 6.364):
                if j == 3 and u == 1 and y > 29:
                    continue
                if j == 3 and y > 35:
                    continue
                for t in [3.051, 6.171, 9.015] if j in (0, 3) else [5.821]:
                    patch(
                        m,
                        level,
                        x + u * t,
                        y,
                        1.894 if j in (0, 3) else 7.751,
                        0.864 if j != 1 else 0.688,
                        (135, 143, 144) if j != 1 else (116, 108, 97),
                    )
    for x in (-47.219, -22.96, 0.33, 23.86, 47.171):
        rain(m, x, g, 8.69, PALE)
    w = frame(m, q[2], q[3])
    trim(m, 0, 0.123, 8.493, w, 0.205, BLUE, 0.164)
    for x in (-24.523, -11.68, 11.351, 26.729):
        rain(m, x, g, 8.66, LIGHT)
    for x, c in [(-23.677, BLUE), (-28.12, IRON), (10.384, PALE), (26.131, BLUE)]:
        door(m, x, g, c)
        trim(m, x, 0.125, g + 2.347, 0.723, 0.215, OCHRE, 0.145)
    m.angles.pop()
    w = frame(m, q[4], q[5])
    shutter(m, -7.385, g, 4.37, 4.873, DARK, IRON, 0.195, 0.774)
    trim(m, 0, 0.163, 8.482, w, 0.196, BLUE, 0.257)
    rain(m, 11.303, g, 8.56, LIGHT)
    m.angles.pop()
    for i in (0, 1, 5):
        w = frame(m, q[i], q[i + 1])
        if i == 1:
            # Follow the cut on the southwest end over the rising half roof.
            rod(m, (-w / 2, -0.093, 8.688), (w / 2, -0.093, 9.821), 0.134, BLUE, 6)
            strip(m, 0, -1.034, g - 0.136, w - 0.14, 1.947, 0.187, PINE)
            trim(m, 0, 2.068, g - 0.443, w, 0.547, PALE, 0.173)
        else:
            trim(m, 0, 0.17, 8.48, w, 0.221, BLUE, 0.231)
        if i == 0:
            door(m, 12.689, g, IRON)
            trim(m, 12.689, 0.142, g + 2.306, 0.797, 0.269, OCHRE, 0.141)
            strip(m, 0, -1.315, g - 0.124, w, 2.541, 0.193, PINE)
            trim(m, 0, 2.665, g - 0.367, w, 0.482, PALE, 0.167)
            for y in (-10.48, -7.137, -4.476):
                shrub(m, y, 1.227, g + 0.055, 0.854, 1.191)
            for y in np.arange(-3.5, 14.1, 2.451):
                trim(m, y, 2.436, g - 0.193, 0.116, 0.872, IRON, 0.127)
            trim(m, 5.079, 2.434, g + 0.423, 17.716, 0.266, IRON, 0.157)
        m.angles.pop()


def grilles(m, a, b, z):
    # Black mesh gate with heavy outer frame and smaller wire infill.
    w = frame(m, a, b)
    for x in [-w / 2, w / 2]:
        trim(m, x, 0.052, z - 0.358, 0.094, 2.664, INK, 0.106)
    for h in (0.105, 0.924, 2.221):
        trim(m, 0, 0.026, z + h, w, 0.053, INK, 0.052)
    for x in np.linspace(-w * 0.49, w * 0.49, max(3, int(w / 0.223))):
        trim(m, x, 0.009, z + 0.161, 0.014, 2.068, INK, 0.019)
    for t in np.arange(0.343, 2.182, 0.246):
        trim(m, 0, 0.009, z + t, w, 0.018, INK, 0.021)
    rod(m, (-w * 0.5, -0.013, z + 0.19), (w * 0.5, -0.013, z + 2.206), 0.019, INK, 4)
    m.angles.pop()


def cribb(m, p, q, g):
    # Front office with a lower pale metal roof at the street and pitched
    # extension behind. Keep the small lower infill in the inner eastern yard.
    front = sh.box(-12, -1, 9, 8.99)
    infill = sh.box(-0.157, 9.011, 7, 18.351)
    roof(
        m,
        p.intersection(sh.box(-12, -1, 9, 2.49)),
        g - 1.211,
        7.923,
        BRICK,
        IRON,
        "brick",
    )
    level = span(
        m,
        p.intersection(sh.box(-12, 2.49, 9, 8.99)),
        g,
        5.356,
        9.399,
        0.463,
        BRICK,
        TILE,
        1,
    )
    cap(m, level, -5.723, 5.356, 5.451, 5.356, TILE, 0.156)
    roof(
        m,
        p.difference(front).intersection(infill),
        g - 0.981,
        5.344,
        BRICK,
        GREY,
        "brick",
    )
    tail = p.difference(front).difference(infill)
    span(m, tail, g, -3.317, 9.41, 0.456, BRICK, TILE)
    trim(m, 0, 0.076, 7.764, 11.353, 0.217, LIGHT, 0.178)
    trim(m, 0, 0.054, g - 0.312, 11.319, 0.903, (172, 118, 90), 0.1, "brick")
    trim(m, 1.345, 0.078, g - 0.311, 8.522, 1.319, (213, 211, 204), 0.111, "brick")
    for x in (-3.215, -1.51, 0.195, 1.90, 3.605):
        panel(m, x, g + 1.239, 1.037, 1.124, (127, 142, 149))
        panel(m, x + 1.033, g + 3.621, 0.949, 1.337, (109, 121, 126))
        trim(m, x + 1.033, 0.223, g + 3.514, 1.161, 0.083, LIGHT, 0.167)
    # Notice boards and lamp standards are close to the pavement edge.
    rain(m, 5.612, g, 7.816, INK)
    w = frame(m, q[15], q[16])
    for x in (-2.617, 0.103):
        panel(m, x, g + 0.962, 0.939, 1.173, GREY)
        panel(m, x, g + 3.271, 0.962, 1.248, GREY)
    board(m, 2.672, 4.994, 1.955, 2.616, LIGHT)
    for text, z, h in [
        ("JOHN", 7.089, 0.31),
        ("CRIBB", 6.627, 0.33),
        ("& SONS", 6.178, 0.269),
        ("ELECTRICAL", 5.686, 0.202),
        ("WHOLESALERS", 5.371, 0.181),
    ]:
        sign(m, text, 2.672, 0.183, z, 1.75, h, INK)
    rain(m, 3.741, g, 7.818, LIGHT)
    m.angles.pop()
    for a, b in [(q[12], q[13]), (q[10], q[11]), (q[9], q[10])]:
        w = frame(m, a, b)
        trim(m, 0, 0.139, 7.865, w, 0.152, PALE, 0.172)
        if w > 4:
            bay(m, 0, 5.711, w * 0.667, 1.412, 3, 0.167, GREY)
            panel(m, -0.631, 3.523, 1.112, 1.261, GREY)
            trim(m, -0.381, 0.467, 5.204, w * 0.711, 0.174, BRICK, 0.587, "brick")
        else:
            panel(m, 0, 5.752, 1.266, 1.19, GREY)
        m.angles.pop()
    for a, b in pairwise([-27.418, -23.075, -18.544, -14.975, -10.334, -5.821]):
        grilles(m, (a, -0.224), (b, -0.224), g)
    for x in (-22.311, -14.566, -7.689):
        rod(m, (x, -0.74, g - 0.357), (x, -0.74, g + 0.887), 0.088, INK, 8)
        rod(m, (x, -0.74, g + 0.574), (x, -0.74, g + 0.741), 0.093, RED, 8)
    board(m, -12.686, g + 0.711, 2.939, 0.48, LIGHT, 0.294)
    sign(m, "CHAPEL ROAD", -12.686, 0.318, g + 0.935, 2.744, 0.212, INK)
    strip(m, -10.84, -0.446, g - 0.377, 0.064, 0.064, 3.016, IRON)
    board(m, -10.84, g + 2.197, 0.678, 0.427, OCHRE, 0.547)
    trim(m, -2.623, 0.56, g - 0.22, 0.533, 1.204, (39, 62, 47), 0.533)
    for x in [-24.421, -23.072, -21.983]:
        shrub(m, x, -3.377, g - 0.077, 0.686, 1.402)


def workshop(m, p, q, g):
    # John Cribb & Sons rear shed. The stepped annex in the plan is just
    # one storey, at the base of the higher front elevation.
    portal = sh.box(-15, -0.021, 15, 17)
    level = span(m, p.intersection(portal), g, 5.73, 12.162, 0.501, BRICK, LIGHT, 1)
    cap(m, level, -10.693, 5.73, 10.684, 5.73, LIGHT, 0.211)
    patch(m, level, -0.21, 8.316, 15.42, 2.171, (116, 108, 99))
    for x in np.arange(-10.44, 10.41, 0.427):
        for a, b in [(0.085, 5.714), (5.779, 11.305)]:
            cap(m, level, x, a, x, b, (184, 187, 184), 0.043)
    roof(
        m,
        p.difference(portal),
        g - 0.817,
        lambda x, y: 5.68 + y * 0.103,
        SOOT,
        PALE,
        "brick",
    )
    frame(m, q[6], q[7])
    shutter(m, -0.389, g, 3.607, 2.521, (106, 83, 75), GREY)
    m.angles.pop()
    trim(m, 0, 0.159, 9.125, 21.708, 0.174, PALE, 0.207)
    trim(m, 0, 0.081, 5.507, 21.572, 1.959, (171, 141, 97), 0.093)
    trim(m, -8.529, 0.094, g - 0.214, 4.525, 3.587, LIGHT, 0.107, "brick")
    shutter(m, -9.014, g, 2.507, 2.908, IRON, GREY, 0.218)
    board(m, -5.519, 7.365, 9.367, 1.593, LIGHT, 0.18)
    sign(m, "JOHN CRIBB & SONS", -5.519, 0.214, 8.424, 8.996, 0.511, (50, 82, 78))
    sign(m, "ELECTRICAL WHOLESALERS", -5.519, 0.214, 7.823, 8.247, 0.292, INK)
    rain(m, -10.667, g, 9.27, PALE)
    frame(m, q[3], q[4])
    trim(m, 0.47, 0.054, 5.646, 10.007, 2.803, LIGHT, 0.112, "brick")
    trim(m, -1.484, 0.079, 8.803, 6.382, 1.489, (201, 192, 175), 0.093, "brick")
    trim(m, 0, 0.117, 5.285, 10.961, 0.354, (162, 143, 116), 0.146)
    shutter(m, -3.426, g, 1.425, 2.512, GREY)
    panel(m, -0.497, 3.779, 1.273, 1.372, IRON, 0.188)
    panel(m, -0.172, 6.912, 2.106, 1.484, BLUE, 0.191)
    bay(m, -0.764, 9.929, 1.073, 0.828, 2, 0.197, PALE)
    trim(m, -1.252, 2.561, 8.723, 0.137, 0.162, SOOT, 2.684)
    rod(m, (-1.252, -0.131, 10.043), (-1.252, -2.437, 8.805), 0.033, INK)
    rod(m, (-1.252, -2.42, 8.646), (-1.252, -2.42, 8.118), 0.017, INK)
    rain(m, 5.293, g, 9.254, PALE)
    m.angles.pop()


def garage(m, p, q, g):
    level = span(m, p, g, 6.237, 7.309, 0.064, BRICK, LIGHT, 1)
    cap(m, level, -10.527, 6.237, 10.554, 6.237, PALE, 0.124)
    for x in np.arange(-10.352, 10.42, 0.581):
        cap(m, level, x, 0.11, x, 6.18, PALE, 0.053)
        cap(m, level, x, 6.34, x, 12.19, PALE, 0.053)
    trim(m, 0, 0.183, 6.738, 21.362, 0.177, GREY, 0.211)
    door(m, -8.419, g, BLACK)
    board(m, -8.261, 4.973, 3.848, 1.137, BLACK)
    trim(m, -8.261, 0.181, 5.073, 3.663, 0.147, RED, 0.073)
    shutter(m, -3.714, g, 3.146, 3.028, IRON, LIGHT, 0.183, 0.786)
    board(m, -3.714, 5.82, 3.671, 0.662, DARK)
    for x in (0.086, 2.493, 4.493):
        bay(m, x, 3.334, 1.359, 1.113, 2, 0.142, INK)
    door(m, 8.673, g, BLACK)
    for x in (-10.453, 3.476, 10.441):
        rain(m, x, g, 6.861, IRON)
    strip(m, -10.09, -0.476, g - 0.373, 0.084, 0.085, 5.753, INK)
    lamp(m, -10.096, 7.297)


def office(m, p, q, g, tall):
    # Similar lean industrial roofs but separate transverse office profiles.
    front = sh.box(-10, -1, 10, 8.95 if tall else 6.648)
    if tall:
        span(m, p.intersection(front), g, 4.692, 11.355, 0.47, BRICK, TILE, 1)
        trim(m, 0, 0.089, 9.077, 9.683, 0.187, PALE, 0.129)
        trim(m, 0, 0.12, 5.664, 9.681, 0.414, LIGHT, 0.15)
        for x in [-3.173, -0.064, 3.167]:
            bay(m, x, 6.246, 1.597, 1.861, 2, 0.134)
        for x in [-3.31, -0.303]:
            panel(m, x, 3.171, 1.811, 1.612, GREY)
        door(m, 3.157, g, INK)
        rain(m, 4.55, g, 9.172, INK)
    else:
        roof(m, p.intersection(front), g - 0.93, 9.302, BRICK, FELT, "brick")
        trim(m, 0, 0.161, 9.127, 13.318, 0.239, PALE, 0.243)
        for x in (-5.447, -2.684, -0.062, 2.574, 5.329):
            bay(m, x, 6.352, 1.69, 1.209, 2, 0.144)
        shutter(m, -3.799, g, 3.784, 2.736, IRON, GREY)
        board(m, -0.249, 5.421, 11.807, 0.636, LIGHT)
        for x in [1.938, 4.732]:
            bay(m, x, 3.097, 2.076, 2.034, 2, 0.144)
        door(m, -0.533, g, BLUE)
        rain(m, 6.417, g, 9.146, INK)
    top = span(
        m,
        p.difference(front),
        g,
        0,
        7.897,
        0.062,
        BRICK,
        (95, 91, 86) if tall else TILE,
    )
    if not tall:
        for i in (-3.162, 3.212):
            for y in (9.772, 15.882, 22.208, 28.131, 32.461):
                patch(m, top, i, y, 1.271, 1.804, (119, 112, 94))
        frame(m, q[4], q[5])
        shutter(m, -4.224, g, 3.249, 4.171, BLUE, INK)
        door(m, -1.122, g, INK)
        for x in [1.253, 4.529]:
            bay(m, x, 5.493, 1.556, 0.978, 3)
        panel(m, 1.361, 3.33, 2.016, 1.202, DARK)
        board(m, 2.966, 4.724, 5.596, 0.658, LIGHT)
        trim(m, 2.955, 0.191, 5.023, 5.459, 0.164, BLUE, 0.053)
        strip(m, 6.935, -4.138, g - 0.642, 0.182, 8.511, 2.723, BRICK)
        lamp(m, -6.477, 6.773)
    else:
        frame(m, q[0], q[1])
        shutter(m, -0.032, g, 3.989, 3.928, (69, 98, 120), INK, 0.204, 0.78)
        door(m, -3.493, g, INK)
        lamp(m, 3.98, 6.56)
        lamp(m, -4.362, 6.434)
        rain(m, -4.706, g, 7.379, PALE)
    m.angles.pop()


def narrow(m, p, q, g):
    office(m, p, q, g, True)


def wide(m, p, q, g):
    office(m, p, q, g, False)


def granville(m, p, q, g):
    main = sh.box(-9, -1, 2.232, 12.65)
    west = sh.box(2.232, -1, 9, 12.65)
    span(m, p.intersection(main), g, -2.943, 8.311, 0.199, PALE, FELT, 0, "paint")
    roof(
        m,
        p.intersection(west),
        g - 0.924,
        lambda x, y: 7.409 - 0.077 * (x - 2.232),
        LIGHT,
        GREY,
    )
    roof(m, p.difference(main).difference(west), g - 0.911, 5.581, BRICK, FELT, "brick")
    trim(m, -2.657, 0.083, g - 0.234, 9.782, 2.512, RED, 0.096)
    trim(m, 4.874, 0.093, g - 0.323, 5.166, 2.62, RED, 0.116)
    shutter(m, -2.806, g, 3.788, 3.49, RED, RED, 0.224, 0.732)
    board(m, -2.813, 6.307, 5.394, 0.722, RED)
    trim(m, -2.813, 0.181, 6.534, 4.619, 0.188, LIGHT, 0.041)
    door(m, 1.064, g, RED)
    shutter(m, 4.798, g, 2.814, 3.478, IRON, RED, 0.239, 0.574)
    trim(m, 4.798, 0.152, 6.526, 4.797, 0.102, LIGHT, 0.196)
    rain(m, -7.42, g, 7.285, INK)
    rain(m, 2.163, g, 7.252, IRON)


def link(m, p, q, g):
    roof(
        m,
        p.intersection(sh.box(-7, -1, 7, 3.837)),
        g - 0.946,
        lambda x, y: 6.556 - y * 0.104,
        SOOT,
        GREY,
        "brick",
    )
    span(
        m,
        p.intersection(sh.box(-7, 3.837, 7, 11)),
        g,
        4.843,
        8.322,
        0.557,
        SOOT,
        GREY,
        1,
    )
    shutter(m, -0.654, g, 2.853, 3.253, IRON)
    trim(m, 0, 0.164, 6.482, 6.152, 0.145, INK, 0.173)
    rain(m, 2.593, g, 6.438)


def cottage(m, p, q, g):
    span(m, p, g, 7.615, 10.91, 0.409, LIGHT, GREY, 1, "paint")
    trim(m, 0, 0.086, 7.674, 4.783, 0.211, PALE, 0.129)
    bay(m, -0.977, 5.747, 1.105, 1.257)
    bay(m, 1.018, 5.747, 1.105, 1.257)
    board(m, 0, 4.993, 4.479, 0.528, (188, 127, 57))
    shutter(m, -0.675, g, 2.445, 2.186, IRON, GREY)
    door(m, 1.543, g, INK)
    frame(m, q[3], q[0])
    for x in (-2.82, 1.178, 3.316):
        bay(m, x, 6.049, 0.799, 1.257, 1)
    rain(m, -4.958, g, 7.747, INK)
    m.angles.pop()
    frame(m, q[0], q[1])
    for x in (-1.069, 1.087):
        bay(m, x, 5.933, 1.096, 1.341)
    trim(m, 0, 0.191, 9.33, 4.615, 0.155, IRON, 0.231)
    m.angles.pop()


def corner(m, p, q, g):
    level = span(m, p, g, 0, 7.358, 0.191, BRICK, (83, 66, 59))
    for x in (-2.417, 2.417):
        for y in np.arange(2.251, 15.472, 3.617):
            patch(m, level, x, y, 1.986, 1.071, (154, 135, 103))
    cap(m, level, 0, 0.184, 0, 15.462, IRON)
    shutter(m, -1.88, g, 3.188, 2.8, RED, INK)
    board(m, 0.02, 5.596, 9.401, 0.761, (192, 91, 41))
    bay(m, 1.34, 3.443, 2.016, 1.378, 2)
    door(m, 3.411, g, GREY)
    frame(m, q[3], q[0])
    trim(m, 0, 0.065, 5.627, 15.699, 0.706, (173, 80, 46), 0.1)
    for x in (-7.532, 7.488):
        rain(m, x, g, 6.44, IRON)
    for x in (-5.531, -3.036, -0.616):
        bay(m, x, 3.599, 1.65, 1.089, 2)
    m.angles.pop()


def strip_store(m, p, q, g):
    level = span(m, p, g, 0, 8.732, 0.227, BUFF, LIGHT)
    for i in (-1, 1):
        for y in (9.06, 20.38, 31.803):
            for d in (-0.864, 0.864):
                patch(m, level, i * 5.217, y + d, 5.113, 0.867, (108, 123, 143))
    for x in np.arange(-10, 10.213, 0.728):
        cap(m, level, x, 0.111, x, 44.56, PALE, 0.046)
    cap(m, level, 0, 0.042, 0, 44.61, LIGHT, 0.233)
    for a, b in [(q[0], q[1]), (q[2], q[3])]:
        w = frame(m, a, b)
        trim(m, 0, 0.165, 5.563, w, 0.853, LIGHT, 0.194)
        trim(m, 0, 0.214, 6.313, w, 0.174, BLUE, 0.231)
        trim(m, 0, 0.191, 5.456, w, 0.131, BLUE, 0.213)
        left = a[0] < 0
        for j, x in enumerate(np.linspace(-22.072, 22.067, 6)):
            trim(m, x, 0.145, g - 0.258, 0.286, 4.052, BLUE, 0.172)
            rain(m, x + 0.188, g, 6.323, GREY)
            if j == 5:
                continue
            if j == (4 if left else 0):
                shutter(m, x + 3.93, g, 4.723, 2.811, LIGHT, PALE, 0.208)
                board(m, x + 4.227, 5.572, 7.339, 0.702, LIGHT, 0.232)
                trim(m, x + 4.217, 0.253, 5.819, 5.619, 0.137, BLUE, 0.116)
            else:
                for u in (x + 2.153, x + 5.968):
                    bay(m, u, 3.576, 1.644, 0.949, 2, 0.107, GREY)
        m.angles.pop()
    for a, b in [(q[1], q[2]), (q[3], q[0])]:
        w = frame(m, a, b)
        trim(m, 0, 0.124, 5.5, w, 0.932, LIGHT, 0.173)
        for side in (-1, 1):
            rod(m, (0, -0.069, 8.831), (0.5 * w * side, -0.069, 6.482), 0.098, BLUE, 6)
        shutter(m, 1.366, g, 3.919, 2.819, PALE, BLUE, 0.19)
        door(m, -2.414, g, BLUE)
        m.angles.pop()
    for x in (-9.241, -8.531, -7.818):
        shrub(m, x, 0.637, g - 0.081, 0.529, 0.927)


def crane(m, p, q, g):
    level = span(m, p, g, 6.51, 8.721, 0.108, (156, 131, 105), FELT, 1)
    cap(m, level, -9.351, 6.51, 9.356, 6.51, IRON)
    for x in (-2.357, 2.301, 6.986):
        shutter(m, x, g, 4.145, 4.822, (35, 61, 91), PALE)
    trim(m, 0, 0.17, 7.884, 18.983, 0.171, GREY, 0.211)
    trim(m, -6.837, 0.183, 6.44, 1.923, 0.38, PALE, 0.197)
    for x in (-9.297, 9.283):
        rain(m, x, g, 8.012, IRON)


def white(m, p, q, g):
    body = sh.box(-8.031, -1, 10, 26)
    level = span(
        m,
        p.intersection(body),
        g,
        0.72,
        12.938,
        0.469,
        LIGHT,
        (137, 133, 126),
        role="paint",
    )
    roof(
        m,
        p.difference(body),
        g - 0.967,
        lambda x, y: 7.293 + 0.057 * (x + 12),
        PALE,
        GREY,
    )
    patch(m, level, -5.82, 3.246, 0.862, 4.687, PALE)
    cap(m, level, 0.72, 0.077, 0.72, 23.733, LIGHT, 0.188)
    for a, b in [(q[4], q[5]), (q[3], q[4]), (q[5], q[0])]:
        w = frame(m, a, b)
        trim(m, 0, 0.077, g - 0.417, w, 2.514, BRICK, 0.113, "brick")
        rib(m, -w * 0.486, w * 0.493, g + 2.07, 4.436)
        if a[0] < 0 and w > 16:
            shutter(m, -0.865, g, 5.872, 5.912, PALE, LIGHT, 0.189, 0.921)
            trim(m, 0, 0.193, 8.865, w, 0.199, IRON, 0.241)
        elif w < 16.1:
            door(m, 0.15, g, RED)
            bay(m, -2.92, g + 0.87, 1.688, 0.922, 2, 0.139, IRON)
            bay(m, -5.786, 7.411, 1.01, 1.154, 1, 0.143, IRON)
        rain(m, -w * 0.484, g, 8.926, IRON)
        m.angles.pop()
    frame(m, q[2], q[3])
    shutter(m, 0, g, 3.72, 3.449, GREY, INK)
    m.angles.pop()


def lean(m, p, q, g):
    roof(m, p, g - 1.23, lambda x, y: 6.79 - x * 0.133, PALE, (166, 162, 149))
    rib(m, -4.772, 4.78, g - 0.272, 3.957, LIGHT)
    door(m, 2.536, g, DARK)
    bay(m, -2.684, 3.739, 1.464, 1.018, 2, 0.159)
    rain(m, 4.701, g, 6.227, IRON)
    rod(m, (-4.93, -0.084, 7.445), (4.919, -0.084, 6.176), 0.089, LIGHT)
    frame(m, q[4], q[0])
    trim(m, 0, 0.163, 6.029, 21.152, 0.147, IRON, 0.192)
    rib(m, -10.377, 10.417, g - 0.124, 3.746)
    m.angles.pop()


def middle(m, p, q, g):
    level = span(m, p, g, 0.633, 9.662, 0.277, (235, 231, 222), LIGHT, role="paint")
    for y in (3.002, 7.441, 11.996, 16.542):
        for x in (-2.54, 2.754):
            patch(m, level, x, y, 3.286, 0.761, (146, 144, 129))
    for x in (-5.241, 5.264):
        cap(m, level, x, -0.091, 0.633, -0.091, IRON, 0.172)
        rain(m, x, g, 8.024, IRON)
    rib(m, -5.124, 5.214, g - 0.327, 5.618)
    shutter(m, 0.741, g, 3.966, 4.76, BLUE, IRON, 0.191, 0.136)
    door(m, -3.165, g, BLUE)
    trim(m, -3.101, 0.171, 5.113, 0.911, 0.211, RED, 0.18)


def brown(m, p, q, g):
    level = span(m, p, g, 4.038, 9.378, 0.376, (126, 118, 105), (86, 77, 67), 1)
    cap(m, level, -7.441, 4.038, 7.546, 4.038, IRON)
    trim(m, 0, 0.085, g - 0.289, 15.113, 1.316, SOOT, 0.136, "brick")
    trim(m, 0, 0.118, 7.73, 15.101, 0.155, INK, 0.191)
    for x in (-7.4, -3.691, 0.018, 3.692, 7.42):
        trim(m, x, 0.099, g - 0.319, 0.146, 5.533, (94, 84, 73), 0.171)
    for x in (-5.716, -1.979, 1.711):
        bay(m, x, 5.918, 1.904, 0.481, 2, 0.154, GREY)
    door(m, 5.661, g, GREY)
    frame(m, q[1], q[2])
    trim(m, 0, 0.036, g - 0.331, 9.389, 5.232, BRICK, 0.09, "brick")
    trim(m, 0, 0.098, 7.515, 9.351, 0.187, IRON, 0.109)
    m.angles.pop()


def wharf(m, p, q, g):
    level = span(
        m, p, g, 6.618, 10.528, 0.199, (143, 151, 156), (164, 172, 173), 1, "paint"
    )
    cap(m, level, -15.593, 6.618, 15.488, 6.618, IRON)
    for x in np.linspace(-13.993, 13.991, 11):
        patch(m, level, x, 3.444, 1.263, 2.281, (117, 114, 104))
        patch(m, level, x, 9.341, 1.136, 2.116, (121, 127, 125))
    trim(m, 0, 0.069, g - 0.341, 31.377, 2.56, (129, 108, 86), 0.095, "brick")
    trim(m, 0, 0.186, 9.078, 31.332, 0.208, IRON, 0.213)
    rib(m, -15.536, 15.636, 4.814, 4.281)
    for x in (-15.392, -8.714, -0.538, 7.985, 15.411):
        rain(m, x, g, 9.199, IRON)
    trim(m, -4.191, 0.114, g - 0.247, 6.789, 5.168, LIGHT, 0.143)
    shutter(m, -4.124, g, 4.993, 3.838, IRON, LIGHT, 0.262, 0.918)
    for x in (-11.718, -5.312):
        bay(m, x, 7.354, 2.232, 1.075, 3, 0.155, INK)
    trim(m, -13.122, 0.12, g - 0.207, 4.892, 2.511, LIGHT, 0.14)
    door(m, -11.714, g, SOOT)
    bay(m, -13.984, g + 0.773, 1.243, 0.916, 1, 0.211)
    for a, b in [(q[1], q[2]), (q[3], q[0])]:
        w = frame(m, a, b)
        rib(m, -w * 0.486, w * 0.477, g - 0.176, 6.777)
        shutter(m, 0.157, g, 4.616, 5.427, GREY, IRON, 0.153)
        m.angles.pop()


def rear(m, p, q, g):
    roof(m, p, g - 1.187, lambda x, y: 7.559 + 0.174 * y, GREY, TILE)
    w = frame(m, q[1], q[2])
    trim(m, 0, 0.137, 8.254, w, 0.169, GREY, 0.181)
    for x in [-5.624, 5.683]:
        rain(m, x, g, 8.362, INK)
    m.angles.pop()


BUILDERS = {
    "central": central,
    "cottage": cottage,
    "corner": corner,
    "cribb": cribb,
    "strip": strip_store,
    "wide": wide,
    "narrow": narrow,
    "granville": granville,
    "link": link,
    "workshop": workshop,
    "garage": garage,
    "crane": crane,
    "white": white,
    "lean": lean,
    "middle": middle,
    "brown": brown,
    "wharf": wharf,
    "rear": rear,
}


def blockers():
    out = []
    for key, entry in STUDY.items():
        d = entry["design"]
        _, mid, ax = locality(d)

        def post(x, y, r=0.137, mid=mid, ax=ax):
            out.append((*(mid + ax @ np.array([x, y])), r))

        match d["style"]:
            case "cribb":
                for x in np.arange(-27.418, -5.726, 0.294):
                    post(x, -0.224, 0.205)
                for x in (-22.311, -14.566, -7.689):
                    post(x, -0.74)
                for x in [-24.421, -23.072, -21.983]:
                    post(x, 3.377, 0.592)
                post(-2.623, -0.39, 0.308)
                post(-10.84, -0.446)
            case "wide":
                a, b = (outlines()[key][[4, 5]] - mid) @ ax
                v = (b - a) / np.linalg.norm(b - a)
                for t in np.arange(-8.381, -0.07, 0.254):
                    post(
                        *(0.5 * (a + b) + 6.935 * v + t * np.array([-v[1], v[0]])),
                        0.193,
                    )
            case "strip":
                for x in (-9.241, -8.531, -7.818):
                    post(x, -0.637, 0.471)
            case "garage":
                post(-10.09, -0.476)
            case "central":
                for y in np.arange(11.805, 29.516, 0.298):
                    post(49.86, y, 0.21)
                for y in (4.796, 8.138, 10.802):
                    post(48.67, y, 0.697)
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
