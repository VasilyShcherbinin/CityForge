"""17 Northumberland Road. Brick corner and entrance facing Hartington Road."""

import json
from pathlib import Path
import math
import numpy as np
import shapely as sh
from city_westplots import roof
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/northseventeen.json").read_bytes())
KEYS = REPLACE = set(STUDY)
RED = (167, 82, 51)
SLATE = (58, 63, 74)
WINDOW = (70, 48, 46)
WHITE = (222, 216, 200)
INK = (41, 40, 40)


def axes():
    q = np.asarray(next(iter(STUDY.values()))["outline"])
    u = q[4] - q[3]
    u /= np.linalg.norm(u)
    return q, q[3], u, np.array([u, [-u[1], u[0]]])


def diamond(m, x, z, w, h):
    for k in range(-4, 5):
        for s in (1, -1) if abs(k) < 4 else (1,):
            trim(
                m,
                x + k * w / 9,
                0.04,
                z + s * (4 - abs(k)) * h / 9,
                w * 0.099,
                h * 0.207,
                SLATE,
                0.07,
                "brick",
            )


def light(m, x, z, w, h):
    trim(m, x, 0.057, z + h + 0.046, w + 0.196, 0.251, SLATE, 0.084, "brick")
    win(m, x, z, w, h, 1 if w < 1.1 else 2, 1, WINDOW, 0.091)
    trim(m, x, 0.182, z - 0.148, w + 0.195, 0.082, SLATE, 0.188, "stone")


def boards(m, x):
    for a in (-0.714, 0.714):
        rod(m, (x + a, -0.269, 3.47), (x + a, -0.269, 4.99), 0.059, INK, 8)
    trim(m, x, 0.321, 4.428, 1.505, 0.502, WHITE, 0.089)


def garden(m):
    m.box(21.407, 1.114, 3.419, 2.916, 0.204, 1.539, RED, "brick")
    m.box(22.763, 3.037, 3.419, 0.195, 4.069, 1.539, RED, "brick")
    m.box(21.407, 1.114, 4.958, 2.981, 0.244, 0.069, WHITE, "stone")
    m.box(22.763, 3.037, 4.958, 0.243, 4.117, 0.069, WHITE, "stone")
    m.angles.append((0, 21.945, 0.959))
    boards(m, 0)
    sign(m, "HARTINGTON", 0, 0.331, 4.778, 1.35, 0.152, INK)
    sign(m, "ROAD", 0, 0.331, 4.566, 0.581, 0.149, INK)
    m.angles.pop()
    m.angles.append((math.pi / 2, 22.843, 2.08))
    boards(m, 0)
    sign(m, "NORTHUMBERLAND", 0, 0.331, 4.783, 1.376, 0.143, INK)
    sign(m, "ROAD", 0, 0.331, 4.569, 0.513, 0.146, INK)
    m.angles.pop()
    for i in (4.074, 4.699):
        m.box(23.304, i, 3.758, 0.613, 0.554, 1.073, (63, 95, 58), "paint")
        m.box(23.304, i, 4.831, 0.651, 0.603, 0.092, (73, 104, 64), "paint")
        for y in (i - 0.215, i + 0.215):
            rod(
                m, (23.537, y - 0.025, 3.769), (23.537, y + 0.025, 3.769), 0.117, INK, 9
            )


def build(m, key):
    q, o, u, mat = axes()
    p = sh.Polygon((q - o) @ mat.T)
    m.angles.append((math.atan2(u[1], u[0]), *o))

    def height(x, y):
        run = 11.699 - 0.654 * abs(y - 2.92)
        cross = 11.943 - 0.638 * abs(x - 16.441)
        return min(max(run, cross), 9.819 + 0.661 * y, 9.983 + 0.612 * (19.66 - x))

    for a, b in zip(
        [3.109, 6.13, 13.239, 16.441, 17.789], [6.13, 13.239, 16.441, 17.789, 21]
    ):
        for c, d in [(-1, 2.92), (2.92, 8)]:
            roof(
                m,
                p.intersection(sh.box(a, c, b, d)),
                3.314,
                height,
                RED,
                SLATE,
                "brick",
            )
    roof(
        m,
        p.intersection(sh.box(-1, -1, 3.109, 8)),
        3.369,
        lambda x, y: 6.331 + 0.521 * x,
        RED,
        SLATE,
        "brick",
    )
    trim(m, 10.48, 0.142, 9.654, 14.684, 0.135, INK, 0.193)
    trim(m, 10.48, 0.053, 6.642, 14.645, 0.064, SLATE, 0.092)
    for x in (4.115, 6.862, 9.573, 14.016):
        light(m, x, 7.407, 0.828, 1.457)
    for x in (4.115, 7.491, 10.172, 16.667):
        light(m, x, 4.648, 0.862, 1.449)
    trim(m, 14.002, 0.122, 3.879, 1.252, 2.374, WHITE, 0.166)
    trim(m, 14.002, 0.149, 6.256, 1.401, 0.239, SLATE, 0.187, "brick")
    trim(m, 14.002, 0.143, 4.044, 0.906, 2.054, (193, 187, 174))
    trim(m, 14.225, 0.19, 4.198, 0.162, 1.668, WINDOW)
    trim(m, 14.016, 0.253, 3.813, 1.327, 0.144, SLATE, 0.322)
    diamond(m, 14.002, 6.937, 0.658, 0.516)
    for x in [4.88, 17.729]:
        rod(m, (x, -0.133, 3.867), (x, -0.133, 9.768), 0.049, INK, 8)
    r = (q - o) @ mat.T
    frame(m, r[4], r[5])
    diamond(m, 0, 8.239, 1.074, 1.462)
    trim(m, 0, 0.055, 6.642, 1.84, 0.064, SLATE, 0.089)
    m.angles.pop()
    w = frame(m, r[5], r[6])
    trim(m, 0, 0.106, 9.591, w, 0.137, INK, 0.159)
    for z in (4.593, 7.372):
        light(m, 0, z, 2.304, 1.569)
    rod(m, (-w / 2, -0.089, 3.914), (-w / 2, -0.089, 9.721), 0.052, INK, 8)
    m.angles.pop()
    m.box(16.162, 5.312, 11.21, 0.659, 0.792, 1.392, RED, "brick")
    m.box(16.162, 5.312, 12.602, 0.73, 0.868, 0.118, SLATE, "paint")
    garden(m)
    m.angles.pop()


def blockers():
    _, o, _, mat = axes()
    pts = [(x, 1.113, 0.298) for x in np.linspace(19.944, 22.793, 7)]
    pts.extend((22.779, y, 0.304) for y in np.linspace(1, 5, 10))
    pts.extend([(23.304, 4.074, 0.403), (23.304, 4.699, 0.403), (23.086, 2.05, 0.32)])
    return [(*(o + [x, y] @ mat), r) for x, y, r in pts]
