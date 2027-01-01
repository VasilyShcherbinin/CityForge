"""Hewitts Road and the returns at the south end."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import ASH, CLAY, DARK, HEATH, IVORY, REPORT, SLATE, WHITE
from city_inkerman import Plot
from city_waverley import Terrace

REGISTER = json.loads(Path("studies/city-pass/hewitts.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
GREEN = (69, 127, 99)
BROWN = (95, 62, 45)


@cache
def rows():
    v = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


class House(Terrace):
    def __init__(self, r, s):
        super().__init__(r, dict(s, wall="brick" if s["wall"] == "buff" else s["wall"]))
        if s["wall"] == "buff":
            self.wall = (177, 160, 123)
        if self.number in ("18", "32", "28"):
            self.frame = BROWN
        elif self.number == "30":
            # The parent terrace uses dark casements at 30 Waverley Road.
            self.frame = WHITE

    def south(self):
        b = self.box
        z = self.base
        if self.number == "1":
            self.entry(0.922, 0, 1.089, z, False)
            self.arch_head(0.922, z + 1.904, IVORY)
            self.light(0.922, 0.079, z + 3.237, 0.662, 1.332, 1)
            for x in (-4.064, 4.426):
                self.light(x, 0.093, z + 0.879, 1.106, 1.303, 1)
                self.light(x, 0.089, z + 3.238, 1.117, 1.29, 1)
            self.angles.append((-math.pi / 2, -self.width / 2, 2.116))
            self.light(0.374, 0.093, z + 0.854, 1.29, 1.351, 1)
            self.light(0.374, 0.093, z + 3.139, 1.216, 1.344, 1)
            self.angles.pop()
            return
        b(3.446, -0.043, z - 0.18, 3.052, 0.151, 2.474, DARK)
        for i in range(12):
            b(3.446, -0.136, z + 0.172 * i, 2.942, 0.113, 0.169, WHITE)
        b(3.446, -0.272, z + 2.292, 3.604, 0.813, 0.213, SLATE, "tile")
        for sign in (-1, 1):
            x = sign * 0.69
            self.door = (156, 51, 36) if sign == -1 else WHITE
            self.entry(x, 0, 1.01, z, False)
            self.arch_head(x, z + 1.984, WHITE)
            g = sign * 3.376
            if sign == -1:
                self.light(g, 0.071, z + 0.53, 1.891, 1.634)
            self.light(g, 0.078, z + 2.861, 1.847, 1.793)
            b(g, -0.468, z + 3.712, 2.079, 0.076, 0.08, DARK)
            for j in range(15):
                b(g + (j - 7) * 0.143, -0.469, z + 2.648, 0.038, 0.048, 1.083, DARK)
        b(
            -3.019,
            -3.426,
            self.surface(-3, -3.426) - 0.389,
            3.971,
            0.232,
            1.256,
            CLAY,
            "brick",
        )

    def draw(self):
        self.envelope()
        n, z, w, side = self.number, self.base, self.width, self.side
        b = self.box
        if n in ("5-7", "1"):
            self.south()
            return
        x = -side * (w / 2 - 1.387)
        dx = side * (w / 2 - 0.826)
        broad = n in ("10", "24", "14")
        if n == "2B":
            dx = 0
            Plot.gable(
                self, 0, w, self.eave, min(1.876, self.high - self.eave), 0.118, CLAY
            )
            for sign in (-1, 1):
                self.light(
                    1.669 * sign, 0.097, z + 0.916, 0.636 if sign == -1 else 1.46, 1.178
                )
                self.light(1.669 * sign, 0.072, z + 3.289, 1.358, 1.212)
        else:
            bay = n in ("14", "26", "28", "30", "32")
            if bay:
                b(x, -0.321, -0.477, 2.408, 0.747, z + 2.857, self.wall, self.role)
                for i in range(5):
                    b(
                        x,
                        -0.825 + 0.186 * i,
                        z + 2.354 + i * 0.073,
                        2.589,
                        0.205,
                        0.108,
                        SLATE,
                        "tile",
                    )
            self.light(
                x,
                0.761 if bay else 0.073,
                z + 0.787,
                1.992 if bay or broad else 1.16,
                1.295,
                3 if bay else 2 if broad else 1,
            )
            self.light(
                x, 0.077, z + 3.244, 1.775 if broad else 1.087, 1.36, 2 if broad else 1
            )
            if n in ("2", "4", "10", "16", "18", "20", "22", "2A"):
                self.light(dx, 0.078, z + 3.441, 0.639, 1.179, 1)
            if n in ("4", "26", "30", "32"):
                self.crown(x, z + 4.622, 1.077)
                if n == "4":
                    self.crown(x, z + 2.118, 1.19)
        self.entry(dx, 0, 1.099, z, False)
        if n in ("2B", "24"):
            for i in range(7):
                for hand in (-1, 1):
                    b(
                        dx + hand * (0.923 - 0.143 * i),
                        -0.416,
                        z + 2.152 + 0.074 * i,
                        0.176,
                        1.034,
                        0.126,
                        SLATE,
                        "tile",
                    )
            b(dx, -0.473, z + 2.078, 1.939, 1.005, 0.125, WHITE)
        if n in ("2", "4", "10", "18", "1A", "26", "28", "32"):
            self.arch_head(
                dx, z + 1.968, GREEN if n == "26" else SLATE if n == "2" else WHITE
            )
        if n == "30":
            b(x, -0.836, z + 2.306, 2.432, 0.169, 0.222, WHITE)
            b(dx, -0.192, z + 1.99, 1.324, 0.296, 0.297, WHITE)
            for sign in (-1, 1):
                b(dx + sign * 0.562, -0.169, z, 0.105, 0.215, 2.047, WHITE)
                b(x + sign * 1.051, -0.811, z + 0.627, 0.147, 0.164, 1.692, WHITE)
        if n == "26":
            b(x, -0.184, z + 3.128, 1.319, 0.257, 0.079, GREEN)
            b(x, -0.223, z + 4.615, 1.38, 0.186, 0.12, GREEN)
        if n in ("2B", "24"):
            self.poly(
                [
                    (dx - 0.964, -0.968, z + 2.213),
                    (dx + 0.964, -0.968, z + 2.213),
                    (dx, -0.968, z + 2.66),
                ],
                WHITE,
                "paint",
            )
        if n == "32":
            self.angles.append((math.pi / 2, w / 2, 4.041))
            self.light(1.895, 0.084, z + 0.966, 0.843, 1.16, 1)
            self.light(1.879, 0.084, z + 3.311, 0.932, 1.213, 1)
            self.angles.pop()
        if n in ("2", "4", "10", "14", "18", "24", "26", "32"):
            Plot.chimney(self, w / 2 - 0.469)
        if n == "1A":
            return
        y = -2.296 if n not in ("24", "26", "28") else -2.878
        base = self.surface(x, y)
        col = (
            (67, 161, 149) if n == "2" else IVORY if n in ("10", "14", "26") else HEATH
        )
        b(
            x,
            y,
            base - 0.374,
            2.631,
            0.177,
            1.061,
            col,
            "paint" if col != HEATH else "brick",
        )
        b(x, y, base + 0.652, 2.688, 0.213, 0.087, ASH)


def build(m, key):
    house = House(rows()[key], REGISTER[key])
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
