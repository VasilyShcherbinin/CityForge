"""LV 78 on land at Solent Sky. Local map envelope, interpreted fittings.

Photo reference, including the solid red mast, lantern bracing and hull lettering
https://commons.wikimedia.org/wiki/File:Former_lightship_%22Calshot_Spit%22_at_Solent_Sky_museum,_Southampton,_England.jpg
Vessel and relocation record
https://www.nationalhistoricships.org.uk/register/144/light-vessel-78-calshotspit

The deck and peak use the supplied 4.49 m and 13.47 m estimates. The dry
cradle, cabin, mast rigging and dimensions between them are illustrative.
Temporary scaffold in the reference photograph has been omitted.
"""

import itertools
from math import cos, sin, tau

import numpy as np

from cityforge.scene.details import Assembly

RED = (181, 36, 45)
RIM = (119, 29, 35)
IRON = (45, 43, 47)
WHITE = (239, 232, 209)
GLASS = (124, 162, 175)


def _name(a):
    # Single-stroke sign lettering, drawn on both straight sides of the hull.
    letters = {
        "C": ["20000222"],
        "A": ["02002022", "0121"],
        "L": ["000222"],
        "S": ["200001212202"],
        "H": ["0002", "2022", "0121"],
        "O": ["0002222000"],
        "T": ["0020", "1012"],
        "P": ["0200202101"],
        "I": ["1012"],
    }
    for side in [-1, 1]:
        for j, ch in enumerate("CALSHOT SPIT"):
            for path in letters.get(ch, []):
                points = [
                    (
                        -side * ((j - 5.5) * 1.17 + (int(x) - 1) * 0.36),
                        side * 2.895,
                        4.07 - int(z) * 0.66,
                    )
                    for x, z in zip(path[::2], path[1::2])
                ]
                for p, q in itertools.pairwise(points):
                    a.beam(p, q, 0.164, WHITE, 0.10)


def _beacon(a):
    a.drum(0, 0, 0.59, 4.47, 0.35, 5.18, RED, 16)
    a.drum(0, 0, 0.35, 5.1, 0.33, 9.48, RED, 16)
    a.drum(0, 0, 0.36, 9.4, 1.01, 10.04, RED, 20)
    a.drum(0, 0, 1, 10, 1, 11.5, RED, 20)
    a.drum(0, 0, 1.44, 10.54, 1.44, 10.67, RIM, 28)
    a.drum(0, 0, 1, 11.48, 1, 12.75, GLASS, 20)
    a.drum(0, 0, 1.09, 12.73, 0.4, 13.12, RED, 20)
    a.drum(0, 0, 0.39, 13.1, 0.39, 13.47, RIM, 16)
    for j in range(12):
        t = tau * j / 12
        u = t + tau / 12
        for h in [10.96, 11.26]:
            a.beam(
                (1.4 * cos(t), 1.4 * sin(t), h),
                (1.4 * cos(u), 1.4 * sin(u), h),
                0.03,
                IRON,
            )
        a.beam(
            (1.4 * cos(t), 1.4 * sin(t), 10.6),
            (1.4 * cos(t), 1.4 * sin(t), 11.29),
            0.041,
            RED,
        )
        for side in [-1, 1]:
            b = t + side * tau / 12
            a.beam(
                (1.044 * cos(t), 1.044 * sin(t), 11.45),
                (1.044 * cos(b), 1.044 * sin(b), 12.81),
                0.052,
                RED,
            )
    for side in [-1, 1]:
        for x in [-9, -3, 3, 9]:
            a.beam(
                (0, 0, 9.6),
                (x, side * (2.25 if abs(x) > 8 else 2.78), 4.51),
                0.032,
                IRON,
            )


def _hull(a):
    # Width stations along the keel. Reuse an identical ring for all strakes.
    section = [
        (-12.53, 0.09),
        (-11.3, 1.55),
        (-9.9, 2.42),
        (-7.2, 2.86),
        (7.2, 2.86),
        (10.2, 2.39),
        (11.9, 1.54),
        (12.54, 0.32),
    ]
    outline = np.array(
        [(x, -y) for x, y in section] + [(x, y) for x, y in section[::-1]]
    )
    for z0, z1, s0, s1, c in [
        (0.44, 1.26, 0.46, 0.82, IRON),
        (1.26, 2.15, 0.82, 0.98, IRON),
        (2.15, 2.48, 0.98, 1, RED),
        (2.48, 4.49, 1, 1, RED),
        (4.49, 4.58, 1.02, 1.02, IRON),
    ]:

        def course(scale, z):
            return [(x * (0.8 + 0.2 * scale), y * scale, z) for x, y in outline]

        a.loft(course(s0, z0), course(s1, z1), c)
    for x in [-6, 0, 6]:
        a.box((x, 0, 0.23), (0.62, 3.7, 0.46), IRON)
        for s in [-1, 1]:
            a.beam((x, 2.55 * s, 0.12), (x, 2.14 * s, 1.4), 0.16, IRON)
    for p, q in zip(outline, np.roll(outline, -1, axis=0)):
        for z in [4.93, 5.38]:
            a.beam((*p, z), (*q, z), 0.04, RIM)
        for r in np.linspace(
            p, q, int(np.linalg.norm(p - q) / 1.3) + 1, endpoint=False
        ):
            a.beam((*r, 4.5), (*r, 5.4), 0.041, RIM)
    _name(a)


def lightship(m, p):
    """Append a separate static exhibit fitted to the long axis of the OSM polygon."""
    a = Assembly()
    _hull(a)
    _beacon(a)
    for x in [-3.15, 3.15]:
        a.box((x, 0, 5.25), (3.93, 3.35, 1.45), RED)
        a.box((x, 0, 6.01), (4.13, 3.55, 0.15), WHITE)
        for side in [-1, 1]:
            for i in [-1, 0, 1]:
                a.box((x + i, 1.69 * side, 5.39), (0.59, 0.065, 0.54), WHITE)
                a.box((x + i, 1.74 * side, 5.39), (0.49, 0.06, 0.44), IRON)
    for x in [6, 7.6]:
        a.drum(x, 0, 0.29, 4.52, 0.29, 7.38, RED, 12)
        a.drum(x, 0, 0.31, 7.37, 0.31, 7.61, IRON, 12)
    a.drum(-7.4, 0, 0.12, 4.52, 0.074, 8.09, RIM)
    a.box((-7.4, 0, 7.87), (0.08, 1.17, 0.09), IRON)
    edges = np.diff(np.array(p.minimum_rotated_rectangle.exterior.coords), axis=0)
    length = np.linalg.norm(edges, axis=1)
    u = edges[length.argmax()] / length.max()
    if u[0] < 0:
        u = -u
    rotation = np.array([[u[0], u[1], 0], [-u[1], u[0], 0], [0, 0, 1]])
    origin = (*p.minimum_rotated_rectangle.centroid.coords[0], 2.6)
    old = m.group
    m.group = "Lightship"
    for v, f, c in a.parts["details"]:
        m.put(
            (v * [length.max() / 25.07, length.min() / 5.72, 1]) @ rotation + origin,
            f,
            c,
        )
    m.group = old
