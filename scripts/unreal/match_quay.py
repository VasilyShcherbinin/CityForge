"""Passenger terminal and High Street vault in Southampton's Town Quay district."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from port_canal import trim
from precinct_north import frame, logo, panel, rod
from west_bugle import zone

TERMINAL = "way/37375880"
VAULT = "way/183691397"
KEYS = REPLACE = {TERMINAL, VAULT}

GREY = (171, 173, 172)
WHITE = (223, 221, 208)
RED = (178, 29, 37)
INK = (38, 42, 46)
IRON = (67, 69, 67)
BLUE = (38, 74, 97)
YELLOW = (205, 163, 52)
LIME = (168, 153, 126)
MORTAR = (112, 106, 92)


@lru_cache
def plans():
    return {
        v["id"]: np.array(v["outline"][0])
        for v in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
        if v["id"] in KEYS
    }


def local(key):
    q = plans()[key]
    i = 9 if key == TERMINAL else 1
    a = q[i]
    u = q[i + 1] - a
    u /= np.linalg.norm(u)
    rot = np.stack([u, [-u[1], u[0]]])
    return a, rot, (q - a) @ rot.T


def rubble(m, w, rng, main):
    # Broken courses of limestone rubble, with local chips and slight
    # projection changes. Preserve the dressed stone around the openings.
    for row in range(30):
        z = 2.61 + row * 0.145
        left = -w / 2
        while left < w / 2 - 0.089:
            width = min(rng.uniform(0.102, 0.386), w / 2 - left)
            centre = left + width / 2
            left += width
            shade = int(rng.integers(-26, 26))
            colour = tuple(int(v + shade) for v in LIME)
            h = rng.uniform(0.126, 0.16) if row < 29 else rng.uniform(0.095, 0.273)
            d = rng.uniform(0.03, 0.093)
            if main and (
                (-0.14 < centre < 1.884 and z < 6.36)
                or (-1.64 < centre < -0.929 and z < 5.91)
            ):
                continue
            x = centre
            w2 = width * 0.487
            base = z + rng.uniform(-0.019, 0.014)
            chip = rng.uniform(0.016, 0.042)
            edge = [
                (x - w2, base + chip),
                (x - w2 + chip, base),
                (x + w2 - chip, base + 0.006),
                (x + w2, base + h - chip),
                (x + w2 - chip, base + h),
                (x - w2 + 0.007, base + h - 0.004),
            ]
            face = [(a, -d, b) for a, b in edge]
            for a, b in zip(face, face[1:] + face[:1], strict=True):
                m.poly([a, b, (x, -d - 0.014, base + h * 0.495)], colour, "stone")
                m.poly(
                    [a, (a[0], 0.004, a[2]), (b[0], 0.004, b[2]), b], colour, "stone"
                )


def fence(m, length, base):
    for z in [base + 0.32, base + 1.719]:
        m.box(0, -0.104, z, length, 0.044, 0.046, IRON, "paint")
    for x in np.linspace(-length * 0.5, length * 0.5, round(length / 0.143)):
        rod(m, (x, -0.103, base - 0.33), (x, -0.103, base + 1.931), 0.019, INK, 5)
        rod(m, (x, -0.103, base + 1.904), (x, -0.103, base + 1.991), 0.036, INK, 5)
    for x in np.linspace(-length * 0.5, length * 0.5, max(2, round(length / 2.13) + 1)):
        m.box(x, -0.108, base - 0.25, 0.098, 0.081, 2.38, IRON, "paint")


def vault(m, p):
    zone(m, sh.Polygon(p), (-1, -1, 21, 10), 1.94, 6.824, 6.824, MORTAR, "stone")
    rng = np.random.default_rng(183691397)
    for a, b in [(3, 4), (4, 5), (0, 1), (1, 3)]:
        w = frame(m, p[a], p[b])
        rubble(m, w, rng, a == 3)
        if a == 3:
            # Eastern end. The surviving window is south of the entrance.
            trim(m, 0.878, 0.166, 3.276, 1.77, 2.948, INK, 0.188)
            for i in range(11):
                trim(
                    m,
                    0.878 + (i - 5) * 0.146,
                    0.201,
                    3.341,
                    0.138,
                    2.75,
                    (55 + i % 4 * 4, 43 + i % 3 * 4, 33),
                    0.083,
                )
            trim(m, 0.875, 0.279, 6.063, 2.141, 0.287, (91, 82, 67), 0.303, "stone")
            for x in [-0.051, 1.801]:
                for j in range(6):
                    trim(
                        m,
                        x,
                        0.24,
                        3.42 + j * 0.437,
                        0.226,
                        0.417,
                        (164, 148, 121),
                        0.264,
                        "stone",
                    )
            for z in [4.18, 5.19, 5.832]:
                trim(m, 0.878, 0.236, z, 1.624, 0.059, INK, 0.065)
            trim(m, 0.38, 0.267, 5.039, 0.127, 0.089, YELLOW)
            trim(m, -1.21, 0.132, 4.314, 0.88, 1.467, LIME, 0.17, "stone")
            trim(m, -1.21, 0.154, 4.497, 0.497, 1.048, INK)
            for x in [-1.32, -1.11]:
                rod(m, (x, -0.173, 4.48), (x, -0.173, 5.58), 0.021, IRON, 6)
        if a == 4:
            fence(m, w, 3.09)
        m.angles.pop()
    w = frame(m, (19.875, 7.818), (19.875, 10.763))
    fence(m, w, 2.881)
    m.angles.pop()


def glazing(m, x, z, w, h, d=0.147):
    trim(m, x, d, z, w, h, INK, d + 0.08)
    panel(m, x, d + 0.008, z + 0.089, w - 0.139, h - 0.157, (71, 86, 90), "glass")
    panel(m, x, d + 0.026, z, 0.079, h, IRON)


def entrance(m):
    for d, z, h in [(0.278, 6.481, 0.391), (0.263, 9.482, 0.306)]:
        trim(m, 0, d, z, 19.821, h, RED, d + 0.033)
    for x in [-6.42, -3.55, -0.74]:
        rod(m, (x, -0.111, 8.27), (x, -0.235, 8.27), 0.311, INK, 18)
        rod(m, (x, -0.235, 8.27), (x, -0.255, 8.27), 0.247, (45, 61, 71), 18, "glass")
    glazing(m, -8.173, 8.164, 2.386, 1.077)
    for x in [1.382, 4.31]:
        trim(m, x, 0.181, 6.87, 0.117, 2.729, RED, 0.21)
        trim(m, x, 0.103, 3.26, 0.116, 3.204, INK, 0.11)
    trim(m, 2.842, 0.172, 6.856, 2.8, 2.63, WHITE, 0.222)
    logo(m, "RED FUNNEL", 2.842, 0.206, 8.176, 2.416, 0.387, INK, None)
    for x, h, c in [(2.691, 0.234, BLUE), (2.965, 0.347, RED)]:
        trim(m, x, 0.192, 8.554, 0.267, h, c)
    logo(m, "Ticket Office", 2.842, 0.324, 6.656, 2.621, 0.271, WHITE, None)
    glazing(m, 2.84, 3.402, 2.511, 2.62)
    for x in [2.691, 2.995]:
        trim(m, x, 0.274, 4.172, 0.041, 0.706, GREY)
    for x in [1.396, 4.302]:
        m.box(x, -0.601, 3.25, 0.104, 0.12, 2.796, RED, "paint")
        m.box(x, -1.17, 3.25, 0.092, 0.093, 2.785, RED, "paint")
    trim(m, 2.849, 1.355, 5.967, 3.204, 0.24, RED, 1.381)
    logo(m, "Welcome", 2.849, 1.367, 6.082, 1.652, 0.171, WHITE, None)
    for x in [0.45, 5.12]:
        trim(m, x, 0.212, 4.691, 0.849, 1.024, WHITE, 0.24)
        for z in [4.791, 4.942, 5.094, 5.251]:
            panel(m, x, 0.228, z, 0.809, 0.113, RED)
    for x in [1.39, 2.32, 3.244, 4.311]:
        rod(m, (x, -1.181, 3.29), (x, -1.181, 4.479), 0.031, RED, 6)
    for z in [3.97, 4.449]:
        rod(m, (1.39, -1.181, z), (4.311, -1.181, z), 0.028, RED, 6)
    logo(m, "Foot Passengers", 2.84, 1.231, 4.246, 2.75, 0.39, WHITE, RED)
    m.box(5.881, -0.632, 3.21, 0.486, 0.52, 1.268, INK, "paint")
    trim(m, 5.881, 0.911, 4.081, 0.486, 0.076, RED)
    for x in np.arange(-8.28, -2.04, 1.147):
        for s in [-1, 1]:
            rod(
                m,
                (x + s * 0.41, -1.361, 2.969),
                (x + s * 0.41, -1.361, 4.147),
                0.037,
                IRON,
                7,
            )
        rod(m, (x - 0.41, -1.361, 4.147), (x + 0.41, -1.361, 4.147), 0.038, IRON, 7)


def terminal(m, p):
    poly = sh.Polygon(p)
    for rect, top in [
        ((-1, -1, 28.6, 34.62), 6.677),
        ((28.6, -1, 49, 12), 9.743),
        ((-1, 34.62, 11, 48), 6.431),
        ((-1, 48, 11, 57), 5.98),
    ]:
        zone(m, poly, rect, 2.118, top, top, GREY, "paint")
    w = frame(m, p[0], p[1] + (p[2] - p[1]) * 0.247)
    for x in np.linspace(-w * 0.49, w * 0.49, 21):
        trim(m, x, 0.093, 3.07, 0.048, 6.495, (143, 143, 145))
    entrance(m)
    m.angles.pop()
    for a, b, top in [
        (p[11], p[12], 9.738),
        ((28.6, 0), p[11], 9.738),
        (p[9], (28.6, 0), 6.68),
        (p[7], p[9], 6.38),
        (p[2], p[3], 6.68),
        (p[5], p[6], 6.64),
    ]:
        w = frame(m, a, b)
        trim(m, 0, 0.201, top - 0.241, w, 0.268, RED, 0.224)
        if top > 8:
            trim(m, 0, 0.144, 6.464, w, 0.289, RED, 0.17)
            for x in np.arange(-w * 0.5 + 0.814, w * 0.5, 2.821):
                glazing(m, x, 8.061, 1.25, 1.132)
        else:
            for x in np.linspace(-w * 0.49, w * 0.49, round(w / 0.29)):
                panel(m, x, 0.038, 3.06, 0.024, top - 3.36, WHITE)
        m.angles.pop()
    w = frame(m, p[5], p[6])
    for j in range(14):
        x = w * ((j + 0.5) / 14 - 0.5)
        glazing(m, x, 3.66, 2.91, 2.722)
        trim(m, x, 0.167, 3.151, 2.986, 0.535, RED, 0.182)
        if j in (2, 3, 4, 5):
            col = [BLUE, RED, IRON, TEAL][j - 2]
            trim(m, x, 0.201, 3.783, 2.77, 2.359, col)
            logo(
                m,
                ["Sail away", "Isle of Wight", "Cowes", "Red Funnel"][j - 2],
                x,
                0.22,
                5.461,
                2.428,
                0.282,
                WHITE,
                None,
            )
            for k in range(3):
                panel(m, x, 0.219, 4.8 + k * 0.105, 1.39, 0.041, WHITE)
        if j in (6, 9):
            for k in range(3):
                m.box(
                    x,
                    -0.663 + k * 0.158,
                    2.712,
                    2.12,
                    1.379 - k * 0.347,
                    0.584 + 0.19 * k,
                    YELLOW,
                    "paint",
                )
    m.angles.pop()


TEAL = (33, 109, 103)


def blockers():
    a, rot, _ = local(TERMINAL)
    posts = [(x, 11.63, 0.398) for x in np.arange(40.38, 46.87, 0.398)]
    posts.extend((x, 11.441, 0.279) for x in np.arange(30.82, 36.63, 0.436))
    posts.extend(
        (x, y, 0.435)
        for x in [10.22, 10.68]
        for y in [32.86, 33.42, 33.95, 34.48, 41.84, 42.37, 42.9, 43.43]
    )
    pts = [(*map(float, a + [x, y] @ rot), r) for x, y, r in posts]
    a, rot, _ = local(VAULT)
    return pts + [
        (*map(float, a + [19.93, y] @ rot), 0.27) for y in np.linspace(8.18, 10.69, 7)
    ]


def build(m, key):
    a, rot, p = local(key)
    m.angles.append((math.atan2(rot[0, 1], rot[0, 0]), *a))
    if key == TERMINAL:
        terminal(m, p)
    else:
        vault(m, p)
    m.angles.pop()
