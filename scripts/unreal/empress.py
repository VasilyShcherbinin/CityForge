"""Empress Heights, way/31119372. ENU metres relative to the Southampton origin."""

import itertools
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from union_castle import Geometry

OUT = Path("unreal/CityForge/Saved/Empress")
BASE = 3.39
A, B, C, D, E = np.array(
    [
        [-514.22, 459.21],
        [-475.46, 448.13],
        [-456.15, 485.16],
        [-494.46, 497.03],
        [-509.65, 498.06],
    ]
)
WALL = (212, 211, 203)
BRICK = (86, 81, 81)
SOFFIT = (186, 185, 175)
FRAME = (49, 55, 60)
SLATE = (61, 65, 72)
TIMBER = (131, 74, 53)
ZINC = (96, 100, 104)
GLAZE = (67, 92, 108)
ROOF = (91, 92, 91)


class Block(Geometry):
    def poly(self, points, color, role="plain"):
        super().poly(points, color, role)

    def mass(self, coords, z, top, shade=BRICK, material="brick", roof=ROOF):
        poly = sh.orient_polygons(sh.Polygon(coords))
        if not poly.is_valid:
            raise ValueError(coords)
        ring = list(poly.exterior.coords)
        for a, b in itertools.pairwise(ring):
            self.poly([(*a, z), (*b, z), (*b, top), (*a, top)], shade, material)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            points = list(sh.orient_polygons(tri).exterior.coords)[:-1]
            self.poly([(*p, top) for p in points], roof, "plain")
            self.poly([(*p, z) for p in reversed(points)], SOFFIT, "plain")

    def lid(self, points, z, overhang):
        poly = sh.Polygon(points).buffer(overhang, join_style="mitre")
        self.mass(list(poly.exterior.coords)[:-1], z - 0.18, z, SLATE, "paint")
        self.mass(
            list(poly.buffer(-0.04, join_style="mitre").exterior.coords)[:-1],
            z,
            z + 0.055,
            ZINC,
            "paint",
            ROOF,
        )

    def side(self, a, b):
        v = b - a
        self.angles = [0, (math.atan2(v[1], v[0]), *a)]
        return np.linalg.norm(v)

    def panel(self, x, z, w, h, d, face, color, role="plain"):
        # The front surface is face metres outside the surveyed wall.
        self.box(x, d / 2 - face, z, w, d, h, color, role)

    def window(
        self, x, z, w, h, face=0, panes=2, transom=False, glass=None, trim=FRAME
    ):
        b = self.panel
        shade = self.rng.choice([0.62, 0.73, 0.87, 1.04, 1.23])
        tint = np.array(GLAZE) * shade if glass is None else glass
        b(x, z, w, h, 0.075, face + 0.074, trim, "paint")
        b(x, z + 0.064, w - 0.115, h - 0.128, 0.033, face + 0.085, tint, "glass")
        if glass is None and self.rng.random() < 0.47:
            drop = self.rng.uniform(0.12, 0.73)
            b(
                x,
                z + h * (1 - drop),
                w - 0.11,
                h * drop - 0.05,
                0.012,
                face + 0.097,
                self.rng.choice([(120, 128, 131), (105, 112, 117), (80, 88, 97)]),
                "glass",
            )
            b(
                x,
                z + h * (1 - drop),
                w - 0.11,
                0.035,
                0.014,
                face + 0.101,
                (65, 68, 72),
                "paint",
            )
        for dx in np.linspace(-w / 2 + 0.033, w / 2 - 0.033, panes + 1):
            b(x + dx, z, 0.059, h, 0.093, face + 0.13, trim, "paint")
        for dy in [0, h - 0.06] + ([h * 0.68] if transom else []):
            b(x, z + dy, w, 0.06, 0.093, face + 0.13, trim, "paint")
        b(x, z - 0.05, w + 0.12, 0.06, 0.19, face + 0.185, ZINC, "paint")

    def retail(self, start, end, n, door=False):
        step = (end - start) / n
        for i in range(n):
            x = start + (i + 0.5) * step
            w = step - 0.84
            self.panel(x, 0.1, w, 6.67, 0.11, 0.075, (89, 94, 99), "paint")
            self.window(
                x,
                0.16 if door and not i else 0.41,
                w - 0.04,
                2.92 if door and not i else 2.67,
                0.08,
                max(2, round(w / 1.1)),
                True,
                self.rng.choice([(47, 67, 85), (62, 84, 96), (56, 78, 112)]),
            )
            self.window(x, 4.13, w - 0.04, 2.49, 0.08, max(2, round(w / 1.13)), True)
            if door and not i:
                self.panel(x, 0.03, 1.45, 3.23, 0.17, 0.27, SLATE, "paint")
                self.window(x, 0.085, 1.23, 3.09, 0.27, 1, True, (103, 125, 117))
                self.panel(x + 0.47, 0.88, 0.045, 0.55, 0.12, 0.51, SOFFIT, "paint")
                self.panel(x - 0.31, 1.99, 0.35, 0.22, 0.02, 0.365, WALL)
                self.panel(x + 0.95, 1.3, 0.17, 0.33, 0.14, 0.22, FRAME, "paint")
            for dx in np.linspace(
                -w / 2 + 0.03, w / 2 - 0.03, max(2, round(w / 1.13)) + 1
            ):
                self.panel(x + dx, 3.07, 0.05, 1.06, 0.042, 0.115, FRAME, "paint")

    def stair(self, x, width, top):
        self.panel(x, 0.13, width, top - 0.13, 0.22, 0.2, FRAME, "paint")
        for i, z in enumerate(np.arange(0.2, top - 1, 3.04)):
            self.window(
                x,
                z,
                width - 0.19,
                min(top - z - 0.08, 3.0),
                0.2,
                2,
                True,
                (53, 83, 90) if i else (45, 61, 69),
            )
        for side in [-1, 1]:
            self.panel(
                x + side * width / 2, -0.05, 0.13, top, 0.34, 0.3, SLATE, "paint"
            )

    def balcony(self, x, z, w, face):
        self.panel(x, z - 0.18, w, 0.22, 1.47, face + 1.25, SOFFIT)
        self.panel(x, z + 0.08, w, 1, 0.035, face + 1.206, (98, 125, 133), "glass")
        self.panel(x, z + 1.08, w + 0.04, 0.052, 0.063, face + 1.23, FRAME, "paint")
        for dx in [-w / 2 + 0.04, w / 2 - 0.04]:
            self.panel(
                x + dx, z + 0.08, 0.03, 1, 1.21, face + 1.19, (93, 113, 125), "glass"
            )
            self.panel(
                x + dx, z + 1.08, 0.058, 0.052, 1.21, face + 1.19, FRAME, "paint"
            )
        for dx in np.linspace(-w / 2 + 0.03, w / 2 - 0.03, 4):
            self.panel(
                x + dx, z + 0.04, 0.038, 1.04, 0.07, face + 1.235, FRAME, "paint"
            )

    def ribbon(self, start, end, bays, n=3, base=6.85, step=3.03):
        # The white storey edges wrap around inset doors and glazed terraces.
        unit = (end - start) / len(bays)
        for i, kind in enumerate(bays):
            x = start + (i + 0.5) * unit
            if kind != "b":
                self.panel(x, base, unit, n * step, 0.61, 0.58, WALL)
            for j in range(n):
                z = base + step * j
                if kind == "b":
                    self.window(x, z + 0.24, unit - 0.34, 2.45, 0.0, 3)
                    self.balcony(x, z + 0.23, unit, 0.01)
                    self.panel(x, z - 0.16, unit, 0.42, 0.88, 1.295, WALL)
                else:
                    self.window(
                        x,
                        z + 0.7,
                        1.13 if kind == "s" else min(1.78, unit * 0.65),
                        1.71,
                        0.58,
                        1 if kind == "s" else 2,
                    )
        self.panel((start + end) / 2, base - 0.25, end - start, 0.39, 1.33, 1.31, WALL)
        self.panel(
            (start + end) / 2,
            base + n * step - 0.53,
            end - start,
            0.75,
            1.33,
            1.31,
            WALL,
        )
        for k in range(1, len(bays)):
            self.panel(start + k * unit, base - 0.23, 0.015, 0.31, 0.02, 1.315, SOFFIT)

    def top_floor(self, start, end, n, z=16.21):
        unit = (end - start) / n
        for j in range(n):
            x = start + (j + 0.5) * unit
            self.window(x, z, unit * 0.61, 2.28, 0.0, 2, True)
            if j % 2 == 0:
                self.panel(
                    x + unit * 0.4, z, unit * 0.17, 2.27, 0.08, 0.065, TIMBER, "paint"
                )
                for k in range(1, 13):
                    self.panel(
                        x + unit * 0.4,
                        z + k * 0.175,
                        unit * 0.17,
                        0.012,
                        0.024,
                        0.08,
                        SLATE,
                        "paint",
                    )

    def corner(self, reverse=False):
        # A five-storey reddish screen inside a deep graphite frame at the junction.
        end = 1 if not reverse else -1
        start = 39.12 if reverse else 0

        def p(u):
            return start + u * end

        self.panel(p(2.42), 6.57, 4.86, 14.95, 0.63, 0.585, TIMBER, "paint")
        for j in range(87):
            self.panel(
                p(2.42),
                6.66 + j * 0.17,
                4.83,
                0.014,
                0.016,
                0.596,
                (77, 51, 44),
                "paint",
            )
        self.panel(p(2.42), 6.42, 4.89, 0.47, 1.17, 1.14, SLATE, "brick")
        self.panel(p(2.42), 6.28, 4.89, 0.15, 1.18, 1.15, WALL)
        for j in range(5):
            z = 7.04 + j * 2.94
            self.window(p(1.37), z, 1.56, 2.4, 0.6, 2, True)
            self.window(p(3.65), z, 0.79, 2.4, 0.6, 1, True)
        self.panel(p(2.43), 21.57, 4.84, 2.84, 0.25, 0.22, FRAME, "paint")
        self.window(p(2.44), 21.61, 4.3, 2.37, 0.23, 4)
        self.balcony(p(2.42), 21.57, 4.74, 0.02)
        for x in [0.21, 4.61]:
            self.panel(p(x), 6.58, 0.48, 18.01, 1.2, 1.18, SLATE, "brick")
        self.panel(p(2.4), 24.13, 4.92, 0.51, 1.26, 1.24, SLATE, "brick")
        if reverse:
            self.panel(p(0), 6.44, 2.32, 15.26, 1.16, 1.14, SLATE, "brick")


