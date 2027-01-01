"""Cross House ferry shelter, matched to May 2024 EA returns.
All local dimensions and ODN levels in metres. The original mapped rings
and both reference surveys are left intact. See crosshouse.json.
"""

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_westplots import rod, roof, strip

STUDY = json.loads(Path("studies/city-pass/crosshouse.json").read_bytes())
KEYS = REPLACE = set(STUDY)


def outlines():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: np.array(r["outline"][0])
        for r in data["buildings"] + data["extension"]
        if r["id"] in KEYS
    }


CENTRE = (158.54, 465.90)
DARK = (49, 46, 43)
IRON = (52, 52, 55)
STONE = (168, 157, 130)
BUFF = (191, 177, 151)
PALE = (201, 192, 170)
MORTAR = (120, 109, 89)
EDGE = (126, 116, 101)
TIMBER = (124, 107, 83)
N = 48


def pt(r, i, z):
    a = i * math.tau / N
    return (r * math.cos(a), r * math.sin(a), z)


def turn(m, profile, c, role="paint"):
    for (r, z), (s, w) in pairwise(profile):
        for j in range(N):
            m.poly(
                [pt(r, j, z), pt(r, j + 1, z), pt(s, j + 1, w), pt(s, j, w)], c, role
            )


def pavement(m):
    # Setts run out from the circular platform to the road kerb.
    kerb = [
        (-3.96, -3.06),
        (0.184, -3.06),
        (1.34, -1.71),
        (2.432, -0.526),
        (2.556, 0.191),
        (2.831, 1.062),
        (3.833, 2.561),
        (3.833, 4.056),
        (-3.96, 4.056),
    ]

    def top(x, y):
        return 2.927 - 0.019 * x - 0.009 * y

    roof(m, sh.Polygon(kerb), 2.514, top, (120, 109, 90), (141, 129, 108), "stone")
    for a, b in pairwise(kerb[1:8]):
        rod(m, (*a, top(*a) - 0.047), (*b, top(*b) - 0.047), 0.078, EDGE, 6, "stone")
    for ring in range(2):
        r = 2.02 + ring * 0.166
        for j in range(N):
            x, y, _ = pt(r + 0.201, j + 0.5, 0)
            if not sh.Polygon(kerb).covers(sh.Point(x, y)):
                continue
            polygon = []
            for d, k in [
                (r, j + 0.035),
                (r, j + 0.969),
                (r + 0.152, j + 0.969),
                (r + 0.152, j + 0.035),
            ]:
                u, v, _ = pt(d, k, 0)
                polygon.append((u, v, top(u, v) + 0.027))
            m.poly(
                polygon,
                [MORTAR, EDGE, (132, 117, 89), (157, 140, 117)][(3 * j + ring) % 4],
                "stone",
            )
    turn(
        m, [(2.01, 2.641), (2.01, 3.031), (1.955, 3.056), (0.05, 3.056)], STONE, "stone"
    )


def wall(m):
    def block(x, y, z, w, d, h, c):
        m.box(x, y, z, w, d, h, c, "stone")

    block(1.01, 0, 3.023, 1.934, 0.35, 2.036, MORTAR)
    for i in range(7):
        z = 3.067 + i * 0.283
        block(1.815, 0, z, 0.318, 0.421, 0.267, PALE if i in (1, 4, 6) else BUFF)
        start = 0.194
        for j, u in enumerate(
            (0.507, 0.969, 1.334, 1.662) if i % 2 else (0.751, 1.182, 1.662)
        ):
            block(
                (start + u) * 0.5,
                0,
                z + 0.007,
                u - start - 0.013,
                0.391,
                0.245,
                [STONE, BUFF, (153, 144, 123)][(j + i) % 3],
            )
            start = u
    block(1.009, 0, 4.993, 1.945, 0.44, 0.095, PALE)
    # Low stone seat with pale edge and two bearings, and enlarged end plinth.
    block(1.069, 0.399, 3.398, 1.365, 0.438, 0.136, BUFF)
    for x in (0.63, 1.446):
        block(x, 0.388, 3.043, 0.31, 0.448, 0.361, STONE)
    block(1.749, 0, 3.045, 0.41, 0.696, 0.378, STONE)
    block(1.765, 0, 3.398, 0.471, 0.738, 0.119, BUFF)
    block(1.674, -0.004, 3.518, 0.344, 0.467, 0.179, STONE)
    # Timber corner support is distinct from the four masonry walls.
    strip(m, 1.319, 1.319, 3.032, 0.122, 0.122, 2.093, TIMBER)
    strip(m, 1.319, 1.319, 3.045, 0.169, 0.169, 0.087, EDGE)
    strip(m, 1.319, 1.319, 5.028, 0.169, 0.169, 0.126, TIMBER)
    rod(m, (1.323, 1.323, 5.062), (0, 0, 6.955), 0.068, TIMBER, 6)


def canopy(m):
    turn(m, [(2.092, 5.049), (2.147, 5.092), (2.148, 5.161), (2.107, 5.184)], DARK)
    # Observed z=7.606 - 1.178 r. Preserve the stepped laps along the cone.
    rng = np.random.default_rng(445594426)
    turn(m, [(0.029, 7.299), (2.096, 5.059)], TIMBER)
    n = 27

    def profile(t):
        r = 2.171 - 2.039 * t
        return r, 7.606 - 1.178 * r + 0.102 * max(0, 1 - 7 * t) ** 2

    for i in range(n):
        r, z = profile(i / n)
        s, w = profile((i + 1) / n)
        c = np.array((138, 79, 52)) * (0.831 + 0.223 * i / (n - 1))
        for j in range(N):
            u = j + (i % 2) * 0.5
            col = c * rng.uniform(0.87, 1.121)
            m.poly(
                [
                    pt(r, u, z),
                    pt(r, u + 1, z),
                    pt(s - 0.012, u + 1, w - 0.004),
                    pt(s - 0.012, u, w - 0.004),
                ],
                col,
                "paint",
            )
            m.poly(
                [
                    pt(r - 0.024, u, z - 0.031),
                    pt(r - 0.024, u + 1, z - 0.031),
                    pt(r, u + 1, z),
                    pt(r, u, z),
                ],
                col * 0.704,
                "paint",
            )
    turn(
        m,
        [
            (0.176, 7.39),
            (0.167, 7.472),
            (0.057, 7.516),
            (0.058, 7.55),
            (0.082, 7.578),
            (0.081, 7.66),
            (0.034, 7.697),
        ],
        IRON,
    )
    rod(m, (0, 0, 7.619), (0, 0, 8.408), 0.019, IRON)
    rod(m, (-0.229, 0, 7.881), (0.243, 0, 7.881), 0.016, IRON)
    m.poly(
        [(-0.268, 0.003, 7.86), (-0.216, 0.003, 8.219), (0.012, 0.003, 8.022)],
        IRON,
        "paint",
    )
    m.poly(
        [(0.227, 0.003, 7.872), (0.073, 0.003, 8.052), (0.267, 0.003, 8.12)],
        IRON,
        "paint",
    )


def blockers():
    # Collision is the translated solid_ring, applied by the drive-grid pass.
    return []


def build(m, key):
    assert key in STUDY
    m.angles.append((0, *CENTRE))
    pavement(m)
    for j in range(4):
        m.angles.append((math.pi * j * 0.5 + 0.28, 0, 0))
        wall(m)
        m.angles.pop()
    canopy(m)
    m.angles.pop()
