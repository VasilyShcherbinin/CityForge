"""Local Z-up architectural details assembled into named GLB meshes."""

import math
import random
from collections import defaultdict

import numpy as np
import trimesh
from shapely import Polygon

from cityforge import geometry as kernel
from cityforge.contracts.base import AXIS
from cityforge.contracts.inputs import Polygon as Profile

stone = (177, 166, 148)
ashlar = (214, 201, 175)
shadow = (126, 115, 100)
lead = (75, 83, 89)
slate = (78, 85, 90)
ridge = (135, 133, 123)
glass = (35, 52, 60)
dark = (30, 32, 31)
oak = (80, 50, 35)
brass = (186, 143, 68)
unit = trimesh.creation.box()


def ring(x, y, r, z, n=8, phase=math.pi / 8):
    return [
        (
            x + r * math.cos(phase + i * math.tau / n),
            y + r * math.sin(phase + i * math.tau / n),
            z,
        )
        for i in range(n)
    ]


def pointed(w, h, steps=12):
    # Two circular arcs meet at a pointed crown.
    spring = h - w * 0.8660254
    half = [
        (
            w * (0.5 - math.cos(i * math.pi / (steps * 3))),
            spring + w * math.sin(i * math.pi / (steps * 3)),
        )
        for i in range(steps + 1)
    ]
    return [(-w / 2, 0), *half, *[(-x, y) for x, y in half[-2::-1]], (w / 2, 0)]


