"""Bugle Street. The former chapel and eight staggered oriel fronts.

Units are metres ENU. The chapel uses ODN directly and keeps the previous
two survey zones. Each home uses its own site datum and roof profile.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from port_harbour import opening
from precinct_north import frame, rod
from special_sites import Site
from west_bugle import COACH, zone
from west_gate import prism, rear

CREAM = (219, 211, 190)
WHITE = (226, 223, 205)
DARK = (43, 39, 37)
LEAD = (67, 67, 64)
PAVING = (146, 137, 119)
BRICK = (143, 100, 79)
CLAY = (151, 89, 59)
# Front edge endpoints, ridge position and height, pitch, wall, bay centre,
# cladding beneath the glass and door position (fractions of facade width).
HOMES = {
    "way/184121078": (2, 3, 3.35, 9.70, 0.43, BRICK, 0.72, DARK, 0.24),
    "way/184121081": (2, 3, 3.18, 9.69, 0.47, BRICK, 0.31, DARK, 0.78),
    "way/184121086": (2, 3, 3.82, 9.57, 0.51, BRICK, 0.7, DARK, 0.24),
    "way/184121083": (3, 4, 3.88, 9.92, 0.49, CREAM, 0.33, DARK, 0.75),
    "way/184121082": (2, 3, 3.94, 10.04, 0.48, BRICK, 0.29, DARK, 0.73),
    "way/184121089": (2, 3, 3.87, 10.01, 0.49, CREAM, 0.65, WHITE, 0.22),
    "way/184121091": (3, 4, 3.44, 9.56, 0.58, CREAM, 0.38, CREAM, 0.76),
    "way/184121077": (2, 3, 3.1, 9.31, 0.56, BRICK, 0.61, DARK, 0.17),
}
KEYS = REPLACE = set(HOMES) | {COACH}


@lru_cache(maxsize=1)
def survey():
    data = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in data["extension"] if r["id"] in KEYS}


def chapel(m, q):
    a, b = q[4:6]
    w = frame(m, a, b)
    u = (b - a) / w
    p = sh.Polygon((q - (a + b) / 2) @ np.stack([u, [-u[1], u[0]]]).T)
    zone(m, p, (-4, -0.2, 4, 11.22), 6.51, 14.15, 15.87, CLAY, axis=1)
    zone(m, p, (-4, 11.22, 4, 31.3), 6.51, 10.72, 12.96, CLAY)
    # Parapet and splayed hood of the large pointed light. Three boards
    # under the cornice replace a speculative ground floor sash group.
    for z, h, d, span, c in (
        (13.85, 0.731, 0.181, w, CLAY),
        (14.55, 0.121, 0.276, w + 0.09, WHITE),
        (10.377, 0.144, 0.364, 4.478, WHITE),
        (9.481, 0.134, 0.288, 4.12, WHITE),
        (7.838, 0.115, 0.198, w, WHITE),
        (6.88, 0.954, 0.161, w, (121, 73, 60)),
    ):
        m.box(0, -d / 2, z, span, d + 0.021, h, c, "brick" if c != WHITE else "paint")
    for x in (-1.344, 0, 1.344):
        m.box(x, -0.083, 7.82, 1.288, 0.186, 1.683, (157, 102, 61), "paint")
        for i in range(6):
            m.box(
                x - 0.525 + 0.21 * i,
                -0.183,
                7.85,
                0.013,
                0.024,
                1.575,
                (128, 76, 45),
                "paint",
            )
    for x in (-2.028, -0.673, 0.673, 2.028):
        m.box(x, -0.205, 7.754, 0.113, 0.15, 1.742, WHITE, "paint")
    m.box(0, -0.195, 7.047, 1.214, 0.163, 0.89, (153, 91, 54), "paint")

    # Two intersecting circular arcs with a central point.
    def crown(x):
        return 10.52 + math.sqrt(max(0, 3.29**2 - (1.31 + abs(x)) ** 2))

    for x, y in pairwise(np.linspace(-1.98, 1.98, 33)):
        h, k = crown(x), crown(y)
        m.poly(
            [(x, -0.083, 10.439), (y, -0.083, 10.439), (y, -0.083, k), (x, -0.083, h)],
            (55, 65, 71),
            "glass",
        )
        rod(m, (x, -0.166, h), (y, -0.166, k), 0.092, WHITE, 8)
        rod(
            m,
            (x * 1.075, -0.147, h + 0.134),
            (y * 1.075, -0.147, k + 0.134),
            0.094,
            (126, 65, 51),
            8,
            "brick",
        )
    for x in np.linspace(-1.65, 1.65, 7):
        m.box(
            x,
            -0.14,
            10.479,
            0.113 if abs(x) < 0.1 or 1 < abs(x) < 1.3 else 0.045,
            0.139,
            crown(x) - 10.474,
            WHITE,
            "paint",
        )
    for z in [10.94, 11.49, 12.04, 12.59, 13.14]:
        width = 2 * (math.sqrt(3.29**2 - (z - 10.52) ** 2) - 1.31)
        m.box(0, -0.147, z, width, 0.054, 0.039, WHITE, "paint")
    for s in (-1, 1):
        m.box(s * 2.347, -0.123, 12.27, 0.771, 0.255, 0.243, WHITE, "paint")
    rod(
        m,
        (-w / 2 + 0.083, -0.158, 6.882),
        (-w / 2 + 0.083, -0.158, 14.195),
        0.062,
        DARK,
        10,
    )
    m.angles.pop()


def oriel(m, x, width, height, skirt):
    d = 0.721
    m.box(x, -d / 2, 2.67, width, d + 0.032, height - 2.65, DARK, "paint")
    for z, h in [(2.68, 0.593), (5.371, 0.575)]:
        m.box(x, -d / 2, z, width + 0.036, d + 0.125, h, skirt, "paint")
        for t in range(4):
            m.box(
                x,
                -d - 0.073,
                z + 0.085 + t * 0.133,
                width,
                0.028,
                0.017,
                tuple(max(0, c - 20) for c in skirt),
            )
    for z, h in ((3.316, 1.981), (6.032, height - 6.164)):
        opening(m, x, d + 0.07, z, width - 0.162, h, 2, 1, DARK)
        for s in (-1, 1):
            m.angles.append((s * math.pi / 2, x + s * width / 2, -d / 2))
            opening(m, 0, 0.032, z, d - 0.167, h, 1, 1, DARK)
            m.angles.pop()
    m.box(x, -d / 2, height - 0.091, width + 0.202, d + 0.246, 0.145, LEAD)
    m.box(x, -d / 2, 2.569, width + 0.112, d + 0.139, 0.123, DARK)


def terrace(site, key, shape, w):
    _, _, ridge, top, rise, wall, centre, skirt, door = HOMES[key]
    eave = top - ridge * rise
    narrow = w < 5
    prism(
        site,
        shape,
        -0.93,
        top,
        wall,
        "brick" if wall == BRICK else "paint",
        1,
        ridge,
        rise,
    )
    rear(site, shape, eave)
    site.box(w / 2, -0.059, eave - 0.128, w + 0.03, 0.231, 0.124, LEAD)
    site.box(w / 2, -0.045, -0.569, w, 0.114, 0.736, (105, 80, 65), "brick")
    width = min(w * 0.442, 2.445)
    x = centre * w
    oriel(site, x, width, min(8.62, eave + 0.146), skirt)
    # Lower windows are flush to the front, unlike the projected upper storeys.
    opening(site, x, 0.04, 1.039, 1.103 if narrow else 1.429, 0.91, 1, 1, DARK)
    k = door * w
    if not narrow:
        for z, h in ((3.436, 1.278), (6.213, 1.014)):
            opening(site, k, 0.059, z, 1.215, h, 1, 1, DARK)
    site.box(k, -0.039, -0.235, 1.151, 0.115, 2.571, DARK)
    site.box(k, -0.12, -0.083, 0.926, 0.079, 2.261, (82, 61, 46), "paint")
    for i in range(7):
        site.box(k - 0.38 + i * 0.127, -0.168, 0.013, 0.014, 0.022, 2.102, (60, 45, 39))
    site.box(k, -0.18, 0.761, 0.334, 0.031, 0.064, (178, 144, 77))
    site.box(k + 0.351, -0.181, 0.925, 0.065, 0.073, 0.137, (173, 154, 106))
    site.box(k, -0.245, -0.292, 1.244, 0.546, 0.257, PAVING, "stone")
    for s in (-1, 1):
        site.box(
            k + s * 0.631,
            -0.173,
            -0.491,
            0.196,
            0.465,
            2.922,
            wall,
            "brick" if wall == BRICK else "paint",
        )
    site.box(k, -0.211, 2.336, 1.483, 0.537, 0.112, DARK)
    if key in {"way/184121081", "way/184121083", "way/184121089", "way/184121091"}:
        rod(site, (w - 0.131, -0.094, -0.37), (w - 0.131, -0.094, eave), 0.052, DARK, 8)
    if key in {"way/184121078", "way/184121086"}:
        # South return at the gaps, visible from the lower end of Bugle Street.
        site.angles.append((-math.pi / 2, 0, 3.24))
        for z in [1.054, 3.639, 6.409]:
            opening(site, 0, 0.064, z, 1.031, 0.88, 1, 1, DARK)
        site.angles.pop()


def build(m, key):
    r = survey()[key]
    q = np.array(r["outline"][0])
    if key == COACH:
        chapel(m, q)
        return
    i, j = HOMES[key][:2]
    a = math.atan2(*(q[j] - q[i])[::-1])
    c, s = math.cos(a), math.sin(a)
    local = (q - q[i]) @ np.array([[c, -s], [s, c]])
    site = Site(*q[i], r["ground"], a)
    terrace(site, key, sh.Polygon(local), local[j, 0])
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
