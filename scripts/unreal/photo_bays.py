"""Atlantic and Pacific Close frontages, from the reviewed address views.
Meters ENU, local -Y faces the street. See photo-bays.md for assumptions.
"""

import hashlib
import json
from pathlib import Path

import numpy as np
import trimesh
from frontages import MODEL, REPORT
from marina_homes import DARK, IVORY, V2, WHITE, ZINC, orient, strip
from union_castle import Geometry

BUFF = (187, 155, 106)
RED = (148, 68, 49)
BLUE = (42, 78, 140)
DEEP = (32, 57, 93)
PANE = (65, 89, 104)
ROOF = (87, 83, 80)
STONE = (206, 177, 132)
GREEN = (43, 106, 84)
WALL = 0.608


def window(m, x, z, w, h, d, lights=2):
    """Pale recessed casements without the continuous v2 transom."""
    strip(m, x, z - 0.026, w + 0.066, h + 0.05, d + 0.006, DARK)
    strip(m, x, z, w, h, d + 0.014, WHITE)
    strip(m, x, z + 0.048, w - 0.1, h - 0.098, d + 0.021, PANE, "glass")
    for j in range(1, lights):
        m.box(
            x - w / 2 + w * j / lights, -d - 0.036, z, 0.046, 0.054, h, WHITE, "paint"
        )
    m.box(x, -d - 0.046, z - 0.059, w + 0.106, 0.133, 0.055, IVORY, "paint")
    for dx in (-w / 2, w / 2):
        m.box(x + dx, -d - 0.017, z, 0.045, 0.082, h, IVORY, "paint")


def lintel(m, x, z, w, d, stone):
    """Shallow segmental brick arch with a pale central key on Pacific."""
    for i in range(12):
        pts = []
        for k, h in [(i, 0), (i + 1, 0), (i + 1, 0.116), (i, 0.116)]:
            s = k / 6 - 1
            pts.append((x + s * w / 2, -d, z + h + 0.084 * (1 - s * s)))
        m.poly(pts, STONE if stone else DARK, "stone")
        if i:
            strip(
                m,
                x + (i / 6 - 1) * w / 2,
                z + 0.084 * (1 - (i / 6 - 1) ** 2),
                0.009,
                0.115,
                d + 0.005,
                ZINC,
            )
    if stone:
        m.box(x, -d - 0.012, z + 0.065, 0.147, 0.062, 0.155, (230, 204, 164), "stone")


def garage(m, x, z, w, h, pacific):
    strip(m, x, z, w, h, 0.621, DARK)
    strip(m, x, z + 0.035, w - 0.087, h - 0.062, 0.631, IVORY if pacific else BLUE)
    if pacific:
        for i in range(1, 23):
            strip(m, x, z + h * i / 23, w - 0.09, 0.012, 0.637, (173, 172, 169))
    else:
        for i in range(3):
            for j in range(3):
                dx = (w - 0.18) / 3
                dz = (h - 0.14) / 3
                cx = x + (i - 1) * dx
                base = z + 0.07 + j * dz
                strip(m, cx, base + 0.052, dx - 0.106, dz - 0.104, 0.637, DEEP)
                strip(m, cx, base + 0.073, dx - 0.153, dz - 0.15, 0.647, BLUE)
                strip(m, cx, base + 0.052, dx - 0.113, 0.019, 0.65, (78, 111, 170))
    m.box(x, -0.663, z + h * 0.44, 0.152, 0.038, 0.038, DARK, "paint")


def entry(m, x, z, w, h, colour):
    strip(m, x, z, w, h, 0.617, (139, 127, 108))
    strip(m, x, z, 0.985, h, 0.625, DARK)
    strip(m, x, z + 0.028, 0.91, h - 0.056, 0.636, colour)
    for side in (-1, 1):
        strip(m, x + side * 0.159, z + h * 0.39, 0.126, h * 0.47, 0.643, PANE, "glass")
        strip(m, x + side * 0.151, z + 0.137, 0.241, h * 0.247, 0.647, (122, 119, 108))
        strip(m, x + side * 0.151, z + 0.16, 0.211, h * 0.247 - 0.047, 0.652, colour)
    m.box(x + 0.34, -0.677, z + 0.927, 0.121, 0.052, 0.032, ZINC, "plain")
    m.box(x, -0.68, z + 0.013, 1.027, 0.141, 0.035, IVORY, "stone")


