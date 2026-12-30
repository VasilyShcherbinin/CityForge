"""Canute heritage frontage details. ENU metres above ODN, local x runs left to right."""

import itertools
import json

import numpy as np
import shapely as sh
from empress import FRAME, SLATE, Block
from marina_street import BRASS, BRICK, BRIDGE, DARK, PLASTER, STONE, V2, WHITE, edge
from photo_canute import fan, letters, line

# Relocated stairs are generated here. Omit the lower steps at the old locations.
suppress_canute = {f"way/{k}" for k in BRIDGE[1:4]}
LIME = (225, 221, 210)
GREY = (160, 149, 128)


def pediment(m, x, z, w, h, d):
    a, b, c = (x - w / 2, z), (x + w / 2, z), (x, z + h)
    m.panel(x, z - 0.104, w + 0.12, 0.156, 0.29, d, LIME)
    m.poly([(u, -d, v) for u, v in (a, b, c)], (198, 190, 175))
    for end in (a, b):
        line(m, end, c, 0.107, d + 0.051, LIME)
        line(
            m,
            (end[0] + (x - end[0]) * 0.27, z + 0.097),
            (x, z + h - 0.124),
            0.036,
            d + 0.053,
            GREY,
        )


def three(m, w, z):
    p = m.panel
    x = w / 2
    # Shopfronts occupy unequal bays. A separate black door lies beneath
    # the first-floor pediment. Mask the inherited continuous iron railing.
    p(x, z - 0.8, w, 4.08, 0.48, 0.452, LIME)
    p(x, z + 3.036, w, 0.178, 0.66, 0.621, LIME)
    for a in (w / 6, x, w * 5 / 6):
        center = a == x
        width = 1.45 if center else 2.52
        p(a, z + 3.225, width + 0.61, 2.93, 0.47, 0.444, LIME)
        m.window(a, z + 3.432, width, 2.353, 0.453, 2 if center else 3, trim=LIME)
        p(a, z + 4.608, width, 0.055, 0.069, 0.598, LIME)
        for dx in [-1, 1]:
            p(a + dx * (width / 2 + 0.104), z + 3.381, 0.16, 2.469, 0.186, 0.601, LIME)
            p(a + dx * (width / 2 + 0.104), z + 5.77, 0.242, 0.181, 0.211, 0.67, LIME)
        p(a, z + 5.918, width + 0.65, 0.118, 0.32, 0.727, LIME)
        if center:
            pediment(m, a, z + 6.07, 2.42, 0.534, 0.759)
        for dz, ww, hh in [(7.42, 1.47, 1.75), (10.41, 1.19, 1.21)]:
            p(a, z + dz + hh + 0.07, ww + 0.41, 0.101, 0.232, 0.21, LIME)
            for dx in [-1, 1]:
                p(
                    a + dx * (ww / 2 + 0.118),
                    z + dz,
                    0.113,
                    hh + 0.09,
                    0.131,
                    0.181,
                    LIME,
                )
    p(x, z - 0.116, 1.45, 2.583, 0.127, 0.55, (31, 33, 35), "paint")
    p(x, z + 2.489, 1.44, 0.39, 0.124, 0.569, (52, 65, 70), "glass")
    p(x, z + 0.971, 0.305, 0.064, 0.116, 0.648, BRASS, "metal")
    p(x, z - 0.418, 1.815, 0.423, 0.865, 0.837, GREY)
    for i in range(2):
        left = i == 0
        a, q = (w * 0.202, w * 0.404) if left else (w * 0.803, w * 0.394)
        shade = (35, 39, 38) if left else (191, 176, 135)
        p(a, z - 0.23, q, 3.266, 0.235, 0.651, shade, "paint")
        if left:
            m.window(a - 0.99, z + 0.023, 1.054, 2.446, 0.667, 1, True, trim=LIME)
            m.window(a + 0.666, z + 0.366, 2.115, 2.106, 0.667, 1, True, trim=LIME)
            # F followed by LORIST, in the dark inset fascia.
            for u, v in [
                ((0, 0), (0, 0.209)),
                ((0, 0.209), (0.157, 0.209)),
                ((0, 0.109), (0.125, 0.109)),
            ]:
                line(
                    m,
                    np.add(u, (a - 0.87, z + 2.665)),
                    np.add(v, (a - 0.87, z + 2.665)),
                    0.031,
                    0.816,
                    BRASS,
                )
            letters(m, "LORIST", a + 0.128, z + 2.665, 0.209, 0.818, BRASS)
        else:
            m.window(a - 1.374, z + 0.072, 0.971, 2.388, 0.671, 1, True, trim=shade)
            p(a + 0.514, z - 0.21, 2.984, 3.252, 0.625, 1.194, shade, "paint")
            m.window(a + 0.514, z + 0.58, 2.759, 1.932, 1.21, 1, trim=shade)
            p(a + 0.514, z + 2.921, 3.12, 0.129, 0.709, 1.332, LIME)
            for x2 in np.linspace(a - 0.803, a + 1.836, 4):
                p(x2, z - 0.02, 0.068, 0.584, 0.125, 1.288, LIME)
        for dx in [-1, 1]:
            p(
                a + dx * (q / 2 - 0.128),
                z - 0.085,
                0.212,
                2.603,
                0.187,
                0.811,
                shade,
                "paint",
            )
    for a in (0.65, w - 0.65):
        m.box(a, 0.721, z + 12.6, 0.65, 0.735, 0.612, LIME, "plain")
        m.box(a, 0.721, z + 13.2, 0.826, 0.879, 0.112, STONE, "plain")
        m.lathe(
            a,
            0.721,
            [(0.145, z + 13.31), (0.108, z + 13.62), (0.139, z + 13.65)],
            BRICK,
            10,
        )


