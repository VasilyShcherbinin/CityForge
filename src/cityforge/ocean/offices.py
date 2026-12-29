"""Ocean Way and Mermaid Way office studies. See offices.md."""

from itertools import pairwise
from math import atan2, degrees, pi

import numpy as np
import shapely as sh

from cityforge.scene.details import Face

from .review import cells
from .roofs import _pitch

TAGUS = "way/53669904"
ENTERPRISE = "way/53669914"
OVIC = "way/218461028"
MERIDIANS = "way/53669900"
GROVE = "way/509286281"
PROSPECT = "way/53669889"
IDS = {TAGUS, ENTERPRISE, OVIC, MERIDIANS, GROVE, PROSPECT}

IRON = (46, 52, 60)
BUFF = (208, 180, 140)
PARCHMENT = (229, 225, 212)
RED = (159, 87, 58)
WOOD = (112, 77, 63)
GLASS = (48, 70, 86)
ZINC = (140, 149, 155)
TILE = (85, 75, 70)


def _panel(f, x, z, w, h, d, col):
    f.assembly.put(
        [
            f.pos(x + i * w, z + j * h, d)
            for i, j in [(-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1)]
        ],
        [[0, 1, 2], [0, 2, 3]],
        col,
    )


def _window(f, x, z, w, h, d=0):
    f.assembly.group = "Glass"
    _panel(f, x, z, w, h, d + 0.05, GLASS)
    f.assembly.group = "Office_joinery"
    for u in (-0.5, 0, 0.5):
        _panel(f, x + w * u, z, 0.075, h, d + 0.09, IRON)
    f.rect(x, z - 0.06, w + 0.16, 0.08, d, 0.2, ZINC)


def _sign(f, name, z, s, d, color):
    strokes = {
        "T": "0444 2420",
        "A": "002440 1232",
        "G": "440400404222",
        "U": "04004044",
        "S": "440402424000",
        "H": "0004 0242 4044",
        "O": "0004444000",
        "E": "44040040 0242",
        "N": "00044044",
        "R": "0004444202 2240",
        "P": "0004444202",
        "I": "2024",
        "V": "042044",
        "C": "44040040",
    }
    f.assembly.group = "Office_signage"
    for i, c in enumerate(name):
        for path in strokes.get(c, "").split():
            pts = [
                ((6 * (i - (len(name) - 1) / 2) + int(x) - 2) * s, z + s * int(y))
                for x, y in zip(path[::2], path[1::2], strict=True)
            ]
            for a, b in pairwise(pts):
                f.line(a, b, d, s * 0.62, color)


def _tagus(f, w):
    m = f.assembly
    m.group = "Office_brick"
    f.rect(0, 0, w, 7.8, 0, 0.04, RED)
    for z in np.arange(0.49, 7.79, 0.52):
        _panel(f, 0, z, w, 0.068, 0.08, WOOD)
    for z in (4.5, 8.3):
        for s in (-1, 1):
            for x, b in [(1, 0.88), (4.32, 0.88), (6.03, 1.9)]:
                _window(f, s * x, z, b, 1.87, 0.1)
    _window(f, 0, 11.81, w - 1.48, 3.12)
    _window(f, 0, 0.1, w - 2.4, 3.42, 0.12)
    for x in (-5.16, -3.38, -1.16, 1.16, 3.38, 5.16):
        f.rect(x, 0.1, 0.115, 3.46, 0.17, 0.13, IRON)
    f.rect(0, 11.44, w + 0.2, 0.23, 0, 0.23, RED)
    f.rect(0, 15.12, w + 2, 0.32, -0.1, 1.66, PARCHMENT)
    f.shape(
        [(-w / 2 - 0.2, 15.41), (w / 2 + 0.2, 15.41), (0, 20.11)], 0.01, 1.22, PARCHMENT
    )
    f.circle(0, 15.87, 0.47, 1.24)
    _sign(f, "TAGUS HOUSE", 10.62, 0.11, 0.19, ZINC)
    m.group = "Office_steel"
    # Barrel canopy with exposed transverse ribs.
    arc = [
        (2.99 + 1.18 * np.sin(t), 0.25 + 1.93 * np.cos(t))
        for t in np.linspace(0, pi / 2, 9)
    ]
    half = w / 2 + 0.85
    for a, b in pairwise(arc):
        m.put(
            [f.pos(-half, *a), f.pos(half, *a), f.pos(half, *b), f.pos(-half, *b)],
            [[0, 1, 2], [0, 2, 3]],
            (79, 101, 115),
        )
        for x in np.linspace(-half, half, 15):
            m.beam(f.pos(x, *a), f.pos(x, *b), 0.075, IRON)
    for x in (-1.82, 1.82):
        px, py, base = f.pos(x, 0, 2.24)
        m.drum(px, py, 0.16, base + 0.1, 0.16, base + 3.53, PARCHMENT)
        m.box((px, py, base + 0.12), (0.56, 0.56, 0.24), PARCHMENT)
    f.shape(
        [(-2.25, 3.4), (-2.25, 4.04), (0, 5.19), (2.25, 4.04), (2.25, 3.4)],
        1.72,
        0.78,
        PARCHMENT,
    )
    f.shape(
        [(1.24 * np.cos(t), 3.37 + 1.26 * np.sin(t)) for t in np.linspace(0, pi, 15)],
        2.51,
        0.04,
        IRON,
    )


