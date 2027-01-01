"""Crosshouse Centre, Crosshouse Hard and waterside yards.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See crossroad.json for reference views and limitations.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap, door, lamp, patch, rain, rib, shutter, span
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/crossroad.json").read_bytes())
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


REDSTEEL = (155, 44, 43)
PAINT = (180, 190, 192)
FRAME = (45, 90, 135)


def units(m, p, q, g):
    # Mono-pitch rising toward the yard. Red posts divide the five tenancies.
    def top(x, y):
        return 8.472 + 0.106 * x

    roof(m, p, g - 0.967, top, PAINT, ICE)
    for y in np.arange(1.402, 47.713, 2.329):
        cap(m, top, -9.937, y, 10.021, y, LIGHT, 0.061)
    for y in (4.568, 13.411, 22.175, 30.743, 39.996):
        patch(m, top, -4.192, y, 10.694, 0.831, (166, 167, 163))
    for x in np.arange(-9.928, 9.992, 0.404):
        trim(m, x, 0.068, g - 0.241, 0.037, top(x, 0) - g + 0.233, IRON, 0.095)
    cap(m, top, -10.026, -0.092, 10.025, -0.092, ICE, 0.224)
    w = frame(m, q[0], q[1])
    bay = w / 5
    trim(m, 0, 0.172, 9.074, w, 0.583, ICE, 0.237)
    trim(m, 0, 0.23, 6.113, w, 0.187, IRON, 0.262)
    for j in range(5):
        x = (j - 2) * bay
        s = 1 if j % 2 == 0 else -1
        rib(m, x - bay * 0.491, x + bay * 0.485, 3.014, 3.564, (175, 186, 193))
        win(m, x, 6.793, bay - 0.343, 1.824, 10, 2, FRAME, 0.169, DARK)
        win(m, x - 1.989 * s, g + 0.147, 4.534, 2.71, 4, 3, FRAME, 0.195, DARK)
        shutter(m, x + 2.347 * s, g, 3.436, 2.744, ICE, IRON, 0.201)
        sign(m, str(j + 1), x + 2.347 * s, 0.266, g + 1.435, 0.641, 1.041, RED)
        for v in (-3.15, 3.15):
            lamp(m, x + v, 8.834)
        board(m, x - 1.989 * s, 5.732, 4.452, 0.958, BLUE if j == 4 else ICE, 0.254)
        if j in (0, 2, 4):
            trim(m, x - 1.989 * s, 0.283, 6.064, 3.291, 0.186, ICE if j == 4 else BLUE)
        for u in (-bay * 0.484, 0):
            t = x + u
            trim(m, t, 0.186, g - 0.096, 0.151, 0.878, FRAME, 0.213)
            strip(m, t, -2.478, g + 0.041, 0.05, 4.539, 0.03, ICE)
    for j in range(6):
        x = (j - 2.5) * bay
        trim(m, x, 0.289, g - 0.381, 0.411, 9.422 - g, REDSTEEL, 0.331)
        trim(m, x, 0.401, 8.569, 0.583, 0.223, IRON, 0.496)
        strip(m, x, -0.381, 8.623, 0.374, 0.192, 0.211, DARK)
    trim(m, 0, 0.313, 8.627, w, 0.801, ICE, 0.372)
    for x in np.arange(-w / 2 + 0.124, w / 2, 0.312):
        trim(m, x, 0.338, 8.658, 0.037, 0.74, PALE, 0.093)
    m.angles.pop()

    frame(m, q[2], q[3])
    trim(m, 0, 0.164, 6.788, w, 0.693, REDSTEEL, 0.247)
    for x in np.arange(-23.163, 23.161, 0.363):
        trim(m, x, 0.094, g - 0.366, 0.051, 6.941 - g, IRON, 0.108)
    for x in np.arange(-18.99, 19.451, 9.539):
        rain(m, x, g, 6.98, REDSTEEL)
    m.angles.pop()


def twin(m, p, q, g):
    # The industrial roofs terminate in two red-framed shallow gables.
    for lo, hi, at in [(-0.092, 5.762, 3.466), (5.762, 11.316, 9.139)]:
        h = span(
            m, slice_plan(p, y0=lo, y1=hi), g, at, 6.439, 0.113, NEAR, PAINT, 1, "paint"
        )
        cap(m, h, -4.459, at, 4.484, at, (151, 83, 56), 0.153)
        for x in np.arange(-4.354, 4.331, 0.379):
            cap(m, h, x, max(0.141, lo), x, at, PALE, 0.046)
            cap(m, h, x, at, x, hi - 0.105, PALE, 0.046)
        for x in (-4.182, -3.985, -3.441, -0.558):
            patch(m, h, x, at + 0.732, 0.154, 1.294, (151, 97, 71))
    w = frame(m, q[3], q[0])
    for x in (-2.976, 2.478):
        shutter(m, x, g, 4.631, 3.061, NEAR, REDSTEEL, 0.217)
        trim(m, x, 0.207, g - 0.106, 0.056, 3.071, GREY, 0.106)
    for x, y in [(-w / 2, -2.985), (-2.985, -0.135), (-0.135, 2.231), (2.231, w / 2)]:
        rod(
            m,
            (x, -0.124, 6.343 - 0.118 * abs(x - (-2.985 if x < -0.166 else 2.231))),
            (y, -0.124, 6.343 - 0.118 * abs(y - (-2.985 if y < -0.166 else 2.231))),
            0.109,
            REDSTEEL,
        )
    m.angles.pop()
    frame(m, q[2], q[3])
    trim(m, 0, 0.071, g - 0.467, 8.998, 6.721 - g, PAINT, 0.119)
    for x in np.arange(-3.789, 4.002, 1.977):
        trim(m, x, 0.112, g - 0.296, 0.079, 6.447 - g, REDSTEEL, 0.188)
        row(m, x + 0.689, 5.044, 0.791, 0.669, 1, METAL)
    m.angles.pop()


def shell(m, y, z, c):
    # Tapered hulls on the horizontal racks facing the boat slip.
    t = np.linspace(-1, 1, 16)
    for i, j in pairwise(t):
        a = 0.193 * (1 - i**2) + 0.013
        b = 0.193 * (1 - j**2) + 0.013
        x = -1.0 + 6.343 * i
        v = -1.0 + 6.343 * j
        m.poly([(x, y - a, z), (v, y - b, z), (v, y + b, z), (x, y + a, z)], c, "paint")
        for s in (-1, 1):
            f = [(x, y + s * a, z), (x, y, z - a), (v, y, z - b), (v, y + s * b, z)]
            m.poly(f if s > 0 else f[::-1], c, "paint")


def rowing(m, p, q, g):
    body = slice_plan(p, x1=4.342)
    for lo, hi, peak in [(-1, 7.83, 4.152), (7.83, 20, 11.461)]:
        h = span(
            m,
            slice_plan(body, y0=lo, y1=hi),
            g,
            peak,
            6.068,
            0.069,
            ICE,
            LIGHT,
            1,
            "paint",
        )
        cap(m, h, -7.41, peak, 4.306, peak, PALE, 0.11)
        for x in np.arange(-7.318, 4.231, 0.575):
            cap(m, h, x, lo if lo > 0 else 0.141, x, peak, PALE, 0.044)
            cap(m, h, x, peak, x, min(18.773, hi), PALE, 0.044)
    roof(
        m,
        slice_plan(p, x0=4.342),
        g - 0.871,
        lambda x, y: 5.533 - 0.117 * (x - 4.342),
        PALE,
        IRON,
    )
    blue = (56, 134, 186)
    # Three small lights north of the broad blue sliding doors.
    frame(m, q[2], q[3])
    for x in (4.218, 5.918, 7.62):
        win(m, x, 3.749, 1.149, 1.077, 1, 2, LIGHT, 0.154, INK)
    for x, w in [(-7.389, 1.898), (-1.797, 3.789)]:
        trim(m, x, 0.072, g - 0.323, w + 0.256, 2.956, IRON, 0.115)
        trim(m, x, 0.114, g - 0.291, w, 2.818, blue, 0.146)
        trim(m, x, 0.148, g - 0.182, 0.063, 2.657, FRAME, 0.154)
        trim(m, x + 0.211, 0.17, g + 1.173, 0.241, 0.061, LIGHT, 0.065)
    board(m, -1.789, 5.093, 3.731, 0.331, FRAME)
    trim(m, -1.765, 0.218, 5.213, 3.051, 0.067, PALE)
    trim(m, 0, 0.238, 5.459, 18.812, 0.137, ICE, 0.269)
    for x in (-9.185, 1.821, 9.13):
        rain(m, x, g, 5.526, PALE)
    m.angles.pop()
    # The EA roof edge leaves a deep fascia on the rack side of the slip.
    frame(m, q[1], q[2])
    for x in (-5.412, -0.319, 4.479):
        strip(m, x, -0.476, g - 0.431, 0.124, 0.12, 3.478, IRON)
        for z in (3.313, 4.113, 4.913):
            strip(m, x, -0.517, z, 0.111, 1.049, 0.126, IRON)
    for i, c in enumerate((LIGHT, RED, ICE)):
        shell(m, -0.68, 3.661 + i * 0.811, c)
    m.angles.pop()


def boat(m, p, q, g):
    h = span(m, p, g, -0.377, 6.694, 0.177, (160, 156, 141), LIGHT, 0, "paint")
    cap(m, h, -0.377, 0, -0.377, 17.091, PALE, 0.147)
    raking(m, h, -4.131, 4.068, -0.377, IRON)
    for y in np.arange(0.477, 16.872, 0.583):
        for x in (-4.053, 4.022):
            cap(m, h, x, y, -0.377, y, PALE, 0.044)
    shutter(m, 0.031, g, 5.266, 2.69, IRON, NEAR, 0.171, 0.35)
    trim(m, 0, 0.197, 5.629, 8.146, 0.102, LIGHT, 0.251)
    w = frame(m, q[2], q[3])
    rib(m, -w / 2 + 0.1, w / 2, g - 0.111, 6.026 - g, PALE)
    trim(m, 0, 0.155, 5.852, w, 0.181, IRON, 0.231)
    for x in (-8.04, 0.12, 8.221):
        rain(m, x, g, 5.916)
    m.angles.pop()


def yard(m, p, q, g):
    h = span(m, p, g, 3.673, 7.724, 0.489, (146, 121, 91), MOSS, 1, "paint")
    cap(m, h, -11.076, 3.673, 11.043, 3.673, TILE, 0.136)
    for x in np.arange(-10.826, 10.953, 0.552):
        cap(m, h, x, 0.119, x, 3.673, TILE, 0.04)
        cap(m, h, x, 3.673, x, 8.721, TILE, 0.04)
    for x in (-10.737, 2.902, 10.732):
        rain(m, x, g, 5.937, INK)
    rib(m, -10.821, 10.975, g + 0.123, 5.679 - g, (128, 106, 83))
    shutter(m, 7.033, g, 5.35, 2.541, (164, 159, 141), NEAR)
    door(m, -2.713, g, GREY)
    trim(m, 0, 0.166, 5.814, 22.274, 0.184, NEAR, 0.201)
    frame(m, q[3], q[0])
    m.poly(
        [(-4.384, -0.071, 5.756), (-0.77, -0.071, 7.688), (4.232, -0.071, 5.352)],
        TILE,
        "paint",
    )
    trim(m, 0, 0.127, g - 0.273, 8.631, 5.675 - g, PALE, 0.156)
    rib(m, -4.178, 4.267, g + 0.073, 5.211 - g, LIGHT)
    m.angles.pop()


def hip(m, p, q, g):
    # Ridge lies south of centre, closer to the lane.
    roof(m, p, g - 0.988, 5.797, BRICK, TILE, "brick")
    A = np.array([-0.173, 2.381, 8.167])
    B = np.array([-0.137, 4.077, 8.157])
    v = [(*x, 5.94) for x in q]
    for i in range(4):
        a, b = v[i], v[i + 1]
        face = ([A, B], [A], [B, A], [B])[i]
        m.poly([a, b, *face], (109 + i * 5, 70 + i * 3, 54), "paint")
        rod(m, a, face[-1], 0.077, BRICK)
        rod(m, a, b, 0.091, INK)
        frame(m, q[i], q[i + 1])
        w = np.linalg.norm(q[i + 1] - q[i])
        trim(m, 0, 0.101, 5.634, w, 0.277, IRON, 0.156)
        trim(m, 0, 0.139, g - 0.211, w, 0.592, SOOT, 0.182, "brick")
        if i in (0, 1):
            door(m, 0.626 if i == 0 else -1.341, g, INK)
            rain(m, -w / 2 + 0.225, g, 5.682, METAL)
        m.angles.pop()
    rod(m, A, B, 0.093, BRICK)
    for x in (1.563, 2.341, 3.057):
        shrub(m, x, 0.648, g - 0.195, 0.657, 1.537)


BUILDERS = {
    "twin": twin,
    "units": units,
    "rowing": rowing,
    "boat": boat,
    "yard": yard,
    "hip": hip,
}


def blockers():
    out = []
    for key, entry in STUDY.items():
        s = entry["design"]
        _, mid, ax = locality(s)

        def post(x, y, r=0.157, mid=mid, ax=ax):
            out.append((*(mid + ax @ np.array([x, y])), r))

        match s["style"]:
            case "hip":
                for x in (1.563, 2.341, 3.057):
                    post(x, -0.648, 0.451)
            case "rowing":
                a, b = (outlines()[key][[1, 2]] - mid) @ ax
                v = (b - a) / np.linalg.norm(b - a)
                for x in np.arange(-7.22, 5.47, 0.321):
                    post(
                        *(0.5 * (a + b) + x * v + 0.574 * np.array([v[1], -v[0]])),
                        0.439,
                    )
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
