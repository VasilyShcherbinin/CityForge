"""Mountbatten Retail Park, Southampton. Field of view and local frame follow the individual frontage."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_swift import (
    CREAM,
    DARK,
    WHITE,
    locality,
)
from port_canal import trim
from precinct_gallery import sign
from precinct_north import frame, rod
from west_bugle import zone
from west_high import win

STUDY = json.loads(Path("studies/city-pass/esplanade.json").read_bytes())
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


FELT = (88, 96, 102)
METAL = (163, 165, 166)
PANEL = (189, 191, 192)
GREEN = (46, 109, 71)
GLASS2 = (48, 63, 73)
SLIM = (56, 57, 59)
ACORN = (156, 134, 98)
SIGNS = {
    "beds": ("Dreams", "The Bed Specialist", WHITE, (44, 50, 81)),
    "dunelm": ("Dunelm", "", GREEN, WHITE),
    "wren": ("wren", "KITCHENS", (45, 96, 64), WHITE),
}


def blockers():
    return []


def shell(m, q, p, s):
    g = s["ground"]
    x, y, r, t = p.bounds
    # The showroom parapet rises above the shallow hidden pitch.
    start = len(m.parts["tile"])
    wine = s["style"] == "wine"
    zone(
        m,
        p,
        (x - 0.142, y - 0.151, r + 0.146, 26.811 if wine else t + 0.113),
        g - 1.121,
        g + 6.805 if wine else g + 7.973,
        s["ridge"],
        METAL,
        "paint",
        1 if wine else 0,
    )
    roofs = m.parts["tile"]
    m.parts["paint"].extend((tri, FELT) for tri, _ in roofs[start:])
    del roofs[start:]
    for i, (a, b) in enumerate(pairwise(q)):
        if wine and i == 1:
            continue  # Party wall shared with the retained gym parcel
        w = frame(m, a, b)
        count = 7 if wine else 8
        for j in range(count):
            trim(
                m,
                0,
                0.05,
                g - 0.11 + j * 1.194,
                w + 0.036,
                1.189,
                METAL if j % 2 == 0 else PANEL,
                0.198,
            )
        trim(m, 0, 0.091, g + count * 1.194 - 0.143, w + 0.087, 0.117, FELT, 0.235)
        m.angles.pop()


def canopy(m, x, z, width, height):
    # Low V section, dark standing seam edges and slender side supports.
    for sg in (-1, 1):
        a = x + sg * width * 0.5
        b = z + height
        m.poly(
            [
                (x, 0.257, b),
                (x, -1.904, b),
                (a, -1.904, b - 0.724),
                (a, 0.257, b - 0.724),
            ],
            FELT,
            "paint",
        )
        rod(m, (x, -1.904, b), (a, -1.904, b - 0.724), 0.114, SLIM)
        rod(m, (a, -1.904, b - 0.724), (a, 0.257, b - 0.724), 0.098, SLIM)
        u = x + sg * (width * 0.5 - 1.037)
        trim(m, u, 1.671, z - 0.534, 0.242, height - 0.061, SLIM, 0.256)
        trim(m, u, 1.723, z + 0.092, 0.396, height - 0.868, ACORN, 0.345)


def showroom(m, w, s):
    z = s["sill"]
    style = s["style"]
    text, sub, back, ink = SIGNS[style]
    x = {"beds": -1.436, "dunelm": -0.854, "wren": -0.957}[style]
    tall = style == "wren"
    # Wren fronts the court with full-height glass. The recessed neighbouring
    # stores have much lower retail glazing and an elevated entrance screen.
    if tall:
        win(m, -0.916, z + 0.328, w - 3.583, 7.571, 17, 2, SLIM, 0.221, GLASS2)
        for u in (-10.68, 8.733):
            trim(m, u, 0.354, z - 0.529, 0.455, 8.481, DARK, 0.472)
            trim(m, u, 0.388, z + 3.834, 0.471, 0.176, METAL, 0.543)
        trim(m, -0.714, 0.323, z + 3.847, w - 4.015, 0.317, SLIM, 0.386)
    else:
        win(m, 0, z + 0.441, w - 1.789, 2.655, round(w / 1.794), 1, SLIM, 0.228, GLASS2)
        win(m, x, z + 3.173, 9.843, 4.408, 5, 2, SLIM, 0.231, GLASS2)
        for sg in (-1, 1):
            u = x + sg * 7.571
            trim(m, u, 0.328, z + 3.697, 3.047, 3.791, WHITE, 0.404)
            trim(
                m,
                u + 0.302,
                0.372,
                z + 3.915,
                1.949,
                3.398,
                back if style == "dunelm" else ink,
                0.114,
            )
            for j in range(4):
                trim(
                    m,
                    u + 0.227,
                    0.396,
                    z + 4.382 + j * 0.349,
                    1.084 + 0.246 * np.cos(j),
                    0.101,
                    WHITE,
                    0.093,
                )
    canopy(m, x, z, 11.256, 8.994 if tall else 8.649)
    for sg in (-1, 1):
        trim(m, x + sg * 4.643, 1.537, z + 0.33, 1.199, 6.636, GLASS2, 1.664, "glass")
        trim(m, x + sg * 5.211, 1.647, z + 0.284, 0.122, 6.852, FELT, 1.714)
    win(m, x, z + 0.095, 7.526, 3.228, 6, 1, SLIM, 0.371)
    trim(m, x, 0.422, z + 2.442, 7.724, 0.119, METAL, 0.156)
    trim(m, x, 1.727, z + 3.318, 8.518, 4.362, SLIM, 1.847)
    trim(m, x, 1.773, z + 3.471, 8.241, 4.085, back, 0.103)
    sign(m, text, x, 1.797, z + 6.069 if sub else z + 5.589, 7.53, 1.415, ink)
    if sub:
        sign(m, sub, x, 1.799, z + 4.718, 6.946, 0.558, ink)


def side(m, w, s):
    z = s["sill"]
    if s["style"] == "dunelm":
        frame(m, (-w * 0.5, 18.326), (-w * 0.5, 0))
        trim(m, 4.617, 0.14, z + 4.948, 7.832, 3.344, GREEN, 0.224)
        sign(m, "Dunelm", 4.617, 0.197, z + 6.572, 6.983, 1.269, WHITE)
        trim(m, -2.495, 0.145, z + 3.737, 3.479, 3.972, (142, 49, 44), 0.223)
        sign(m, "SALE", -2.495, 0.186, z + 5.685, 3.007, 1.233, WHITE)
        for x in (-7.847, -4.627, -1.407, 1.813, 5.033):
            trim(m, x, 0.153, z + 0.994, 2.631, 1.483, PANEL, 0.191)
        m.angles.pop()
    if s["style"] == "wren":
        frame(m, (w * 0.5, 0), (w * 0.5, 22.418))
        trim(m, -6.058, 0.195, z + 4.86, 7.313, 3.331, GREEN, 0.259)
        sign(m, "wren", -6.058, 0.213, z + 6.812, 5.796, 1.359, WHITE)
        sign(m, "KITCHENS", -6.058, 0.214, z + 5.584, 4.61, 0.401, WHITE)
        m.angles.pop()


def shelter(m, x, z, w):
    m.poly(
        [
            (x - w * 0.5, -0.071, z + 3.236),
            (x + w * 0.5, -0.071, z + 3.236),
            (x + w * 0.5, -1.722, z + 2.577),
            (x - w * 0.5, -1.722, z + 2.577),
        ],
        (134, 158, 166),
        "glass",
    )
    for u in np.linspace(x - w * 0.5, x + w * 0.5, int(w / 0.744) + 1):
        rod(m, (u, -0.045, z + 3.274), (u, -1.773, z + 2.558), 0.039, FELT)
    trim(m, x, 1.804, z + 2.472, w + 0.068, 0.128, SLIM, 0.149)


def wine(m, q, s):
    z = s["sill"]
    for a, b, x in ((q[3], q[4], -8.484), (q[2], q[3], 2.466)):
        w = frame(m, a, b)
        trim(m, x, 0.258, z + 4.617, 7.608, 2.921, (60, 61, 60), 0.341)
        sign(m, "MAJESTIC", x, 0.297, z + 6.623, 6.688, 0.763, CREAM)
        sign(m, "wine warehouse", x, 0.299, z + 5.484, 6.139, 0.452, CREAM)
        shelter(m, 0, z, w)
        m.angles.pop()
    win(m, 1.213, z + 0.041, 5.66, 3.473, 5, 2, SLIM, 0.174, GLASS2)
    trim(m, 1.213, 1.923, z + 3.498, 6.821, 0.223, FELT, 2.044)
    for sg in (-1, 1):
        trim(m, 1.213 + sg * 3.116, 1.712, z - 0.422, 0.162, 3.953, SLIM, 0.143)


def build(m, key):
    s = STUDY[key]["design"]
    w, cen, ax = locality(s)
    q = (outlines()[key] - cen) @ ax
    frame(m, s["a"], s["b"])
    shell(m, q, sh.Polygon(q), s)
    if s["style"] == "wine":
        wine(m, q, s)
    else:
        showroom(m, w, s)
        side(m, w, s)
    m.angles.pop()
