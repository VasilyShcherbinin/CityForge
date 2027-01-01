"""Herbert Walker Avenue hotel. Separate the low podium from the ten-storey slab."""

import json
import math

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

KEYS = REPLACE = {"way/30074273"}
IVORY = (220, 218, 205)
ALLOY = (179, 178, 168)
DARK = (38, 38, 41)
GOLD = (194, 137, 65)
LAMP = (255, 232, 172)
PANE = (65, 81, 87)
GRILLE = (84, 86, 85)
ROOF = (105, 108, 110)


class Hotel(Site):
    def bank(self):
        b = self.box
        # Eight room levels. Structural piers sit ahead of the window mullions.
        for i in range(8):
            x = -12.682 + i * 3.976
            for j in range(8):
                z = 4.852 + j * 2.794
                curtain = (i * 5 + j * 3) % 7
                tint = (PANE, (71, 85, 92), (58, 74, 85), (76, 88, 94))[curtain % 4]
                b(x, 0.045, z, 3.815, 0.098, 2.446, tint, "glass")
                for m in range(3):
                    b(
                        x + (m - 1) * 0.959,
                        -0.038,
                        z - 0.018,
                        0.088,
                        0.139,
                        2.488,
                        ALLOY,
                        "paint",
                    )
                b(x, -0.044, z + 0.823, 3.832, 0.147, 0.074, ALLOY, "paint")
                if curtain in (0, 1, 4):
                    b(
                        x + (-1 if j % 2 else 1) * 1.387,
                        -0.013,
                        z + 0.896,
                        0.811,
                        0.025,
                        1.524,
                        (132, 115, 98) if curtain else (154, 144, 125),
                        "glass",
                    )
        for i in range(9):
            b(-14.67 + i * 3.976, -0.056, 4.492, 0.289, 0.348, 22.726, IVORY, "paint")
        for j in range(9):
            b(1.225, -0.055, 4.494 + j * 2.794, 32.185, 0.365, 0.367, IVORY, "paint")
        for i in range(6):
            b(-17.248 + 0.445 * i, -0.013, 4.633, 0.283, 0.097, 22.219, GRILLE, "glass")
        for i in range(8):
            b(-16.118, -0.07, 4.501 + i * 2.794, 2.82, 0.175, 0.213, IVORY, "paint")
        for x, n, w in [(-8.611, 9, 11.585), (-0.728, 1, 1.19), (7.139, 9, 11.589)]:
            opening(self, x, 0.075, 27.68, w, 1.536, n, 1, IVORY, PANE)
            b(x, -0.207, 28.843, w, 0.087, 0.065, ALLOY, "paint")
        logo(self, "voco", 15.147, 0.18, 28.718, 3.978, 1.423, DARK, None)

    def flank(self):
        b = self.box
        for n in range(9):
            z = 4.901 + 2.794 * n
            opening(self, 0.428, 0.081, z, 1.476, 1.968, 2, 2, IVORY)
            b(0, -0.037, z - 0.277, 15.38, 0.088, 0.047, ALLOY, "paint")
        opening(self, -4.648, 0.14, 27.813, 3.472, 1.474, 3, 1, IVORY)
        logo(self, "voco", 4.559, 0.196, 26.992, 4.387, 1.835, DARK, None)

    def lobby(self):
        b = self.box
        for i in range(5):
            x = -20.896 + 4.992 * i
            opening(self, x, 4.492, 0.398, 4.553, 2.795, 3, 1, IVORY, (105, 94, 72))
        for i in range(6):
            x = 16.677 + i * 3.498
            opening(self, x, 4.448, 0.465, 3.309, 2.687, 3, 1, DARK, (92, 89, 73))
        b(25.829, -4.841, 3.346, 21.595, 1.087, 0.737, IVORY, "paint")
        for x in (15.754, 24.243, 34.591):
            b(x, -5.073, -0.557, 0.347, 0.356, 4.058, IVORY, "paint")
        opening(self, 8.336, 4.609, 0.121, 11.957, 3.196, 8, 1, DARK, (59, 57, 53))
        opening(self, 8.336, 4.877, 0.046, 4.749, 2.859, 4, 1, DARK, (81, 68, 54))
        for x in (7.839, 8.833):
            b(x, -5.127, 0.879, 0.058, 0.089, 0.811, ALLOY, "paint")
        b(8.334, -8.891, 3.459, 12.839, 9.416, 0.447, DARK, "paint")
        b(8.334, -8.994, 3.893, 13.172, 9.532, 0.113, GRILLE, "paint")
        b(8.334, -13.568, 3.647, 12.789, 0.239, 0.707, DARK, "paint")
        for i in range(41):
            x = 8.334 + (i - 20) * 0.302
            b(x, -8.97, 3.363, 0.112, 8.987, 0.125, (138, 88, 38), "paint")
            if i % 5 == 0:
                b(x + 0.141, -8.97, 3.333, 0.052, 8.961, 0.069, LAMP, "paint")
        for x in (3.293, 13.357):
            for y in (-5.842, -12.418):
                b(x, y, -0.91, 0.805, 0.821, 4.313, GOLD, "paint")
                b(x, y, -0.916, 0.874, 0.882, 1.041, DARK, "paint")
                for j in range(7):
                    b(
                        x + (j - 3) * 0.113,
                        y - 0.412,
                        0.136,
                        0.017,
                        0.021,
                        3.173,
                        (124, 86, 48),
                        "paint",
                    )
                b(x, y - 0.449, 1.669, 0.147, 0.117, 0.304, DARK, "paint")
                for z in (1.639, 1.969):
                    b(x, y - 0.453, z, 0.138, 0.107, 0.043, LAMP, "paint")
        b(8.337, -13.621, 4.325, 4.631, 0.118, 1.243, DARK, "paint")
        logo(self, "voco", 8.337, 13.727, 5.132, 4.49, 1.551, LAMP, None)
        logo(self, "BY IHG", 8.337, 13.725, 4.049, 2.111, 0.369, LAMP, None)
        for x in (5.643, 11.031):
            b(x, -13.718, 4.017, 3.061, 0.121, 0.042, LAMP, "paint")

    def build_hotel(self, outline):
        podium = outline.intersection(sh.box(-30, -4.428, 50, 40))
        prism(self, podium, -1.667, 4.481, IVORY, "paint", roof=ROOF)
        b = self.box
        b(0, 7.744, 4.437, 35.203, 15.478, 26.074, IVORY, "paint")
        b(0, 7.744, 30.503, 35.22, 15.501, 0.078, ROOF, "paint")
        b(4.185, 8.666, 30.568, 12.026, 8.538, 2.048, ALLOY, "paint")
        b(4.185, 8.666, 32.612, 12.227, 8.737, 0.154, ROOF, "paint")
        self.bank()
        self.angles.append((math.pi, 0, 15.489))
        self.bank()
        self.angles.pop()
        for s in (1, -1):
            self.angles.append((s * math.pi * 0.5, s * 17.61, 7.733))
            self.flank()
            self.angles.pop()
        self.lobby()


def build(m, key):
    data = json.loads(REPORT.read_bytes())
    row = next(r for r in data["extension"] + data["buildings"] if r["id"] == key)
    p = np.asarray(row["outline"][0])
    a, b = p[:2]
    u = (a - b) / np.linalg.norm(a - b)
    v = np.array([-u[1], u[0]])
    origin = (a + b) * 0.5 - 14.7 * u - 26.43 * v
    site = Hotel(*origin, row["ground"], math.atan2(u[1], u[0]))
    site.build_hotel(sh.Polygon((p - origin) @ np.stack((u, v)).T))
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
