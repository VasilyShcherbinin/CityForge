"""Deterministic illustrative street dressing. No survey claims for this layer."""

import random
from math import cos, sin, tau

import bpy
from materials import simple
from mathutils import Vector


class Batch:
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.v = []
        self.f = []
        self.colors = []

    def poly(self, points, faces, color):
        start = len(self.v)
        self.v.extend(points)
        self.f.extend(tuple(start + i for i in face) for face in faces)
        self.colors.extend([color] * len(faces))

    def box(self, x, y, z, w, d, h, color):
        self.poly(
            [
                (x + a * w / 2, y + b * d / 2, z + c * h)
                for c in (0, 1)
                for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ],
            [
                (3, 2, 1, 0),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
            ],
            color,
        )

    def pole(self, p, q, r, s, material, n=12):
        p, q = Vector(p), Vector(q)
        rot = (q - p).to_track_quat("Z", "Y")
        pts = [
            a + rot @ Vector((b * cos(tau * i / n), b * sin(tau * i / n), 0))
            for a, b in [(p, r), (q, s)]
            for i in range(n)
        ]
        self.poly(
            pts,
            [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
            + [tuple(reversed(range(n))), tuple(range(n, 2 * n))],
            material,
        )

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v, [], self.f)
        for mat in self.mats:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.colors)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def point(x, y, z, energy, radius=0.2):
    light = bpy.data.lights.new("Tungsten", "POINT")
    light.energy = energy
    light.color = (1, 0.49, 0.18)
    light.shadow_soft_size = radius
    ob = bpy.data.objects.new("Tungsten", light)
    bpy.context.collection.objects.link(ob)
    ob.location = (x, y, z)


def trees():
    rng = random.Random(183)
    woods = [
        simple("Bark", (0.067, 0.043, 0.028)),
        simple("Twig", (0.098, 0.067, 0.031)),
    ]
    greens = [
        (0.047, 0.083, 0.015),
        (0.083, 0.126, 0.023),
        (0.16, 0.197, 0.04),
        (0.21, 0.235, 0.048),
        (0.32, 0.26, 0.05),
    ]
    woods.extend(simple("Leaf", color, 0.61) for color in greens)
    b = Batch("Limes", woods)

    def branch(start, delta, radius, depth):
        end = start + delta
        b.pole(start, end, radius, radius * 0.59, 0 if depth > 2 else 1, 6)
        if not depth:
            for _ in range(19):
                off = Vector(
                    (rng.gauss(0, 0.14), rng.gauss(0, 0.13), rng.gauss(0, 0.12))
                )
                c = end + off
                a = rng.random() * tau
                size = rng.uniform(0.045, 0.098)
                u = Vector((cos(a), sin(a), rng.uniform(-1.5, 0.75))) * size
                v = Vector((-sin(a), cos(a), rng.uniform(-0.8, 0.8))) * (size * 0.54)
                # A midrib attaches each asymmetric leaf to the branch.
                b.poly(
                    [
                        end,
                        c - u - v * 0.042,
                        c - u + v * 0.042,
                        c - u * 0.58 + v * 0.79,
                        c - u * 0.11 + v,
                        c + u * 0.55 + v * 0.56,
                        c + u - Vector((0, 0, 0.014)),
                        c + u * 0.4 - v * 0.62,
                        c - v,
                        c - u * 0.55 - v * 0.83,
                        c + Vector((0, 0, 0.017)),
                    ],
                    [
                        (0, 1, 2),
                        (1, 2, 10),
                        *[(i, i + 1, 10) for i in range(2, 9)],
                        (9, 1, 10),
                    ],
                    rng.choice([2, 2, 3, 3, 4, 4, 5, 6]),
                )
            return
        for i in range(3):
            a = tau * (i + rng.random()) / 3
            d = (
                delta.normalized()
                + Vector((cos(a), sin(a), rng.uniform(-0.62, 0.75))) * 0.95
            )
            branch(
                end,
                d.normalized() * delta.length * rng.uniform(0.57, 0.82),
                radius * 0.56,
                depth - 1,
            )

    for x, y, s in [
        (-6, 4, 1.02),
        (22, 6, 0.87),
        (18, 19, 1.25),
        (10, 32, 1.13),
        (-5, -10, 1.06),
        (18, -9, 1.08),
    ]:
        b.pole((x, y, -0.2), (x + 0.08, y, 4.4 * s), 0.19 * s, 0.078 * s, 0)
        for j in range(7):
            a = j * 2.4
            branch(
                Vector((x + 0.06, y, (2.4 + j * 0.29) * s)),
                Vector((cos(a), sin(a), rng.uniform(0.61, 1.65))) * s * 1.63,
                0.082 * s,
                4,
            )
    b.finish()


