"""Bugle Street offices, looking east. Red Funnel lettering in the 2014 and 2022 survey views."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from old_landmarks import tube
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

RED = (155, 74, 49)
STONE = (208, 187, 152)
WHITE = (214, 211, 199)
LEAD = (73, 72, 72)
INK = (39, 37, 38)
PILLAR = (199, 196, 178)
WINGS = ("way/184117658", "way/184117655", "way/184117656")
KEYS = REPLACE = set(WINGS)


@lru_cache
def survey():
    return {
        r["id"]: r
        for r in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if r["id"] in KEYS
    }


def shop(m, p, w):
    # View into covered service recess. Leave the drive exclusions intact.
    tunnel = sh.box(9, -0.5, 11.93, 5.18)
    prism(m, p.difference(tunnel), -1.31, 3.77, RED, "brick", roof=None)
    prism(m, p, 3.77, 10.45, RED, "brick")
    m.box(10.41, 2.58, 3.64, 3.14, 5.21, 0.163, INK)
    for x in np.linspace(1.013, 8.027, 5):
        opening(m, x, 0.113, 0.978, 1.037, 2.281, 1, 2, WHITE)
        m.box(x, -0.219, 1.743, 1.061, 0.027, 1.43, (94, 42, 43))
    m.box(w * 0.5, -0.163, 3.766, w, 0.412, 0.837, (158, 151, 139))
    for x in np.linspace(0.961, w - 0.946, 6):
        opening(m, x, 0.417, 4.68, 1.662, 3.214, 1, 2, WHITE)
        opening(m, x, 0.078, 8.328, 1.449, 1.437, 4, 3, WHITE)
    for x in np.linspace(0.156, w - 0.156, 7):
        m.box(x, -0.279, 4.429, 0.241, 0.638, 3.922, WHITE)
    m.box(w / 2, -0.215, 8.019, w + 0.038, 0.714, 0.3, WHITE)
    m.box(w * 0.5, -0.219, 4.452, w, 0.672, 0.24, WHITE)
    for i, x in enumerate([8.921, 9.297]):
        m.box(x, -0.08, 1.389, 0.331, 0.155, 0.473, ((58, 70, 126), (140, 51, 49))[i])
        for z in (1.561, 1.664, 1.752):
            m.box(x, -0.161, z, 0.241, 0.043, 0.031, WHITE)
    m.box(w - 0.24, -0.08, -0.914, 0.534, 0.692, 4.523, WHITE)
    m.box(w - 0.24, -0.09, 3.568, 0.682, 0.74, 0.177, WHITE)
    tube(
        m,
        w - 0.24,
        -0.092,
        [(3.73, 0.232), (3.87, 0.138), (4.14, 0.294), (4.337, 0.217), (4.43, 0.043)],
        WHITE,
        12,
    )


def central(m, p, w):
    prism(m, p, -1.08, 10.411, RED, "brick", axis=1, ridge=4.131, rise=0.397)
    for i in range(5):
        x = 1.241 + i * 2.119
        opening(m, x, 0.095, 0.652, 1.173, 2.591, 2, 3, STONE)
        opening(m, x, 0.09, 4.86, 1.228, 2.469, 2, 3, STONE)
        for s in (-1, 1):
            m.box(x + s * 0.693, -0.13, 0.454, 0.17, 0.29, 2.927, STONE)
    for x in (0.17, 10.254, 12.774):
        for z in np.arange(0.037, 7.62, 0.538):
            m.box(x, -0.104, z, 0.48 if z % 1 > 0.5 else 0.334, 0.254, 0.265, STONE)
    m.box(w / 2, -0.188, 3.512, w, 0.465, 1.052, STONE)
    m.box(11.54, -0.076, -0.391, 2.236, 0.255, 3.899, STONE)
    opening(m, 11.54, 0.261, 0.002, 1.7, 3.168, 2, 2, INK)
    for x in [10.477, 12.623]:
        m.box(x, -0.336, -0.39, 0.318, 0.711, 3.981, STONE)
    logo(m, "RED FUNNEL GROUP", 11.723, 0.63, 4.042, 6.973, 0.508, INK, None)
    m.box(10.7, -0.245, 7.782, 4.587, 0.663, 0.266, STONE)
    for x in np.arange(8.72, 12.88, 0.27):
        m.box(x, -0.244, 7.539, 0.133, 0.61, 0.275, STONE)
    for x in [2.23, 6.09]:
        m.box(x, 1.694, 8.546, 1.82, 2.362, 1.652, LEAD, "tile")
        opening(m, x, -0.469, 8.699, 1.358, 1.247, 3, 3, WHITE)


def north(m, p, w):
    prism(m, p, -1.16, 10.38, RED, "brick")
    for i in range(11):
        x = 0.786 + i * (w - 1.572) / 10
        opening(m, x, 0.055, 0.493, 0.817, 2.616, 1, 2, INK)
        opening(m, x, 0.068, 8.189, 0.87, 1.539, 1, 2, INK)
    m.box(w * 0.5, -0.249, 3.278, w, 0.58, 4.64, ZINC)
    for x in np.linspace(0.173, w - 0.173, 61):
        m.box(x, -0.546, 3.33, 0.032, 0.033, 4.445, (64, 57, 57))
    for x in np.linspace(0.506, w - 0.506, 14):
        opening(m, x, 0.627, 4.238, 0.951, 2.854, 1, 2, ZINC)


ZINC = (102, 100, 99)


def build(m, key):
    idx = WINGS.index(key)
    r = survey()[key]
    q = np.array(r["outline"][0])
    i = (8, 5, 2)[idx]
    a = q[i]
    u = q[i + 1] - a
    w = np.linalg.norm(u)
    u = u / w
    p = sh.Polygon((q - a) @ np.stack([u, [-u[1], u[0]]]).T)
    site = Site(*a, r["ground"], math.atan2(u[1], u[0]))
    (shop, central, north)[idx](site, p, 12.26 if not idx else w)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