def ground(m, x, z, w, step, pacific, door_left, converted=False):
    # Retain the stock geometry behind the replacement skin, including the
    # 559 mm stock canopy. The upper sill is 568 mm proud of the brick.
    split = w * 0.34 if door_left else w * 0.66
    a = x - w / 2
    b = a + split
    m.box(x, -0.302, z, w - 0.008, 0.608, step + 0.006, IVORY, "paint")
    for pos, span in [(a + 0.069, 0.14), (b, 0.192), (a + w - 0.069, 0.14)]:
        m.box(pos, -0.682, z, span, 0.194, step - 0.037, IVORY, "paint")
    for left, right, isdoor in [
        (a + 0.14, b - 0.096, door_left),
        (b + 0.096, a + w - 0.14, not door_left),
    ]:
        cx = (left + right) / 2
        width = right - left
        h = min(2.18, step - 0.218)
        if isdoor:
            entry(m, cx, z, width, h, DARK if pacific and not converted else WHITE)
        elif converted:
            window(m, cx, z + 0.065, width - 0.079, h - 0.105, 0.622, 3)
        else:
            garage(m, cx, z, width, h, pacific)
        m.box(cx, -0.688, z + h, width, 0.183, step - h - 0.037, IVORY, "paint")
        if pacific:
            # Continuous arch soffit in front of the inset door.
            for i in range(14):
                points = []
                for k, top in [(i, False), (i + 1, False), (i + 1, True), (i, True)]:
                    s = k / 7 - 1
                    points.append(
                        (
                            cx + s * width / 2,
                            -0.784,
                            z + h + (0.04 if top else -0.016 - 0.138 * s * s),
                        )
                    )
                m.poly(points, WHITE, "paint")
    m.box(
        x,
        -0.694,
        z + step - 0.048,
        w - 0.002,
        0.2,
        0.061,
        STONE if pacific else DARK,
        "paint",
    )


def dormer(m, x, z, w, h, depth, back):
    """Return the gable roof into the original slope, with raised bargeboards."""
    peak = z + h + w * 0.412
    e = z + h
    m.box(x, (back - depth) / 2, z, w, back + depth, h, IVORY, "paint")
    m.poly(
        [(x - w / 2, -depth, e), (x + w / 2, -depth, e), (x, -depth, peak)],
        WHITE,
        "paint",
    )
    m.poly([(x + w / 2, back, e), (x - w / 2, back, e), (x, back, peak)], ROOF, "slate")
    for side in [-1, 1]:
        edge = x + side * (w / 2 + 0.092)
        pts = [
            (x, -depth - 0.109, peak + 0.051),
            (edge, -depth - 0.109, e - 0.026),
            (edge, back, e - 0.026),
            (x, back, peak + 0.051),
        ]
        m.poly(pts[::side], ROOF, "slate")
        m.poly(
            [
                pts[0],
                pts[1],
                (edge, -depth - 0.109, e - 0.11),
                (x, -depth - 0.109, peak - 0.033),
            ][::-side],
            DARK,
            "paint",
        )
        m.poly(
            [
                (edge, -depth - 0.109, e - 0.026),
                (edge, -depth - 0.109, e - 0.11),
                (edge, back, e - 0.11),
                (edge, back, e - 0.026),
            ][::side],
            ROOF,
            "slate",
        )
    m.box(
        x,
        (back - depth - 0.109) / 2,
        peak + 0.01,
        0.107,
        back + depth + 0.11,
        0.079,
        (109, 83, 67),
        "clay",
    )
    window(m, x, z + 0.039, w - 0.149, h - 0.09, depth, 3 if w > 2 else 2)


def deck(m, x, z, w, d, green=False):
    colour = GREEN if green else BLUE
    m.box(x, -d / 2, z - 0.147, w, d, 0.142, colour, "paint")
    m.box(x, -d, z - 0.017, w + 0.016, 0.072, 0.061, DEEP, "paint")
    for side in (-1, 1):
        m.box(
            x + side * (w / 2 - 0.024),
            -d / 2,
            z + 0.974,
            0.048,
            d,
            0.06,
            colour,
            "paint",
        )
    for i in range(4):
        m.box(
            x + (i / 3 - 0.5) * (w - 0.05), -d, z, 0.046, 0.059, 1.013, colour, "paint"
        )
    m.box(x, -d, z + 0.971, w, 0.072, 0.057, (85, 54, 37) if green else colour, "paint")
    if green:
        for j in range(3):
            for sign in (-1, 1):
                m.poly(
                    [
                        (x + (j / 3 - 0.5) * w, -d - 0.028, z + 0.503 - sign * 0.375),
                        (
                            x + ((j + 1) / 3 - 0.5) * w,
                            -d - 0.028,
                            z + 0.503 + sign * 0.375,
                        ),
                        (
                            x + ((j + 1) / 3 - 0.5) * w,
                            -d - 0.028,
                            z + 0.536 + sign * 0.375,
                        ),
                        (x + (j / 3 - 0.5) * w, -d - 0.028, z + 0.536 - sign * 0.375),
                    ],
                    GREEN,
                    "paint",
                )
    else:
        for j in range(3):
            strip(
                m,
                x + (j - 1) * w / 3,
                z + 0.072,
                w / 3 - 0.045,
                0.846,
                d - 0.012,
                (72, 94, 105),
                "glass",
            )
        for side in [-1, 1]:
            m.box(
                x + side * (w / 2 - 0.02),
                -(d + WALL) / 2,
                z + 0.07,
                0.022,
                d - WALL,
                0.858,
                PANE,
                "glass",
            )


