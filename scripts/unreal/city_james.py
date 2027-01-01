"""Coleman Street and the James Street estate.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See james.json for reference views and limitations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap, door
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, sign, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/james.json").read_bytes())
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


BRONZE = (85, 57, 48)
YELLOW = (185, 159, 113)
SAND = (174, 122, 78)
CREASE = (137, 67, 47)
CAP = (134, 120, 103)
BARK = (74, 57, 53)
ASHGREY = (130, 143, 147)
JBLUE = (45, 100, 169)
JADE = (38, 88, 65)


def glazing(m, x, z, w=2, h=1.224, n=2, d=0.153):
    win(m, x, z, w, h, n, 1, ICE, d, NAVY)
    trim(m, x, d + 0.057, z - 0.093, w + 0.09, 0.083, LIGHT, 0.178)


def plaque(m, x, z, w=1.37):
    board(m, x, z, w, 0.305, ICE, 0.146)
    sign(m, "JAMES STREET", x, 0.24, z + 0.151, w - 0.072, 0.114, INK)


def foul(m, x, g, h, d=0.13):
    rod(m, (x, -d, g - 0.116), (x, -d, g + h), 0.061, BRONZE)
    for z in np.arange(g + 0.74, g + h, 0.971):
        trim(m, x, d + 0.021, z, 0.159, 0.057, IRON, 0.203)


def court(m, p, q, g):
    w, h = p.bounds[2] - p.bounds[0], p.bounds[3]
    short = w < 20
    ridge = 4.009 if short else 4.306
    for a, b in [(-1, ridge), (ridge, h + 1)]:
        roof(
            m,
            slice_plan(p, -25, a, 25, b),
            g - 0.253,
            lambda _, y: 12.047 - 0.593 * abs(y - ridge),
            SAND,
            TILE,
            "brick",
        )
    rod(m, (-w / 2, ridge, 12.067), (w / 2, ridge, 12.067), 0.082, CAP)
    n = 3 if short else 6
    for a, b in ((0, 1), (2, 3)):
        w = frame(m, q[a], q[b])
        t = w / n
        trim(m, 0, 0.043, 6.284, w, 0.188, CREASE, 0.075, "brick")
        trim(m, 0, 0.071, 7.035, w, 1.942, LIGHT, 0.12)
        trim(m, 0, 0.164, 7.043, w, 0.123, BRONZE, 0.191)
        trim(m, 0, 0.182, 9.171, w, 0.133, BARK, 0.276)
        for i in range(n):
            x = (i + 0.5) * t - w / 2
            s = 1 if i % 2 == 0 else -1
            cx = x + s * 0.978
            for offset in (-1.264, 1.036):
                win(m, x + offset, 7.334, 1.274, 1.521, 2, 1, BRONZE, 0.177, NAVY)
            strip(m, x + t / 2, -0.141, 7.096, 0.132, 0.23, 2.079, BRONZE)
            win(m, x - s * 0.97, g + 0.682, 1.89, 1.46, 2, 2, BRONZE, 0.157, DARK)
            door(m, cx, g - 0.061, BRONZE)
            if a == 0:
                for u in (-1, 1):
                    v = cx + u * 1.09
                    strip(m, v, -0.989, g - 0.183, 0.098, 0.106, 2.439, BRONZE)
                    rod(m, (v, -0.036, g + 2.852), (v, -1.31, g + 2.179), 0.068, BRONZE)
                for u in np.arange(-1.023, 1.076, 0.237):
                    rod(
                        m,
                        (cx + u, -0.036, g + 2.893),
                        (cx + u, -1.323, g + 2.228),
                        0.127,
                        CAP,
                        5,
                    )
                strip(m, cx, -1.267, g + 2.145, 2.375, 0.134, 0.152, BARK)
                if i in (0, n - 1):
                    strip(
                        m, x - s * 0.972, -0.681, g - 0.128, 2.15, 0.706, 0.395, CREASE
                    )
                    for j in (-0.77, 0, 0.77):
                        shrub(m, x - s * 0.972 + j, 0.683, g + 0.232, 0.498, 0.907)
                else:
                    strip(
                        m, x - s * 1.362, -0.479, g - 0.165, 0.591, 0.591, 1.169, JADE
                    )
                    strip(m, x - s * 1.362, -0.479, g + 0.994, 0.665, 0.657, 0.091, INK)
            if i % 2 == 1:
                foul(m, x - t / 2, g, 4.724, 0.221)
        m.angles.pop()
    for a, b in ((3, 0), (1, 2)):
        length = frame(m, q[a], q[b])
        trim(m, 0, 0.033, 6.28, length, 0.201, CREASE, 0.058, "brick")
        if short:
            m.poly(
                [
                    (-0.474, -0.035, 10.173),
                    (0, -0.035, 9.768),
                    (0.474, -0.035, 10.173),
                    (0, -0.035, 10.578),
                ],
                CREASE,
                "brick",
            )
            if a == 3:
                trim(m, length * 0.38, 0.094, 6.605, 1.072, 0.304, LIGHT, 0.111)
                trim(m, length * 0.406, 0.093, 8.872, 0.69, 0.215, LIGHT, 0.122)
        else:
            win(m, -1.683, 7.537, 1.59, 1.094, 2, 1, LIGHT, 0.133, DARK)
            trim(m, -1.683, 0.111, 7.41, 1.76, 0.098, LIGHT, 0.179)
        m.angles.pop()


def garages(m, p, q, g):
    flat = p.bounds[2] > 8.5
    if flat:
        roof(m, p, g - 0.284, 7.21, YELLOW, TILE, "brick")
    else:
        ridge = 2.1
        for a, b in [(-1, ridge), (ridge, 8)]:
            roof(
                m,
                slice_plan(p, -12, a, 13, b),
                g - 0.212,
                lambda _, y: 8.227 - 0.557 * abs(y - ridge),
                SAND,
                SLATE,
                "brick",
            )
        rod(m, (p.bounds[0], ridge, 8.242), (p.bounds[2], ridge, 8.242), 0.062, CAP)
    i, j = (0, 1) if flat or p.bounds[2] < 6 else (3, 0)
    w = frame(m, q[i], q[j])
    n = 6 if w > 12 else 4
    trim(m, 0, 0.156, g + 2.357, w, 0.103, NEAR, 0.192)
    for a in range(n):
        x = (a + 0.5) * w / n - w / 2
        board(m, x, g - 0.113, w / n - 0.274, 2.381, INK, 0.061)
        trim(m, x, 0.131, g - 0.055, w / n - 0.383, 2.21, PALE if flat else GREY, 0.108)
        trim(m, x, 0.166, g + 1.138, 0.31, 0.053, BLACK, 0.133)
        for z in (g + 0.521, g + 1.61):
            trim(m, x, 0.146, z, w / n - 0.39, 0.045, IRON, 0.052)
    for s in (-1, 1):
        foul(m, s * (w / 2 - 0.115), g, 2.411)
    m.angles.pop()


def dark(m, p, q, g):
    roof(m, p, g - 0.182, 15.11, YELLOW, NEAR, "brick")
    for a, b in [(0, 1), (4, 5), (10, 11), (12, 13)]:
        w = frame(m, q[a], q[b])
        units = round(w / 7.41)
        trim(m, 0, 0.059, g + 0.754, w, 9.785, BARK, 0.086, "paint")
        trim(m, 0, 0.139, 14.855, w, 0.194, SOOT, 0.191)
        for i in range(units):
            x = (i + 0.5) * w / units - w / 2
            step = w / units
            for j in range(4):
                z = g + 0.857 + 2.598 * j
                glazing(m, x + 0.028, z, step * 0.674, 1.263, 5)
                for s in (-1, 1):
                    glazing(m, x + s * step * 0.418, z + 0.342, step * 0.171, 0.918, 2)
            if i > 0:
                strip(m, x - step * 0.5, -0.146, g - 0.071, 0.116, 0.239, 10.784, SOOT)
        m.angles.pop()
    for a, b in [(5, 6), (9, 10), (13, 0)]:
        w = frame(m, q[a], q[b])
        trim(m, 0, 0.074, 14.91, w, 0.167, INK)
        strip(m, w * 0.215, -0.093, g - 0.122, 0.317, 0.183, 10.967, SAND)
        for x in np.arange(-w * 0.41, w * 0.41, 0.83):
            shrub(m, x, 0.981, g + 0.061, 0.544, 0.949)
        m.angles.pop()
    frame(m, q[2], q[3])
    for j in range(1, 4):
        glazing(m, 0, g + 1.129 + j * 2.598, 3.711, 1.16, 4)
    door(m, 0, g - 0.038, JADE)
    m.angles.pop()


def galleries(m, p, q, g):
    roof(m, slice_plan(p, -23, -9, 17, -0.059), g - 0.216, 14.96, BUFF, TILE, "brick")
    roof(
        m, slice_plan(p, -23, -0.059, 17, 12), g - 0.222, 17.503, YELLOW, NEAR, "brick"
    )
    # Two upper blue strips, one lower access strip and stair return.
    trim(m, 0, 0.149, 17.234, 27.353, 0.176, GREY, 0.19)
    for i in range(6):
        x = (i - 2.5) * 4.563
        for j in (2, 4):
            z = g + 0.818 + j * 2.548
            glazing(m, x - 0.67, z, 1.772, 1.071)
            glazing(m, x + 1.192, z + 0.224, 1.177, 0.597, 1)
        for j in (0, 1, 3):
            z = g + 2.545 * j
            glazing(m, x - 0.8, z + 0.879, 1.439, 1.087)
            door(m, x + 0.841, z + 0.011, NAVY)
    for j in (0, 1, 3):
        z = g + 0.022 + j * 2.548
        strip(m, 0, -0.706, z - 0.084, 27.578, 1.51, 0.206, ICE)
        strip(m, 0, -1.381, z + 0.201, 27.449, 0.106, 0.537, JBLUE)
        strip(m, 0, -1.388, z + 0.801, 27.468, 0.114, 0.196, LIGHT)
        strip(m, 0, -1.377, z + 2.372, 27.568, 0.147, 0.188, ICE)
    for x in np.linspace(-13.645, 13.645, 7):
        strip(m, x, -1.384, g - 0.276, 0.189, 0.191, 10.507, ICE)
    frame(m, q[5], q[6])
    for j in range(3):
        trim(m, 0, 0.108, g + 0.719 + j * 3.2, 5.03, 1.418, BLUE, 0.159)
        glazing(m, 0, g + 2.154 + j * 3.2, 5.018, 1.286, 5)
    m.angles.pop()
    frame(m, q[10], q[11])
    w = np.linalg.norm(q[11] - q[10])
    for i in range(6):
        for j in range(5):
            x = (i - 2.5) * w / 6
            z = g + 0.89 + j * 2.511
            glazing(m, x - 1.276, z, 1.82, 1.123)
            glazing(m, x + 0.807, z + 0.513, 2.133, 0.607)
            glazing(m, x + 2.119, z, 0.612, 1.115, 1)
    m.angles.pop()
    for x in (-9.5, 5.322):
        strip(m, x, -2.38, g - 0.135, 4.881, 0.352, 0.912, SAND)
        for u in np.arange(-2.02, 2.19, 0.667):
            shrub(m, x + u, 2.388, g + 0.707, 0.457, 0.414)


def fence(m, width, g):
    # Green wire arches on the low plinth between pavement and facade.
    strip(m, 0, -1.61, g - 0.19, width, 0.267, 0.416, SOOT)
    bays = round(width / 0.353)
    step = width / bays
    for i in range(bays):
        x = step * (i + 0.5) - width * 0.5
        strip(m, x - step / 2, -1.61, g + 0.17, 0.03, 0.03, 1.038, JADE)
        for piece in range(4):

            def top(t, x=x, g=g):
                return (
                    x + 0.5 * step * math.cos(t * 0.25 * math.pi),
                    -1.61,
                    g + 1.18 + 0.5 * step * math.sin(t * 0.25 * math.pi),
                )

            rod(m, top(piece), top(piece + 1), 0.018, JADE, 4)
    strip(m, width * 0.5, -1.61, g + 0.17, 0.03, 0.03, 1.038, JADE)
    strip(m, 0, -1.61, g + 0.981, width, 0.047, 0.047, JADE)


def flats(m, p, q, g):
    width = 2 * p.bounds[2]
    link = width < 8
    if link:
        # Retain solid back wall behind the recessed bay on the west side.
        gap = sh.box(-2.822, -1, -0.239, 1.189)
        roof(m, p.difference(gap), g - 0.116, 6.921, YELLOW, NEAR, "brick")
        roof(m, p.intersection(gap), 6.598, 6.921, YELLOW, NEAR, "brick")
        strip(m, -1.531, 0.526, 6.559, 2.589, 1.298, 0.059, BRONZE)
        trim(m, 0, 0.116, 6.794, width, 0.143, INK, 0.196)
        strip(m, -1.531, 1.166, g - 0.051, 2.579, 0.102, 2.478, (50, 47, 42))
        plaque(m, 0.851, 6.18)
        fence(m, width, g)
        return
    n = 6 if width > 32 else 5
    w = width / n
    for a, b, top in [(-1, 9.466, 15.066), (9.466, 19, 14.701)]:
        roof(m, slice_plan(p, -24, a, 24, b), g - 0.191, top, YELLOW, GREY, "brick")
    trim(m, 0, 0.106, 14.788, width, 0.18, PALE, 0.156)
    trim(m, 0, 0.123, 14.974, width, 0.111, INK, 0.189)
    trim(m, 0, 0.109, 6.461, width, 0.107, BARK, 0.213)
    trim(m, 0, 0.081, g - 0.279, width, 0.413, SOOT, 0.137)
    for i in range(n):
        x = (i + 0.5) * w - 0.5 * width
        for j in range(4):
            z = g + 0.782 + j * 2.618
            glazing(m, x - 1.376, z, 2.217, 1.341)
            glazing(m, x + 0.666, z + 0.788, 1.916, 0.559)
            glazing(m, x + 2.033, z + 0.087, 0.804, 1.259, 1)
        if i:
            foul(m, x - w * 0.5, g, 10.713, 0.149)
            strip(m, x - w * 0.5, -0.112, 6.029, 0.243, 0.173, 0.304, ASHGREY)
        if i % 2 == 0:
            strip(m, x - 0.16, -0.984, g - 0.115, 5.76, 1.17, 0.133, PINE)
    # Stair annex and north-facing access walkways are the projecting rear blocks.
    frame(m, q[10], q[11])
    for j in range(3):
        trim(m, 0, 0.105, g + 0.747 + j * 3.025, 6.98, 1.439, BLUE, 0.132)
        glazing(m, 0, g + 2.117 + j * 3.025, 6.91, 1.308, 7)
    m.angles.pop()
    frame(m, q[6], q[7]) if n == 6 else frame(m, q[14], q[15])
    w = 27.75 if n == 6 else 17.337
    for j in range(4):
        z = g + 0.04 + 2.616 * j
        for i in range(n - 1):
            x = w * ((i + 0.5) / (n - 1) - 0.5)
            glazing(m, x - 0.806, z + 0.854, 1.575, 1.241)
            door(m, x + 0.904, z, JADE)
        strip(m, 0, -0.471, z, w, 0.982, 0.182, LIGHT)
        strip(m, 0, -0.961, z + 0.406, w, 0.101, 0.572, JBLUE)
    m.angles.pop()
    fence(m, width, g)


BUILDERS = {
    "flats": flats,
    "link": flats,
    "access": galleries,
    "court": court,
    "yard": garages,
    "lock": garages,
    "side": dark,
}


def blockers():
    out = []
    for k, entry in STUDY.items():
        s = entry["design"]
        width, mid, ax = locality(s)
        style = s["style"]

        def line(a, b, d, r, mid=mid, ax=ax):
            for x in np.arange(a, b, min(0.233, r * 1.25)):
                out.append((*(mid + ax @ np.array([x, -d])), r))

        if style in ("flats", "link"):
            line(-width / 2, width / 2, 1.61, 0.186)
        elif style == "court":
            n = 3 if width < 20 else 6
            for i in range(n):
                x = (i + 0.5) * width / n - width / 2
                side = 1 if i % 2 == 0 else -1
                for sgn in (-1, 1):
                    pos = x + side * 0.978 + sgn * 1.09
                    line(pos, pos + 0.034, 0.989, 0.128)
                line(x - side * 0.977 - 0.98, x - side * 0.977 + 1.011, 0.617, 0.39)
        elif style == "access":
            for pos in (-9.5, 5.322):
                line(pos - 2.44, pos + 2.44, 2.38, 0.248)
            line(-13.648, 13.648, 1.378, 0.169)
        elif style == "side":
            q = (outlines()[k] - mid) @ ax
            for a, b in [(5, 6), (9, 10), (13, 0)]:
                w = np.linalg.norm(q[b] - q[a])
                u = (q[b] - q[a]) / w
                for x in np.arange(-w * 0.41, w * 0.41, 0.83):
                    out.append(
                        (
                            *(
                                mid
                                + ax
                                @ (
                                    (q[a] + q[b]) * 0.5
                                    + u * x
                                    + 0.98 * np.array([u[1], -u[0]])
                                )
                            ),
                            0.448,
                        )
                    )
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
