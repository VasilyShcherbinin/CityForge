"""High Street elevations and EA roof steps, in local ENU metres ODN."""

import json
from functools import lru_cache
from pathlib import Path

import core_high
import numpy as np
import shapely as sh
from match_market import (
    BLUE,
    BRICK,
    CREAM,
    GREY,
    INK,
    IRON,
    METAL,
    RED,
    WHITE,
    doors,
    glazing,
)
from old_high import arch
from port_canal import trim
from precinct_north import frame, logo, panel, rod
from west_bugle import zone
from west_high import win

HOLY = "way/183691888"
BARGATE = "way/183772283"
PASSAGE = "way/183772285"
LODGE = "way/358525250"
HALL = "way/153484857"
CORAL = "way/350214132"
SHOPS = {k for k, (n, _, _) in core_high.SITES.items() if n in {213, 224, 228, 250}}
REPLACE = {HOLY, PASSAGE, HALL, CORAL}
KEYS = SHOPS | REPLACE | {BARGATE, LODGE}
STONE = (203, 192, 169)
RUST = (142, 71, 53)
PINK = (183, 111, 76)
NAVY = (43, 64, 107)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        s["id"]: s["outline"][0]
        for s in v["extension"] + v["buildings"]
        if s["id"] in KEYS
    }


def plate(m, x, z, w, h, colour, deep=0.14):
    trim(m, x, deep, z, w, h, colour, deep + 0.07)


def pediment(m, x, y, z, w, r, base, edge):
    for f, c, d in [(1, edge, y), (0.786, base, y + 0.021)]:
        b = z + (1 - f) * r * 0.45
        m.poly(
            [(x - w * f / 2, -d, b), (x + w * f / 2, -d, b), (x, -d, b + r * f)],
            c,
            "paint",
        )


def holy(m, q):
    # EA shows a pitched front, then a break over the lightwell, then a second ridge.
    poly = sh.Polygon(q)
    for a, b, z, e in [
        (-967, -959, 18.42, 20.09),
        (-959, -954.5, 18.49, 19.32),
        (-954.5, -946, 20.68, 24.06),
    ]:
        zone(m, poly, (a, 420, b, 432), 6.05, z, e, RUST)
    w = frame(m, q[1], q[2])
    for z, h, d in [
        (11.04, 0.269, 0.254),
        (14.87, 0.195, 0.201),
        (18.53, 0.145, 0.219),
        (19.28, 0.164, 0.234),
    ]:
        trim(m, 0, d, z, w, h, PINK, d + 0.05)
    # Projecting paired oriels, tripartite casements, gabled dormers.
    for x in [-3.759, 3.759]:
        plate(m, x, 10.85, 2.256, 8.85, RUST, 0.612)
        for z in (11.06, 14.89, 18.611, 19.493):
            trim(m, x, 0.769, z, 2.504, 0.139, PINK, 0.743)
        for z in (11.61, 15.44):
            for j in (-1, 0, 1):
                u = x + j * 0.701
                win(m, u, z, 0.509, 2.557, 1, 2, CREAM, 0.717)
                arch(m, u, z + 2.576, 0.503, 0.297, 0.726, PINK, IRON, 0.065)
        for u in np.linspace(x - 0.883, x + 0.883, 6):
            panel(m, u, 0.633, 18.861, 0.193, 0.412, INK)
        trim(m, x, 0.571, 19.743, 1.583, 1.756, WHITE, 1.812)
        win(m, x, 19.867, 1.241, 1.197, 2, 2, WHITE, 0.639)
        pediment(m, x, 0.681, 21.284, 1.867, 1.593, IRON, WHITE)
        trim(m, x, 0.712, 21.289, 0.067, 1.387, WHITE)
    for x in (-1.041, 1.041):
        for z in (11.609, 15.427):
            win(m, x, z, 0.946, 2.613, 1, 2, CREAM, 0.178)
            arch(m, x, z + 2.625, 0.954, 0.378, 0.185, PINK, INK, 0.145)
    pediment(m, 0, 0.2, 19.372, 5.428, 3.858, RUST, PINK)
    for x in (-0.468, 0.468):
        win(m, x, 19.643, 0.545, 1.606, 1, 3, CREAM, 0.284)
    for x in [-5.117, -2.211, 2.211, 5.117]:
        plate(m, x, 6.41, 0.471, 3.775, (117, 74, 57), 0.519)
        for z in [6.519, 7.234, 9.44, 9.699]:
            trim(m, x, 0.639, z, 0.687, 0.149, PINK, 0.648)
    for x in [-3.684, 0, 3.684]:
        span = 3.779 if x == 0 else 2.284
        arch(m, x, 9.591, span, 1.177, 0.404, RUST, CREAM if x == 0 else INK, 0.244)
        for j in range(-2, 3):
            panel(
                m,
                x + j * span * 0.163,
                0.457,
                9.764,
                span * 0.107,
                0.769 - 0.097 * j * j,
                IRON if x == 0 else PINK,
            )
    doors(m, -3.671, 6.651, 1.843, 2.901, 2)
    doors(m, 0, 6.624, 1.089, 2.34, 1, CREAM)
    for x in [-1.219, 1.219, 3.704]:
        glazing(m, x, 7.199, 1.201 if x < 2 else 1.984, 1.716, 1, CREAM, 0.212, 0)
    logo(m, "125", 0, 0.311, 9.265, 3.784, 0.524, CREAM, INK)
    m.angles.pop()


