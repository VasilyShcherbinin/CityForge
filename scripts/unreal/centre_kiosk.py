"""Castle Way travel shop. Use the archived ring and the 2025 bus hub photos."""

import math
from itertools import pairwise

import numpy as np


def kiosk(m, r, letters):
    ring = np.asarray(r["outline"][0])
    if r["id"] != "way/94182524" or ring.shape != (23, 2):
        raise ValueError("Check Castle Way kiosk wall directions")
    centre = np.array([-1040.59, 752.78])
    z = r["ground"]
    top = z + r["height"]
    brick = (195, 179, 142)
    lead = (81, 82, 80)
    blue = (28, 62, 122)
    trim = (187, 192, 188)
    dark = (39, 45, 52)
    for a, b in pairwise(ring):
        for bottom, end, colour, role in (
            (z - 0.65, top - 0.12, brick, "brick"),
            (top - 0.12, top, lead, "paint"),
        ):
            m.poly([(*a, bottom), (*b, bottom), (*b, end), (*a, end)], colour, role)
        m.poly([(*centre, top), (*a, top), (*b, top)], (166, 162, 152), "plain")

    def face(i, j):
        a, b = ring[i], ring[j]
        m.angles.append((math.atan2(*(b - a)[::-1]), *((a + b) / 2)))

    def panel(x, depth, base, width, h, colour, thick=0.04, role="paint"):
        m.box(x, -depth, z + base, width, thick, h, colour, role)

    def sign(base, depth, width):
        panel(0, depth, base, width, 0.41, (32, 94, 164), 0.085)
        letters(m, "Bluestar", width, z + base + 0.22, 0.28, depth + 0.055)

    # Two low walls flank the accessible entrance on the north-east side.
    face(15, 17)
    panel(0, 0.10, -0.16, 1.63, 2.39, dark, 0.15)
    panel(0, 0.19, 0.02, 0.98, 2.10, blue)
    panel(0, 0.23, 0.0, 1.54, 0.07, trim)
    for i in range(4):
        panel(0, 0.22, 0.23 + 0.46 * i, 0.28, 0.27, (65, 93, 122))
    panel(0.41, 0.26, 0.87, 0.036, 0.34, trim, 0.08)
    for s in (-1, 1):
        panel(s * 0.64, 0.19, 0.08, 0.22, 2.02, (53, 86, 144))
        panel(s * 1.21, 0.06, 1.85, 0.21, 0.24, dark, 0.085)
        panel(s * 1.21, 0.12, 1.89, 0.17, 0.16, trim)
        panel(s * 0.96, 2.26, -0.47, 0.19, 1.12, (139, 132, 111), 4.35, "brick")
        panel(s * 0.96, 2.26, 0.65, 0.21, 0.05, lead, 4.36)
        panel(s * 0.96, 2.26, 0.73, 0.046, 0.044, trim, 4.35)
    sign(2.32, 0.21, 1.35)
    m.angles.pop()
    for i in (12, 18, 20):
        face(i, i + 1)
        panel(0, 0.016, 0.87, 0.74, 1.41, blue)
        w, h = 0.31, 0.60
        m.poly(
            [
                (x, -0.048, z + 1.57 + y)
                for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))
            ],
            (54, 83, 115),
            "glass",
        )
        panel(0, 0.078, 0.82, 0.82, 0.08, lead, 0.20)
        m.angles.pop()
    # The roadway sees the mostly blank side with the stop information board.
    face(2, 3)
    sign(1.78, 0.065, 1.41)
    m.angles.pop()
    face(3, 4)
    panel(0, 0.047, 1.16, 1.12, 0.75, blue, 0.07)
    letters(m, "Bus Hub", 1.22, z + 1.68, 0.18, 0.095)
    for i in range(4):
        panel(-0.11, 0.094, 1.27 + i * 0.068, 0.65 - 0.08 * i, 0.027, trim, 0.02)
    m.angles.pop()
