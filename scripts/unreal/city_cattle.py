"""Old Corn Exchange, its two low neighbours, and the adjoining Captains Place estate."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/cattle.json").read_bytes())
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


class Market(Row):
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

    def captains(self):
        red = (163, 82, 57)
        tile = (92, 77, 68)

        def top(x):
            return 2.59 + 0.553 * x

        prism(
            self,
            self.plan,
            -0.504,
            top(7),
            red,
            "brick",
            axis=0,
            ridge=7,
            rise=0.553,
            roof=tile,
        )
        # No 103 is the opposite slope and already independently modelled.
        # Close the change in level from our side of the party line.
        self.box(6.592, 4.334, 5.633, 0.117, 8.631, 0.643, (145, 80, 59), "brick")
        self.box(6.588, 4.378, 6.231, 0.182, 8.593, 0.131, (159, 135, 107), "tile")
        for x in np.arange(0.218, 6.37, 0.265):
            end = 7.798 if x < 1.86 else 8.374
            self.poly(
                [
                    (u, v, top(u) + 0.016)
                    for u, v in (
                        (x, 0.039),
                        (x + 0.024, 0.039),
                        (x + 0.024, end),
                        (x, end),
                    )
                ],
                (71, 64, 61),
                "paint",
            )
        self.face(7)
        self.box(3.903, -0.032, 2.472, 7.862, 0.195, 0.154, PALE, "paint")
        self.box(3.918, -0.139, 2.552, 7.861, 0.077, 0.109, INK, "paint")
        self.box(0.33, -0.144, -0.168, 0.072, 0.106, 2.756, CHAR, "paint")
        self.light(2.791, 0.731, 1.77, 1.47, 0.064, WHITE, 3)
        self.box(2.785, -0.151, 0.626, 1.897, 0.237, 0.112, (170, 141, 117), "stone")
        self.box(2.787, -0.026, 2.245, 1.925, 0.088, 0.126, (147, 72, 57), "brick")
        self.angles.pop()
        # The two house photos look obliquely at the offset south-west door.
        self.face(4)
        self.box(1.297, -0.067, -0.235, 1.158, 0.168, 2.521, TEAK, "paint")
        self.box(1.298, -0.143, 0.144, 1.026, 0.076, 2.046, BROWN, "paint")
        for x in (1.058, 1.532):
            self.light(x, 1.512, 0.34, 0.494, 0.202, TEAK, 1)
            self.box(x, -0.189, 0.406, 0.324, 0.042, 0.846, (89, 54, 40), "paint")
        self.box(1.303, -0.245, 1.117, 0.33, 0.053, 0.055, (175, 143, 82), "paint")
        self.box(1.744, -0.24, 1.015, 0.082, 0.084, 0.065, (157, 136, 84), "paint")
        self.angles.pop()
        self.angles.append((math.pi, 4.32, 8.619))
        self.poly(
            [
                (0.025, -1.091, 2.313),
                (4.124, -1.091, 2.313),
                (4.124, 0.717, 2.817),
                (0.025, 0.717, 2.817),
            ],
            tile,
            "tile",
        )
        self.box(2.067, -1.016, 2.166, 4.129, 0.167, 0.165, WHITE, "paint")
        for x in (0.128, 3.994):
            self.box(x, 0.141, 1.659, 0.102, 0.717, 0.092, WHITE, "paint")
            for off in [-0.041, 0.041]:
                section = [
                    (x + off, y, z)
                    for y, z in [
                        (-1.082, 2.159),
                        (-0.155, 1.572),
                        (-0.155, 1.681),
                        (-1.082, 2.268),
                    ]
                ]
                self.poly(section if off > 0 else section[::-1], WHITE, "paint")
        self.angles.pop()
        # The photographed planting sits below the one casement. Keep all
        # the court pieces on the building side of the service road.
        for x, y, r in (
            (-1.117, 4.375, 0.683),
            (-1.039, 3.633, 0.568),
            (-1.29, 5.129, 0.524),
        ):
            self.lathe(
                x,
                y,
                [(0.31, -0.108), (r, 0.584), (r * 0.814, 0.937), (0.182, 1.312)],
                (76, 93, 49),
                9,
            )
        self.pole(-2.086, 5.912, 0.058, -0.174, 0.894, INK)
        self.box(-2.086, 5.912, 0.775, 0.116, 0.122, 0.046, PALE, "paint")

    def finial(self, x):
        # Swept ends to the gable covers. Each turn is shallow and then
        # kicks out just above the spring of the roof.
        profile = [
            (-2.811, 4.026),
            (-2.638, 4.065),
            (-2.479, 4.104),
            (-2.216, 4.389),
            (0, 6.857),
            (2.218, 4.389),
            (2.478, 4.104),
            (2.638, 4.065),
            (2.813, 4.026),
        ]
        for (a, z), (b, h) in pairwise(profile):
            self.poly(
                [
                    (x + a, -0.117, z),
                    (x + b, -0.117, h),
                    (x + b, -0.117, h + 0.148),
                    (x + a, -0.117, z + 0.148),
                ],
                (178, 157, 132),
                "ashlar",
            )
            self.poly(
                [
                    (x + a, -0.117, z + 0.148),
                    (x + b, -0.117, h + 0.148),
                    (x + b, 0.117, h + 0.148),
                    (x + a, 0.117, z + 0.148),
                ],
                PALE,
                "ashlar",
            )
        self.box(x, -0.021, 6.955, 0.169, 0.264, 0.14, (165, 156, 136), "stone")

    def exchange(self):
        red = (147, 76, 58)
        slate = (73, 76, 83)
        wash = (207, 203, 192)
        # Max envelope of the long pitch and its two cross wings. The middle
        # north wall steps in according to the low returns just behind it.
        prism(
            self,
            sh.box(0.853, 3.106, 9.743, 14.134),
            -0.651,
            6.706,
            red,
            "brick",
            axis=0,
            ridge=5.52,
            rise=0.561,
            roof=slate,
        )
        for centre in (3.122, 14.104):
            lo, hi = max(0.082, centre - 2.83), min(16.826, centre + 2.83)
            prism(
                self,
                sh.box(0.172, lo, 9.825, hi),
                -0.681,
                6.792,
                red,
                "brick",
                axis=1,
                ridge=centre,
                rise=0.977,
                roof=(77, 78, 84),
            )
            self.box(4.992, centre, 6.745, 9.771, 0.144, 0.103, (125, 90, 71), "tile")
            # Rear whitewash stops below the red gables.
            self.box(0.133, (lo + hi) / 2, -0.711, 0.1, hi - lo, 4.414, wash, "paint")
            self.box(
                0.064,
                (lo + hi) / 2,
                3.668,
                0.129,
                hi - lo,
                0.109,
                (151, 137, 116),
                "ashlar",
            )
        self.box(0.825, 8.554, -0.699, 0.094, 5.435, 4.563, (206, 204, 195), "paint")
        self.box(0.732, 8.554, 3.832, 0.129, 5.45, 0.144, (88, 83, 73), "paint")
        self.box(5.524, 8.598, 6.673, 0.137, 11.017, 0.098, (135, 98, 72), "tile")
        self.angles.append((-math.pi / 2, 0.076, 16.826))
        # The workshop and butcher names are on the two cross gables in
        # the bridge photograph. These are survey-period signboards.
        for i, x in enumerate((2.722, 13.704)):
            self.finial(x)
            self.box(
                x,
                -0.079,
                5.166,
                2.031,
                0.151,
                0.692,
                WHITE if i else (215, 190, 138),
                "paint",
            )
            if i == 0:
                self.poly(
                    [
                        (x, -0.149, 4.685),
                        (x + 0.454, -0.149, 5.165),
                        (x - 0.454, -0.149, 5.165),
                    ],
                    (142, 39, 38),
                    "paint",
                )
            logo(
                self,
                "RED HOT PRESS" if i else "BUTCHERS",
                x,
                0.163,
                5.49,
                1.979,
                0.343,
                (103, 46, 39),
                None,
            )
            for dx in (-0.369, 1.046) if i == 0 else (-1.59, 0.944):
                u = x + dx
                self.light(u, 0.843, 1.403, 1.086, 0.039, PALE, 3)
                self.box(
                    u, -0.093, 0.741, 1.511, 0.208, 0.108, (176, 166, 142), "ashlar"
                )
                if i == 0:
                    for v in np.linspace(-0.592, 0.592, 10):
                        self.box(
                            u + v,
                            -0.106,
                            0.868,
                            0.025,
                            0.041,
                            1.013,
                            (145, 147, 144),
                            "paint",
                        )
                else:
                    self.panel(u, 0.089, 1.49, 1.262, 0.043, PALE)
            # Each end carries small patches of worn wash, clustering near grade.
            for t in range(41):
                u = x + self.rng.uniform(-2.421, 2.414)
                self.panel(
                    u,
                    0.014 + 0.00093 * t,
                    self.rng.uniform(0.006, 0.456),
                    self.rng.uniform(0.081, 0.471),
                    self.rng.uniform(0.043, 0.124),
                    self.rng.choice(
                        [(183, 176, 154), (195, 181, 165), (204, 199, 188)]
                    ),
                )
        for x in (5.517, 11.037):
            self.box(x, -0.046, -0.38, 0.079, 0.151, 4.436, (80, 73, 64), "paint")
            for z in (0.49, 2.239, 3.559):
                self.box(x, -0.113, z, 0.145, 0.136, 0.048, (91, 83, 74), "paint")
        self.angles.pop()
        self.angles.append((-math.pi / 2, 0.772, 16.826))
        self.box(9.613, -0.076, -0.261, 0.965, 0.166, 2.388, (144, 48, 57), "paint")
        for z in (0.32, 1.096, 1.826):
            self.box(9.607, -0.184, z, 1.203, 0.087, 0.066, CHAR, "paint")
        self.panel(6.686, 0.014, 2.643, 0.836, 0.85, (187, 177, 153))
        self.panel(10.49, 0.016, 2.526, 0.701, 0.717, (188, 181, 169))
        self.angles.pop()
        self.angles.append((math.pi / 2, 9.825, 0))
        for j, x in enumerate((3.122, 14.104)):
            self.finial(x)
            self.box(
                x,
                -0.047,
                -0.241,
                2.319,
                0.125,
                2.387,
                (127, 35, 34) if j == 0 else (207, 203, 188),
                "paint",
            )
            for v in np.linspace(-1.08, 1.086, 14):
                self.box(
                    x + v,
                    -0.103,
                    -0.166,
                    0.031,
                    0.062,
                    2.289,
                    (108, 47, 39) if not j else (157, 150, 136),
                    "paint",
                )
            for a, b in pairwise(np.linspace(0, math.pi, 19)):
                self.poly(
                    [(x, -0.108, 2.099)]
                    + [
                        (x + 1.16 * math.cos(t), -0.108, 2.099 + 0.71 * math.sin(t))
                        for t in (a, b)
                    ],
                    (61, 78, 81),
                    "glass",
                )
                self.poly(
                    [
                        (x + r * math.cos(t), -0.152, 2.099 + h * math.sin(t))
                        for t, r, h in (
                            (a, 1.16, 0.71),
                            (a, 1.356, 0.905),
                            (b, 1.356, 0.905),
                            (b, 1.16, 0.71),
                        )
                    ],
                    (171, 143, 114),
                    "ashlar",
                )
            self.box(x, -0.137, 2.047, 2.314, 0.124, 0.103, PALE, "paint")
            self.box(x, -0.117, 3.711, 1.067, 0.134, 1.418, (174, 139, 105), "ashlar")
            for n in range(-2, 3):
                u = x + n * 0.151
                z = 4.709 - abs(n) * 0.099
                self.panel(u, 0.199, 3.81, 0.022, z - 3.801, (120, 86, 57))
                self.poly(
                    [
                        (u, -0.202, z - 0.134),
                        (u + 0.062, -0.202, z),
                        (u, -0.202, z + 0.238),
                        (u - 0.062, -0.202, z),
                    ],
                    (118, 83, 56),
                    "paint",
                )
        self.angles.pop()
        for x in (2.921, 6.878):
            self.light(x, 1.049, 1.744, 1.354, -0.225, WHITE, 3)

    def narrow(self):
        clay = (157, 80, 56)
        prism(self, self.plan, -0.54, 4.319, clay, "brick", roof=(138, 139, 135))
        for i in range(4):
            length = self.face(i)
            self.box(
                length / 2,
                -0.056,
                4.177,
                length,
                0.186,
                0.197,
                (119, 117, 108),
                "stone",
            )
            self.box(
                length / 2, -0.036, -0.341, length, 0.143, 0.617, (85, 76, 70), "brick"
            )
            if i in (1, 2):
                n = 5 if i == 2 else 2
                for j in range(n):
                    x = length * (j + 0.5) / n
                    self.light(x, 3.125, 2.192, 0.748, 0.063, (139, 139, 130), 4)
                    self.box(
                        x, -0.095, 3.003, 2.383, 0.208, 0.137, (155, 134, 109), "ashlar"
                    )
            self.angles.pop()

    def store(self):
        concrete = (167, 157, 136)
        prism(
            self,
            self.plan,
            -0.432,
            3.267,
            (159, 151, 134),
            "stone",
            axis=1,
            ridge=4,
            rise=0.041,
            roof=(142, 143, 139),
        )
        for i in range(4):
            length = self.face(i)
            for j in range(9):
                self.box(
                    length / 2,
                    -0.026,
                    0.092 + 0.323 * j,
                    length,
                    0.068,
                    0.309,
                    concrete,
                    "stone",
                )
            for x in np.linspace(0.107, length - 0.113, 10 if i in (1, 3) else 4):
                self.box(
                    x, -0.05, -0.269, 0.137, 0.153, 3.457, (152, 144, 124), "stone"
                )
            self.angles.pop()
        for x in (1.87, 5.383, 6.621):
            self.light(x, 0.991, 1.039, 1.726, 0.154, CHAR, 1)
        for a, b, z in ((3.581, 4.719, 2.978), (7.823, 10.579, 2.981)):
            self.box(
                (a + b) / 2,
                -0.135,
                -0.27,
                b - a,
                0.128,
                z + 0.27,
                (66, 67, 60),
                "paint",
            )
            for x in np.arange(a + 0.083, b - 0.013, 0.143):
                self.box(
                    x, -0.203, -0.084, 0.126, 0.047, z + 0.069, (79, 81, 75), "paint"
                )
            for f in (0.388, 1.695, 2.367):
                self.box(
                    (a + b) / 2, -0.259, f, b - a - 0.11, 0.069, 0.071, CHAR, "paint"
                )
        self.box(5.431, -0.089, 3.031, 10.989, 0.243, 0.095, CHAR, "paint")
        self.box(0.367, -0.169, -0.241, 0.092, 0.129, 3.328, SLATE, "paint")
        self.face(2)
        self.light(1.834, 0.977, 1.087, 1.69, 0.157, CHAR, 1)
        self.angles.pop()
        for x in np.arange(0.083, 10.782, 0.127):
            self.poly(
                [
                    (u, v, 3.116 + 0.041 * v)
                    for u, v in [
                        (x, -0.174),
                        (x + 0.039, -0.174),
                        (x + 0.039, 3.674),
                        (x, 3.674),
                    ]
                ],
                (130, 130, 130),
                "paint",
            )
        for j, x in enumerate((1.236, 2.728)):
            colour = PALE if j else (66, 128, 65)
            self.box(x, -0.855, 0.139, 1.253, 0.896, 1.109, colour, "paint")
            self.box(
                x,
                -0.842,
                1.221,
                1.339,
                0.985,
                0.157,
                (64, 73, 66) if j else (75, 119, 64),
                "paint",
            )
            for d in (-0.52, 0.52):
                self.box(x + d, -1.099, -0.141, 0.118, 0.204, 0.323, INK, "paint")
            self.panel(x, 1.321, 0.753, 0.639, 0.239, (92, 121, 87) if j else PALE)


def build(m, key):
    site = Market(rows()[key], REGISTER[key])
    {
        "1822": site.captains,
        "2223": site.exchange,
        "2247": site.narrow,
        "2248": site.store,
    }[REGISTER[key]["unit"]]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)


def blockers():
    obstacles = []
    for key, spec in REGISTER.items():
        if spec["unit"] == "1822":
            points = [
                (-2.086, 5.912, 0.32),
                (-1.117, 4.375, 0.683),
                (-1.039, 3.633, 0.568),
                (-1.29, 5.129, 0.524),
            ]
        elif spec["unit"] == "2248":
            points = [
                (x + dx, -0.855, 0.52) for x in (1.236, 2.728) for dx in (-0.31, 0.31)
            ]
        else:
            continue
        m = Market(rows()[key], spec)
        a, b = m.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        v = np.array([-u[1], u[0]])
        obstacles.extend([(*(a + u * x + v * y), r) for x, y, r in points])
    return obstacles
