"""Shopfronts by Holy Rood. Keep the surveyed roof and service yard meshes."""

import itertools

import numpy as np
from port_canal import trim
from precinct_north import frame, logo, panel, rod

SITES = {
    "way/183497615": (131, (-928.9, 398.34), (-929.47, 386.34), 6.54, 15.55),
    "way/183497608": (137, (-928.49, 402.19), (-928.9, 398.34), 6.56, 15.21),
    "way/183497594": (144, (-927.99, 413.3), (-928.49, 402.19), 6.58, 14.63),
    "way/184117630": (146, (-1023.28, 404.39), (-1021.25, 413.39), 9.12, 18.94),
    "way/183497612": (150, (-927.63, 425.37), (-927.99, 413.3), 6.59, 14.34),
    "way/183497586": (155, (-927.42, 433.81), (-927.63, 425.37), 6.63, 13.06),
}
KEYS = set(SITES)
REPLACE = set()
WHITE = (224, 222, 211)
CREAM = (199, 182, 145)
INK = (36, 35, 37)
BLUE = (27, 112, 178)
RED = (158, 34, 44)
METAL = (137, 141, 136)
GOLD = (213, 181, 113)
BRICK = (138, 75, 54)
OX = (87, 32, 41)
ORANGE = (170, 80, 52)
IRON = (49, 58, 74)
GREY = (106, 101, 95)


def glazing(m, x, z, w, h, cols, rim=WHITE, d=0.191, rail=0.77, shade=0):
    # A recessed pane inside projecting jambs, with occasional vertical blind slats.
    trim(m, x, d, z, w, h, INK)
    pitch = w / cols
    for j in range(cols):
        u = x - w / 2 + (j + 0.5) * pitch
        c = [(61, 76, 86), (75, 83, 88), (86, 91, 95), (50, 62, 72)][j % 4]
        if shade and j % 3 != 1:
            c = (135, 135, 127)
        panel(m, u, d + 0.005, z + 0.035, pitch - 0.033, h - 0.07, c, "glass")
        if shade and j % 3 != 1:
            for i in range(1, 6):
                panel(
                    m,
                    u + (i - 3) * pitch / 6,
                    d + 0.008,
                    z + 0.106,
                    0.024,
                    h - 0.16,
                    (142, 143, 137),
                )
    for u in np.linspace(x - w / 2, x + w / 2, cols + 1):
        trim(m, u, d + 0.064, z, 0.052, h, rim, 0.072)
    for a in [0, h, h * rail] if rail else [0, h]:
        trim(m, x, d + 0.065, z + a - 0.028, w + 0.048, 0.057, rim, 0.071)
    trim(m, x, d + 0.108, z - 0.097, w + 0.113, 0.068, rim, 0.195)


def doors(m, x, z, w, h, num, c=INK):
    glazing(m, x, z, w, h, num, c, 0.204, 0.735)
    for u in [x - 0.097, x + 0.097]:
        rod(m, (u, -0.317, z + 0.79), (u, -0.317, z + 1.36), 0.014, GOLD, 6)
        for a in [0.79, 1.36]:
            rod(m, (u, -0.317, z + a), (u, -0.235, z + a), 0.014, GOLD, 5)


def pot(m, x, z):
    # Topiary in flared clay pots by the beer hall door.
    y = -0.54
    lathe(
        m,
        x,
        y,
        [
            (0.13, z - 0.24),
            (0.19, z + 0.373),
            (0.219, z + 0.384),
            (0.219, z + 0.432),
            (0.18, z + 0.434),
        ],
        (161, 80, 53),
        10,
    )
    rod(m, (x, y, z + 0.395), (x, y, z + 1.51), 0.029, (70, 64, 47), 6)
    for j in range(10):
        theta = j * 1.04
        a = x + 0.066 * np.cos(theta)
        b = y + 0.066 * np.sin(theta)
        t = z + 0.57 + j * 0.106
        r = 0.097 + 0.057 * (1 - j / 10)
        lathe(
            m,
            a,
            b,
            [(0.011, t - r), (r, t - 0.039), (r * 0.93, t + 0.068), (0.01, t + r)],
            (60 + j % 3 * 8, 75 + j % 4 * 5, 37),
            7,
        )