def bank(m, q):
    w = frame(m, (-935.64, 547.06), (-935.08, 531.11))
    m.angles.append((0, 0, -1.18))
    trim(m, 0, 0.07, 7.289, w, 10.757, STONE, 1.32, "ashlar")
    for x in (-6.45, 6.45):
        trim(m, x, 0.212, 7.313, 3.04, 10.841, (217, 205, 184), 0.228, "ashlar")
        pediment(m, x, 0.326, 13.238, 3.124, 0.72, STONE, GREY)
        for z in np.arange(8.37, 13.12, 0.49):
            panel(m, x, 0.222, z, 3.018, 0.025, GREY)
    for z, h, d in [
        (7.683, 0.53, 0.269),
        (13.96, 0.124, 0.304),
        (14.286, 0.098, 0.279),
        (17.624, 0.19, 0.292),
        (17.897, 0.141, 0.369),
    ]:
        trim(m, 0, d, z, w, h, CREAM if z > 8 else GREY, d + 0.014)
    for x in np.linspace(-4.77, 4.77, 29):
        trim(m, x, 0.259, 14.09, 0.235, 0.143, STONE, 0.217)
    for x in (-6.4, -2.95, 0, 2.95, 6.4):
        win(m, x, 14.819, 1.302, 1.973, 4, 5, INK, 0.354)
        trim(m, x, 0.42, 16.886, 1.554, 0.073, STONE, 0.394)
    for x in (-2.976, 2.976, 6.394):
        win(m, x, 9.165, 1.421, 3.516, 4, 7, INK, 0.352)
        trim(m, x, 0.413, 12.809, 1.759, 0.101, STONE, 0.338)
    for x in (-6.389, 0):
        plate(m, x, 7.801, 2.456, 3.919, STONE, 0.364)
        win(m, x, 7.864 if x else 8.285, 1.91, 3.421 if x else 2.987, 2, 2, INK, 0.419)
    win(m, -6.389, 11.826, 1.251, 0.543, 3, 1, INK, 0.332)
    logo(m, "Unilife", 0, 0.528, 11.127, 1.92, 0.441, WHITE, IRON)
    arch(m, 0, 11.983, 2.156, 0.897, 0.406, STONE, CREAM, 0.16)
    for i in range(3):
        trim(
            m,
            0,
            0.893 - i * 0.187,
            7.696 + i * 0.201,
            2.263,
            0.222,
            GREY,
            0.816 - i * 0.187,
        )
        trim(
            m,
            0,
            0.489 + i * 0.061,
            11.704 + i * 0.082,
            2.279 + i * 0.168,
            0.087,
            STONE,
            0.466,
        )
    pediment(m, 0, 0.411, 17.802, 9.637, 1.24, STONE, CREAM)
    for x in [-4.492, -1.488, 1.488, 4.492]:
        trim(m, x, 0.287, 15.063, 0.118, 0.328, IRON, 0.19)
    plate(m, -4.436, 8.391, 0.416, 0.579, RED, 0.138)
    del m.angles[-2:]


