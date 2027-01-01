"""The three low, garage-fronted houses and the taller return at Hill Lane."""

import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from city_westplots import roof
from port_canal import trim
from precinct_north import rod
from west_high import win

STUDY = json.loads(Path("studies/city-pass/hilllane.json").read_bytes())
KEYS = REPLACE = set(STUDY)
FIRE = (135, 72, 52)
RUST = (117, 65, 46)
SLATE = (88, 66, 56)
DARK = (66, 46, 39)
WHITE = (212, 209, 200)
GLASS = (91, 103, 112)
BAND = (139, 117, 109)


def bars(m, x, g):
    for s in (-1, 1):
        centre = x + s * 0.459
        half = 0.445
        bottom = g + 0.106
        for u in np.linspace(centre - half, centre + half, 6):
            rod(m, (u, -5.523, bottom), (u, -5.523, bottom + 0.819), 0.014, WHITE, 4)
        for h in [bottom, bottom + 0.819]:
            rod(
                m,
                (centre - half, -5.523, h),
                (centre + half, -5.523, h),
                0.018,
                WHITE,
                4,
            )
        for v in [0.27, 0.565]:
            t = np.linspace(0, math.tau, 11)
            ring = np.column_stack(
                [
                    centre + 0.129 * np.cos(t),
                    np.full_like(t, -5.527),
                    bottom + v + 0.147 * np.sin(t),
                ]
            )
            for a, b in zip(ring, ring[1:]):
                rod(m, a, b, 0.012, WHITE, 4)


def garage(m, g, colour, gate):
    left, right = 0.169, 3.051
    mid = 1.61
    for a, b in [(left, mid), (mid, right)]:
        roof(
            m,
            sh.box(a, -5.695, b, 0.049),
            g - 0.474,
            lambda x, y: 17.873 - 0.557 * abs(x - mid),
            RUST,
            SLATE,
            "brick",
        )
        rod(
            m,
            (a, -5.792, 17.91 - 0.557 * abs(a - mid)),
            (b, -5.792, 17.91 - 0.557 * abs(b - mid)),
            0.083,
            DARK,
        )
    trim(m, mid, 5.752, g - 0.046, 2.568, 2.293, DARK, 0.174)
    trim(m, mid, 5.784, g + 0.015, 2.411, 2.155, colour, 0.171)
    for x in np.arange(0.541, 2.805, 0.126):
        trim(
            m, x, 5.79, g + 0.03, 0.013, 2.099, (159, 151, 145) if gate else RUST, 0.111
        )
    m.poly(
        [(left, -5.718, 17.021), (right, -5.718, 17.021), (mid, -5.718, 17.852)],
        WHITE,
        "paint",
    )
    for x in [0.79, mid, 2.43]:
        trim(m, x, 5.76, 17.009, 0.069, 0.889 - 0.557 * abs(x - mid), DARK, 0.125)
    trim(m, mid, 5.742, 16.947, 2.956, 0.093, DARK, 0.146)
    m.angles.append((math.pi * 0.5, right, -5.695))
    win(m, 4.177, g + 1.021, 1.076, 0.921, 2, 1, WHITE, 0.084, GLASS)
    trim(m, 0.651, 0.074, g + 1.658, 0.312, 0.163, WHITE)
    m.angles.pop()
    if gate:
        bars(m, 4.084, g)
    else:
        trim(m, 5.046, 5.542, g - 0.151, 0.186, 1.067, RUST, 0.21, "brick")


def openings(m, x, h, w):
    win(m, x, h, w, 1.154, 1 if w < 0.86 else 2, 1, WHITE, 0.107, GLASS)
    trim(m, x, 0.162, h + 0.874, w, 0.043, WHITE, 0.136)
    trim(m, x, 0.145, h - 0.163, w + 0.156, 0.105, DARK, 0.172, "brick")


def build(m, key):
    r = STUDY[key]
    xy = np.asarray(r["outline"])
    i = r["edge"]
    o = xy[i]
    u = xy[i + 1] - o
    width = np.linalg.norm(u)
    u /= width
    q = (xy - o) @ np.array([u, [-u[1], u[0]]]).T
    m.angles.append((math.atan2(u[1], u[0]), *o))
    number = r["record"]
    offset = number == 4971
    g = 14.683 if not offset else 14.731
    crest, z, fall = (5.294, 23.242, 0.771) if offset else (4.426, 22.227, 0.679)
    for a, b in [(-1, crest), (crest, 12)]:
        roof(
            m,
            sh.Polygon(q).intersection(sh.box(-1, a, 8, b)),
            g - 0.757,
            lambda x, y: z - fall * abs(crest - y),
            FIRE,
            SLATE,
            "brick",
        )
    for rear in [False, True]:
        if rear:
            m.angles.append((math.pi, width, q[:, 1].max()))
        trim(m, width / 2, 0.053, g + 2.716, width, 0.168, BAND, 0.143)
        eave = z - fall * (q[:, 1].max() - crest if rear else crest)
        trim(m, width / 2, 0.194, eave - 0.148, width, 0.154, DARK, 0.246)
        openings(m, 1.561, g + 3.108, 1.516 if rear or offset else 0.596)
        openings(m, width - 1.573, g + 3.108, 1.474)
        x = 2.855 if rear else 3.625
        trim(m, x, 0.093, g - 0.261, 1.018, 2.475, DARK, 0.172)
        win(m, x, g + 0.912, 0.826, 1.097, 1, 1, WHITE, 0.125)
        openings(m, 1.677 if rear or offset else 4.664, g + 0.763, 0.867)
        if rear:
            trim(m, 3.489, 1.251, g + 2.424, 2.543, 0.166, SLATE, 1.281)
            openings(m, 4.142, g + 0.822, 1.077)
        rod(
            m,
            (width - 0.113, -0.148, g - 0.283),
            (width - 0.113, -0.148, eave - 0.032),
            0.043,
            DARK,
        )
        if rear:
            m.angles.pop()
    if not offset:
        garage(m, g, WHITE if number == 4948 else DARK, number == 4948)
    m.angles.pop()
