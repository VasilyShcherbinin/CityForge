"""Harbour Parade, C055 and C056. See studies/city-centre/precinct-link.md."""

import math
from itertools import pairwise
from pathlib import Path

import numpy as np

PALE = (204, 207, 199)
STEEL = (177, 193, 192)
IRON = (42, 48, 52)
EDGE = (150, 154, 153)
BLACK = (38, 39, 41)
GLASS = (74, 106, 111)
FLINT = (83, 77, 76)
BEIGE = (187, 180, 166)
GRID = Path("unreal/CityForge/Content/CityForge/SurveyGrove04/ground.bin")


def mask(role, xyz):
    """Validate the complete Survey03 truss inside the retained Centre export."""
    from special_sites import walkway

    start, end = {"paint": (48, 3096), "glass": (0, 672)}[role]
    original = np.array([p for p, _ in walkway().parts[role]])
    if not np.allclose(xyz[start:end], original, rtol=0, atol=0.00016):
        raise ValueError("Recheck C055 survey ranges for " + role)
    remove = np.zeros(len(xyz), bool)
    remove[start:end] = True
    return remove


def beam(m, a, b, width, depth, tint):
    """Hollow section represented by its four exposed faces."""
    a, b = np.array(a), np.array(b)
    ray = b - a
    ray = ray / np.linalg.norm(ray)
    u = np.cross(ray, [0, 1, 0])
    u = u / np.linalg.norm(u)
    v = np.cross(ray, u)
    ends = [
        u * width * i + v * depth * j
        for i, j in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    ]
    for p, q in pairwise(ends + ends[:1]):
        m.poly([a + p, a + q, b + q, b + p], tint, "paint")


def bolt(m, x, y, z, side):
    # Three rows of standoffs hold the glass outboard of the lattice.
    ring = [
        (0.032 * math.cos(a), 0.032 * math.sin(a)) for a in np.linspace(0, math.tau, 9)
    ]
    yy = y + 0.023 * side
    for (i, j), (k, l) in pairwise(ring):
        m.poly(
            [
                (x + i, y, z + j),
                (x + k, y, z + l),
                (x + k, yy, z + l),
                (x + i, yy, z + j),
            ],
            IRON,
            "paint",
        )
        m.poly(
            [(x, yy, z), (x + i, yy, z + j), (x + k, yy, z + l)],
            (188, 184, 169),
            "paint",
        )