def _warehouse(f, width, tower):
    m = f.assembly
    if tower:
        f.rect(0, 0, 2.52, 13.6, 0, 0.1, IRON)
        for x in (-1.4, 1.4):
            f.rect(x, 0, 0.24, 15.4, 0, 0.19, RED)
        for a, b in pairwise(np.linspace(0, pi, 14)):
            f.line(
                (1.4 * np.cos(a), 15.4 + 1.4 * np.sin(a)),
                (1.4 * np.cos(b), 15.4 + 1.4 * np.sin(b)),
                0.15,
                0.2,
                RED,
            )
        for j in range(4):
            _window(f, 0, 3.3 + j * 2.68, 2.33, 2.03, 0.12)
        _window(f, 0, 0.06, 6.04, 3.08, 1.5)
        f.rect(0, 3.19, 7.18, 0.76, 0, 1.79, IRON)
        _sign(f, "ENTERPRISE HOUSE", 3.34, 0.069, 1.84, PARCHMENT)
        return
    count = 9 if width > 35 else 3 if width > 12 else 2
    for i in range(count):
        x = width * ((i + 0.5) / count - 0.5)
        strip = (count == 9 and i in (2, 6)) or (count == 3 and i == 1)
        if strip:
            m.group = "Office_brick"
            f.rect(x, 0, 2.9, 14.91, 0, 0.22, BUFF)
            f.shape(
                [(x - 1.45, 14.91), (x, 15.75), (x + 1.45, 14.91)], 0.01, 0.21, BUFF
            )
            f.rect(x, 0, 1.94, 14.12, 0.23, 0.08, IRON)
        for i in range(5):
            z = 0.67 + i * 2.83
            if strip:
                _window(f, x, z - 0.45, 1.73, 2.21, 0.33)
            else:
                _window(f, x, z, 1.83, 1.15)
                f.shape(
                    [
                        (x - 1.02, z + 1.15),
                        (x - 1.02, z + 1.31),
                        (x, z + 1.53),
                        (x + 1.02, z + 1.31),
                        (x + 1.02, z + 1.15),
                    ],
                    0.01,
                    0.14,
                    WOOD,
                )


