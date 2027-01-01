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
            self.entry(door, 0, 1.063, z, False)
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

    def draw(self, n):
        b = self.box
        w, z = self.width, self.base
        if n > 4000:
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
                        DARK if n == 4732 else WHITE,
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
    house.draw(n)
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
