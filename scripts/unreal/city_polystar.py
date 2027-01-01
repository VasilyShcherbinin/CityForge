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
    m.poly(
        [(*p, 0.683), (*q, 0.683), (*q, 3.236), (*p, 3.236)], (120, 124, 125), "stone"
    )
    m.poly(
        [(*p, 3.236), (*q, 3.236), (*q, z2 - 0.238), (*p, z1 - 0.238)], SHEET, "paint"
    )
    m.poly([(*p, z1 - 0.238), (*q, z2 - 0.238), (*q, z2), (*p, z1)], SEAM, "paint")
    # Cables and the station reveal light horizontal metal courses, blue
    # corner pieces and a perimeter safety rail in the June 2025 photograph.
    delta = q - p
    n = np.array([delta[1], -delta[0]]) / np.linalg.norm(delta)
    a, b = p + 0.067 * n, q + 0.067 * n
    for z in np.arange(3.681, 20.61, 0.514):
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
        m.box(*p, 3.113, 0.331, 0.331, z1 - 3.034, SEAM, "paint")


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


def build(m, key):
    roof(m, sections()[key])
    for p, q in cladding()[key]:
        wall(m, p, q)
