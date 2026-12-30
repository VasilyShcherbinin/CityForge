"""The New Road group from the corner bows to the former Solent Sizzler."""

import itertools
import math

import numpy as np
from centre_parade import LEAD, WHITE, Wall

RED = (145, 74, 55)
STONE = (207, 191, 159)
COBALT = (23, 47, 112)
TEAL = (26, 103, 117)


def bow(w, x, base, storeys, radius, blind=False):
    # Facet the curved sash and brickwork together so the glass stays inset
    # and the sills follow the curve of the bay.
    step = 3.09
    for i, (a, b) in enumerate(itertools.pairwise(np.linspace(-1.48, 1.48, 13))):
        theta = (a + b) / 2
        depth = radius * math.cos((b - a) / 2)
        width = 2 * radius * math.sin((b - a) / 2)
        w.m.angles.append(
            (theta, x + depth * math.sin(theta), -0.16 - depth * math.cos(theta))
        )
        w.box(0, 0, base, width + 0.048, 0.145, step * storeys, RED, "brick")
        w.box(0, 0.01, -0.81, width + 0.066, 0.176, base + 0.84, WHITE)
        w.box(0, 0.028, base + step * storeys, width + 0.076, 0.24, 0.166, WHITE)
        w.box(0, 0.026, base + step * storeys + 0.158, width + 0.098, 0.26, 0.069, LEAD)
        if 4 <= i <= 7:
            for floor in range(storeys):
                z = base + step * floor + 0.69
                if blind:
                    w.box(
                        0,
                        0.106,
                        z,
                        width + 0.032,
                        0.105,
                        1.93,
                        (36, 73, 65) if floor else TEAL,
                    )
                else:
                    w.window(0, 0.113, z, width, 1.95, 1, WHITE, 0.032)
                    w.box(0, 0.169, z + 0.94, width + 0.02, 0.05, 0.075, WHITE)
                    w.box(0, 0.129, z - 0.085, width + 0.054, 0.2, 0.12, WHITE)
        w.m.angles.pop()
    for h, colour in [(base + storeys * step + 0.232, LEAD), (base, STONE)]:
        ring = [
            (x + radius * math.sin(t), 0.16 + radius * math.cos(t))
            for t in np.linspace(-1.48, 1.48, 13)
        ]
        for a, b in itertools.pairwise(ring):
            points = [
                (x, -0.16, w.z + h),
                (a[0], -a[1], w.z + h),
                (b[0], -b[1], w.z + h),
            ]
            w.m.poly(points if h > base else points[::-1], colour, "paint")


def corner(w):
    for i, k, count in ((0, 1, 2), (1, 2, 3)):
        length = w.start(i, k)
        w.box(length / 2, 0.084, -0.5, length, 0.217, 10.32, RED, "brick")
        w.box(length / 2, 0.146, 9.726, length + 0.25, 0.48, 0.21, LEAD)
        w.box(length / 2, 0.129, -0.16, length, 0.249, 0.54, WHITE)
        for x in [length * 0.255, length * 0.745]:
            bow(
                w, x, 0.22, count, 1.339 if i == 0 else 1.485, i == 0 and x > length / 2
            )
            if i == 0:
                if x < length / 2:
                    w.window(x, 0.218, 7.1, 1.18, 1.917, 2, WHITE)
                else:
                    w.box(x, 0.215, 7.1, 1.18, 0.106, 1.917, STONE)
        w.m.angles.pop()
    w.box(-764.51, -1278.11, 9.8, 1.44, 0.812, 1.49, RED, "brick")
    w.box(-764.51, -1278.11, 11.29, 1.56, 0.92, 0.16, LEAD)


