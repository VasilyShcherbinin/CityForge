"""Single Peel Street successor warehouse over seven former OSM parcels.

Generalised outline from OS OpenMap Local, October 2026 SU_Building 725822.
Contains OS data (c) Crown copyright and database right 2026, OGL v3.0.
Coordinates translated to metres ENU from Easting 442960 and Northing 110840.
Street elevations are provisional. Retain the old IDs for audit comparisons.
"""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh

REGISTER = json.loads(Path("studies/city-pass/polystar.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
LEAD = "way/220308558"
RING = np.array(
    [
        [125.62, 1508.07],
        [63.85, 1515.88],
        [66.15, 1534.1],
        [83.75, 1559.08],
        [87.03, 1561.82],
        [129.42, 1556.23],
        [131.35, 1553.35],
    ]
)
U = RING[0] - RING[1]
U = U / np.linalg.norm(U)
V = np.array([-U[1], U[0]])
SPAN = ((RING - RING[1]) @ V).max() / 4
EAVES = 20.982
RIDGE = 21.421
SHEET = (181, 186, 189)
SEAM = (47, 76, 126)
RAIL = (85, 94, 105)


def footprint():
    return sh.Polygon(RING)


@cache
def outlines():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: sh.Polygon(r["outline"][0])
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS
    }


def former():
    return sh.union_all(list(outlines().values()))


@cache
def sections():
    # Clip smaller parcels first. The largest ID receives its clipped piece
    # and every remaining part of the new envelope exactly once.
    remain = footprint()
    lots = {}
    for key in sorted(KEYS - {LEAD}):
        old = outlines()[key]
        lots[key] = remain.intersection(old)
        remain = remain.difference(old)
    lots[LEAD] = remain
    return lots


def height(p):
    f = ((np.array(p) - RING[1]) @ V / SPAN) % 1
    return EAVES + (RIDGE - EAVES) * (1 - abs(2 * f - 1))


def roof(m, shape):
    def at(x, y):
        return RING[1] + U * x + V * y

    for i in range(8):
        a = i * SPAN / 2 - 0.05 * (i == 0)
        b = (i + 1) * SPAN / 2 + 0.05 * (i == 7)
        half = sh.Polygon([at(-20, a), at(95, a), at(95, b), at(-20, b)])
        for patch in sh.get_parts(shape.intersection(half)):
            if patch.area < 0.0001:
                continue
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(patch)):
                if tri.area < 0.0001:
                    continue
                points = sh.orient_polygons(tri).exterior.coords[:-1]
                m.poly(
                    [(*p, height(p)) for p in points],
                    (203, 205, 204) if i % 2 else (214, 213, 209),
                    "paint",
                )


def wall(m, p, q):
    z1, z2 = height(p), height(q)
    m.poly([(*p, 0.683), (*q, 0.683), (*q, 4.839), (*p, 4.839)], (133, 76, 57), "brick")
    m.poly(
        [(*p, 4.839), (*q, 4.839), (*q, z2 - 0.238), (*p, z1 - 0.238)], SHEET, "paint"
    )
    m.poly([(*p, z1 - 0.238), (*q, z2 - 0.238), (*q, z2), (*p, z1)], SEAM, "paint")
    # Cables and the station reveal light horizontal metal courses, blue
    # corner pieces and a perimeter safety rail in the June 2025 photograph.
    delta = q - p
    n = np.array([delta[1], -delta[0]]) / np.linalg.norm(delta)
    a, b = p + 0.067 * n, q + 0.067 * n
    for z in np.arange(5.161, 20.61, 0.514):
        m.poly(
            [(*a, z), (*b, z), (*b, z + 0.038), (*a, z + 0.038)],
            (141, 147, 149),
            "paint",
        )
    for h in (0.398, 0.826):
        m.poly(
            [(*p, z1 + h), (*q, z2 + h), (*q, z2 + h + 0.044), (*p, z1 + h + 0.044)],
            RAIL,
            "paint",
        )
    for t in np.linspace(0, 1, 1 + int(np.linalg.norm(delta) / 3.84), endpoint=False):
        m.box(
            *(p + t * delta),
            z1 + t * (z2 - z1) - 0.079,
            0.047,
            0.047,
            0.946,
            RAIL,
            "paint",
        )
    if min(np.linalg.norm(j - p) for j in RING) < 0.001:
        m.box(*p, 4.711, 0.331, 0.331, z1 - 4.632, SEAM, "paint")


@cache
def cladding():
    # Divide only the exterior, inserting ownership breaks at the old edges
    # and common roof creases. Avoid coincident internal party-wall geometry.
    faces = {k: [] for k in KEYS}
    for a, b in pairwise(np.array(sh.orient_polygons(footprint()).exterior.coords)):
        line = sh.LineString([a, b])
        u = (b - a) / line.length
        breaks = [0.0, line.length]
        for old in outlines().values():
            breaks.extend(
                (p - a) @ u for p in sh.get_coordinates(line.intersection(old.boundary))
            )
        if abs(u @ V) > 0.0001:
            for i in range(1, 8):
                delta = (SPAN * i * 0.5 - (a - RING[1]) @ V) / (u @ V)
                if 0.001 < delta < line.length - 0.001:
                    breaks.append(delta)
        for x, y in pairwise(sorted(breaks)):
            if y - x < 0.0001:
                continue
            p, q = a + x * u, a + y * u
            mid = sh.Point((p + q) / 2)
            key = next(
                (k for k in sorted(KEYS - {LEAD}) if outlines()[k].covers(mid)), LEAD
            )
            faces[key].append((p, q))
    return faces


