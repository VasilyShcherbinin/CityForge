"""Historic frontages checked against the photographs in historic-check.json."""

import itertools

import numpy as np

from cityforge.scene.details import ashlar, dark, glass, slate

from .streets import WHITE, drawing, panel, window

CIVIC = "relation/3369797"
ADM = "way/186107942"
CAP = "way/185281233"
STAR = "way/183772288"
HOME = "way/183433983"
IDS = {CIVIC, ADM, CAP, STAR, HOME}
STONE = (210, 205, 191)
BRICK = (146, 76, 55)


def _arch(f, x, z, w, h, d=0.08):
    pts = [
        (x + w * 0.5 * np.cos(t), z + h - w * 0.5 + w * 0.5 * np.sin(t))
        for t in np.linspace(0, np.pi, 17)
    ]
    f.shape([(x - w / 2, z), (x + w / 2, z), *pts], d, 0.06, glass)
    for a, b in itertools.pairwise(pts):
        f.line(a, b, d + 0.11, 0.23, ashlar)
    for sign in (-1, 1):
        f.rect(x + sign * w / 2, z, 0.24, h - w / 2, d, 0.21, ashlar)


def _pediment(f, x, z, w):
    f.shape([(x - w / 2, z), (x + w / 2, z), (x, z + 1.69)], -0.23, 0.56, ashlar)
    f.shape(
        [(x - w * 0.39, z + 0.15), (x + w * 0.39, z + 0.15), (x, z + 1.38)],
        0.33,
        0.03,
        BRICK,
    )


def _star(f, w):
    for z in (3.85, 7.23, 10.32, 13.66):
        f.rect(0, z, w, 0.21, 0, 0.26, WHITE)
    for i in range(8):
        x = (i - 3.5) * w / 8
        for j, z in enumerate((0.26, 4.42, 7.92, 11.21)):
            if j < 2 and i in (3, 4):
                continue
            window(f, x, z, 1.19, (2.96, 2.03, 1.83, 1.47)[j])
    _arch(f, 0, 0, 3.65, 3.84)
    _arch(f, 0, 4.12, 3.76, 3.03)
    for x in (-0.82, 0, 0.82):
        f.rect(x, 4.19, 0.08, 2.19, 0.2, 0.07, WHITE)
    f.rect(0, 3.66, w, 0.26, 0, 1.1, STONE)
    for x in np.arange(-w / 2, w / 2, 0.26):
        f.rect(x, 3.91, 0.045, 0.94, 1, 0.055, WHITE)
        f.rect(x, 14.16, 0.08, 0.56, 0, 0.09, WHITE)
    for z, d in [(4.84, 1), (14.68, 0)]:
        f.rect(0, z, w, 0.1, d, 0.14, WHITE)


def _civic(m, base):
    # Measured central halls and library spine, separate from lower courtyard wings.
    for x, y, w, l, h in [(-1134, 1388, 16, 121, 15), (-1135, 1387, 58, 25, 21.43)]:
        m.block(
            x - w / 2, x + w / 2, y - l / 2, y + l / 2, base + 10.9, base + h, STONE
        )
        m.block(
            x - w / 2, x + w / 2, y - l / 2, y + l / 2, base + h, base + h + 0.29, slate
        )
    f = drawing(m, np.array([-1133.6, 1450.21]), np.array([-1, 0.012]))
    f.origin[2] = base
    f.rect(0, 0, 14.1, 14.98, -3.1, 3.23, STONE)
    f.shape([(-7, 14.98), (7, 14.98), (0, 17.16)], -3.2, 3.34, STONE)
    _arch(f, 0, 4, 6.62, 9.9, 0.18)
    for x in (-1.45, 1.45):
        f.rect(x, 4, 0.23, 9.41, 0.32, 0.22, WHITE)
    for side in (-1, 1):
        f.rect(5.98 * side, 0, 1, 14.84, 0.12, 0.42, WHITE)
        for i in range(18):
            z = 4.13 + 0.42 * i
            f.line(
                (-3.21, z), (3.21, z + side * 2.03), 0.39, 0.064, STONE
            ) if side > 0 or i >= 5 else None
    panel(f, 0, 0, 4.96, 3.49, 0.17, dark)
    f.rect(0, 3.52, 6.61, 0.33, 0.13, 0.61, WHITE)


