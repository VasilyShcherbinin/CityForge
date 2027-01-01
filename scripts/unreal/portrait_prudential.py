"""Terracotta relief for 97-101 Above Bar Street, fitted to Centre C176.

See studies/city-centre/portrait-prudential.md for the four reference views.
Local x points north along the frontage. Depth is positive towards the road.
All work is above the original street line. No windows or walls are cut.
"""

import itertools
import json
import math
from pathlib import Path

import numpy as np
from benchmark_props import tube, turn
from centre_parade import Wall

KEY = "way/251422067"
TILE = (151, 73, 52)
RUSSET = (136, 62, 43)
EDGE = (177, 95, 69)
SLIP = (109, 54, 39)
SHADE = (74, 39, 32)
SEAL = (49, 41, 38)
SASH = (200, 198, 186)
LEAD = (83, 79, 73)


def band(w, a, b, width, depth, front, colour):
    """Solid moulding across a horizontal, vertical or raking section."""
    a, b = np.array(a), np.array(b)
    v = (b - a)[::-1] * [1, -1] * width / (2 * np.linalg.norm(b - a))
    outline = [a + v, b + v, b - v, a - v]
    w.panel(outline, front, colour)
    for p, q in itertools.pairwise(outline + [outline[0]]):
        w.m.poly(
            [
                (x, -d, w.z + z)
                for (x, z), d in (
                    (p, front),
                    (p, front - depth),
                    (q, front - depth),
                    (q, front),
                )
            ],
            colour,
            "paint",
        )


def shaft(w, x, y, z, height, radius, colour):
    tube(w.m, (x, -y, w.z + z), (x, -y, w.z + z + height), radius, colour, 12)


def bead(w, x, z, d, r, colour, n=10):
    w.panel(
        [
            (x + r * math.cos(t), z + r * math.sin(t))
            for t in np.arange(n) * math.tau / n
        ],
        d,
        colour,
    )


def quatrefoil(w, x, z, d, r):
    # Cross-shaped glazed shadows beneath the raised central stud.
    bead(w, x, z, d, r, EDGE, 12)
    bead(w, x, z, d + 0.009, r * 0.81, SLIP, 12)
    for side in (-1, 1):
        for dx, dz in [(side * 0.49, 0), (0, side * 0.49)]:
            bead(w, x + dx * r, z + dz * r, d + 0.018, r * 0.286, SHADE, 7)
    bead(w, x, z, d + 0.024, r * 0.29, TILE, 8)


def sash(w, x, y, z, width, height, count, bar, pairs=False):
    """Fine pale sash linings inside the retained red mullions and transoms."""
    b = w.box
    pitch = width / count
    for j in range(count):
        left = x - width / 2 + j * pitch + bar / 2
        right = left + pitch - bar
        if pairs:
            if j == 1:
                right -= 0.098
            if j == 2:
                left += 0.098
        for bottom, top in (
            (z + bar / 2, z + height * 0.74 - bar / 2),
            (z + height * 0.74 + bar / 2, z + height - bar / 2),
        ):
            cx = (left + right) * 0.5
            for u in (left + 0.016, right - 0.016):
                b(u, y + 0.026, bottom, 0.042, 0.043, top - bottom, SASH)
            for level in (bottom, top - 0.036):
                b(cx, y + 0.032, level, right - left - 0.039, 0.043, 0.036, SASH)
            b(cx, y + 0.028, bottom + 0.037, right - left - 0.073, 0.018, 0.018, SEAL)
        if j:
            pos = left - bar / 2 - (0.098 if pairs and j == 2 else 0)
            size = 0.317 if pairs and j == 2 else bar + 0.012
            b(pos, y + 0.086, z - 0.027, size, 0.051, height + 0.047, RUSSET)
            for sign in (-1, 1):
                b(
                    pos + sign * (size / 2 - 0.024),
                    y + 0.117,
                    z - 0.011,
                    0.027,
                    0.027,
                    height + 0.012,
                    EDGE,
                )
    for dx in (-1, 1):
        edge = x + dx * (width / 2 + 0.063)
        b(edge, y + 0.064, z - 0.086, 0.098, 0.11, height + 0.166, TILE)
    b(x, y + 0.086, z - 0.102, width + 0.263, 0.177, 0.046, LEAD)
    b(x, y + 0.076, z + height + 0.009, width + 0.244, 0.135, 0.083, RUSSET)
    b(x, y + 0.125, z + height + 0.088, width + 0.31, 0.155, 0.043, LEAD)