def _innovation(f, w, corner):
    f.rect(0, 18.45, w + 0.2, 0.35, 0, 1.08, PARCHMENT)
    if corner:
        for level in range(5):
            z = level * 3.66
            _window(f, 0, z + 0.2, w - 0.26, 3.12)
            f.rect(0, z + 0.04, w, 0.16, 0, 1.24, IRON)
            _panel(f, 0, z + 0.21, w, 1.04, 1.24, (75, 87, 106))
            f.rect(0, z + 1.26, w, 0.1, 1.16, 0.13, IRON)
            for x in (-w * 0.48, 0, w * 0.48):
                f.rect(x, z, 0.13, 3.66, 1.13, 0.13, IRON)
        return
    n = max(1, round(w / 4))
    for i in range(n):
        x = w * ((i + 0.5) / n - 0.5)
        for j in range(5):
            z = j * 3.65 + 0.64
            wide = i == n // 2
            _window(f, x, z, 3.26 if wide else 1.88, 2.21)
            if wide:
                f.rect(x, z + 2.22, 3.2, 1.15, 0, 0.11, (151, 133, 108))
            for a in range(3):
                f.rect(x, z + 2.38 + a * 0.105, 3.41, 0.053, 0.12, 0.46, ZINC)
    if w > 24:
        _sign(f, "OVIC", 3.12, 0.12, 0.3, (5, 107, 130))


def build(m, p, h, tags, raster):
    from .district import BASE, edges, polygons, sheet

    key = tags["osm_id"]
    p = sh.orient_polygons(p)
    base = BASE
    if key == OVIC:
        _, _, z = cells(p, raster)
        peak = round(float(np.median(z)), 2)
        eave = peak
        colour = (217, 191, 142)
        m.group = "Roofs"
        sheet(m, p, base + peak, ZINC)
    else:
        colour = (
            BUFF
            if key == ENTERPRISE
            else (191, 123, 85)
            if key == TAGUS
            else (179, 103, 68)
        )
        peak = 0
        zones = {
            TAGUS: [
                (sh.box(-340, -90, -283, -50), 1, -70.6, 8, 14.25, 18.26),
                (p, 1, -70.6, 8, 15.56, 20.16),
            ],
            ENTERPRISE: [
                (sh.box(-235.12, 70.1, -226.55, 80), 0, -230.85, 4.22, 16.72, 18.4),
                (p, 1, 62.15, 7.65, 14.12, 18.09),
            ],
            GROVE: [(p, 1, 21.55, 5.92, 9.62, 12.97)],
            PROSPECT: [(p, 0, -310.52, 6.72, 9.6, 12.99)],
            MERIDIANS: [
                (sh.box(-325, -27.7, -300, 0), 0, -310.32, 6.7, 9.62, 12.93),
                (p, 1, -32.81, 5.79, 9.62, 12.91),
            ],
        }
        eave = min(k[4] for k in zones[key])
        rest = p
        for region, axis, offset, width, z, top in zones[key]:
            for part in polygons(rest.intersection(region)):
                _pitch(
                    m, part, np.eye(2)[axis], offset, width, z, top - z, TILE, colour
                )
                if z > eave:
                    for a, u, w in edges(part.exterior):
                        f = Face(m, *a, degrees(atan2(u[1], u[0])))
                        f.rect(w / 2, base + eave, w, z - eave, -0.1, 0.1, colour)
            rest = rest.difference(region)
            peak = max(peak, top)
    for a, u, w in edges(p.exterior):
        centre = a + u * w / 2
        f = Face(m, *centre, degrees(atan2(u[1], u[0])))
        f.origin[2] = base
        m.group = "Office_brick"
        f.rect(0, 0, w, eave, -0.13, 0.13, colour)
        if w < 2.5:
            continue
        if key == ENTERPRISE:
            _warehouse(f, w, centre[1] > 76)
        elif key == TAGUS and centre[0] > -275:
            _tagus(f, w)
        elif key == OVIC:
            _innovation(f, w, 4 < w < 6)
        else:
            floors = int(tags["building:levels"])
            n = max(1, round(w / (6.95 if key == TAGUS else 3.9)))
            for i in range(n):
                x = w * ((i + 0.5) / n - 0.5)
                for j in range(floors):
                    z = j * eave / floors + 0.61
                    _window(f, x, z, w / n * 0.61, 1.86)
                if i:
                    f.rect(x - w / n / 2, 0, 0.28, eave, 0, 0.24, RED)
            f.rect(0, eave - 0.24, w, 0.29, 0, 0.59, PARCHMENT)
            if key != TAGUS and w > 18:
                _window(f, 0, 0.05, 2.66, 3.05, 0.2)
                f.rect(0, 3.1, 3.3, 0.23, 0, 1, PARCHMENT)
    return peak
