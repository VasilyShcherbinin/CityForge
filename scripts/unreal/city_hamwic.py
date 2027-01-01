"""Capital House and Hamwic Hall on either side of Evans Street.

Plan extents follow the individual mapped assets. Each frame is in metres,
with absolute heights ODN. See hamwic.json for reference views and limitations.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_central import board, cap
from city_swift import locality
from city_westplots import frame, rod, roof, shrub, strip, trim, win

STUDY = json.loads(Path("studies/city-pass/hamwic.json").read_bytes())
KEYS = set(STUDY)
REPLACE = KEYS - {"way/48197564"}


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


STOCK = (192, 174, 146)
BRASS = (207, 156, 95)
CLAY = (170, 88, 57)


def capital(m, p, q, g):
    # Original tower and ribbon window strips remain in the parent layer.
    for a, b in ((0, 1), (2, 3)):
        width = frame(m, q[a], q[b])
        for x in np.linspace(-width / 2, width / 2, 31):
            for level in range(1, 13):
                strip(
                    m,
                    x,
                    -0.015,
                    g + level * 39.5 / 13 - 0.47,
                    0.026,
                    0.042,
                    1.38,
                    (120, 119, 110),
                )
        m.angles.pop()
    roof(m, sh.box(-14.91, 2.92, 5.22, 10.54), 42.79, 47.80, SOOT, SLATE, "brick")
    strip(m, -4.84, 6.74, 47.79, 20.36, 7.88, 0.163, GREY)
    for x in (-12, -7, -2, 2.34):
        for y in (2.84, 10.62):
            strip(m, x, y, 45.63, 3.95, 0.22, 1.56, BLACK)
            for z in np.arange(45.8, 47.2, 0.203):
                strip(m, x, y, z, 3.93, 0.284, 0.051, NEAR)
    for x in (-13.3, -10.43, -5.72, -1.11, 3.56):
        y = 8.52
        strip(m, x, y, 47.92, 0.69, 0.69, 0.48, IRON)
        rod(m, (x, y, 48.31), (x, y, 50.15), 0.065, IRON)
        strip(m, x - 0.123, y, 49.03, 0.28, 0.221, 1.14, ICE)
        rod(m, (x, y, 48.85), (x + 0.812, y, 47.92), 0.034, IRON)


def rail(m, a, b, y, g):
    for x in np.linspace(a, b, round((b - a) / 0.175)):
        strip(m, x, y, g - 0.09, 0.042, 0.042, 1.159, INK)
    for z in (0.2, 1.04):
        strip(m, (a + b) / 2, y, g + z, b - a, 0.064, 0.062, BLACK)


def terrace(m, p, q, g):
    # Nine near-identical transverse ridges. End glazing belongs to the
    # southern return, independent of the short wing across the passage.
    lo, y, hi, b = p.bounds
    pitch = (hi - lo) / 9
    for j in range(9):
        a = lo + j * pitch
        mid = a + pitch / 2
        for t, u in [(a, mid), (mid, a + pitch)]:
            roof(
                m,
                sh.box(t, y, u, b),
                g - 0.22,
                lambda x, _, mid=mid: 18.415 - 0.995 * abs(x - mid),
                STOCK,
                SLATE,
                "brick",
            )
        rod(m, (mid, y, 18.45), (mid, b, 18.45), 0.057, INK)
        for s in [-1, 1]:
            rod(
                m,
                (mid, y - 0.052, 18.45),
                (mid + pitch * s / 2, y - 0.052, 15.47),
                0.063,
                PALE,
            )
    for a, b in [(0, 1), (2, 3)]:
        width = frame(m, q[a], q[b])
        trim(m, 0, 0.046, g + 2.815, width, 0.26, INK)
        for j in range(9):
            mid = (j - 4) * pitch
            for level in range(1, 4):
                for delta in (-1.747, -0.39, 1.441):
                    win(
                        m,
                        mid + delta,
                        g + 3.026 * level + 0.537,
                        0.39 if delta < -1 else 1.086,
                        2.096,
                        1,
                        2,
                        BLACK,
                        0.108,
                        NAVY,
                    )
            board(m, mid + 1.493, g - 0.126, 1.42, 2.953, INK, 0.146)
            win(m, mid + 1.493, g + 0.11, 0.949, 2.21, 1, 1, BLACK, 0.193, NAVY)
            win(m, mid - 0.83, g + 1.136, 2.37, 1.09, 2, 1, INK, 0.157, DARK)
        m.angles.pop()
    frame(m, q[3], q[0])
    trim(m, 0, 0.116, g + 0.296, 2.11, 11.5, NAVY, 0.126)
    win(m, 0, g + 0.38, 1.974, 11.37, 2, 8, BLACK, 0.188, DARK)
    for x in (-4.72, 3.99):
        for level in range(1, 4):
            win(m, x, g + 0.519 + level * 3.025, 1.097, 2.141, 1, 2, INK, 0.142, DARK)
    win(m, 3.99, g + 0.63, 3.082, 2.052, 3, 2, INK, 0.135, NAVY)
    m.angles.pop()
    rail(m, lo + 1.5, lo + 6.23, y - 1.82, g)
    rail(m, hi - 6.7, hi - 1.5, y - 1.82, g)


def south(m, p, q, g):
    lo, y, hi, b = p.bounds
    u = (y + b) * 0.5
    for c, d in [(y, u), (u, b)]:
        roof(
            m,
            sh.box(lo, c, hi, d),
            g - 0.33,
            lambda _, v: 18.68 - 0.897 * abs(v - u),
            STOCK,
            SLATE,
            "brick",
        )
    for x in (-5.905, 5.886):
        strip(m, x, u, 15.34, 6.21, b - y + 0.05, 2.845, INK)
    for a, b in [(0, 1), (2, 3)]:
        w = frame(m, q[a], q[b])
        trim(m, 0, 0.061, g - 0.14, w, 3.21, INK, 0.108)
        for x in (-6.64, 6.64):
            win(m, x, g + 0.605, 4.02, 2.062, 4, 2, BLACK, 0.15, DARK)
        for x in (-5.89, 5.89):
            win(m, x, 15.747, 5.296, 2.086, 4, 1, INK, 0.141, NAVY)
        for x in (-10.512, -7.44, -4.28, 4.28, 7.44, 10.512):
            for level in range(1, 4):
                win(
                    m,
                    x,
                    g + 0.54 + level * 3.044,
                    0.972,
                    2.054,
                    1,
                    2,
                    BLACK,
                    0.126,
                    DARK,
                )
        trim(m, 0, 0.096, g, 2.138, 14.96, INK, 0.116)
        win(m, 0, g + 0.274, 1.872, 14.4, 2, 10, INK, 0.172, NAVY)
        m.angles.pop()
    frame(m, q[1], q[2])
    trim(m, 0, 0.055, g - 0.105, 6.29, 3.055, INK, 0.119)
    for x in (-1.692, 1.683):
        for level in range(1, 4):
            win(m, x, g + 0.48 + level * 3.051, 0.884, 2.081, 1, 2, INK, 0.144, NAVY)
    m.angles.pop()
    x = -2.14
    rod(m, (x, y - 1.38, g - 0.3), (x, y - 1.38, g + 4.35), 0.074, INK)
    strip(m, x, y - 1.38, g + 4.261, 0.241, 0.469, 0.118, GREY)
    for x in (-9.81, 9.67):
        rod(m, (x, y - 1.448, g - 0.3), (x, y - 1.448, g + 3.02), 0.068, GREYBRICK)
        shrub(m, x, 1.448 - y, g + 2.03, 0.942, 2.25)


def gable_bay(m, x, g, h, w, corner=False):
    z = g + h
    d = 0.27 if corner else 0.41
    strip(m, x, -d / 2, g - 0.1, w, d + 0.014, h + 0.104, BRASS)
    m.poly(
        [(x - w * 0.5, -d, z), (x + w * 0.5, -d, z), (x, -d, z + w * 0.454)],
        NEAR if corner else BRASS,
        "paint",
    )
    for side in [-1, 1]:
        a = x + w * 0.5 * side
        strip(m, a, -d / 2, g - 0.19, 0.312, d + 0.318, h + 0.23, CLAY)
        m.poly(
            [
                (a, -d - 0.218, z),
                (x, -d - 0.218, z + w * 0.454),
                (x, 4.02, z + w * 0.454),
                (a, 2.5, z),
            ],
            TILE,
            "paint",
        )
        rod(m, (a, -d - 0.23, z), (x, -d - 0.23, z + w * 0.454), 0.094, ICE)
    if corner:
        for level in range(6):
            win(
                m,
                x,
                g + 0.91 + level * h / 6,
                w * 0.733,
                1.423,
                5,
                2,
                LIGHT,
                d + 0.109,
                NAVY,
            )
    else:
        for level in range(round(h / 2.79)):
            win(
                m,
                x,
                g + 0.887 + level * 2.785,
                1.17,
                1.267,
                1,
                2,
                LIGHT,
                d + 0.124,
                DARK,
            )


def hamwic(m, p, q, g):
    # A higher six-storey corner. Clip two hipped ranges to their stepped
    # footprint with the return's ridge following the axis of Cook Street.
    u = (q[8] - q[7]) / np.linalg.norm(q[8] - q[7])
    v = np.array([-u[1], u[0]])
    origin = q[7]

    def point(t, d):
        return origin + u * t + v * d

    def rect(t0, t1, d0, d1):
        return sh.Polygon([point(t0, d0), point(t1, d0), point(t1, d1), point(t0, d1)])

    east = p.intersection(rect(0, 60, -3, 12.13))
    west = p.difference(east)
    for a, b, cap_z in [(-24, -16.32, 20.6), (-16.32, 40, 23.15)]:
        for c, d in [(-1, 5.53), (5.53, 39)]:
            shape = slice_plan(west, a, c, b, d)
            roof(
                m,
                shape,
                g - 0.33,
                lambda x, y, cap_z=cap_z: min(
                    cap_z - 0.625 * abs(y - 5.53), cap_z - 0.659 * max(0, -16.34 - x)
                ),
                CLAY,
                TILE,
                "brick",
            )
    for c, d, cap_z in [(0, 10.3, 23.45), (10.3, 34, 20.52), (34, 48, 18.36)]:
        for l, r in [(-3, 5.85), (5.85, 12.13)]:

            def level(x, y, cap_z=cap_z):
                delta = [x, y] - origin
                return cap_z - 0.61 * max(abs(delta @ v - 5.85), delta @ u - 38.42)

            roof(
                m,
                p.intersection(rect(c, d, l, r)),
                g - 0.33,
                level,
                CLAY,
                TILE,
                "brick",
            )
    # The two street elevations each have red brick below and above a buff band.
    for a, b, breaks in [
        (
            1,
            2,
            [
                (0, 6.33, 5, 2, False),
                (6.33, 16.7, 6, 3, True),
                (16.7, 30, 6, 4, True),
                (30, 41.6, 6, 3, True),
                (41.6, 45.26, 6, 1, False),
            ],
        ),
        (
            7,
            8,
            [
                (0, 10.3, 6, 3, True),
                (10.3, 22.9, 5, 4, True),
                (22.9, 34, 5, 3, True),
                (34, 38.7, 4, 2, False),
            ],
        ),
    ]:
        width = frame(m, q[a], q[b])
        for i, (left, right, floors, count, bay) in enumerate(breaks):
            x = left - width / 2
            trim(
                m,
                x + (right - left) / 2,
                0.047,
                g + 4.842,
                right - left,
                2.782 * floors - 7.23,
                BRASS,
                0.073,
                "brick",
            )
            trim(
                m,
                x + (right - left) / 2,
                0.16,
                g + 2.775 * floors,
                right - left,
                0.219,
                INK,
                0.274,
            )
            if bay:
                gable_bay(m, x + 1.319, g, floors * 2.785, 2.926)
                x += 3.55
            end = right - width / 2
            for col in range(count):
                cx = x + (end - x) * (col + 0.5) / count
                for level in range(floors):
                    z = g + level * 2.785 + 0.889
                    win(m, cx, z, 1.193, 1.225, 1, 2, ICE, 0.136, DARK)
                    trim(m, cx, 0.182, z - 0.079, 1.32, 0.081, LIGHT, 0.16)
        for left, right in [(-width / 2 + 1, 1.35), (4.31, width / 2 - 0.28)]:
            strip(
                m,
                (left + right) / 2,
                -1.44,
                g - 0.159,
                right - left,
                0.28,
                0.591,
                BRICK,
            )
            for x in np.arange(left + 0.426, right, 0.634):
                shrub(m, x, 1.078, g + 0.32, 0.449, 0.814 + 0.073 * np.sin(x))
        m.angles.pop()
    for a, b in [(2, 3), (6, 7)]:
        width = frame(m, q[a], q[b])
        trim(m, 0, 0.046, g + 4.842, width, 9.46, BRASS, 0.073, "brick")
        for level in range(6):
            win(m, 0, g + 0.928 + level * 2.785, 1.36, 1.22, 1, 2, ICE, 0.148, NAVY)
        strip(m, 0, -1.41, g - 0.11, width, 0.265, 0.585, CLAY)
        for x in np.arange(-width / 2 + 0.227, width / 2, 0.65):
            shrub(m, x, 1.016, g + 0.34, 0.426, 0.79)
        m.angles.pop()
    frame(m, q[4], q[5])
    gable_bay(m, 0, g, 16.78, 6.232, True)
    rail(m, -3.0, 3.0, -1.16, g)
    m.angles.pop()
    for a, b in [(11, 12), (13, 0), (0, 1), (10, 11)]:
        w = frame(m, q[a], q[b])
        for x in np.linspace(-w / 2 + 1.54, w / 2 - 1.54, int(w / 2.68)):
            for level in range(4 if a in (0, 10) else 5):
                win(
                    m,
                    x,
                    g + level * 2.723 + 0.863,
                    1.106,
                    1.231,
                    1,
                    2,
                    LIGHT,
                    0.11,
                    DARK,
                )
        m.angles.pop()


BUILDERS = {"capital": capital, "terrace": terrace, "south": south, "hamwic": hamwic}


def blockers():
    out = []
    for entry in STUDY.values():
        s = entry["design"]
        _, mid, ax = locality(s)

        def put(x, y, r, mid=mid, ax=ax):
            out.append((*(mid + ax @ np.array([x, y])), r))

        if s["style"] == "south":
            put(-2.14, -3.80, 0.133)
            for x in (-9.81, 9.67):
                put(x, -3.868, 0.12)
        if s["style"] == "terrace":
            for a, b in [(-27.91, -23.18), (17.58, 22.78)]:
                for x in np.arange(a, b, 0.244):
                    put(x, -3.83, 0.147)
        if s["style"] == "hamwic":
            key = next(k for k, e in STUDY.items() if e is entry)
            q = (outlines()[key] - mid) @ ax
            for a, b in [(1, 2), (7, 8), (4, 5), (2, 3), (6, 7)]:
                t = q[b] - q[a]
                w = np.linalg.norm(t)
                t = t / w
                normal = np.array([t[1], -t[0]])
                for x in np.arange(0.21, w - 0.21, 0.228):
                    if a in (1, 7) and (x < 1 or 1.35 < x - w / 2 < 4.31):
                        continue
                    put(*(q[a] + t * x + normal * (1.16 if a == 4 else 1.44)), 0.182)
    return out


def build(m, key):
    s = STUDY[key]["design"]
    _, mid, ax = locality(s)
    q = (outlines()[key] - mid) @ ax
    frame(m, s["a"], s["b"])
    if "solid_ring" in STUDY[key]:
        old = sh.Polygon(q)
        q = (np.array(STUDY[key]["solid_ring"]) - mid) @ ax
        # Measured paved yard and path, exposed beyond the surveyed roof.
        roof(
            m,
            old.difference(sh.Polygon(q)),
            s["ground"] - 0.18,
            3.734 if s["style"] == "terrace" else 3.372,
            CONCRETE,
            ASH,
        )
    BUILDERS[s["style"]](m, sh.Polygon(q), q, s["ground"])
    m.angles.pop()