def gable(w, x):
    """Two banks of cusped terracotta tracery below each raking coping."""
    b = w.box
    # Smooth backing just in front of the small square stock corbels.
    w.panel([(x - 2.065, 11.91), (x + 2.065, 11.91), (x, 16.56)], 0.346, TILE)
    for side in (-1, 1):
        for off, rise, front, width, col in [
            (2.035, 16.52, 0.481, 0.135, EDGE),
            (1.926, 16.29, 0.464, 0.054, SLIP),
            (1.796, 16.04, 0.479, 0.059, EDGE),
            (1.442, 15.27, 0.441, 0.083, EDGE),
        ]:
            # The sill of each gable sits around the retained attic opening.
            # Terminate inner mouldings at the side and head of that frame.
            if off < 1.84:
                t = 1 - 0.977 / off
                band(
                    w,
                    (x + side * off, 11.92),
                    (x + side * 0.977, 11.92 + t * (rise - 11.92)),
                    width,
                    0.196,
                    front,
                    col,
                )
                band(
                    w,
                    (x + side * off * (rise - 14.196) / (rise - 11.92), 14.196),
                    (x, rise),
                    width,
                    0.196,
                    front,
                    col,
                )
            else:
                band(w, (x + side * off, 11.92), (x, rise), width, 0.196, front, col)
        # Raked chain of sunk decorative roundels.
        for j in range(8):
            dx = 1.535 - j * 0.17
            level = 12.13 + j * 0.384
            if j == 4:
                quatrefoil(w, x + side * 1.052, 13.581, 0.442, 0.094)
            elif j != 5:
                quatrefoil(w, x + side * dx, level, 0.445, 0.135)
        # Blind lancets flank the top light.
        edge = x + side * 1.139
        shape = [
            (edge - 0.155, 11.94),
            (edge + 0.155, 11.94),
            (edge + 0.155, 12.28),
            (edge + 0.089, 12.448),
            (edge, 12.529),
            (edge - 0.089, 12.448),
            (edge - 0.155, 12.28),
        ]
        w.panel(shape, 0.371, SLIP)
        for a, c in itertools.pairwise(shape):
            band(w, a, c, 0.053, 0.084, 0.427, EDGE)
        # Slim polygonal piers continue past the second floor to the parapet.
        u = x + side * 1.91
        shaft(w, u, 0.267, 4.77, 10.931, 0.149, TILE)
        for z, r, h in (
            (4.86, 0.208, 0.12),
            (5.035, 0.175, 0.12),
            (11.588, 0.224, 0.118),
            (11.754, 0.237, 0.15),
            (12.023, 0.181, 0.094),
            (13.604, 0.204, 0.1),
            (15.46, 0.203, 0.145),
        ):
            shaft(w, u, 0.267, z, h, r, EDGE)
    # Three narrow attic windows and their pointed hoods.
    sash(w, x, 0.398, 12.13, 1.74, 1.96, 3, 0.117)
    for k in (-1, 0, 1):
        u = x + k * 0.526
        z = 14.218
        peak = 14.983 if k == 0 else 14.603
        w.panel([(u - 0.196, z), (u + 0.196, z), (u, peak)], 0.42, SLIP)
        for side in (-1, 1):
            band(w, (u + side * 0.196, z), (u, peak), 0.057, 0.128, 0.481, EDGE)
    quatrefoil(w, x, 15.364, 0.416, 0.172)
    b(x, 0.387, 11.867, 4.289, 0.293, 0.074, EDGE)
    b(x, 0.411, 11.936, 4.32, 0.339, 0.046, SLIP)
    for u in np.linspace(-1.686, 1.686, 15):
        b(x + u, 0.345, 11.472, 0.14, 0.224, 0.221, TILE)
        b(x + u, 0.387, 11.532, 0.152, 0.186, 0.057, EDGE)
    for side in (-1, 1):
        for j in range(3):
            quatrefoil(w, x + side * (1.212 + j * 0.219), 15.348, 0.294, 0.101)
    b(x, 0.189, 15.849, 4.08, 0.352, 0.127, EDGE)
    b(x, 0.197, 15.965, 4.14, 0.394, 0.046, LEAD)


