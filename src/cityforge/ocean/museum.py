"""Solent Sky exterior study. See studies/ocean-village/museum.md."""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np

from cityforge.scene.details import Assembly, Face

BASE = 2.6
STEEL = (177, 184, 187)
RIB = (133, 142, 151)
LIGHT = (210, 215, 217)
GREEN = (92, 160, 131)
RED = (134, 62, 68)
GLASS = (66, 84, 91)
BLUE = (29, 74, 126)
WHITE = (247, 245, 231)


def _arc(x, y, r, start=0, end=pi):
    return [(x + r * cos(t), y + r * sin(t)) for t in np.linspace(start, end, 25)]


def _trim(f, points, d, size, color):
    for p, q in pairwise(points):
        f.line(p, q, d, size, color)


def _label(f, u, z, s):
    # Draw the lettering with strokes so it survives a plain vertex-colour GLB.
    glyphs = {
        "S": "240402222000",
        "O": "0020240400",
        "L": "040020",
        "E": "20000424 0222",
        "N": "00042024",
        "T": "0424 1410",
        "K": "0004 240220",
        "Y": "041224 1210",
    }
    for i, c in enumerate("SOLENT SKY"):
        for path in glyphs.get(c, "").split():
            pts = [
                (u + s * (x + 3 * i - 14.5), z + s * y)
                for x, y in zip(map(int, path[::2]), map(int, path[1::2]))
            ]
            _trim(f, pts, 0.32, 0.43 * s, WHITE)


def _entrance(m, width):
    m.group = "Solent_Sky_Albert_Road"
    f = Face(m, 0, width / 2, -90)
    # The mapped doorway is 4.62 m from the south corner.
    u = width / 2 - 4.62
    f.rect(u, 0, 4.1, 3, -0.04, 0.27, BLUE)
    f.rect(u, 0.08, 3.78, 2.68, 0.23, 0.05, GLASS)
    for j in range(-2, 3):
        f.rect(u + j * 0.93, 0, 0.09, 2.8, 0.28, 0.06, LIGHT)
    f.rect(u, 2.32, 3.88, 0.09, 0.28, 0.07, LIGHT)
    f.rect(u, 2.96, 5, 0.23, 0.02, 1.5, BLUE)
    f.rect(u, 3.19, 5, 0.12, 0.02, 1.5, LIGHT)
    for sign in (-1, 1):
        f.rect(u + sign * 2.23, 0, 0.105, 3, 1.25, 0.105, STEEL)
        f.rect(u + sign * 0.16, 0.95, 0.046, 0.5, 0.35, 0.15, WHITE)
    f.rect(0, 5.2, 15.6, 2.92, 0.12, 0.14, BLUE)
    _label(f, 1.43, 5.8, 0.43)
    for r, c, d in [
        (1.13, WHITE, 0.26),
        (0.97, BLUE, 0.29),
        (0.65, WHITE, 0.32),
        (0.36, (191, 57, 48), 0.35),
    ]:
        f.shape(_arc(-6.19, 6.65, r, 0, 2 * pi)[:-1], d, 0.035, c)
    for j in range(4):
        f.rect(-8 + j * 2.6, 0.92, 2.25, 2.14, 0.13, 0.09, GLASS)
        f.rect(-8 + j * 2.6, 0.9, 2.32, 0.13, 0.19, 0.08, LIGHT)
        f.rect(-8 + j * 2.6, 1, 0.06, 2, 0.22, 0.05, STEEL)


def _bay(m, x, y):
    m.group = "Solent_Sky_Saltmarsh_Road"
    f = Face(m, x, y, 180)
    # The barrel crosses the eave and disappears into the roof slope.
    r = 2.54
    spring = 10.16
    crown = _arc(0, spring, r)
    f.shape([(-r, 0), (r, 0), *crown], -10.1, 10.1, STEEL)
    f.shape([(-r, 0.16), (r, 0.16), *crown], 0, 0.07, GLASS)
    # Pale upper vault and alternating translucent roof panels. Opaque
    # colours approximate the diffusion seen from Saltmarsh Road.
    f.shape([(-r, 7.57), (r, 7.57), *crown], 0.071, 0.008, (171, 165, 148))
    for j in range(5):
        for a, b in pairwise(crown):

            def pos(pt, d):
                u, z = pt
                return f.pos(u * 1.004, spring + (z - spring) * 1.004, d)

            m.put(
                [pos(a, -j), pos(b, -j), pos(b, -j - 1), pos(a, -j - 1)],
                [[0, 1, 2], [0, 2, 3]],
                (198, 194, 179) if j % 2 else (184, 182, 169),
            )
        _trim(f, crown, -j - 1, 0.056, RIB)
    _trim(f, crown, 0.1, 0.16, GREEN)
    for radius, c in [(r, RED), (0.83, GREEN)]:
        _trim(
            f,
            _arc(0, spring, radius, pi if c == RED else 0, 2 * pi if c == RED else pi),
            0.1,
            0.063,
            c,
        )
    for t in (pi / 4, pi / 2, 3 * pi / 4):
        f.line(
            (0.83 * cos(t), spring + 0.83 * sin(t)),
            (r * cos(t), spring + r * sin(t)),
            0.11,
            0.065,
            GREEN,
        )
    for u in (-r, -0.83, 0.83, r):
        f.rect(u, 0, 0.112, spring, 0.074, 0.08, GREEN)
    for z in (1.17, 2.43, 3.72, 4.98, 6.28, 7.57, spring):
        f.rect(0, z, 2 * r, 0.10, 0.08, 0.08, GREEN if z >= 7 else RED)
    f.rect(0, 0, 2 * r, 1.21, 0.09, 0.08, STEEL)
    for side in (-1, 1):
        # Quarter-round shoulders recessed behind the glazed centre.
        base = 3.85
        pts = _arc(
            side * r,
            base,
            3.72,
            0 if side == 1 else pi / 2,
            pi / 2 if side == 1 else pi,
        )
        outline = [(pts[-1][0], 0), (pts[0][0], 0), *pts]
        f.shape(outline, -6.76, 5.4, (99, 112, 104))
        f.shape(outline, -1.36, 0.05, GLASS)
        _trim(f, pts, -1.27, 0.15, GREEN)
        for radius in (1.25, 2.48):
            _trim(
                f,
                _arc(
                    side * r,
                    base,
                    radius,
                    0 if side == 1 else pi / 2,
                    pi / 2 if side == 1 else pi,
                ),
                -1.24,
                0.071,
                RED,
            )
        f.line((side * r, base), (side * (r + 2.63), base + 2.63), -1.25, 0.08, RED)
        f.rect(side * (r + 1.86), 0, 3.72, 1.18, -1.30, 0.08, STEEL)
        for i in range(4):
            f.rect(side * (r + i * 1.24), 0, 0.097, base, -1.31, 0.12, RED)
        for z in (1.2, 2.52, base):
            f.rect(
                side * (r + 1.86),
                z,
                3.72,
                0.105,
                -1.27,
                0.09,
                GREEN if z == base else RED,
            )
        flank = Face(m, x - side * (r + 3.72), y - 4.06, -90 * side)
        flank.rect(0, 1.2, 5.4, 2.63, 0, 0.07, GLASS)
        for u in np.linspace(-2.68, 2.68, 6):
            flank.rect(u, 0, 0.1, base, 0.07, 0.08, RED)
        flank.rect(0, 2.52, 5.4, 0.1, 0.07, 0.08, RED)