def eastgate(m, q):
    # Clear the real passage between the small left shop and Standing Order.
    # The parent driving lookup remains closed here.
    poly = sh.Polygon(q)
    zone(m, poly, poly.bounds, 12.172, 22.064, 22.064, (124, 82, 63))
    for a in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
        m.poly(
            [
                (*pt, 12.172)
                for pt in list(sh.orient_polygons(a, exterior_cw=True).exterior.coords)[
                    :3
                ]
            ],
            GREY,
            "plain",
        )
    north = poly.intersection(
        sh.Polygon([(-940, 571.36), (-919, 572.79), (-919, 580), (-940, 580)])
    )
    zone(m, north, north.bounds, 7.273, 12.19, 12.19, STONE, "ashlar")
    south = poly.intersection(
        sh.Polygon([(-940, 564.892), (-919, 566.312), (-919, 563), (-940, 563)])
    )
    zone(m, south, south.bounds, 7.273, 12.194, 12.194, STONE, "ashlar")
    w = frame(m, q[0], q[2])
    plate(m, 0, 12.171, w, 0.283, STONE, 0.125)
    for x in (-4.017, 0, 4.017):
        plate(m, x, 12.674, 2.61, 6.592, IRON, 0.56)
        for z in (12.8, 16.071):
            panel(m, x, 0.575, z, 2.447, 0.935, (108, 46, 53))
            glazing(m, x, z + 1.087, 2.393, 1.994, 2, WHITE, 0.603, 0.691)
    for x in np.linspace(-4.871, 4.871, 6):
        glazing(m, x, 20.182, 1.268, 1.328, 1, WHITE, 0.165, 0)
    trim(m, -3.425, 0.247, 7.636, 5.308, 4.486, STONE, 0.852, "ashlar")
    m.angles.append((0, 0, -0.269))
    doors(m, -3.412, 8.028, 1.181, 3.016, 1)
    for x in (-4.875, -1.963):
        glazing(m, x, 8.812, 1.489, 2.241, 1, IRON, 0.212, 0)
    m.angles.pop()
    for x in (-0.59, 5.823):
        trim(m, x, 0.248, 7.736, 0.453, 4.453, STONE, 0.481)
        panel(m, x, 0.277, 10.81, 0.373, 0.522, BLUE)
        panel(m, x, 0.293, 10.902, 0.075, 0.304, WHITE)
        pediment(m, x, 0.296, 11.137, 0.239, 0.134, WHITE, WHITE)
    for i in range(6):
        trim(m, 2.594, -0.836 - i * 2.817, 11.898, 6.432, 0.261, IRON, 0.237)
    m.angles.pop()