def oriel(w, x, northern):
    b = w.box
    sash(w, x, 0.18, 8.76, 2.31, 2.44, 3, 0.145)
    corners = [(-1.44, 0.154), (-0.56, 0.91), (0.56, 0.91), (1.44, 0.154)]
    for (a, d), (u, v) in itertools.pairwise(corners):
        width = math.hypot(u - a, v - d)
        w.m.angles.append((math.atan2(d - v, u - a), x + (a + u) / 2, -(d + v) / 2))
        sash(w, 0, 0.185, 5.19, width - 0.169, 2.71, 1, 0.117)
        # A projecting pierced parapet. Recesses mask the original solid coping.
        b(0, 0.363, 8.088, width + 0.041, 0.053, 0.346, SHADE)
        b(0, 0.392, 8.021, width + 0.151, 0.159, 0.088, SLIP)
        b(0, 0.431, 8.382, width + 0.167, 0.222, 0.116, EDGE)
        b(0, 0.451, 8.481, width + 0.186, 0.24, 0.048, LEAD)
        for pos in np.linspace(-width * 0.47, width * 0.47, 6):
            b(pos, 0.411, 8.095, 0.075, 0.104, 0.301, TILE)
            for z in (8.098, 8.325):
                b(pos, 0.423, z, 0.11, 0.114, 0.067, EDGE)
        for pos in np.linspace(-width * 0.42, width * 0.42, 7):
            quatrefoil(w, pos, 4.881, 0.346, 0.073)
        b(0, 0.292, 4.946, width + 0.135, 0.228, 0.076, TILE)
        b(0, 0.306, 4.786, width + 0.154, 0.194, 0.055, EDGE)
        b(0, 0.36, 5.012, width + 0.168, 0.11, 0.052, SLIP)
        w.m.angles.pop()
    for a, d in corners:
        shaft(w, x + a, d + 0.242, 5.136, 2.837, 0.072, EDGE)
        for j in range(10):
            bead(w, x + a, 5.32 + j * 0.263, d + 0.32, 0.044, SLIP, 7)
    if northern:
        # Faceted, ribbed support below the north oriel. The top of the
        # shop fascia hides its lowest point in the later view.
        for (a, d), (u, v) in itertools.pairwise(corners):
            for i in range(4):

                def point(t, z, i=i, a=a, u=u, d=d, v=v):
                    f = (i + t) / 4
                    scale = 0.367 + 0.633 * (z - 4.353) / 0.458
                    px = (a + (u - a) * f) * scale
                    py = (d + (v - d) * f) * scale + 0.263
                    return (x + px, -py, w.z + z)

                lo, hi = 4.353, 4.811
                w.m.poly(
                    [point(0, lo), point(1, lo), point(1, hi), point(0, hi)],
                    TILE,
                    "paint",
                )
                tube(w.m, point(0, lo), point(0, hi), 0.032, EDGE)
        b(x, 0.467, 4.368, 0.743, 0.414, 0.137, RUSSET)


