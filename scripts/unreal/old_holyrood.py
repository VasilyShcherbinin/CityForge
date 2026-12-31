"""Holyrood memorial garden and chancel around special_sites.holyrood.

Coordinates in the tower frame. Wall traces are transformed from OSM ways
1315223106 and 1315223107. See studies/old-town/holyrood.json for references.
"""

import math
from itertools import pairwise

import numpy as np
from old_landmarks import arch, lancet, strip, tube
from precinct_walk import paving
from special_sites import Site

KEYS = {"way/1315223105"}
ORIGIN = (-919.8076, 458.8605, 6.9, 0.037)
STONE = (155, 145, 127)
BEIGE = (189, 174, 148)
TRIM = (204, 188, 163)
SHADE = (39, 40, 37)
IRON = (48, 49, 47)
LEAD = (85, 84, 79)
COPPER = (91, 89, 68)


def mask(actor, xyz_m):
    """Remove the two superseded low boundary walls, including their coping.

    urban_layout.boundaries extrudes both OSM ways continuously, even across
    the High Street opening and the chancel gate. Use the six local wall runs,
    checking every corner rather than deleting by a courtyard bounding box.
    The SurveyParade01 mesh contains 42 sections of 10 wall + 10 cap faces.
    """
    if actor != "SM_CF_Boundary_0":
        return np.zeros(len(xyz_m), dtype=bool)
    east, north, _, angle = ORIGIN
    c, s = math.cos(angle), math.sin(angle)
    dx, dy, z = xyz_m.transpose(2, 0, 1)
    x = c * (dx - east) + s * (dy - north)
    y = c * (dy - north) - s * (dx - east)

    def run(across, along, centre, start, end):
        return ((abs(across - centre) < 0.185) & (along >= start) & (along <= end)).all(
            axis=1
        )

    return ((z > 5.90) & (z < 8.26)).all(axis=1) & (
        run(x, y, -2.56, 2.93, 16.11)
        | run(y, x, 16.09, -2.57, 24.96)
        | run(x, y, 24.93, -0.60, 16.10)
        | run(y, x, 10.91, 24.94, 32.95)
        | run(x, y, 32.94, 3.14, 10.91)
        | run(y, x, 3.15, 24.90, 32.94)
    )


def surface(x, y):
    east, north, z, a = ORIGIN
    u = east + x * math.cos(a) - y * math.sin(a)
    v = north + x * math.sin(a) + y * math.cos(a)
    return paving(u, v) - z


def memorial(m, x, d, z, w, h):
    m.box(x, -d, z, w, 0.13, h, (94, 91, 81), "ashlar")
    m.box(x, -d - 0.077, z + 0.04, w - 0.09, 0.05, h - 0.08, COPPER, "paint")
    for i in range(6):
        m.box(
            x,
            -d - 0.112,
            z + 0.16 * h + i * h * 0.132,
            w * (0.75 - 0.07 * (i % 3)),
            0.021,
            0.015,
            TRIM,
            "plain",
        )


def headspring(x, w, base, rise):
    k = 1 - min(1, abs(x) * 2 / w)
    return base + rise * math.sqrt(1.53 * k - 0.53 * k * k)


def passage(m, w, spring, tip, top, thickness):
    """Open arch through a solid wall, with voussoir faces and a recessed soffit."""

    def archline(t):
        return headspring(t, w, spring, tip - spring)

    t = thickness / 2
    for a, b in pairwise(np.linspace(-w / 2, w / 2, 29)):
        p = [(a, -t, archline(a)), (b, -t, archline(b)), (b, -t, top), (a, -t, top)]
        m.poly(p, STONE, "stone")
        m.poly([(x, t, z) for x, y, z in p[::-1]], STONE, "stone")
        m.poly(
            [
                (a, -t, archline(a)),
                (a, t, archline(a)),
                (b, t, archline(b)),
                (b, -t, archline(b)),
            ],
            BEIGE,
            "ashlar",
        )
        for i, (r, s, c) in enumerate(
            [
                (0.0, 0.086, TRIM),
                (0.086, 0.158, (127, 112, 91)),
                (0.158, 0.329, BEIGE),
                (0.33, 0.412, TRIM),
            ]
        ):
            p = [
                (
                    x * (1 + 2 * u / w),
                    -t - 0.04 - 0.043 * i,
                    archline(x) + u * (archline(x) - spring) / (tip - spring),
                )
                for x, u in ((a, r), (b, r), (b, s), (a, s))
            ]
            m.poly(p, c, "ashlar")
            m.poly([(x, -y, z) for x, y, z in p[::-1]], c, "ashlar")
    m.box(0, 0, top - 0.048, w, thickness + 0.06, 0.08, LEAD, "paint")
    for sign in (-1, 1):
        for j in (-1, 1):
            x = sign * (w / 2 + 0.186)
            tube(
                m,
                x,
                j * t,
                [
                    (-0.69, 0.29),
                    (0.32, 0.29),
                    (0.49, 0.18),
                    (spring - 0.19, 0.18),
                    (spring - 0.13, 0.225),
                    (spring - 0.06, 0.225),
                    (spring, 0.263),
                ],
                BEIGE,
                12,
                "ashlar",
            )
            m.box(x, j * t, spring - 0.052, 0.61, 0.58, 0.116, TRIM, "ashlar")


