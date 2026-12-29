"""Ferry House, Canute Road, from the 2010 frontage photograph and EA roof zones."""

import itertools
import math

import numpy as np
import shapely as sh

from cityforge.scene.details import Face

BUFF = (196, 178, 136)
STONE = (167, 155, 125)
LIME = (234, 229, 208)
SLATE = (86, 92, 99)
IRON = (40, 39, 37)
GOLD = (246, 213, 141)
WOOD = (97, 50, 30)


def _sash(m, f, x, z, w, h, upper=False):
    m.group = "Curtis_joinery"
    f.rect(x, z - 0.05, w + 0.22, h + 0.16, 0.06, 0.09, (82, 73, 62))
    f.rect(x, z, w + 0.09, h + 0.05, 0.15, 0.05, LIME)
    m.group = "Glass"
    f.rect(x, z + 0.04, w, h - 0.04, 0.2, 0.02, (68, 78, 84) if upper else (36, 33, 40))
    m.group = "Curtis_joinery"
    f.rect(x, z + 0.02, 0.033, h, 0.22, 0.03, LIME)
    f.rect(x, z + h * 0.49, w, 0.068, 0.22, 0.044, LIME)
    f.rect(x, z - 0.13, w + 0.31, 0.13, 0.05, 0.26, LIME)
    f.rect(x, z + h + 0.09, w + 0.24, 0.14, 0.06, 0.11, STONE)


def _sign(m, f):
    """One-stroke gilded lettering on the original dark sign board."""
    m.group = "Curtis_fascia"
    f.rect(4.5, 5.02, 6.96, 0.73, 0.15, 0.14, IRON)
    for y in (5.06, 5.64):
        f.rect(4.5, y, 6.84, 0.027, 0.29, 0.024, GOLD)
    strokes = {
        "A": "002440 1232",
        "C": "44040040",
        "D": "00042443312000",
        "E": "40000444 0232",
        "H": "0004 0242 4044",
        "I": "0424 1410 0020",
        "L": "040040",
        "M": "0004224440",
        "R": "00043443423202 2240",
        "S": "440402424000",
        "T": "0444 2420",
        "U": "04004044",
    }
    name = "THE ADMIRAL SIR LUCIUS CURTIS"
    widths = [2 if c in "I " else 4 for c in name]
    scale = 6.18 / (sum(widths) + 3 * (len(name) - 1))
    offset = 4.5 - 3.09
    for c, width in zip(name, widths):
        for path in strokes.get(c, "").split():
            pts = [
                (offset + int(x) * scale, 5.22 + int(y) * 0.071)
                for x, y in zip(path[::2], path[1::2])
            ]
            for a, b in itertools.pairwise(pts):
                f.line(a, b, 0.31, 0.031, GOLD)
        offset += (width + 3) * scale


def _entry(m, f):
    m.group = "Curtis_entry"
    for i in range(3):
        f.rect(1.8, i * 0.145, 2.32, 0.145, 0, 1.25 - i * 0.3, SLATE)
    f.rect(1.8, 0.435, 1.94, 4.05, 0.01, 0.13, LIME)
    f.rect(1.8, 3.5, 1.76, 0.85, 0.14, 0.025, (44, 42, 45))
    for sign in (-1, 1):
        x = 1.8 + sign * 0.46
        f.rect(x, 0.435, 0.91, 2.99, 0.14, 0.07, WOOD)
        f.rect(x, 1.92, 0.65, 1.31, 0.21, 0.04, (44, 42, 45))
        f.rect(x, 0.66, 0.65, 0.91, 0.21, 0.035, (68, 37, 23))
        f.rect(x, 0.72, 0.55, 0.79, 0.245, 0.02, WOOD)
        f.rect(x - sign * 0.32, 1.46, 0.048, 0.43, 0.21, 0.11, GOLD)
        x = 1.8 + sign * 1.46
        f.rect(x, 0, 0.76, 4.48, 0.08, 0.53, STONE)
        for i in range(10):
            f.rect(x, 0.14 + i * 0.43, 0.79, 0.39, 0.61, 0.038, BUFF)
        f.rect(x, 4.37, 0.93, 0.21, 0.11, 0.65, LIME)
        f.rect(x, 3.2, 0.06, 0.18, 0.64, 0.38, IRON)
        f.rect(x, 3.23, 0.3, 0.52, 0.94, 0.26, (228, 200, 143))
        for u in (-0.15, 0.15):
            f.rect(x + u, 3.21, 0.038, 0.56, 1.18, 0.042, IRON)
        for z in (3.16, 3.74):
            f.rect(x, z, 0.38, 0.085, 0.9, 0.36, IRON)
        f.rect(x, 3.82, 0.18, 0.11, 1, 0.16, IRON)
    f.rect(1.8, 4.58, 3.86, 0.22, 0.02, 0.77, LIME)