def cladding(m, x, z, w, h, d):
    m.box(x, -(WALL + d) / 2, z, w, d - WALL, h, BLUE, "paint")
    for j in range(1, 9):
        m.box(x + (j / 9 - 0.5) * w, -d, z, 0.019, 0.03, h, DEEP, "paint")
    m.box(x, -d, z + h - 0.028, w + 0.02, 0.079, 0.04, DARK, "paint")


def atlantic(m, n, z, w, h):
    step = h / 3
    x = w / 2
    ground(m, x, z, w, step, False, n in {8, 10, 12, 58, 62})
    pair_offset = {61: 0.226, 62: -0.226}.get(n, 0) * w
    bay = n in {1, 6, 11}
    balcony = n in {7, 8, 12, 58, 59}
    start = z + step
    top = z + h + 0.126
    eave = start + step * 1.135
    m.box(
        x, -WALL / 2, start + 0.008, w - 0.008, WALL, top - start - 0.008, BUFF, "buff"
    )
    if n == 8:
        # The exposed end has a full-width brick gable.
        peak = top + 1.52
        m.poly([(0, -WALL, top), (w, -WALL, top), (x, -WALL, peak)], BUFF, "buff")
        for i in [-1, 1]:
            end = x + i * (x + 0.048)
            m.poly(
                [
                    (x, -0.72, peak),
                    (end, -0.72, top),
                    (end, 2.65, top),
                    (x, 2.65, peak),
                ][::i],
                ROOF,
                "slate",
            )
        window(m, x, eave + 0.28, 1.71, 1.332, WALL)
        lintel(m, x, eave + 1.631, 1.82, WALL + 0.06, False)
    else:
        # Top storey sits behind a tiled apron and dormer shoulders.
        depth = 1.038
        m.poly(
            [
                (0, -depth, eave),
                (w, -depth, eave),
                (w, -0.62, top + 0.046),
                (0, -0.62, top + 0.046),
            ],
            ROOF,
            "slate",
        )
        m.poly(
            [
                (0, -0.62, top + 0.046),
                (w, -0.62, top + 0.046),
                (w, 0.75, top + 0.071),
                (0, 0.75, top + 0.071),
            ],
            ROOF,
            "slate",
        )
        for j in range(1, 12):
            f = j / 12
            m.box(
                x,
                -depth + f * (depth - 0.62),
                eave + f * (top + 0.046 - eave),
                w,
                0.041,
                0.021,
                (69, 66, 64),
                "slate",
            )
        for side in [0, w]:
            m.poly(
                [(side, -depth, eave), (side, -0.62, top + 0.046), (side, -0.59, eave)],
                ROOF,
                "slate",
            )
        m.box(x, -depth, eave - 0.065, w, 0.134, 0.092, DARK, "paint")
        dormer(
            m,
            x + pair_offset,
            eave - 0.028,
            2.34 if bay else 1.54,
            1.41 if bay else 1.265,
            1.155 if bay else 1.088,
            0.658,
        )
    if bay:
        bottom = start - 0.197
        head = start + step * 0.274
        cladding(m, x, bottom, 2.332, head - bottom, 1.139)
        cladding(m, x, head, 2.332, eave - head, 1.134)
        window(m, x, head + 0.027, 2.247, 1.217, 1.151, 3)
        for side in (-1, 1):
            m.box(
                x + side * 1.168,
                -0.888,
                head + 0.033,
                0.044,
                0.499,
                1.216,
                IVORY,
                "paint",
            )
            m.box(
                x + side * 1.191,
                -0.876,
                head + 0.106,
                0.02,
                0.351,
                1.076,
                PANE,
                "glass",
            )
    elif pair_offset:
        for center, span, lights in [
            (x + pair_offset, 1.235, 2),
            (x - pair_offset, 0.593, 1),
        ]:
            window(m, center, start + 0.679, span, 1.286, WALL, lights)
            lintel(m, center, start + 1.982, span + 0.12, WALL + 0.068, False)
            m.box(
                center, -0.688, start + 0.548, span + 0.14, 0.182, 0.124, DARK, "stone"
            )
    elif balcony:
        width = min(3.44, w - 0.52)
        window(m, x, start + 0.068, 1.827, 1.99, WALL)
        lintel(m, x, start + 2.075, 1.93, WALL + 0.075, False)
        deck(m, x, start + 0.057, width, 1.493)
    else:
        window(m, x, start + 0.628, 1.77, 1.377, WALL, 3)
        lintel(m, x, start + 2.017, 1.903, WALL + 0.068, False)
        m.box(x, -0.688, start + 0.495, 1.939, 0.182, 0.125, DARK, "stone")
    m.box(0.07, -0.628, start, 0.074, 0.086, eave - start, DARK, "paint")


