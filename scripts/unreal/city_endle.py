"""Industrial frontage at Endle Street, Ryde Terrace and Albert Road North.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See endle.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap, door, lamp, patch, rain, rib, shutter, span
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/endle.json").read_bytes())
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
SAGE = (114, 138, 97)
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


def steel(m, p, q, g):
    # Low office separates the split blue gable from the south car park.
    roof(m, slice_plan(p, y1=3.08), g - 0.834, 8.122, (174, 115, 75), TILE, "brick")
    level = span(
        m, slice_plan(p, y0=3.08), g, -1.098, 10.777, 0.227, BLUE, TILE, role="paint"
    )
    for x in (-5.805, -2.114, 1.374, 5.611, 7.332):
        w = 2.582 if x < 2 else 0.843
        for z in (3.74, 6.31):
            row(m, x, z, w, 1.277, 2 if w > 2 else 1, INK)
    door(m, -8.215, g, BLUE)
    board(m, -8.221, 6.548, 1.772, 0.855, BLUE)
    trim(m, -8.229, 0.226, 6.827, 1.431, 0.182, ICE)
    shutter(m, 3.976, g, 1.574, 2.212, INK, GREY, 0.163)
    trim(m, 0, 0.156, 7.93, 19.399, 0.253, INK, 0.226)
    for x in (-9.121, 8.886):
        rain(m, x, g, 8.013)
    for x in (-5.367, 3.89):
        for y in (6.647, 13.312, 19.957):
            patch(m, level, x, y, 4.1, 3.218, METAL)
    cap(m, level, -1.098, 3.087, -1.098, 23.287, FELT, 0.206)
    frame(m, (-9.622, 3.08), (9.557, 3.08))
    board(m, -0.582, 8.75, 5.424, 0.824, BLUE)
    trim(m, -0.582, 0.207, 8.883, 4.657, 0.387, ICE)
    raking(m, lambda x, y: level(x - 0.03, 3.08), -9.58, 9.48, -1.068, BRICK)
    m.angles.pop()
    # Paired crane rails cantilevered over the narrow west service strip.
    frame(m, q[0], q[1])
    for x in (-10.786, -3.983, 2.889, 8.393):
        strip(m, x, -0.336, g - 0.264, 0.236, 0.467, 6.119, BLUE)
        strip(m, x, -1.074, 8.175, 0.231, 1.974, 0.193, BLUE)
        rod(m, (x, -0.49, 6.865), (x, -1.873, 8.171), 0.067, IRON)
    for y in (-0.44, -1.929):
        strip(m, -1.18, y, 8.272, 19.804, 0.187, 0.165, BLUE)
    strip(m, 5.569, -1.229, 8.413, 0.483, 2.126, 0.238, OCHRE)
    m.angles.pop()


def engineering(m, p, q, g):
    # Long left ridge turns through a right angle at the pale roof.
    end = slice_plan(p, y0=24.811)
    roof(m, end, g - 0.461, 4.691, SOOT, DUST, "brick")
    a = span(m, slice_plan(p, x1=-5.819, y1=15), g, -10.671, 8.734, 0.357, BRICK, METAL)
    b = span(
        m,
        slice_plan(p, x0=-5.819, y0=6.333, y1=15),
        g,
        10.808,
        8.281,
        0.298,
        BRICK,
        METAL,
        1,
    )
    c = span(
        m, slice_plan(p, y0=15, y1=24.811), g, 19.619, 7.953, 0.301, BRICK, METAL, 1
    )
    roof(
        m,
        slice_plan(p, x0=-5.819, y1=6.333, x1=9.26),
        g - 0.863,
        8.867,
        BRICK,
        GREY,
        "brick",
    )
    roof(m, slice_plan(p, x0=9.26, y1=6.333), g - 0.757, 2.55, NEAR, GREY)
    for x in (-12.812, -8.087):
        patch(m, a, x, 8.416, 1.487, 11.692, DUST)
    for fn, ylo, yhi in [(b, 8.513, 12.919), (c, 17.234, 22.13)]:
        for y in (ylo, yhi):
            patch(m, fn, -0.492, y, 13.366, 1.496, DUST)
    trim(m, 1.751, 0.129, 8.737, 15.082, 0.447, (150, 76, 55), 0.233, "brick")
    shutter(m, -9.879, g, 6.641, 3.934, BLUE, ICE, 0.178, 0.483)
    board(m, -9.869, 6.93, 7.343, 1.637, ICE)
    sign(m, "office", -10.48, 0.206, 7.716, 4.75, 0.792, BLUE)
    trim(m, -7.474, 0.218, 7.707, 1.184, 0.102, IRON)
    for z in (3.611, 6.566):
        for x in (-2.723, 1.829, 6.396):
            row(m, x, z, 4.132, 1.397, 4)
    door(m, -5.548, g, ICE)
    for x in (-13.988, 8.947):
        rain(m, x, g, 8.179, IRON)
    frame(m, (9.26, 0), (9.26, 6.328))
    board(m, -0.068, 5.146, 5.683, 1.074, ICE)
    sign(m, "office", -0.691, 0.222, 5.701, 3.913, 0.552, BLUE)
    row(m, 0.121, 6.768, 3.139, 1.356)
    row(m, 0.295, 4.011, 2.776, 0.687)
    m.angles.pop()
    frame(m, q[4], q[5])
    shutter(m, -7.961, g, 2.278, 2.891, GREY, INK, 0.148, 0.828)
    for x in (-4.773, -1.381, 3.485, 6.666):
        row(m, x, 4.22, 1.316, 0.652, 2)
    board(m, 5.027, 5.292, 7.251, 1.184, ICE)
    trim(m, 5.027, 0.22, 5.779, 5.411, 0.217, GREEN)
    m.angles.pop()
    for x in np.arange(-13.401, 13.861, 2.617):
        strip(m, x, -2.754, g + 0.039, 0.072, 5.117, 0.022, ICE)


def automotive(m, p, q, g):
    level = span(m, p, g, 7.963, 8.977, 0.157, (144, 82, 56), LIGHT, axis=1)
    for j, x in enumerate(np.arange(-14.813, 15.632, 2.793)):
        for y in (2.147, 4.867, 10.551, 13.344):
            if (j + int(y)) % 4:
                patch(m, level, x, y, 0.951, 1.866, (146, 141, 124))
    cap(m, level, -16.513, 7.963, 16.531, 7.963, LIGHT, 0.174)
    for x in (-7.027, -2.714, 14.385):
        shutter(m, x, g, 3.596, 3.052, NEAR, GREY, 0.174, 0.812 if x != -2.714 else 0)
        if x == -2.714:
            for y in np.arange(-4.122, -1.084, 0.403):
                trim(m, y, 0.229, g - 0.023, 0.121, 2.927, IRON, 0.163)
    door(m, 1.371, g, ICE)
    row(m, 1.371, 3.132, 0.972, 1.573, 2)
    for x in (-15.48, -13.918, 4.807, 6.438):
        row(m, x, 4.492, 1.116, 0.454, 2)
    row(m, 4.711, 6.234, 1.468, 0.599, 2)
    board(m, 10.755, 6.227, 6.471, 0.972, ICE)
    for x in (8.468, 13.267):
        trim(m, x, 0.211, 6.313, 1.354, 0.775, INK, 0.125)
    board(m, -12.473, 6.021, 4.884, 1.211, GREEN)
    sign(m, "BCL", -13.073, 0.219, 6.611, 2.638, 0.621, (168, 215, 74))
    board(m, -7.194, 6.186, 3.138, 0.882, INK)
    trim(m, -7.153, 0.226, 6.541, 2.336, 0.115, PALE)
    board(m, -0.688, 6.089, 8.018, 0.991, (101, 157, 73))
    trim(m, -2.718, 0.218, 6.291, 2.917, 0.529, RED)
    board(m, -9.537, 4.907, 0.739, 0.96, BLUE)
    trim(m, -9.523, 0.219, 5.264, 0.552, 0.174, ICE)
    for x in (-13.051, -5.131, 2.937):
        strip(m, x, 6.783, 8.799, 1.184, 1.236, 0.426, PALE)
    for x in (-15.847, -4.823, 7.372, 16.172):
        rain(m, x, g, 7.619, IRON)
    for x in (-9.246, -0.313, 12.371):
        lamp(m, x, 6.996)
    frame(m, q[0], q[1])
    board(m, 0, 6.032, 5.648, 0.966, GREEN)
    sign(m, "BCL", -0.84, 0.229, 6.515, 2.702, 0.537, ICE)
    trim(m, 1.661, 0.216, 6.343, 1.496, 0.143, ICE)
    for x in (-7.542, -3.963, 5.964):
        board(m, x, 5.48, 0.832, 1.924, RED)
        for z in (5.96, 6.324, 6.684, 7.041):
            trim(m, x, 0.221, z, 0.382, 0.071, LIGHT)
    m.angles.pop()
    # Soft verge beside the southern drive. Avoid the existing pavement lane.
    for x in (-15.731, -14.982, -14.298):
        shrub(m, x, 1.074, g - 0.122, 0.523, 1.127)


def spans(m, p, q, g):
    # Three parallel mossed bands run across a fourth, shallow southern truss.
    body = slice_plan(p, x0=-13.779, y1=38.358)
    for lo, hi, ridge, z, c in [
        (0, 11.928, 7.582, 9.081, TILE),
        (11.928, 21.838, 16.283, 9.224, DUST),
        (21.838, 38.358, 29.784, 9.925, MOSS),
    ]:
        level = span(
            m,
            slice_plan(body, y0=lo, y1=hi),
            g,
            ridge,
            z,
            0.296,
            (173, 170, 158),
            c,
            1,
            "paint",
        )
        for j, x in enumerate(np.linspace(-11.905, 12.064, 9)):
            for s in (-1, 1):
                if hi > 30 and j % 2 and s == 1:
                    continue
                patch(
                    m,
                    level,
                    x,
                    ridge + s * (hi - lo) * 0.242,
                    0.858,
                    2.47,
                    PALE if j % 3 else (140, 130, 106),
                )
        cap(m, level, -13.629, ridge, 13.462, ridge, FELT)
    shutter(m, -6.734, g, 4.531, 3.483, (62, 103, 129), GREY)
    door(m, -10.381, g, BLUE)
    strip(m, 0, -0.114, 6.675, 27.424, 0.219, 0.228, IRON)
    rib(m, -13.61, 13.681, 6.003, 0.615, LIGHT)
    for x in (-13.516, -3.457, 12.969):
        rain(m, x, g, 6.717, IRON)
    # Visible interior under short canopy, framed by square piers.
    wing = slice_plan(p, x1=-13.779, y1=38.358)
    roof(m, wing, 7.869, 8.324, ICE, (144, 149, 155))
    roof(
        m,
        sh.affinity.scale(wing, xfact=0.991, yfact=0.997),
        g - 0.211,
        g + 0.092,
        DUST,
        IRON,
    )
    for y in np.arange(6.32, 37.581, 5.027):
        x = -28.79 + 0.1475 * (y - 4) + 0.71
        strip(m, x, y, g - 0.137, 0.841, 0.878, 5.414, BRICK)
        strip(m, (x - 13.779) / 2, y, 7.696, -13.137 - x, 0.229, 0.337, INK)
        strip(m, -17.356, y, 8.337, 5.873, 4.813, 0.029, NEAR)
        strip(m, -17.354, y, 8.366, 5.593, 4.655, 0.026, (104, 118, 136))
        rod(m, (x, y, 5.918), (x + 2.656, y, 7.738), 0.088, LIGHT)
        if y < 35:
            strip(m, x + 2.633, y, 8.364, 3.014, 4.622, 0.045, LIGHT)
    roof(m, slice_plan(p, y0=38.358), g - 0.643, 8.605, BRICK, NEAR, "brick")
    frame(m, q[4], q[5])
    row(m, -0.89, 6.417, 2.996, 1.227)
    row(m, 2.682, 6.417, 2.057, 1.227)
    board(m, 0.432, 4.541, 4.243, 1.133, BLUE)
    m.angles.pop()
    frame(m, q[3], q[4])
    row(m, 0.371, 6.441, 2.966, 1.251)
    door(m, -0.867, g, BLUE)
    m.angles.pop()
    w = frame(m, q[2], q[3])
    for z in (3.63, 6.206):
        for x in (-4.536, -1.498, 1.626, 4.515):
            row(m, x, z, 2.524, 1.427)
    trim(m, 0, 0.206, 5.364, w, 0.469, ICE, 0.235)
    trim(m, 0, 0.172, 8.126, w, 0.521, ICE, 0.213)
    m.angles.pop()


def timber(m, p, q, g):
    # Gantry and piles occupy the footprint inside the west loading opening.
    def h(x, y):
        return 8.497 - 0.121 * x

    roof(m, p, 7.263, h, SAGE, (174, 178, 138))
    roof(m, slice_plan(p, x0=-1.21), g - 0.986, 7.354, SAGE, SAGE)
    for y in (0.599, 6.937, 14.913, 21.738, 28.11):
        strip(m, -5.217, y, g - 0.383, 0.295, 0.25, 5.097, GREEN)
        strip(m, -3.446, y, 6.961, 4.264, 0.281, 0.379, GREEN)
    for y in (3.361, 10.518, 18.219, 24.645):
        for i in range(6):
            strip(
                m,
                -3.076,
                y,
                g + 0.081 + i * 0.39,
                2.174,
                4.077,
                0.346,
                (178 + i * 5, 149 + i * 4, 104 + i * 4),
            )
        for v in (-1.121, 1.121):
            strip(m, -4.189, y + v, g + 0.06, 0.091, 0.062, 2.327, (214, 173, 41))
    for x in np.arange(-0.981, 5.579, 0.387):
        trim(m, x, 0.066, g - 0.226, 0.036, 7.953 - g, SAGE, 0.082)
    door(m, 3.176, g, INK)
    cap(m, h, -5.532, -0.038, 5.587, -0.038, ICE, 0.217)
    for x in (-5.574, 5.574):
        cap(m, h, x, 0.016, x, 28.581, ICE, 0.179)


def fanlight(m, p, q, g):
    level = span(m, p, g, 0.718, 10.571, 0.364, BRICK, ICE)
    for j in range(5):
        for x in (-2.957, 3.731):
            patch(m, level, x, 3.061 + j * 4.922, 4.021, 1.106, METAL)
    for x in (-6.272, 0.718, 6.201):
        cap(m, level, x, 0.07, x, 25.47, ICE, 0.174)
    # Glazing follows the gable rake. Lower wall projects slightly on the street.
    for i in range(10):
        a = -6.17 + 1.235 * i
        b = a + 1.235
        m.poly(
            [
                (a, -0.131, 6.559),
                (b, -0.131, 6.559),
                (b, -0.131, level(b, 0) - 0.085),
                (a, -0.131, level(a, 0) - 0.085),
            ],
            DARK,
            "glass",
        )
    for x in np.linspace(-6.17, 6.18, 11):
        trim(m, x, 0.195, 6.382, 0.086, level(x, 0) - 6.503, ICE, 0.214)
    trim(m, 0.102, 0.197, 7.636, 12.435, 0.083, ICE, 0.222)
    raking(m, level, -6.321, 6.313, 0.718, ICE)
    trim(m, 0, 0.223, 6.335, 12.849, 0.177, ICE, 0.28)
    trim(m, 0, 0.538, g - 0.391, 12.777, 6.72 - g, BRICK, 0.643, "brick")
    trim(m, 0, 0.592, 6.29, 12.782, 0.086, GREY, 0.654)
    for x in (-5.301, -3.927, -2.523):
        win(m, x, 4.614, 0.676, 0.71, 1, 1, ICE, 0.642, DARK)
    trim(m, 1.442, 0.697, 3.23, 5.946, 2.387, (145, 63, 42), 0.183, "brick")
    trim(m, 1.42, 0.756, 5.543, 6.142, 0.181, BRICK, 0.315)
    w = frame(m, q[1], q[2])
    shutter(m, -8.978, g, 4.192, 3.947, IRON, INK, 0.173, 0.882)
    door(m, -5.682, g, ICE)
    for x in (-12.448, -4.233, 3.987, 11.867):
        rain(m, x, g, 7.927)
    trim(m, 0, 0.151, 8.373, w, 0.203, ICE, 0.217)
    m.angles.pop()


def mot(m, p, q, g):
    level = span(m, p, g, 0.834, 9.612, 0.414, (158, 132, 111), MOSS)
    for j in range(6):
        for x in (-2.991, 3.788):
            patch(
                m,
                level,
                x,
                2.543 + j * 4.347,
                3.383,
                0.876,
                (139, 133, 105) if j != 4 else LIGHT,
            )
    for x in (-6.758, 0.834, 6.731):
        cap(m, level, x, 0.07, x, 27.49, FELT, 0.153)
    m.poly(
        [
            (-6.837, -0.053, 6.413),
            (6.785, -0.053, 6.413),
            (6.785, -0.053, 7.095),
            (0.834, -0.053, 9.59),
        ],
        ICE,
        "paint",
    )
    shutter(m, -2.092, g, 3.114, 3.567, (42, 87, 149), BLUE)
    shutter(m, 2.111, g, 3.218, 3.529, GREEN, DARK, 0.172, 0.731)
    door(m, -5.218, g, (112, 134, 112))
    board(m, 0.027, 6.313, 7.416, 0.639, RED)
    board(m, 0.021, 6.45, 3.856, 0.944, RED, 0.246)
    sign(m, "MOT", 0.035, 0.301, 6.997, 3.107, 0.505, ICE)
    for x in (-2.776, 2.811):
        trim(m, x, 0.226, 6.609, 1.403, 0.073, LIGHT)
    raking(m, level, -6.774, 6.735, 0.834, DARK)
    lamp(m, 5.231, 5.269)


def wedge(m, p, q, g):
    front = slice_plan(p, y1=4.392)
    roof(m, front, g - 1.139, 6.566, BRICK, NEAR, "brick")
    first = slice_plan(p, y0=4.392, y1=15.518)
    level = span(m, first, g, 9.787, 9.074, 0.323, SOOT, TILE, 1)
    for x in np.linspace(-12.674, 12.812, 9):
        for y in (8.062, 11.392):
            patch(m, level, x, y, 1.116, 2.215, LIGHT)
    cap(m, level, -15.012, 9.787, 14.403, 9.787, DUST)
    second = slice_plan(p, x1=2.323, y0=15.518, y1=23.791)
    e = span(m, second, g, 19.329, 8.619, 0.387, BRICK, MOSS, 1)
    for x in (-12.663, -9.056, -5.157, -1.311):
        for y in (17.588, 21.591):
            patch(m, e, x, y, 1.051, 1.622, METAL)
    roof(
        m,
        slice_plan(p, y0=15.518).difference(second),
        g - 0.792,
        6.543,
        SOOT,
        FELT,
        "brick",
    )
    trim(m, 0, 0.202, 6.441, 29.183, 0.212, NEAR, 0.233)
    for x in (-10.72, -7.6, 8.56):
        row(m, x, 5.304, 2.322, 0.486, 4, GREY)
    for x in (-2.881, 3.241):
        board(m, x, 4.551, 5.616, 1.218, INK)
        trim(m, x, 0.253, 4.973, 4.458, 0.326, METAL)
    shutter(m, -13.256, g, 2.117, 2.435, RED, GREY)
    door(m, 12.923, g, NEAR)
    for x in (-14.516, 6.326, 14.354):
        rain(m, x, g, 6.597, IRON)
    frame(m, q[4], q[0])
    row(m, 10.581, 5.172, 4.751, 0.492, 5)
    door(m, 6.215, g, INK)
    m.angles.pop()


def depot(m, p, q, g):
    # West loading bay includes an open return and raised lean-to.
    p1 = slice_plan(p, x1=-6.413)

    def outer(x, y):
        return 9.461 - 0.094 * (x + 6.413)

    roof(m, p1, 8.727, outer, SAGE, MOSS)
    roof(m, slice_plan(p1, y1=1.114), g - 0.716, 8.744, SAGE, SAGE)
    roof(m, slice_plan(p1, y0=34.99), g - 0.716, 8.742, SAGE, SAGE)
    for y in np.linspace(1.247, 34.602, 7):
        strip(m, -11.903, y, g - 0.259, 0.316, 0.321, 6.42, DARK)
        strip(m, -8.989, y, 8.451, 6.342, 0.268, 0.541, ICE)
    for y in (4.232, 11.731, 17.913, 23.266, 30.727):
        for j in range(5):
            strip(
                m,
                -8.746,
                y,
                g + 0.259 + j * 0.604,
                3.181,
                3.627,
                0.567,
                (164 + j * 8, 168 + j * 6, 157 + j * 7),
            )
            strip(m, -10.364, y, g + 0.38 + j * 0.604, 0.139, 3.491, 0.155, GREEN)
    level = span(
        m,
        slice_plan(p, x0=-6.413),
        g,
        2.858,
        11.16,
        0.192,
        SAGE,
        (99, 96, 79),
        role="paint",
    )
    for x in (-6.413, 2.858, 12.267):
        cap(m, level, x, -0.099, x, 35.452, ICE, 0.197)
    raking(m, level, -6.413, 12.307, 2.858, ICE)
    cap(m, outer, -12.391, -0.092, -6.413, -0.092, ICE, 0.212)
    strip(m, -12.342, 17.778, 8.882, 0.181, 35.763, 1.054, ICE)
    for x in np.arange(-12.044, 12.166, 0.373):
        z = (level if x > -6.41 else outer)(x, 0)
        trim(m, x, 0.063, g - 0.184, 0.04, z - g + 0.048, (150, 162, 124), 0.117)
    door(m, -10.396, g, GREEN)
    lamp(m, 9.796, 8.177)
    w = frame(m, q[0], q[1])
    trim(m, 0, 0.198, 9.113, w, 0.165, ICE, 0.258)
    for x in np.arange(-17.636, 17.662, 0.386):
        trim(m, x, 0.073, g - 0.193, 0.034, 9.272 - g, (143, 156, 122), 0.104)
    for x in (-17.419, -5.921, 5.797, 17.183):
        rain(m, x, g, 9.166, IRON)
    m.angles.pop()


def curve(m, p, q, g):
    # Flat brick canted office to the east. An older steep range at the bend.
    front = slice_plan(p, y1=7.752)
    roof(m, front, g - 0.957, 8.197, (153, 80, 56), NEAR, "brick")
    for i in (0, 1, 2):
        a, b = q[i], q[i + 1]
        if i == 2:
            b = a + (b - a) * 0.87
        w = frame(m, a, b)
        for x in [-4.623, -1.157, 2.647] if i == 0 else [0]:
            row(m, x, 3.759, 2.173, 0.77, 3)
            row(m, x, 6.212, 2.372, 1.243, 2)
        trim(m, 0, 0.143, 8.099, w, 0.211, IRON, 0.174)
        if i == 0:
            door(m, 5.161, g, NEAR)
            board(m, -0.257, 4.847, 2.411, 0.396, ICE)
        else:
            board(m, -w * 0.389, 4.893, 0.687, 1.947, INK)
        m.angles.pop()
    rear = slice_plan(p, y0=7.752)
    # Ridge runs along the dog-leg. Clip each rake at the surveyed extents.
    roof(m, slice_plan(rear, x1=1.112), g - 0.972, 5.615, BRICK, GREY, "brick")
    level = span(
        m, slice_plan(rear, x0=1.112), g, 5.503, 10.394, 0.642, BRICK, (94, 72, 61)
    )
    cap(m, level, 5.503, 7.754, 5.503, 19.081, FELT, 0.182)
    strip(m, 5.793, 9.115, 9.776, 0.759, 0.779, 1.685, SOOT)
    strip(m, 5.793, 9.115, 11.412, 0.921, 0.941, 0.165, METAL)
    for i in (3, 4, 5):
        a, b = q[i], q[i + 1]
        w = frame(m, a, b)
        z = min(level(*a), level(*b))
        trim(m, 0, 0.114, 5.112, w, z - 5.201, ICE, 0.166)
        trim(m, 0, 0.207, 5.089, w, 0.204, INK, 0.232)
        trim(m, 0, 0.211, z - 0.272, w, 0.183, INK, 0.237)
        for x in np.linspace(-w * 0.478, w * 0.478, 5):
            trim(m, x, 0.189, 5.206, 0.115, z - 5.288, INK, 0.208)
        if i == 4:
            door(m, 0, g, BRICK)
            trim(m, 0, 0.211, g + 0.236, w - 0.373, 1.783, LIGHT, 0.246)
        else:
            for x in (-w * 0.226, w * 0.226):
                win(m, x, 3.703, w * 0.364, 0.914, 3, 1, ICE, 0.192, DARK)
                win(m, x, 5.671, w * 0.354, 1.074, 3, 1, ICE, 0.243, DARK)
        m.angles.pop()


def counter(m, p, q, g):
    roof(m, p, g - 0.715, 5.548, (164, 149, 121), NEAR, "brick")
    main = slice_plan(p, x0=-6.42, x1=10.349, y1=10.507)
    level = span(m, main, 6.481, 5.817, 8.651, 0.615, ICE, (78, 80, 63), 1)
    cap(m, level, -6.419, 5.817, 10.317, 5.817, INK, 0.195)
    peak = span(
        m,
        slice_plan(p, x0=2.654, x1=10.513, y1=6.913),
        6.46,
        6.721,
        8.693,
        0.786,
        ICE,
        TILE,
        role="paint",
    )
    raking(m, peak, 2.654, 10.415, 6.721, INK)
    row(m, -8.669, 3.55, 3.264, 1.31, 3)
    door(m, -4.373, g, ICE)
    for x in (-1.226, 2.037, 6.829):
        w = 4.976 if x > 4 else 2.637
        row(m, x, 3.477, w, 1.414, 4, GREEN)
        board(m, x, 5.029, w + 0.352, 0.453, GREEN)
    trim(m, 6.592, 0.199, 4.993, 5.373, 0.142, OCHRE, 0.211)
    sign(m, "TRADE", 6.726, 0.238, 5.346, 2.246, 0.186, ICE)
    trim(m, 0, 0.173, 5.39, 23.861, 0.193, GREEN, 0.206)
    for x in (-11.622, 10.969):
        rain(m, x, g, 5.631, GREEN)


def service(m, p, q, g):
    roof(m, p, g - 0.739, 6.521, (132, 76, 59), GREY, "brick")
    strip(m, 0, 3.214, 6.498, 8.088, 3.59, 0.148, INK)
    for x in (-3.086, -1.043, 1.021, 3.061):
        row(m, x, 5.338, 0.651, 0.623, 1, METAL)
        strip(m, x, 3.242, 6.613, 1.911, 2.484, 0.311, DUST)
        strip(m, x, 3.239, 6.861, 2.012, 2.668, 0.122, INK)
        strip(m, x, 3.238, 6.965, 1.821, 2.527, 0.079, DUST)
    trim(m, 0, 0.192, 6.314, 9.478, 0.224, GREY, 0.224)
    frame(m, q[1], q[2])
    door(m, -2.119, g, NEAR)
    row(m, 1.051, 3.914, 2.591, 1.493, 3, METAL)
    row(m, -1.211, 5.579, 0.593, 0.477, 1)
    m.angles.pop()
    for x in (-3.615, -2.98):
        shrub(m, x, 0.422, g - 0.17, 0.52, 0.773)


def plant(m, p, q, g):
    roof(m, p, g - 1.153, 7.482, (112, 64, 53), NEAR, "brick")
    for i in range(4):
        w = frame(m, q[i], q[i + 1])
        trim(m, 0, 0.091, 7.323, w, 0.287, IRON, 0.259)
        if i == 0:
            for j in range(6):
                row(m, -5.774 + 2.052 * j, 5.113, 1.673, 0.564, 2)
        m.angles.pop()
    for y, offsets in [
        (3.425, (-4.514, 0.004, 4.482)),
        (10.512, (-5.315, -1.761, 1.776, 5.314)),
    ]:
        for x in offsets:
            strip(m, x, y, 7.465, 2.866, 4.587, 0.186, INK)
            strip(m, x, y, 7.614, 2.627, 4.294, 0.141, ICE)
    trim(m, -4.769, 0.338, g - 0.465, 2.717, 3.584, ICE, 0.411)
    door(m, -0.519, g, GREEN)
    for x in (2.054, 3.673, 5.219):
        row(m, x, 4.467, 0.883, 1.747, 1, METAL)
    for x in (-5.875, -3.97, 4.234, 5.184):
        shrub(m, x, 0.754, g - 0.237, 0.842, 1.332)


def twins(m, p, q, g):
    for side, peak in ((-1, -9.698), (1, 9.071)):
        piece = slice_plan(p, x1=-0.206) if side < 0 else slice_plan(p, x0=-0.206)
        level = span(m, piece, g, peak, 10.484, 0.394, ICE, LIGHT, role="paint")
        raking(
            m, level, min(-0.206, side * 18.493), max(-0.206, side * 18.493), peak, ICE
        )
        cap(m, level, peak, 0.075, peak, 19.241 if side < 0 else 16.808, PALE, 0.192)
        for d in (-1, 1):
            for j in range(5 if side > 0 and d > 0 else 6):
                y = 1.782 + 3.142 * j
                x = peak + d * 4.575
                patch(m, level, x, y, 6.416, 0.792, (129, 121, 104))
        shutter(m, peak, g, 5.217, 4.043, (139, 151, 154), GREY)
        lamp(m, peak + 3.143, 6.967)
        for x in np.linspace(peak - 8.448, peak + 8.486, 38):
            if abs(x - peak) > 2.8:
                trim(m, x, 0.091, 4.327, 0.032, level(x, 0) - 4.513, PALE, 0.107)
    for i in range(8):
        w = frame(m, q[i], q[i + 1])
        if i:
            trim(m, 0, 0.124, g - 0.392, w, 2.817, BRICK, 0.165, "brick")
            trim(m, 0, 0.168, g + 2.316, w, 0.167, GREY, 0.206)
            if i == 7:
                door(m, -7.175, g, BLUE)
        else:
            for left, right in [(-18.527, -12.478), (-6.888, 6.273), (11.895, 18.581)]:
                trim(
                    m,
                    (left + right) / 2,
                    0.098,
                    g - 0.42,
                    right - left,
                    1.82,
                    BRICK,
                    0.138,
                    "brick",
                )
        m.angles.pop()
    for x in (-18.439, -0.211, 18.411):
        rain(m, x, g, 6.661, IRON)


BUILDERS = {
    "steel": steel,
    "engineering": engineering,
    "automotive": automotive,
    "spans": spans,
    "timber": timber,
    "fanlight": fanlight,
    "mot": mot,
    "wedge": wedge,
    "depot": depot,
    "curve": curve,
    "counter": counter,
    "service": service,
    "panel": plant,
    "twins": twins,
}


def blockers():
    out = []
    for key, entry in STUDY.items():
        s = entry["design"]
        _, mid, ax = locality(s)

        def post(x, y, r=0.157, mid=mid, ax=ax):
            out.append((*(mid + ax @ np.array([x, y])), r))

        match s["style"]:
            case "steel":
                a, b = (outlines()[key][[0, 1]] - mid) @ ax
                v = (b - a) / np.linalg.norm(b - a)
                for x in (-10.786, -3.983, 2.889, 8.393):
                    post(
                        *(0.5 * (a + b) + x * v + 0.336 * np.array([v[1], -v[0]])), 0.26
                    )
            case "automotive":
                for x in (-15.731, -14.982, -14.298):
                    post(x, -1.074, 0.437)
            case "service":
                for x in (-3.615, -2.98):
                    post(x, -0.422, 0.286)
            case "panel":
                for x in (-5.875, -3.97, 4.234, 5.184):
                    post(x, -0.754, 0.582)
            case "fanlight":
                for x in np.arange(-6.325, 6.428, 0.33):
                    post(x, -0.36, 0.258)
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
