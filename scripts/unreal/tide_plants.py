"""Procedural ornamental grass, perennial drift and evergreen shrub.

Local ENU metres with a 50 mm root allowance. All surfaces share the
two-sided leaves material, with one sRGB byte triplet per triangle.
"""

from math import cos, pi, sin, sqrt

import numpy as np

UP = np.array([0.0, 0.0, 1.0])
TURN = pi * (3 - sqrt(5))


def ray(a):
    return np.array([cos(a), sin(a), 0.0])


def unit(v):
    return v / np.linalg.norm(v)


class Plant:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.tris = []
        self.colours = []

    def faces(self, col, *tris):
        self.tris.extend(tris)
        self.colours.extend([col] * len(tris))

    def branch(self, a, b, radius, tint):
        # Four-sided tapered stem with facets in slightly different shades.
        axis = unit(b - a)
        u = unit(np.cross(axis, [1.0, 0.0, 0.0])) * radius
        v = np.cross(axis, u)
        for d, e in [(u, v), (v, -u), (-u, -v), (-v, u)]:
            p, q, s, t = a + d, a + e, b + 0.67 * d, b + 0.67 * e
            self.faces(tint * self.rng.uniform(0.87, 1.08), [p, q, s], [q, t, s])

    def leaf(self, a, angle, length, width, slope, col):
        # A broad leaf with two crease facets per side and a curled tip.
        f = unit(ray(angle) + slope * UP) * length
        side = ray(angle + pi / 2)
        normal = unit(np.cross(f, side))
        edge = width * 0.5 * unit(side + self.rng.uniform(-0.52, 0.52) * normal)
        mid = a + 0.54 * f
        tip = a + f - 0.15 * length * normal
        rim = mid + 0.12 * width * normal
        self.faces(col, [a, mid, rim + edge], [mid, tip, rim + edge])
        self.faces(col * 0.92, [a, rim - edge, mid], [mid, rim - edge, tip])

    def grass(self, origin, count, size, rich):
        # Long arching blades, newer growth upright, older leaves drooping.
        rng = self.rng
        phase = rng.uniform(0, 2 * pi)
        for i in range(count):
            age = sqrt((i + 0.5) / count)
            angle = phase + i * TURN + rng.uniform(-0.22, 0.22)
            d = ray(angle)
            side = ray(angle + pi / 2)
            base = origin + age * 0.064 * size * d
            arc = size * rng.uniform(0.82, 1.12)
            span = arc * (0.01 + 0.17 * age**1.65)
            height = arc * (0.55 - 0.16 * age)
            width = size * rng.uniform(0.004, 0.009)
            col = np.array([110, 137, 69] if rich else [137, 149, 78]) * rng.uniform(
                0.78, 1.15
            )
            if age > 0.76 and rng.random() < 0.34:
                col = np.array([169, 143, 90]) * rng.uniform(0.83, 1.12)
            prev = None
            twist = rng.uniform(-1.5, 1.5)
            for t in (0.0, 0.33, 0.66, 0.86, 1.0):
                p = (
                    base
                    + span * d * t**1.56
                    + UP * (height * t - 0.26 * age**2 * arc * t**3)
                )
                w = (
                    width
                    * (1 - 0.8 * t**2)
                    * (cos(twist * t) * side + sin(twist * t) * d)
                )
                if prev is not None:
                    a, b = prev
                    pigment = col * (0.48 + 0.56 * t)
                    if t == 1.0:
                        self.faces(pigment, [a, b, p])
                    else:
                        self.faces(pigment, [a, b, p - w], [b, p + w, p - w])
                prev = p - w, p + w

    def finish(self, width, height, limit):
        tri = np.array(self.tris)
        low, high = tri.min(axis=(0, 1)), tri.max(axis=(0, 1))
        tri[:, :, :2] *= (width * 0.5) / np.max(np.abs(tri[:, :, :2]), axis=(0, 1))
        tri[:, :, 2] = (tri[:, :, 2] - low[2]) * (
            (height + 0.05) / (high[2] - low[2])
        ) - 0.05
        tri = tri.astype("f")
        col = np.clip(np.rint(self.colours), 0, 255).astype("u1")
        area2 = np.linalg.norm(
            np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1
        )
        if len(tri) > limit or not np.isfinite(tri).all() or min(area2) < 1e-8:
            raise ValueError("Invalid plant geometry")
        return {"leaves": (tri, col)}


def tussock():
    m = Plant(1537)
    m.grass(-0.05 * UP, 138, 1.0, False)
    return m.finish(0.45, 0.48, 1000)