def truss(m):
    # Keep survey origin and support centres. Slab level 11.84 m ODN.
    m.angles.append((math.atan2(-2.64, 42.85), -1237.53, 780.79))

    def bar(x, y, bottom, w, d, h, tint=PALE, role="paint"):
        m.box(x, y, 3.62 + bottom, w, d, h, tint, role)

    for x in [-10.9, 19.1]:
        for y in [-1.38, 1.38]:
            bar(x, y, -0.65, 0.50, 0.25, 8.13, BLACK)
            bar(x, y, 7.46, 0.57, 0.29, 0.16, EDGE)
            bar(x, y, -0.30, 0.67, 0.47, 0.55, (108, 104, 98), "plain")
        bar(x, 0, 7.61, 0.50, 3.88, 0.28, IRON)
    bar(0, 0, 8.124, 43, 3.86, 0.096, (64, 61, 61), "plain")
    bar(0, 0, 11.931, 43, 3.88, 0.109, (216, 217, 213), "plain")
    # The roof and soffit have a more open X web than the side walls.
    for z in [8.0, 11.85]:
        for x0, x1 in pairwise(np.linspace(-21.5, 21.5, 15)):
            for s in [-1, 1]:
                beam(
                    m,
                    (x0, -1.89 * s, z + 3.62),
                    (x1, 1.89 * s, z + 3.62),
                    0.149,
                    0.108,
                    STEEL,
                )
    for side in [-1, 1]:
        y = side * 1.90
        for z in [7.96, 11.84]:
            bar(0, y, z, 43, 0.20, 0.20)
            bar(0, side * 2.02, z - 0.012, 43, 0.102, 0.23, PALE)
        # 27 glazing panels, two bracing repeats per panel. The tension
        # members lap both sides of the deeper compression member.
        pitch = 43 / 54
        for i in range(52):
            x0 = -21.5 + pitch * i
            x1 = x0 + 2 * pitch
            beam(m, (x0, y, 11.77), (x1, y, 15.48), 0.097, 0.108, STEEL)
            for shift in [-0.069, 0.069]:
                beam(
                    m,
                    (x1, y + shift, 11.77),
                    (x0, y + shift, 15.48),
                    0.102,
                    0.023,
                    (190, 205, 203),
                )
        for i in range(27):
            a = -21.5 + 2 * i * pitch
            b = a + 2 * pitch
            yy = side * 2.034
            m.poly(
                [
                    (x, yy, z)
                    for x, z in [(a, 11.78), (b, 11.78), (b, 15.46), (a, 15.46)]
                ][::-side],
                GLASS,
                "pane",
            )
            bar(a, yy, 8.16, 0.014, 0.016, 3.68, IRON)
            for x in [a + 0.10, b - 0.10]:
                for z in [11.942, 13.62, 15.307]:
                    bolt(m, x, yy, z, side)
            bar((a + b) / 2, side * 1.74, 11.735, 1.51, 0.106, 0.049, IRON)
            bar((a + b) / 2, side * 1.74, 11.729, 1.46, 0.073, 0.006, PALE, "lamp")
        for x in [-21.445, 21.445]:
            bar(x, y, 8.15, 0.10, 0.20, 3.73, PALE)
    # Western threshold, beyond which the parent deck remains closed.
    bar(-21.6, 0, 8.145, 1.48, 3.8, 0.069, IRON)
    for side in [-1, 1]:
        bar(-21.34, side * 1.43, 8.22, 0.07, 0.83, 3.54, IRON)
        bar(-21.31, side * 0.50, 8.22, 0.05, 0.973, 2.49, GLASS, "glass")
        bar(-21.28, side * 0.09, 9, 0.057, 0.047, 0.64, PALE)
    bar(-21.34, 0, 10.72, 0.089, 2.05, 1.06, IRON)
    m.angles.append((math.pi / 2, -21.268, 0))
    label(m, "P   CAR PARK", 1.97, 14.68, 0.255, 0.018)
    m.angles.pop()
    m.angles.pop()


def label(m, text, width, z, h, depth, c=PALE):
    from centre_export import letters

    start = len(m.parts["plain"])
    letters(m, text, width, z, h, depth)
    for i in range(start, len(m.parts["plain"])):
        m.parts["plain"][i] = (m.parts["plain"][i][0], c)


def landing(m):
    # Public terrace to the new south entrance centred at -1213.5,765.
    m.box(-1213.5, 771.45, 11.52, 4.02, 12.94, 0.32, BEIGE, "plain")
    m.box(-1213.55, 779.72, 11.49, 5.40, 3.60, 0.341, BEIGE, "plain")
    for x in [-1215.50, -1211.50]:
        m.box(x, 771.43, 11.83, 0.07, 12.86, 0.115, EDGE, "paint")
        m.box(x, 771.43, 12.98, 0.063, 12.86, 0.056, EDGE, "paint")
        for y in np.linspace(765.13, 777.76, 10):
            m.box(x, y, 11.9, 0.052, 0.042, 1.09, EDGE, "paint")
        m.poly(
            [
                (x, 765.11, 11.94),
                (x, 777.85, 11.94),
                (x, 777.85, 12.98),
                (x, 765.11, 12.98),
            ],
            GLASS,
            "pane",
        )
    for x in [-1215, -1212]:
        for y in [768, 773.9]:
            m.box(x, y, 3.01, 0.34, 0.40, 8.51, IRON, "paint")


def build(m):
    truss(m)
    landing(m)
    garage(m)
    markings(m)
    furniture(m)