def frontage(m):
    # Interpolate the 8 m terrain along the outside edge. Flag surfaces sit
    # just above the existing apron and descend toward the east service gate.
    length = m.side(A, B)
    heights = [0.29, 0.20, 0.14, 0.08, -0.01, -0.13, -0.19, -0.25, -0.32, -0.38, -0.4]

    def ground(x):
        return np.interp(x, np.linspace(0, length, len(heights)), heights) + 0.125

    rng = np.random.default_rng(31119372)
    for i in range(55):
        l, r = length * i / 55, length * (i + 1) / 55
        for j in range(4):
            y = -0.61 * j
            color = np.array([164, 159, 150]) * rng.uniform(0.91, 1.05)

            def slab(a, b, d, e, color, z=0):
                m.poly(
                    [
                        (a, d, ground(a) + z),
                        (a, e, ground(a) + z),
                        (b, e, ground(b) + z),
                        (b, d, ground(b) + z),
                    ],
                    color,
                )

            slab(l, r - 0.009, y, y - 0.602, color)
            slab(l, r, y, y - 0.61, (85, 83, 81), -0.013)
        m.poly(
            [
                (l, -2.44, ground(l)),
                (l, -2.44, ground(l) - 0.23),
                (r, -2.44, ground(r) - 0.23),
                (r, -2.44, ground(r)),
            ],
            SOFFIT,
        )
    for x in [0, length]:
        z = ground(x)
        m.poly(
            [(x, 0, z), (x, -2.44, z), (x, -2.44, z - 0.25), (x, 0, z - 0.25)], SOFFIT
        )
    m.panel(16.75, -0.05, 1.68, 0.14, 1.1, 1.1, SOFFIT)
    # Leaves in clipped planting beds picked out in the commercial letting photographs.
    for lo, hi in [
        (1.1, 3.85),
        (5.26, 7.45),
        (18.5, 21.28),
        (23.23, 25.44),
        (27.75, 31.15),
    ]:
        x = (lo + hi) * 0.5
        m.panel(x, ground(x) - 0.1, hi - lo, 0.23, 0.69, 1.06, FRAME)
        for tx in np.arange(lo + 0.12, hi, 0.24):
            h = ground(tx) + rng.uniform(0.41, 0.65)
            for ty in [-0.6, -0.85]:
                for k in range(33):
                    theta = k * 2.4
                    u, v = math.cos(theta), math.sin(theta)
                    center = np.array([tx, ty, h - 0.24])
                    tip = center + np.array(
                        [0.24 * u, 0.24 * v, rng.uniform(-0.08, 0.39)]
                    )
                    side = np.array([v, -u, 0.37]) * 0.096
                    tint = np.array([72, 93, 38]) * rng.uniform(0.53, 1.34)
                    m.poly(
                        [
                            center,
                            (tip + center) * 0.5 + side,
                            tip,
                            (tip + center) * 0.5 - side,
                        ],
                        tint,
                    )
    # Flush shadow gap at the timber corner and a pale cap over the upper terrace.
    m.panel(2.38, 24.02, 4.89, 0.11, 1.2, 1.22, SOFFIT)
    m.panel(2.43, 24.13, 4.85, 0.47, 0.12, 1.28, SLATE, "brick")
    m.side(E, A)
    m.panel(36.71, 24.02, 4.89, 0.11, 1.2, 1.22, SOFFIT)
    m.panel(36.71, 24.13, 4.85, 0.47, 0.12, 1.28, SLATE, "brick")