def buildings(b, rng, night):
    for x, y, w, levels, base in [
        (-11, 16, 10, 3, 1),
        (-21, 18, 10, 4, 0),
        (28, 20, 12, 3, 1),
        (39, 22, 10, 2, 0),
        (23, 42, 11, 4, 0),
        (-1, 46, 20, 3, 1),
        (34, 42, 11, 4, 1),
        (15, 57, 13, 3, 1),
    ]:
        h = 4.1 + levels * 3.04
        b.box(x, y + 5, 0, w, 10, h, base)
        b.box(x, y + 5, h, w + 0.27, 10.4, 0.27, 2)
        b.box(x, y + 5, h + 0.26, w - 0.24, 9.7, 0.44, base)
        b.box(x - w * 0.37, y + 3, h, 1.65, 1.25, 1.78, 1)
        for t in (-0.36, 0.09, 0.49):
            b.pole(
                (x - w * 0.37 + t, y + 3, h + 1.76),
                (x - w * 0.37 + t, y + 3, h + 2.37),
                0.17,
                0.135,
                1,
            )
        for k in range(levels):
            z = 4.6 + k * 3.04
            b.box(x, y - 0.03, z - 0.45, w, 0.15, 0.09, 2)
            for j in range(int(w / 2)):
                u = x - w / 2 + 1 + j * 2
                b.box(u, y - 0.04, z, 1.28, 0.18, 2, 3)
                b.box(
                    u,
                    y - 0.145,
                    z + 0.11,
                    1.07,
                    0.04,
                    1.78,
                    5 if night and rng.random() < 0.34 else 4,
                )
                b.box(u, y - 0.2, z - 0.09, 1.43, 0.3, 0.12, 2)
                b.box(u, y - 0.2, z + 1.96, 1.43, 0.3, 0.17, 2)
                for v in [-0.56, 0, 0.56]:
                    b.box(u + v, y - 0.18, z + 0.05, 0.048, 0.045, 1.87, 2)
                for v in [0, 0.65, 1.45, 1.89]:
                    b.box(u, y - 0.18, z + v, 1.12, 0.045, 0.04, 2)
        b.box(x, y - 0.05, 0, w, 0.19, 3.92, 3)
        b.box(x, y - 0.18, 3.81, w, 0.43, 0.16, 2)
        for j in range(int(w / 1.5)):
            u = x - w / 2 + 0.84 + j * 1.5
            b.box(u, y - 0.18, 0.22, 1.33, 0.12, 2.74, 5 if night and j % 3 else 4)
            b.box(u, y - 0.29, 2.3, 1.4, 0.07, 0.13, 3)
            b.box(u, y - 0.29, 0.55, 1.4, 0.07, 0.56, 3)
            b.box(u, y - 0.29, 1.2, 0.09, 0.07, 1.89, 3)
            if j % 3:
                b.box(u, y - 0.3, 2.8, 1.49, 0.44, 0.14, 1 if base else 2)
                b.box(u, y - 0.51, 2.72, 1.49, 0.04, 0.18, 1 if base else 2)
            for k in range(3):
                b.box(
                    u - 0.5 + k * 0.37,
                    y - 0.28,
                    0.82,
                    0.31,
                    0.05,
                    0.3 + ((j + k) % 4) * 0.12,
                    0 if j % 2 else 1,
                )
        font = bpy.data.curves.new("Shopfront", "FONT")
        font.body = "B O O K S" if base else "C O F F E E"
        font.align_x = "CENTER"
        font.size = 0.5
        font.extrude = 0.01
        font.materials.append(b.mats[2])
        text = bpy.data.objects.new("Illustrative shop sign", font)
        bpy.context.collection.objects.link(text)
        text.rotation_euler[0] = tau / 4
        text.location = (x, y - 0.24, 3.2)
        for side in [-1, 1]:
            for j in range(5):
                for k in range(levels):
                    u = x + side * w / 2
                    b.box(u, y + 1 + j * 1.9, 4.4 + k * 3.04, 0.07, 1.21, 1.92, 4)
                    b.box(u, y + 1 + j * 1.9, 4.34 + k * 3.04, 0.3, 1.41, 0.12, 2)


