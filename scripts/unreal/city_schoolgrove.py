"""St Mary's School, Golden Grove. Councillor Oakley's 1909 building and low wing."""

import math
import json
from pathlib import Path

import numpy as np
import shapely as sh
from city_westplots import roof
from port_canal import trim
from precinct_north import rod, frame
from west_high import win

STUDY = json.loads(Path("studies/city-pass/schoolgrove.json").read_bytes())
KEYS = REPLACE = set(STUDY)
RED = (147, 72, 46)
RUSET = (134, 67, 47)
PALE = (191, 171, 139)
WHITE = (224, 219, 206)
GREY = (105, 103, 93)
INK = (51, 53, 54)
SLATE = (80, 82, 80)
GLASS = (61, 78, 88)


def light(m, x, z, h=2.427, d=0.159, w=0.954):
    trim(m, x, d - 0.054, z - 0.181, w + 0.329, h + 0.288, RUSET, 0.214, "brick")
    win(m, x, z, w, h, 3, 5, WHITE, d)
    trim(m, x, d + 0.032, z + h * 0.483, w + 0.076, 0.083, WHITE)
    trim(m, x, d + 0.105, z - 0.191, w + 0.293, 0.128, PALE, 0.284, "stone")
    trim(m, x, d + 0.02, z + h + 0.053, w + 0.233, 0.101, PALE, 0.198, "stone")
    trim(m, x, d + 0.061, z + h + 0.074, 0.167, 0.423, PALE, 0.18, "stone")


def wall(m, w, centres, front=False):
    for z in (8.459, 12.624, 17.013):
        trim(m, w / 2, 0.129, z, w, 0.122, PALE, 0.284, "stone")
        trim(m, w / 2, 0.174, z - 0.071, w, 0.059, SLATE, 0.215)
    trim(m, w / 2, 0.194, 18.271, w, 0.101, PALE, 0.312, "stone")
    for x in centres:
        for n, z in enumerate((5.43, 9.456, 13.453)):
            light(m, x, z, 2.56 if n < 2 or (front and x == 3.9) else 2.238)
        trim(m, x, 0.185, 12.693, 0.299, 0.221, PALE, 0.195, "stone")
    for x in [1.02, 14.92, 22.584, 34.172] if front else [0.34, w - 0.33]:
        rod(m, (x, -0.151, 4.13), (x, -0.151, 16.863), 0.069, INK, 8)
        trim(m, x, 0.235, 16.313, 0.283, 0.36, SLATE, 0.251)
        for z in (6.14, 9.15, 11.61, 14.18):
            trim(m, x, 0.239, z, 0.204, 0.068, INK, 0.195)


def staircase(m):
    x = 24.946
    trim(m, x, 0.36, 4.006, 3.922, 16.586, RED, 0.645, "brick")
    for z in (6.082, 7.599, 10.011, 14.484, 17.272, 18.907, 20.584):
        trim(
            m, x, 0.518, z, 4.133, 0.185 if z != 17.272 else 0.391, PALE, 0.629, "stone"
        )
    for z, h in ((8.03, 1.504), (11.104, 2.889), (17.754, 1.133)):
        win(m, x, z, 1.926, h, 6, 5 if h > 2 else 3, WHITE, 0.536)
    trim(m, x, 0.49, 4.704, 1.886, 1.996, INK, 0.27)
    trim(m, x, 0.627, 6.826, 3.722, 0.243, PALE, 0.533, "stone")
    for a in (-1, 1):
        trim(m, x + a * 1.157, 0.617, 4.271, 0.362, 2.618, PALE, 0.423, "stone")
        rod(m, (x, -0.7, 7.491), (x + a * 0.971, -0.7, 7.077), 0.124, PALE)
    arc = [
        (x + 1.177 * math.cos(u), -0.533, 14.72 + 0.827 * math.sin(u))
        for u in np.linspace(0, math.pi, 17)
    ]
    for a, b in zip(arc, arc[1:]):
        m.poly([(x, -0.527, 14.683), a, b], PALE, "stone")
        rod(m, a, b, 0.104, PALE, 7)


def fencing(m, x, y, X, Y, z):
    length = math.hypot(X - x, Y - y)
    for h in (z, z + 0.909):
        rod(m, (x, y, h), (X, Y, h), 0.034, INK, 6)
    for t in np.linspace(0, 1, int(length / 0.248) + 1):
        xx = x + t * (X - x)
        yy = y + t * (Y - y)
        rod(m, (xx, yy, z - 0.026), (xx, yy, z + 0.937), 0.022, INK, 5)


