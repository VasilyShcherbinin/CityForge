"""Hartington Road. East-facing terrace between the two postcodes."""

import json
from functools import cache
from pathlib import Path

from city_bryanston import DARK, HEATH, IVORY, REPORT, SLATE, TILES
from city_inkerman import Plot
from city_waverley import Terrace

REGISTER = json.loads(Path("studies/city-pass/hartington.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def rows():
    v = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


class Hartington(Terrace):
    def draw(self):
        n = int(self.number)
        w, z, t = self.width, self.base, self.side
        b = self.box
        if n == 10:
            self.wall = (174, 143, 97)
        if n == 15:
            self.wall = (191, 146, 78)
        self.envelope()
        dx = t * (w / 2 - 0.714)
        x = -t * 0.711
        self.entry(dx, 0, 1.071, z, False)
        self.single = True
        if n in (6, 10, 11):
            b(x, -0.249, z - 0.517, 2.347, 0.592, 2.882, self.wall, self.role)
            self.light(x, 0.528, z + 0.721, 2.016, 1.435, 3)
            for i in range(7):
                b(
                    0,
                    -0.986 + i * 0.16,
                    z + 2.245 + 0.061 * i,
                    w - 0.033,
                    0.18,
                    0.104,
                    SLATE if n == 6 else TILES if n == 11 else IVORY,
                    "tile" if n != 10 else "paint",
                )
        else:
            self.bay(x, 2.159, z + 2.339, plinth=self.wall)
        broad = n in (6, 10, 11, 16)
        self.light(
            x, 0.061, z + 3.204, 1.953 if broad else 1.08, 1.272, 3 if broad else 1
        )
        if n in (5, 7, 9, 13, 14):
            self.crown(dx, z + 2.137, 1.023)
        if n in (4, 7, 10, 13, 16, 19):
            Plot.chimney(self, -w / 2 + 0.287)
        for j in range(6):
            y = -0.197 - 0.401 * j
            b(
                dx,
                y,
                self.surface(dx, y) - 0.235,
                1.25,
                0.409,
                0.274,
                (156, 147, 136),
                "stone",
            )
        bottom = self.surface(x, -2.187)
        col = self.wall if n == 10 else HEATH
        b(x, -2.187, bottom - 0.324, w - 1.519, 0.232, 1.064, col, "brick")
        b(x, -2.187, bottom + 0.735, w - 1.477, 0.263, 0.079, col, "brick")
        if n == 10:
            for j in range(5):
                b(x + 0.524 * (j - 2), -2.31, bottom + 0.303, 0.222, 0.024, 0.209, DARK)
        if n == 7:
            b(x, -2.209, bottom + 1.287, 2.698, 0.051, 0.048, DARK)
            for j in range(16):
                b(
                    x + (j - 7.5) * 0.169,
                    -2.209,
                    bottom + 0.813,
                    0.024,
                    0.023,
                    0.489,
                    DARK,
                )
        if n == 6:
            b(w / 2 - 0.035, -2.845, bottom - 0.305, 0.084, 0.081, 3.529, DARK)
            b(
                w / 2 - 0.035,
                -2.896,
                bottom + 2.814,
                0.461,
                0.069,
                0.332,
                (123, 128, 129),
            )


def build(m, key):
    s = REGISTER[key]
    house = Hartington(
        rows()[key], dict(s, wall="brick") if s["wall"] in ("buff", "ochre") else s
    )
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