def pacific(m, n, z, w, h):
    step = h / 3
    bays = 2 if n == 11 else 1
    for i in range(bays):
        width = w / bays
        x = (i + 0.5) * width
        ground(m, x, z, width, step, True, n == 1 or i == 1, converted=n == 1)
        buff = n == 11
        m.box(
            x,
            -WALL / 2,
            z + step + 0.009,
            width - 0.008,
            WALL,
            2 * step + 0.083,
            BUFF if buff else RED,
            "buff" if buff else "brick",
        )
        for level in [1, 2]:
            base = z + step * level + 0.72
            for j, span in enumerate([0.685, 1.495] if n == 1 else [1.447, 0.665]):
                u = x + (j - 0.5) * width * 0.423
                window(m, u, base, span, 1.209, WALL)
                if level == 1:
                    lintel(m, u, base + 1.225, span + 0.16, WALL + 0.07, True)
        m.box(x, -0.324, z + h - 0.081, width, 0.785, 0.208, IVORY, "paint")
        m.box(x, -0.72, z + h + 0.041, width, 0.104, 0.068, ZINC, "paint")
        m.box(
            x - width / 2 + 0.078,
            -0.623,
            z + step,
            0.064,
            0.09,
            2 * step,
            IVORY,
            "paint",
        )


def detail(scene, row):
    m = Geometry()
    no, street = row["address"].split(" ", 1)
    n = int(no)

    def panels(role):
        mesh = scene.geometry[role]
        a, b = row["faces"][role]
        return mesh.triangles[a:b:2, :, [0, 2, 1]] * [1, -1, 1]

    doors = [
        (a + b) / 2
        for a, b, c in panels("Glass")
        if abs(np.linalg.norm(b - a) - 0.63) < 0.002
    ]
    for a, b, c in panels("Masonry"):
        w = orient(m, a, b)
        h = c[2] - a[2]
        if w < 3.9 or h < 6:
            continue
        t = (b - a)[:2] / w
        normal = t[::-1] * [1, -1]
        if street == "Pacific Close" and n == 2:
            # Use the elevation opposite the door, identified by its v2
            # balcony. The west wall steps past the adjacent plot.
            if any(
                abs((p[:2] - a[:2]) @ normal - 0.955) < 0.002
                for p, _, _ in panels("Balustrades")
            ):
                deck(m, w / 2, a[2] + h / 3 + 0.145, 0.89 * w, 1.148, True)
                m.box(
                    w / 2,
                    -0.125,
                    a[2] + 2 * h / 3 - 0.036,
                    w - 0.014,
                    0.254,
                    h / 3 + 0.041,
                    BUFF,
                    "buff",
                )
                m.box(
                    w / 2,
                    -0.47,
                    a[2] + 2 * h / 3 - 0.242,
                    2.157,
                    0.692,
                    0.894,
                    IVORY,
                    "paint",
                )
                dormer(
                    m,
                    w / 2,
                    a[2] + 2 * h / 3 + 0.651,
                    2.133,
                    h / 3 - 0.623,
                    0.828,
                    0.34,
                )
        elif any(
            abs(d @ normal - 0.08) < 0.002 and 0 < d @ t < w
            for d in (p[:2] - a[:2] for p in doors)
        ):
            (atlantic if street == "Atlantic Close" else pacific)(m, n, a[2], w, h)
    m.angles = [0]
    return m


def build():
    for name, digest in [("model.glb", MODEL), ("report.json", REPORT)]:
        with (V2 / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Requires original v2 {name}")
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    rows = json.loads((V2 / "report.json").read_bytes())["buildings"]
    refs = json.loads(Path("studies/ocean-village/photo-homes.json").read_bytes())
    return {
        b["id"]: detail(scene, b)
        for b in rows
        if b["id"] in refs
        and b["address"].endswith(("Pacific Close", "Atlantic Close"))
    }