def build(m, p, h, tags, eye):
    from .district import BASE, QUAD, edges, sheet, surface

    k = tags["osm_id"]
    top, colour = {
        CIVIC: (10.95, STONE),
        ADM: (14.96, BRICK),
        CAP: (10.29, (164, 92, 66)),
        STAR: (14.19, WHITE),
        HOME: (14.29, (152, 92, 61)),
    }[k]
    for a, u, w in edges(p.exterior):
        m.group = "Walls"
        m.put(surface(a, u, w, BASE, top), QUAD, colour)
        if w < 2.65:
            continue
        f = drawing(m, a + u * w / 2, u)
        f.origin[2] = BASE
        nx, ny = f.axes[1, :2]
        if k == STAR and nx < -0.9:
            _star(f, w)
            continue
        n = max(1, round(w / 3))
        for i in range(n):
            x = w * ((i + 0.5) / n - 0.5)
            for j in range({CIVIC: 1, CAP: 3, ADM: 3}.get(k, 4)):
                z = 1 + j * {ADM: 4.66, CAP: 3.03}.get(k, 3.55)
                if k == CAP and nx < -0.9 and j == 0 and abs(x) < 2:
                    continue
                if k == ADM and j == 0:
                    _arch(f, x, 0.91, 1.54, 3.14)
                    f.rect(x, 1, 0.069, 2.76, 0.24, 0.07, WHITE)
                else:
                    window(
                        f,
                        x,
                        z,
                        1.23,
                        2.6 if k == ADM else 1.92,
                        trim=ashlar if k == ADM else WHITE,
                    )
        if k == CIVIC:
            continue
        for z in [top - 0.35, 4.55 if k == ADM else 3.7]:
            f.rect(0, z, w, 0.24, 0, 0.33, ashlar)
        if k == CAP:
            f.rect(0, 7.05, w, 0.17, 0, 0.33, STONE)
            if nx < -0.9:
                f.rect(0, 3.68, w, 0.8, 0, 0.48, STONE)
                for x in (-w * 0.46, -3.01, 3.01, w * 0.46):
                    f.rect(x, 0, 0.94, 3.76, 0, 0.41, STONE)
                _arch(f, 0, 0, 3.15, 3.72)
        if k == ADM or (k == HOME and ny > 0.49 and w > 12):
            for sign in (-1, 1):
                for j in range(10):
                    f.rect(
                        sign * (w / 2 - 0.42),
                        0.44 * j,
                        0.72 if j % 2 else 0.87,
                        0.39,
                        0,
                        0.23,
                        ashlar,
                    )
            centres = [-w * 0.42, 0, w * 0.42] if k == ADM and w > 30 else [0]
            for x in centres:
                for sign in (-1, 1):
                    f.rect(x + sign * 2.16, 4.48, 0.54, top - 4.58, 0, 0.37, ashlar)
                _pediment(f, x, top - 0.09, 5.9)
                if k == ADM and w > 30 and x != 0:
                    _arch(f, x, 0, 2.37, 3.99, 0.32)
            if k == HOME:
                f.rect(0, 0, 4.8, 3.62, 0, 1.21, ashlar)
                panel(f, 0, 0, 2.16, 3.11, 1.24, dark)
                f.rect(0, 3.56, 5.45, 0.25, 0, 1.54, slate)
    m.group = "Roof_tiles"
    sheet(m, p, BASE + top, slate)
    if k == CIVIC:
        _civic(m, BASE)
        return 21.72
    if k == CAP:
        xy = np.asarray(p.minimum_rotated_rectangle.exterior.coords[:-1])
        center = xy.mean(axis=0)
        m.loft(
            [(*v, BASE + top) for v in xy],
            [(*(center + 0.68 * (v - center)), BASE + 13.06) for v in xy],
            slate,
        )
        return 13.06
    return {STAR: 14.78, ADM: 16.56, HOME: 15.89}[k]