def garage(m):
    """Open deck parapets, the upper guard and stair cores on the southern run."""
    a = np.array([-1329.16, 736.17])
    b = np.array([-1259.28, 754.09])
    m.angles.append((math.atan2(*(b - a)[::-1]), *a))
    box = m.box
    length = np.linalg.norm(b - a)
    zfloor = 3.27
    rise = 18.85 / 7
    # The 12 strips below follow the existing 6 m columns on the v2 deck.
    for i in range(12):
        x = 3.15 + 6 * i
        if i == 11:
            x -= 0.08
        for k in range(8):
            z = zfloor + k * rise
            if k < 3:
                box(x, -0.041, z - 0.02, 5.963, 0.073, 0.926, FLINT, "plain")
                box(x, -0.082, z - 0.01, 0.096, 0.071, 0.945, BEIGE, "plain")
                for off in [-2.1, -1.39, -0.68, 0.68, 1.39, 2.1]:
                    box(
                        x + off,
                        -0.083,
                        z + 0.08,
                        0.037,
                        0.036,
                        0.71,
                        (114, 108, 98),
                        "plain",
                    )
            else:
                box(x, -0.026, z - 0.04, 5.966, 0.063, 1.055, (211, 206, 193), "plain")
            box(x, -0.058, z + 0.915, 5.982, 0.137, 0.108, BEIGE, "plain")
            box(x, 0.051, z + 1.04, 5.992, 0.055, 0.036, EDGE, "paint")
            if k == 7:
                for y in [1.308, 1.68, 1.96]:
                    box(x, 0.078, z + y, 5.995, 0.038, 0.041, EDGE, "paint")
                for off in [-2.98, 0]:
                    box(x + off, 0.088, z + 1.05, 0.061, 0.05, 0.96, IRON, "paint")
            if k < 2:
                # Ventilated grilles and fine horizontal steel wires.
                for j in range(7):
                    box(
                        x,
                        0.136,
                        z + 1.18 + j * 0.221,
                        5.59,
                        0.048,
                        0.042,
                        EDGE,
                        "paint",
                    )
                for j in range(-2, 3):
                    box(
                        x + j * 1.11, 0.082, z + 1.05, 0.046, 0.037, 1.57, IRON, "paint"
                    )
            if 2 <= k <= 6:
                box(x, 1.1, z + 2.48, 1.18, 0.105, 0.18, IRON, "paint")
                if (i + 2 * k) % 3 == 1:
                    box(x, 1.1, z + 2.46, 1.075, 0.079, 0.022, PALE, "lamp")
        if i % 2 == 0:
            box(x, 1.1, 22.12, 0.12, 0.12, 5.24, EDGE, "paint")
            box(x, 1.25, 27.26, 0.24, 0.46, 0.19, IRON, "paint")
            box(x, 1.28, 27.245, 0.19, 0.35, 0.02, PALE, "lamp")
        box(x - 3, -0.081, zfloor - 0.29, 0.51, 0.165, 8.33, BEIGE, "plain")
        for j in range(5):
            box(x - 3, -0.175, zfloor + j * 1.57, 0.348, 0.043, 1.306, FLINT, "plain")
    # The stair tower's glazing is a narrow slash beside a pale curved face.
    xc = 11.45
    yc = 1.07

    def face(t, r, z):
        return (xc + math.sin(t) * r, yc - math.cos(t) * r, z)

    for i, (a, b) in enumerate(pairwise(np.linspace(-1.53, 1.53, 31))):

        def panel(r, lo, hi, colour, role="plain", left=a, right=b):
            m.poly(
                [
                    face(t, r, z)
                    for t, z in [(left, lo), (right, lo), (right, hi), (left, hi)]
                ],
                colour,
                role,
            )

        for k in range(7):
            z = 2.76 + 1.05 * k
            panel(2.99, z, z + 1.05, BEIGE)
            panel(3.016, z + 0.09, z + 0.96, FLINT)
        if i in (6, 7, 8):
            panel(2.98, 10.11, 26.66, GLASS, "glass")
            for j in range(7):
                z = 10.21 + j * 2.59
                panel(3.00, z, z + 0.058, EDGE, "paint")
        else:
            panel(2.98, 10.11, 26.66, (218, 213, 199))
        panel(3.01, 10.11, 10.29, BEIGE)
        panel(3.032, 26.61, 26.88, EDGE, "paint")
        panel(2.99, 26.88, 27.35, (100, 108, 109), "paint")
        panel(3.075, 27.34, 27.54, PALE, "paint")
        m.poly(
            [face(a, 3.075, 27.54), face(b, 3.075, 27.54), (xc, yc, 27.54)],
            EDGE,
            "plain",
        )
    box(xc, yc + 1.51, 22.1, 5.91, 3.07, 5.44, BEIGE, "plain")
    m.angles.append((0.21, xc + 0.64, -1.867))
    box(0, 0.033, 23.76, 3.02, 0.36, 0.82, (224, 221, 210), "plain")
    label(m, "Westquay", 3.30, 24.18, 0.54, 0.157, (51, 60, 85))
    m.angles.pop()
    # Eastern corner return and the glazed stair slot.
    box(length - 3.2, -0.123, 10.58, 6.1, 0.32, 15.53, (210, 202, 181), "plain")
    for i in range(5):
        z = 11.18 + rise * i
        box(length - 6.35, -0.24, z, 1.98, 0.112, 2.12, GLASS, "glass")
        for dx in [-0.66, 0, 0.66]:
            box(length - 6.35 + dx, -0.307, z, 0.038, 0.024, 2.12, PALE, "paint")
        box(length - 6.35, -0.308, z + 1.05, 1.98, 0.026, 0.049, PALE, "paint")
        box(length - 3.2, -0.296, z, 6.05, 0.038, 0.038, BEIGE, "paint")
    box(length - 2.2, 1.95, 22.1, 4.47, 4.55, 4.29, PALE, "plain")
    box(length - 2.2, 1.95, 26.38, 4.61, 4.67, 0.13, EDGE, "paint")
    m.angles.pop()
    colonnade(m)


