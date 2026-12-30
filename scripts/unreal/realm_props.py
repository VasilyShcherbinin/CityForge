"""Ocean Village waterfront fittings. ENU metres, +X front, contact at Z=0.

Original illustrative designs. The leaf and petal surfaces use two-sided shading.
Each role carries one sRGB byte triplet per triangle for the street exporter.
"""

from collections import defaultdict
from math import cos, pi, sin

import numpy as np

IRON = (39, 53, 59)
RIM = (61, 77, 81)
STEEL = (148, 157, 158)
GOLD = (192, 153, 78)
SHADE = (24, 29, 29)
UP = np.array([0.0, 0.0, 1.0])


def _normal(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


class _Model:
    def __init__(self):
        self.parts = defaultdict(list)

    def add(self, role, rgb, points):
        tris = np.reshape(points, (-1, 3, 3))
        self.parts[role].append((tris, np.broadcast_to(rgb, (len(tris), 3))))

    def finish(self):
        result = {}
        for role, chunks in self.parts.items():
            triangles, colours = zip(*chunks, strict=True)
            result[role] = (
                np.concatenate(triangles).astype("f"),
                np.clip(np.rint(np.concatenate(colours)), 0, 255).astype("uint8"),
            )
        return result

    def surface(self, role, rgb, rings):
        """Join sections ordered counterclockwise looking back along the sweep."""
        rings = np.asarray(rings)
        a, b = rings[:-1], rings[1:]
        c, d = np.roll(a, -1, axis=1), np.roll(b, -1, axis=1)
        self.add(role, rgb, np.stack([a, c, b, c, d, b], axis=2))
        for cap in [rings[0, ::-1], rings[-1]]:
            centre = np.broadcast_to(np.mean(cap, axis=0), cap.shape)
            self.add(
                role, rgb, np.stack([centre, cap, np.roll(cap, -1, axis=0)], axis=1)
            )

    def post(self, profile, rgb=IRON, x=0, y=0, n=24, role="metal"):
        """Turn a (height, radius) profile around the vertical axis."""
        angle = np.arange(n) * 2 * pi / n
        direction = np.column_stack([np.cos(angle), np.sin(angle), np.zeros(n)])
        self.surface(role, rgb, [[x, y, h] + r * direction for h, r in profile])

    def tube(self, path, radius, rgb=IRON, n=12, role="metal"):
        path = np.array(path)
        tangents = _normal(np.gradient(path, axis=0))
        axis = np.eye(3)[np.argmin(abs(tangents[0]))]
        angles = np.arange(n) * 2 * pi / n
        rings = []
        for centre, tangent in zip(path, tangents, strict=True):
            side = _normal(np.cross(tangent, axis))
            axis = np.cross(side, tangent)
            rings.append(
                centre
                + radius
                * (np.outer(np.cos(angles), axis) + np.outer(np.sin(angles), side))
            )
        self.surface(role, rgb, rings)

    def plank(self, centre, size, rgb, angle=0, role="wood"):
        """Chamfered rectangular section along Y, tipped around its long axis."""
        u, v, w = np.multiply(size, 0.5)
        bevel = min(0.005, u / 3, w / 3)
        x = np.array([cos(angle), 0, sin(angle)])
        z = np.array([-sin(angle), 0, cos(angle)])
        ring = np.array(
            [
                centre + a * x + b * z
                for a, b in [
                    (-u + bevel, w),
                    (u - bevel, w),
                    (u, w - bevel),
                    (u, -w + bevel),
                    (u - bevel, -w),
                    (-u + bevel, -w),
                    (-u, -w + bevel),
                    (-u, w - bevel),
                ]
            ]
        )
        self.surface(role, rgb, [ring - [0, v, 0], ring + [0, v, 0]])


def _bench():
    m = _Model()
    oak = np.array([159, 111, 70])
    # The seat rises gently to a rounded front edge. Recess the back supports.
    for i, tone in enumerate([0.85, 0.99, 0.92, 1.05, 0.94, 0.90, 1, 0.95]):
        x = -0.198 + 0.070 * i
        z = 0.424 + 0.036 * ((i - 2) / 5) ** 2
        m.plank([x, 0, z], [0.060, 1.85, 0.039], oak * tone, 0.025 * (i - 2))
        for y in [-0.715, 0.715]:
            m.post([(z + 0.018, 0.006), (z + 0.021, 0.006)], STEEL, x, y, 8)
    for i, tone in enumerate([0.87, 0.99, 0.95, 1.02, 0.91]):
        z = 0.528 + 0.078 * i
        m.plank([-0.209 - i * 0.020, 0, z], [0.039, 1.85, 0.067], oak * tone, 0.25)
    for y in [-0.715, 0.715]:
        for x in [-0.192, 0.22]:
            m.post([(0, 0.070), (0.017, 0.070), (0.023, 0.064)], RIM, x, y)
            m.tube([(x, y, 0.016), (x * 0.78, y, 0.39)], 0.034)
            for offset in [-0.052, 0.052]:
                m.post([(0.019, 0.009), (0.031, 0.009)], STEEL, x + offset, y, 6)
        m.tube(
            [
                (-0.317, y, 0.86),
                (-0.298, y, 0.782),
                (-0.224, y, 0.488),
                (-0.195, y, 0.40),
                (-0.153, y, 0.383),
                (0.035, y, 0.383),
                (0.20, y, 0.399),
                (0.306, y, 0.422),
            ],
            0.029,
        )
        m.tube(
            [
                (-0.257, y, 0.65),
                (0.14, y, 0.655),
                (0.184, y, 0.652),
                (0.217, y, 0.636),
                (0.239, y, 0.603),
                (0.243, y, 0.57),
                (0.243, y, 0.423),
            ],
            0.022,
        )
        m.plank([-0.008, y, 0.675], [0.388, 0.064, 0.031], oak * 0.9, role="wood")
    m.tube([(-0.15, -0.726, 0.344), (-0.15, 0.726, 0.344)], 0.024)
    return m.finish()


def _bollard():
    m = _Model()
    m.post(
        [
            (0, 0.09),
            (0.037, 0.09),
            (0.049, 0.082),
            (0.052, 0.077),
            (0.157, 0.075),
            (0.177, 0.068),
            (0.19, 0.057),
            (0.68, 0.052),
            (0.70, 0.061),
            (0.718, 0.063),
            (0.731, 0.052),
            (0.826, 0.052),
            (0.836, 0.067),
            (0.853, 0.068),
            (0.862, 0.060),
            (0.89, 0.062),
            (0.91, 0.056),
            (0.932, 0.042),
            (0.946, 0.022),
            (0.95, 0.007),
        ]
    )
    for z in [0.051, 0.709, 0.841]:
        r = 0.079 if z < 0.1 else 0.069 if z > 0.8 else 0.064
        m.post([(z, r), (z + 0.009, r)], GOLD)
    m.post([(0.746, 0.053), (0.815, 0.053)], (219, 217, 193), role="cast")
    return m.finish()


def _bin():
    m = _Model()
    m.post(
        [
            (0, 0.208),
            (0.03, 0.228),
            (0.065, 0.229),
            (0.078, 0.217),
            (0.655, 0.22),
            (0.68, 0.247),
            (0.71, 0.248),
            (0.72, 0.24),
        ],
        IRON,
        n=32,
    )
    # A recessed liner behind the four openings, under a rain hood.
    m.post([(0.716, 0.179), (0.889, 0.178)], (12, 16, 17), n=32, role="cast")
    m.post(
        [
            (0.869, 0.251),
            (0.882, 0.265),
            (0.898, 0.265),
            (0.912, 0.255),
            (0.946, 0.238),
            (0.975, 0.204),
            (1.006, 0.127),
            (1.02, 0.053),
        ],
        IRON,
        n=32,
    )
    for z, r in [(0.077, 0.225), (0.681, 0.249), (0.88, 0.266)]:
        m.post([(z, r), (z + 0.011, r)], GOLD, n=32)
    for i in range(4):
        a = (i + 0.5) * pi / 2
        m.post(
            [(0.703, 0.054), (0.889, 0.054)], IRON, 0.198 * cos(a), 0.198 * sin(a), 12
        )
    for a in np.arange(32) * pi / 16:
        m.post([(0.082, 0.009), (0.654, 0.009)], RIM, 0.216 * cos(a), 0.216 * sin(a), 8)
    return m.finish()


def _rack():
    m = _Model()
    # Bent stainless Sheffield stand with anchor shoes and reflector bands.
    curve = [(0, -0.390, 0.018), (0, -0.390, 0.66)]
    for sign in [-1, 1]:
        for a in np.linspace(-pi / 2, 0, 9) if sign < 0 else np.linspace(0, pi / 2, 9):
            curve.append((0, sign * 0.270 + 0.12 * sin(a), 0.684 + 0.12 * cos(a)))
        m.post([(0, 0.075), (0.017, 0.075), (0.022, 0.064)], STEEL, 0, sign * 0.390)
        m.post([(0.56, 0.027), (0.647, 0.027)], IRON, 0, sign * 0.390)
        for x in [-0.052, 0.052]:
            m.post([(0.02, 0.009), (0.03, 0.009)], RIM, x, sign * 0.390, 6)
    m.tube(curve + [(0, 0.390, 0.66), (0, 0.390, 0.018)], 0.025, STEEL, 16)
    return m.finish()


def _lamp():
    m = _Model()
    m.post(
        [
            (0, 0.155),
            (0.044, 0.155),
            (0.07, 0.126),
            (0.093, 0.109),
            (0.82, 0.098),
            (0.864, 0.082),
            (0.911, 0.057),
            (3.51, 0.042),
            (3.54, 0.061),
            (3.58, 0.062),
            (3.635, 0.127),
            (3.65, 0.158),
            (3.692, 0.158),
        ]
    )
    for z, r in [(0.089, 0.114), (0.815, 0.104), (3.55, 0.064), (3.668, 0.159)]:
        m.post([(z, r), (z + 0.013, r)], GOLD)
    m.post([(3.681, 0.116), (4.05, 0.179)], (218, 222, 215), n=32, role="cast")
    for i in range(6):
        angle = i * pi / 3
        m.tube(
            [
                (r * cos(angle), r * sin(angle), z)
                for r, z in [(0.139, 3.68), (0.208, 4.07)]
            ],
            0.012,
        )
    m.post(
        [
            (4.017, 0.215),
            (4.054, 0.22),
            (4.067, 0.289),
            (4.087, 0.30),
            (4.105, 0.283),
            (4.16, 0.146),
            (4.18, 0.049),
            (4.20, 0.035),
        ],
        IRON,
        n=32,
    )
    return m.finish()


def _plants(m):
    """Arrange three clumps of strappy leaves among trailing foliage and flowers."""
    rng = np.random.default_rng(110840)
    turn = pi * (3 - np.sqrt(5))
    # Curving blades with a sunlit tip and darker basal leaves.
    for x, y, h, tint in [
        (0.06, -0.484, 0.48, [126, 146, 80]),
        (-0.035, 0.011, 0.67, [89, 128, 74]),
        (-0.01, 0.463, 0.535, [139, 149, 85]),
    ]:
        for i in range(72):
            az = i * turn + rng.normal(0, 0.14)
            direction = np.array([cos(az), sin(az), 0])
            across = np.array([-sin(az), cos(az), 0])
            opening = (i + 0.5) / 72
            start = [x, y, 0.517] + 0.09 * opening * direction
            length = h * rng.uniform(0.77, 1.02)
            width = rng.uniform(0.012, 0.025)
            rgb = np.multiply(tint, rng.uniform(0.78, 1.14))
            left, right = start + width * across, start - width * across
            for t in [0.35, 0.72, 1]:
                centre = start + length * (t - 1.12 * t * t * opening) * UP
                centre += (0.285 * opening + 0.026) * (t**1.32) * direction
                side = width * (1 - 0.95 * t**3) * across
                m.add(
                    "leaves",
                    rgb * (0.59 + 0.40 * t),
                    [
                        [left, right, centre + side],
                        [centre + side, right, centre - side],
                    ],
                )
                left, right = centre + side, centre - side

    # Outward arching stems carry paired leaflets and small clusters of
    # magenta/cream flowers. Vary plant height and bloom by clump.
    for row in range(2):
        for col in range(8):
            centre = np.array([(-1 if row else 1) * 0.243, 0.173 * (col - 3.5), 0.517])
            centre[:2] += rng.uniform(-0.022, 0.022, 2)
            rgb = rng.choice(
                [[74, 117, 58], [111, 132, 67], [77, 121, 84], [134, 145, 97]]
            )
            petal = rng.choice(
                [[193, 71, 112], [213, 96, 99], [218, 214, 189], [147, 115, 171]]
            )
            for i in range(11):
                az = i * turn + rng.normal(0, 0.17)
                direction = np.array([cos(az), sin(az), 0])
                across = np.array([-sin(az), cos(az), 0])
                lift = rng.uniform(0.13, 0.286)
                bend = i / 11
                end = (
                    centre
                    + (0.044 + 0.162 * bend) * direction
                    + lift * (1 - 0.95 * bend) * UP
                )
                elbow = (centre + end) * 0.5 + 0.071 * bend * UP
                # Two adjoining stem ribbons support the leaf pairs.
                for base, top in [(centre, elbow), (elbow, end)]:
                    side = 0.003 * across
                    m.add(
                        "leaves",
                        rgb * 0.64,
                        [
                            [base - side, base + side, top + side],
                            [top + side, top - side, base - side],
                        ],
                    )
                for t in [0.32, 0.55, 0.75, 0.95]:
                    hub = (1 - t) * centre + t * end + 0.14 * bend * min(1 - t, t) * UP
                    for sign in [-1, 1]:
                        axis = 0.52 * direction + sign * across
                        rise = rng.uniform(-0.24, 0.66)
                        along = rng.uniform(0.048, 0.075) * (axis + rise * UP)
                        side = 0.021 * (direction - 0.52 * sign * across) + 0.006 * UP
                        tip = hub + along - 0.012 * UP
                        mid = hub + 0.47 * along
                        colour = rgb * (0.55 + 0.56 * t) * rng.uniform(0.88, 1.15)
                        m.add(
                            "leaves",
                            colour,
                            [
                                [hub, mid - side, mid + side],
                                [mid - side, tip, mid + side],
                            ],
                        )
                if i < 7 and rng.random() < 0.75:
                    centre_bloom = end + 0.006 * UP
                    for k in range(5):
                        theta = k * 2 * pi / 5
                        outward = np.array([cos(theta), sin(theta), 0])
                        side = 0.011 * np.array([-sin(theta), cos(theta), 0])
                        tip = centre_bloom + 0.029 * outward + 0.011 * UP
                        mid = centre_bloom + 0.018 * outward + 0.004 * UP
                        m.add(
                            "leaves",
                            petal * rng.uniform(0.86, 1.1),
                            [
                                [end, mid - side, mid + side],
                                [mid - side, tip, mid + side],
                            ],
                        )
                    m.add(
                        "leaves",
                        [234, 174, 65],
                        [
                            centre_bloom + [0.009, 0, 0],
                            centre_bloom + [-0.005, 0.008, 0],
                            centre_bloom + [-0.005, -0.008, 0],
                        ],
                    )


def _planter():
    m = _Model()
    # Fibre concrete coping and toe, timber battens on a recessed dark liner.
    m.plank([0, 0, 0.032], [0.704, 1.446, 0.064], SHADE, role="cast")
    m.plank([0, 0, 0.084], [0.794, 1.529, 0.045], (146, 141, 127), role="cast")
    m.plank([0, 0, 0.304], [0.735, 1.467, 0.406], (60, 52, 46), role="cast")
    m.plank([0, 0, 0.51], [0.747, 1.467, 0.023], (56, 41, 32), role="cast")
    rng = np.random.default_rng(442960)
    for sign in [-1, 1]:
        for i in range(18):
            oak = rng.uniform(0.78, 1.08) * np.array([139, 95, 60])
            m.plank(
                [sign * 0.382, 0.082 * (i - 8.5), 0.302], [0.031, 0.073, 0.394], oak
            )
        for i in range(9):
            oak = rng.uniform(0.81, 1.09) * np.array([139, 95, 60])
            m.plank([0.086 * (i - 4), sign * 0.751, 0.302], [0.078, 0.036, 0.394], oak)
        m.plank(
            [sign * 0.379, 0, 0.52], [0.062, 1.55, 0.052], (179, 175, 158), role="cast"
        )
        m.plank(
            [0, sign * 0.741, 0.52], [0.696, 0.068, 0.052], (172, 169, 154), role="cast"
        )
    _plants(m)
    return m.finish()


def assets():
    """Build deterministic, origin-centred furniture for repeated placement."""
    return {
        "Bench": _bench(),
        "Bollard": _bollard(),
        "Bin": _bin(),
        "Planter": _planter(),
        "Rack": _rack(),
        "QuayLamp": _lamp(),
    }
