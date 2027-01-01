"""St Mary Street at North Front and Clifford Street.

Surveyed wall cutbacks have a corresponding drive mask. Each frame is in metres,
with absolute heights ODN. See northfront.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap, door, shutter
from city_swift import locality
from city_westplots import frame, rod, roof, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/northfront.json").read_bytes())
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


BRONZE = (93, 66, 52)
DRESS = (207, 198, 176)
RENDER = (196, 188, 160)
WHITE = (228, 224, 208)
MOCHA = (103, 58, 47)
LONDON = (162, 87, 62)
CLAY = (147, 64, 48)
ROYAL = (39, 66, 127)
ALUM = (168, 164, 151)
BAY = (49, 64, 67)


def sash(m, x, z, w=1.16, h=1.84, arched=False):
    win(m, x, z, w, h, 1, 2, LIGHT, 0.154, BAY)
    trim(m, x, 0.175, z - 0.105, w + 0.243, 0.108, DRESS, 0.231)
    trim(m, x, 0.148, z + h, w + 0.274, 0.169, DRESS, 0.181)
    if arched:
        m.poly(
            [
                (x - 0.54 * w, -0.154, z + h + 0.127),
                (x + 0.54 * w, -0.154, z + h + 0.127),
                (x, -0.154, z + h + 0.295),
            ],
            DRESS,
            "paint",
        )


def cafe(m, p, q, g):
    # The long return changes height at the end of the main shop.
    roof(
        m,
        slice_plan(p, x1=-1.74),
        g - 0.15,
        lambda x, y: min(16.41 - 0.51 * y, 15.071 + 1.032 * (x + 11.42)),
        MOCHA,
        TILE,
        "brick",
    )
    roof(
        m,
        slice_plan(p, x0=-1.74),
        g - 0.159,
        lambda x, y: 12.79 - 0.468 * y,
        ALUM,
        TILE,
    )
    for a, b in [((-11.42, 2.672), (-11.42, 0.001)), ((-1.74, 2.672), (-11.42, 2.672))]:
        w = frame(m, a, b)
        trim(m, 0, 0.061, 14.578, w, 0.169, SOFT, 0.119)
        trim(m, 0, 0.134, 14.777, w, 0.134, WHITE, 0.271)
        for x in np.linspace(-w / 2 + 0.154, w / 2 - 0.162, round(w / 0.46)):
            trim(m, x, 0.138, 14.418, 0.132, 0.162, ICE, 0.212)
        for z in (8.934, 12.113):
            if w < 3:
                sash(m, -0.093, z, 1.148, 1.714, z < 11)
            else:
                for x in (-3.12, 0.2, 3.068):
                    sash(m, x, z, 1.031, 1.622, z < 11)
        trim(m, 0, 0.105, 8.116, w, 0.743, ROYAL, 0.184)
        sign(
            m,
            "CAFE" if w < 3 else "CAFE AND INTERNET",
            0,
            0.216,
            8.505,
            w - 0.193,
            0.398,
            WHITE,
        )
        if w < 3:
            shutter(m, 0, g - 0.071, w - 0.216, 2.535, ROYAL, INK, 0.164)
            trim(m, 0.373, 0.165, 9.026, 1.134, 0.221, SOFT, 0.132)
            sign(m, "CLIFFORD STREET", 0.373, 0.243, 9.139, 1.076, 0.083, BLACK)
            strip(m, -0.86, -0.524, 9.883, 0.156, 0.883, 0.71, ROYAL)
            trim(m, -0.863, 1.0, 10.014, 0.139, 0.47, RED, 0.052)
        else:
            for x in (-2.33, 2.335):
                shutter(m, x, g - 0.081, 4.433, 2.512, ROYAL, INK, 0.162)
            rod(m, (-4.0, -0.117, g - 0.1), (-4.0, -0.117, 14.628), 0.086, GREEN)
        m.angles.pop()
    frame(m, (11.42, 2.285), (-1.74, 2.285))
    trim(m, 0, 0.068, 5.461, 13.161, 0.569, BLACK, 0.106)
    trim(m, 0, 0.117, 11.458, 13.156, 0.206, DARK, 0.142)
    for x in (-4.981, -2.611, 1.628, 4.808):
        win(m, x, 9.835, 1.387, 0.917, 2, 1, LIGHT, 0.14, DARK)
        win(m, x, 7.035, 1.307, 0.711, 2, 1, LIGHT, 0.14, DARK)
    for x in (-0.415, 3.36):
        door(m, x, g, ICE)
    rod(m, (6.134, -0.261, 5.525), (6.134, -0.261, 11.88), 0.16, IRON)
    rod(m, (6.134, -0.261, 11.836), (7.592, -0.261, 11.963), 0.16, IRON)
    rod(m, (7.592, -0.261, 11.963), (7.592, -0.261, 15.929), 0.163, IRON)
    m.angles.pop()


def bank(m, p, q, g):
    roof(m, p, g - 0.3, 11.243, SOFT, FELT)
    for a, b in [(3, 4), (4, 5), (5, 0)]:
        w = frame(m, q[a], q[b])
        for z, d, h, c in [
            (g - 0.175, 0.064, 0.759, DUST),
            (6.555, 0.091, 0.12, DRESS),
            (9.658, 0.1, 0.125, DRESS),
            (10.123, 0.147, 0.234, WHITE),
            (10.461, 0.225, 0.157, LIGHT),
            (11.122, 0.162, 0.146, DRESS),
        ]:
            trim(m, 0, d, z, w + 0.091, h, c, d + 0.136)
        for x in (-w / 2 + 0.094, w / 2 - 0.094):
            pilaster(m, x, g + 0.249, 10.497, LIGHT, 0.267, 0.177)
        if a == 4:
            win(m, 0, g + 0.127, 1.962, 3.19, 2, 3, ICE, 0.192, NEAR)
            trim(m, 0, 0.254, 9.262, 2.354, 0.163, WHITE, 0.356)
        else:
            for x in [-2.112, 0, 2.111] if a == 3 else [-4.952, -2.236, 0.537, 4.373]:
                win(m, x, 6.732, 1.313, 2.639, 2, 3, ICE, 0.115, NAVY)
                trim(m, x, 0.177, 6.554, 1.622, 0.188, LIGHT, 0.273)
                trim(m, x, 0.156, 9.442, 1.584, 0.127, LIGHT, 0.185)
                for hand in (-1, 1):
                    trim(m, x + 0.74 * hand, 0.132, 6.621, 0.109, 2.901, LIGHT, 0.164)
            if a == 5:
                door(m, 2.347, g, GREY)
                board(m, -6.211, 7.209, 0.857, 0.646, WHITE, 0.187)
                strip(m, -5.995, -0.3, 8.978, 0.109, 0.549, 0.273, INK)
        m.angles.pop()


def north(m, p, q, g):
    # Crossing slopes towards the play street, below the return's third level.
    for left, right in [(-8, -2.1), (-2.1, 3)]:
        roof(
            m,
            slice_plan(p, x0=left, x1=right, y1=4.86),
            g - 0.4,
            lambda x, y: 19.114 - 0.478 * abs(x + 2.1),
            LONDON,
            TILE,
            "brick",
        )
    for left, right in [(-8, -2.01), (-2.01, 3)]:
        roof(
            m,
            slice_plan(p, x0=left, x1=right, y0=4.86),
            g - 0.4,
            lambda x, y: 16.986 - 0.571 * abs(x + 2.01),
            LONDON,
            TILE,
            "brick",
        )
    # At the shop corner the first bay lies on the original party line.
    frame(m, (-2.752, 0), (-0.138, 0))
    for j in range(3):
        z = 10.223 + 2.716 * j
        sash(m, 0, z, 1.136 if j else 1.446, 1.676)
        if not j:
            for x in np.linspace(-0.837, 0.837, 13):
                trim(m, x, 0.327, z - 0.131, 0.041, 0.92, INK, 0.048)
            trim(m, 0, 0.331, z + 0.77, 1.733, 0.064, BLACK, 0.097)
    strip(m, 0, -0.236, 6.12, 2.58, 0.53, 0.442, ASH)
    strip(m, 0, -0.488, 6.236, 2.563, 0.524, 0.182, CONCRETE)
    shutter(m, 0, 6.554, 2.56, 2.656, PALE, NEAR, 0.191)
    board(m, 0, 9.232, 2.58, 0.617, WHITE, 0.197)
    sign(m, "HAIRDRESSING", 0, 0.352, 9.552, 2.462, 0.243, BLUE)
    m.angles.pop()
    frame(m, (-0.138, 0), (-0.138, 4.86))
    for x in (-1.173, 1.181):
        for j in range(3):
            sash(m, x, 10.28 + 2.714 * j, 1.012, 1.662)
    trim(m, 0, 0.164, 18.01, 4.972, 0.177, INK, 0.258)
    trim(m, 0, 0.135, 5.597, 4.781, 0.712, ASH, 0.17)
    trim(m, 0, 0.273, 6.189, 4.797, 0.127, DRESS, 0.321)
    shutter(m, 0, 6.302, 4.674, 3.033, PALE, IRON, 0.183)
    board(m, 0, 9.354, 4.773, 0.421, SOFT, 0.195)
    m.angles.pop()
    frame(m, (-0.765, 4.86), (-0.765, 18.44))
    for i, x in enumerate(np.linspace(-5.365, 5.672, 5)):
        for z in (9.94, 12.616):
            sash(m, x, z, 1.157, 1.619)
        if i % 2:
            level = 5.903 if i == 1 else 5.867
            door(m, x, level, NEAR)
            strip(m, x, -0.241, level - 0.35, 1.267, 0.547, 0.341, ASH)
    trim(m, 0, 0.141, 15.834, 13.723, 0.116, BRONZE, 0.182)
    m.angles.pop()


def music(m, p, q, g):
    # The railway cutting makes the rear terrain datum lower than the street.
    # St Mary Street crosses the railway at this address. The 8 m
    # terrain lattice represents the cutting instead of the overbridge.
    # span x -3.93..3.93 at ODN 6.52, no footings over either track.
    roof(m, p, 6.776, 10.764, MOCHA, FELT, "brick")
    strip(m, 0, 1.98, 6.519, 7.862, 7.392, 0.261, ASH)
    # Thin southern abutment just outside the face. A steel head
    # beam picks up the deck clear of the two track centrelines.
    strip(m, -4.105, 2.814, 3.712, 0.247, 5.662, 2.676, MOCHA)
    strip(m, -3.994, 1.996, 6.361, 0.419, 7.466, 0.158, INK)
    strip(m, -4.113, 2.812, 6.124, 0.295, 5.684, 0.201, ASH)
    # One abutment at the north end and a projecting pavement towards
    # the gallery. Bins sit on this surface, not at track level.
    strip(m, 3.53, 1.97, 2.28, 0.785, 7.398, 4.336, MOCHA)
    strip(m, 0.024, -0.868, 6.752, 7.916, 1.696, 0.06, CONCRETE)
    for y in (-1.598, 5.512):
        strip(m, 0, y, 6.392, 7.899, 0.187, 0.315, INK)
        for x in np.arange(-3.81, 3.937, 0.343):
            strip(m, x, y - 0.101, 6.415, 0.043, 0.031, 0.262, IRON)
    # Protect the open edge alongside the independent bridge approach.
    # Keep the adjoining return open onto the northern footway.
    for x in np.arange(-3.891, 3.95, 0.159):
        strip(m, x, -1.621, 6.804, 0.033, 0.033, 1.008, INK)
    for z in (6.954, 7.781):
        strip(m, 0, -1.621, z, 7.904, 0.051, 0.057, BLACK)
    for y in np.arange(-1.608, -0.06, 0.145):
        strip(m, -3.895, y, 6.801, 0.037, 0.04, 1.01, INK)
    strip(m, -3.895, -0.814, 7.781, 0.052, 1.655, 0.057, BLACK)
    strip(m, 0.517, -0.229, 6.809, 1.144, 0.476, 0.052, DRESS)
    trim(m, 0, 0.053, 6.846, 7.864, 3.814, SOFT, 0.121)
    board(m, 0, 9.764, 7.84, 0.878, BLACK, 0.137)
    sign(m, "100B", -3.018, 0.263, 10.085, 0.732, 0.168, ALUM)
    sign(m, "B E A U T Y", 0.48, 0.263, 10.155, 2.469, 0.298, LIGHT)
    trim(m, 0, 0.154, 10.574, 7.891, 0.153, INK, 0.23)
    for x, w in ((-1.738, 3.373), (2.17, 2.291)):
        win(m, x, 7.607, w, 1.774, 2, 1, PALE, 0.159, DUST)
        for i in np.arange(-w * 0.5, w * 0.5, 0.113):
            trim(m, x + i, 0.227, 7.573, 0.018, 1.832, PALE, 0.021)
        for i in np.arange(7.632, 9.41, 0.147):
            trim(m, x, 0.235, i, w, 0.018, IRON, 0.026)
    win(m, 0.515, 6.863, 0.992, 2.478, 1, 4, PALE, 0.177, NAVY)
    frame(m, q[1], q[2])
    board(m, 0, 9.173, 3.983, 1.005, RED, 0.116)
    sign(m, "MUSIC CITY", 0, 0.224, 9.673, 3.486, 0.487, WHITE)
    trim(m, 0.682, 0.111, 7.184, 1.128, 0.928, BLACK, 0.119)
    for j in range(8):
        trim(m, 0.682, 0.162, 7.271 + j * 0.102, 1.11, 0.039, NEAR, 0.091)
    m.angles.pop()


def crest(m, x, z, r):
    for a in np.arange(8):
        l = math.pi * a / 8
        h = math.pi * (a + 1) / 8
        rod(
            m,
            (x + r * math.cos(l), -0.239, z + r * 0.82 * math.sin(l)),
            (x + r * math.cos(h), -0.239, z + r * 0.82 * math.sin(h)),
            0.084,
            WHITE,
        )


def swag(m, x, z):
    for j in range(6):
        t = math.pi * j / 6
        u = math.pi * (j + 1) / 6
        rod(
            m,
            (x - 0.527 * math.cos(t), -0.14, z - 0.164 * math.sin(t)),
            (x - 0.527 * math.cos(u), -0.14, z - 0.164 * math.sin(u)),
            0.029,
            WHITE,
        )
    for side in (-1, 1):
        trim(m, x + side * 0.562, 0.178, z - 0.051, 0.093, 0.129, LIGHT, 0.116)


def gallery_bay(m, x, low, high):
    sash(m, x, 11.36, 1.066, 1.974)
    swag(m, x, 10.985)
    if high:
        trim(m, x, 0.273, 9.027, 1.472, 0.162, WHITE, 0.402)
        win(m, x, 7.581, 1.037, 1.425, 1, 2, WHITE, 0.115, NEAR)
    else:
        trim(m, x, 0.124, 7.118, 1.069, 1.754, DRESS, 0.174)
        trim(m, x, 0.267, 8.909, 1.382, 0.14, LIGHT, 0.349)
    if low:
        for d in np.linspace(-0.607, 0.607, 11):
            trim(m, x + d, 0.26, 7.131, 0.025, 0.916, INK, 0.046)
        trim(m, x, 0.268, 7.977, 1.261, 0.047, INK, 0.06)


def gallery(m, p, q, g):
    # The broad front has three chord faces and a flared eave. Keep a low
    # solid plinth under the curve so that the original street edge stays.
    def arc(t, r, z):
        return (-0.04 + r * math.cos(t), 4.055 + r * math.sin(t), z)

    roof(m, p, 2.489, 7.043, INK, NEAR)
    # Local continuation of the 100B slab, meeting the street at the
    # north end. A rail guards the remaining drop over the cutting.
    roof(
        m,
        sh.box(-3.925, -1.716, 3.55, 0.022),
        2.59,
        lambda x, y: 6.812 + 0.024 * (x + 3.925),
        ASH,
        CONCRETE,
    )
    for x in np.arange(-3.94, 1.655, 0.159):
        strip(m, x, -1.621, 6.809 + 0.024 * (x + 3.925), 0.033, 0.033, 1.01, INK)
    for z in (6.954, 7.781):
        rod(m, (-3.94, -1.621, z), (1.615, -1.621, z + 0.133), 0.051, BLACK)
    for left, right in [(-5, 1.118), (1.118, 10)]:
        roof(
            m,
            slice_plan(p, x0=left, x1=right, y0=4.448),
            7.016,
            lambda x, y: 18.562 - 0.842 * abs(x - 1.118),
            RENDER,
            TILE,
        )
    arc_angles = np.linspace(-1.775, 0.031, 4)
    front = [
        (-3.916, 0),
        *[arc(t, 4.08, 0)[:2] for t in arc_angles],
        (5.486, 4.448),
        (-3.916, 4.448),
    ]
    roof(m, sh.Polygon(front), 7.009, 14.265, RENDER, FELT)
    for j in range(3):
        a = front[j + 1]
        b = front[j + 2]
        w = frame(m, a, b)
        for z, d, h, c in [
            (7.021, 0.08, 0.267, INK),
            (9.642, 0.106, 0.072, SOFT),
            (9.878, 0.212, 0.158, WHITE),
            (10.088, 0.132, 0.085, LIGHT),
            (13.91, 0.21, 0.168, WHITE),
            (14.117, 0.267, 0.201, DRESS),
        ]:
            trim(m, 0, d, z, w + 0.136, h, c, d + 0.166)
        gallery_bay(m, 0, j == 0, j != 1)
        for hand in (-1, 1):
            x = 0.466 * w * hand
            trim(m, x, 0.133, 7.185, 0.162, 6.807, SOFT, 0.156)
            for z in [9.566, 13.47]:
                trim(m, x, 0.18, z, 0.257, 0.406, SOFT, 0.207)
                trim(m, x, 0.254, z + 0.287, 0.329, 0.113, WHITE, 0.242)
        if not j:
            board(m, -0.837, 7.189, 1.057, 0.274, WHITE, 0.231)
            sign(m, "ST MARY STREET", -0.837, 0.319, 7.322, 1.023, 0.104, INK)
        m.angles.pop()
    # Cap courses, cast-metal neck and a pair of scrolled finial arms.
    grad = [
        (4.466, 14.227),
        (4.454, 14.386),
        (3.955, 14.562),
        (2.784, 15.478),
        (1.372, 16.873),
        (0.314, 18.206),
        (0.116, 18.904),
    ]
    for j in range(32):
        a = math.tau * j / 32
        b = math.tau * (j + 1) / 32
        for idx, (r, z) in enumerate(grad[:-1]):
            u, v = grad[idx + 1]
            m.poly(
                [arc(a, r, z), arc(b, r, z), arc(b, u, v), arc(a, u, v)],
                INK if idx in (0, 5) else TILE,
                "paint",
            )
        for r, z in [(4.447, 14.351), (2.783, 15.473), (1.368, 16.88)]:
            rod(m, arc(a, r, z), arc(b, r, z), 0.044, BRONZE)
    rod(m, (-0.04, 4.055, 18.321), (-0.04, 4.055, 19.816), 0.046, INK)
    for hand in (-1, 1):
        rod(
            m, (-0.04, 4.055, 19.253), (-0.04 + hand * 0.323, 4.055, 19.116), 0.031, INK
        )
        for j in range(8):
            a = math.tau * j / 8
            b = math.tau * (j + 1) / 8
            rod(
                m,
                (
                    -0.04 + hand * (0.241 + 0.154 * math.cos(a)),
                    4.055,
                    19.015 + 0.151 * math.sin(a),
                ),
                (
                    -0.04 + hand * (0.241 + 0.154 * math.cos(b)),
                    4.055,
                    19.015 + 0.151 * math.sin(b),
                ),
                0.019,
                INK,
            )
    # Bay above the former gallery and paired dormer on the bridge side.
    for side in (1, -1):
        frame(m, (5.486, 4.448), q[7]) if side > 0 else frame(
            m, (-3.916, 13.03), (-3.916, 1.11)
        )
        span = 9.712 if side > 0 else 11.93
        base = RENDER if side > 0 else CLAY
        trim(
            m,
            0,
            0.061,
            7.031,
            span,
            7.27,
            base,
            0.108,
            "brick" if side < 0 else "paint",
        )
        for z in (10.032, 14.174):
            trim(m, 0, 0.164, z, span + 0.063, 0.157, WHITE, 0.238)
        if side > 0:
            for x in [-3.948, -2.285, -0.615, 2.128, 3.748]:
                gallery_bay(m, x, x < 0, x < 0)
            pilaster(m, 0.819, 7.013, 15.181, DRESS, 0.531, 0.335)
        else:
            for x in [-3.623, -1.015, 1.457, 3.722]:
                sash(m, x, 11.864, 1.119, 1.618)
        x = -1.999 * side
        half = 2.974
        m.poly(
            [(x - half, -0.094, 14.26), (x + half, -0.094, 14.26), (x, -0.094, 18.263)],
            base,
            "brick" if side < 0 else "paint",
        )
        for hand in [-1, 1]:
            u = x + hand * half
            m.poly(
                [
                    (u, -0.153, 14.268),
                    (x, -0.153, 18.294),
                    (x, 4.585, 18.294),
                    (u, 4.585, 14.268),
                ],
                TILE,
                "paint",
            )
            rod(m, (u, -0.181, 14.268), (x, -0.181, 18.311), 0.096, LIGHT)
        win(m, x, 14.532, 1.695, 1.026, 5, 1, LIGHT, 0.137, NAVY)
        crest(m, x, 15.484, 0.906)
        for j in range(12):
            t = j * math.pi / 12
            u = (j + 1) * math.pi / 12
            m.poly(
                [
                    (x, -0.149, 15.511),
                    (x + 0.858 * math.cos(t), -0.149, 15.511 + 0.677 * math.sin(t)),
                    (x + 0.858 * math.cos(u), -0.149, 15.511 + 0.677 * math.sin(u)),
                ],
                BAY,
                "glass",
            )
        x = 3.013 * side
        strip(m, x, 0.761, 14.161, 2.165, 1.883, 1.533, base)
        win(m, x, 14.37, 1.781, 1.172, 3, 1, WHITE, 0.256, NAVY)
        m.poly(
            [
                (x - 1.112, -0.185, 15.648),
                (x + 1.112, -0.185, 15.648),
                (x, -0.185, 16.795),
            ],
            base,
            "paint",
        )
        for hand in (-1, 1):
            m.poly(
                [
                    (x + hand * 1.127, -0.212, 15.699),
                    (x, -0.212, 16.857),
                    (x, 3.0, 16.857),
                    (x + hand * 1.127, 3.0, 15.699),
                ],
                TILE,
                "paint",
            )
        m.angles.pop()
    for x, y, c in [
        (-3.376, 4.391, CLAY),
        (4.641, 10.44, SOFT),
        (-2.918, 12.54, DRESS),
    ]:
        strip(m, x, y, 13.94, 0.944, 1.417, 4.886, c)
        for z in [17.492, 18.183, 18.779]:
            strip(m, x, y, z, 1.027, 1.473, 0.141, LIGHT)
        for s in (-0.497, 0, 0.497):
            rod(m, (x, y + s, 18.84), (x, y + s, 19.413), 0.143, CLAY)
    # The rail is inset beside the bridge footway. Refuse bins close to
    # the front wall sit outside the doorway, below the blocked opening.
    for y in np.arange(4.526, 13.86, 0.182):
        strip(m, 6.863, y, 6.796, 0.035, 0.035, 1.298, BLACK)
    strip(m, 6.863, 9.249, 8.068, 0.061, 9.575, 0.058, INK)
    for x in (-2.886, -2.201):
        strip(m, x, -0.381, 6.827, 0.605, 0.736, 1.226, GREEN)
        strip(m, x, -0.381, 8.027, 0.645, 0.777, 0.12, BLACK)
        strip(m, x, -0.764, 7.448, 0.256, 0.037, 0.172, LIGHT)


BUILDERS = {
    "gallery": gallery,
    "music": music,
    "north": north,
    "bank": bank,
    "cafe": cafe,
}


def blockers():
    out = []
    for entry in STUDY.values():
        s = entry["design"]
        if s["style"] == "music":
            _, mid, ax = locality(s)
            # Footway only. The road and both railway centrelines keep
            # their original masks.
            for x in np.arange(-3.798, 11.505, 0.305):
                for y in (-1.679, -1.29, -0.917, -0.502, -0.103):
                    out.append((*(mid + ax @ np.array([x, y])), 0.371))
            for y in np.arange(-1.216, 5.288, 0.253):
                out.append((*(mid + ax @ np.array([-4.13, y])), 0.365))
        if s["style"] != "gallery":
            continue
        _, mid, ax = locality(s)
        for y in np.arange(4.526, 13.86, 0.192):
            out.append((*(mid + ax @ np.array([6.863, y])), 0.123))
        for x in (-2.886, -2.201):
            out.append((*(mid + ax @ np.array([x, -0.381])), 0.389))
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    plan = sh.Polygon(q)
    if "solid_ring" in STUDY[key]:
        actual = sh.Polygon(((np.array(STUDY[key]["solid_ring"]) - mid) @ ax).round(3))
        # Surveyed strip of public footway around the outside of the walls.
        if s["style"] == "cafe":
            strip(m, 0, 3.57, 5.234, 22.84, 2.585, 0.272, CONCRETE)
        else:
            # Sampled terrain at the lane-side wall and the kerb. Low
            # tapered paving leaves the sloping carriageway clear.
            for x0, x1, levels in [
                (-0.14, 1.452, [(0, 6.17, 5.9), (2, 5.98, 5.737), (4.86, 5.817, 5.49)]),
                (
                    -0.775,
                    0.717,
                    [
                        (4.86, 5.948, 5.638),
                        (8, 5.807, 5.496),
                        (11, 5.723, 5.311),
                        (15, 5.695, 5.314),
                        (18.44, 5.521, 5.12),
                    ],
                ),
            ]:
                for (y0, a, b), (y1, c, d) in pairwise(levels):

                    def level(x, y, x0=x0, x1=x1, y0=y0, y1=y1, a=a, b=b, c=c, d=d):
                        t = (y - y0) / (y1 - y0)
                        u = (x - x0) / (x1 - x0)
                        return (
                            0.115 + (1 - t) * (a + (b - a) * u) + t * (c + (d - c) * u)
                        )

                    roof(m, sh.box(x0, y0, x1, y1), 4.79, level, ASH, CONCRETE)
        plan = actual
    BUILDERS[s["style"]](m, plan, q, s["ground"])
    m.angles.pop()
