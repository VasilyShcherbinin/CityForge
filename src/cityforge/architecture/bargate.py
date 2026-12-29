"""Southampton Bargate, interpreted from the archive views in facades.md."""

from math import cos, pi, sin

import numpy as np
import trimesh

from cityforge import geometry as g
from cityforge.contracts.base import require
from cityforge.contracts.inputs import Polygon
from cityforge.scene.details import Assembly, Face, ashlar, brass, dark, shadow, stone

IRON = (47, 51, 52)
BROWN = (145, 128, 103)
BUFF = (202, 191, 169)
SALT = (221, 212, 192)


def _opening(u, w, h, z=0):
    # Two quadratic segments with a vertical tangent at springing.
    half = [
        (w * (1 - t * t) / 2, h - 0.57 * w * (1 - t) ** 2)
        for t in np.linspace(0, 1, 15)
    ]
    return [
        (u - w / 2, z),
        *[(u - x, y) for x, y in half],
        *[(u + x, y) for x, y in half[-2::-1]],
        (u + w / 2, z),
    ]


def _cut(solid, u, w, h, depth):
    points = _opening(u, w, h, -0.5)
    # Place the cross section upright, extruding towards the south through y=0.
    profile = Polygon(exterior=tuple(reversed(points)), holes=())
    tool = g.transform(
        g.extrude(profile, depth + 1),
        [[1, 0, 0, 0], [0, 0, -1, depth], [0, 1, 0, 0], [0, 0, 0, 1]],
    )
    return g.difference(solid, tool)


def _ring(face, u, w, h, trim):
    for a, b, d, c in [
        (0, 0.21, 0.19, BUFF),
        (0.21, 0.4, 0.13, shadow),
        (0.4, 0.72, 0.18, ashlar),
        (0.72, 1, 0.12, stone),
    ]:

        def curve(t):
            return _opening(u, w + 2 * t * trim, h + 1.1 * t * trim)

        face.shape(curve(a) + curve(b)[::-1], 0, d, c)
    for s in [-1, 1]:
        face.rect(
            u + s * (w + trim) / 2, h - 0.57 * w, trim + 0.1, 0.1, 0.01, 0.22, BUFF
        )


def _facing(face, span, top, gaps):
    """Stagger courses while keeping each arch clear to the edge of its reveal."""
    y = 0.0
    rng = face.assembly.rng
    while top - y > 0.04:
        h = min(top - y, rng.uniform(0.12, 0.24))
        start = -span / 2
        for u, w, apex in gaps:
            if y >= apex:
                continue
            t = max(0.0, 1 - ((apex - y) / (0.57 * w)) ** 0.5)
            r = w * (1 - t * t) / 2
            if u - r - start > 0.04:
                face.blocks(u - r - start, y, y + h, (start + u - r) / 2)
            start = u + r
        if span / 2 - start > 0.04:
            face.blocks(span / 2 - start, y, y + h, (start + span / 2) / 2)
        y += h


def _gate(face, u, w, h):
    # Gated blind recesses behind the south elevation.
    for dx in np.linspace(-w * 0.45, w * 0.45, 11):
        top = h - 0.57 * w - 0.34 + 0.3 * (1 - abs(dx) / w)
        face.rect(u + dx, 0, 0.027, top, -0.23, 0.045, IRON)
        face.shape(
            [(u + dx - 0.05, top), (u + dx + 0.05, top), (u + dx, top + 0.145)],
            -0.25,
            0.06,
            IRON,
        )
    for z in [0.22, 1.02, h - 0.57 * w - 0.27]:
        face.rect(u, z, w, 0.058, -0.24, 0.068, IRON)
    face.rect(u, 0, 0.07, h - 0.57 * w + 0.15, -0.24, 0.08, IRON)


def _shield(face, u, z, w, c):
    def shape(w):
        return [
            (u - w * 0.5, z + w * 0.56),
            (u + w * 0.5, z + w * 0.56),
            (u + w * 0.4, z - w * 0.25),
            (u, z - w * 0.58),
            (u - w * 0.4, z - w * 0.25),
        ]

    face.shape(shape(w), 0.28, 0.075, brass)
    face.shape(shape(w * 0.86), 0.35, 0.03, c)
    face.rect(u, z - 0.42 * w, 0.14 * w, 0.87 * w, 0.38, 0.02, SALT)
    face.rect(u, z + 0.03 * w, 0.78 * w, 0.13 * w, 0.38, 0.02, SALT)