def colonnade(m):
    # The footbridge joins the existing curving pedestrian gallery.
    # Use the original eastern edge of the multistorey outline.
    import json

    rows = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
        "extension"
    ]
    edge = np.array(next(r for r in rows if r["id"] == "way/87354468")["outline"][0])
    i = np.argmin(np.linalg.norm(edge - [-1259.80, 784.27], axis=1))
    j = np.argmin(np.linalg.norm(edge - [-1264.24, 824.99], axis=1))
    if abs(i - j) != 11:
        raise ValueError("Garage gallery outline")
    line = edge[min(i, j) : max(i, j) + 1]
    if line[0, 1] > line[-1, 1]:
        line = line[::-1]
    for i, (a, b) in enumerate(pairwise(line)):
        m.angles.append((math.atan2(*(b - a)[::-1]), *a))
        w = np.linalg.norm(b - a)
        m.box(0.5 * w, -0.2, 11.04, w + 0.05, 1.1, 0.79, BEIGE, "plain")
        for z in [11.92, 12.33, 12.86]:
            m.box(0.5 * w, -0.31, z, w + 0.04, 0.049, 0.041, EDGE, "paint")
        m.box(0.5 * w, -0.31, 11.81, 0.05, 0.05, 1.075, IRON, "paint")
        m.box(0.5 * w, 0.27, 15.01, w + 0.12, 2.11, 0.188, EDGE, "paint")
        m.box(0, -0.255, 11.81, 0.097, 0.097, 3.24, EDGE, "paint")
        for k in range(6):
            z = 3.1 + 1.32 * k
            m.box(0, -0.68 + 0.077 * k, z, 1.16, 1.12, 1.32, BEIGE, "plain")
            m.box(0, -1.247 + 0.077 * k, z + 0.095, 0.991, 0.04, 1.12, FLINT, "plain")
        m.angles.pop()