def lodge(m, q):
    # South and north ends step at separate angles from the 43 m hotel slab.
    for i in range(3):
        w = frame(m, q[i], q[i + 1])
        plate(m, 0, 8.473, w + 0.011, 15.634, WHITE, 0.218)
        if i == 0:
            plate(m, 0, 8.231, w, 15.835, (183, 83, 43), 0.273)
            for u in np.linspace(-w / 2, w / 2, 11):
                trim(m, u, 0.303, 8.702, 0.027, 15.266, BRICK)
            logo(m, "Travelodge", 0.841, 0.358, 12.781, 4.404, 0.871, WHITE, NAVY)
        else:
            pitch = w / (13 if i == 1 else 2)
            for j in range(13 if i == 1 else 2):
                lobby = i == 1 and j < 6
                x = -w / 2 + pitch * (j + 0.5)
                if lobby:
                    plate(m, x, 12.536, pitch - 0.019, 3.264, (168, 170, 167), 0.267)
                    for u in [-1.243, -0.619, 0.632, 1.256]:
                        panel(m, x + u, 0.279, 12.563, 0.022, 3.218, METAL)
                    if j == 0:
                        m.angles.append((0, 0, -0.166))
                        doors(m, x, 9.396, 2.434, 2.861, 2)
                        m.angles.pop()
                        trim(m, x, 0.986, 12.372, 3.266, 0.17, IRON, 1.016)
                    else:
                        glazing(m, x, 10.089, 2.891, 1.971, 3, IRON, 0.272, 0, 1)
                for floor in range(1 if lobby else 0, 5):
                    z = 9.674 + floor * 2.979
                    trim(m, x, 0.311, z - 0.135, 1.214, 1.947, GREY, 0.206)
                    glazing(m, x, z, 1.129, 1.701, 1, IRON, 0.325, 0.224, 1)
        trim(m, 0, 0.315, 24.078, w, 0.133, METAL, 0.301)
        m.angles.pop()


def hall(m, q):
    poly = sh.Polygon(q)
    zone(
        m,
        poly,
        (-944, 605, -928, 615.5),
        7.311,
        16.746,
        19.056,
        (144, 111, 78),
        "brick",
        1,
    )
    zone(m, poly, (-928, 605, -903, 616), 7.307, 13.05, 13.05, (149, 115, 77))
    w = frame(m, q[-2], q[0])
    for x in [-3.678, 0, 3.678]:
        glazing(m, x, 12.753, 2.249, 3.415, 3, GREY, 0.176, 0.738)
        for u in [-1.239, 1.239]:
            trim(m, x + u, 0.361, 12.431, 0.219, 4.012, STONE, 0.432)
        trim(m, x, 0.346, 12.556, 2.716, 0.156, STONE, 0.379)
    plate(m, 0, 7.769, w, 4.142, (144, 111, 78), 0.122)
    for j in range(4):
        x = (j - 1.5) * 2.381
        if j == 0:
            doors(m, x, 8.316, 1.895, 2.751, 2)
            trim(m, x, 1.17, 11.087, 2.521, 0.236, NAVY, 1.177)
        else:
            glazing(m, x, 8.695, 2.122, 2.141, 2, IRON, 0.173, 0.777)
    trim(m, -3.568, 0.329, 11.723, 2.732, 0.514, NAVY, 0.266)
    m.angles.pop()