def border():
    m = Plant(7981)
    rng = m.rng
    for i in range(24):
        p = ray(i * TURN) * sqrt(i / 24) * 0.52 - 0.05 * UP
        if i % 5 == 2:
            m.grass(p, 32, rng.uniform(0.76, 1.1), True)
            continue
        # Outer rosettes have shorter, more horizontal blades.
        height = rng.uniform(0.32, 0.45) * (1 - 0.25 * i / 24)
        pigment = np.array(([97, 127, 75], [113, 137, 103], [89, 122, 56])[i % 3])
        for j in range(28):
            angle = j * TURN + i
            spread = 0.06 + 0.18 * (j / 28)
            tone = pigment * rng.uniform(0.73, 1.2)
            root = p + 0.035 * ray(angle)
            joint = (
                root + ray(angle) * spread * 0.54 + UP * height * (0.43 - 0.28 * j / 28)
            )
            v = ray(angle + pi / 2) * rng.uniform(0.027, 0.045)
            end = (
                root
                + ray(angle) * spread
                + UP * height * rng.uniform(0.87, 1.09) * (1 - 0.63 * j / 28)
            )
            m.faces(tone * 0.57, [root, joint, joint + v], [root, joint - v, joint])
            m.faces(tone, [joint, joint - v, end], [joint, end, joint + v])
        if i >= 17:
            continue
        top = p + UP * rng.uniform(0.59, 0.82) + ray(i) * rng.uniform(0.04, 0.17)
        m.branch(p, top, 0.004, np.array([101, 126, 61]))
        for j in range(6):
            m.leaf(
                p + (top - p) * (0.24 + 0.063 * j),
                i + j * TURN,
                0.104,
                0.045,
                0.4,
                pigment,
            )
        # Small lavender and lilac flower spikes, tapered towards the buds.
        bloom = np.array(([144, 124, 177], [109, 92, 145], [185, 175, 196])[i % 3])
        for j, t in enumerate(np.linspace(0.75, 1.0, 10)):
            pos = p + (top - p) * t
            radius = 0.023 - 0.011 * (t - 0.75) * 4
            for side in range(3):
                angle = i + j * TURN + side * 2 * pi / 3
                end = pos + radius * (ray(angle) + 0.53 * UP)
                w = 0.66 * radius * ray(angle + pi / 2)
                tint = bloom * rng.uniform(0.78, 1.19)
                m.faces(
                    tint,
                    [pos - 0.013 * UP, end + w, end - w],
                    [end - w, end + w, end + 0.013 * UP],
                )
    return m.finish(1.4, 0.76, 5000)


def shrub():
    m = Plant(3227)
    rng = m.rng
    bark = np.array([86.0, 72.0, 53.0])
    for i in range(6):
        angle = i * pi / 3
        base = ray(angle) * 0.033 - 0.05 * UP
        fork = ray(angle) * rng.uniform(0.16, 0.28) + UP * rng.uniform(0.29, 0.42)
        m.branch(base, fork, 0.032, bark)
        for j in range(8):
            # A round canopy with uneven shoot lengths and an open underside.
            a = angle + (j % 3 - 1) * 0.38 + rng.uniform(-0.12, 0.12)
            elevation = (j + 0.5) * pi / 16
            tip = ray(a) * (0.58 * cos(elevation)) + UP * (0.24 + 0.62 * sin(elevation))
            start = base + (fork - base) * (0.39 + 0.085 * j)
            m.branch(start, tip, 0.011, bark * 0.87)
            for k in range(3):
                shoot = a + (k - 1) * 0.67 + rng.uniform(-0.23, 0.23)
                rise = elevation + rng.uniform(-0.51, 0.37)
                end = tip + rng.uniform(0.17, 0.272) * (
                    cos(rise) * ray(shoot) + sin(rise) * UP
                )
                m.branch(tip, end, 0.004, np.array([101, 94, 51]))
                for n in range(12):
                    t = 0.08 + 0.08 * n
                    centre = tip + t * (end - tip)
                    age = 1 - t
                    pigment = np.array([72.0, 103.0, 48.0]) + t**3 * np.array(
                        [48.0, 37.0, 4.0]
                    )
                    exposure = (0.68 + 0.32 * max(0.0, centre[2])) * rng.uniform(
                        0.77, 1.21
                    )
                    m.leaf(
                        centre,
                        shoot + n * TURN,
                        0.117 - 0.036 * t,
                        0.064 - 0.019 * t,
                        rng.uniform(0.17, 1.26) - 0.62 * age,
                        pigment * exposure,
                    )
    return m.finish(1.55, 1.15, 9000)


def assets():
    return {"Tussock": tussock(), "Border": border(), "Shrub": shrub()}
