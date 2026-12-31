"""Garton Road. Recessed doors, two-storey bows and paired pediments."""

import json
from functools import cache
from pathlib import Path

from city_bryanston import CLAY, FRAME, HEATH, IVORY, REPORT, SLATE
from city_inkerman import Plot
from city_waverley import PALETTE, Terrace

REGISTER = json.loads(Path("studies/city-pass/garton.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def rows():
    v = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


class PlotHouse(Terrace):
    def __init__(self, r, s):
        super().__init__(
            r, dict(s, wall="cream" if s["wall"] == "stone" else s["wall"])
        )
        self.style = s["style"]
        self.panel = IVORY if self.number != "7" else (94, 56, 47)
        self.frame = FRAME if self.number != "7" else (97, 59, 55)
        self.left = self.q[:, 0].min()
        self.right = self.q[:, 0].max()
        if s["wall"] == "stone":
            self.role = "ashlar"

    def draw(self):
        self.envelope()
        n, z, side, w = self.number, self.base, self.side, self.width
        b = self.box
        x = -side * (w / 2 - 1.364)
        dx = side * (w / 2 - 0.814)
        dy = 0
        mapped = n in ("5", "7", "17", "19")
        if mapped:
            x = 0
            dx = self.right - 0.668 if side == 1 else self.left + 0.668
            dy = {"5": 0.604, "7": 0.589, "17": 0.573, "19": 0.528}[n]
        if self.style in ("high", "square"):
            span = min(2.736, w - 0.143) if mapped else min(2.727, w * 0.561)
            if self.style == "high":
                self.bay(x, span, self.eave)
            else:
                b(
                    x,
                    -0.265,
                    -0.613,
                    span,
                    0.618,
                    self.eave + 0.629,
                    self.wall,
                    self.role,
                )
                for a in (z + 0.764, z + 3.253):
                    for sign in (-1, 1):
                        self.light(x + sign * 0.514, 0.612, a, 0.826, 1.387, 1)
                    b(x, -0.648, a + 1.407, 2.239, 0.333, 0.196, IVORY)
            Plot.gable(
                self,
                x,
                span + 0.302,
                self.eave,
                min(1.303, self.high - self.eave),
                0.772,
                IVORY,
            )
        elif self.style == "plain":
            self.light(x, 0.064, z + 0.774, 1.071, 1.445, 1)
            self.light(x, 0.071, z + 3.217, 1.071, 1.417, 1)
            self.crown(x, z + 2.249, 1.071)
        else:
            if n in ("4", "9", "11", "13", "14", "15"):
                b(x, -0.293, -0.913, 2.349, 0.677, z + 3.306, self.wall, self.role)
                if n in ("9", "11", "15"):
                    # The low projection has two distinct reveals, not a shared frame.
                    for sign in (-1, 1):
                        self.light(x + sign * 0.536, 0.685, z + 0.752, 0.816, 1.446, 1)
                        b(
                            x + sign * 0.536,
                            -0.794,
                            z + 2.211,
                            0.971,
                            0.252,
                            0.089,
                            IVORY,
                        )
                else:
                    self.light(x, 0.672, z + 0.746, 1.988, 1.471, 2)
                for j in range(6):
                    b(
                        x,
                        -0.845 + 0.164 * j,
                        z + 2.344 + 0.073 * j,
                        2.542,
                        0.193,
                        0.105,
                        SLATE,
                        "tile",
                    )
            else:
                self.single = True
                self.bay(x, 2.383, z + 2.506)
            if n in ("1", "3"):
                Plot.gable(
                    self,
                    x,
                    2.194,
                    self.eave,
                    min(1.23, self.high - self.eave),
                    0.247,
                    IVORY,
                )
            if n in ("1", "3"):
                for sign in (-1, 1):
                    self.light(x + sign * 0.526, 0.077, z + 3.201, 0.769, 1.428, 1)
                    self.crown(x + sign * 0.526, z + 4.649, 0.725)
                for j in range(6):
                    b(
                        dx,
                        -0.91 + 0.171 * j,
                        z + 2.361 + j * 0.067,
                        1.747,
                        0.188,
                        0.111,
                        SLATE,
                        "tile",
                    )
            else:
                self.light(
                    x,
                    0.072,
                    z + 3.249,
                    1.697 if n == "4" else 1.04,
                    1.411,
                    2 if n == "4" else 1,
                )
                self.crown(x, z + 4.686, 1.153)
        if n in ("17", "26"):
            b(dx, dy - 0.031, -0.419, 1.506, 0.159, z + 3.075, CLAY, "brick")
        if n == "19":
            b(dx, dy - 0.079, z - 0.215, 1.594, 0.169, 2.351, PALETTE["brown"], "paint")
            b(dx, dy - 0.206, z + 0.042, 0.075, 0.073, 2.127, HEATH)
        else:
            self.entry(dx, dy - 0.114 if n in ("17", "26") else dy, 1.024, z, False)
        if n in ("5", "6", "7", "12", "14", "17", "26"):
            self.angles.append((0, 0, dy - 0.152))
            self.arch_head(
                dx, z + 1.894, HEATH if n in ("5", "7", "17", "26") else IVORY
            )
            self.angles.pop()
        if n in ("16", "18", "9", "11"):
            c = side * (w / 2 - 0.767)
            b(c, -0.227, z + 2.195, 1.537, 0.447, 0.168, IVORY)
            if n in ("16", "18"):
                self.poly(
                    [
                        (c - 0.766, -0.418, z + 2.237),
                        (c + 0.766, -0.418, z + 2.237),
                        (side * w / 2, -0.418, z + 2.652),
                    ],
                    IVORY,
                    "paint",
                )
        self.light(dx, 0.082 - dy, z + 3.382, 0.598 if mapped else 0.772, 1.222, 1)
        if n in ("1", "6", "7", "9", "14", "17", "19", "24", "26"):
            Plot.chimney(self, self.right - 0.376)
        if n in ("32", "34", "36"):
            return
        outer = self.left if side > 0 else self.right
        centre = outer + side * 1.227
        y = -2.178 if n not in ("1", "3", "4") else -1.743
        base = self.surface(centre, y)
        b(centre, y, base - 0.417, 2.443, 0.184, 1.218, HEATH, "brick")
        b(centre, y, base + 0.788, 2.49, 0.206, 0.073, IVORY)
        if n in ("5", "9", "13", "15", "17", "18"):
            for i in (-1, 1):
                b(
                    centre + i * 1.086,
                    y,
                    base - 0.229,
                    0.276,
                    0.279,
                    1.265,
                    HEATH,
                    "brick",
                )
                b(centre + i * 1.086, y, base + 1.019, 0.322, 0.314, 0.099, IVORY)
        if n in ("9", "11"):
            b(dx, -0.185, z + 2.193, 1.418, 0.327, 0.396, IVORY)
        if n == "15":
            for j in (-1, 1):
                b(
                    centre + j * 1.086,
                    y,
                    base + 0.994,
                    0.271,
                    0.277,
                    0.546,
                    HEATH,
                    "brick",
                )
                b(centre + j * 1.086, y, base + 1.511, 0.322, 0.314, 0.095, IVORY)
        if n == "9":
            for i in range(11):
                b(
                    centre + (i - 5) * 0.185,
                    y,
                    base + 0.892,
                    0.064,
                    0.141,
                    0.108,
                    HEATH,
                    "brick",
                )


def build(m, key):
    house = PlotHouse(rows()[key], REGISTER[key])
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