def gabled_end(m, w, eave, top, depth):
    for y in [-depth / 2, depth / 2]:
        p = [(-w / 2, y, eave), (w / 2, y, eave), (0, y, top)]
        m.poly(p if y < 0 else p[::-1], STONE, "stone")
    for i in (-1, 1):
        p = [
            (0, -depth / 2, top),
            (w / 2 * i, -depth / 2, eave),
            (w / 2 * i, depth / 2, eave),
            (0, depth / 2, top),
        ]
        m.poly(p[::i], LEAD, "paint")


def clockwork(m):
    # The existing west clock and two small bells remain. Add the jack figures,
    # recessed hood, rectangular memorial, visible bars and circular dial division.
    m.angles.append((-math.pi / 2, -2.5615, 0))
    for i in range(12):
        a = i * math.pi / 6
        for step in (-0.046, 0.046):
            u = a + step
            strip(
                m,
                (0.625 * math.sin(u), 13.612 + 0.625 * math.cos(u)),
                (0.775 * math.sin(u), 13.612 + 0.775 * math.cos(u)),
                0.135,
                0.017,
                SHADE,
            )
        b = a + math.pi / 6
        for radius in (0.61, 0.792):
            strip(
                m,
                (radius * math.sin(a), 13.612 + radius * math.cos(a)),
                (radius * math.sin(b), 13.612 + radius * math.cos(b)),
                0.148,
                0.018,
                IRON,
            )
    # Face the hands toward the High Street and keep the inherited clock time.
    for a, r in [(2.11, 0.43), (0.81, 0.626)]:
        strip(
            m,
            (0, 13.612),
            (r * math.sin(a), 13.612 + r * math.cos(a)),
            0.166,
            0.069,
            SHADE,
        )
    m.box(0, -0.182, 13.553, 0.127, 0.044, 0.123, SHADE, "paint")
    for z in (10.17, 11.38):
        m.box(0, -0.246, z, 2.13, 0.35, 0.14, STONE, "ashlar")
    for sign in (-1, 1):
        x = 0.63 * sign
        tube(
            m,
            x,
            -0.342,
            [(10.382, 0.062), (10.54, 0.085), (10.748, 0.063)],
            (174, 182, 172),
        )
        tube(
            m,
            x,
            -0.342,
            [(10.72, 0.046), (10.812, 0.064), (10.863, 0.036)],
            (175, 121, 92),
        )
        tube(m, x, -0.342, [(10.845, 0.073), (10.888, 0.059)], IRON)
        strip(m, (x, 10.63), (sign * 0.391, 10.78), 0.389, 0.042, TRIM)
        strip(m, (x, 10.63), (sign * 0.31, 10.936), 0.401, 0.018, IRON)
        m.box(sign * 0.31, -0.403, 10.902, 0.073, 0.068, 0.089, COPPER, "paint")
        m.box(sign * 0.858, -0.221, 10.29, 0.14, 0.18, 1.09, TRIM, "ashlar")
    m.box(0, -0.081, 3.57, 1.21, 0.22, 0.62, BEIGE, "ashlar")
    m.box(0, -0.113, 4.178, 1.38, 0.33, 0.089, STONE, "ashlar")
    # Shadowed gate behind the front Gothic trim.
    arch(m, 0, 0.097, 0.014, 1.84, 3.17, BEIGE, "ashlar")
    arch(m, 0, 0.124, 0.021, 1.62, 3.06, (116, 99, 78), "ashlar")
    arch(m, 0, 0.149, 0.028, 1.42, 2.87, TRIM, "ashlar")
    arch(m, 0, 0.17, 0.04, 1.117, 2.56, SHADE)
    for x in np.linspace(-0.49, 0.49, 9):
        m.box(
            x,
            -0.212,
            0.048,
            0.024,
            0.04,
            headspring(x, 1.12, 1.72, 0.76),
            LEAD,
            "paint",
        )
    for z in (0.39, 1.27, 1.95):
        m.box(0, -0.249, z, 0.99, 0.04, 0.036, LEAD, "paint")
    m.angles.pop()