def _south(m, face, width, H, holes):
    m.group = "Masonry"
    _facing(face, width, H, holes)
    for s in [-1, 1]:
        u = s * (width / 2 - 0.4)
        for a, b, t in [(0, 0.33, 0.64), (0.33, 0.51, 0.47), (0.51, 0.79, 0.3)]:
            face.rect(u, H * a, 0.8, H * (b - a), 0, t, stone)
            face.rect(u, H * b - 0.13, 0.88, 0.14, 0, t + 0.04, BUFF)
            for z in np.arange(H * a + 0.22, H * b - 0.13, 0.32):
                face.rect(u, z, 0.8, 0.018, t, 0.012, BROWN)
    level = max(H * 0.465, holes[2][2] + 0.52)
    face.rect(0, level - 0.12, width, 0.14, 0, 0.32, ashlar)
    m.group = "Arches"
    for u, w, h in holes:
        _ring(face, u, w, h, 0.43 if u == 0 else 0.22)
        if u:
            _gate(face, u, w, h)
    m.group = "Windows"
    wh = min(3.12, H - level - 0.7)
    for u in [-0.28, -0.095, 0.095, 0.28]:
        pos = u * width
        face.tracery(pos, level + 0.11, 1.38, wh)
        for sign in [-1, 1]:
            mid = pos + sign * 0.32
            for dx in [-0.116, 0.116]:
                face.rect(mid + dx, level + 0.15, 0.022, wh - 1.23, 0.13, 0.03, shadow)
            for z in np.arange(level + 0.4, level + wh - 1.13, 0.31):
                face.rect(mid, z, 0.53, 0.021, 0.13, 0.03, shadow)
    # Trefoiled central niche, abstract carved figure, sundial and western bell.
    m.group = "Heraldry"
    face.arch(0, level + 0.1, 0.91, wh * 0.73, 0.13, fill=BROWN)
    for dx in [-0.13, 0.13]:
        face.rect(dx, level + 0.1, 0.13, 0.66, 0.17, 0.21, BUFF)
    face.shape(
        [
            (-0.33, level + 0.67),
            (0.33, level + 0.67),
            (0.21, level + 1.12),
            (0.24, level + 1.6),
            (-0.24, level + 1.6),
            (-0.21, level + 1.12),
        ],
        0.13,
        0.3,
        ashlar,
    )
    x = face.origin[0]
    m.drum(x, -0.28, 0.13, level + 1.57, 0.16, level + 1.85, BUFF, 12)
    face.rect(0, H - 0.8, 0.91, 1.1, 0, 0.12, BUFF)
    for dx in [-0.4, 0.4]:
        face.line((0, H + 0.06), (dx, H - 0.65), 0.145, 0.027, dark)
    face.line((0, H + 0.06), (-0.1, H - 0.76), 0.145, 0.025, dark)
    u = -0.37 * width
    for dx in [-0.43, 0.43]:
        face.rect(u + dx, H - 0.1, 0.19, 0.88, -0.34, 0.57, BUFF)
    face.shape(
        [(u - 0.6, H + 0.77), (u + 0.6, H + 0.77), (u, H + 1.29)], -0.47, 0.78, ashlar
    )
    m.drum(x + u, 0.03, 0.27, H + 0.05, 0.14, H + 0.44, IRON, 18)
    m.drum(x + u, 0.03, 0.3, H + 0.015, 0.3, H + 0.08, IRON, 18)
    face.rect(u, H + 0.4, 0.06, 0.42, -0.03, 0.08, IRON)
    for p in (-0.3, 0.3):
        face.rect(p * width, H - 0.36, 0.082, 0.96, 0.06, 0.04, dark)
        face.rect(p * width, H + 0.05, 0.44, 0.083, 0.06, 0.04, dark)