class Face:
    """Outward-looking architectural drawing plane, positive depth projects out."""

    def __init__(self, assembly, x, y, angle):
        self.assembly = assembly
        a = math.radians(angle)
        self.origin = np.array([x, y, 0.0])
        self.axes = np.round(
            [[math.cos(a), math.sin(a), 0], [math.sin(a), -math.cos(a), 0], [0, 0, 1]],
            12,
        )

    def pos(self, u, z, d=0):
        return self.origin + np.asarray([u, d, z]) @ self.axes

    def rect(self, u, z, w, h, d, t, c):
        v = unit.vertices * [w, t, h]
        self.assembly.put(
            v @ self.axes + self.pos(u, z + h / 2, d + t / 2), unit.faces[:, ::-1], c
        )

    def line(self, p, q, d, w, c):
        self.assembly.beam(self.pos(*p, d), self.pos(*q, d), w, c)

    def shape(self, points, d, t, c, holes=()):
        poly = Polygon(points, holes)
        if not poly.is_valid:
            raise ValueError(poly)
        from shapely import orient_polygons

        poly = orient_polygons(poly)
        prof = Profile(
            exterior=tuple(poly.exterior.coords[:-1]),
            holes=tuple(tuple(r.coords[:-1]) for r in poly.interiors),
        )
        mesh = kernel.to_mesh(kernel.extrude(prof, t))
        v = mesh.vertices[:, [0, 2, 1]]
        v[:, 1] += d
        self.assembly.put(v @ self.axes + self.origin, mesh.faces, c)

    def blocks(self, length, z, top, u=0):
        # Thin coursed stone facing with staggered joints and varied block lengths.
        while top - z > 0.04:
            h = min(self.assembly.rng.uniform(0.15, 0.29), top - z)
            x = u - length / 2
            while x < u + length / 2 - 0.035:
                w = min(self.assembly.rng.uniform(0.29, 0.84), u + length / 2 - x)
                delta = self.assembly.rng.randint(-17, 16)
                color = tuple(v + delta for v in stone)
                p = self.pos(x + 0.008, z + 0.008, 0.009)
                a = self.axes[0] * (w - 0.016)
                b = np.array([0, 0, h - 0.016])
                self.assembly.put(
                    [p, p + a, p + a + b, p + b], [[0, 1, 2], [0, 2, 3]], color
                )
                x += w
            z += h

    def arch(self, u, z, w, h, trim=0.14, d=0.025, fill=glass):
        def outline(t):
            return [(u + x, z + y) for x, y in pointed(w + 2 * t, h + 1.22 * t)]

        self.shape(outline(0), d, 0.035, fill)
        # Open mouldings share a sill line, with stepped reveals.
        for a, b, depth, c in [(0, 0.42, 0.145, shadow), (0.42, 1, 0.24, ashlar)]:
            self.shape(
                outline(trim * b) + outline(trim * a)[::-1], d, depth * min(1, w), c
            )
        self.rect(u, z - 0.12, w + 2 * trim + 0.12, 0.13, d, 0.28, ashlar)

    def circle(self, u, z, r, d, edge=0.09):
        def loop(rad):
            return [
                (
                    u + rad * math.cos(i * math.tau / 36),
                    z + rad * math.sin(i * math.tau / 36),
                )
                for i in range(36)
            ]

        self.shape(loop(r), d, 0.04, glass)
        self.shape(loop(r + edge), d, 0.16, ashlar, [loop(r)])

    def lancet(self, u, z, w, h):
        self.arch(u, z, w, h, 0.12)
        for level in np.arange(0.64, h - w * 0.82, 0.65):
            self.rect(u, z + level, w, 0.025, 0.068, 0.018, lead)
        for dx in [-0.23, 0, 0.23]:
            self.rect(u + dx * w, z, 0.022, h - 0.46 * w, 0.069, 0.021, lead)

    def tracery(self, u, z, w, h):
        self.arch(u, z, w, h, 0.2)
        for sign in [-1, 1]:
            self.arch(
                u + sign * w * 0.235, z + 0.03, w * 0.408, h - w * 0.63, 0.063, 0.077
            )
        self.circle(u, z + h - 0.48 * w, w * 0.158, 0.09, 0.06)

    def portal(self, u, z, w, h):
        self.arch(u, z, w, h, 0.42, 0.04, dark)
        self.arch(u, z, w - 0.38, h - 0.4, 0.12, 0.13, oak)
        self.rect(u, z, 0.12, h - 0.7, 0.23, 0.09, ashlar)
        for sign in (-1, 1):
            for ht in (0.7, 1.8):
                self.rect(
                    u + sign * w * 0.23, z + ht, w * 0.31, 0.048, 0.21, 0.035, dark
                )
            self.circle(u + sign * w * 0.17, z + h - 1.25, 0.18, 0.23, 0.046)
        self.rect(u, z - 0.08, w + 1.1, 0.15, 0, 0.8, shadow)

    def pier(self, u, h, w=0.68, depth=0.7):
        self.rect(u, 0, w + 0.18, 0.65, -0.02, depth + 0.17, shadow)
        self.rect(u, 0.65, w, h * 0.53, -0.02, depth, stone)
        self.rect(
            u, 0.65 + h * 0.53, w * 0.84, h * 0.47 - 0.65, -0.02, depth * 0.69, ashlar
        )
        self.rect(u, 0.62 + h * 0.53, w + 0.08, 0.14, 0, depth + 0.06, ashlar)
        self.shape(
            [(u - w * 0.48, h), (u, h + 0.84 * w), (u + w * 0.48, h)],
            0,
            depth * 0.76,
            ashlar,
        )