def west(m):
    # Local -X is north along the High Street frontage.
    m.angles.append((-math.pi / 2, -2.289, 6.602))
    passage(m, 2.14, 2.57, 4.04, 4.81, 0.55)
    for side in (-1, 1):
        span = 3.78 if side == 1 else 5.18
        x = side * (span + 1.07) * 0.5
        m.box(x, 0, -0.92, span - 1.07, 0.54, 5.72, STONE, "stone")
        m.box(x, -0.021, 4.778, span - 1.07, 0.61, 0.095, LEAD, "paint")
        for i, z in enumerate((-0.86, 0.4, 1.03)):
            width = 1.32 - 0.18 * i
            for a in [1.58, 3.62]:
                q = a * side
                m.box(
                    q,
                    -0.33,
                    z,
                    width,
                    0.97 - 0.147 * i,
                    [1.3, 0.64, 2.47][i],
                    BEIGE,
                    "ashlar",
                )
                m.box(
                    q,
                    -0.33,
                    [0.39, 1, 3.43][i],
                    width + 0.09,
                    1.06 - 0.147 * i,
                    0.101,
                    TRIM,
                    "ashlar",
                )
        # The two flanking memorials are solid niches, not doorways.
        q = 2.695 * side
        arch(m, q, 0.342, 0.54, 1.92, 3.66, TRIM, "ashlar")
        arch(m, q, 0.389, 0.691, 1.69, 3.277, (120, 113, 96))
        arch(m, q, 0.408, 0.842, 1.51, 3.003, (165, 153, 128))
        m.box(q, -0.426, 1.045, 1.306, 0.09, 1.92, (152, 154, 151), "ashlar")
        for j in range(13):
            m.box(
                q,
                -0.479,
                1.24 + 0.115 * j,
                0.97 - 0.103 * (j % 3),
                0.023,
                0.011,
                (117, 111, 98),
                "plain",
            )
        for i in (-1, 1):
            strip(m, (q + i * 0.92, 3.21), (q, 4.538), 0.559, 0.191, BEIGE)
        m.box(q, -0.462, 4.342, 0.082, 0.124, 0.54, TRIM, "ashlar")
        m.box(q, -0.465, 4.71, 0.29, 0.126, 0.077, TRIM, "ashlar")
        # Black iron gates folded back against the return of the opening.
        for i in range(8):
            m.box(
                side * 0.997, 0.011 + 0.133 * i, 0.12, 0.025, 0.023, 2.28, IRON, "paint"
            )
        for z in [0.23, 1.84, 2.32]:
            m.box(side * 0.997, 0.466, z, 0.047, 1.033, 0.043, IRON, "paint")
    m.box(-7.34, 0, -0.94, 4.333, 0.62, 4.05, STONE, "stone")
    m.box(-7.34, 0, 3.06, 4.333, 0.701, 0.102, BEIGE, "ashlar")
    m.angles.pop()


