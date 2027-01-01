"""Hazel Road. River yards and the Southampton Amateur Rowing Club.
Local sections are fitted to the Environment Agency May 2024 point cloud,
in metres above Ordnance Datum. Front edges run left to right from the street.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from old_holyrood import beam
from port_harbour import opening
from precinct_north import frame, logo
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/merlin.json").read_bytes())
KEYS = REPLACE = set(STUDY)
WHITE = (216, 218, 213)
STONE = (204, 191, 161)
IRON = (54, 60, 64)
RED = (147, 27, 38)
BRICK = (102, 62, 48)
SLATE = (97, 101, 99)
LIGHT = (171, 178, 184)
GLASS = (65, 89, 97)


def club(m, q):
    shape = sh.Polygon(q)
    # Low gable on the original hall and a separate, higher eastern return.
    prism(
        m,
        shape.intersection(sh.box(-20, -20, 6.55, 20)),
        1.8,
        9.037,
        STONE,
        "plain",
        1,
        -0.11,
        0.181,
        LIGHT,
    )
    prism(
        m,
        shape.intersection(sh.box(6.55, -20, 20, 20)),
        1.8,
        9.866,
        STONE,
        "plain",
        0,
        6.55,
        0.075,
        LIGHT,
    )
    for x in np.linspace(-9.97, 4.089, 6):
        m.poly(
            [
                (x + u, t, 9.084 + 0.181 * (t + 0.11))
                for u, t in (
                    (-0.34, -6.119),
                    (0.34, -6.119),
                    (0.34, -4.304),
                    (-0.34, -4.304),
                )
            ],
            SLATE,
            "paint",
        )
    frame(m, q[-2], q[-1])
    m.box(0, -0.052, 2.711, 16.27, 0.133, 1.265, IRON)
    m.box(0, -0.067, 3.974, 16.28, 0.142, 0.18, RED)
    for k in range(17):
        m.box(
            7.924,
            -0.099,
            3.14 + k * 0.251,
            0.413 if k % 2 else 0.533,
            0.238,
            0.246,
            BRICK,
            "brick",
        )
    for s in (-1, 1):
        beam(m, (s * 8.142, -0.139, 7.601), (0, -0.139, 9.047), 0.092, LIGHT)
    for x in (-5.713, -2.056):
        opening(m, x, 0.142, 4.132, 1.59, 1.542, 2, 1, WHITE, GLASS)
    # Stepped boarding below the rake and crossed club blades.
    for j in range(20):
        z = 5.82 + 0.154 * j
        span = min(7.996, (9.015 - z - 0.15) / 0.181)
        m.box(-span * 0.5, -0.109, z, span, 0.233, 0.148, WHITE, "paint")
    for s in (-1, 1):
        beam(
            m,
            (-3.64 - s * 1.375, -0.355 + s * 0.049, 6.126),
            (-3.64 + s * 1.208, -0.355 + s * 0.049, 7.688),
            0.044,
            IRON,
        )
        for t, u, col, r in ((1.2, 1.398, WHITE, 0.116), (1.398, 1.757, RED, 0.123)):
            beam(
                m,
                (-3.64 + s * t, -0.355, 6.958 + 0.605 * t),
                (-3.64 + s * u, -0.355, 6.958 + 0.605 * u),
                r,
                col,
            )

    m.box(3.781, -0.103, 3.207, 2.986, 0.242, 2.874, IRON)
    for j in range(32):
        m.box(3.781, -0.24, 3.267 + 0.086 * j, 2.842, 0.069, 0.082, RED, "paint")
    m.box(3.781, -0.221, 6.059, 3.293, 0.505, 0.133, STONE)
    m.box(3.781, -0.091, 6.428, 4.634, 0.176, 1.137, WHITE)
    for z, line in ((7.205, "SOUTHAMPTON"), (6.813, "AMATEUR ROWING CLUB")):
        logo(m, line, 3.781, 0.203, z, 4.381, 0.391, RED, None)
    m.box(0.731, -0.099, 5.269, 0.924, 0.14, 0.342, WHITE)
    for z in (5.354, 5.48):
        m.box(0.731, -0.188, z, 0.693, 0.022, 0.024, RED)
    for x in (-6.95, 1.039):
        m.box(x, -0.26, 7.245, 0.346, 0.452, 0.214, IRON)
        m.box(x, -0.497, 7.288, 0.271, 0.021, 0.118, WHITE)
    m.angles.pop()
    frame(m, q[4], q[5])
    for x in (-6, -2, 2, 6):
        opening(m, x, 0.13, 5.192, 2.144, 1.447, 3, 1, WHITE)
    m.angles.pop()


def hercules(m, q):
    # The long glass front faces the car park and river. Hazel Road is behind.
    prism(
        m,
        sh.Polygon(q),
        1.79,
        12.082,
        (186, 191, 194),
        "paint",
        1,
        -9.12,
        0.038,
        LIGHT,
    )
    m.box(0, -8.862, 11.645, 42.504, 1.424, 0.445, LIGHT, "paint")
    m.box(0, -8.986, 11.562, 42.34, 1.143, 0.085, IRON)
    for x, w in [
        (-16.937, 5.395),
        (-10.744, 5.613),
        (-5.178, 4.249),
        (10.153, 4.776),
        (16.391, 6.413),
    ]:
        for z in (4.607, 8.363):
            opening(m, x, 8.722, z, w, 1.66, max(3, round(w / 1.36)), 1, SLATE, GLASS)
            m.box(x, -8.961, z + 1.026, w, 0.054, 0.063, IRON)
        m.box(x, -9.005, 6.44, w + 0.434, 0.859, 0.099, SLATE)
        for s in (-1, 1):
            beam(
                m,
                (x + s * w * 0.353, -9.343, 6.467),
                (x + s * w * 0.353, -8.636, 6.949),
                0.023,
                IRON,
            )
    m.box(2.02, -9.048, 2.214, 8.123, 1.053, 9.847, SLATE, "paint")
    for x in (-1.693, 5.73):
        m.box(x, -9.374, 3.273, 0.75, 0.657, 8.87, LIGHT)
    m.box(2.02, -9.221, 11.987, 10.632, 2.94, 0.533, LIGHT)
    opening(m, 2.02, 9.69, 6.617, 5.057, 3.997, 4, 1, LIGHT, GLASS)
    m.box(2.02, -9.931, 9.982, 5.107, 0.071, 0.068, LIGHT)
    opening(m, 2.02, 9.692, 3.864, 5.454, 2.392, 5, 1, SLATE, GLASS)
    m.box(2.02, -9.874, 6.328, 7.438, 1.607, 0.173, LIGHT)
    # Entrance landing, three shallow steps and steel guard rails.
    m.box(2.02, -9.742, 2.174, 9.165, 1.796, 1.64, (118, 89, 73), "brick")
    for j in range(3):
        m.box(2.02, -10.779 - 0.28 * j, 2.452, 2.741, 0.291, 1.204 - j * 0.15, SLATE)
    for s in (-1, 1):
        for a in (1.445, 2.94, 4.444):
            m.pole(2.02 + s * a, -10.573, 0.047, 3.781, 4.92, LIGHT)
        for z in (4.27, 4.91):
            m.box(2.02 + s * 2.945, -10.573, z, 3.091, 0.075, 0.057, LIGHT)
            beam(
                m,
                (2.02 + s * 1.445, -10.575, z),
                (2.02 + s * 1.445, -11.487, z - 0.46),
                0.041,
                LIGHT,
            )
    # East elevation has limited evidence. Maintain storey scale and omit signage.
    m.angles.append((math.pi, 0, 8.598))
    for x in (-15, -7, 7, 15):
        for z in (5.064, 8.662):
            opening(m, x, 0.144, z, 5.47, 1.358, 4, 1, SLATE, GLASS)
    m.angles.pop()


def loading(m, x, z, w, h):
    m.box(x, -0.083, z - 0.51, w + 0.41, 0.245, h + 0.722, IRON, "paint")
    m.box(x, -0.215, z - 0.313, w, 0.097, h + 0.282, LIGHT, "paint")
    for t in np.arange(0.14, h, 0.203):
        m.box(x, -0.281, z + t, w, 0.051, 0.033, SLATE)
    m.box(x, -0.27, z + h + 0.223, w + 0.452, 0.443, 0.195, SLATE)


def yard(m, q, n):
    shape = sh.Polygon(q)
    if n == 3189:
        # Wide northern span and a lower southern span, not a centred gable.
        spans = [
            (-22, -8.434, -14.853, 13.873, 0.276),
            (-8.434, 22, 6.11, 16.239, 0.294),
        ]
        for lo, hi, peak, z, pitch in spans:
            prism(
                m,
                shape.intersection(sh.box(-32, lo, 32, hi)),
                1.811,
                z,
                LIGHT,
                "paint",
                1,
                peak,
                pitch,
                WHITE,
            )
            lo = max(lo, -21.009)
            hi = min(hi, 21.009)
            for x in np.linspace(-27.29, 27.29, 14):
                for a, b in [(lo + 0.915, peak - 0.645), (peak + 0.631, hi - 0.991)]:
                    m.poly(
                        [
                            (x + i, t, z - abs(peak - t) * pitch + 0.057)
                            for i, t in [
                                (-0.306, a),
                                (0.306, a),
                                (0.306, b),
                                (-0.306, b),
                            ]
                        ],
                        SLATE,
                        "paint",
                    )
            for a, b in [(lo, peak), (peak, hi)]:
                for x in (-31.045, 31.045):
                    beam(
                        m,
                        (x, a, z - abs(peak - a) * pitch),
                        (x, b, z - abs(peak - b) * pitch),
                        0.116,
                        SLATE,
                    )
        frame(m, q[2], q[3])
        for x in np.arange(-20, 21, 2):
            m.box(x, -0.077, 2.938, 0.072, 0.19, 8.544, SLATE)
        for x in [-14.56, -2.08, 12.16]:
            loading(m, x, 3.368, 5.132, 5.44)
        m.box(5.542, -0.196, 3.221, 1.116, 0.16, 2.248, IRON)
        m.angles.pop()
        frame(m, q[0], q[1])
        loading(m, -5.947, 3.349, 20.481, 7.422)
        opening(m, 14.68, 0.125, 4.617, 7.731, 1.662, 6, 1)
        m.angles.pop()

    elif n == 3277:
        # Roof actually turns ninety degrees at the wharf.
        for lo, hi, ridge, top, slope in [
            (-26, -11.18, -24.85, 10.972, 0.177),
            (-11.18, 8.035, -0.957, 12.668, 0.403),
            (8.035, 26, 17.328, 12.742, 0.391),
        ]:
            prism(
                m,
                shape.intersection(sh.box(lo, -12, hi, 12)),
                1.507,
                top,
                SLATE,
                "paint",
                0,
                ridge,
                slope,
                LIGHT,
            )
            for y in np.linspace(-8.44, 8.446, 5):
                for a, b in [
                    (max(lo, -25.177) + 0.97, ridge - 0.821),
                    (ridge + 0.827, min(hi, 25.17) - 0.967),
                ]:
                    if b <= a:
                        continue
                    m.poly(
                        [
                            (x, y + dy, top - abs(x - ridge) * slope + 0.045)
                            for x, dy in (
                                (a, -0.328),
                                (b, -0.328),
                                (b, 0.328),
                                (a, 0.328),
                            )
                        ],
                        IRON,
                        "paint",
                    )
        frame(m, q[2], q[3])
        loading(m, 0, 2.947, 8.496, 5.733)
        m.angles.pop()
        frame(m, q[3], q[4])
        for x in [-17.23, 1.12, 17.79]:
            loading(m, x, 2.963, 8, 5.284)
        m.angles.pop()
    elif n == 2864:
        prism(m, shape, 2, 8.708, SLATE, "paint", 1, -0.131, 0.257, IRON)
        frame(m, q[0], q[1])
        opening(m, 0, 0.12, 4.394, 4.394, 1.371, 4, 1)
        m.box(0, -0.071, 6.531, 7.49, 0.162, 0.194, WHITE)
        m.angles.pop()
        frame(m, q[1], q[2])
        opening(m, -1.268, 0.119, 4.487, 3.633, 1.221, 3, 1)
        m.box(2.715, -0.105, 3.07, 1.134, 0.193, 2.686, IRON)
        m.angles.pop()
    elif n == 2897:
        prism(m, shape, 2.041, 9.149, SLATE, "paint", 0, -3.116, 0.365, IRON)
        frame(m, q[0], q[1])
        loading(m, 2.426, 3.31, 4.277, 3.639)
        opening(m, -4.428, 0.113, 4.173, 5.882, 1.26, 5, 1)
        m.angles.pop()
        frame(m, q[1], q[2])
        opening(m, 0.036, 0.133, 4.548, 6.664, 1.072, 5, 1)
        m.angles.pop()
    else:
        raise ValueError(n)


@lru_cache(maxsize=1)
def plans():
    data = json.loads(REPORT.read_bytes())
    return {
        v["id"]: v["outline"][0]
        for v in data["extension"] + data["buildings"]
        if v["id"] in KEYS
    }


def place(m, spec, outline):
    x, y, t = spec["axes"]
    u = (math.cos(t), math.sin(t))
    q = (np.array(outline) - [x, y]) @ np.array([u, (-u[1], u[0])]).T
    site = Site(x, y, 0, t)
    n = spec["record"]
    if n == 2689:
        club(site, q)
    elif n == 3080:
        hercules(site, q)
    else:
        yard(site, q, n)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)


def build(m, key):
    place(m, STUDY[key], plans()[key])
