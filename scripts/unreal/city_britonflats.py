"""Merchants Quarter and Briton Street, surveyed in ENU and ODN metres.

The courtyard elevations are indexed by the original footprint edges.
The north passage cuts the actual ground floor but retains the attic.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/britonflats.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
TEAK = (84, 52, 44)
BROWN = (60, 46, 40)
PITCH = (72, 65, 59)
GLASS = (103, 125, 132)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class Briton(Row):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        self.outline = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T

    def face(self, i):
        a, b = self.outline[i : i + 2]
        dx, dy = b - a
        self.angles.append((math.atan2(dy, dx), *a))
        return math.hypot(dx, dy)

    def band(self, w, z, c=PALE):
        self.box(w / 2, -0.034, z, w + 0.069, 0.131, 0.109, c, "paint")

    def casement(self, x, z, w=1.234, h=1.284, d=0.062, trim=WHITE):
        self.light(x, z, w, h, d, trim, 1)
        self.panel(x, d + 0.041, z + h, w + 0.168, 0.186, FACING)

    def rack(
        self, x, zs, w=2.836, d=1.268, base=-0.358, toprail=True, privacy=False, col=INK
    ):
        # Continuous posts, individual slab lips and balusters.
        for t in (x - w * 0.5, x + w * 0.5, x):
            self.box(t, -d, base, 0.118, 0.112, zs[-1] + 1.232 - base, col, "paint")
        for j, z in enumerate(zs):
            self.light(x, z + 0.106, 1.829, 2.079, 0.078, WHITE, 2)
            self.box(x, -d * 0.5, z - 0.103, w + 0.141, d + 0.112, 0.133, CHAR, "paint")
            for y in (-0.604, -0.263):
                self.box(x, y, z - 0.151, w, 0.064, 0.086, INK, "paint")
            for a in (z + 0.082, z + 1.009):
                self.box(x, -d, a, w, 0.063, 0.054, col, "paint")
                for t in (-1, 1):
                    self.box(
                        x + t * w * 0.5, -d * 0.5, a, 0.062, d, 0.055, col, "paint"
                    )
            for t in (-1, 1):
                self.panel(x + t * 1.115, 0.071, z + 1.247, 0.127, 0.148, FACING)
                for r in np.arange(0.16, d - 0.036, 0.167):
                    self.poly(
                        [
                            (x + t * w * 0.5, -r + l, z + b)
                            for l, b in (
                                (-0.013, 0.075),
                                (0.013, 0.075),
                                (0.013, 1.012),
                                (-0.013, 1.012),
                            )
                        ],
                        col,
                        "paint",
                    )
            if j == len(zs) - 1 and privacy:
                self.panel(x, d - 0.023, z + 0.115, w - 0.052, 0.866, (90, 113, 101))
            else:
                for t in np.arange(x - w * 0.5 + 0.124, x + w * 0.5, 0.134):
                    self.panel(t, d + 0.012, z + 0.091, 0.027, 0.92, col)
        if toprail:
            self.box(x, -d, zs[-1] + 1.112, w + 0.162, 0.075, 0.056, col, "paint")

    def house_gable(self, x, stair=False):
        bottom = 7.323 if stair else 10.556
        self.panel(x, 0.098, bottom, 3.91, 11.169 - bottom, FACING)
        self.poly(
            [
                (x - 1.955, -0.098, 11.161),
                (x + 1.955, -0.098, 11.161),
                (x, -0.098, 13.651),
            ],
            FACING,
        )
        for s in (-1, 1):
            self.poly(
                [
                    (x + s * a, y, z)
                    for a, y, z in (
                        (2.014, -0.152, 11.149),
                        (0, -0.152, 13.694),
                        (0, 2.594, 13.694),
                        (2.014, 2.594, 11.149),
                    )
                ][::s],
                SLATE,
                "tile",
            )
            self.poly(
                [
                    (x + s * a, -0.176, z)
                    for a, z in (
                        (2.028, 11.085),
                        (2.028, 11.288),
                        (0, 13.804),
                        (0, 13.614),
                    )
                ][::s],
                PALE,
                "paint",
            )
        self.panel(x, 0.125, 11.876, 0.468, 0.589, CLAY, "brick")
        for z in np.arange(11.926, 12.426, 0.086):
            self.panel(x, 0.144, z, 0.398, 0.029, TEAK)

    def court(self):
        guild = self.n == "2020"
        cut = sh.box(1.9, 41.15, 12.1, 44.92)
        if guild:
            # GH19-0: white west shutters sit behind the corner pier.
            recess = sh.box(-0.8, 0.477, 2.434, 6.991)
            prism(self, self.plan - recess, -1.017, 2.521, CLAY, "brick", roof=None)
            prism(self, self.plan, 2.521, 8.553, CLAY, "brick", roof=None)
            self.box(1.218, 3.732, 2.492, 2.504, 6.519, 0.057, PALE, "paint")
            self.box(
                1.195, 3.732, -0.413, 2.497, 6.522, 0.437, (140, 128, 104), "stone"
            )
            self.box(-0.048, 3.732, 2.403, 0.173, 6.667, 0.126, PALE, "paint")
            self.box(0.319, 7.186, -0.448, 0.757, 0.421, 2.942, CLAY, "brick")
            self.panel(0.746, 0.066, 1.782, 0.377, 0.312, PALE)
            self.angles.append((-math.pi / 2, 2.434, 6.991))
            for x in (1.747, 4.817):
                self.panel(x, 0.047, -0.031, 2.722, 2.37, BROWN)
                self.panel(x, 0.068, 0.076, 2.466, 2.186, (178, 171, 151))
                for z in np.arange(0.134, 2.172, 0.197):
                    self.panel(x, 0.081, z, 2.457, 0.017, (139, 129, 112))
                self.panel(x, 0.099, 0.856, 0.124, 0.051, CHAR)
            self.angles.pop()
        else:
            prism(self, self.plan - cut, -1.487, 2.613, CLAY, "brick", roof=None)
            prism(self, self.plan, 2.613, 8.553, CLAY, "brick", roof=None)
            self.box(7.096, 43.031, 2.612, 9.151, 3.754, 0.063, PALE, "paint")
            for y in (41.186, 44.884):
                self.box(7.082, y, -0.814, 8.719, 0.085, 3.418, (86, 61, 51), "brick")
            self.box(
                7.083, 43.027, -0.506, 9.162, 3.778, 0.532, (131, 126, 112), "stone"
            )
        # Split at the surveyed junctions of the longitudinal and transverse roofs.
        if guild:
            slopes = [
                (7.15, 28.201, 16.053, 44, 0, 12.572),
                (9.806, 21.538, 26, 32, 1, 26.021),
                (17.226, -10, 26.483, 2.076, 0, 22.13),
                (17.228, 2.076, 29, 10.32, 1, 5.378),
                (9.276, 0, 18, 21.512, 0, 13.61),
                (-1, -12, 32, 44, 0, 4.722),
            ]
            # gable-centred balcony, matching gabled stair, casements, garage count, plain balcony
            layout = {
                0: (3.431, None, [6.966, 8.877], 0, None),
                3: (3.882, None, [6.872, 8.61], 2, None),
                4: (
                    14.844,
                    None,
                    [2.181, 7.352, 10.278, 18.493, 22.683, 24.791],
                    5,
                    None,
                ),
                5: (6.036, None, [2.523, 9.133], 0, None),
                7: (None, 4.394, [1.477], 0, None),
                8: (None, None, [2.654, 6.55, 9.134], 3, None),
                9: (None, None, [3.094, 5.413], 0, None),
                10: (5.872, None, [2.291, 9.589], 0, None),
                12: (None, None, [1.489, 6.381], 0, 4.031),
                13: (2.076, None, [5.919, 8.831], 0, None),
                14: (None, 4.372, [1.176, 8.287], 0, None),
                15: (None, None, [1.531, 4.872], 0, None),
                17: (9.217, None, [2.845, 5.201], 0, None),
                18: (None, None, [1.373, 6.842], 0, 4.487),
                19: (None, None, [1.722, 5.123], 0, None),
                20: (None, None, [1.921, 5.431, 7.893], 0, None),
                21: (None, None, [2.941, 5.515], 0, None),
            }
        else:
            slopes = [
                (2.215, 39.695, 11.92, 53, 0, 7.487),
                (-8.6, 32.152, 19.4, 41, 1, 35.585),
                (8.61, 10.83, 20, 20.231, 1, 14.618),
                (-9, -1, 20, 53, 0, 4.265),
            ]
            layout = {
                0: (3.262, None, [6.387, 9.446], 0, None),
                1: (None, None, [3.111, 6.359], 3, None),
                2: (None, None, [], 0, None),
                3: (3.051, None, [5.927], 0, None),
                4: (None, 6.063, [2.298, 9.018], 0, None),
                5: (None, None, [2.228], 0, None),
                6: (5.624, None, [2.212, 8.964], 0, None),
                8: (6.231, None, [2.289, 9.388], 0, None),
                9: (None, None, [2.049, 6.251], 0, None),
                10: (None, None, [1.589, 5.198, 8.894], 3, None),
                11: (7.591, None, [2.261, 4.588], 0, None),
                12: (None, None, [1.611, 7.537], 0, 4.509),
                13: (None, None, [2.263, 5.743, 8.221], 0, None),
                14: (None, 6.244, [1.738, 9.841], 0, None),
                15: (5.182, None, [1.863, 8.343], 0, None),
                16: (None, None, [1.492, 6.635], 0, 4.102),
                17: (None, None, [1.462, 5.244], 0, None),
                18: (None, None, [1.248, 4.207, 8.678], 0, None),
                19: (None, None, [3.156, 5.514], 0, None),
            }
        plan = self.plan
        for x, y, a, b, axis, r in slopes:
            p = plan.intersection(sh.box(x, y, a, b))
            prism(
                self,
                p,
                8.553,
                self.h,
                FACING,
                axis=axis,
                ridge=r,
                rise=0.403,
                roof=PITCH,
            )
            plan = plan - p
        assert plan.area < 0.005
        for i, (bay, stair, windows, count, simple) in layout.items():
            w = self.face(i)
            self.band(w, 2.583, BUFF)
            self.band(w, 2.717, PITCH)
            self.box(0.127, -0.068, -0.462, 0.083, 0.085, 11.385, CHAR, "paint")
            if bay or stair:
                self.house_gable(bay or stair, bool(stair))
            if bay or simple:
                x = bay or simple
                self.rack(x, [2.791, 5.57, 8.371], privacy=not guild and i == 0)
                if i in ((12, 13, 17, 18) if guild else (3, 6, 8, 12)):
                    self.light(x, 0.078, 1.87, 2.125, 0.052, WHITE)
            if stair:
                self.panel(stair, 0.221, -0.154, 1.625, 2.562, (62, 54, 47))
                self.light(stair, 0.084, 1.345, 2.101, 0.245, TEAK)
                for z in (3.575, 6.369, 9.165):
                    self.casement(stair, z, 1.31, 1.3, 0.194)
                    for t in (-2.104, 2.107):
                        self.casement(stair + t, z, 0.47, 1.151, 0.104)
            for x in windows:
                for z in (3.541, 6.324, 9.111):
                    self.casement(
                        x, z, 0.61 if i == 0 and not guild and x > 9 else 1.194, 1.254
                    )
                if not count and i != 0 and i not in ((5, 9, 21) if guild else (9, 19)):
                    self.casement(x, 0.724)
            if count:
                for j in range(count):
                    x = (j + 0.5) * w / count
                    if guild and i == 4:
                        if j >= 3:
                            continue
                        x = (3.213, 8.442, 17.673)[j]
                    width = min(2.611, w / count - 0.361)
                    self.panel(x, 0.058, -0.211, width + 0.259, 2.529, BROWN)
                    self.panel(x, 0.072, -0.084, width, 2.255, (163, 155, 136))
                    for z in np.arange(0.103, 2.119, 0.207):
                        self.panel(x, 0.093, z, width, 0.021, (127, 120, 107))
            if not guild and i == 2:
                for x in (3.211, 4.817):
                    for z in (1.215, 3.348, 5.155, 6.427, 7.973):
                        self.panel(
                            x,
                            0.104,
                            z,
                            0.581,
                            0.191,
                            TEAK if z < 4 or 6 < z < 7 else PALE,
                        )
            if (guild and i == 13) or (not guild and i == 3):
                self.hedge(5.256, 2.122, 1.227)
                self.lathe(
                    5.673,
                    -2.946,
                    [
                        (0.41, -0.55),
                        (0.41, 0.607),
                        (0.172, 1.041),
                        (0.147, 1.281),
                        (0.207, 1.3),
                        (0.016, 1.49),
                    ],
                    INK,
                    10,
                )
            self.angles.pop()

    def terrace(self, x0, x1, y, z):
        self.box((x0 + x1) / 2, y, z - 0.032, x1 - x0, 0.156, 0.219, BUFF, "brick")
        for x in np.linspace(x0 + 0.054, x1 - 0.054, 6):
            self.box(x, y, z + 0.151, 0.052, 0.064, 0.856, INK, "paint")
        for t in (0.267, 0.494, 0.712, 1.005):
            self.box((x0 + x1) / 2, y, z + t, x1 - x0, 0.045, 0.031, INK, "paint")

    def planter(self, x, w, d):
        self.box(x, -d, -0.772, w, 0.711, 1.294, CLAY, "brick")
        self.box(x, -d, 0.496, w + 0.08, 0.808, 0.078, BUFF, "paint")
        self.hedge(x, w - 0.089, d)

    def coopers(self):
        # Flat east and west end decks visible from the upper flats.
        p = self.plan
        prism(self, p, -1.415, 8.367, CLAY, "brick", roof=None)
        prism(self, p, 8.367, 15.209, WARM, "paint", roof=SLATE)
        core = p.intersection(sh.box(2.353, -0.11, 16.971, 22))
        for x0, y0, x1, y1 in (
            (0.212, 2.11, 4.151, 5.462),
            (-0.673, 15.458, 3.835, 21.134),
        ):
            core = core.union(p.intersection(sh.box(x0, y0, x1, y1)))
        prism(self, core, 15.12, 17.965, WARM)
        # Ridge and the hips at either end are separate surveyed slopes.
        for shape in sh.get_parts(
            sh.delaunay_triangles(
                sh.MultiPoint(
                    [
                        *core.exterior.coords,
                        (10.114, 8.361),
                        (10.114, 13.178),
                        (3.928, 4.152),
                        (16.015, 4.152),
                        (4.108, 16.912),
                        (15.832, 16.912),
                    ]
                )
            )
        ):

            def z(x, y):
                return 18.003 + 0.39 * max(
                    0, min(7.289 - abs(x - 10.114), y - 0.837, 20.519 - y)
                )

            for tri in sh.get_parts(
                sh.constrained_delaunay_triangles(shape.intersection(core))
            ):
                self.poly(
                    [(*a, z(*a)) for a in sh.orient_polygons(tri).exterior.coords[:-1]],
                    PITCH,
                    "tile",
                )
        self.terrace(-2.833, 0, 1.723, 15.181)
        self.terrace(0.048, 2.277, 0, 15.184)
        self.terrace(17.124, 26.536, 0, 15.159)
        self.box(19.877, -0.089, 14.981, 5.777, 0.291, 0.333, BUFF, "brick")
        self.box(3.003, -0.091, 14.976, 5.899, 0.287, 0.338, BUFF, "brick")
        for x in (0.181, 22.881):
            self.box(x, -0.153, -0.686, 0.298, 0.338, 16.302, BUFF, "brick")
            d = 1.687 if x < 5 else -0.013
            self.angles.append((0, 0, d))
            cx = x + (-1 if x < 5 else 1) * 1.653
            self.rack(
                cx, [2.724, 5.519, 8.311, 11.104, 13.882], 3.067, 1.534, base=-1.171
            )
            self.light(cx, 0.083, 1.91, 2.211, 0.124, WHITE, 2)
            self.angles.pop()
        for x in (5.893, 17.169):
            self.box(x, -0.171, -0.672, 0.578, 0.392, 18.451, BUFF, "brick")
        for x in (1.927, 4.391, 7.692, 15.373, 18.664, 21.134):
            for j in range(6 if 5.9 < x < 17.166 else 5):
                z = 0.667 + j * 2.786
                self.casement(
                    x, z, 1.161 if x not in (7.692, 15.373) else 1.025, 1.407, 0.121
                )
        self.rack(
            11.526,
            [2.772, 5.546, 8.349, 11.119, 13.918, 16.681],
            3.952,
            1.487,
            base=2.414,
        )
        self.box(11.528, -0.319, -0.868, 3.481, 0.691, 3.164, CLAY, "brick")
        self.light(11.53, 0.097, 1.702, 2.187, 0.724, WHITE, 2)
        self.panel(11.501, 0.831, 0.126, 0.784, 1.807, (57, 111, 147))
        self.box(11.54, -0.573, 2.287, 3.68, 1.216, 0.157, PALE, "paint")
        # Projecting central crown with the shallow white drip line.
        for s in (-1, 1):
            self.box(
                11.537 + 2.251 * s, -0.14, 8.163, 0.277, 0.41, 9.534, BUFF, "brick"
            )
            self.poly(
                [
                    (11.539 + s * x, y, z)
                    for x, y, z in (
                        (0, -1.742, 18.706),
                        (2.438, -1.742, 17.952),
                        (2.438, 0.12, 17.952),
                        (0, 0.12, 18.706),
                    )
                ][::s],
                SLATE,
                "tile",
            )
            self.poly(
                [
                    (11.539 + s * x, -1.754, z)
                    for x, z in (
                        (0, 18.527),
                        (2.441, 17.771),
                        (2.441, 17.951),
                        (0, 18.709),
                    )
                ][::s],
                FACING,
                "paint",
            )
        self.box(11.517, -0.379, 17.771, 11.93, 0.874, 0.162, FACING, "paint")
        self.band(23.114, 2.489, PALE)
        self.planter(0.091, 5.212, 2.108)
        self.planter(22.268, 4.104, 2.066)
        self.planter(25.526, 2.366, 2.065)
        # The garden elevations have the same pale change of material.
        for i in (0, 2, 7, 8, 10, 11, 13, 15, 17, 19, 21):
            w = self.face(i)
            if i in (13, 15, 17):
                self.rack(w * 0.5, [2.723, 5.521, 8.334, 11.133], 2.717, 1.184)
            for x in np.linspace(1.481, w - 1.431, max(2, round(w / 2.671))):
                if i in (13, 15, 17) and abs(x - w * 0.5) < 1.77:
                    continue
                for j in range(5 + int(i == 15)):
                    self.casement(x, 0.768 + j * 2.786, 1.172, 1.261, 0.108)
            self.angles.pop()
        # Shelter is off the carriageway on the footway, open to the bus.
        self.angles.append((0, -0.061, -0.673))
        for x in (6.101, 10.603):
            self.box(x, -4.17, -1.006, 0.071, 0.078, 3.411, SLATE, "paint")
            self.box(x, -4.723, -1.194, 0.089, 0.095, 3.581, SLATE, "paint")
            self.box(x, -4.438, 0.041, 0.033, 0.526, 2.193, (148, 169, 167), "glass")
        self.box(8.343, -4.643, 2.355, 4.691, 1.509, 0.095, SLATE, "paint")
        self.box(8.318, -4.243, 0.311, 4.391, 0.339, 0.097, INK, "paint")
        self.box(11.163, -5.153, -1.018, 0.067, 0.082, 3.668, SLATE, "paint")
        self.box(11.169, -5.143, 2.252, 0.393, 0.071, 0.469, PALE, "paint")
        self.box(11.171, -5.159, 2.609, 0.392, 0.088, 0.112, (198, 155, 69), "paint")

        self.angles.pop()
        # Approach sloping down towards the footpath, rails on both sides.
        self.box(11.557, -1.017, -1.134, 2.44, 1.202, 1.187, BUFF, "stone")
        for s in (-1, 1):
            for i in range(3):
                d = 1.52 + i * 0.659
                self.box(
                    11.552 + 1.04 * s,
                    -d,
                    -1.014,
                    0.049,
                    0.054,
                    1.987 - i * 0.27,
                    CHAR,
                    "paint",
                )
            self.poly(
                [
                    (11.552 + 1.04 * s, -d, z)
                    for d, z in (
                        (1.52, 0.919),
                        (2.858, 0.382),
                        (2.858, 0.443),
                        (1.52, 0.982),
                    )
                ],
                CHAR,
                "paint",
            )
        for i in range(4):
            self.box(
                11.543,
                -1.671 - i * 0.309,
                -1.123,
                2.183,
                0.329,
                1.057 - i * 0.202,
                PALE,
                "stone",
            )

    def six(self):
        high = self.plan.intersection(sh.box(0.021, -1, 8.389, 16))
        prism(self, self.plan, -1.218, 7.571, CLAY, "brick", roof=None)
        prism(
            self,
            high,
            7.571,
            14.851,
            WARM,
            "paint",
            axis=0,
            ridge=4.146,
            rise=0.213,
            roof=PITCH,
        )
        prism(
            self,
            self.plan - high,
            7.571,
            13.491,
            WARM,
            "paint",
            axis=1,
            ridge=8.242,
            rise=0.278,
            roof=PITCH,
        )
        # Faced front panel between the two buff piers.
        self.panel(4.18, 0.048, 2.964, 5.158, 4.437, (145, 77, 59), "brick")
        for z in (2.587, 2.776):
            self.band(8.315, z, PALE)
        self.box(4.164, -0.306, 13.642, 8.703, 0.756, 0.219, FACING, "paint")
        for x in (2.627, 5.706):
            for j in range(4):
                z = 3.307 + 2.747 * j
                self.panel(x, 0.119, z - 0.171, 1.628, 1.851, (120, 100, 82))
                self.casement(x, z, 1.255, 1.504, 0.137)
        self.box(4.151, -0.123, -0.695, 2.994, 0.282, 3.243, BROWN, "paint")
        self.light(4.154, 0.111, 1.764, 2.264, 0.299, WHITE)
        self.panel(4.171, 0.372, 0.197, 0.792, 1.775, (70, 85, 84))
        self.panel(1.886, 0.151, 1.439, 0.997, 0.527, INK)
        for x in (0.488, 7.891):
            self.box(x, -0.047, 2.859, 0.733, 0.192, 10.911, BUFF, "brick")
            self.box(x, -0.074, -0.782, 0.678, 0.199, 3.413, CLAY, "brick")
        for i in (0, 1, 2, 4, 5, 6, 7, 9, 11):
            w = self.face(i)
            if i in (1, 5):
                self.rack(w * 0.5, [2.697, 5.433, 8.177, 10.929], w - 0.452, 2.681)
                self.light(w * 0.5, 0.167, 1.739, 2.131, 0.112, WHITE, 2)
                self.planter(w * 0.5, w - 0.101, 3.019)
                for j in np.arange(0.166, w - 0.122, 0.142):
                    self.panel(j, 3.472, -0.329, 0.029, 1.373, INK)
                self.box(w * 0.5, -3.459, 1.019, w, 0.061, 0.055, INK, "paint")
                for x in (0.156, w - 0.156):
                    self.box(x, -3.454, -0.996, 0.071, 0.064, 2.142, INK, "paint")
            elif i not in (2, 4):
                for x in (w * 0.274, w * 0.724):
                    for j in range(4 + int(i == 9)):
                        self.casement(x, 0.827 + 2.722 * j, 1.241, 1.326)
            else:
                self.box(w * 0.75, -0.034, -0.44, 0.082, 0.122, 13.95, CHAR, "paint")
            self.angles.pop()

    def office(self):
        # Retain the chamfer on the upper accommodation. The paired lower storeys
        # return in a recessed brown brick entrance behind the green glass drum.
        r = 3.216
        cx, cy = 19.814, 4.181
        a, b = -2.783, 0.878
        drum = [
            (cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(a, b, 19)
        ]
        p = sh.Polygon(
            [
                *self.outline[:9],
                (4.298, 0),
                (4.298, 3.051),
                *drum,
                (23.985, 12.643),
                (26.216, 12.286),
            ]
        ).intersection(self.plan)
        # The chamfer clips a corner twice, leaving a 61-micron sliver
        # whose ends coincide after conversion to float32 centimetres.
        # Weld that edge on the lower wall only. Keep the soffit cut exact.
        wall = sh.remove_repeated_points(p, tolerance=0.0001)
        prism(self, wall, -1.69, 7.699, BUFF, "brick", roof=None)
        prism(self, self.plan, 7.698, 15.971, BUFF, "brick", roof=None)
        # The underside is visible from Briton Street.
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(self.plan - p)):
            self.poly(
                [
                    (*xy, 7.697)
                    for xy in sh.orient_polygons(tri).exterior.coords[:-1][::-1]
                ],
                WARM,
            )
        prism(
            self,
            self.plan.buffer(-0.644, join_style=2),
            15.971,
            18.813,
            (112, 106, 94),
            "paint",
        )
        # Two independent, gently hipped wings. The rear stair head has its own flat roof.
        from shapely.affinity import rotate

        plan = self.plan.buffer(0.166, join_style=2)
        rear = plan.intersection(sh.box(-3, 29.74, 31, 37))
        prism(self, rear, 17.995, 18.834, SLATE)
        cross = (plan - rear).intersection(sh.box(-3, -1, 31, 14.588))
        prism(
            self,
            cross,
            18.765,
            21.643,
            SLATE,
            axis=1,
            ridge=9.143,
            rise=0.294,
            roof=PITCH,
        )
        wing = rotate(plan - rear - cross, 9.112, origin=(19.026, 14.581))
        t = -math.radians(9.112)
        centre = np.array([19.026, 14.581])
        turn = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
        self.angles.append((t, *(centre - turn @ centre)))
        prism(
            self,
            wing,
            18.646,
            21.528,
            SLATE,
            axis=0,
            ridge=18.536,
            rise=0.322,
            roof=PITCH,
        )
        self.angles.pop()
        # Slender columns carry the overhanging block over the double-height lobby.
        for x, y in (
            (4.511, 0.356),
            (10.65, 0.35),
            (16.37, 0.362),
            (23.832, 2.511),
            (25.157, 8.699),
        ):
            self.lathe(
                x,
                y,
                [
                    (0.267, -0.658),
                    (0.267, 0.182),
                    (0.223, 0.19),
                    (0.223, 7.501),
                    (0.312, 7.544),
                    (0.312, 7.701),
                ],
                FACING,
                12,
            )
        for t0, t1 in pairwise(np.linspace(a, b, 19)):

            def arc(t, z, rad):
                return cx + rad * math.cos(t), cy + rad * math.sin(t), z

            for low, high, c, role in (
                (-0.415, 0.698, FACING, "paint"),
                (0.698, 3.256, TURQUOISE, "glass"),
                (3.256, 4.726, (64, 122, 112), "glass"),
                (4.726, 7.622, (49, 84, 86), "glass"),
            ):
                self.poly(
                    [
                        arc(t, z, r + 0.063)
                        for t, z in ((t0, low), (t1, low), (t1, high), (t0, high))
                    ],
                    c,
                    role,
                )
                self.poly(
                    [
                        arc(t, z, r + 0.087)
                        for t, z in (
                            (t0, high - 0.066),
                            (t1, high - 0.066),
                            (t1, high),
                            (t0, high),
                        )
                    ],
                    INK,
                    "paint",
                )
            self.poly(
                [
                    arc(t, z, r + 0.108)
                    for t, z in (
                        (t0, 0.628),
                        (t0 + 0.021, 0.628),
                        (t0 + 0.021, 7.657),
                        (t0, 7.657),
                    )
                ],
                INK,
                "paint",
            )
        self.lathe(
            20.195,
            3.628,
            [
                (2.738, 15.802),
                (2.738, 19.573),
                (2.964, 19.618),
                (2.966, 19.804),
                (0.014, 20.437),
            ],
            SLATE,
            22,
        )
        self.angles.append((0, 4.323, 3.047))
        for x in [1.083, 2.721, 4.349, 6.848, 8.291, 9.864, 11.345]:
            self.slot(x, 4.452)
            if x < 8.19:
                self.slot(x, 1.016)
        self.box(10.716, -0.129, 0.023, 3.364, 0.218, 3.486, CHAR, "paint")
        self.light(10.711, 0.114, 3.12, 3.119, 0.248, INK, 4)
        self.panel(8.407, 0.105, 1.293, 0.729, 0.687, (42, 77, 100))
        for j in range(3):
            self.box(
                10.74,
                -0.539 - j * 0.311,
                -0.498,
                3.543,
                0.786 if j == 0 else 0.308,
                0.611 - j * 0.121,
                PALE,
                "stone",
            )
        self.angles.pop()
        self.angles.append(
            (math.atan2(12.643 - drum[-1][1], 23.985 - drum[-1][0]), *drum[-1])
        )
        for x in (1.124, 2.671, 4.281):
            self.slot(x, 4.454)
            self.slot(x, 1.138)
        self.angles.pop()
        for i, ranges in (
            (
                8,
                [
                    1.23,
                    2.73,
                    5.554,
                    6.949,
                    8.341,
                    11.419,
                    12.826,
                    14.216,
                    16.984,
                    18.374,
                ],
            ),
            (9, [1.33, 3.423]),
            (
                10,
                [
                    1.586,
                    3.172,
                    5.244,
                    7.773,
                    9.353,
                    10.978,
                    18.43,
                    20.063,
                    21.656,
                    24.929,
                ],
            ),
            (0, [1.226, 3.271, 5.478]),
            (5, [2.04, 4.561, 7.471, 9.982, 12.493, 14.978]),
            (6, [1.484, 3.862, 6.258, 9.343]),
        ):
            w = self.face(i)
            for z in (7.653, 15.817):
                self.band(w, z, PALE if z < 10 else (103, 89, 78))
            self.box(w * 0.5, -0.168, 18.825, w + 0.203, 0.781, 0.178, CHAR, "paint")
            for j, x in enumerate(ranges):
                for z in (8.969, 12.953):
                    self.slot(x, z)
                if j % 3 != 1 and i != 9:
                    self.slot(x, 16.282, -0.547)
                if i not in (8, 9, 10) or i == 10 and x > 17:
                    self.slot(x, 4.48)
                    self.slot(x, 1.01)
            if i == 10:
                self.box(14.686, -0.064, 0.087, 3.833, 0.226, 18.763, CHAR, "paint")
                self.panel(14.686, 0.213, 0.279, 3.657, 18.448, NIGHT, "glass")
                for tx in np.arange(12.848, 16.484, 0.921):
                    self.panel(tx, 0.262, 0.267, 0.074, 18.448, PALE)
                for z in np.arange(0.26, 18.869, 1.546):
                    self.panel(14.686, 0.256, z, 3.67, 0.074, PALE)
                self.hedge(4.817, 4.567, 1.699)
            self.angles.pop()

    def slot(self, x, z, d=0.046):
        self.panel(x, d, z, 0.952, 1.717, (99, 85, 72))
        self.panel(x, d + 0.034, z + 0.061, 0.809, 1.578, (53, 58, 58), "glass")
        self.panel(x, d + 0.106, z - 0.021, 1.023, 0.084, PALE)

    def draw(self):
        if self.n in ("2020", "2021"):
            self.court()
        elif self.n == "1855":
            self.coopers()
        elif self.n == "1831":
            self.six()
        else:
            self.office()


def build(m, key):
    site = Briton(rows()[key], REGISTER[key])
    site.draw()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