def build():
    m = Block()
    # EA roof breaks in the 1 m grid, with the original boundary kept at street level.
    south = A + (B - A) * 0.335
    west = A + (E - A) * 0.327
    elbow = np.array([-499.9, 467.9])
    nw = np.array([-497.4, 497.23])
    inside = np.array([-501.4, 482.35])
    east = B + (C - B) * 0.557
    rear = np.array([-464.1, 471.85])
    tower = [A, south, elbow, west]
    college = [south, B, [-470.55, 457.54], [-498.7, 462.95], elbow]
    threefield = [west, elbow, [-503.35, 470.9], [-502.1, 482.35], inside, nw, E]
    richmond = [nw, inside, rear, east, C, D]
    m.mass([A, B, C, D, E], -0.48, 9.92, roof=(146, 143, 131))
    for ring, z, overhang in [
        (tower, 24.62, 1.0),
        (college, 19.18, 0.74),
        (threefield, 18.88, 0.69),
        (richmond, 25.05, 0.66),
    ]:
        m.mass(ring, 9.92, z - 0.16)
        m.lid(ring, z, overhang)
    m.mass(
        [[-500, 484], [-496, 483], [-495, 490], [-499, 491]], 25.1, 26.05, ZINC, "paint"
    )
    m.mass(
        [[-478, 480], [-475, 479], [-473, 485], [-476, 486]], 25.1, 25.72, ZINC, "paint"
    )
    L = m.side(A, B)
    m.retail(0.18, 11.7, 5)
    m.stair(13.28, 2.83, 19.22)
    m.retail(15, L - 4.23, 6, True)
    for dx in [14.25, 16.9]:
        m.panel(dx, 0, 0.17, 1.24, 0.34, 0.32, (142, 31, 28), "paint")
    for j in range(3):
        m.panel(
            13.28, 0.04 + j * 0.12, 2.68, 0.13, 1.32 - j * 0.31, 1.32 - j * 0.31, ZINC
        )
    m.panel(L - 2.16, -0.18, 3.65, 6.75, 0.08, 0.06, (29, 32, 31))
    for k in range(24):
        m.panel(
            L - 2.16, 0.14 + k * 0.209, 3.21, 0.092, 0.08, 0.116, (56, 60, 60), "paint"
        )
    m.corner()
    m.ribbon(4.94, 11.92, "wb", 4, 6.76, 2.94)
    m.top_floor(4.93, 11.76, 2, 18.83)
    m.top_floor(5, 12, 2, 21.7)
    m.window(16.06, 3.98, 0.91, 2.23)
    m.ribbon(17.19, 35.64, "bwsbwsb", 3)
    m.top_floor(15.4, 39.74, 8)
    for j in range(3):
        for x in [16.05, 36.56, 39.0]:
            m.window(x, 7.42 + j * 3.01, 0.91, 1.91, 0, 1)
    m.side(E, A)
    m.retail(1, 25.4, 8)
    m.retail(25.55, 38.96, 5)
    m.ribbon(3.9, 25.67, "wbwwbsw", 3)
    m.top_floor(0.4, 25.55, 8)
    m.ribbon(25.82, 34.21, "wsw", 5, 6.8, 2.93)
    m.top_floor(26.2, 34.22, 2, 21.67)
    m.corner(True)
    for i in range(3):
        m.window(1.93, 7.52 + 3.02 * i, 1.58, 1.84)
    m.side(D, E)
    m.stair(4.68, 2.29, 18.79)
    m.ribbon(5.94, 11.7, "wb")
    for x, w in [(1.6, 1.18), (6.7, 1.05), (9.92, 1.88), (12.31, 0.89), (14.14, 1.07)]:
        m.panel(x, 0.45, w, 6.15, 0.064, 0.06, ZINC, "paint")
        m.window(x, 0.48, w, 2.98, 0.07, 1 if w < 1.25 else 2, True, (61, 78, 83), WALL)
        m.window(x, 4.07, w, 2.46, 0.07, 1 if w < 1.25 else 2, True)
    m.window(2.73, 0.05, 1.1, 3.38, 0.05, 1, True)
    for j in range(3):
        for x in [2.17, 12.28, 14.27]:
            m.window(x, 7.43 + 2.96 * j, 0.9, 1.82, 0, 1)
    m.top_floor(5.79, 14.86, 4, 16.05)
    for x in [13.45, 14.47]:
        m.panel(x, 6.65, 0.17, 9.55, 0.21, 0.22, SLATE, "paint")
    m.panel(13.96, 6.59, 1.17, 0.23, 0.23, 0.23, SLATE, "paint")
    m.side(C, D)
    m.retail(0.35, 39.62, 12)
    m.ribbon(2.69, 37.51, "wbwwbswbwsbw", 5)
    m.top_floor(0.32, 39.51, 12, 22.46)
    for i in range(5):
        for x in [1.4, 38.84]:
            m.window(x, 7.5 + 2.98 * i, 1.22, 1.8)
    m.side(B, C)
    m.stair(4.1, 2.43, 18.74)
    for i in range(5):
        m.window(1.63, 4.31 + 3.01 * i, 1.4, 1.77)
        m.window(7.44, 4.31 + 3.01 * i, 1.65, 1.77)
    for x in np.arange(11, 23, 2.6):
        for j in range(3):
            m.window(x, 0.85 + j * 3.05, 1.43, 1.51)
    m.ribbon(24.1, 40.35, "bwwbw", 5)
    m.top_floor(24.4, 40.16, 5, 22.43)
    m.retail(24.14, 40.28, 5)
    # The inner elevations are inferred from the height breaks and visible wings.
    for a, b, n, z in [
        (rear, inside, 10, 25),
        (np.array([-502.1, 482.35]), [-503.35, 470.9], 4, 18.7),
        (elbow, [-498.7, 462.95], 2, 24),
        (np.array([-498.7, 462.95]), [-470.55, 457.54], 10, 19.16),
    ]:
        length = m.side(a, np.asarray(b))
        for x in np.linspace(1.4, length - 1.4, n):
            for floor in np.arange(10.52, z - 1.65, 3.03):
                m.window(x, floor, 1.51, 1.71)
    frontage(m)
    return m


def export_block(m, out=OUT, prefix="Empress", base=BASE):
    import bpy
    from export import export_piece

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    out.mkdir(exist_ok=True, parents=True)
    items = []
    model = []
    for role, parts in m.parts.items():
        xyz, rgb = map(np.array, zip(*parts))
        xyz[:, :, 2] += base
        xyz = xyz.astype("f")
        model.append(xyz)
        srgb = rgb.astype("f") / 255
        rgba = np.ones((len(xyz), 3, 4), dtype="f")
        rgba[:, :, :3] = np.where(
            srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4
        )[:, None, :]
        items.append(export_piece(out / f"SM_CF_{prefix}_{role}.fbx", xyz, rgba, role))
    np.savez_compressed(out / "geometry.npz", triangles=np.concatenate(model))
    (out / "manifest.json").write_text(json.dumps({"files": items}, indent=2))
    print("Exported", sum(x["triangles"] for x in items), "triangles")


if __name__ == "__main__":
    export_block(build())