def wight(m, w, z):
    p = m.panel
    x = w / 2
    for j in range(5):
        a = (j + 0.5) * w / 5
        for floor in range(2):
            if not floor and j == 2:
                continue
            b = z + 0.84 + floor * 3.95
            # Wider pale jambs and blinds inside the segmental heads.
            for dx in [-0.721, 0.721]:
                p(a + dx, b, 0.119, 2.566, 0.186, 0.193, STONE)
            p(a, b + 1.257, 1.214, 1.126, 0.049, 0.157, (149, 156, 155), "glass")
            p(a, b + 1.176, 1.265, 0.069, 0.092, 0.222, WHITE)
            p(a, b - 0.12, 1.747, 0.16, 0.278, 0.271, STONE)
            for dx in [-0.525, 0.525]:
                p(a + dx, b - 0.317, 0.161, 0.228, 0.226, 0.205, GREY)
    for a in (0.223, 0.4 * w, 0.6 * w, w - 0.223):
        for b in (3.366, 4.167, 7.488, 8.189):
            p(a, z + b, 0.749, 0.172, 0.47, 0.463, STONE)
            p(a, z + b - 0.237, 0.558, 0.239, 0.431, 0.404, GREY)
        p(a, z + 8.3, 0.443, 0.793, 0.819, 0.337, GREY)
        pediment(m, a, z + 9.106, 0.629, 0.263, 0.508)
    for sign in [-1, 1]:
        p(x + sign * 0.908, z + 0.119, 0.224, 2.745, 0.317, 0.351, STONE)
        p(x + sign * 0.911, z + 2.476, 0.33, 0.274, 0.271, 0.491, GREY)
    p(x, z + 2.759, 2.316, 0.139, 0.581, 0.537, STONE)
    p(x, z + 2.918, 2.037, 0.181, 0.456, 0.409, GREY)
    # Two concentric disks above the door. No guess at the emblem.
    for r, d, c in [(0.54, 0.457, GREY), (0.422, 0.481, LIME), (0.134, 0.506, DARK)]:
        for a, b in itertools.pairwise(np.linspace(0, 2 * np.pi, 25)):
            m.poly(
                [
                    (x, -d, z + 3.542),
                    *(
                        (x + r * np.cos(t), -d, z + 3.542 + r * np.sin(t))
                        for t in (a, b)
                    ),
                ],
                c,
            )
    for a in np.linspace(x - 0.957, x + 0.957, 8):
        p(a, z + 8.347, 0.097, 0.533, 0.158, 0.285, STONE)
    p(x, z + 8.845, 2.46, 0.13, 0.34, 0.366, GREY)
    for a in [w * 0.26, w * 0.74]:
        p(a, z + 9.929, 1.586, 0.143, 1.31, 0.292, SLATE)
        m.window(a, z + 8.48, 1.092, 1.324, 0.191, 1, True, trim=LIME)
    # Stepped lead cap and short iron finial around the retained cone.
    m.lathe(
        x,
        0.878,
        [
            (0.924, z + 8.846),
            (0.767, z + 9.727),
            (0.485, z + 10.432),
            (0.42, z + 10.56),
            (0.491, z + 10.636),
            (0.457, z + 11.051),
            (0.526, z + 11.086),
            (0.19, z + 11.427),
        ],
        (114, 122, 136),
        18,
    )


