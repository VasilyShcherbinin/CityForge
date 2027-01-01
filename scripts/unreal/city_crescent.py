"""The bend of Longmore Crescent, including its western corner on Church Road."""

import json
from functools import cache
from pathlib import Path

from city_bryanston import CLAY, DARK, FRAME, HEATH, IVORY, REPORT, TILES, WHITE
from city_inkerman import Plot
from city_longmore import Longmore
from city_manor import shrub
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/crescent.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Crescent(Terrace):
    def draw(self):
        n, b = self.number, self.box
        if n.startswith("G"):
            prism(self, self.shape, -0.988, 2.386, (137, 97, 68), "brick", roof=DARK)
            for j in range(14):
                b(
                    0,
                    -0.057,
                    -0.138 + j * 0.158,
                    self.width - 0.321,
                    0.171,
                    0.151,
                    IVORY,
                )
            return
        self.n = {"4": 27, "9": 9, "10": 35, "2": 35}.get(n, 11)
        self.panel = {
            "1A": (155, 65, 41),
            "8": (163, 106, 71),
            "3": (156, 119, 85),
            "9": (104, 60, 47),
        }.get(n, (152, 78, 54))
        self.wall = (149, 69, 44)
        self.tile = TILES if n in ("1A", "1", "2", "3", "9") else (81, 73, 68)
        self.frame = FRAME
        self.envelope()
        x, dx, y = {
            "1A": (0, 3.308, 0.794),
            "1": (0, 3.217, 1.028),
            "2": (0, 3.217, 1.027),
            "3": (-1.281, 1.894, 0),
            "4": (0, -3.046, 1.161),
            "5": (-1.152, 1.896, 0),
            "6": (1.152, -1.896, 0),
            "7": (-1.457, 1.871, 0),
            "11": (1.122, -1.978, 0),
        }.get(n, (0, -3.568, 0.866))
        self.base = self.surface(dx, y - 0.519) + (
            0.317 if n in ("4", "8", "10") else 0.142
        )
        z = self.base
        width = 3.443 if n not in ("5", "6") else 3.181
        self.bay(x, width, self.eave)
        if n in ("1", "3"):
            Plot.gable(
                self, x, width + 0.421, self.eave, 1.552, 0.782, self.panel, WHITE
            )
        elif n in ("9", "4", "2", "10"):
            Longmore.cross_gable(self, x, width + 0.422)
        else:
            # Small three-sided roof above the main bow.
            a = (x - 2.118, -0.829, self.eave)
            c = (x + 2.118, -0.829, self.eave)
            p = (x, 1.881, self.eave + 1.231)
            for f in (
                [a, c, p],
                [c, (x + 2.118, 1.881, self.eave), p],
                [(x - 2.118, 1.881, self.eave), a, p],
            ):
                self.poly(f, self.tile, "tile")
            b(x, -0.68, self.eave - 0.148, 4.263, 0.315, 0.168, IVORY)
        if n in ("3", "9"):
            b(dx, y - 0.701, z + 2.268, 2.236, 1.514, 0.205, IVORY)
            for j in range(4):
                b(
                    dx,
                    y - 1.331 + j * 0.394,
                    z + 2.436 + j * 0.083,
                    2.296,
                    0.431,
                    0.114,
                    TILES,
                    "tile",
                )
            for side in (-1, 1):
                b(
                    dx + side * 1.005,
                    y - 0.693,
                    z - 0.344,
                    0.172,
                    1.369,
                    1.078,
                    CLAY,
                    "brick",
                )
                b(
                    dx + side * 1.005,
                    y - 0.676,
                    z + 0.692,
                    0.103,
                    1.32,
                    1.61,
                    (94, 116, 127),
                    "glass",
                )
                b(dx + side * 1.006, y - 1.352, z + 0.608, 0.134, 0.126, 1.751, WHITE)
                opening(
                    self,
                    dx + side * 0.789,
                    1.33 - y,
                    z + 0.518,
                    0.343,
                    1.617,
                    1,
                    2,
                    WHITE,
                )
            self.entry(dx, y - 1.317, 1.026, z, False)
        else:
            self.entry(dx, y, 1.513, z, False)
            Longmore.arch(self, dx, y)
        # White pointed oriel over the entrance.
        b(dx, y - 0.216, z + 3.166, 1.361, 0.506, 1.538, IVORY)
        opening(self, dx, 0.541 - y, z + 3.209, 1.193, 1.378, 3, 1, WHITE)
        self.poly(
            [
                (dx - 0.681, y - 0.475, z + 3.179),
                (dx, y - 0.475, z + 2.572),
                (dx + 0.681, y - 0.475, z + 3.179),
            ],
            WHITE,
        )
        b(dx, y - 0.197, z + 2.529, 0.136, 0.387, 0.559, IVORY)
        if n in ("9", "10"):
            Plot.chimney(self, x + 1.147)
        if n in ("1", "1A", "9", "10", "4", "8", "3"):
            self.approach(x, dx, z)

    def approach(self, x, dx, z):
        b, n = self.box, self.number
        for j in range(15):
            y = -0.214 - j * 0.438
            if n in ("1A", "3", "4"):
                # Sample shared vertices. Independent boxes on the gradient gave
                # the gravel the appearance of a staircase in the reopened level.
                for i in range(12):
                    x0 = (x + dx) * 0.5 + (i - 6) * 0.524
                    y0 = -(j + 1) * 0.427
                    self.poly(
                        [
                            (u, v, self.surface(u, v) + 0.049)
                            for u, v in (
                                (x0, y0),
                                (x0 + 0.524, y0),
                                (x0 + 0.524, y0 + 0.427),
                                (x0, y0 + 0.427),
                            )
                        ],
                        (183, 155, 118) if n != "4" else (109, 103, 93),
                        "stone",
                    )
            else:
                floor = self.surface(dx, y)
                b(
                    dx,
                    y,
                    floor - 0.364,
                    1.281,
                    0.439,
                    0.413 + max(0, (z - floor) * (1 - j / 5)),
                    (153, 142, 119),
                    "stone",
                )
        if n in ("1", "8", "10", "9"):
            y = -5.915
            b(x, y, self.surface(x, y) - 0.576, 4.122, 0.211, 1.258, HEATH, "brick")
            for side in (-1, 1):
                px = x + side * 1.962
                b(
                    px,
                    y,
                    self.surface(px, y) - 0.559,
                    0.348,
                    0.382,
                    1.531,
                    HEATH,
                    "brick",
                )
        if n == "1A":
            for j in range(5):
                px = -1.173 + j * 0.569
                shrub(self, px, 1.442, self.surface(px, -1.442) - 0.274, 0.546, 1.467)
            for j in range(5):
                px = 4.936 + j * 0.516
                shrub(self, px, 0.368, self.surface(px, -0.368) - 0.259, 0.582, 2.194)
            y = -0.974
            for j in range(5):
                px = 4.932 + j * 0.512
                b(px, y, self.surface(px, y) - 0.346, 0.508, 0.118, 1.738, WHITE)
        if n in ("3", "4"):
            for j in range(2):
                px = 3.682 + 0.579 * j if n == "3" else -4.613 - j * 0.572
                y = -1.096
                a = self.surface(px, y)
                b(px, y, a, 0.491, 0.534, 0.886, (67, 99, 53))
                b(px, y, a + 0.857, 0.543, 0.558, 0.096, (85, 121, 66))


def house(row, study):
    site = Crescent(row, dict(study, wall="brick", door="white"))
    if site.number == "10":
        site.door = (76, 65, 57)
    site.draw()
    return site


def build(m, key):
    site = house(rows()[key], REGISTER[key])
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