def museum(m, p, h):
    """Place the study using the surveyed longest edge, facing north-east."""
    coords = np.asarray(p.exterior.coords)
    edges = np.diff(coords, axis=0)
    i = np.linalg.norm(edges, axis=1).argmax()
    a = coords[i]
    length = np.linalg.norm(edges[i])
    u = edges[i] / length
    v = np.array([-u[1], u[0]])
    xy = (coords - a) @ np.array([u, v]).T
    width = np.median(xy[(xy[:, 1] > 15) & (xy[:, 1] < 25), 1])
    point = xy[xy[:, 1] > 25].mean(axis=0)
    rise = 1.21
    ridge = h + 0.09
    eave = ridge - rise
    local = Assembly()
    local.group = "Solent_Sky_hangar"
    end = Face(local, 0, width / 2, -90)
    end.shape(
        [
            (-width / 2, 0),
            (width / 2, 0),
            (width / 2, eave),
            (0, ridge),
            (-width / 2, eave),
        ],
        -length,
        length,
        STEEL,
    )
    for side in (0, 180):
        f = Face(local, length / 2, width if side else 0, side)
        for z in np.arange(0.14, eave - 0.46, 0.205):
            f.rect(0, z, length, 0.064, 0, 0.067, RIB)
        for x in np.linspace(-length / 2, length / 2, 11):
            f.rect(x, 0, 0.11, eave - 0.46, 0.07, 0.06, LIGHT)
    for j, side in enumerate((-90, 90)):
        f = Face(local, j * length, width / 2, side)
        for z in np.arange(0.14, eave, 0.205):
            f.rect(0, z, width, 0.064, 0, 0.067, RIB)
    local.group = "Solent_Sky_roof"
    for s in (-1, 1):
        profile = [(0, ridge), (s * (width / 2 - 0.44), eave + 0.05)]
        profile.extend(
            (s * (width / 2 - 0.44 + 0.52 * sin(t)), eave - 0.47 + 0.52 * cos(t))
            for t in np.linspace(0, pi / 2, 9)[1:]
        )
        end.shape(
            [*profile, *[(x, z + 0.115) for x, z in reversed(profile)]],
            -length - 0.04,
            length + 0.08,
            LIGHT,
        )
        for x in np.linspace(0, length, 54):
            local.beam(
                (x, width / 2, ridge + 0.12),
                (x, width / 2 + s * (width / 2 - 0.44), eave + 0.17),
                0.043,
                RIB,
            )
    # Paired ribbed service leaves west of the projecting bay.
    local.group = "Solent_Sky_Saltmarsh_Road"
    door = Face(local, point[0] - 11.7, width, 180)
    door.rect(0, 0, 3.25, 3.24, 0.14, 0.04, GLASS)
    for x in (-0.78, 0.78):
        door.rect(x, 0.06, 1.49, 3.10, 0.18, 0.04, STEEL)
        for z in np.arange(0.14, 3.14, 0.205):
            door.rect(x, z, 1.49, 0.064, 0.22, 0.067, RIB)
    for x in (-1.59, 0, 1.59):
        door.rect(x, 0, 0.064, 3.24, 0.25, 0.055, LIGHT)
    door.rect(0, 3.2, 3.27, 0.09, 0.24, 0.08, RIB)
    _bay(local, *point)
    _entrance(local, width)
    matrix = np.array([[*u, 0], [*v, 0], [0, 0, 1]])
    for name, items in local.parts.items():
        for vertices, faces, color in items:
            m.parts[name].append((vertices @ matrix + [*a, BASE], faces, color))
