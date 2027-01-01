"""New Road blocks above the railway cutting.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See newroad.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import cap, door, rain
from city_swift import locality
from city_westplots import frame, rod, roof, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/newroad.json").read_bytes())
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


def tower(m, p, q, g):
    # Nine residential storeys above the split-level entrance and parking.
    edge = 10.853
    roof(m, p, edge, 37.269, REDWALL, FELT, "brick")
    roof(m, slice_plan(p, x1=5.813), 5.735, 10.889, (140, 68, 53), DARK, "brick")
    for x in (6.254, 9.479, 13.027):
        for y in (0.422, 5.113, 10.364):
            strip(m, x, y, 5.748, 0.341, 0.427, 5.227, CONCRETE)
            strip(m, x, y, 10.318, 0.517, 0.63, 0.562, ASH)
    strip(m, 9.563, 5.412, 6.426, 7.541, 10.951, 0.183, GREY)
    for x in (6.127, 9.312, 12.972):
        strip(m, x, 5.411, 10.434, 0.329, 10.898, 0.529, ASH)
    # Glazed western lobby and low projecting weather hood.
    row(m, -5.594, 8.268, 5.661, 2.013, 6)
    door(m, -9.688, 7.948, INK)
    trim(m, -6.96, 0.889, 10.394, 7.992, 0.272, LIGHT, 0.973)
    for i, j in [(0, 3), (3, 4), (4, 7), (7, 0)]:
        width = frame(m, q[i], q[j])
        for level in range(9):
            z = edge + 2.821 * level
            trim(m, 0, 0.085, z + 0.111, width, 0.243, ASH, 0.132)
            trim(m, 0, 0.12, z + 2.562, width, 0.194, CONCRETE, 0.149)
            if width < 14:
                continue
            # Deep alternate panes carry white frames around a dark low spandrel.
            for idx in range(6):
                x = (idx - 2.5) * 4.394
                hand = 1 if idx % 2 == 0 else -1
                win(
                    m,
                    x - 0.826 * hand,
                    z + 1.067,
                    2.218,
                    1.236,
                    2,
                    1,
                    ICE,
                    0.137,
                    (99, 125, 136),
                )
                win(
                    m,
                    x + 1.162 * hand,
                    z + 1.066,
                    1.632,
                    1.237,
                    2,
                    1,
                    ICE,
                    0.14,
                    (80, 105, 117),
                )
                trim(m, x, 0.159, z + 2.331, 4.155, 0.212, ICE, 0.217)
                trim(m, x + 1.162 * hand, 0.144, z + 0.416, 1.756, 0.661, ICE, 0.181)
                trim(
                    m,
                    x + 1.162 * hand,
                    0.169,
                    z + 0.52,
                    1.571,
                    0.376,
                    (117, 126, 129),
                    0.095,
                )
                trim(
                    m, x + 1.162 * hand, 0.19, z + 0.371, 1.813, 0.064, CONCRETE, 0.196
                )
                for t in (-1.981, 0.304, 2.004):
                    trim(m, x + t * hand, 0.172, z + 1.032, 0.099, 1.342, ICE, 0.16)
        trim(m, 0, 0.093, 36.551, width, 0.917, REDWALL, 0.164, "brick")
        trim(m, 0, 0.154, 37.398, width, 0.131, PALE, 0.237)
        if i == 4:
            for x in (-5.517, -2.896, 0.122):
                row(m, x, 8.114, 2.063, 1.798, 2)
            for x in np.arange(-12.319, -2.71, 2.491):
                strip(m, x, -2.933, 6.996, 0.087, 5.026, 0.029, LIGHT)
        m.angles.pop()
    # Central rounded plant enclosure. Slightly lower square equipment run.
    plant = sh.Point(-0.296, 5.515).buffer(2.924, quad_segs=10)
    roof(m, plant, 37.167, 41.418, LIGHT, PALE)
    roof(
        m,
        sh.Point(-0.296, 5.515).buffer(3.023, quad_segs=10),
        41.351,
        41.511,
        IRON,
        LIGHT,
    )
    strip(m, 3.818, 5.963, 37.148, 3.212, 4.404, 2.903, IRON)
    strip(m, 3.818, 5.963, 39.979, 3.417, 4.561, 0.21, DUST)
    for x in (3.468, 4.887):
        for z in np.arange(37.913, 39.438, 0.177):
            strip(m, x, 3.716, z, 1.242, 0.092, 0.042, DARK)


def sash(m, x, z, w, h, c):
    trim(m, x, 0.123, z + h + 0.072, w + 0.245, 0.185, DARK, 0.166, "brick")
    win(m, x, z, w, h, 1, 2, ICE, 0.199, (57, 70, 78))
    trim(m, x, 0.278, z - 0.153, w + 0.242, 0.144, c, 0.302)


def entry(m, x, g, idx):
    dark = RED if idx in (1, 3, 5) else INK
    trim(m, x, 0.144, g - 0.177, 1.54, 2.626, DARK, 0.18)
    trim(m, x, 0.182, g - 0.046, 1.309, 2.461, dark, 0.194)
    for v in (-0.801, 0.801):
        pilaster(m, x + v, g, g + 2.421, ICE, 0.122, 0.271)
    trim(m, x, 0.334, g + 2.393, 1.969, 0.194, ICE, 0.345)
    m.poly(
        [
            (x - 1.021, -0.303, g + 2.563),
            (x + 1.021, -0.303, g + 2.563),
            (x, -0.303, g + 3.118),
        ],
        LIGHT,
        "paint",
    )
    for u in (-1.027, 1.027):
        rod(m, (x + u, -0.303, g + 2.553), (x, -0.303, g + 3.121), 0.084, ICE)
        rod(m, (x + u, -0.121, g + 2.562), (x, -0.121, g + 3.142), 0.103, NEAR)
    sign(m, str(idx), x, 0.213, g + 1.762, 0.176, 0.218, GOLD)
    trim(m, x, 0.227, g + 0.948, 0.377, 0.087, GOLD, 0.099)
    trim(m, x + 0.463, 0.241, g + 0.965, 0.118, 0.177, GOLD, 0.089)


def rowhouses(m, p, q, g):
    # The north pavement is 2.6 m above the rear yard. The lower floor
    # opens onto the railway side only.
    pitch = 54.64 / 7
    roof(m, p, 5.573, 18.547, GREYBRICK, TILE, "brick")
    hipform(m, -27.486, 27.466, -0.208, 13.76, 7.229, 18.544, 22.341)
    for i, j, rear in ((0, 1, False), (2, 3, True)):
        frame(m, q[i], q[j])
        for idx in range(7):
            x = (idx - 3) * pitch
            gable = idx in (0, 3, 6)
            hand = 1 if idx % 2 == 1 else -1
            wall = (
                (157, 77, 54)
                if gable
                else ((114, 94, 76) if idx in (1, 5) else (122, 99, 79))
            )
            col = DARK if gable else (74, 60, 58)
            z = 5.736 if rear else 7.973
            trim(m, x, 0.075, z, pitch - 0.008, 18.593 - z, wall, 0.128, "brick")
            if gable:
                # The gable roofs intersect the shallower slope. Let the rafters run
                # under the main ridge so the joins do not leave a slit.
                m.poly(
                    [
                        (x - pitch / 2, -0.076, 18.499),
                        (x + pitch / 2, -0.076, 18.499),
                        (x, -0.076, 21.157),
                    ],
                    wall,
                    "brick",
                )
                for s in (-1, 1):
                    u = x + s * (pitch * 0.5 + 0.083)
                    pts = [
                        (x, -0.247, 21.186),
                        (x, 6.608, 21.186),
                        (u, 6.608, 18.528),
                        (u, -0.247, 18.528),
                    ]
                    m.poly(pts if s == -1 else pts[::-1], SLATE, "paint")
                    rod(m, (x, -0.194, 21.152), (u, -0.194, 18.526), 0.142, INK)
                rod(m, (x, -0.242, 21.199), (x, 6.619, 21.199), 0.088, TILE)
                trim(m, x, 0.152, 18.317, pitch, 0.205, col, 0.183)
                rod(m, (x, -0.063, 19.309), (x, -0.151, 19.309), 0.231, SOOT, 14)
                rod(m, (x, -0.149, 19.309), (x, -0.174, 19.309), 0.154, GREYBRICK, 14)
            else:
                trim(m, x, 0.253, 18.375, pitch, 0.194, INK, 0.311)
            for z in (9.486, 12.449, 15.408):
                trim(m, x, 0.114, z, pitch, 0.17, col, 0.141, "brick")
            trim(m, x, 0.128, 8.89, pitch, 0.249, col, 0.156, "brick")
            for z in (
                (6.896, 10.008, 13.129, 16.221) if rear else (9.739, 12.882, 16.056)
            ):
                for k in (-1, 0, 1):
                    u = x + k * 2.322
                    if not rear and z < 10 and k == hand:
                        entry(m, u, 8.719, 7 - idx)
                    else:
                        sash(
                            m,
                            u,
                            z,
                            1.203,
                            1.51 if z > 14 else 1.61,
                            SLATE if not rear else DARK,
                        )
            if idx > 0:
                rain(m, x - pitch * 0.5, 6.177 if rear else 8.746, 18.327, INK)
            if not rear:
                for side in (-1, 1):
                    v = x + hand * 2.322 + side * 1.287
                    strip(m, v, -0.62, 8.369, 0.114, 0.114, 1.301, INK)
                    strip(m, v, -0.62, 9.572, 0.129, 0.129, 0.086, GOLD)
                start, end = (
                    (x - pitch / 2 + 0.14, x + 0.964)
                    if hand > 0
                    else (x - 0.964, x + pitch / 2 - 0.14)
                )
                for y in np.arange(start, end, 0.261):
                    strip(m, y, -0.424, 8.503, 0.037, 0.037, 0.972, INK)
                strip(
                    m, (start + end) / 2, -0.424, 9.384, end - start, 0.09, 0.091, INK
                )
        m.angles.pop()
    for i in (1, 3):
        w = frame(m, q[i], q[i + 1])
        trim(m, 0, 0.077, 5.733, w, 12.877, BRICK, 0.119, "brick")
        for z in (8.91, 12.451, 15.416, 18.404):
            trim(m, 0, 0.181, z, w, 0.163, SOOT, 0.243)
        m.angles.pop()
    for x in (-10.283, -6.796):
        strip(m, x, 9.746, 20.161, 2.57, 2.469, 1.613, IRON)
        strip(m, x, 9.746, 21.755, 2.738, 2.53, 0.143, PALE)
        for y in np.arange(20.612, 21.646, 0.162):
            strip(m, x, 10.997, y, 2.331, 0.126, 0.047, DARK)


BUILDERS = {"row": rowhouses, "tower": tower}


def blockers():
    out = []
    for entry in STUDY.values():
        s = entry["design"]
        if s["style"] != "row":
            continue
        _, mid, ax = locality(s)
        for idx in range(7):
            x = (idx - 3) * 54.64 / 7
            hand = 1 if idx % 2 == 1 else -1
            for side in (-1, 1):
                v = x + hand * 2.322 + side * 1.287
                out.append((*(mid + ax @ np.array([v, -0.62])), 0.147))
            for u in np.arange(-3.699, 0.999, 0.262):
                out.append((*(mid + ax @ np.array([x + u * hand, -0.424])), 0.158))
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