def _street(m, f, width, height):
    m.group = "Curtis_masonry"
    # Thin horizontal mortar joints above the rustication.
    for z in np.arange(4.91, height - 0.36, 0.092):
        m.put(
            [
                f.pos(u, z + dy, 0.031)
                for u, dy in [(0, 0), (width, 0), (width, 0.009), (0, 0.009)]
            ],
            [[0, 1, 2], [0, 2, 3]],
            (169, 151, 117),
        )
    # Projecting rusticated courses below the string course.
    for i in range(11):
        f.rect(width / 2, 0.12 + i * 0.434, width, 0.386, -0.025, 0.132, STONE)
    for z, t, d in [
        (0, 0.21, 0.17),
        (5.84, 0.12, 0.17),
        (6.04, 0.13, 0.24),
        (height - 0.36, 0.13, 0.18),
        (height - 0.21, 0.13, 0.26),
        (height - 0.08, 0.1, 0.36),
    ]:
        f.rect(
            width / 2,
            z,
            width + 0.09,
            t,
            -0.035,
            d,
            BUFF if z < height - 0.1 else SLATE,
        )


def _hip(m, x0, x1, y0, y1, eave, peak, inset):
    m.group = "Curtis_slates"

    def loop(d, z):
        return [
            (x0 + d, y0 + d, z),
            (x1 - d, y0 + d, z),
            (x1 - d, y1 - d, z),
            (x0 + d, y1 - d, z),
        ]

    m.loft(loop(0, eave - 0.08), loop(inset, peak), SLATE)


def build(m, p, h, tags):
    """Map the stepped envelope in district metres. Unseen rear openings inferred."""
    from .district import BASE, QUAD, edges, polygons, sheet, surface

    # The three-bay front sits on the westernmost 9 m of a 31 m-wide footprint.
    # Most of the eastern frontage has a separate low roof in the EA raster.
    outline = p
    zones = [
        (sh.box(-248, 136, -238, 158), 10.27),
        (sh.box(-238, 154, -234.4, 160), 9.51),
        (sh.box(-234.4, 154, -231.0, 160), 8.36),
        (sh.box(-238, 139, -217.3, 154), 8.63),
    ]
    for mask, eave in [*zones, (p, 4.16)]:
        for part in polygons(p.intersection(mask)):
            m.group = "Curtis_shell"
            sheet(m, part, BASE + eave, SLATE)
            for a, u, w in edges(part.exterior):
                m.put(surface(a, u, w, BASE, eave), QUAD, BUFF)
                if w < 4 or u[0] < -0.98 and a[1] > 157 and a[0] < -231:
                    continue
                f = Face(m, *a, math.degrees(math.atan2(u[1], u[0])))
                count = round(w / 3.2)
                for x in (np.arange(count) + 0.5) * w / count:
                    # Only place windows on the outside of the original footprint.
                    if sh.contains_xy(outline, *f.pos(x, 0, 0.05)[:2]):
                        continue
                    _sash(m, f, x, BASE + 0.96, 1.15, 2.02)
                    if eave > 8:
                        _sash(m, f, x, BASE + 5.22, 1.15, 1.98, True)
                m.group = "Curtis_shell"
        p = p.difference(mask)
    _hip(m, -246.88, -238.02, 136.8, 157.38, BASE + 10.27, BASE + 11.85, 3.38)
    _hip(m, -237.98, -217.36, 139.05, 153.98, BASE + 8.63, BASE + 10.28, 3.25)

    def north(x, y):
        face = Face(m, x, y, 179.555)
        face.origin[2] = BASE
        return face

    west = north(-237.96, 157.4)
    _street(m, west, 9, 10.27)
    for x in (1.56, 4.5, 7.44):
        _sash(m, west, x, 1.69, 1.09, 2.91)
        _sash(m, west, x, 6.27, 1.08, 2.49, True)
    _sign(m, west)
    entry = north(-234.4, 158.99)
    _street(m, entry, 3.56, 9.51)
    _sash(m, entry, 1.8, 6.19, 1.14, 2.15, True)
    _entry(m, entry)
    wing = north(-231, 158.95)
    _sash(m, wing, 1.75, 1.67, 1.15, 2.25)
    _sash(m, wing, 1.75, 5.34, 1.12, 1.9, True)
    m.group = "Curtis_masonry"
    for z in (4.62, 4.81, 8.14):
        wing.rect(1.7, z, 3.4, 0.13, 0, 0.21, STONE)
    m.group = "Curtis_railings"
    for x in np.linspace(0.12, 8.88, 61):
        west.rect(x, 0, 0.026, 1.37, 1.32, 0.029, IRON)
    for z in (0.16, 1.14, 1.28):
        west.rect(4.5, z, 8.8, 0.042, 1.31, 0.05, IRON)
    for x in (0.12, 8.88):
        west.rect(x, 0, 0.48, 1.34, 1.12, 0.48, STONE)
        west.rect(x, 1.34, 0.57, 0.12, 1.075, 0.57, LIME)
    return 11.85