def beer(m, w):
    glazing(m, 0, 5.33, w - 0.55, 1.78, 14, WHITE, 0.188, 0.81, 1)
    for z in [4.92, 7.23, 7.94]:
        trim(m, 0, 0.365, z, w, 0.104, WHITE, 0.26)
    for x in [-5.43, -3.47, 0.53, 1.98, 5.43]:
        trim(m, x, 0.361, -0.34, 0.18, 4.27, WHITE, 0.282)
    doors(m, -4.49, 0.034, 1.48, 3.07, 2)
    doors(m, 1.27, 0.036, 1.08, 3.07, 1)
    glazing(m, 3.723, 0.12, 3.08, 2.99, 4, INK)
    # Open leaves and the dark inset in the centre. Keep them behind the pots.
    trim(m, -1.493, 0.198, -0.07, 3.68, 3.21, (20, 21, 21))
    for x in [-3.21, -3.069, -2.921, -2.79]:
        trim(m, x, 0.43, 0.013, 0.072, 3.09, INK, 0.248)
    trim(m, -1.24, 0.21, 0.82, 1.73, 0.103, (101, 70, 41))
    for x in [-1.97, -0.51]:
        trim(m, x, 0.223, 0.005, 0.084, 0.812, (72, 58, 47))
    for x in [0.565, 2.048]:
        pot(m, x, 0)
    for x in [-3.91, 0.493, 2.069, 5.27]:
        rod(m, (x, -0.28, 3.26), (x, -0.444, 3.12), 0.06, METAL, 8)
    for x, t in [(-2.884, "Bavarian Beer Keller"), (3.04, "Und Restaurant")]:
        trim(m, x, 0.388, 3.623, 4.777, 0.589, BLUE, 0.249)
        logo(m, t, x, 0.396, 3.91, 3.91, 0.374, WHITE, None)
        for i in range(6):
            u = x + np.sign(x) * (2.001 + 0.087 * (i % 3) + 0.056 * (i // 3))
            v = 3.793 + 0.073 * (i % 3) + 0.139 * (i // 3)
            m.poly(
                [
                    (u - 0.05, -0.411, v),
                    (u, -0.411, v - 0.065),
                    (u + 0.05, -0.411, v),
                    (u, -0.411, v + 0.065),
                ],
                WHITE,
                "plain",
            )
    for d, r, c in [(0.413, 0.815, GOLD), (0.441, 0.782, WHITE), (0.453, 0.462, BLUE)]:
        rod(m, (0.103, -0.24, 3.93), (0.103, -d, 3.93), r, c, 32)
    logo(m, "Stein Garten", 0.103, 0.472, 4.489, 1.186, 0.237, BLUE, None)
    logo(m, "Southampton", 0.103, 0.472, 3.368, 1.206, 0.172, BLUE, None)
    for x in [-0.205, 0.094, 0.394]:
        trim(m, x, 0.467, 3.85, 0.163, 0.238, WHITE, 0.035)
        trim(m, x, 0.473, 4.063, 0.188, 0.042, GOLD, 0.04)
    # Freestanding A-board.
    for x in [3.09, 3.63]:
        for y in [-0.569, -1.073]:
            rod(m, (x, y, -0.144), (x, -0.815, 1.055), 0.025, INK)
    trim(m, 3.36, 0.889, 0.263, 0.53, 0.776, INK)
    for i in range(5):
        panel(m, 3.36, 0.894, 0.897 - i * 0.102, 0.379 if i else 0.29, 0.024, CREAM)


def liberty(m, w):
    trim(m, 0, 0.191, -0.41, w, 9.39, (129, 83, 60), 0.26, "brick")
    for z in [3.87, 6.4]:
        glazing(m, -4.822, z, 0.776, 0.793, 1, IRON, 0.239, 0.75)
    glazing(m, 1.122, 3.93, 8.376, 4.17, 7, IRON, 0.277, 0, 1)
    for i in range(7):
        x = -2.466 + i * 1.196
        panel(m, x, 0.295, 5.516, 1.124, 0.889, METAL)
    for z in [5.49, 6.403, 7.613]:
        trim(m, 1.122, 0.359, z, 8.43, 0.062, IRON, 0.111)
    for x in [-3.194, 5.429]:
        trim(m, x, 0.371, 3.78, 0.172, 4.56, CREAM, 0.252)
    trim(m, 1.122, 0.39, 8.17, 8.76, 0.158, WHITE, 0.246)
    doors(m, -4.78, 0.026, 1.405, 2.376, 2, METAL)
    glazing(m, 1.122, 0.194, 8.377, 2.707, 7, IRON, 0.24, 0)
    trim(m, 1.122, 0.378, 2.91, 8.644, 0.885, RED, 0.283)
    logo(m, "Liberty", 1.16, 0.408, 3.367, 5.36, 0.848, WHITE, None)
    for x in [-2.59, 4.82]:
        rod(m, (x, -0.37, 3.343), (x, -0.423, 3.343), 0.348, IRON, 14)
        rod(m, (x, -0.418, 3.343), (x, -0.442, 3.343), 0.215, WHITE, 8)
    for x in [-2.8, -0.84, 1.12, 3.08, 5.04]:
        rod(m, (x, -0.263, 3.88), (x, -0.682, 3.826), 0.034, INK)
        rod(m, (x, -0.68, 3.855), (x, -0.658, 3.756), 0.104, WHITE, 8)


def narrow(m):
    for x in [-1.204, 0, 1.204]:
        for z in [3.65, 6.219]:
            glazing(m, x, z, 0.897, 1.887, 2, WHITE, 0.192, 0.763)
        trim(m, x, 0.262, 8.221, 0.971, 0.285, WHITE, 0.144)
    for x in [-1.824, -0.615, 0.615, 1.824]:
        trim(m, x, 0.371, 3.37, 0.112, 5.21, WHITE, 0.269)
    trim(m, 0, 0.348, 8.611, 3.864, 0.118, WHITE, 0.226)
    trim(m, 0, 0.19, -0.179, 3.446, 2.91, INK, 0.132)
    trim(m, -0.983, 0.334, -0.195, 1.352, 2.89, WHITE, 0.21)
    doors(m, 0.579, 0.012, 1.496, 2.677, 2)
    trim(m, 0, 0.436, 2.711, 3.592, 0.687, INK, 0.311)
    for z in [2.756, 3.315]:
        trim(m, 0, 0.447, z, 3.495, 0.029, GOLD, 0.055)


def lathe(m, x, y, profile, c, n):
    for (r, z), (s, h) in itertools.pairwise(profile):
        for i in range(n):
            m.poly(
                [
                    (
                        x + u * np.cos(j * np.pi * 2 / n),
                        y + u * np.sin(j * np.pi * 2 / n),
                        v,
                    )
                    for u, v, j in [(r, z, i), (r, z, i + 1), (s, h, i + 1), (s, h, i)]
                ],
                c,
                "paint",
            )


def francis(m, w):
    trim(m, 0, 0.184, -0.51, w, 3.21, (120, 104, 87), 0.216, "brick")
    for x in [-3.346, -2.167, -0.59, 0.59, 2.167, 3.346]:
        for z in [3.39, 5.76]:
            glazing(m, x, z, 0.848, 1.37, 1, WHITE, 0.193, 0.73)
    for x in [-2.909, 2.909]:
        glazing(m, x, 1.376, 1.83, 0.966, 2, WHITE, 0.225, 0)
    doors(m, 0, 0.031, 2.232, 2.431, 4, INK)
    trim(m, 0, 0.344, 2.597, 2.574, 0.115, INK, 0.186)
    logo(m, "St Francis House", 0, 0.201, 2.952, 3.012, 0.341, INK, None)
    for z in [2.59, 7.996, 9.632]:
        trim(m, 0, 0.232, z, w, 0.094, GREY, 0.191)
    rod(m, (1.406, -0.296, -0.266), (1.406, -0.296, 9.669), 0.052, (114, 80, 59), 9)
    for z in [1, 3, 5, 7, 9]:
        trim(m, 1.406, 0.365, z, 0.147, 0.057, INK, 0.256)
    for x in [-1.497, 1.779]:
        trim(m, x, 0.279, 1.017, 0.122, 0.33, WHITE, 0.129)


def rancho(m, w):
    for x in [-5.88, 5.88]:
        trim(m, x, 0.285, -0.22, 0.314, 7.91, INK, 0.171)
    glazing(m, 0, 4.966, 11.284, 1.808, 13, IRON, 0.187, 0.207)
    trim(m, 0, 0.318, 6.878, w, 0.864, (61, 51, 53), 0.202)
    trim(m, 0, 0.284, 4.81, 11.408, 0.108, CREAM, 0.217)
    glazing(m, 0, 0.139, 11.426, 2.81, 9, OX)
    doors(m, 0, 0.018, 2.266, 2.694, 2, OX)
    trim(m, 0, 0.39, 3.082, w, 1.219, OX, 0.272)
    logo(m, "R A N C H O", 0, 0.414, 3.957, 7.23, 0.687, GOLD, None)
    logo(m, "Steak House & Lounge", 0, 0.412, 3.429, 9.014, 0.397, GOLD, None)
    for x in [-3, 3]:
        m.poly(
            [
                (x - 2.955, -1.306, 2.719),
                (x + 2.955, -1.306, 2.719),
                (x + 2.955, -0.26, 3.09),
                (x - 2.955, -0.26, 3.09),
            ],
            OX,
            "paint",
        )
        trim(m, x, 1.329, 2.58, 5.924, 0.19, RED, 0.065)
        logo(m, "RANCHO", x, 1.345, 2.68, 2.11, 0.175, GOLD, None)
        for dx in [-2.837, 2.837]:
            rod(m, (x + dx, -0.206, 2.284), (x + dx, -1.29, 2.72), 0.029, IRON)
    for x in [-5.19, -3.67]:
        rod(m, (x, -0.791, -0.173), (x, -0.791, 1.09), 0.036, INK)
    trim(m, -4.43, 0.801, 0.133, 1.487, 0.862, RED, 0.031)
    logo(m, "RANCHO", -4.43, 0.84, 0.662, 1.348, 0.193, WHITE, None)


def zen(m, w):
    # Black upper lights and orange frontage on the former Nags Head.
    trim(m, 0, 0.216, -0.464, w, 3.644, ORANGE, 0.192)
    for x in [-3.126, -1.125, 0.875]:
        glazing(m, x, 4.194, 1.238, 1.463, 2, INK, 0.205, 0.759)
    for x in [-2.125, -0.125]:
        rod(m, (x, -0.23, 4.964), (x, -0.528, 4.897), 0.032, INK)
        rod(m, (x, -0.52, 4.917), (x, -0.52, 4.799), 0.134, INK, 8)
        rod(m, (x, -0.52, 4.784), (x, -0.52, 4.67), 0.068, WHITE, 7)
    trim(m, -1.11, 0.249, 3.626, 0.803, 0.177, INK)
    logo(m, "HIGH STREET", -1.11, 0.265, 3.715, 0.807, 0.123, WHITE, None)
    trim(m, 0, 0.328, 3.073, w, 0.127, INK, 0.18)
    for x in [-1.953, 2.19]:
        trim(m, x, 0.472, 2.923, 4.017, 0.177, ORANGE, 0.333)
        logo(m, "ZEN", x, 0.484, 3.014, 0.88, 0.176, INK, None)
    for x in np.linspace(-3.65, 1.296, 6):
        glazing(m, x, 0.06, 0.843, 2.796, 1, INK, 0.246, 0.728)
        trim(m, x, 0.324, 0.08, 0.791, 1.973, INK, 0.077)
        for j in range(6):
            panel(m, x, 0.33, 0.963 + j * 0.042, 0.321, 0.016, METAL)
        panel(m, x, 0.33, 1.256, 0.159, 0.142, ORANGE)
    trim(m, 3.007, 0.263, 1.534, 1.866, 1.129, INK, 0.098)
    for x in [2.688, 3.365]:
        rod(m, (x, -0.277, 2.13), (x, -0.318, 2.13), 0.31, RED, 12)
        logo(m, "ZEN", x, 0.336, 2.13, 0.607, 0.139, WHITE, None)
    trim(m, 0, 0.524, 6.388, w, 0.141, INK, 0.461)


def curved(m):
    points = [
        (-923.12, 437.69),
        (-924.75, 436.65),
        (-925.69, 435.98),
        (-926.28, 435.37),
        (-927.42, 433.81),
    ]
    for j, (a, b) in enumerate(itertools.pairwise(points)):
        w = frame(m, a, b)
        trim(
            m, 0, 0.175, 6.246, w + 0.071, 6.86, ORANGE if j in (0, 3) else WHITE, 0.238
        )
        trim(m, 0, 0.544, 13.018, w + 0.271, 0.141, INK, 0.532)
        if j == 1:
            trim(m, 0, 0.246, 9.326, w, 3.691, INK, 0.17)
            for n, c in enumerate("ZEN"):
                logo(m, c, 0, 0.29, 12.314 - 0.955 * n, w, 0.871, WHITE, None)
            doors(m, 0, 6.621, 1.07, 2.666, 2)
        else:
            trim(m, 0, 0.251, 6.489, w - 0.102, 2.855, INK, 0.132)
        trim(m, 0, 0.675, 9.272, w + 0.261, 0.112, INK, 0.647)
        m.angles.pop()
    w = frame(m, (-897.49, 435.32), points[0])
    trim(m, 0, 0.18, 6.221, w, 6.817, CREAM, 0.21)
    for x in np.linspace(-11.224, 11.224, 10):
        glazing(m, x, 10.686, 1.305, 1.463, 2, INK, 0.211, 0.759)
        glazing(m, x, 6.971, 2.11, 2.104, 2, INK)
    trim(m, 0, 0.461, 12.991, w, 0.141, INK, 0.428)
    m.angles.pop()


def build(m, key):
    n, a, b, z, top = SITES[key]
    w = frame(m, a, b)
    if n == 146:
        trim(m, 0, 0.152, z - 0.54, w, top - z + 0.54, BRICK, 0.235, "brick")
    else:
        trim(
            m,
            0,
            0.154,
            z - 0.55,
            w,
            top - z + 0.55,
            CREAM if n in [150, 155] else WHITE,
            0.215,
        )
    # The shared geometry accepts only XY frames. Shift new vertices vertically here.
    starts = {k: len(v) for k, v in m.parts.items()}
    if n == 131:
        liberty(m, w)
    if n == 137:
        narrow(m)
    if n == 144:
        beer(m, w)
    if n == 146:
        francis(m, w)
    if n == 150:
        rancho(m, w)
    if n == 155:
        zen(m, w)
    for role, parts in m.parts.items():
        for xyz, _ in parts[starts.get(role, 0) :]:
            xyz[:, 2] += z
    m.angles.pop()
    if n == 155:
        curved(m)


def blockers():
    """The two pots, pavement board and red screen lie off the traffic grid."""
    return [
        (-928.805, 407.205, 0.229),
        (-928.872, 405.723, 0.229),
        (-929.237, 404.426, 0.37),
        (-928.478, 423.127, 0.278),
        (-928.467, 423.837, 0.357),
        (-928.446, 424.547, 0.278),
    ]