def agents(w, length):
    b = w.box
    for z in [3.83, 6.35]:
        for x in [length * 0.24, length * 0.74]:
            w.window(x, 0.211, z, 1.16, 1.637, 2, WHITE)
            b(x, 0.246, z - 0.12, 1.382, 0.27, 0.12, STONE)
            b(x, 0.219, z + 1.63, 1.44, 0.241, 0.18, STONE)
    b(length / 2, 0.194, 0.0, length, 0.242, 3.263, COBALT)
    for x, width in [(1.346, 1.845), (3.815, 2.588)]:
        w.window(x, 0.344, 0.673, width, 1.68, 2, COBALT)
        b(x, 0.388, 2.369, width, 0.116, 0.644, TEAL)
    w.name("LETTINGS", 1.346, 0.462, 2.71, 1.89, 0.28)
    w.name("FIELD PALMER", 3.815, 0.462, 2.71, 2.795, 0.367)
    b(6.415, 0.34, 0.183, 1.85, 0.081, 2.705, (36, 30, 25))
    b(6.415, 0.397, 0.504, 1.116, 0.082, 2.379, (63, 42, 30))
    for i in range(3):
        b(
            6.414,
            0.443 + i * 0.117,
            0.138,
            1.84,
            0.326 + (2 - i) * 0.237,
            0.45 - i * 0.14,
            RED,
        )


def takeaway(w, length):
    b = w.box
    c = length / 2
    b(c, 0.186, 0.38, length - 1.13, 0.129, 2.578, (107, 103, 101))
    for z in np.arange(0.66, 2.96, 0.116):
        b(c, 0.238, z, length - 1.13, 0.061, 0.021, LEAD)
    b(c, 0.286, 2.967, length - 1.05, 0.342, 0.899, (27, 24, 27))
    start = len(w.m.parts["plain"])
    w.name("SOLENT SIZZLER", c, 0.473, 3.441, length - 1.45, 0.616)
    for k in range(start, len(w.m.parts["plain"])):
        w.m.parts["plain"][k] = (w.m.parts["plain"][k][0], (181, 39, 47))
    w.window(c, 0.211, 3.856, length - 0.34, 2.281, 5, LEAD)
    b(c, 0.203, 6.116, length + 0.15, 0.468, 0.24, WHITE)
    for x in (0.265, length - 0.265):
        b(x, 0.329, 0.311, 0.596, 0.428, 5.1, (93, 79, 71), "brick")


def sorcerer(w, length):
    # The frontage at 10 has a projecting middle band and a smaller top row.
    b = w.box
    x = (length - 3.75) / 2
    b(x, 0.227, 0.84, 2 * x, 0.192, 2.799, (111, 59, 67))
    b(1.078, 0.342, 1.023, 1.169, 0.109, 2.33, WHITE)
    for dx in np.linspace(2.614, 2 * x - 1.108, 4):
        w.window(dx, 0.353, 1.724, 1.22, 1.671, 1, WHITE)
    b(x, 0.272, 4.15, 5.68, 0.38, 2.225, (114, 67, 65))
    w.window(x, 0.486, 4.371, 5.42, 1.99, 4, WHITE)
    b(x, 0.523, 5.331, 5.47, 0.124, 0.072, WHITE)
    for dx in (x - 1.927, x, x + 1.927):
        w.window(dx, 0.227, 7.459, 1.27, 1.628, 1, WHITE)
    b(x, 0.159, 10.045, 2 * x, 0.48, 0.175, LEAD)
    b(length - 1.875, 0.225, 1.304, 3.674, 0.224, 1.896, LEAD)
    b(length - 1.875, 0.335, 1.405, 3.498, 0.105, 1.669, STONE)


def newroad(m, r, j, letters):
    w = Wall(m, r, letters)
    if j == 193:
        corner(w)
        return
    length = w.start(*{194: (0, 1), 195: (3, 0), 196: (1, 2), 197: (3, 0)}[j])
    h = {194: 8.045, 195: 6.34, 196: 10.2, 197: 8.55}[j]
    face = length - 3.75 if j == 196 else length
    w.box(
        face / 2,
        0.083,
        0.012,
        face,
        0.222,
        h - 0.024,
        {194: WHITE, 195: (93, 79, 71)}.get(j, RED),
        "plain" if j == 194 else "brick",
    )
    if j == 194:
        w.window(length / 2, 0.231, 4.691, 1.35, 1.84, 2, WHITE)
        w.shop(length / 2, length - 0.288, 0.261, 0.379, 3.643, LEAD, "BEGONIA THERAPY")
    else:
        {195: takeaway, 196: sorcerer, 197: agents}[j](w, length)
    m.angles.pop()