def provincial(m, w, z):
    p = m.panel
    x = w / 2
    # Resurface only the photographed street front, leaving west return intact.
    p(x, z - 0.826, w, 13.094, 0.21, 0.098, (123, 76, 64), "brick")
    p(x, z + 8.572, w - 1.56, 2.898, 0.188, 0.247, (127, 76, 62), "brick")
    for a in [x - 3.8, x + 3.8]:
        p(a, z + 9.55, 1.684, 0.13, 0.112, 0.329, STONE)
        p(a, z + 9.22, 0.302, 0.759, 0.128, 0.351, STONE)
        for i in range(5):
            for b in (0.7, 5.23):
                p(a, z + b + 0.379 * i + 0.311, 1.38, 0.038, 0.108, 0.207, LIME)
        for dx in [-0.594, 0.594]:
            p(a + dx, z + 9.089, 0.178, 0.472, 0.136, 0.328, STONE)
    m.window(x, z + 8.81, 1.599, 2.159, 0.27, 3, True, trim=LIME)
    p(x, z + 10.992, 1.798, 0.118, 0.128, 0.482, BRICK, "brick")
    for dx in (-0.777, 0.777):
        p(x + dx, z + 8.812, 0.118, 2.29, 0.17, 0.469, BRICK, "brick")
    for a in np.linspace(x - 0.916, x + 0.916, 12):
        p(a, z + 0.11, 0.038, 2.59, 0.05, 0.289, DARK, "metal")
    for b in [0.297, 1.23, 2.568]:
        p(x, z + b, 2.061, 0.075, 0.084, 0.301, DARK, "metal")
    for t in np.linspace(0.27, np.pi - 0.27, 8):
        line(
            m,
            (x, z + 2.76),
            (x + 0.979 * np.cos(t), z + 2.76 + 0.979 * np.sin(t)),
            0.037,
            0.326,
            LIME,
        )
    p(x, z + 11.868, w, 0.963, 0.33, 0.286, (125, 76, 66), "brick")
    for a in [x - 3.44, x + 3.44]:
        for dx in np.linspace(-1.1, 1.1, 12):
            p(a + dx, z + 11.929, 0.082, 0.608, 0.115, 0.371, STONE)
    for a in [0.43, w - 0.43, x - 1.94, x + 1.94]:
        p(a, z + 11.927, 0.616, 0.876, 0.261, 0.425, STONE)
        m.lathe(
            a,
            -0.178,
            [
                (0.134, z + 12.795),
                (0.18, z + 13.172),
                (0.068, z + 13.214),
                (0.225, z + 13.36),
                (0.119, z + 13.555),
            ],
            GREY,
            12,
        )
    p(x, z + 12.642, w + 0.14, 0.142, 0.635, 0.523, LIME)


def bay(m, x, y, d):
    p = m.panel
    p(x, y - 0.239, 2.375, 2.462, 0.531, d, WHITE)
    m.window(x, y, 2.187, 1.887, d + 0.012, 3, True, trim=LIME)
    p(x, y + 1.965, 2.74, 0.153, 0.82, d + 0.172, LIME)
    p(x, y - 0.257, 2.579, 0.166, 0.74, d + 0.115, LIME)


