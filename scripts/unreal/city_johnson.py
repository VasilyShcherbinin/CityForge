"""Johnson Street, from the communal entrance to the last private garage."""

import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from city_millworks import pitch
from city_westplots import roof, GREY, ZINC
from port_canal import trim
from precinct_north import frame, rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/johnson.json").read_bytes())
KEYS = REPLACE = set(STUDY)
PALE = (211, 207, 191)
STONE = (175, 159, 132)
WHITE = (219, 218, 213)
INK = (42, 42, 41)
BRICK = (147, 83, 54)
SLATE = (104, 89, 81)
BUFF = (184, 155, 124)
GREEN = (28, 94, 62)


def sash(m, x, z, w=0.933, h=1.234, d=0.157):
    trim(m, x, d - 0.072, z + h + 0.035, w + 0.245, 0.112, STONE, 0.108, "stone")
    win(m, x, z, w, h, 1, 2, WHITE, d)
    trim(m, x, d + 0.089, z - 0.145, w + 0.195, 0.117, STONE, 0.211, "stone")
    trim(m, x, d + 0.054, z + h * 0.51, w, 0.065, WHITE)
    trim(m, x, d + 0.011, z + h * 0.53, 0.044, h * 0.47, WHITE)


def drain(m, x, h, d=0.199):
    rod(m, (x, -d, 4.436), (x, -d, h), 0.049, INK, 8)
    for z in np.arange(5.044, h, 2.219):
        trim(m, x, d + 0.071, z, 0.169, 0.053, INK, 0.261)


def balcony(m, x, w):
    trim(m, x, 1.096, 7.347, w, 0.182, INK, 1.169)
    for h in (7.649, 8.512):
        trim(m, x, 1.127, h, w, 0.041, INK, 0.062)
    for u in np.linspace(x - w / 2, x + w / 2, 23):
        trim(m, u, 1.096, 7.483, 0.023, 1.057, INK, 0.031)
    for s in [-1, 1]:
        u = x + w * 0.498 * s
        for d in np.linspace(0.081, 1.089, 8):
            trim(m, u, d, 7.495, 0.031, 1.033, INK, 0.031)
        trim(m, u, 1.151, 8.48, 0.075, 0.083, INK, 1.132)
        # Vertical supports terminate in the pavement, clear of the roadway.
        trim(m, u, 1.114, 4.219, 0.078, 4.397, INK, 0.089)
        trim(m, u, 1.153, 4.411, 0.152, 0.336, INK, 0.158)


def dish(m, x, z):
    rod(m, (x, -0.006, z - 0.18), (x, -0.44, z), 0.049, INK)
    rod(m, (x, -0.389, z), (x - 0.04, -0.467, z + 0.054), 0.249, GREY, 16)
    rod(m, (x, -0.421, z - 0.119), (x - 0.085, -0.665, z + 0.029), 0.025, ZINC)


def terrace(m, p, q, n):
    # The pitched upper roof sits behind a taller flat-topped street parapet.
    pitch(
        m,
        p.intersection(sh.box(-2, -0.2, 7, 6.398)),
        3.912,
        2.986,
        14.582,
        0.489,
        BRICK,
    )
    roof(
        m, p.intersection(sh.box(-2, 6.398, 7, 12)), 3.913, 7.309, BRICK, SLATE, "brick"
    )
    w = q[4, 0]
    trim(m, w / 2, 0.033, 4.233, w, 9.978, BRICK, 0.239, "brick")
    trim(m, w / 2, 0.104, 14.18, w, 0.151, STONE, 0.287, "stone")
    trim(m, w / 2, 0.149, 7.321, w, 0.139, STONE, 0.176, "stone")
    middle = n == 3608
    door = 4.104 if middle else 1.169
    wide = 1.56 if middle else 3.548
    trim(m, door, 0.108, 4.212, 1.375, 2.936, SLATE, 0.173)
    trim(m, door, 0.127, 4.454, 1.133, 2.589, WHITE, 0.183)
    win(m, door, 5.683, 0.872, 0.941, 2, 1, WHITE, 0.181)
    trim(m, door + 0.392, 0.236, 5.36, 0.055, 0.185, GREY)
    trim(m, wide, 0.129, 4.242, 2.711, 2.984, SLATE, 0.205)
    trim(m, wide, 0.167, 4.463, 2.517, 2.668, WHITE, 0.168)
    for k in range(5):
        trim(m, wide, 0.181, 4.615 + k * 0.493, 2.488, 0.024, (179, 179, 177))
    trim(m, wide, 0.219, 5.836, 0.181, 0.049, INK)
    sash(m, door, 8.407, 0.968, 1.029)
    sash(m, door, 11.296, 1.007, 1.115)
    sash(m, wide, 10.999, 1.012, 1.698)
    win(m, wide, 7.537, 1.264, 2.162, 2, 1, WHITE, 0.192)
    trim(m, wide, 0.198, 9.775, 1.556, 0.152, STONE, 0.178, "stone")
    balcony(m, wide, 2.902 if n == 3610 else 3.061)
    if n != 3608:
        drain(m, 0.093, 13.163)
    if n == 3604:
        dish(m, w - 0.42, 13.181)
    if middle:
        dish(m, 0.316, 12.805)
    if n == 3610:
        trim(m, 0.299, 0.233, 12.773, 0.298, 0.329, INK, 0.275)
        trim(m, 0.299, 0.239, 12.812, 0.206, 0.245, PALE)
    m.angles.append((math.pi, w, 6.398))
    for x in [1.199, 3.793]:
        for h in [8.136, 10.95]:
            sash(m, x, h, 1.38)
    m.angles.pop()