def build(style):
    night = style == "rain"
    rng = random.Random(740)
    mats = [
        simple("Render", (0.36, 0.32, 0.25)),
        simple("Brick", (0.21, 0.073, 0.039)),
        simple("Sill", (0.49, 0.46, 0.38)),
        simple("Iron", (0.035, 0.044, 0.041), 0.38, 0.65),
        simple("Glass", (0.07, 0.115, 0.134), 0.18, 0.57),
        simple("Shop", (0.66, 0.34, 0.145), 0.24, 0, 0.16),
        simple(
            "Bulb",
            (1, 0.54, 0.22) if night else (0.15, 0.185, 0.19),
            0.21,
            0.0 if night else 0.48,
            7 if night else 0,
        ),
        simple("Bands", (0.43, 0.32, 0.135), 0.31, 0.71),
    ]
    b = Batch("High Street", mats)
    buildings(b, rng, night)
    for x, y in [(-1.6, -3.4), (18.6, -1.8), (13, 22), (2.4, 22)]:

        def segment(z, h, r, s, m, x=x, y=y):
            b.pole((x, y, z), (x, y, z + h), r, s, m, 8)

        for spec in [
            (-0.04, 0.25, 0.20, 0.19, 3),
            (0.21, 0.77, 0.155, 0.115, 3),
            (0.98, 0.18, 0.145, 0.1, 3),
            (1.16, 3.3, 0.083, 0.053, 3),
            (4.44, 0.16, 0.09, 0.12, 3),
            (4.6, 0.09, 0.13, 0.24, 3),
            (4.69, 0.54, 0.205, 0.295, 6),
            (5.23, 0.06, 0.34, 0.34, 3),
            (5.29, 0.18, 0.34, 0.084, 3),
            (5.47, 0.15, 0.054, 0.024, 3),
        ]:
            segment(*spec)
        for a in range(4):
            t = tau * a / 4 + 0.37
            b.pole(
                (x + 0.213 * cos(t), y + 0.213 * sin(t), 4.64),
                (x + 0.313 * cos(t), y + 0.313 * sin(t), 5.28),
                0.021,
                0.019,
                3,
                6,
            )
        if night:
            point(x, y, 4.6, 370, 0.31)
    for x in [-0.4, 1.9, 4.3, 12.1, 14.5, 16.8]:
        y = -3.8

        def post(z, h, r, s, m=3, x=x, y=y):
            b.pole((x, y, z), (x, y, z + h), r, s, m)

        post(-0.05, 0.15, 0.118, 0.104)
        post(0.1, 0.59, 0.09, 0.076)
        post(0.69, 0.04, 0.082, 0.082, 7)
        post(0.73, 0.08, 0.09, 0.08)
        post(0.81, 0.055, 0.079, 0.044)
    if night:
        for x in [1.2, 5.86, 10.55, 15.1]:
            point(x, -0.74, 1.1, 38, 0.53)
        point(8.17, 3.3, 3.75, 170)
        point(6, -4.3, 8, 205, 3)
        for x in [4.13, 12.22]:
            point(x, 0.55, 2.1, 28)
    b.finish()
    trees()
    plaza(night)
    carving()


def plaza(wet):
    from materials import project, scanned

    kerb = scanned("Granite banding", "sandstone_cracks", wet, stain=False)
    b = Batch("Paving borders", [kerb])
    for j in range(-16, 38):
        b.box(j * 0.82, -4.24, -0.10, 0.812, 0.245, 0.086, 0)
    for x in (5.1, 11.24):
        for j in range(23):
            b.box(x, -4.82 - j * 0.9, -0.10, 0.19, 0.891, 0.091, 0)
    o = b.finish()
    project(o, 2)
    bevel = o.modifiers.new("Rounded edges", "BEVEL")
    bevel.width = 0.005
    bevel.segments = 2
    b = Batch(
        "Fallen leaves",
        [
            simple("Autumn", c, 0.4 if wet else 0.7)
            for c in [
                (0.31, 0.136, 0.024),
                (0.14, 0.058, 0.013),
                (0.38, 0.26, 0.07),
                (0.19, 0.18, 0.045),
            ]
        ],
    )
    rng = random.Random(365)
    for _ in range(510):
        x = rng.uniform(-4, 20)
        y = rng.uniform(-19, 0) if rng.random() < 0.48 else rng.gauss(-3.9, 0.85)
        a = rng.uniform(0, tau)
        size = rng.uniform(0.025, 0.084)
        u = Vector((cos(a), sin(a), 0)) * size
        v = Vector((-sin(a), cos(a), 0)) * size * 0.54
        p = Vector((x, y, -0.021))
        b.poly(
            [p - u, p + v, p + u, p - v, p + Vector((0, 0, 0.009))],
            [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
            rng.randrange(4),
        )
    b.finish()


def carving():
    # Carved folds, sleeves, hair and base on the simplified central niche figure.
    from materials import project, scanned

    m = scanned("Carved folds", "sandstone_cracks", stain=False)
    b = Batch("Carved drapery", [m])
    center = 8.171
    z = 5.12
    for sign in (-1, 1):
        for i in range(6):
            b.pole(
                (center + sign * (0.03 + i * 0.047), -0.43, z + 0.64 + i * 0.017),
                (center + sign * (0.015 + i * 0.025), -0.44, z + 1.31),
                0.045,
                0.028,
                0,
                9,
            )
        b.pole(
            (center + sign * 0.215, -0.34, z + 1.48),
            (center + sign * 0.314, -0.45, z + 1.14),
            0.107,
            0.085,
            0,
        )
        b.pole(
            (center + sign * 0.314, -0.45, z + 1.14),
            (center + sign * 0.123, -0.521, z + 1.04),
            0.085,
            0.062,
            0,
        )
        b.pole(
            (center + sign * 0.124, -0.31, z + 1.79),
            (center + sign * 0.143, -0.35, z + 1.53),
            0.079,
            0.067,
            0,
        )
        b.box(center + sign * 0.13, -0.33, z + 0.075, 0.158, 0.33, 0.11, 0)
    b.pole((center, -0.29, z + 1.81), (center, -0.29, z + 1.909), 0.168, 0.094, 0, 12)
    b.pole((center, -0.29, z + 1.57), (center, -0.29, z + 1.43), 0.16, 0.25, 0, 12)
    b.box(center, -0.28, z + 0.035, 0.74, 0.61, 0.082, 0)
    obj = b.finish()
    project(obj, 1.4)