class Assembly:
    def __init__(self, seed=0):
        self.group = "details"
        self.parts = defaultdict(list)
        self.rng = random.Random(seed)

    def put(self, v, f, color):
        self.parts[self.group].append((np.array(v), np.asarray(f), color))

    def box(self, center, size, color=stone):
        self.put(unit.vertices * size + center, unit.faces, color)

    def block(self, x0, x1, y0, y1, z0, z1, color=stone):
        self.box(
            ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
            (x1 - x0, y1 - y0, z1 - z0),
            color,
        )

    def beam(self, p, q, width, color, depth=None):
        p, q = np.array(p), np.array(q)
        diff = q - p
        matrix = trimesh.geometry.align_vectors([0, 0, 1], diff / np.linalg.norm(diff))
        self.put(
            (unit.vertices * [width, depth or width, np.linalg.norm(diff)])
            @ matrix[:3, :3].T
            + (p + q) / 2,
            unit.faces,
            color,
        )

    def loft(self, a, b, color):
        # Convex hull of two rings gives planar broaches between square and octagon.
        shape = trimesh.convex.convex_hull(np.array([*a, *b]))
        self.put(shape.vertices, shape.faces, color)

    def drum(self, x, y, r, z, r2, top, color, n=8):
        self.loft(ring(x, y, r, z, n), ring(x, y, r2, top, n), color)

    def bell_tower(self, x, y, *, scale=1.0, prefix=""):
        """Place a square Gothic tower with stair and spire, centred on (x,y)."""
        if not (math.isfinite(scale) and scale > 0):
            raise ValueError("invalid scale")
        tower = Assembly()
        tower.rng = self.rng
        tower._prototype()
        for group, items in tower.parts.items():
            for vertices, faces, colour in items:
                v = vertices * scale + [x - 5.25 * scale, y + 10.4 * scale, 0]
                self.parts[prefix + group].append((v, faces, colour))

    def tower_portal(self, face):
        face.portal(0, 0.12, 3.26, 4.75)

    def _prototype(self):
        self.group = "Tower"
        x, y = 5.25, -10.4
        self.block(0.9, 9.6, -14.8, -6, 0, 34, shadow)
        for side, f in enumerate(
            [
                Face(self, x, -14.8, 0),
                Face(self, 9.6, y, 90),
                Face(self, x, -6, 180),
                Face(self, 0.9, y, -90),
            ]
        ):
            f.blocks(8.7, 0.1, 33.92)
            for z, t in [
                (0, 0.65),
                (1, 0.14),
                (12, 0.24),
                (14.5, 0.15),
                (21, 0.21),
                (33.6, 0.22),
                (34, 0.25),
            ]:
                f.rect(0, z, 8.88, t, 0, 0.23, ashlar)
            for sign in (-1, 1):
                u = 3.89 * sign
                for bottom, top, w, deep in [
                    (0, 1.3, 1.22, 1.18),
                    (1.3, 12, 1.06, 1.0),
                    (12, 21, 0.94, 0.85),
                    (21, 32.6, 0.64, 0.42),
                ]:
                    f.rect(u, bottom, w, top - bottom, 0, deep, stone)
                    f.rect(u, top - 0.15, w + 0.12, 0.15, 0, deep + 0.09, ashlar)
                    f.rect(u, bottom, 0.26, top - bottom, deep, 0.036, ashlar)
                    if top >= 12:
                        f.line((u, top), (u, top + 0.76), deep * 0.66, 0.22, ashlar)
                f.shape([(u - 0.4, 32.6), (u, 33.5), (u + 0.4, 32.6)], 0, 0.45, ashlar)
                # Paired belfry arches, deep inner order, individual sloping louvers.
                v = sign * 1.68
                f.arch(v, 21.65, 2.75, 11.06, 0.23, 0.055, shadow)
                f.arch(v, 21.97, 2.19, 10.34, 0.14, 0.16, dark)
                for j in range(11):
                    level = 22.18 + j * 0.801
                    f.rect(v, level, 2.08 if j < 10 else 1.88, 0.37, 0.24, 0.19, lead)
                    f.rect(
                        v,
                        level + 0.34,
                        2.12 if j < 10 else 1.91,
                        0.06,
                        0.26,
                        0.24,
                        ridge,
                    )
                for du in (-1.22, 1.22):
                    f.rect(v + du, 21.4, 0.15, 8.95, 0.24, 0.18, ashlar)
                    f.rect(v + du, 30.25, 0.28, 0.21, 0.22, 0.27, ashlar)
                if side != 1 or sign == 1:
                    f.lancet(sign * 1.18, 15.65, 0.55, 3.36)
            f.rect(0, 21.1, 0.32, 12.61, 0.15, 0.47, ashlar)
            for j in range(21):
                f.rect((j - 10) * 0.416, 33.36, 0.205, 0.23, 0.02, 0.205, ashlar)
            for u in (-3.89, 3.89):
                for z, depth in [(12, 0.98), (21, 0.83)]:
                    for k in (-0.4, 0.4):
                        f.line(
                            (u + k, z), (u + k, z + 0.95), depth - 0.18, 0.12, ashlar
                        )
                    cut = [
                        f.pos(u + i, z, j)
                        for i in [-0.49, 0.49]
                        for j in [0, depth + 0.18]
                    ]
                    self.loft(
                        cut,
                        [
                            f.pos(u + i, z + 1.04, j)
                            for i in [-0.39, 0.39]
                            for j in [0, depth - 0.31]
                        ],
                        stone,
                    )
            if side == 0:
                self.tower_portal(f)
                f.tracery(0, 5.24, 4.02, 6.32)
            if side == 3:
                f.tracery(0, 5.24, 4.22, 6.32)
        self.group = "Stair"
        self.drum(9.52, -12.56, 1.31, 0, 1.31, 18.94, stone)
        for z in [1.2, 5.8, 10.4, 15, 18.82]:
            self.drum(9.52, -12.56, 1.4, z, 1.4, z + 0.16, ashlar)
        self.drum(9.52, -12.56, 1.48, 19, 0.055, 21.15, ashlar)
        for i in range(6):
            Face(self, 10.735, -12.55, 90).rect(
                0, 1.75 + i * 3, 0.14, 0.98, 0.01, 0.042, dark
            )
        self.group = "Spire"

        # Broach hips at the four corners. Each lucarne projects from a cardinal face.
        def radius(z):
            return 4.85 * (60 - z) / 25.8

        base = ring(x, y, 4.51 * math.sqrt(2), 34.2, 4, math.pi / 4)
        self.loft(base, ring(x, y, radius(40), 40), stone)
        self.drum(x, y, radius(40), 40, 0.085, 60, stone)
        for a, b in zip(ring(x, y, radius(40), 40), ring(x, y, 0.085, 60)):
            self.beam(a, b, 0.071, ashlar)
        for z in np.arange(40.45, 59.5, 0.55):
            self.drum(
                x,
                y,
                radius(z) + 0.029,
                z,
                radius(z + 0.032) + 0.025,
                z + 0.032,
                (155, 145, 129),
            )
        for j in range(4):
            theta = j * math.pi / 2
            f = Face(
                self, x + 3.95 * math.sin(theta), y - 3.95 * math.cos(theta), j * 90
            )
            f.rect(0, 36.9, 1.56, 4.58, -1.11, 1.15, stone)
            f.shape([(-0.86, 41.4), (0, 43.17), (0.86, 41.4)], -1.5, 1.64, ashlar)
            for sign in (-1, 1):
                f.arch(0.32 * sign, 37.65, 0.4, 3.6, 0.068, 0.08, dark)
                f.line((0, 43.15), (sign * 0.89, 41.4), 0.17, 0.13, shadow)
                f.rect(0.71 * sign, 36.96, 0.16, 4.48, 0.035, 0.14, ashlar)
            f.circle(0, 41.68, 0.15, 0.15, 0.06)
            a = theta + math.pi / 4
            tx, ty = x + math.cos(a) * 3.9, y + math.sin(a) * 3.9
            self.drum(tx, ty, 0.47, 37.6, 0.47, 40.4, ashlar)
            self.drum(tx, ty, 0.53, 40.4, 0.024, 41.9, stone)
        self.drum(x, y, 0.18, 59.85, 0.14, 60.18, brass)
        self.box((x, y, 60.48), (0.078, 0.078, 1.04), brass)
        self.box((x, y, 60.69), (0.72, 0.065, 0.074), brass)

    def scene(self):
        scene = trimesh.Scene()
        for name, items in self.parts.items():
            offsets = np.cumsum([0] + [len(v) for v, _, _ in items])
            vertices = np.vstack([v for v, _, _ in items])
            faces = np.vstack([f + offset for offset, (_, f, _) in zip(offsets, items)])
            colors = (
                None
                if items[0][2] is None
                else np.vstack(
                    [
                        np.tile(
                            np.rint(255 * (np.asarray(c) / 255) ** 2.2), (len(v), 1)
                        )
                        for v, _, c in items
                    ]
                ).astype(np.uint8)
            )
            mesh = trimesh.Trimesh(
                vertices @ np.array(AXIS)[:3, :3].T
                if colors is None
                else vertices[:, [0, 2, 1]] * [1, 1, -1],
                faces,
                vertex_colors=colors,
                process=False,
            )
            scene.add_geometry(mesh, node_name=name, geom_name=name)

        return scene