def _north(m, face, span, peak, w, h):
    m.group = "Masonry"
    _facing(face, span, peak - 1, [(0, w, h)])
    m.group = "Arches"
    _ring(face, 0, w, h, 0.42)
    m.group = "Masonry"
    band = h + 0.56
    for s in [-1, 1]:
        u = s * (w / 2 + 0.73)
        face.rect(u, 0, 0.91, peak - 1.7, 0, 0.49, stone)
        for z in np.arange(0.25, peak - 1.8, 0.31):
            face.rect(u, z, 0.88, 0.014, 0.49, 0.016, BROWN)
        face.rect(u, band - 0.08, 1.04, 0.16, 0.35, 0.26, BUFF)
        face.rect(u, band + 0.11, 0.71, 0.84, 0.48, 0.1, BROWN)
        face.rect(u * 0.57, band + 1.39, 0.107, 1.47, 0.04, 0.08, dark)
    face.rect(0, band, span, 0.95, 0.011, 0.12, BUFF)
    for z in [band, band + 0.88]:
        face.rect(0, z, span, 0.10, 0.09, 0.21, ashlar)
    face.rect(0, band + 1.22, 0.11, 1.97, 0.02, 0.10, IRON)
    face.rect(0, band + 2.12, 0.66, 0.09, 0.02, 0.12, IRON)
    m.group = "Heraldry"
    colors = [(83, 85, 78), (111, 62, 52), (156, 127, 74), (51, 80, 105), (131, 52, 42)]
    for i in range(-2, 3):
        u = i * (w + 0.12) / 5
        face.rect(u, band + 0.14, 0.69, 0.65, 0.12, 0.13, BROWN)
        _shield(face, u, band + 0.45, 0.47, colors[i + 2])
    for s in (-1, 1):
        _shield(face, s * (w / 2 - 0.21), h - 0.04, 0.37, colors[s])
        _shield(face, s * (span / 2 - 0.44), band + 0.46, 0.45, colors[s])
        # Paired heraldic sentinels on projecting stone plinths.
        u = s * (span / 2 - 0.39)
        face.rect(u, 0, 0.91, 1.7, 0, 0.94, stone)
        face.rect(u, 1.69, 1.02, 0.2, 0, 1.04, BUFF)
        x, y, _ = face.pos(u, 0, 0.54)
        m.drum(x, y, 0.36, 1.88, 0.21, 2.77, IRON, 10)
        m.drum(x, y, 0.23, 2.67, 0.28, 2.96, dark, 10)
        m.drum(x, y, 0.28, 2.96, 0.17, 3.13, IRON, 10)
        m.box((x, y + 0.2, 2.92), (0.27, 0.34, 0.18), IRON)
        for sign in [-1, 1]:
            m.drum(x + sign * 0.17, y, 0.08, 3.02, 0.025, 3.19, dark, 8)
            m.beam(
                (x + sign * 0.19, y + 0.33, 1.94),
                (x + sign * 0.15, y + 0.12, 2.68),
                0.115,
                IRON,
            )
    # Corbelled gallery above the heraldry.
    m.group = "Battlements"
    for u in np.linspace(-span * 0.47, span * 0.47, 10):
        for j in range(4):
            face.rect(
                u,
                peak - 2.71 + 0.21 * j,
                0.29 + 0.04 * j,
                0.22,
                0,
                0.23 + 0.11 * j,
                BUFF,
            )
    for i in range(9):
        pitch = span * 0.94 / 9
        u = (i - 4) * pitch
        face.shape(
            [
                (u + pitch * 0.51 * cos(t), peak - 1.9 + 0.36 * sin(t))
                for t in np.linspace(0, pi, 13)
            ]
            + [(u - pitch * 0.51, peak - 1.1), (u + pitch * 0.51, peak - 1.1)],
            0,
            0.59,
            ashlar,
        )


def _merlons(face, length, z, count, full, depth=0.44):
    pitch = length / (count - 0.25)
    for u in np.linspace(
        -(length - 0.75 * pitch) / 2, (length - 0.75 * pitch) / 2, count
    ):
        face.rect(u, z - 0.02, 0.75 * pitch, full - 0.08, -depth, 0.05 + depth, stone)
        face.rect(
            u,
            z + full - 0.1,
            0.75 * pitch + 0.04,
            0.10,
            -depth - 0.02,
            0.13 + depth,
            BUFF,
        )
        for h in np.arange(0.18, full - 0.1, 0.2):
            face.rect(u, z + h, 0.75 * pitch, 0.009, 0.05, 0.012, BROWN)


