"""The public approach in Peter Facey's March 2011 views. Local metres."""

import math

import numpy as np
import shapely as sh
from precinct_walk import paving
from shapely.affinity import rotate, translate

ORIGIN = (-1821.76, 1212.91)
ANGLE = -32.68
TREES = [(43, -3.8), (42.2, 4.42), (39, 10.4)]
LAMP = (46, 2.87)
POSTS = [
    (41.45, -7.15),
    (40.7, -4.86),
    (40.22, -2.66),
    (39.86, -0.46),
    (39.54, 1.74),
    (39.26, 3.94),
    (38.79, 6.14),
    (38.18, 8.34),
]
STEEL = (155, 163, 159)
PALE = (201, 197, 185)
RED = (164, 78, 45)
BLUE = (58, 84, 96)


def placed(g):
    return translate(rotate(g, ANGLE, origin=(0, 0)), *ORIGIN)


def obstacles():
    # Leave the carriageway and the pavement between posts open.
    for shape in [
        sh.box(30.77, 1.8, 34.55, 17.23),
        sh.box(33.6, 3.64, 38.53, 8.1),
        sh.box(30.6, -12.35, 39.94, -10.71),
        sh.box(39.02, -12.42, 40.23, -6.84),
    ]:
        yield placed(shape)
    for pt in [*TREES, LAMP, *POSTS]:
        yield placed(sh.Point(pt).buffer(0.48))


def foot(x, y):
    return paving(*placed(sh.Point(x, y)).coords[0])


def return_walk(m):
    from precinct_north import panel, rod

    # Taper into the rising paving. A low pale stringer follows the
    # sloping front while the higher brick parapet is on the far edge.
    def wedge(x0, x1, y0, y1, h0, h1, thickness, c, role):
        top = [(x0, y0, h0), (x1, y0, h0), (x1, y1, h1), (x0, y1, h1)]
        bottom = [(x, y, z - thickness if thickness else 3.31) for x, y, z in top]
        m.poly(top, c, role)
        for i in range(4):
            m.poly([bottom[i - 1], bottom[i], top[i], top[i - 1]], c, role)

    start, end = 3.29, 16.79
    a, b = 7.05, 4.96
    wedge(31.12, 34.12, start, end, a, b, 0, PALE, "stone")
    wedge(31.05, 31.5, start, end, a + 1.09, b + 2.14, 0, RED, "brick")
    wedge(31, 31.55, start, end, a + 1.15, b + 2.2, 0.068, STEEL, "paint")
    wedge(33.84, 34.16, start, end, a + 0.13, b + 0.12, 0.30, PALE, "plain")
    # A small top landing meets the asymmetric flight.
    m.box(32.63, 2.72, 3.33, 2.99, 1.16, 3.72, PALE, "stone")
    for x in (31.66, 33.95):
        for t in np.linspace(0, 1, 12):
            y, z = start + (end - start) * t, a + (b - a) * t
            rod(m, (x, y, z - 0.075), (x, y, z + 0.96), 0.028, STEEL)
        for dz, r in [(0.96, 0.04), (0.69, 0.022)]:
            rod(m, (x, start, a + dz), (x, end, b + dz), r, STEEL)
    # Sign wall returns into the wing. Dark inset bays below the brick lintel.
    m.box(35.23, -11.65, 3.31, 8.64, 1.05, 6.14, RED, "brick")
    m.box(35.23, -11.65, 9.45, 8.73, 1.13, 0.066, STEEL, "paint")
    m.angles.append((math.pi / 2, 31.05, -12.4))
    for j in range(4):
        u = -2.33 - j * 4.95
        panel(m, u, 0.56, 3.24, 4.41, 2.47, (50, 52, 52))
        for k in range(12):
            m.box(
                u - 2.04 + 0.37 * k,
                -0.59,
                3.24,
                0.042,
                0.08,
                2.49,
                (90, 89, 87),
                "paint",
            )
        m.box(u, -0.62, 5.71, 4.49, 0.18, 0.087, STEEL, "paint")
    m.angles.pop()
    # Recess on the sign-wall return, with its own short reveal.
    m.angles.append((math.pi, 35.4, -11.125))
    m.box(0, -0.084, 5.92, 1.36, 0.20, 2.81, (77, 55, 42), "paint")
    panel(m, 0, 0.20, 5.98, 1.15, 2.62, (57, 46, 39))
    m.angles.pop()


def sapling(m, x, y, seed):
    from precinct_north import rod

    # Tapered leaders and short alternating twig sprays in winter silhouette.
    rng = np.random.default_rng(seed)
    z = foot(x, y)
    bark = (83, 66, 49)
    m.box(x, y, z - 0.042, 1.01, 1.01, 0.069, (87, 72, 55), "plain")
    for s in [-1, 1]:
        m.box(x + s * 0.49, y, z + 0.026, 0.039, 1, 0.024, BLUE, "paint")
        m.box(x, y + s * 0.49, z + 0.026, 0.96, 0.039, 0.024, BLUE, "paint")
    p = np.array([x, y, z - 0.1])
    angle = rng.uniform(0, math.tau)
    for j in range(12):
        q = p + [rng.uniform(-0.035, 0.035), rng.uniform(-0.033, 0.033), 0.478]
        rod(m, p, q, 0.071 - 0.0049 * j, bark, 7)
        if j >= 4:
            for i in range(3):
                angle += 2.4
                run = rng.uniform(0.34, 0.63) * (1 - 0.08 * (j - 4))
                vec = np.array([math.cos(angle), math.sin(angle), 0]) * run
                mid = p + vec * 0.69 + [0, 0, rng.uniform(0.35, 0.69)]
                tip = mid + vec * 0.43 + [0, 0, rng.uniform(0.32, 0.72)]
                rod(m, p, mid, 0.021, bark, 4)
                rod(m, mid, tip, 0.011, bark, 4)
                for s in (-1, 1):
                    side = np.array([-vec[1], vec[0], 0]) * 0.39 * s
                    rod(m, mid, mid + side + vec * 0.28 + [0, 0, 0.34], 0.007, bark, 3)
        p = q
    for u in (-0.2, 0.2):
        rod(m, (x + u, y, z), (x + u, y, z + 1.22), 0.033, (117, 93, 66))
    rod(m, (x - 0.21, y, z + 1.14), (x + 0.21, y, z + 1.14), 0.026, BLUE)


def build(m):
    from precinct_north import rod

    return_walk(m)
    for i, (x, y) in enumerate(TREES):
        sapling(m, x, y, 1911 + i)
    for x, y in POSTS:
        z = foot(x, y)
        rod(m, (x, y, z - 0.14), (x, y, z + 0.95), 0.061, STEEL, 10)
        rod(m, (x, y, z + 0.79), (x, y, z + 0.85), 0.064, BLUE, 10)
    x, y = LAMP
    z = foot(x, y)
    rod(m, (x, y, z - 0.16), (x, y, z + 2.31), 0.096, (44, 101, 123), 10)
    rod(m, (x, y, z + 2.31), (x, y, z + 10.31), 0.066, BLUE, 10)
    rod(m, (x, y, z + 10.29), (x + 1.05, y - 0.12, z + 10.57), 0.045, BLUE)
    m.box(x + 1.21, y - 0.12, z + 10.51, 0.88, 0.306, 0.142, BLUE, "paint")
    m.box(x + 1.21, y - 0.12, z + 10.46, 0.71, 0.259, 0.052, PALE, "plain")
