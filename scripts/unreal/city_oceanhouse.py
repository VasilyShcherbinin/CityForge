"""Ocean House and the adjoining trade workshops on West Quay Road.
All heights in metres ODN. Roof cuts measured in individual plan axes.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_willments import shutter
from port_canal import trim
from precinct_north import frame, logo, rod
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/oceanhouse.json").read_bytes())
KEYS = REPLACE = set(STUDY)
SHEET = (175, 178, 176)
WHITE = (206, 206, 198)
GREY = (126, 129, 131)
ROOF = (96, 99, 101)
SOOT = (56, 59, 60)
GLASS = (49, 64, 70)
BRICK = (153, 119, 86)
TEAL = (42, 93, 106)


@lru_cache(maxsize=1)
def outlines():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r["outline"][0]
        for r in data["extension"] + data["buildings"]
        if r["id"] in KEYS
    }


def window(m, x, z, w, h, colour=GLASS):
    trim(m, x, 0.228, z, w + 0.117, h + 0.126, WHITE, 0.101)
    trim(m, x, 0.244, z + 0.067, w, h, colour, 0.076, "glass")
    trim(m, x, 0.258, z - 0.041, w + 0.189, 0.092, GREY, 0.148)


def ocean_house(m, p, q):
    # High rear pair, sunken central span with roof lantern, and the
    # continuous metal-clad office overlooking West Quay Road.
    prism(
        m,
        p.intersection(sh.box(-30, -30, 30, -12.729)),
        2.164,
        10.113,
        WHITE,
        roof=GREY,
    )
    prism(
        m,
        p.intersection(sh.box(-30, -12.729, -17.335, 19.516)),
        2.142,
        9.633,
        BRICK,
        roof=GREY,
    )
    prism(
        m,
        p.intersection(sh.box(-17.335, -12.729, 30, 4.679)),
        2.173,
        8.831,
        SHEET,
        "paint",
        1,
        -5.773,
        0.128,
        ROOF,
    )
    m.box(2.134, -5.931, 8.708, 27.499, 1.191, 0.487, (125, 136, 142))
    for x in np.arange(-11.474, 15.774, 1.442):
        m.box(x, -5.931, 9.181, 0.063, 1.239, 0.064, SHEET)
    for lo, hi, r in [(-17.335, 2.433, -5.653), (2.433, 30, 13.954)]:
        prism(
            m,
            p.intersection(sh.box(lo, 4.679, hi, 27)),
            2.116,
            11.947,
            SHEET,
            "paint",
            0,
            r,
            0.122,
            GREY,
        )
    prism(
        m,
        p.intersection(sh.box(-30, 19.516, -17.335, 27)),
        2.233,
        10.626,
        SHEET,
        roof=GREY,
    )
    # The first and last edges run at slightly different angles. Do not
    # bridge the projecting office bay with an uninterrupted front.
    for j, count in [(11, 6), (13, 4), (15, 8)]:
        w = frame(m, q[j], q[j + 1])
        center = j == 13
        top = 10.271 if center else 10.142
        trim(m, 0, 0.106, 5.912, w, top - 5.912, SHEET, 0.171)
        trim(m, 0, 0.154, 5.913, w, 0.147, (95, 96, 104), 0.183)
        trim(m, 0, 0.152, top - 0.092, w + 0.051, 0.119, GREY, 0.231)
        trim(m, 0, 0.106, 2.896, w, 2.975, WHITE, 0.151)
        gap = 1.716 if center else 1.872
        for h in np.arange(-w * 0.5 + 0.122, w * 0.5, 0.193):
            trim(m, h, 0.139, 6.073, 0.029, top - 6.176, (151, 155, 154), 0.048)
        for t in range(count):
            x = (t + 0.5 - count * 0.5) * gap
            fill = GREY if center or j == 11 and t == 4 else GLASS
            window(
                m,
                x,
                7.342 if center else 7.544,
                0.827 if center else 1.479,
                1.894 if center else 1.314,
                fill,
            )
            if not center:
                trim(m, x, 0.263, 7.629, 0.051, 1.291, SHEET, 0.061)
        if center:
            for x in [-2.96, 3.086]:
                trim(m, x, 0.212, 2.847, 0.165, 3.021, GREY, 0.191)
        else:
            for x in [-w / 2 + 0.461, w / 2 - 0.427]:
                rod(m, (x, -0.183, 3.151), (x, -0.183, 9.848), 0.067, ROOF)
        m.angles.pop()
    # Shutter and contrasting brick stair return shown in the corner view.
    frame(m, q[0], q[1])
    for x in [-12.731, -6.53, 0.238, 6.857, 13.515]:
        trim(m, x, 0.134, 2.736, 0.195, 4.817, ROOF, 0.173)
    shutter(m, 9.733, 3.16, 4.524, 3.624)
    m.angles.pop()
    frame(m, q[6], q[7])
    trim(m, 0, 0.137, 2.92, w := np.linalg.norm(q[6] - q[7]), 2.735, WHITE, 0.178)
    for j in np.arange(-w * 0.45, w * 0.46, 2.119):
        trim(m, j, 0.155, 3.062, 0.046, 2.643, SHEET, 0.057)
    m.angles.pop()


def unit_n(m, p, q):
    # Low side room and narrow connection, pitched longitudinal body,
    # distinct flat entrance head on the north-west end.
    bay = sh.box(-28, -18, 17.652, 1.726)
    prism(m, p.intersection(bay), 2.224, 9.992, SHEET, "paint", 1, -6.385, 0.359, GREY)
    prism(
        m,
        p.intersection(sh.box(17.652, -18, 28, 1.726)),
        2.339,
        9.622,
        BRICK,
        "brick",
        roof=GREY,
    )
    prism(
        m,
        p.intersection(sh.box(-28, 1.726, 28, 17)),
        2.238,
        7.418,
        BRICK,
        "brick",
        roof=GREY,
    )
    frame(m, q[11], q[0])
    trim(m, 0, 0.109, 3.417, 11.548, 2.879, (59, 62, 64), 0.357)
    trim(m, 0, 0.135, 6.242, 11.571, 3.231, SHEET, 0.323)
    for u in np.arange(6.381, 9.572, 0.189):
        trim(m, 0, 0.167, u, 11.559, 0.023, GREY, 0.037)
    for i in range(9):
        window(m, (i - 4) * 1.253, 8.104, 1.104, 1.105)
    for x, w in [(-3.821, 2.163), (-1.513, 1.846), (0.441, 1.355)]:
        window(m, x, 3.976, w, 1.334)
        trim(m, x, 0.286, 4.012, 0.059, 1.325, SHEET)
    trim(m, 3.319, 0.158, 3.247, 3.179, 2.987, TEAL, 0.149)
    window(m, 3.015, 3.334, 1.814, 2.164)
    trim(m, 3.015, 0.274, 3.346, 0.069, 2.128, WHITE)
    logo(m, "RECEPTION", 3.015, 0.255, 5.958, 2.12, 0.303, WHITE, None)
    logo(m, "CHAPEL", -2.215, 0.261, 7.517, 4.816, 0.908, SOOT, None)
    logo(m, "QUAY", 2.611, 0.261, 7.517, 3.865, 0.902, TEAL, None)
    logo(m, "WORKSPACE   STUDIOS   STORAGE", 0, 0.252, 6.846, 8.348, 0.313, SOOT, None)
    trim(m, -6.983, 0.265, 4.461, 1.579, 5.09, TEAL, 0.117)
    for x in (-6.988, 6.962):
        ink = WHITE if x < 0 else TEAL
        # Draw the paired open and closed rings at the ends as tubing.
        for dx, offset in [(-0.184, 0.536), (0.184, 0.0)]:
            angles = np.linspace(offset, math.tau - offset, 19)
            for a, b in pairwise(angles):
                rod(
                    m,
                    (
                        x + dx + 0.286 * math.cos(a),
                        -0.394,
                        8.251 + 0.286 * math.sin(a) - dx * 0.594,
                    ),
                    (
                        x + dx + 0.286 * math.cos(b),
                        -0.394,
                        8.251 + 0.286 * math.sin(b) - dx * 0.594,
                    ),
                    0.037,
                    ink,
                )
        rod(m, (x + 0.288, -0.413, 8.069), (x + 0.514, -0.413, 7.832), 0.035, ink)
        trim(m, x, 0.338, 6.146, 0.22, 0.465, SOOT, 0.233)
    for x in [-4.39, -2.245, -0.029, 1.408, 6.823]:
        m.box(x, -0.563, 3.223, 1.055, 0.613, 0.542, SOOT)
        for t in range(5):
            rod(
                m,
                (x, -0.563, 3.609),
                (
                    x + 0.197 * np.cos(t * 1.24),
                    -0.59 + 0.154 * np.sin(t * 1.24),
                    4.017 + 0.13 * np.sin(t),
                ),
                0.126,
                (65, 86, 44),
            )
    m.angles.pop()


def build(scene, key):
    s = STUDY[key]
    x, y, a = s["axes"]
    c, u = math.cos(a), math.sin(a)
    q = (np.asarray(outlines()[key]) - [x, y]) @ np.array([[c, -u], [u, c]])
    m = Site(x, y, 0, a)
    if s["record"] == 2833:
        ocean_house(m, sh.Polygon(q), q)
    else:
        unit_n(m, sh.Polygon(q), q)
    for role, parts in m.parts.items():
        scene.parts[role].extend(parts)