def markings(m):
    """Harbour Parade crossing. ENU road cuts registered against the v2 asphalt."""
    heights = np.fromfile(GRID, dtype="<f4", offset=4120 * 6880).reshape(259, 431)
    # Centre and edge profiles at 3 m intervals. Carry the main lane across
    # the service turn to the east with a gap in the yellow edge markings.
    east = np.array(
        [
            -1221.30,
            -1221.35,
            -1221.63,
            -1222.21,
            -1222.77,
            -1223.31,
            -1224.05,
            -1224.81,
            -1225.62,
            -1226.48,
            -1227.33,
            -1228.16,
            -1228.97,
            -1229.78,
            -1230.59,
            -1231.38,
            -1232.17,
            -1232.97,
            -1233.76,
            -1234.55,
        ]
    )
    west = np.array(
        [
            -1228.40,
            -1228.45,
            -1228.86,
            -1229.44,
            -1229.98,
            -1230.61,
            -1231.37,
            -1232.14,
            -1233,
            -1233.86,
            -1234.70,
            -1235.52,
            -1236.35,
            -1237.14,
            -1237.93,
            -1238.73,
            -1239.52,
            -1240.31,
            -1241.10,
            -1241.90,
        ]
    )
    ys = np.arange(745, 803, 3)

    def point(y, offset):
        x = np.interp(y, ys, (east + west) / 2) + offset
        u, v = (2240 + x) / 8, (1600 - y) / 8
        i, j = int(u), int(v)
        u, v = u - i, v - j
        z = (
            (1 - max(u, v)) * heights[j, i]
            + min(u, v) * heights[j + 1, i + 1]
            + max(u - v, 0) * heights[j, i + 1]
            + max(v - u, 0) * heights[j + 1, i]
        )
        return x, y, z + 0.058

    def stripe(a, b, x1, x2, w, c):
        steps = math.ceil((b - a) / 0.45)
        for p, q in pairwise(np.linspace(0, 1, steps + 1)):
            m.poly(
                [
                    point(a + t * (b - a), x1 + t * (x2 - x1) + s * w / 2)
                    for t, s in [(p, -1), (p, 1), (q, 1), (q, -1)]
                ],
                c,
                "plain",
            )

    white = (205, 204, 191)
    for side in [-1, 1]:
        for margin in [3.08, 3.265]:
            x = side * margin
            for a, b in [(745, 759), (761, 779.75), (786, 801)]:
                stripe(a, b, x, x, 0.083, (210, 170, 48))
        for start in [761, 787]:
            for i in range(6):
                a = start + i * 2
                stripe(a, a + 1.68, side * 2.96, side * 2.44, 0.095, white)
    for i in range(6):
        a = 761 + 2 * i
        stripe(a, a + 1.72, 0.36 * (-1) ** i, -0.36 * (-1) ** i, 0.109, white)
    for a in [746, 751, 756, 790, 795, 800]:
        stripe(a, a + 1.48, 0, 0, 0.10, white)
    for a in [774, 785.2]:
        stripe(a, a + 0.23, 0, 0, 5.57, white)


