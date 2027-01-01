"""Eastern Docks. Site-specific silhouettes and two photographed street or berth elevations."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_bryanston import REPORT
from city_eaststreet import PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/eastdock.json").read_bytes())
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


class Dock(Row):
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

    def kiosk(self):
        blue = (40, 54, 108)
        base = (170, 171, 164)
        yellow = (234, 158, 43)
        # Small footprint on the centre island. The plinth precedes the booth.
        prism(self, self.plan, -0.492, 0.398, base, "stone", roof=(160, 158, 149))
        self.box(1.361, 4.54, 0.369, 2.465, 6.881, 2.573, (215, 216, 212), "paint")
        self.box(1.359, 4.483, 2.898, 2.668, 7.021, 0.19, blue, "paint")
        self.box(1.361, 4.467, 3.071, 2.708, 7.041, 0.058, (185, 185, 186), "paint")
        self.box(1.361, 1.154, 2.449, 2.503, 0.24, 0.289, (126, 131, 144), "paint")
        self.light(1.359, 1.318, 2.268, 1.111, -1.051, blue, 3)
        self.box(1.365, 1.043, 1.279, 2.43, 0.204, 0.086, blue, "paint")
        self.box(1.361, 1.052, 0.558, 2.331, 0.198, 0.675, (202, 206, 209), "paint")
        self.box(1.367, 0.927, 0.799, 1.015, 0.074, 0.194, (166, 72, 69), "paint")
        for z in [0.69, 1.097]:
            self.box(1.361, 0.925, z, 1.836, 0.08, 0.049, (101, 97, 92), "paint")
        for x in (0.191, 2.533):
            self.box(x, 1.097, 0.402, 0.094, 0.14, 2.588, blue, "paint")
            self.box(x, 0.61, 0.383, 0.24, 0.223, 0.759, yellow, "paint")
            self.box(x, 0.625, 1.069, 0.311, 0.133, 0.289, WHITE, "paint")
            self.box(x, 0.552, 1.082, 0.27, 0.038, 0.254, (37, 101, 168), "paint")
            self.poly(
                [
                    (x - 0.072, 0.526, 1.155),
                    (x + 0.064, 0.526, 1.207),
                    (x - 0.072, 0.526, 1.281),
                ],
                PALE,
                "paint",
            )
        for x in (0.462, 2.266):
            self.box(x, 0.775, 2.753, 0.078, 0.101, 1.031, SLATE, "paint")
        self.box(1.365, 0.693, 2.83, 2.132, 0.182, 1.215, (213, 214, 208), "paint")
        self.box(1.36, 0.575, 2.974, 1.995, 0.068, 0.844, (42, 38, 44), "paint")
        logo(self, "ABP", 0.625, -0.605, 3.927, 0.61, 0.141, blue, None)
        logo(self, "DOCK GATE 4", 1.87, -0.605, 3.927, 1.034, 0.11, blue, None)
        logo(self, "WELCOME TO ABP", 1.361, -0.537, 3.542, 1.97, 0.144, WHITE, None)
        logo(self, "SOUTHAMPTON", 1.361, -0.537, 3.243, 1.761, 0.155, WHITE, None)
        for i in (0, 2):
            self.face(i)
            for t in (2.016, 4.025, 6.406):
                self.light(t, 1.371, 1.585, 1.051, -0.114, blue, 2)
            self.box(4.427, 0.103, 1.273, 6.858, 0.103, 0.061, blue, "paint")
            self.box(4.529, 0.111, 0.521, 6.751, 0.088, 0.076, SLATE, "paint")
            self.angles.pop()

    def wedge(self):
        # A least-squares fit across the main slab excludes the high passage.
        # x increases north along the quay. Keep the road-side corner tapered.
        light = (182, 188, 193)
        zinc = (149, 157, 161)

        def roof(x):
            return 3.8 + 0.1037 * x

        prism(
            self,
            self.plan,
            -0.432,
            roof(27),
            zinc,
            "paint",
            axis=0,
            ridge=27,
            rise=0.1037,
            roof=light,
        )
        for i, (a, b) in enumerate(pairwise(self.outline)):
            length = self.face(i)

            def height(x, a=a, b=b, length=length):
                return roof(a[0] + (b[0] - a[0]) * x / length)

            self.box(
                length / 2,
                -0.025,
                -0.211,
                length,
                0.05,
                0.461,
                (114, 113, 109),
                "stone",
            )
            for step in np.linspace(0.106, length - 0.106, round(length / 0.41)):
                self.box(
                    step,
                    -0.021,
                    0.173,
                    0.053,
                    0.054,
                    height(step) - 0.19,
                    (158, 165, 169),
                    "paint",
                )
            for z, d, h, col in (
                (-0.183, 0.069, 0.198, (136, 146, 150)),
                (-0.025, 0.082, 0.065, light),
            ):
                self.poly(
                    [
                        (x, -d, height(x) + dz)
                        for x, dz in [(0, z), (length, z), (length, z + h), (0, z + h)]
                    ],
                    col,
                    "paint",
                )
            for j in range(2 if i in (1, 2) else 4):
                step = 0.199 + (length - 0.398) * j / (1 if i in (1, 2) else 3)
                self.box(
                    step,
                    -0.084,
                    0.097,
                    0.107,
                    0.098,
                    height(step) - 0.189,
                    (129, 135, 141),
                    "paint",
                )
            self.angles.pop()
        for x in np.arange(1.07, 26.16, 0.729):
            extent = min(28.99, x * 29.03 / 16.51 - 0.14)
            self.poly(
                [
                    (u, v, roof(u) + 0.024)
                    for u, v in [
                        (x, 0),
                        (x + 0.031, 0),
                        (x + 0.031, extent),
                        (x, extent),
                    ]
                ],
                (156, 165, 171),
                "paint",
            )
        for y in (9.675, 19.356):
            a = y * 16.51 / 29.03 + 0.111
            self.poly(
                [
                    (u, v, roof(u) + 0.031)
                    for u, v in [(a, y), (26.47, y), (26.47, y + 0.041), (a, y + 0.041)]
                ],
                (118, 126, 131),
                "paint",
            )
        # Compare the high, rounded strip at the foreground of Geograph
        # 6299254. Only its surveyed segment within the plan is modelled.
        self.box(20.099, 1.79, 4.704, 12.84, 3.466, 2.89, (148, 156, 162), "paint")
        strip = [
            (1.791 + 1.789 * math.cos(a), 7.489 + 1.378 * math.sin(a))
            for a in np.linspace(0, math.pi, 21)
        ]
        for (y, z), (v, w) in pairwise(strip):
            self.poly(
                [(13.561, v, w), (26.58, v, w), (26.58, y, z), (13.561, y, z)],
                light,
                "paint",
            )
            for x, n in ((13.554, -1), (26.586, 1)):
                panel = [(x, 1.79, 7.471), (x, y, z), (x, v, w)]
                self.poly(panel[::n], (135, 143, 148), "paint")
        for x in np.linspace(13.851, 26.38, 17):
            self.box(x, 0.039, 5.866, 0.061, 0.066, 1.629, (124, 132, 143), "paint")
        self.angles.append((-math.pi / 2, 13.679, 3.51))
        self.light(1.631, 6.375, 1.03, 1.327, 0.053, PALE, 1)
        self.angles.pop()

    def shelter(self):
        # The older 1 m grid resolves a ridge across the shorter dimension.
        fabric = (223, 222, 216)
        prism(
            self,
            self.plan,
            -0.41,
            4.079,
            (201, 202, 195),
            "paint",
            axis=0,
            ridge=6.14,
            rise=0.255,
            roof=fabric,
        )
        for i in range(4):
            length = self.face(i)
            for x in np.linspace(0.061, length - 0.061, 5 if i in (0, 2) else 7):
                self.box(
                    x, -0.031, -0.24, 0.058, 0.073, 2.772, (161, 166, 165), "paint"
                )
            self.box(length / 2, -0.048, 2.446, length, 0.107, 0.092, WHITE, "paint")
            self.box(
                length / 2, -0.034, 0.147, length, 0.07, 0.135, (155, 156, 152), "paint"
            )
            self.angles.pop()
        self.box(6.142, -0.062, -0.101, 5.875, 0.138, 2.491, (105, 107, 106), "paint")
        for x in (4.699, 7.591):
            self.box(x, -0.092, -0.171, 2.839, 0.124, 2.467, (202, 201, 191), "paint")
        self.box(6.132, -0.121, 2.263, 6.047, 0.164, 0.235, PALE, "paint")

    def office(self):
        steel = (138, 147, 153)
        edge = (64, 70, 76)
        prism(
            self, self.plan, -0.356, 3.372, (183, 188, 188), "paint", roof=(65, 69, 73)
        )
        for i in range(4):
            length = self.face(i)
            for x in np.linspace(0.054, length - 0.054, round(length / 1.213) + 1):
                self.box(x, -0.019, -0.269, 0.053, 0.058, 3.542, steel, "paint")
            self.box(length / 2, -0.04, 3.198, length, 0.128, 0.206, edge, "paint")
            self.box(length / 2, -0.032, -0.248, length, 0.082, 0.601, edge, "paint")
            for j in range(6 if i in (0, 2) else 3):
                x = length * (j + 0.5) / (6 if i in (0, 2) else 3)
                if i == 2 and j == 2:
                    self.box(x, -0.069, 0.151, 1.327, 0.149, 2.452, edge, "paint")
                    self.box(x, -0.125, 0.165, 1.143, 0.083, 2.333, steel, "paint")
                    self.light(x, 1.435, 0.8, 0.916, 0.178, edge, 1)
                    self.box(
                        x, -0.201, 0.027, 1.31, 0.344, 0.191, (133, 129, 122), "stone"
                    )
                else:
                    self.light(x, 1.243, 1.576, 1.214, 0.067, PALE, 2)
            self.angles.pop()

    def railway(self):
        metal = (174, 178, 181)
        prism(
            self,
            self.plan,
            -0.51,
            6.439,
            metal,
            "paint",
            axis=1,
            ridge=4.956,
            rise=0.17,
            roof=(199, 201, 201),
        )
        for i in range(4):
            length = self.face(i)
            for x in np.linspace(0.047, length - 0.047, round(length / 0.276)):
                self.box(
                    x, -0.021, 0.445, 0.053, 0.054, 5.136, (159, 163, 168), "paint"
                )
            self.box(length / 2, -0.048, 5.481, length, 0.126, 0.132, SLATE, "paint")
            self.box(
                length / 2,
                -0.042,
                -0.259,
                length,
                0.091,
                0.829,
                (139, 142, 146),
                "stone",
            )
            self.angles.pop()
        self.box(3.383, -0.073, -0.211, 4.715, 0.189, 4.829, (74, 82, 91), "paint")
        for j in range(24):
            self.box(
                3.383,
                -0.162,
                0.091 + 0.179 * j,
                4.433,
                0.078,
                0.172,
                (116, 125, 132),
                "paint",
            )
        self.box(6.93, -0.091, -0.242, 1.072, 0.144, 2.651, SLATE, "paint")
        self.box(6.934, -0.154, 0.091, 0.938, 0.059, 2.216, (75, 85, 94), "paint")
        self.box(3.384, -0.148, 4.476, 4.853, 0.194, 0.342, (141, 153, 164), "paint")

    def apron(self):
        prism(
            self,
            self.plan,
            -0.363,
            0.116,
            (115, 114, 103),
            "stone",
            roof=(145, 144, 141),
        )
        self.box(4.577, 4.199, 0.074, 7.926, 8.255, 3.421, (100, 107, 109), "paint")
        self.box(4.574, 4.219, 3.328, 8.151, 8.397, 0.226, (52, 57, 59), "paint")
        for a, x, y in (
            (0, 0.611, 0.071),
            (math.pi / 2, 8.54, 0.072),
            (math.pi, 8.54, 8.325),
            (-math.pi / 2, 0.611, 8.325),
        ):
            self.angles.append((a, x, y))
            for k in np.linspace(0.068, 7.858, 14):
                self.box(k, -0.027, 0.129, 0.047, 0.081, 3.26, (119, 125, 128), "paint")
            self.box(3.963, -0.045, 0.102, 7.926, 0.114, 0.222, (76, 81, 85), "paint")
            self.angles.pop()
        self.box(3.471, -0.018, 0.126, 2.663, 0.203, 2.453, (72, 77, 79), "paint")
        for x in (2.825, 4.12):
            self.box(x, -0.106, 0.18, 1.25, 0.063, 2.279, (99, 109, 112), "paint")
            self.box(x, -0.136, 1.729, 1.039, 0.078, 0.518, (57, 61, 65), "paint")
            for j in range(5):
                self.box(
                    x,
                    -0.175,
                    1.763 + 0.094 * j,
                    0.999,
                    0.063,
                    0.052,
                    (114, 118, 119),
                    "paint",
                )


def build(m, key):
    spec = REGISTER[key]
    site = Dock(rows()[key], spec)
    {
        "1272": site.kiosk,
        "80": site.wedge,
        "58": site.shelter,
        "463": site.railway,
        "372": site.office,
        "1290": site.apron,
    }[spec["unit"]]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
