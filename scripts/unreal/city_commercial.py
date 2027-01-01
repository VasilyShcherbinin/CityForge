"""Commercial Road, Southampton. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import (
    DARK,
    GREY,
    INK,
    SILL,
    SLATE,
    WHITE,
    locality,
)
from old_high import arch
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, panel
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/commercial.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@lru_cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


IVORY = (202, 193, 175)
CLAY = (123, 73, 55)
LIMESTONE = (167, 151, 128)
GLASS = (43, 54, 65)
ZINC = (115, 116, 121)
AMBER = (191, 139, 74)


def blockers():
    return [
        [*(cen + ax @ np.array([x, -3.047])), 0.106]
        for item in STUDY.values()
        for s in [item["design"]]
        for _, cen, ax in [locality(s)]
        for x, z in s.get("paving", [])
    ]


def theatre_mass(m, p, g):
    # Position every wing against a separate ODN band. Rear apron stays at
    # courtyard level where the supplied LiDAR reads below the street.
    def block(x, y, r, t, h, colour=CLAY):
        zone(m, p, (x, y, r, t), 2.341, g + h, g + h + 0.079, colour, "brick", 1)

    block(-20, -0.11, 22, 3.752, 7.421, GREY)
    block(-20, 3.752, -15.387, 18.142, 18.698, GREY)
    block(-15.387, 3.752, 15.053, 18.142, 22.219)
    block(15.053, 3.752, 22, 18.142, 17.145, GREY)
    zone(
        m,
        p,
        (-20, 18.142, 15.7, 41.624),
        2.315,
        g + 18.773,
        g + 22.479,
        CLAY,
        "brick",
        0,
    )
    block(-20, 41.624, 15.7, 55.486, 22.074)
    block(-20, 55.486, 15.7, 69.841, 15.295)
    block(15.7, 32.461, 41.12, 54.528, 14.212)
    block(15.7, 54.528, 34.837, 69.942, -2.498, GREY)
    block(34.837, 54.528, 41.073, 58.547, 14.427)
    block(34.837, 58.547, 41.073, 69.923, -2.552, GREY)
    m.box(7.336, 26.678, g + 19.201, 5.138, 5.749, 5.418, ZINC, "paint")
    m.box(0.378, 49.991, g + 21.811, 4.114, 4.734, 1.953, ZINC, "paint")


def marquee(m, q, z):
    # Segmented canopy follows the measured splay. The lower arcade alternates
    # illuminated-looking poster wells with bronze-framed glazing.
    for j in range(11, 18):
        a, b = q[j], q[j + 1]
        span = frame(m, a, b)
        trim(m, 0, 0.273, z + 2.704, span + 0.147, 1.179, (135, 130, 121), 0.691)
        trim(m, 0, 0.319, z + 3.811, span + 0.176, 0.086, INK, 0.162)
        trim(m, 0, 0.336, z + 3.774, span + 0.165, 0.035, (91, 99, 170), 0.11)
        trim(m, 0, 0.344, z + 2.721, span + 0.129, 0.069, SILL, 0.158)
        if j == 14:
            sign(m, "Mayflower", 0, 0.374, z + 3.437, 5.234, 0.595, INK)
            sign(m, "Theatre", 1.076, 0.384, z + 2.942, 1.4, 0.21, (130, 48, 34))
            for u in (-2.904, 0, 2.904):
                win(m, u, z + 0.052, 1.797, 2.437, 2, 1, (127, 115, 94), 0.179)
                for v in (-0.146, 0.146):
                    trim(m, u + v, 0.238, z + 0.804, 0.03, 0.644, WHITE, 0.071)
            for i in range(3):
                trim(
                    m,
                    0,
                    0.414 + 0.286 * i,
                    z - 0.637,
                    2.097 + 0.296 * i,
                    0.627 - i * 0.135,
                    GREY,
                    0.354,
                )
        else:
            for i in range(max(1, round(span / 1.793))):
                w = span / max(1, round(span / 1.793))
                u = (i + 0.5) * w - span / 2
                if j in (11, 12, 16, 17) or i == 1:
                    trim(m, u, 0.097, z + 0.134, w - 0.134, 2.475, INK, 0.13)
                    tint = ((147, 68, 45), (76, 117, 121), (171, 127, 69))[j % 3]
                    panel(m, u, 0.132, z + 0.461, w - 0.246, 2.013, tint)
                    for k in range(4):
                        panel(
                            m,
                            u,
                            0.14,
                            z + 0.222 + k * 0.047,
                            w * (0.602 - 0.065 * k),
                            0.018,
                            IVORY,
                        )
                else:
                    win(m, u, z + 0.089, w - 0.092, 2.443, 2, 1, ZINC, 0.155)
        m.angles.pop()


def theatre(m, p, q, s):
    g = s["ground"]
    z = s["sill"]
    theatre_mass(m, p, g)
    marquee(m, q, z)
    frame(m, (-11.743, 2.573), (11.612, 2.573))
    trim(m, 0, 0.041, z + 3.752, 23.331, 14.845, CLAY, 1.569, "brick")
    trim(m, 0, 0.077, z + 7.977, 20.643, 10.283, IVORY, 0.361)
    for row in (-2, -1, 0, 1, 2):
        x = row * 4.034
        win(m, x, z + 4.317, 2.267, 3.077, 2, 1, GLASS, 0.218)
        for d in (-1, 1):
            trim(m, x + d * 1.285, 0.209, z + 4.182, 0.214, 3.506, IVORY, 0.248)
            for i in range(12):
                trim(
                    m,
                    x + d * 1.285,
                    0.241,
                    z + 4.218 + i * 0.274,
                    0.184,
                    0.069,
                    LIMESTONE,
                    0.086,
                )
        for u in (4.147, 7.554):
            trim(m, x, 0.267, z + u, 2.844, 0.172, IVORY, 0.288)
        for j in range(3):
            bottom = z + 8.686 + 3.078 * j
            win(m, x, bottom, 2.189, 1.948, 3, 1, GLASS, 0.196)
            panel(m, x, 0.269, bottom + 1.326, 2.168, 0.075, INK)
        for i in range(6):
            trim(
                m,
                x - 0.998 + i * 0.401,
                0.264,
                z + 8.197,
                0.143,
                0.213,
                LIMESTONE,
                0.176,
            )
    for i in range(6):
        x = (i - 2.5) * 4.034
        trim(m, x, 0.392, z + 7.983, 0.708, 9.986, IVORY, 0.371)
        for v in (-1, 1):
            trim(m, x + 0.232 * v, 0.431, z + 8.214, 0.052, 9.367, LIMESTONE, 0.063)
        for level in (7.919, 17.765):
            for j in range(3):
                trim(
                    m,
                    x,
                    0.462 + j * 0.058,
                    z + level + j * 0.126,
                    0.874 + j * 0.147,
                    0.152,
                    IVORY,
                    0.391,
                )
    for h, width in ((7.871, 22.626), (18.152, 22.874), (18.717, 23.124)):
        trim(m, 0, 0.635, z + h, width, 0.187, IVORY, 0.724)
    for i in range(34):
        trim(m, (i - 16.5) * 0.635, 0.33, z + 18.326, 0.345, 0.202, IVORY, 0.253)
    m.angles.pop()
    for side in (-1, 1):
        x = side * 13.277 - 0.349
        m.box(x, 5.849, z - 1.021, 3.97, 4.971, 22.189, IVORY, "paint")
        m.box(x, 5.849, z + 21.114, 4.128, 5.131, 0.238, SILL, "paint")
        trim(m, x, -3.078, z + 7.421, 1.566, 12.227, INK, 0.311)
        for i, ch in enumerate("MAYFLOWER"):
            sign(m, ch, x, -3.047, z + 18.811 - i * 1.292, 1.195, 0.989, WHITE)
        sign(m, "Theatre", x, -3.046, z + 7.908, 1.277, 0.261, (173, 76, 48))
        for v in (5.111, 12.445, 17.221):
            win(m, x - side * 1.438, z + v, 0.547, 0.957, 1, 2, INK, -3.189)
    for x, datum in s["paving"]:
        for h, r, b, c in (
            (-0.311, 0.066, 1.338, INK),
            (0.858, 0.068, 0.074, IVORY),
            (0.997, 0.083, 0.071, DARK),
        ):
            trim(m, x, 3.091, datum + h, 2 * r, b, c, 2 * r)
        if x == -11.603:
            trim(m, x, 3.101, datum + 0.817, 0.124, 2.586, DARK, 0.122)
            trim(m, x, 3.226, datum + 2.447, 0.426, 1.188, INK, 0.326)
            for i, c in enumerate(((31, 83, 62), (86, 64, 31), (162, 43, 34))):
                m.poly(
                    [
                        (
                            x + 0.116 * np.cos(a),
                            -3.247,
                            datum + 2.645 + i * 0.372 + 0.116 * np.sin(a),
                        )
                        for a in np.arange(12) * np.pi / 6
                    ],
                    c,
                    "paint",
                )


def village(m, p, s):
    x, y, r, t = p.bounds
    z = s["sill"]
    zone(
        m,
        p,
        (x - 0.011, y - 0.054, r + 0.026, t + 0.015),
        5.154,
        s["ridge"] - 0.051,
        s["ridge"],
        ZINC,
        "paint",
        1,
    )
    trim(m, 0, 0.171, z - 2.214, r - x, 6.073, CLAY, 0.291, "brick")
    for i in range(5):
        level = z + 4.637 + i * 3.234
        trim(m, 0, 0.114, level - 0.124, r - x, 1.852, INK, 0.156)
        for j in range(26):
            u = (j - 12.5) * 1.119
            if j % 5 == 0:
                panel(m, u, 0.14, level, 1.076, 1.593, (93, 97, 107))
            else:
                win(m, u, level, 1.061, 1.618, 1, 1, DARK, 0.179)
        trim(m, 0, 0.149, level - 0.887, r - x, 0.026, GREY, 0.064)
    trim(m, 0, 0.229, z + 3.015, r - x, 0.981, DARK, 0.219)
    trim(m, 0, 0.257, z + 3.062, 16.711, 0.861, (152, 96, 58), 0.148)
    sign(m, "THE MAYFLOWER VILLAGE", 0, 0.288, z + 3.449, 15.228, 0.557, IVORY)
    for side in (-1, 1):
        win(m, side * 5.064, z + 0.119, 4.032, 2.241, 4, 2, INK, 0.346)
        win(m, side * 10.866, z + 0.141, 4.982, 2.348, 5, 2, INK, 0.361)
        trim(m, side * 2.118, 0.298, z + 1.562, 0.487, 0.727, DARK, 0.145)
        panel(m, side * 2.118, 0.348, z + 1.638, 0.377, 0.573, IVORY)
        for j in range(5):
            trim(
                m,
                side * 1.212,
                0.539 + j * 0.299,
                z - j * 0.153,
                0.056,
                1.126,
                INK,
                0.065,
            )
        for height in (0.991, 0.522):
            m.poly(
                [
                    (side * 1.212, -d, z + height - 0.514 * (d - 0.539) + dz)
                    for d, dz in (
                        (0.539, 0),
                        (1.736, 0),
                        (1.736, 0.061),
                        (0.539, 0.061),
                    )
                ],
                INK,
                "paint",
            )
        trim(m, side * 2.465, 1.159, z - 0.954, 0.921, 1.204, (129, 78, 46), 0.153)
        panel(m, side * 2.465, 1.189, z - 0.827, 0.816, 0.979, INK)
        for i in range(5):
            panel(
                m,
                side * 2.465,
                1.211,
                z - 0.646 + i * 0.106,
                0.487 + 0.119 * (i % 2),
                0.023,
                IVORY,
            )
    win(m, 0, z, 1.932, 2.487, 2, 1, INK, 0.305)
    for j in range(5):
        trim(m, 0, 0.639 + 0.303 * j, z - 1.46, 2.413, 1.461 - j * 0.153, GREY, 0.336)


def norman(m, u, z, w, h):
    r = w * 0.5
    trim(m, u, 0.131, z, w, h, GLASS, 0.19)
    for d in (-1, 1):
        trim(m, u + d * (r + 0.099), 0.214, z, 0.194, h, IVORY, 0.244)
        trim(m, u + d * (r + 0.099), 0.24, z + h - 0.139, 0.291, 0.156, IVORY, 0.288)
    trim(m, u, 0.252, z - 0.171, w + 0.774, 0.196, IVORY, 0.276)
    arch(m, u, z + h, w, r, 0.214, IVORY, GLASS, 0.218)
    arch(m, u, z + h, w + 0.445, r + 0.222, 0.205, LIMESTONE, GLASS, 0.142)
    for i in range(1, 4):
        trim(m, u + (i - 2) * w * 0.242, 0.18, z, 0.044, h - 0.011, DARK, 0.065)


def church(m, p, s):
    x, y, r, t = p.bounds
    z = s["ground"]
    # The surveyed nave ridge is offset from the polygon centre towards the north aisle.
    zone(
        m,
        p.intersection(sh.box(x - 0.128, -0.05, 6.11, 7.589)),
        (x - 0.038, -0.05, 6.058, 15.228),
        z - 2.142,
        z + 4.982,
        z + 12.947,
        LIMESTONE,
        "paint",
        1,
    )
    zone(
        m,
        p.intersection(sh.box(x - 0.142, 7.589, 6.142, 12.329)),
        (x - 0.038, 2.849, 6.058, 12.329),
        z - 2.142,
        z + 8.032,
        z + 12.947,
        LIMESTONE,
        "paint",
        1,
    )
    zone(
        m,
        p,
        (6.058, -0.04, r + 0.048, 12.37),
        z - 2.276,
        z + 5.994,
        z + 10.907,
        LIMESTONE,
        "paint",
        1,
    )
    zone(
        m,
        p,
        (x - 0.051, 12.329, 6.058, t + 0.036),
        z - 2.427,
        z + 5.556,
        z + 6.476,
        LIMESTONE,
        "paint",
        1,
    )
    zone(
        m,
        p,
        (-10.138, y - 0.012, -5.914, -0.05),
        z - 2.735,
        z + 4.443,
        z + 6.693,
        LIMESTONE,
        "paint",
        0,
    )
    for j in range(7):
        u = -17.937 + j * 3.957
        trim(m, u, 0.38, z - 1.691, 0.47, 7.122, LIMESTONE, 0.497)
        for h in (1.107, 4.579):
            trim(m, u, 0.431, z + h, 0.673, 0.184, IVORY, 0.561)
        if j in (2, 6):
            continue
        norman(m, u + 1.937, z + 1.314, 1.787, 2.266)
    trim(m, -5.972, 0.257, z + 4.948, 24.154, 0.234, IVORY, 0.299)
    for j in range(51):
        trim(m, -17.967 + j * 0.482, 0.273, z + 4.673, 0.196, 0.286, IVORY, 0.347)
    for j in range(3):
        frame(m, p.exterior.coords[7 + j], p.exterior.coords[8 + j])
        if j == 1:
            norman(m, 0, z + 1.576, 1.227, 2.194)
        else:
            norman(m, 0, z + 1.731, 1.228, 2.134)
        m.angles.pop()
    frame(m, (-10.074, -1.88), (-6.07, -1.88))
    norman(m, 0, z + 0.043, 1.823, 2.217)
    trim(m, 0, 0.127, z + 3.816, 0.507, 0.595, INK, 0.211)
    for k in range(7):
        trim(m, 0, 0.529 + 0.273 * k, z - 1.938, 2.307, 1.953 - 0.156 * k, IVORY, 0.31)
    trim(m, 1.692, 0.264, z + 1.912, 0.724, 2.457, INK, 0.329)
    for j, ch in enumerate("PAPILLON"):
        sign(m, ch, 1.692, 0.283, z + 4.112 - j * 0.277, 0.368, 0.218, WHITE)
    m.angles.pop()
    # The end elevation shows a circular light over three Romanesque lights.
    frame(m, (x, 12.23), (x, 0.116))
    for u in (-1.872, 0, 1.872):
        norman(m, u, z + 4.227, 0.97, 2.931)
    norman(m, 0, z + 0.139, 1.814, 2.459)
    for rad, c, d in ((0.93, IVORY, 0.205), (0.687, GLASS, 0.227)):
        m.poly(
            [
                (rad * np.cos(a), -d, z + 9.772 + rad * np.sin(a))
                for a in np.arange(24) * np.pi / 12
            ],
            c,
            "paint",
        )
    m.angles.pop()
    # Rhenish helm. Four gables rise into a folded spire on the NW corner.
    cx, cy = -15.997, 14.295
    m.box(cx, cy, z + 4.836, 4.034, 4.031, 11.121, LIMESTONE, "paint")
    for h in (9.778, 11.624, 15.854):
        m.box(cx, cy, z + h, 4.294, 4.298, 0.173, IVORY, "paint")
    corners = [
        (cx + i * 2.021, cy + j * 2.021)
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    top = (cx, cy, z + 25.036)
    for a, b in pairwise(corners + [corners[0]]):
        u, v = np.mean([a, b], axis=0)
        peak = (u, v, z + 18.798)
        m.poly([(*a, z + 15.944), (*b, z + 15.944), peak], LIMESTONE, "paint")
        m.poly([(*a, z + 15.944), peak, top], SLATE, "tile")
        m.poly([peak, (*b, z + 15.944), top], SLATE, "tile")
        frame(m, a, b)
        for u in (-0.714, 0.714):
            norman(m, u, z + 12.164, 0.743, 2.272)
        m.angles.pop()


def build(m, key):
    s = STUDY[key]["design"]
    _, cen, ax = locality(s)
    q = (outlines()[key] - cen) @ ax
    p = sh.Polygon(q)
    frame(m, s["a"], s["b"])
    if s["style"] == "theatre":
        theatre(m, p, q, s)
    elif s["style"] == "village":
        village(m, p, s)
    else:
        church(m, p, s)
    m.angles.pop()