def chancel(m):
    # High open pointed arch, gabled cross-wall and surviving east window.
    m.angles.append((-math.pi / 2, 24.927, 7.031))
    passage(m, 6.14, 3.86, 7.61, 10.23, 0.74)
    for i, span in ((-1, 9.061), (1, 7.612)):
        m.box(i * 3.693, 0, -1, 1.249, 0.74, 11.23, STONE, "stone")
        m.box(
            i * (span + 4.317) * 0.5,
            0.018,
            -1,
            span - 4.317,
            0.68,
            7.64,
            STONE,
            "stone",
        )
        for j in range(3):
            m.box(
                i * 4.119,
                -0.25,
                -0.904 + 3.07 * j,
                1.02 - 0.15 * j,
                1.208 - 0.19 * j,
                3.07,
                STONE,
                "stone",
            )
        m.box(i * 3.61, -0.025, 0.31, 0.491, 0.67, 0.451, TRIM, "ashlar")
        outer = [
            (i * 4.317, -0.323, 6.64),
            (i * span, -0.323, 6.64),
            (i * 4.317, -0.323, 8.85),
        ]
        m.poly(outer[::i], STONE, "stone")
        m.poly([(x, 0.356, z) for x, y, z in outer[::-i]], STONE, "stone")
        cap = [
            (i * 4.317, -0.323, 8.85),
            (i * span, -0.323, 6.64),
            (i * span, 0.356, 6.64),
            (i * 4.317, 0.356, 8.85),
        ]
        m.poly(cap[::i], LEAD, "paint")
    gabled_end(m, 8.634, 10.23, 11.854, 0.742)
    memorial(m, 5.37, 0.361, 1.93, 1.731, 0.734)
    # Wrought gate with curving central stiles.
    for j in range(-12, 13):
        x = j * 0.249
        for h, k in pairwise(np.linspace(0.43, 3.21, 12)):
            strip(
                m,
                (x + 0.054 * math.sin(h * 3 + j), h),
                (x + 0.054 * math.sin(k * 3 + j), k),
                0.039,
                0.031,
                LEAD,
            )
    for h in (0.38, 1.33, 3.18):
        m.box(0, 0, h, 6.18, 0.097, 0.045, IRON, "paint")
    for j in range(3):
        m.box(0, -0.35 - 0.31 * j, -0.36, 6.21, 0.36, 1.12 - 0.17 * j, STONE, "ashlar")
    m.angles.pop()
    m.angles.append((-math.pi / 2, 32.716, 7.031))
    m.box(0, 0, -1, 7.763, 0.45, 9.43, STONE, "stone")
    gabled_end(m, 7.763, 8.43, 10.32, 0.451)
    for i in (0, 1):
        m.angles.append((i * math.pi, 0, 0.225 * (2 * i - 1)))
        lancet(m, 0, 2.49, 4.75, 6.06, 5)
        m.angles.pop()
    m.angles.pop()
    m.box(28.89, 7.031, -0.79, 7.59, 7.34, 1.496, BEIGE, "ashlar")
    for side in (-1, 1):
        y = 7.031 + side * 3.63
        m.box(28.93, y, -1, 7.56, 0.51, 9.426, STONE, "stone")
        m.angles.append((-side * math.pi / 2 + math.pi / 2, 28.93, y))
        for a in (0, 1):
            m.angles.append((a * math.pi, 0, 0.255 * (2 * a - 1)))
            for x in (-1.74, 1.74):
                lancet(m, x, 2.273, 1.79, 4.03, 2)
            m.angles.pop()
        m.angles.pop()
        # Transparent rain cover on steel rafters.
        pane = [
            (25.171, 7.031, 10.283),
            (32.524, 7.031, 10.283),
            (32.524, y, 8.412),
            (25.171, y, 8.412),
        ]
        m.poly(pane[::side], (155, 168, 171), "pane")
        m.poly(pane[::-side], (155, 168, 171), "pane")
        for x in np.linspace(25.19, 32.525, 15):
            m.angles.append((math.pi / 2, x, 7.031))
            for depth in (-0.041, 0.041):
                strip(m, (0, 10.29), (side * 3.63, 8.42), depth, 0.158, IRON)
            m.poly(
                [
                    (0, -0.044, 10.37),
                    (side * 3.63, -0.044, 8.50),
                    (side * 3.63, 0.044, 8.50),
                    (0, 0.044, 10.37),
                ][::side],
                IRON,
                "paint",
            )
            m.angles.pop()
    m.box(28.878, 7.031, 10.24, 7.688, 0.126, 0.121, IRON, "paint")


def beam(m, a, b, r, c=IRON, n=6):
    # Free-running bars and rigging. Form right-handed sections around the axis.
    a, b = np.array(a), np.array(b)
    u = b - a
    u = u / np.linalg.norm(u)
    v = np.cross(u, np.eye(3)[np.argmin(abs(u))])
    v *= r / np.linalg.norm(v)
    w = np.cross(u, v)
    circle = [
        math.cos(t) * v + math.sin(t) * w
        for t in np.linspace(0, math.tau, n, endpoint=False)
    ]
    for j, p in enumerate(circle):
        q = circle[j - 1]
        m.poly([a + q, a + p, b + p, b + q], c, "paint")
    m.poly([a + p for p in circle[::-1]], c, "paint")
    m.poly([b + p for p in circle], c, "paint")