def main(m, p):
    core = p.intersection(sh.box(-2, -2, 35.211, 23))
    roof(m, core, 3.39, 17.778, RED, SLATE, "brick")
    for a, b in zip(list(core.exterior.coords), list(core.exterior.coords)[1:]):
        if math.dist(a, b) < 0.19:
            continue
        rod(m, (*a, 18.053), (*b, 18.053), 0.343, RED, 6)
        fencing(m, *a, *b, 18.365)
    for i, j, z in [(0, 7.599, 11.012), (7.599, 14.234, 7.172), (14.234, 21, 10.771)]:
        roof(m, p.intersection(sh.box(35.211, i, 46, j)), 3.14, z, RUSET, GREY, "brick")
    for x in (36.34, 38.674, 40.613):
        for z in (5.32, 8.316):
            win(m, x, z, 1.32, 1.659, 3, 3, WHITE, -0.765)
    for i in range(3):
        for j in range(7):
            m.box(
                9.388 + 1.995 * j,
                4.517 + 2.742 * i,
                17.897,
                1.913,
                1.364,
                0.155,
                GLASS,
                "glass",
            )
    m.box(24.9, 3.64, 17.782, 3.8, 7.764, 2.812, RED, "brick")
    wall(
        m,
        26.922,
        [2.05, 3.9, 5.75, 9.185, 10.853, 11.966, 13.626, 16.89, 18.59, 19.703, 21.339],
        True,
    )
    staircase(m)
    frame(m, (26.92, 0.912), (35.23, 0.912))
    m.angles.append((0, -4.155, 0))
    wall(m, 8.31, [1.534, 3.481, 4.602, 6.516])
    m.angles.pop()
    m.angles.pop()
    for a, b in [
        ((0, 12.02), (0, 0)),
        ((6.694, 20.38), (6.694, 12.02)),
        ((26.3, 20.38), (6.694, 20.38)),
        ((35.202, 21.5), (26.3, 21.5)),
    ]:
        w = frame(m, a, b)
        m.angles.append((0, -w / 2, 0))
        if a == (0, 12.02):
            wall(m, w, [1.644, 3.294])
            for x in (6.741, 10.353):
                for z in (9.427, 13.467):
                    light(m, x, z, 2.286, w=0.615)
            for x in np.linspace(6.078, 10.957, 6):
                win(m, x, 6.624, 0.545, 0.593, 2, 1, WHITE, 0.134)
        else:
            wall(m, w, list(np.linspace(1.338, w - 1.338, int(w / 1.887))))
        m.angles.pop()
        m.angles.pop()


def wing(m, p):
    for a, b, za, zb in [
        (-0.01, 2.67, 7.142, 8.081),
        (2.67, 12.03, 8.081, 6.492),
        (12.03, 21.15, 8.168, 6.36),
    ]:
        roof(
            m,
            p.intersection(sh.box(-2, a, 33, b)),
            3.317,
            lambda x, y: za + (y - a) * (zb - za) / (b - a),
            RUSET,
            GREY,
            "brick",
        )
    for i in range(8):
        x = i * 3.914 + 2.197
        win(m, x, 4.936, 2.701, 1.376, 4, 2, WHITE, 0.132)
        trim(m, x - 1.664, 0.193, 3.744, 0.116, 3.415, WHITE, 0.206)
    trim(m, 15.944, 0.248, 6.928, 31.962, 0.197, WHITE, 0.338)
    trim(m, 23.189, 0.794, 6.735, 16.878, 0.189, WHITE, 0.893)


def build(m, key):
    study = STUDY[key]
    q = np.array(study["outline"])
    o = q[0]
    u = q[1] - o
    u /= np.linalg.norm(u)
    p = sh.Polygon((q - o) @ np.array([u, [-u[1], u[0]]]).T)
    m.angles.append((math.atan2(u[1], u[0]), *o))
    if study["record"] == 3585:
        main(m, p)
        street(m)
    else:
        wing(m, p)
    m.angles.pop()


def street(m):
    # Broken run alongside Golden Grove. Retain the cross path in the grid.
    m.box(-5.449, -12.139, 3.421, 0.345, 13.842, 3.152, RED, "brick")
    for y in np.linspace(-18.85, -5.424, 6):
        m.box(-5.458, y, 3.518, 0.518, 0.47, 3.183, RUSET, "brick")
    purple = (142, 110, 171)
    for x, c in [(-2.516, purple), (-0.639, (209, 164, 49))]:
        trim(m, x, 19.522, 3.982, 1.652, 1.918, c, 1.236)
        trim(m, x, 19.528, 5.894, 1.373, 0.245, c, 1.057)
        trim(m, x, 19.574, 5.431, 1.226, 0.224, INK)
        trim(m, x, 19.585, 4.642, 0.825, 0.54, WHITE)
    yellow = (225, 188, 49)
    for y in (-18.9, -17.553, -16.206):
        rod(m, (-6.084, y, 3.881), (-6.084, y, 5.133), 0.046, yellow, 8)
    for z in (4.541, 5.104):
        rod(m, (-6.084, -18.916, z), (-6.084, -16.171, z), 0.042, yellow, 8)


def blockers():
    xy = np.array(
        next(row["outline"] for row in STUDY.values() if row["record"] == 3585)
    )
    u = xy[1] - xy[0]
    u /= np.linalg.norm(u)
    mat = np.array([u, [-u[1], u[0]]])
    pts = [(-5.449, y, 0.345) for y in np.linspace(-18.94, -5.347, 31)]
    pts.extend((-6.084, y, 0.291) for y in np.linspace(-18.9, -16.206, 8))
    pts.extend(
        (x, y, 0.48) for x in np.linspace(-2.931, -0.239, 6) for y in [-19.132, -18.683]
    )
    return [(*(xy[0] + [x, y] @ mat), r) for x, y, r in pts]