def entrance(m, p, q):
    for a, b, crest, h in [(-1, 10.283, 3.287, 16.897), (10.283, 18, 2.649, 17.472)]:
        pitch(m, p.intersection(sh.box(-3, a, 7, b)), 3.982, crest, h, 0.556, BRICK, 0)
    for i in [3, 5]:
        w = frame(m, q[i], q[i + 1])
        high = i == 3
        top = 16.302 if high else 15.866
        trim(m, 0, 0.084, 4.117, w, 3.285, BUFF, 0.201, "brick")
        trim(m, 0, 0.063, 7.391, w, top - 7.391, BRICK, 0.282, "brick")
        trim(m, 0, 0.104, top - 1.555, w, 1.556, BUFF, 0.282, "brick")
        for h in [7.349, top - 1.537, top - 0.166]:
            trim(m, 0, 0.127, h, w, 0.116, STONE, 0.232, "stone")
        trim(m, 0, 0.261, top - 0.062, w + 0.217, 0.144, INK, 0.388)
        for z in [8.346, 11.125, 13.756]:
            sash(m, 0, z, 1.183, 1.183, 0.189)
        if high:
            sash(m, 0, 5.492, 1.21, 1.28, 0.215)
        else:
            trim(m, 0, 0.157, 4.293, 1.318, 2.846, GREEN, 0.238)
            win(m, 0, 5.971, 0.946, 0.677, 2, 1, GREEN, 0.22)
            trim(m, 0, 0.92, 7.079, 2.281, 0.159, GREEN, 1.041)
            trim(m, 0.452, 0.263, 5.51, 0.074, 0.427, PALE)
        drain(m, -w * 0.482, top - 0.224)
        m.angles.pop()
    frame(m, q[1], q[2])
    trim(m, 0, 0.073, 4.532, 1.594, 2.774, BUFF, 0.212, "brick")
    m.angles.pop()
    w = frame(m, q[2], q[3])
    for x in [-3.444, 0, 3.468]:
        for z in [5.647, 8.492, 11.194, 13.631]:
            sash(m, x, z, 1.236, 1.196)
    m.angles.pop()


def build(m, key):
    site = STUDY[key]
    xy = np.array(site["outline"])
    o = xy[3]
    u = xy[4] - o
    u /= np.linalg.norm(u)
    q = (xy - o) @ np.array([u, [-u[1], u[0]]]).T
    p = sh.Polygon(q)
    m.angles.append((math.atan2(u[1], u[0]), *o))
    n = site["record"]
    if n == 3616:
        entrance(m, p, q)
    else:
        terrace(m, p, q, n)
    m.angles.pop()


def blockers():
    supports = []
    for r in STUDY.values():
        n = r["record"]
        if n == 3616:
            continue
        xy = np.array(r["outline"])
        u = xy[4] - xy[3]
        u /= np.linalg.norm(u)
        for side in [-1, 1]:
            x = (1.56 if n == 3608 else 3.548) + side * (
                2.902 if n == 3610 else 3.061
            ) * 0.498
            p = xy[3] + x * u - 1.07 * np.array([-u[1], u[0]])
            supports.append((*p, 0.268))
    return supports