def furniture(m):
    """Harbour Parade approach. Heights sampled on the parent paving."""
    # The black bollards and white collars at the outside corner.
    for i, z in enumerate([3.759, 3.754, 3.743, 3.729, 3.715, 3.712, 3.715]):
        x, y = -1231.25 - 0.51 * i, 759.7 + 1.85 * i
        for base, high, r, tint in [
            (-0.067, 0.68, 0.083, BLACK),
            (0.68, 0.81, 0.084, PALE),
            (0.81, 0.969, 0.083, BLACK),
            (0.969, 0.982, 0.078, IRON),
        ]:
            ring = np.linspace(0, 2 * math.pi, 11)
            for a, b in pairwise(ring):

                def p(t, h, r=r, x=x, y=y, z=z):
                    return x + r * math.cos(t), y + r * math.sin(t), z + h

                m.poly([p(a, base), p(b, base), p(b, high), p(a, high)], tint, "paint")
                if base > 0.96:
                    m.poly(
                        [p(a, high), p(b, high), (x, y, z + high + 0.012)],
                        tint,
                        "paint",
                    )
    for x, y, z in [(-1227.28, 777.35, 3.882), (-1221.6, 757.8, 3.946)]:
        m.angles.append((0.255, x, y))
        box = m.box
        box(0, 0, z - 0.065, 0.185, 0.185, 0.53, BLACK, "paint")
        box(0, 0, z + 0.45, 0.118, 0.118, 6.44, IRON, "paint")
        box(-0.46, 0, z + 6.83, 1.08, 0.112, 0.086, IRON, "paint")
        box(-1.18, 0, z + 6.78, 0.73, 0.289, 0.171, IRON, "paint")
        box(-1.18, 0, z + 6.761, 0.57, 0.238, 0.023, (186, 185, 175), "paint")
        box(0, -0.062, z + 1.45, 0.088, 0.014, 0.16, (204, 166, 43), "paint")
        m.angles.pop()
    # Small P board immediately north of the bridge. Number of free bays
    # is not known. Use a dark LED panel with a row of indicator dots.
    m.angles.append((math.pi + 0.255, -1228.4, 789.2))
    z = 3.851
    for x in [-0.59, 0.59]:
        box(x, 0, z - 0.042, 0.065, 0.066, 3.16, EDGE, "paint")

    def panel(r, offset, tint):
        m.poly(
            [
                (x, -offset, z + h)
                for x, h in [
                    (-0.78, 2.29 + r),
                    (0.92 - r, 2.29 + r),
                    (0.92 - r, 3.18 - r),
                    (-0.78, 3.18 - r),
                    (-1.04 + r, 2.73),
                ]
            ],
            tint,
            "paint",
        )

    panel(0, 0.052, BLACK)
    panel(0.055, 0.068, PALE)
    box(-0.492, -0.08, z + 2.736, 0.344, 0.028, 0.345, (37, 81, 146), "paint")
    m.angles.append((0, -0.492, 0))
    label(m, "P", 0.78, z + 2.912, 0.30, 0.103)
    m.angles.pop()
    m.angles.append((0, 0.246, 0))
    label(m, "Westquay", 1.58, z + 2.913, 0.189, 0.085, IRON)
    m.angles.pop()
    box(0.094, -0.08, z + 2.424, 1.187, 0.03, 0.245, BLACK, "paint")
    for i in range(12):
        box(
            -0.409 + 0.091 * i,
            -0.102,
            z + 2.514,
            0.039,
            0.016,
            0.039,
            (155, 68, 33),
            "plain",
        )
    m.angles.pop()


def obstacles():
    """Round the thin post footprints out to the nearest half-metre grid cells."""
    import shapely as sh

    posts = [(-1231.25 - 0.51 * i, 759.7 + 1.85 * i) for i in range(7)]
    posts += [(-1227.28, 777.35), (-1221.6, 757.8)]
    posts += [
        (-1228.4 + dx * math.cos(0.255), 789.2 + dx * math.sin(0.255))
        for dx in [-0.59, 0.59]
    ]
    posts += [(x, y) for x in [-1215, -1212] for y in [768, 773.9]]
    shapes = [sh.Point(x, y).buffer(0.36) for x, y in posts]
    # Supports at the existing truss centres and the projecting garage core.
    a = math.atan2(-2.64, 42.85)
    for x in [-10.9, 19.1]:
        for y in [-1.38, 1.38]:
            sx = -1237.53 + x * math.cos(a) - y * math.sin(a)
            sy = 780.79 + x * math.sin(a) + y * math.cos(a)
            shapes.append(sh.Point(sx, sy).buffer(0.405))
    shapes.append(sh.Point(-1318.34, 740.05).buffer(2.99))
    return shapes