def bridge(m, w, i):
    p = m.panel
    if i == 0:
        bay(m, 2.341, 7.347, 0.737)
        p(2.365, 6.681, 3.445, 0.541, 0.554, 0.524, WHITE)
        for a in [1.251, 3.379, 5.025]:
            p(a, 2.034, 1.829, 4.284, 1.126, 1.092, BRICK, "brick")
            m.window(a, 4.115, 1.144, 1.603, 1.107, 2, True, trim=WHITE)
        return
    if i == 4:
        bay(m, 1.688, 7.277, 0.76)
        p(1.685, 6.19, 2.544, 0.916, 0.55, 0.53, WHITE)
        p(1.685, 6.49, 2.784, 0.104, 0.834, 0.822, STONE)
        return

    # The street photograph shows a single entry then a close pair, not
    # mirrored pairs of doors about each plot division.
    left = i == 3
    x = 0.946 if left else w - 0.912
    a = w * 0.678 if left else w * 0.319
    p(w / 2, 1.184, w, 5.389, 0.759, 0.717, PLASTER)
    p(w / 2, 1.17, w, 1.712, 0.761, 0.735, BRICK, "brick")
    p(x, 3.702, 1.238, 2.277, 0.121, 0.828, DARK, "paint")
    for dx in [-0.257, 0.257]:
        for dz in [0.18, 1.227]:
            p(x + dx, 3.733 + dz, 0.43, 0.791, 0.07, 0.87, (56, 51, 48), "paint")
            p(x + dx, 3.789 + dz, 0.335, 0.681, 0.07, 0.887, DARK, "paint")
    fan(m, x, 5.955, 0.562, 0.862)
    p(x, 4.755, 0.352, 0.064, 0.118, 0.919, BRASS, "metal")
    for j in range(7):
        d = 2.153 - j * 0.197
        p(
            x,
            1.189 if j == 0 else 2.735 + (j - 1) * 0.164,
            1.445,
            1.546 if j == 0 else 0.164,
            d,
            d,
            BRICK,
            "brick",
        )
    width = 1.621 if i == 1 else 2.175
    m.window(a, 4.112, width, 1.546, 0.727, 2 if i != 3 else 3, True, trim=WHITE)
    p(a, 4.02, width + 0.237, 0.115, 0.324, 1.002, WHITE)
    # Low rail over the light well. The wall also encloses the former treads.
    p(a, 1.13, 2.854, 2.293, 0.481, 1.159, BRICK, "brick")
    p(a, 3.398, 2.886, 0.099, 0.493, 1.206, STONE)
    if i == 2:
        m.window(a, 2.583, 1.92, 0.734, 1.171, 3, trim=LIME)
    for dx in np.linspace(-1.379, 1.379, 23):
        p(a + dx, 3.466, 0.023, 0.707, 0.024, 1.155, DARK, "metal")
    p(a, 4.15, 2.828, 0.045, 0.051, 1.16, DARK, "metal")
    if i == 2:
        letters(m, "BRIDGE TERRACE", w / 2, 9.817, 0.282, 0.052, DARK)


def castle(m, w):
    p = m.panel
    x = w / 2
    # Two short stacked sashes above HOTEL, replacing the single upper light.
    p(x, 14.133, 2.964, 3.376, 0.714, 0.935, LIME)
    for y, h in [(14.533, 1.208), (16.28, 0.911)]:
        m.window(x, y, 1.566, h, 0.948, 2, True, trim=LIME)
        p(x, y - 0.089, 1.876, 0.113, 0.244, 1.189, STONE)
        p(x, y + h + 0.061, 1.94, 0.117, 0.261, 1.17, WHITE)
    for dx in [-1, 1]:
        a = x + dx * 2.146
        p(a, 14.401, 0.596, 2.579, 0.439, 0.797, LIME)
        for b in [14.418, 16.854, 17.021]:
            p(a, b, 0.861, 0.156, 0.443, 0.932, STONE)
        m.lathe(
            a,
            -0.347,
            [
                (0.179, 17.763),
                (0.25, 18.128),
                (0.12, 18.251),
                (0.21, 18.378),
                (0.052, 18.508),
            ],
            STONE,
            12,
        )
    # Depressed arch over three glazed shop lights.
    p(x, 3.078, 3.398, 3.205, 0.369, 0.715, LIME)
    for a, b in itertools.pairwise(np.linspace(0, np.pi, 21)):

        def pt(t, r):
            return (x + 1.359 * r * np.cos(t), -0.763, 5.099 + 0.517 * r * np.sin(t))

        m.poly([(x, -0.763, 5.099), pt(a, 1), pt(b, 1)], (35, 48, 63), "paint")
        m.poly([pt(a, 1), pt(a, 1.16), pt(b, 1.16), pt(b, 1)], STONE)
    for dx, ww in [(-0.951, 0.756), (0, 1.138), (0.951, 0.756)]:
        m.window(x + dx, 3.144, ww, 1.984, 0.722, 1, True, trim=FRAME)
        p(x + dx, 3.034, ww, 0.381, 0.189, 0.846, FRAME, "paint")
    for dx in [-1.31, -0.562, 0.562, 1.31]:
        p(x + dx, 3.078, 0.079, 2.041, 0.12, 0.923, FRAME, "paint")