def anchor(m):
    # Mapped anchor and heavy stocks, with shackle ring and curved flukes.
    z = surface(22.006, 0.184) + 0.223
    m.angles.append((-0.81, 22.006, 0.184))
    beam(m, (0, 0, z), (-0.61, 0, z + 2.52), 0.103)
    beam(m, (-0.44, -1.11, z + 1.86), (-0.44, 1.11, z + 1.86), 0.065)
    beam(m, (-0.44, -1.04, z + 1.86), (-0.361, -1.32, z + 1.57), 0.061)
    for sign in (-1, 1):
        for a, b in pairwise(np.linspace(0, 1.19, 7)):
            beam(
                m,
                (sign * 1.25 * math.sin(a), 0, z + 0.92 * (1 - math.cos(a))),
                (sign * 1.25 * math.sin(b), 0, z + 0.92 * (1 - math.cos(b))),
                0.112,
            )
        f = [
            (1.14 * sign, -0.29, z + 0.45),
            (1.14 * sign, 0.29, z + 0.45),
            (1.24 * sign, 0, z + 0.97),
        ]
        m.poly(f, IRON, "paint")
        m.poly(f[::-1], IRON, "paint")

    def link(a):
        return -0.642 + 0.143 * math.cos(a), 0, z + 2.676 + 0.143 * math.sin(a)

    for a, b in pairwise(np.linspace(0, math.tau, 21)):
        beam(m, link(a), link(b), 0.031)
    m.angles.pop()


def garden(m):
    # Slabs follow the parent ground rather than bridging across the slope.
    for u, v in pairwise(np.linspace(-2.445, 24.9, 27)):
        for a, b in pairwise(np.linspace(-2.69, 15.96, 19)):
            y0 = a + 0.56 * (b - a)
            if (u < 2.661 and y0 < 2.84) or (u > 9 and u < 18.5 and y0 < 1.75):
                continue
            c = (161, 158, 144) if 4 < y0 < 9 else (147, 144, 132)
            m.poly(
                [
                    (x, y, surface(x, y) + 0.051)
                    for x, y in ((u, a), (v, a), (v, b), (u, b))
                ],
                c,
                "ashlar",
            )
    # The memorials on the inner north wall are tied to the OSM survey nodes.
    m.box(11.19, 15.81, -1.28, 27.46, 0.579, 4.69, STONE, "stone")
    m.box(11.19, 15.81, 3.33, 27.46, 0.717, 0.188, BEIGE, "ashlar")
    m.angles.append((0, 0, 15.526))
    for x in (8.854, 12.434, 17.035, 21.636):
        memorial(m, x, 0.063, 1.31, 1.28, 0.74)
    for x in (-1.63, 4.44, 10.96, 15.03, 19.47, 24.12):
        m.box(x, -0.243, -1, 0.46, 0.563, 4.317, STONE, "ashlar")
    m.angles.pop()
    z = surface(11.688, 12.676) + 0.051
    for sign in (-1, 1):
        for y in (12.512, 12.84):
            m.box(11.688 + 0.734 * sign, y, z - 0.18, 0.068, 0.093, 0.62, IRON, "paint")
        m.box(
            11.688 + 0.734 * sign, 12.84, z + 0.398, 0.067, 0.065, 0.563, IRON, "paint"
        )
    for i in range(4):
        m.box(
            11.688,
            12.48 + 0.119 * i,
            z + 0.429,
            1.812,
            0.107,
            0.041,
            (119, 95, 73),
            "paint",
        )
        m.box(
            11.688,
            12.832,
            z + 0.546 + 0.101 * i,
            1.812,
            0.035,
            0.089,
            (119, 95, 73),
            "paint",
        )
    # Rope barrier along Bernard Street. Follow the mapped bend at the east end.
    for line in (
        np.linspace((2.582, -2.817), (32.969, -2.903), 15),
        np.linspace((32.969, -2.903), (32.933, 3.15), 4),
    ):
        for (x, y), (u, v) in pairwise(line):
            z = surface(x, y)
            tube(
                m,
                x,
                y,
                [
                    (z - 0.15, 0.051),
                    (z + 0.946, 0.051),
                    (z + 0.98, 0.065),
                    (z + 1.049, 0.024),
                ],
                IRON,
                8,
            )

            def p(t, x=x, y=y, u=u, v=v):
                a, b = x + (u - x) * t, y + (v - y) * t
                return a, b, surface(a, b) + 0.912 - 0.751 * t * (1 - t)

            for a, b in pairwise(np.linspace(0, 1, 5)):
                beam(m, p(a), p(b), 0.021, IRON, 4)
    anchor(m)


def build(m, key):
    if key not in KEYS:
        raise KeyError(key)
    site = Site(*ORIGIN)
    clockwork(site)
    west(site)
    chancel(site)
    garden(site)
    for role, pieces in site.parts.items():
        m.parts[role].extend(pieces)