def west_sign(m):
    """One sign on the long diagonal facing Northam Road, not on seven lots."""
    from precinct_north import logo

    a, b = RING[3], RING[2]
    direction = (b - a) / np.linalg.norm(b - a)
    mid = a + direction * 7.919
    # The listing looks east from above Lumpy Lane. The apparent end points
    # are just inside the clipped corner and half way along this wall.
    m.angles.append((np.arctan2(direction[1], direction[0]), *mid))
    white = (223, 227, 223)
    m.box(0, -0.197, 16.887, 12.274, 0.204, 2.572, SEAM, "paint")
    logo(m, "POLYSTAR", 0.887, 0.329, 18.168, 7.161, 1.411, white, None)
    # Restrained roundel and initial, omitting unverified fine print.
    for a0, a1 in pairwise(np.linspace(0, 2 * np.pi, 29)):
        ring = [
            (-3.494 + r * np.cos(t), -0.329, 18.169 + r * np.sin(t))
            for t, r in ((a0, 0.611), (a0, 0.778), (a1, 0.778), (a1, 0.611))
        ]
        m.poly(ring, white, "paint")
    logo(m, "P", -3.494, 0.348, 18.169, 1.134, 1.129, white, None)
    m.angles.pop()


def east_entrance(m):
    """Peel Street loading doors and chamfer at the Cable Street corner."""
    from city_bryanston import survey
    from precinct_north import logo

    a, b, c = RING[[0, 6, 5]]
    u = (b - a) / np.linalg.norm(b - a)
    v = np.array([-u[1], u[0]])
    white = (222, 221, 207)
    blue = (31, 53, 99)
    dark = (36, 41, 50)

    def lamp(x, h):
        m.box(x, -0.139, h, 0.396, 0.174, 0.121, dark, "paint")
        m.box(x, -0.231, h + 0.015, 0.346, 0.037, 0.077, white, "paint")

    def exit_door(x):
        m.box(x, -0.077, 1.84, 1.243, 0.166, 2.814, dark, "paint")
        m.box(x, -0.157, 1.914, 1.137, 0.036, 2.689, blue, "paint")
        m.box(x - 0.387, -0.197, 3.376, 0.126, 0.047, 0.05, white, "paint")
        lamp(x, 4.912)

    def post(x):
        m.box(x, -0.433, 2.014, 0.115, 0.115, 1.471, (159, 158, 154), "paint")
        m.box(x, -0.433, 3.248, 0.126, 0.126, 0.12, (210, 152, 48), "paint")

    m.angles.append((np.arctan2(u[1], u[0]), *a))
    exit_door(5.112)
    post(4.21)
    post(6.017)
    # Model both loading shutters closed. The photographed test uses an
    # open door, temporary barriers and access platforms during commissioning.
    for x in (14.83, 21.722):
        m.box(x, -0.113, 1.761, 4.906, 0.281, 6.714, blue, "paint")
        m.box(x, -0.239, 1.851, 4.328, 0.066, 6.341, SEAM, "paint")
        for z in np.arange(2.496, 8.185, 0.173):
            m.box(x, -0.282, z, 4.333, 0.031, 0.019, blue, "paint")
        for sign in (-1, 1):
            post(x + sign * 2.662)
    lamp(18.29, 4.146)
    # Paint the two banks of parking lines onto the existing sloping
    # ground. Keep the entire apron in front of the loading doors open.
    g = survey()[1]

    def ground(x, y):
        east, north = a + x * u + y * v
        i, j = (east + 2240) / 8, (1600 - north) / 8
        p, q = int(i), int(j)
        i, j = i - p, j - q
        return (
            g[q, p] * (1 - max(i, j))
            + g[q + 1, p + 1] * min(i, j)
            + g[q, p + 1] * max(0, i - j)
            + g[q + 1, p] * max(0, j - i)
            + 0.032
        )

    for x in [6.631, 9.166, 11.701, *np.arange(25.237, 45.2, 2.513)]:
        for low in np.arange(-5.423, -0.492, 0.5):
            m.poly(
                [
                    (p, q, ground(p, q))
                    for p, q in [
                        (x, low),
                        (x + 0.074, low),
                        (x + 0.074, low + 0.5),
                        (x, low + 0.5),
                    ]
                ],
                white,
                "paint",
            )
    m.angles.pop()

    u = c - b
    m.angles.append((np.arctan2(u[1], u[0]), *b))
    exit_door(2.054)
    logo(m, "CABLE STREET", 0.843, 0.157, 2.968, 1.411, 0.272, dark, white)
    m.angles.pop()


def build(m, key):
    if key == LEAD:
        west_sign(m)
        east_entrance(m)
    roof(m, sections()[key])
    for p, q in cladding()[key]:
        wall(m, p, q)