def pair(m, c):
    """Three-storey bow and new attic over the existing chamfer at nos 1–2."""
    brown = (121, 96, 74)
    p = m.panel
    center = np.array([-295.87, 182.91])

    def curve(t):
        return center + 4.41 * np.array([np.cos(t), np.sin(t)])

    angles = np.linspace(np.pi, np.pi * 1.5, 21)
    points = [curve(a) for a in angles] + [c[5] - [0, 0.617]]
    points.insert(0, c[1] - [1.24, 0])
    for i, (a, b) in enumerate(itertools.pairwise(points)):
        w = m.side(a, b)
        p(w / 2, 3.041, w + 0.014, 3.627, 1.432, 0.033, LIME)
        p(w / 2, 6.651, w + 0.013, 9.82, 1.46, 0.033, brown, "brick")
        for y, h, d in [
            (3.02, 0.481, 0.091),
            (6.491, 0.252, 0.157),
            (13.316, 0.634, 0.174),
            (13.924, 0.126, 0.233),
            (14.065, 0.162, 0.339),
            (16.31, 0.347, 0.181),
            (16.652, 0.139, 0.249),
        ]:
            p(w / 2, y, w + 0.049, h, d + 0.995, d, DARK if y < 4 else LIME)
        for y in np.arange(3.49, 6.49, 0.48):
            p(w / 2, y, w + 0.013, 0.016, 0.067, 0.055, GREY)
        if i in [2, 5, 16, 19]:
            p(w / 2, 14.218, w, 2.1, 0.136, 0.12, WHITE)
            if i in [5, 16]:
                p(w / 2, 10.892, w + 0.222, 1.967, 0.137, 0.113, LIME)
    for angle in (np.pi * 1.04, np.pi * 1.469):
        m.side(curve(angle), curve(angle + 0.055))
        p(0.106, 6.671, 0.434, 6.731, 0.211, 0.18, LIME)
    w = m.side(curve(angles[7]), curve(angles[13]))
    x = w / 2
    p(x, 3.049, 2.519, 3.374, 0.433, 0.294, (28, 32, 35), "paint")
    m.window(x, 3.27, 2.318, 2.316, 0.306, 4, True, trim=DARK)
    p(x, 6.735, 2.52, 2.993, 0.515, 0.332, LIME)
    m.window(x, 7.379, 2.314, 2.267, 0.352, 3, True, trim=LIME)
    for dx in [-0.611, 0.611]:
        p(x + dx, 6.8, 0.127, 2.934, 0.161, 0.502, LIME)
    pediment(m, x, 9.807, 2.752, 0.696, 0.56)
    for y, h in [(10.844, 1.952), (14.599, 1.269)]:
        m.window(x, y, 1.392, h, 0.226, 2, True, trim=LIME)
        p(x, y - 0.086, 1.543, 0.092, 0.212, 0.455, LIME)
        p(x, y + 0.433, 1.409, 0.042, 0.035, 0.395, LIME)
    w = m.side(points[-2], points[-1])
    for x in [0.273, w - 0.269]:
        p(x, 6.66, 0.448, 6.755, 0.257, 0.209, LIME)
        p(x, 14.169, 0.287, 2.175, 0.203, 0.165, LIME)
    for y, h in [(7.21, 2.432), (10.738, 1.978), (14.606, 1.234)]:
        m.window(w / 2, y, 1.705, h, 0.059, 3, True, trim=LIME)
        p(w / 2, y - 0.092, 1.938, 0.121, 0.271, 0.251, WHITE)
        p(w / 2, y + 0.359 * h, 1.657, 0.036, 0.086, 0.223, LIME)
    m.window(2.135, 3.634, 3.369, 2.324, 0.073, 1, trim=FRAME)
    p(2.135, 5.952, 3.392, 0.451, 0.206, 0.181, DARK)
    p(w - 0.868, 3.071, 1.152, 2.323, 0.149, 0.153, DARK, "paint")
    fan(m, w - 0.868, 5.39, 0.577, 0.199)
    # Close the low roof over the bow against the inherited pitched roof.
    m.angles = [0]
    for a, b in itertools.pairwise(points):
        m.poly([(*center, 16.458), (*a, 16.458), (*b, 16.458)], SLATE, "paint")


def build():
    report = json.loads((V2 / "report.json").read_bytes())
    rows = {r["id"]: r for r in report["buildings"] + report["extension"]}
    out = {}
    for k in [184354993, 184354998, 184356097, 184356099, 184354994, *BRIDGE]:
        key = f"way/{k}"
        r = rows[key]
        m = Block()
        c = np.asarray(r["outline"][0])
        site = sh.Polygon(c)
        if k in BRIDGE:
            bridge(m, edge(m, site, [-1, 0]), BRIDGE.index(k))
        elif k == 184354994:
            castle(m, m.side(c[2], c[3]))
        elif k == 184354998:
            pair(m, c)
        elif k == 184354993:
            three(m, edge(m, site, [1, 0]), r["ground"])
        elif k == 184356097:
            wight(m, edge(m, site, [-1, 0]), r["ground"])
        elif k == 184356099:
            provincial(m, edge(m, site, [-1, 0]), r["ground"])
        out[key] = m
    return out
