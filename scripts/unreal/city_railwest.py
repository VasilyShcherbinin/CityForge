"""Three distinct roofs along the north side of the railway at West Park."""

import json
import math
from pathlib import Path
import numpy as np
import shapely as sh
from city_westplots import roof, GREY, INK, PALE, ZINC
from city_westyards import shutter
from port_canal import trim
from precinct_north import frame, rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/railwest.json").read_bytes())
KEYS = REPLACE = set(STUDY)
STONE = (164, 157, 134)
CLAY = (139, 82, 54)
METAL = (124, 124, 120)


def locks(m, p, q):
    # There are two steps along the top as well as the fall from front to back.
    for a, b, z in [
        (-0.1, 6.671, 6.731),
        (6.671, 13.228, 6.615),
        (13.228, 18.665, 6.549),
    ]:
        shape = p.intersection(sh.box(a, -1, b, 7))
        roof(m, shape, 3.245, lambda x, y: z - 0.146 * y, STONE, GREY, "stone")
        trim(m, (a + b) / 2, 0.241, z - 0.108, b - a, 0.137, ZINC, 0.395)
        trim(m, (a + b) / 2, 0.146, z - 0.185, b - a, 0.095, PALE, 0.196)
        for x in np.arange(a + 0.108, b, 0.283):
            trim(m, x, 0.247, z - 0.108, 0.04, 0.138, GREY, 0.218)
    for x in (0.371, 6.641, 9.572, 17.391):
        trim(m, x, 0.146, 3.343, 0.284, 2.926, CLAY, 0.216, "brick")
    for x, w in [(1.729, 1.767), (4.418, 2.246), (8.063, 1.574), (13.202, 2.272)]:
        z = 3.986 - x * 0.012
        trim(m, x, 0.134, z - 0.285, w + 0.184, 2.376, INK, 0.233)
        trim(m, x, 0.172, z - 0.263, w, 2.279, METAL, 0.145)
        trim(m, x, 0.195, z, 0.054, 1.994, ZINC)
        for s in [-1, 1]:
            trim(m, x + s * 0.113, 0.233, z + 1.011, 0.065, 0.199, ZINC)
        trim(m, x, 0.206, z + 2.034, w + 0.337, 0.082, GREY, 0.243)
    for x in [0.695, 6.723, 15.863]:
        rod(m, (x, -0.182, 3.721), (x, -0.182, 6.563), 0.063, ZINC)
    frame(m, q[3], q[0])
    trim(m, 0, 0.047, 3.327, 6.22, 2.251, CLAY, 0.176, "brick")
    m.angles.pop()


def long_shop(m, p):
    roof(m, p, 2.731, lambda x, y: 9.373 - 0.118 * y, PALE, GREY)
    trim(m, 13.731, 0.195, 9.23, 27.612, 0.191, ZINC, 0.38)
    trim(m, 13.731, 0.128, 3.071, 27.461, 1.372, STONE, 0.214, "stone")
    for x in np.arange(0.188, 27.48, 4.518):
        trim(m, x, 0.166, 3.31, 0.147, 5.922, GREY, 0.22)
    for n in range(6):
        x = 2.431 + 4.518 * n
        win(m, x, 7.921, 3.912, 0.798, 4, 1, ZINC, 0.142)
        if n in (1, 2, 4):
            shutter(m, x, 0.212, 3.661, 3.615, 3.91, METAL)
        else:
            for t in np.arange(-1.763, 1.881, 0.315):
                trim(m, x + t, 0.143, 4.43, 0.034, 3.346, (136, 147, 153), 0.17)
    m.angles.append((math.pi, 27.46, 11.677))
    for x in [3.14, 9.91, 16.32, 23.67]:
        win(m, x, 5.833, 4.73, 1.19, 6, 1, ZINC)
    m.angles.pop()


def stepped(m, p, q):
    room = p.intersection(sh.box(-20, -1, -8.281, 15))
    roof(m, room, 2.771, 10.612, CLAY, GREY, "brick")
    for a, b in [(-1, 8.136), (8.136, 15)]:
        roof(
            m,
            p.difference(room).intersection(sh.box(-20, a, 30, b)),
            2.763,
            lambda x, y: 11.681 - 0.165 * abs(y - 8.136),
            STONE,
            GREY,
        )
    for j in [1, 3, 5, 9, 11]:
        w = frame(m, q[j], q[j + 1])
        ground = 4.136 if j < 9 else 6.479
        for x in np.linspace(-w * 0.5 + 0.178, w * 0.5 - 0.178, int(w / 0.43)):
            trim(
                m,
                x,
                0.091,
                ground + 0.632,
                0.043,
                9.733 - ground,
                (133, 134, 121),
                0.163,
            )
        for x in np.linspace(-w * 0.5 + 2.431, w * 0.5 - 2.431, max(1, round(w / 5))):
            if j == 5:
                shutter(m, x, 0.192, ground - 0.427, 3.606, 4.201, METAL)
            win(m, x, 8.563, 3.614, 1.116, 4, 1, INK, 0.173)
        m.angles.pop()


def build(m, key):
    site = STUDY[key]
    xy = np.array(site["outline"])
    i = site["edge"]
    o = xy[i]
    u = xy[i + 1] - o
    u /= np.linalg.norm(u)
    q = (xy - o) @ np.array([u, [-u[1], u[0]]]).T
    p = sh.Polygon(q)
    m.angles.append((math.atan2(u[1], u[0]), *o))
    if site["record"] == 4049:
        locks(m, p, q)
    elif site["record"] == 4009:
        long_shop(m, p)
    else:
        stepped(m, p, q)
    m.angles.pop()