def unilife(m, q):
    poly = sh.Polygon(q)
    # Inset rear service yard and tower, clipped to the OSM site.
    for a, b, c, d, h in [
        (-946, 658, -913, 675, 22.105),
        (-946, 675, -936, 690, 20.255),
        (-936, 675, -913, 690, 13.414),
    ]:
        zone(m, poly, (a, b, c, d), 7.131, h, h, STONE, "ashlar")
    w = frame(m, q[0], q[2])
    left = -w / 2
    cream = (194, 190, 178)
    plate(m, left + 5.558, 7.45, 11.115, 12.786, STONE, 0.286)
    for u in [1.863, 5.551, 9.241]:
        x = left + u
        for floor in range(3):
            glazing(m, x, 12.119 + floor * 2.702, 1.741, 1.977, 2, IRON, 0.345, 0)
        glazing(m, x, 8.473, 2.979, 2.901, 2, IRON, 0.346, 0)
        trim(m, x - 1.692, 0.49, 7.489, 0.322, 12.791, cream, 0.511)
    trim(m, left + 11.126, 0.468, 7.52, 0.261, 12.764, STONE, 0.527)
    logo(m, "Unilife", left + 5.543, 0.531, 11.311, 3.101, 0.771, WHITE, IRON)
    x0 = left + 11.302
    span = w - 11.302
    plate(m, x0 + span / 2, 7.74, span, 14.342, (165, 158, 141), 0.206)
    for j in range(8):
        u = x0 + (j + 0.5) * span / 8
        for floor in range(3):
            glazing(
                m,
                u,
                12.423 + floor * 3.214,
                span / 8 - 0.165,
                1.813,
                2,
                WHITE,
                0.248,
                0.611,
            )
        trim(m, u - span / 16, 0.487, 11.923, 0.121, 9.91, cream, 0.531)
        trim(m, u, 0.968, 21.751, span / 8 - 0.107, 0.141, GREY, 1.042)
        rod(m, (u, -0.341, 20.915), (u, -0.891, 21.741), 0.045, METAL)
        glazing(m, u, 8.337, span / 8 - 0.14, 2.872, 2, NAVY, 0.246, 0.818)
    logo(
        m,
        "CORAL",
        x0 + span * 0.753,
        0.462,
        11.595,
        span * 0.491,
        0.934,
        WHITE,
        (29, 51, 120),
    )
    logo(
        m, "UNILIFE", x0 + span * 0.24, 0.448, 11.595, span * 0.457, 0.891, IRON, WHITE
    )
    m.angles.pop()
    for i, k in [(-3, -2), (-2, 0)]:
        w = frame(m, q[i], q[k])
        for u in np.linspace(-w * 0.394, w * 0.394, max(1, int(w / 3))):
            for floor in range(3):
                win(m, u, 12.043 + floor * 2.692, 1.018, 1.797, 2, 1, IRON, 0.161)
        m.angles.pop()


def storefront(m, key):
    n, datum, points = core_high.SITES[key]
    # Keep known street fabric while refining plot-specific lighting and fittings.
    core_high.build(m, key)
    w = frame(m, *points)
    z = datum
    if n == 250:
        # Three contrasting fascia panels visible in Venables' 2019 street view.
        for u in (-2.452, 2.452):
            trim(m, u, 0.441, z + 2.485, 0.883, 0.631, WHITE, 0.129)
            panel(m, u, 0.463, z + 2.566, 0.54, 0.447, (96, 138, 57))
        for u in [-2.232, 0, 2.232]:
            trim(m, u, 0.658, z + 3.083, 0.041, 0.047, INK, 0.394)
            trim(m, u, 0.716, z + 3.021, 0.234, 0.108, INK, 0.107)
    elif n == 213:
        plate(m, -w * 0.303, z + 2.694, 0.271, 0.277, RED, 0.431)
        for x in [-1.309, 1.309]:
            trim(m, x, 0.509, z + 2.029, 0.348, 0.159, WHITE, 0.211)
        trim(m, -w / 2 + 0.096, 0.355, z + 3.275, 0.069, 6.723, GREY, 0.108)
    else:
        # Steel blue granulated reveal and flanking piers to former RBS.
        for x in np.linspace(-w * 0.456, w * 0.456, round(w / 0.211)):
            trim(m, x, 0.407, z + 2.447, 0.042, 0.647, NAVY, 0.092)
        x = (-1 if n == 224 else 1) * (w / 2 - 0.239)
        trim(m, x, 0.477, z + 0.063, 0.361, 3.235, NAVY, 0.293)
        for level in range(2):
            h = 13.011 + level * 2.785
            for u in [-w * 0.271, w * 0.274]:
                for j in range(5):
                    panel(m, u + j * 0.074, 0.263, h, 0.019, 0.97, WHITE)
    m.angles.pop()


def build(m, key):
    if key in SHOPS:
        storefront(m, key)
    else:
        {
            HOLY: holy,
            BARGATE: bank,
            PASSAGE: eastgate,
            LODGE: lodge,
            HALL: hall,
            CORAL: unilife,
        }[key](m, outlines()[key])