def _tower(m, x, y, r, H):
    m.group = "Towers"
    n = 32
    m.drum(x, y, r, 0, r, H, stone, n)
    m.drum(x, y, r + 0.1, 0, r + 0.03, 0.62, BUFF, n)
    m.drum(x, y, r + 0.09, H - 0.14, r + 0.09, H + 0.015, BUFF, n)
    for j in range(n):
        a = (j + 0.5) * 2 * pi / n
        face = Face(
            m,
            x + r * cos(pi / n) * cos(a),
            y + r * cos(pi / n) * sin(a),
            90 + 360 * (j + 0.5) / n,
        )
        face.blocks(2 * r * sin(pi / n), 0.62, H - 0.14)
        if j in [0, 4, 8, 12, 16]:
            face.rect(0, H - 2, 0.13, 1, 0.03, 0.06, IRON)
            face.rect(0, H - 1.55, 0.37, 0.095, 0.03, 0.06, IRON)
    for j in range(11):
        a = j * 2 * pi / 11
        if sin(a) < -0.15 or (x < 5 and cos(a) > 0.32) or (x > 5 and cos(a) < -0.32):
            continue
        face = Face(m, x + r * cos(a), y + r * sin(a), 90 + 360 * j / 11)
        face.rect(0, H - 0.06, 0.39 * r, 0.59, -0.38, 0.39, stone)
        face.rect(0, H + 0.53, 0.39 * r + 0.04, 0.08, -0.41, 0.47, BUFF)


def build(params: dict) -> trimesh.Scene:
    """Return a Y-up GLB scene with a boolean-cut gatehouse and loose details."""
    W, D, H, P = (float(params[k]) for k in ("width", "depth", "wall_height", "peak"))
    w = float(params.get("arch_width", 3.6))
    h = float(params.get("arch_height", 4.6))
    require(
        15 <= W <= 18
        and 13 <= D <= 16
        and 9.5 <= H <= 11.5
        and 11.8 <= P <= 14.5
        and P >= H + 1.3,
        "invalid Bargate envelope",
    )
    require(3.6 <= w <= 4.8 and 4.5 <= h <= 5.8, "invalid arch size")
    m = Assembly(seed=27050359)
    C = W / 2
    shoulder = D * 0.63
    span = 0.54 * W
    x = (W - span) / 2
    holes = [
        (-W * 0.382, 1.18, 2.47),
        (-W * 0.247, 1.83, 3.77),
        (0.0, w, h),
        (W * 0.247, 1.83, 3.77),
        (W * 0.382, 1.18, 2.47),
    ]
    # The upper northern projection is taller than the south hall.
    outline = Polygon(
        exterior=(
            (0.0, 0.0),
            (W, 0.0),
            (W, shoulder),
            (W - x, shoulder),
            (W - x, D),
            (x, D),
            (x, shoulder),
            (0.0, shoulder),
        ),
        holes=(),
    )
    base = g.extrude(outline, H)
    raised = g.transform(
        g.box((span, D - shoulder, P - 1 - H + 0.1)),
        [[1, 0, 0, x], [0, 1, 0, shoulder], [0, 0, 1, H - 0.1], [0, 0, 0, 1]],
    )
    body = g.union([base, raised])
    for u, wi, hi in holes:
        body = _cut(body, C + u, wi, hi, D + 1 if not u else D * 0.34)
    m.group = "Gatehouse"
    mesh = g.to_mesh(body)
    m.put(mesh.vertices, mesh.faces, shadow)
    south = Face(m, C, 0, 0)
    north = Face(m, C, D, 180)
    _south(m, south, W, H, holes)
    _north(m, north, span, P, w, h)
    m.group = "Battlements"
    _merlons(south, W, H, 7, 0.85)
    north.rect(0, P - 1.22, span, 0.28, -0.45, 1.08, BUFF)
    _merlons(Face(m, C, D + 0.54, 180), span, P - 1, 6, 1.0)
    for s in (-1, 1):
        side = Face(m, C + s * C, shoulder / 2, 90 * s)
        m.group = "Masonry"
        side.blocks(shoulder, 0, H)
        for u in [-0.22, 0.21]:
            side.rect(u * shoulder, H - 0.31 * H, 0.16, 1.27, 0.03, 0.09, IRON)
        m.group = "Battlements"
        _merlons(side, shoulder, H, 5, 0.78)
        _merlons(
            Face(m, C + s * span / 2, (D + shoulder) / 2, 90 * s),
            D - shoulder,
            P - 1,
            4,
            1.0,
        )
        m.group = "Masonry"
        Face(m, C + s * span / 2, (D + shoulder) / 2, 90 * s).blocks(
            D - shoulder, 0, P - 1
        )
        _tower(m, C + s * W * 0.325, shoulder + 0.53, W * 0.168, H + 0.19)
    return m.scene()