def portal(w):
    b = w.box
    x = 2.013
    for side in (-1, 1):
        p = x + side * 1.34
        b(p, 0.383, -0.034, 0.741, 0.419, 0.86, (136, 106, 89), "stone")
        b(p, 0.427, 0.815, 0.753, 0.34, 0.096, (122, 91, 72), "stone")
        for j in range(3):
            u = p + (j - 1) * 0.183
            shaft(w, u, 0.514, 0.882, 1.667, 0.079, (188, 155, 126))
            for z in (0.904, 2.411):
                shaft(w, u, 0.514, z, 0.104, 0.093, EDGE)
        b(p, 0.491, 2.529, 0.738, 0.239, 0.101, TILE)
        b(p, 0.49, 2.625, 0.776, 0.306, 0.107, EDGE)
        b(p, 0.494, 2.718, 0.799, 0.38, 0.056, SLIP)
        # Blind side niches between the fanlight and the southern bay.
        u = x + side * 0.765
        for v in (-1, 1):
            shaft(w, u + v * 0.188, 0.629, 3.933, 0.57, 0.051, TILE)
        b(u, 0.568, 3.925, 0.358, 0.045, 0.501, SHADE)
        b(u, 0.584, 3.925, 0.268, 0.042, 0.455, SLIP)
        for j in range(9):
            a, c = math.pi * j / 9, math.pi * (j + 1) / 9
            band(
                w,
                (u + 0.184 * math.cos(a), 4.411 + 0.212 * math.sin(a)),
                (u + 0.184 * math.cos(c), 4.411 + 0.212 * math.sin(c)),
                0.077,
                0.137,
                0.689,
                EDGE,
            )
        b(u, 0.568, 3.892, 0.509, 0.303, 0.123, TILE)
    # A double roll around the existing fanlight. The top of the arch
    # supports a recessed central, robed figure suggested in the front view.
    for rad, depth, size, col in [
        (1.121, 0.475, 0.052, SLIP),
        (1.285, 0.51, 0.048, TILE),
        (1.498, 0.527, 0.045, EDGE),
    ]:
        for j in range(24):
            pts = [
                (x + rad * math.cos(t), -depth, w.z + 2.69 + rad * 1.26 * math.sin(t))
                for t in [j * math.pi / 24, (j + 1) * math.pi / 24]
            ]
            tube(w.m, *pts, size, col)
    b(x, 0.55, 4.02, 0.644, 0.181, 0.769, SHADE)
    b(x, 0.613, 3.984, 0.687, 0.391, 0.091, EDGE)
    b(x, 0.591, 4.746, 0.633, 0.481, 0.101, EDGE)
    w.m.angles.append((0, x, -0.687))

    turn(
        w.m,
        w.z + 4.065,
        [
            (0, 0.144),
            (0.277, 0.087),
            (0.385, 0.076),
            (0.461, 0.127),
            (0.499, 0.065),
            (0.53, 0.058),
            (0.555, 0.079),
            (0.641, 0.072),
            (0.672, 0.021),
        ],
        EDGE,
        10,
    )
    for sign in (-1, 1):
        tube(
            w.m,
            (0.096 * sign, -0.019, w.z + 4.498),
            (0.043 * sign, -0.103, w.z + 4.401),
            0.036,
            TILE,
        )
        tube(
            w.m,
            (0.041 * sign, -0.065, w.z + 4.36),
            (0.096 * sign, -0.106, w.z + 4.074),
            0.023,
            TILE,
        )
    w.m.angles.pop()


def build(m):
    rows = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
        "extension"
    ]
    row = next(r for r in rows if r["id"] == KEY)
    w = Wall(m, row, None)
    width = w.start(13, 0)
    if not math.isclose(width, 17.949, abs_tol=0.01):
        raise ValueError("C176 wall registration changed")
    b = w.box
    x = width / 2
    # Thin flush cladding between the windows. Keep the clay tile joints
    # horizontal and use muted variations for the individual block courses.
    rng = np.random.default_rng(251422067)
    for j in range(3):
        for i in range(27):
            u = 4.341 + (i + 0.5) * 0.364
            b(
                u,
                0.152,
                4.234 + j * 0.277,
                0.358,
                0.016,
                0.272,
                tuple(np.rint(np.array(TILE) * rng.uniform(0.86, 1.08)).astype(int)),
            )
    for u in (x - 2.07, x + 2.07):
        for z, h in ((5.24, 2.61), (8.79, 2.44), (12.21, 2.16)):
            sash(w, u, 0.177, z, 3.13, h, 4, 0.13, z < 12)
            if z < 12:
                for off in (-0.916, 0.916):
                    for j in range(7):
                        quatrefoil(
                            w, u + off + (j - 3) * 0.226, z + h + 0.165, 0.391, 0.068
                        )
        for p in np.linspace(-1.72, 1.72, 16):
            b(u + p, 0.297, 11.492, 0.111, 0.216, 0.146, EDGE)
        b(u, 0.298, 11.597, 4.091, 0.294, 0.09, RUSSET)
        b(u, 0.352, 11.687, 4.108, 0.261, 0.102, LEAD)
    b(x, 0.296, 8.139, 8.746, 0.121, 0.078, TILE)
    b(x, 0.287, 8.67, 8.636, 0.14, 0.062, SLIP)
    b(x, 0.183, 15.81, width - 0.02, 0.307, 0.113, LEAD)
    b(x, 0.231, 12.753, 0.934, 0.21, 0.079, LEAD)
    for u in (2.19, width - 2.19):
        oriel(w, u, u > x)
        gable(w, u)
    portal(w)
    m.angles.pop()
