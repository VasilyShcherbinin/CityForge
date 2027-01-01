"""Mandela Way. Follow individually surveyed rooflines around the three courts.
Numbers are study labels inferred from UPRNs, checked against archived pins.
Unidentified members of a row remain plan-only in the evidence register.
"""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import DARK, FRAME, IVORY, REPORT, SLATE, TILES, WHITE
from city_waverley import Terrace
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/mandela.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BRICK = (167, 80, 53)
BELT = (163, 148, 138)


@cache
def rows():
    v = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


class Court(Terrace):
    def garage(self, x, y, w, z, c):
        b = self.box
        b(x, y - 0.047, z - 0.102, w + 0.143, 0.123, 2.271, DARK)
        for i in range(11):
            b(x + (i - 5) * w / 11, y - 0.139, z, w / 11 - 0.008, 0.085, 2.064, c)
        b(x, y - 0.211, z + 0.86, 0.24, 0.049, 0.057, DARK)

    def studs(self, x, y, z, w, h):
        self.box(x, y - 0.041, z, w, 0.088, h, IVORY)
        for t in np.linspace(x - w / 2 + 0.046, x + w / 2 - 0.046, 1 + int(w / 0.523)):
            self.box(t, y - 0.105, z, 0.071, 0.072, h, DARK)
        self.box(x, y - 0.084, z, w, 0.146, 0.094, DARK)

    def shed(self, x, w, z):
        for i in range(6):
            self.box(
                x, -1.082 + i * 0.199, z + i * 0.063, w, 0.207, 0.082, TILES, "tile"
            )
        self.box(x, -1.193, z - 0.108, w, 0.078, 0.122, DARK)

    def paved(self, x, w, d):
        for i in range(round(d / 0.426)):
            y = -0.21 - 0.426 * i
            self.box(
                x,
                y,
                self.surface(x, y) - 0.261,
                w,
                0.427,
                0.302,
                (155, 145, 132),
                "stone",
            )

    def reception(self, n):
        """Three neighbouring doors and their garden side in the No.16 gallery."""
        from port_harbour import opening

        b, z, w = self.box, self.base, self.width
        prism(
            self,
            self.shape,
            -1.59,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        self.court(n)
        pink = (181, 48, 103)
        pole = WHITE if n == 16 else DARK
        b(0, -0.138, self.eave - 0.118, w, 0.205, 0.119, pole)
        b(-w / 2 + 0.071, -0.202, z - 0.267, 0.082, 0.098, self.eave - z + 0.237, pole)
        x = w / 2 - 1.483
        for side in (-1, 1):
            b(x + side * 0.897, -1.134, z - 0.25, 0.068, 0.071, 2.41, pole)
        b(x, -1.225, z + 2.075, 2.124, 0.109, 0.097, pole)
        if n == 16:
            b(x, -0.233, z + 1.287, 0.411, 0.088, 0.817, (54, 67, 62), "glass")
            for h in (0.284, 1.493):
                b(x + 0.983, -0.233, z + h, 0.573, 0.183, 0.723, pink)
            b(x + 0.446, -0.247, z + 1.436, 0.408, 0.136, 0.291, pink)
            b(x + 0.446, -0.341, z + 1.702, 0.472, 0.233, 0.062, pink)
            base = self.surface(x, -3.38)
            for a in np.linspace(x - 0.66, x + 0.541, 12):
                b(
                    a,
                    -3.393,
                    base - 0.039,
                    0.027,
                    0.032,
                    0.757 - 0.198 * (a - x) ** 2,
                    pink,
                )
            for h in (0.119, 0.619):
                b(x - 0.069, -3.384, base + h, 1.267, 0.043, 0.039, pink)
            for a, c in ((-1.89, DARK), (-0.411, (170, 85, 51))):
                b(a, -3.347, base + 0.974, 0.942, 0.212, 0.238, c)
                for j in range(7):
                    b(
                        a + (j - 3) * 0.115,
                        -3.356,
                        base + 1.198,
                        0.142,
                        0.22,
                        0.104 + 0.112 * (j % 3),
                        (65 + 9 * j, 95 + 4 * j, 43),
                    )
        else:
            self.dish(2.228 if n == 15 else -2.18, z + 3.627)
        # West end of the garden photo is No.17. Coordinates reverse here.
        self.angles.append((np.pi, 0, self.q[:, 1].max()))
        for h in (2.085, 3.023):
            b(0, -0.031, z + h, w, 0.118, 0.217, BELT, "brick")
        b(0, -0.113, self.eave - 0.142, w, 0.245, 0.147, pole)
        for u in (-1.157, 1.093):
            opening(
                self, u, 0.177, z + 3.36, 1.193, 1.117, 1 if n == 16 else 2, 1, WHITE
            )
            b(u, -0.176, z + 3.214, 1.261, 0.191, 0.126, (95, 64, 57), "brick")
        if n == 16:
            self.door = DARK
            self.entry(0.175, 0, 0.958, z, False, drain=False, label=False)
            self.light(-0.855, 0.138, z + 1.153, 0.999, 0.991, 1)
            self.light(1.647, 0.129, z + 0.812, 1.135, 1.302)
            b(0.174, -0.249, z + 0.312, 0.443, 0.089, 0.423, WHITE)
            b(0.174, -0.313, z + 0.357, 0.345, 0.064, 0.328, DARK)
            b(0.679, -0.172, z, 0.044, 0.14, 2.118, pink)
        else:
            self.light(-1.154, 0.151, z + 0.926, 1.952, 1.124)
            opening(self, 1.064, 0.166, z + 0.03, 1.394, 2.054, 2, 1, WHITE)
        hood, span = {15: (-0.766, 3.251), 16: (-0.38, 2.602), 17: (-1.179, 2.711)}[n]
        self.shed(hood, span, z + 2.233)
        for side in (-1, 1):
            a = hood + side * (span / 2 - 0.171)
            for j in range(6):
                b(
                    a,
                    -0.126 - 0.114 * j,
                    z + 1.728 + 0.08 * j,
                    0.081,
                    0.147,
                    0.129,
                    DARK,
                )
        self.angles.pop()

    def dish(self, x, z):
        for i in range(16):
            a, c = np.pi * i / 8, np.pi * (i + 1) / 8
            self.poly(
                [
                    (x, -0.339, z),
                    (x + 0.317 * np.cos(a), -0.414, z + 0.347 * np.sin(a)),
                    (x + 0.317 * np.cos(c), -0.414, z + 0.347 * np.sin(c)),
                ],
                (67, 69, 78),
                "paint",
            )
        self.box(x, -0.191, z - 0.146, 0.069, 0.41, 0.082, DARK)

    def approach(self, n):
        """Parallel gables beyond the turning circle at number 5."""
        r = self.details
        x, depth = r["garage_axis"], r["garage_depth"]
        b, z, w = self.box, self.base, self.width
        self.envelope()
        if n >= 57:
            self.studs(0, 0, z + 3.007, w, self.eave - z - 3.007)
        else:
            b(0, -0.051, z + 3.018, w, 0.136, 0.237, BELT, "brick")
            self.dish(-2.196 if n == 55 else -0.621, z + 2.869)
        b(0, -0.059, z + 2.181, w, 0.145, 0.206, BELT, "brick")
        self.light(-1.138, 0.162, z + 3.386, 1.216, 1.172)
        self.light(1.276, 0.169, z + 3.391, 0.572, 1.106, 1)
        self.light(-1.394, 0.083, z + 0.771, 1.228, 1.281)
        self.entry(-0.063, 0, 1.049, z, False, drain=False, label=False)
        self.paved(-0.163, 1.245, depth + 0.394)
        # A separately pitched garage on each plot, not one long outbuilding.
        base = self.surface(x, -depth) + 0.047
        prism(
            self,
            sh.box(x - 1.382, -depth, x + 1.382, 0.025),
            min(z, base) - 0.73,
            base + 3.091,
            BRICK,
            "brick",
            0,
            x,
            0.554,
            TILES,
        )
        self.garage(x, -depth, 2.163, base, WHITE)
        b(x, -depth - 0.192, base + 2.21, 2.846, 0.127, 0.129, DARK)
        self.poly(
            [
                (x - 1.352, -depth - 0.069, base + 2.289),
                (x + 1.353, -depth - 0.069, base + 2.289),
                (x, -depth - 0.069, base + 3.016),
            ],
            IVORY,
            "paint",
        )
        b(x, -depth - 0.118, base + 2.257, 0.079, 0.128, 0.799, DARK)
        for side in (-1, 1):
            for j in range(18):
                b(
                    x + side * (j + 0.5) * 0.077,
                    -depth - 0.116,
                    base + 3.039 - 0.0427 * j,
                    0.09,
                    0.193,
                    0.118,
                    DARK,
                )
        b(
            -w * 0.5 + 0.088,
            -0.143,
            z - 0.337,
            0.076,
            0.122,
            self.eave - z + 0.281,
            DARK,
        )

    def court(self, n):
        b = self.box
        z, w, t = self.base, self.width, self.side
        door = t * (w / 2 - 1.047)
        if n == 14:
            # The image at 13 shows the sash of 14 beside its glazed sidelight.
            door = w / 2 - 1.047
            t = 1
        light = -t * 1.018
        studs = n in (6, 7, 8, 9, 39, 40, 41)
        b(0, -0.03, z + 2.488, w, 0.109, 0.254, BELT, "brick")
        if studs:
            self.studs(0, 0, z + 3.024, w, self.eave - z - 3.024)
        elif n in (5, 10, 13, 14, 15, 16, 17):
            b(0, -0.034, z + 3.129, w, 0.102, 0.271, BELT, "brick")
        if 14 <= n <= 17:
            # On this row the grey second course runs under the first
            # floor. The opening heads rise slightly within the lower belt.
            door -= 0.436
            b(door + 0.947, -0.071, z + 0.329, 0.615, 0.181, 0.762, (110, 89, 75))
            b(door + 0.947, -0.071, z + 1.523, 0.631, 0.181, 0.749, (104, 86, 73))
            b(door + 0.947, -0.171, z + 1.536, 0.041, 0.069, 0.735, DARK)
            b(door - 0.796, -0.996, z - 0.261, 0.072, 0.087, 2.483, FRAME)
            b(light, -0.207, z + 0.677, 1.414, 0.295, 0.088, (104, 67, 58), "brick")
            for j in range(12):
                t = (j - 5.5) * 0.123
                b(
                    light + t,
                    -0.101,
                    z + 2.192 - 0.132 * t * t,
                    0.118,
                    0.206,
                    0.108,
                    BELT,
                    "brick",
                )
        self.light(light, 0.169, z + 3.394, 1.451, 1.119)
        self.light(door, 0.171, z + 3.392, 0.726, 1.12, 1)
        self.light(light, 0.078, z + 0.774, 1.287, 1.296)
        if n == 13:
            self.door = (63, 69, 77)
            door -= 0.326
            self.entry(door, 0, 1.049, z, False)
            self.light(door + 0.821, 0.076, z + 0.254, 0.529, 1.679, 1)
        else:
            self.entry(door, 0, 1.063, z, False, drain=n not in (6, 15, 16, 17))
        b(-w / 2 + 0.07, -0.136, z - 0.282, 0.077, 0.106, self.eave - z + 0.19, DARK)
        if 39 <= n <= 41:
            x = door - 0.204 * t
            depth = 5.75
            self.paved(light, 1.561, depth + 0.6)
            prism(
                self,
                sh.box(x - 1.32, -depth, x + 1.32, 0.01),
                z - 0.528,
                z + 3.189,
                BRICK,
                "brick",
                0,
                x,
                0.554,
                TILES,
            )
            b(x, -depth - 0.095, z + 2.243, 2.713, 0.143, 0.118, DARK)
            self.poly(
                [
                    (x - 1.283, -depth - 0.026, z + 2.329),
                    (x + 1.283, -depth - 0.026, z + 2.329),
                    (x, -depth - 0.026, z + 3.119),
                ],
                IVORY,
                "paint",
            )
            b(x, -depth - 0.082, z + 2.273, 0.086, 0.098, 0.874, DARK)
            if n in (40, 41):
                self.garage(x, -depth, 2.148, z, (56, 99, 148) if n == 40 else WHITE)
            else:
                self.light(x, depth + 0.063, z + 0.09, 2.137, 1.984, 4)
                b(x, -depth - 0.221, z + 0.025, 0.076, 0.073, 2.074, WHITE)
                if n == 39:
                    for y in (-4.71, -1.034):
                        for size, off, color, role in [
                            (0.433, 1.339, WHITE, "paint"),
                            (0.305, 1.352, (57, 73, 81), "glass"),
                        ]:
                            self.poly(
                                [
                                    (x + off, y + i * size, z + 1.871 + j * size)
                                    for i, j in [(1, 0), (0, 1), (-1, 0), (0, -1)]
                                ],
                                color,
                                role,
                            )
            return
        if n == 6:
            # The existing elevation in 20/00873/FUL has a long fascia
            # and entrance to the left of the ground floor light.
            self.shed(0, w - 0.093, z + 2.336)
            self.light(door + 0.655, 0.183, z + 0.412, 0.327, 1.466, 1)
            self.angles.append((np.pi, 0, self.q[:, 1].max()))
            self.shed(0, w - 0.116, z + 2.28)
            self.angles.pop()
        else:
            self.shed(door + (0.258 if n == 13 else 0), 2.046, z + 2.143)
        if n == 9:
            for i in range(5):
                b(
                    light,
                    -0.661 + i * 0.156,
                    z + 2.158 + 0.072 * i,
                    1.839,
                    0.193,
                    0.097,
                    TILES,
                    "tile",
                )
            b(light, -0.813, z + 2.075, 1.894, 0.077, 0.118, DARK)
            b(0.081, -2.812, z - 0.257, 0.592, 0.608, 1.036, (57, 83, 51))
            b(0.081, -2.812, z + 0.743, 0.666, 0.639, 0.121, (49, 66, 37))
        if n in (7, 9):
            for side in (-1, 1):
                b(door + side * 0.938, -0.48, z, 0.109, 1.087, 2.153, WHITE)
            self.light(door, 1.024, z + 0.054, 1.819, 2.008)
        elif n in (8, 10, 11):
            b(door + t * 0.918, -1.061, z - 0.181, 0.079, 0.076, 2.359, DARK)
        self.paved(door, 1.225, 3.58)
        end = -3.37
        z0 = self.surface(-t, end)
        setback = 0.326 if 14 <= n <= 17 else 0
        b(
            (-0.767 - setback) * t,
            end,
            z0 - 0.296,
            w - 1.538 - 2 * setback,
            0.212,
            1.224,
            BRICK,
            "brick",
        )
        b(
            (-0.767 - setback) * t,
            end,
            z0 + 0.917,
            w - 1.502 - 2 * setback,
            0.254,
            0.065,
            (112, 68, 51),
            "brick",
        )
        b(
            -t * (w / 2 - 0.133),
            end / 2,
            z0 - 0.373,
            0.212,
            3.334,
            1.275,
            BRICK,
            "brick",
        )
        if n in (7, 8):
            x = -1.505 * t
            b(x, -3.828, z0 - 0.334, 0.06, 0.062, 3.487, DARK)
            b(x, -3.891, z0 + 2.737, 0.468, 0.044, 0.369, WHITE)
            b(x - 0.124, -3.915, z0 + 2.89, 0.137, 0.027, 0.141, (38, 77, 124))
            for i in range(3):
                b(x, -3.915, z0 + 2.779 + i * 0.038, 0.311, 0.023, 0.012, DARK)

    def outer(self):
        """Address 38. The approach from the grass has its own doors and fenestration."""
        b = self.box
        z = self.base
        self.angles.append((np.pi, 0, self.q[:, 1].max()))
        self.studs(-2.849, -0.122, z + 2.853, 2.331, 2.469)
        self.studs(3.298, -0.123, z + 2.861, 1.443, 2.774)
        for x in (-2.771, 1.142):
            b(x, -0.129, z - 0.122, 1.358, 0.287, 2.232, FRAME)
            b(x, -0.314, z + 0.017, 1.238, 0.157, 2.081, WHITE)
            b(x, -0.437, z + 1.163, 0.817, 0.099, 0.863, (54, 70, 72), "glass")
            for side in (-1, 1):
                b(x + side * 0.471, -0.501, z + 0.145, 0.157, 0.062, 1.831, IVORY)
            for j in range(14):
                a = j * np.pi / 14
                c = (j + 1) * np.pi / 14
                self.poly(
                    [
                        (x + r * np.cos(t), -0.514, z + 1.979 + 0.648 * r * np.sin(t))
                        for r, t in ((0.662, a), (0.771, a), (0.771, c), (0.662, c))
                    ],
                    IVORY,
                    "paint",
                )
            b(x, -0.454, z + 2.026, 0.752, 0.059, 0.041, IVORY)
        b(1.414, -0.326, z + 2.53, 2.266, 0.731, 2.612, WHITE)
        b(1.414, -0.412, z + 2.399, 2.353, 0.935, 0.134, DARK)
        self.light(1.412, 0.723, z + 2.683, 2.032, 2.304, 2)
        for size, y, color in [(0.649, -0.158, BELT), (0.414, -0.178, BRICK)]:
            self.poly(
                [
                    (-0.756 + i * size, y, z + 3.851 + j * size * 0.746)
                    for i, j in [(1, 0), (0, 1), (-1, 0), (0, -1)]
                ],
                color,
                "brick",
            )
        for x in (-1.641, 2.611):
            b(x, -0.175, z + 0.172, 0.091, 0.12, 4.988, DARK)

        # Continue the main roof out to the line of the upper projection.
        def sweep(y):
            return self.high - self.pitch * (self.q[:, 1].max() - y - self.peak)

        for a, t in zip(
            np.linspace(-1.179, 2.438, 17)[:-1], np.linspace(-1.179, 2.438, 17)[1:]
        ):
            self.poly(
                [
                    (x, y, sweep(y) + 0.035)
                    for x, y in ((-4.077, a), (4.07, a), (4.07, t), (-4.077, t))
                ],
                (113, 71, 55),
                "tile",
            )
            b(-0.005, a, sweep(a) - 0.005, 8.149, 0.062, 0.086, (90, 56, 41), "tile")
        b(0, -1.162, sweep(-1.179) - 0.145, 8.163, 0.113, 0.186, DARK)
        for x, width, y, depth in [
            (-0.748, 1.692, 0.101, 0.516),
            (1.431, 0.767, 1.276, 0.72),
        ]:
            for w, h, col, role in (
                (width + 0.116, 0.154, IVORY, "paint"),
                (width, 0.197, (55, 73, 81), "glass"),
            ):
                self.poly(
                    [
                        (
                            x + u,
                            -0.064 + v,
                            self.high
                            - self.pitch * (self.q[:, 1].max() + 0.064 - v - self.peak)
                            + h,
                        )
                        for u, v in [
                            (-w / 2, y),
                            (w / 2, y),
                            (w / 2, y + depth),
                            (-w / 2, y + depth),
                        ]
                    ],
                    col,
                    role,
                )
        for x in np.linspace(-1.536, 0.006, 9):
            b(x, -0.937, z - 0.306, 0.139, 0.119, 1.397, (116, 72, 56))
        for h in (0.184, 0.837):
            b(-0.752, -0.834, z + h, 1.614, 0.116, 0.11, (98, 67, 51))
        self.angles.pop()

    def bungalow(self):
        b = self.box
        z = self.base
        self.entry(0.634, 0, 1.066, z, False)
        self.light(-1.294, 0.064, z + 0.756, 0.781, 1.324, 1)
        b(-0.422, -0.099, z - 0.226, 0.099, 0.133, 3.432, DARK)
        b(1.641, -0.123, z + 0.239, 0.596, 0.226, 0.797, IVORY)
        b(1.527, -0.15, z + 1.263, 0.296, 0.283, 0.411, DARK)
        b(1.527, -0.299, z + 1.613, 0.34, 0.083, 0.065, (41, 41, 43))
        for i in range(9):
            d = 1.529 - i * 0.183
            b(0.781, -d, z + 2.261 + i * 0.139, 2.698, 0.221, 0.171, SLATE, "tile")
        b(0.781, -1.642, z + 2.174, 2.73, 0.109, 0.131, DARK)
        self.lathe(
            0.638,
            -0.047,
            [(0.677, -0.199), (0.677, z + 0.039), (0.02, z + 0.051)],
            (102, 98, 91),
            16,
        )
        for w, h, c, role in [
            (0.867, 0.136, WHITE, "paint"),
            (0.756, 0.166, (57, 73, 84), "glass"),
        ]:
            self.poly(
                [
                    (0.678 + x, y, self.eave + y * self.pitch + h)
                    for x, y in [
                        (-w / 2, 0.931),
                        (w / 2, 0.931),
                        (w / 2, 1.766),
                        (-w / 2, 1.766),
                    ]
                ],
                c,
                role,
            )
        self.paved(0.741, 2.471, 4.11)
        for i in range(8):
            y = -0.287 - i * 0.467
            b(
                -1.367,
                y,
                self.surface(-1.367, y) - 0.184,
                1.593,
                0.479,
                0.244,
                (101, 87, 76),
            )
        b(self.width / 2 - 0.12, -2.341, z - 0.415, 0.184, 4.542, 1.169, BRICK, "brick")

    def stepped(self, n):
        # Nos 26 and 27 face the same court from a different alignment.
        # The last house reverses the tower and uses a glazed garage leaf.
        from port_harbour import opening

        z, b = self.base, self.box
        self.high, self.pitch, self.peak = {
            26: (9.069, 0.904, 2.297),
            27: (9.13, 0.956, 3.478),
            31: (9.211, 0.952, 2.814),
            32: (9.081, 0.951, 2.847),
        }[n]
        self.eave = self.high - self.peak * self.pitch
        self.envelope()
        centre = -1.537 if n == 27 else 0.096
        sign = -1 if n == 27 else 1
        tower = centre + sign * 2.369
        window = centre - sign * 2.112
        self.paved(centre, 1.34, 5.918)
        self.paved(tower, 2.334, 5.896)
        if n == 27:
            b(tower, 0.617, z - 0.923, 2.5, 1.598, 7.861, BRICK, "brick")
            self.garage(tower, -0.191, 2.27, z, WHITE)
            opening(self, tower, 0.408, z + 1.239, 1.887, 0.606, 4, 1, WHITE)
        else:
            b(tower, -0.353, z - 0.929, 2.279, 0.849, 3.314, BRICK, "brick")
            self.light(tower, 0.797, z + 0.698, 1.564, 1.268, 3)
        self.shed(tower, 2.382, z + 2.214)
        # Exposed overhang at the high window beside the arch.
        b(tower, -0.104, z + 2.677, 2.226, 0.353, 4.355, BRICK, "brick")
        for elev in (3.256, 5.547):
            opening(self, tower, 0.31, z + elev, 1.284, 1.112, 2, 1, WHITE)
            b(tower, -0.306, z + elev - 0.087, 1.397, 0.227, 0.093, BELT, "stone")
        b(tower, -0.205, z + 6.986, 2.374, 0.591, 0.187, TILES, "tile")
        b(tower, 0.788, z + 6.402, 2.226, 1.63, 0.682, BRICK, "brick")
        b(centre, -0.037, z + 0.018, 1.974, 0.131, 2.32, DARK)
        self.door = DARK if n == 27 else (177, 181, 181)
        self.entry(centre - 0.339 * sign, -0.092, 1.031, z, False)
        opening(
            self, centre + 0.553 * sign, 0.133, z + 1.133, 0.595, 0.786, 1, 1, WHITE
        )
        b(centre, -0.109, z + 2.348, 2.092, 0.318, 0.207, BELT, "stone")
        opening(self, centre, 0.077, z + 3.313, 0.727, 1.216, 1, 1, WHITE)
        self.arch_head(centre, z + 4.443, WHITE)
        b(window, -0.049, z + 2.858, 1.609, 0.384, 1.936, WHITE)
        opening(self, window, 0.253, z + 3.031, 1.534, 1.636, 2, 1, WHITE)
        b(window, -0.138, z + 4.783, 1.701, 0.481, 0.118, (106, 68, 53), "tile")
        for i in (-1, 1):
            b(window + i * 0.47, -0.082, z + 2.683, 0.113, 0.278, 0.272, (77, 57, 45))
        opening(self, window, 0.082, z + 0.85, 1.532, 1.212, 2, 1, WHITE)
        for x, w in [(window, 1.403), (centre, 0.982)]:
            b(x, 0.991, z + 5.981, w, 2.034, 1.214, WHITE)
            opening(
                self,
                x,
                0.079,
                z + 6.072,
                w - 0.159,
                1.057,
                2 if x == window else 1,
                1,
                WHITE,
            )
            b(x, 0.949, z + 7.182, w + 0.111, 2.097, 0.087, SLATE, "tile")
        if n == 31:
            for j in range(12):
                b(
                    3.458 - 0.178 * np.cos(j * 1.33),
                    -0.331,
                    z + j * 0.453,
                    0.525,
                    0.666,
                    0.73,
                    (72, 90, 54),
                    "paint",
                )

    def loft(self, n):
        z = self.base
        b = self.box
        x = -1.536 if n == 27 else 0.116
        g = x - 2.114
        self.paved(g, 2.546, 5.933)
        self.paved(x, 1.356, 5.933)
        if n == 27:
            b(g, 0.572, z - 0.321, 2.463, 1.447, 5.971, BRICK, "brick")
            b(g, 0.592, z + 5.639, 2.508, 1.568, 0.161, TILES, "tile")
        self.garage(g, -0.176 if n == 27 else 0, 2.245, z, WHITE)
        if n == 27:
            self.light(g, 0.391, z + 1.263, 1.877, 0.624, 4)
        self.entry(x, 0, 1.424, z, False)
        self.light(g, 0.213, z + 3.131, 1.443, 1.28)
        self.light(x, 0.074, z + 3.171, 0.758, 1.276, 1)
        self.arch_head(x, z + 4.365, WHITE)
        right = x + 2.072
        b(right, -0.346, z - 0.452, 2.142, 0.753, 2.775, BRICK, "brick")
        self.light(right, 0.744, z + 0.693, 1.512, 1.239, 3)
        self.shed(right, 2.316, z + 2.238)
        b(right, -0.164, z + 2.563, 1.892, 0.349, 3.442, BRICK, "brick")
        self.light(right, 0.375, z + 3.193, 1.295, 1.292)
        self.light(right, 0.375, z + 5.139, 1.318, 0.833)
        b(right, -0.208, z + 6.018, 2.121, 0.499, 0.174, SLATE, "tile")
        for xx, span in [(g, 1.225), (x, 0.817)]:
            b(xx, 0.762, z + 5.401, span, 1.483, 1.239, WHITE)
            self.light(xx, 0.023, z + 5.558, span - 0.121, 0.863, 2 if xx == g else 1)
            b(xx, 0.748, z + 6.636, span + 0.106, 1.622, 0.099, SLATE, "tile")
        if n == 38:
            self.outer()

    def south_row(self, n):
        # Rear of 28-30 seen above the boundary from 40. Do not retain
        # the centred, single bank of first-floor windows on this side.
        from port_harbour import opening

        self.high = 22.26 - self.z
        self.peak = 4.735
        self.pitch = 0.589
        self.eave = self.high - self.peak * self.pitch
        prism(
            self,
            self.shape,
            -1.59,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            TILES,
        )
        self.court(n)
        self.angles.append((np.pi, 0, 8.552))
        base = 18.03 - self.z
        self.studs(0, 0, base, self.width, 5.043 - base)
        centres = {28: (-1.134, 1.315), 29: (-1.176, 1.039), 30: (-1.275, 1.203)}
        for i, x in enumerate(centres[n]):
            opening(
                self, x, 0.156, base + 0.313, 1.391 if i else 1.181, 1.167, 2, 1, WHITE
            )
            self.box(x, -0.195, base + 0.196, 1.588, 0.209, 0.101, BELT, "stone")
            self.box(x, -0.049, base - 0.416, 1.661, 0.125, 0.226, BELT, "brick")
        self.box(0, -0.109, 4.954, self.width, 0.196, 0.151, DARK)
        self.box(2.413, -0.093, -0.295, 0.111, 0.159, 5.267, DARK)
        opening(self, 0, 0.052, 0.827, 2.4, 1.257, 3, 1, FRAME)
        for x in {28: (0.207,), 29: (-1.126,), 30: (-1.144, 1.314)}[n]:
            self.box(
                x,
                0.846,
                self.high - 1.847,
                0.293,
                0.245,
                0.162,
                (164, 146, 122),
                "stone",
            )
        self.angles.pop()

    def mews(self, n):
        # Four-house terrace continues beyond the north edge of the study.
        # Dark frames, herringbone infills, shallow window gables and porches.
        from old_holyrood import beam
        from port_harbour import opening

        z, b = self.base, self.box
        hand = 1 if n == 53 else -1
        wood = (69, 48, 43)
        # EA P_13093, first returns inset 24 cm. Fit the two roof
        # pitches above each offset in the front wall independently.
        self.high, self.pitch, self.peak = {
            52: (7.892, 0.822, 4.806),
            53: (7.852, 0.812, 4.523),
            54: (7.795, 0.807, 4.720),
        }[n]
        self.eave = self.high - self.pitch * self.peak
        self.frame = wood
        self.door = (106, 53, 43)
        self.tile = (113, 95, 76)
        self.envelope()
        w = self.width
        x, d = hand * 0.764, -hand * 1.448
        self.entry(d, 0, 1.085, z, False)
        self.paved(d, 1.185, 1.832)
        self.shed(d, 1.402, z + 2.231)
        for side in (-1, 1):
            beam(
                self,
                (d + side * 0.54, -0.097, z + 1.866),
                (d + side * 0.54, -0.936, z + 2.244),
                0.054,
                wood,
                4,
            )
        opening(self, x, 0.087, z + 0.809, 1.939, 1.368, 3, 1, wood)
        b(x, -0.104, z + 0.691, 2.031, 0.245, 0.117, wood)
        for j in range(19):
            b(
                x + (j - 9) * 0.107,
                -0.019,
                z + 2.235,
                0.091,
                0.056,
                0.237,
                (153 + (j % 4) * 8, 78, 44),
                "brick",
            )
        b(0, -0.073, z + 2.546, w, 0.139, 0.148, wood)
        for xx in (-w / 2 + 0.086, -hand * 0.787, x - 0.801, x + 0.801, w / 2 - 0.086):
            b(xx, -0.079, z + 2.636, 0.104, 0.148, 1.201, wood)
        b(0, -0.091, self.eave - 0.107, w, 0.207, 0.173, wood)
        b(x, -0.091, z + 3.475, 1.667, 0.201, 1.648, BRICK, "brick")
        opening(self, x, 0.217, z + 3.599, 1.4, 1.458, 2, 1, wood)
        # Extend the cross gable back into the main roof to close both cheeks.
        l, r = x - 0.857, x + 0.857
        self.poly(
            [(l, -0.231, z + 5.036), (r, -0.231, z + 5.036), (x, -0.231, z + 5.786)],
            (159, 125, 98),
            "paint",
        )
        b(x, 0.722, z + 3.776, 1.667, 1.691, 1.281, BRICK, "brick")
        for j in range(11):
            b(
                x,
                -0.249,
                z + 5.018 + j * 0.062,
                1.588 - j * 0.14,
                0.047,
                0.064,
                (154, 118, 94),
            )
        for xx in (l, r):
            self.poly(
                [
                    (xx, -0.231, z + 5.035),
                    (xx, 0.561, z + 5.035),
                    (xx, -0.231, z + 3.829),
                ],
                BRICK,
                "brick",
            )
            self.poly(
                [
                    (xx, -0.313, z + 5.061),
                    (x, -0.313, z + 5.842),
                    (x, 2.706, z + 5.842),
                    (xx, 2.706, z + 5.061),
                ],
                self.tile,
                "tile",
            )
            beam(self, (xx, -0.321, z + 5.052), (x, -0.321, z + 5.843), 0.082, wood, 4)
        for centre, width, height in [(d, 1.108, 1.031), (x, 1.348, 0.773)]:
            # Use short alternating painted joints over the brick infill.
            for j in range(5):
                left = centre + width * (j / 5 - 0.5)
                deep = -0.045 if centre == d else -0.049
                for t in np.arange(0.042, height - 0.2, 0.237):
                    a, c = t, t + 0.171
                    if j % 2:
                        a, c = c, a
                    beam(
                        self,
                        (left, deep, z + 2.667 + a),
                        (left + width * 0.2, deep, z + 2.667 + c),
                        0.011,
                        (177, 134, 96),
                        4,
                    )
        if n == 53:
            for j in range(5):
                b(
                    x + (j - 2) * 0.338,
                    -0.233,
                    z + 0.554,
                    0.267,
                    0.199,
                    0.147,
                    (143, 65, 37),
                    "paint",
                )
            b(d - 0.692, -0.173, z + 1.728, 0.152, 0.225, 0.315, (189, 142, 86))
            b(-0.677, -0.117, z + 0.316, 0.332, 0.25, 0.481, (148, 123, 96))
            for i, col in enumerate(((36, 64, 86), (64, 97, 58))):
                xx = -1.941 + i * 0.552
                b(xx, -1.403, z - 0.245, 0.498, 0.561, 1.133, col)
                b(xx, -1.402, z + 0.886, 0.535, 0.592, 0.084, col)
        if n == 54:
            for j in range(5):
                b(
                    -1.906 + 0.526 * j,
                    -0.723,
                    z - 0.219,
                    0.584,
                    0.636,
                    0.445 + j % 2 * 0.119,
                    (83, 95, 56),
                )
        b(-w / 2 + 0.075, -0.158, z - 0.432, 0.085, 0.11, self.eave - z + 0.349, wood)

    def east_row(self, n):
        """Nos 1-4 across No 7's rear path, read left to right."""
        from port_harbour import opening

        b = self.box
        z, w = self.base, self.width
        self.high = (22.34 if n != 2 else 22.31) - self.z
        self.peak = 4.56
        self.eave = 19.81 - self.z
        self.pitch = (self.high - self.eave) / self.peak
        self.tile = (119, 92, 75)
        self.envelope()
        # The narrow upstairs windows and hoods are all to the right.
        big = -1.175
        small = 1.019
        for x, ww in ((big, 1.326), (small, 0.66)):
            opening(self, x, 0.064, z + 3.286, ww, 1.129, 2 if x < 0 else 1, 1, WHITE)
            b(x, -0.135, z + 3.121, ww + 0.153, 0.219, 0.129, (103, 74, 68), "brick")
        b(big + 0.334, -0.189, z + 4.061, 0.659, 0.061, 0.063, WHITE)
        if n == 1:
            b(big + 0.981, -0.13, z + 4.002, 0.218, 0.231, 0.274, IVORY)
            b(big + 0.981, -0.253, z + 4.062, 0.198, 0.031, 0.043, (196, 142, 49))
        if n == 3:
            b(big + 0.31, -0.187, z + 3.682, 0.611, 0.066, 0.671, (42, 50, 61), "glass")
        for dz in (2.098, 2.927):
            b(0, -0.025, z + dz, w, 0.097, 0.211, (143, 132, 130), "brick")
        opening(self, big, 0.089, z + 0.776, 1.302, 1.291, 2, 1, WHITE)
        for j in range(13):
            x = (j - 6) * 0.113
            b(
                big + x,
                -0.102,
                z + 2.169 - x * x * 0.195,
                0.109,
                0.191,
                0.075,
                BELT,
                "brick",
            )
        b(big + 0.326, -0.228, z + 1.781, 0.647, 0.074, 0.067, WHITE)
        b(big, -0.151, z + 0.612, 1.476, 0.233, 0.138, (111, 77, 64), "brick")
        door = 1.173
        self.shed(door, 2.51, z + 2.244)
        b(door, -0.046, z + 2.621, 2.545, 0.145, 0.053, (173, 174, 178))
        self.entry(door, 0, 1.056, z, False, drain=False)
        if n == 2:
            # Only this opening shows a full-width white porch frame.
            for side in (-1, 1):
                b(door + side * 1.044, -0.523, z - 0.16, 0.109, 1.128, 2.328, WHITE)
            opening(self, door, 1.021, z + 0.135, 1.904, 1.895, 3, 1, WHITE)
            b(door, -1.174, z + 0.037, 1.053, 0.072, 0.871, WHITE)
        else:
            b(door - 1.146, -0.984, z - 0.133, 0.083, 0.096, 2.358, (77, 52, 43))
        for t in (0.914, -0.914):
            if t < 0 and n not in (2, 4):
                continue
            if t > 0 and n != 4:
                continue
            b(
                t * w * 0.535,
                -0.104,
                z - 0.33,
                0.095,
                0.107,
                self.eave - z + 0.271,
                DARK,
            )
        b(0, -0.057, self.eave - 0.077, w, 0.155, 0.103, DARK)
        b(-0.364, 3.923, self.high - 0.416, 0.126, 0.139, 0.746, DARK)
        b(-0.364, 3.923, self.high + 0.267, 0.179, 0.181, 0.087, DARK)
        b(-0.364, 3.923, self.high - 0.265, 0.286, 0.196, 0.076, BELT)
        self.paved(door, 1.364, 3.311)
        # Low screen, height and extent estimated below the sightline from 7.
        b(-w / 2 + 0.115, -1.517, z - 0.478, 0.159, 3.026, 1.271, BRICK, "brick")
        b(-1.154, -2.969, z - 0.492, 2.84, 0.165, 1.286, BRICK, "brick")
        b(-1.154, -2.969, z + 0.791, 2.88, 0.191, 0.083, (112, 69, 52), "brick")

    def southern_pair(self, n):
        """Left two low homes beside 44, looking from the parking court."""
        from port_harbour import opening

        b = self.box
        z, w = self.base, self.width
        self.single = True
        self.high = 22.33 - self.z
        self.peak = 3.973
        self.eave = 18.794 - self.z
        self.pitch = (self.high - self.eave) / self.peak
        self.tile = (105, 81, 74)
        self.envelope()
        x = 1.001
        b(0, -0.054, z + 2.238, w, 0.157, 0.158, BELT, "brick")
        self.entry(0.581, 0, 1.031, z, False, drain=False)
        b(1.614, -0.133, z + 0.399, 0.512, 0.156, 0.548, (108, 97, 90))
        b(1.615, -0.222, z + 0.632, 0.037, 0.061, 0.161, DARK)
        opening(self, -1.023, 0.082, z + 0.643, 1.231, 1.412, 2, 1, WHITE)
        b(-1.023, -0.112, z + 0.515, 1.379, 0.218, 0.093, (94, 65, 58), "brick")
        for sx in (-1, 1):
            t = x + sx * 1.009
            b(t, -0.117, z + 1.72, 0.097, 0.134, 1.394, (78, 50, 38))
            for i in range(7):
                b(
                    t,
                    -0.116 - i * 0.178,
                    z + 1.863 + i * 0.076,
                    0.083,
                    0.197,
                    0.083,
                    (79, 55, 40),
                )
            self.poly(
                [(t, 0, z + 2.205), (t, -1.532, z + 2.205), (t, 0, self.eave)],
                (92, 69, 59),
                "paint",
            )
        for i in range(10):
            b(
                x,
                -1.61 + i * 0.174,
                z + 2.181 + i * 0.112,
                2.198,
                0.192,
                0.12,
                self.tile,
                "tile",
            )
        b(x, -1.693, z + 2.076, 2.264, 0.084, 0.132, DARK)
        b(-0.217, -0.114, z - 0.256, 0.083, 0.112, self.eave - z + 0.233, DARK)

        # A single broad rooflight rather than a stepped set of white bars.
        def pane(rise, delta, colour, role):
            a, b1 = 1.357 - delta, 2.147 + delta
            wi = 0.436 + delta
            self.poly(
                [
                    (x + u, y, self.eave + y * self.pitch + rise)
                    for u, y in [(-wi, a), (wi, a), (wi, b1), (-wi, b1)]
                ],
                colour,
                role,
            )

        pane(0.048, 0.091, DARK, "paint")
        pane(0.066, 0.038, WHITE, "paint")
        pane(0.093, 0, (105, 137, 161) if n == 42 else (54, 66, 77), "glass")
        if n == 43:
            for j in range(2):
                a = 1.528 + 0.352 * j
                b(x, a, self.eave + a * self.pitch + 0.077, 0.881, 0.061, 0.052, DARK)
        self.paved(0.485, 1.717, 4.197)
        self.paved(-1.103, 1.245, 4.158)
        if n == 43:
            c = (42, 79, 79)
            b(w / 2 - 0.102, -2.156, z - 0.38, 0.102, 4.308, 1.185, c)
            for off in (0, 0.692):
                b(w / 2 - 0.102, -2.151, z + off, 0.149, 4.296, 0.071, (62, 99, 91))
            for off in (-4.161, -2.11, -0.093):
                b(w / 2 - 0.102, off, z - 0.217, 0.171, 0.183, 1.125, BELT, "stone")
        else:
            b(w / 2 - 0.109, -2.065, z - 0.332, 0.164, 4.036, 1.093, BRICK, "brick")
            b(w / 2 - 0.109, -2.065, z + 0.732, 0.205, 4.043, 0.092, BELT, "brick")

    def carriage(self, n):
        from port_harbour import opening

        b = self.box
        w, z = self.width, self.base
        ridge, peak, pitch = (
            (4.239, 3.145, 0.528) if n == 4487 else (4.011, 2.905, 0.547)
        )
        prism(self, self.shape, -1.207, ridge, BRICK, "brick", 1, peak, pitch, TILES)
        dz = ridge - peak * pitch
        b(0, -0.096, dz - 0.114, w, 0.17, 0.135, DARK)
        b(0, -0.067, z + 2.195, w, 0.141, 0.165, BELT, "brick")
        for j in range(9):
            at = peak * j / 9
            b(0, at, dz + pitch * at, w, 0.107, 0.069, (126, 89, 69), "tile")
        if n == 4732:
            self.garage(0, 0, w - 0.192, z, DARK)
            for sg in (-1, 1):
                b(sg * (w / 2 - 0.077), -0.154, z - 0.111, 0.114, 0.146, 2.307, WHITE)
            b(0, -0.126, z + 2.094, w, 0.148, 0.112, WHITE)
            b(w / 2 - 0.025, -0.217, z - 0.216, 0.069, 0.116, 2.638, DARK)
            self.paved(0, w - 0.03, 3.53)
            return
        if n == 4716:
            # This is the converted bay beside the dark door of 4732.
            opening(self, -0.045, 0.051, z + 0.793, 1.646, 1.156, 2, 1, WHITE)
            # Diagonal lead cames stay within each opening and below the transom.
            for left, right, head in [
                (-0.82, -0.085, 1.872),
                (-0.004, 0.732, 1.527),
                (-0.004, 0.732, 1.855),
            ]:
                foot = 1.634 if left > -0.04 and head > 1.8 else 0.858
                for slope in (-1.16, 1.16):
                    for j in range(-8, 13):
                        off = 0.214 * j + 0.836
                        a, c = sorted(((foot - off) / slope, (head - off) / slope))
                        a, c = max(left, a), min(right, c)
                        if c - a < 0.057:
                            continue
                        self.poly(
                            [
                                (x, -0.162, z + slope * x + off + delta)
                                for x, delta in (
                                    (a, -0.009),
                                    (c, -0.009),
                                    (c, 0.009),
                                    (a, 0.009),
                                )
                            ],
                            (161, 157, 146),
                            "paint",
                        )
            b(0.372, -0.178, z + 1.551, 0.837, 0.057, 0.061, WHITE)
            b(-0.045, -0.116, z + 0.623, 1.816, 0.217, 0.123, (98, 65, 56), "brick")
            self.paved(0, w - 0.011, 3.594)
            return
        c = (130, 55, 64)
        colors = [c, WHITE, c, (115, 48, 53), (55, 53, 73)] if n == 4487 else [WHITE]
        for ix, col in enumerate(colors):
            step = w / len(colors)
            x = (ix + 0.5 - len(colors) / 2) * step
            self.garage(x, 0, 2.196, z, col)
            for t in (-1, 1):
                b(x + t * 1.144, -0.171, z - 0.079, 0.082, 0.14, 2.265, WHITE)
            b(x, -0.143, z + 2.042, 2.355, 0.147, 0.133, WHITE)
            self.paved(x, step - 0.021, 3.461)
        if n == 4552:
            # White garden door and separate light behind, personal door abuts No.10.
            self.angles.append((np.pi, 0, 5.273))
            b(-0.765, -0.111, z, 0.937, 0.185, 2.172, WHITE)
            b(-0.386, -0.21, z + 0.937, 0.112, 0.067, 0.047, DARK)
            opening(self, 0.121, 0.119, z + 1.001, 0.701, 1.09, 1, 1, WHITE)
            self.angles.pop()
            for j in range(2):
                x = 0.236 + j * 0.711
                b(x, -0.651, z - 0.213, 0.562, 0.556, 1.062, (64, 91, 72))
                b(x, -0.651, z + 0.829, 0.607, 0.601, 0.081, (74, 106, 78))
                for t in (-1, 1):
                    b(x + 0.265 * t, -0.477, z - 0.151, 0.081, 0.177, 0.174, DARK)

    def draw(self, n):
        if n in (1, 2, 3, 4):
            return self.east_row(n)
        if n in (42, 43):
            return self.southern_pair(n)
        if n in (4716, 4552, 4565, 4487, 4732):
            return self.carriage(n)
        b = self.box
        w, z = self.width, self.base
        if 15 <= n <= 17:
            self.reception(n)
        elif 55 <= n <= 59:
            self.approach(n)
        elif n in (26, 27, 31, 32):
            self.stepped(n)
        elif 28 <= n <= 30:
            self.south_row(n)
        elif 52 <= n <= 54:
            self.mews(n)
        elif n > 4000:
            peak = self.cut * 0.5
            prism(self, self.shape, -1.207, 3.573, BRICK, "brick", 1, peak, 0.41, TILES)
            count = round(w / 2.71)
            for i in range(count):
                x = (i + 0.5 - count * 0.5) * w / count
                if n == 4635:
                    self.light(x, 0.051, z + 0.771, 1.876, 1.201, 3)
                else:
                    self.garage(
                        x,
                        0,
                        min(w / count - 0.201, 2.28),
                        z,
                        WHITE,
                    )
                self.paved(x, w / count - 0.03, 3.53)
        elif 42 <= n <= 46:
            self.single = True
            self.eave = 3.28 if n == 45 else 2.842
            if n == 45:
                self.peak = 4.021
                self.high = 6.976
            self.pitch = (self.high - self.eave) / self.peak
            self.envelope()
            if n == 45:
                self.bungalow()
                return
            x = self.side * 1.073
            self.entry(x, 0, 1.079, z, False)
            self.light(-x, 0.074, z + 0.861, 1.241, 1.197)
            for i in range(9):
                b(
                    x,
                    -1.496 + i * 0.18,
                    z + 2.234 + i * 0.095,
                    1.946,
                    0.218,
                    0.132,
                    SLATE,
                    "tile",
                )
            for i in range(7):
                b(
                    x,
                    0.655 + i * 0.137,
                    self.eave + (0.736 + i * 0.137) * self.pitch,
                    1.067,
                    0.164,
                    0.156,
                    WHITE,
                )
                b(
                    x,
                    0.655 + i * 0.137,
                    self.eave + (0.767 + i * 0.137) * self.pitch + 0.099,
                    0.943,
                    0.151,
                    0.109,
                    (56, 68, 75),
                    "glass",
                )
            self.paved(0, w - 0.071, 4.152)
            b(w / 2 - 0.12, -2.341, z - 0.415, 0.184, 4.542, 1.169, BRICK, "brick")
        elif 18 <= n <= 27 or 31 <= n <= 38:
            self.high = max(8.153, self.high)
            self.eave = 5.376
            self.pitch = (self.high - self.eave) / self.peak
            if n == 38:
                # Omit the standard rear window pair in favour of the
                # photographed opposite entrance and its high oriel.
                self.high = 8.918
                self.peak = 2.483
                self.pitch = 0.897
                prism(
                    self,
                    self.shape,
                    -1.59,
                    self.high,
                    self.wall,
                    self.role,
                    1,
                    self.peak,
                    self.pitch,
                    self.tile,
                )
            else:
                self.envelope()
            self.loft(n)
        else:
            self.envelope()
            self.court(n)


def build(m, key):
    s = REGISTER[key]
    n = int(s["number"].lstrip("G"))
    house = Court(
        rows()[key],
        dict(s, wall="brick", door={8: "red", 13: "grey", 27: "black"}.get(n, "white")),
    )
    house.base = house.surface(0, -0.5) + 0.127
    house.tile = TILES if n < 18 or 28 <= n <= 30 or n >= 39 else SLATE
    house.frame = FRAME
    house.details = s
    house.draw(n)
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
