"""Swift Gardens including the four plots beside unnamed service ways."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import DARK, HEATH, REPORT, WHITE
from city_inkerman import Plot
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/gardens.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Gardens(Terrace):
    def draw(self):
        t, n, w, b = self.side, self.number, self.width, self.box
        if n == "G":
            prism(self, self.shape, -1.14, 2.204, HEATH, "brick", roof=DARK)
            b(0, -0.062, -0.137, w - 0.34, 0.16, 2.144, (96, 99, 87))
            return
        self.wall = {
            "2": (182, 175, 162),
            "3": (181, 167, 141),
            "5": (226, 217, 194),
            "64": (219, 195, 144),
            "67": (204, 186, 163),
            "16": (42, 99, 77),
            "17": (218, 209, 172),
        }.get(n, WHITE)
        self.role = "paint"
        self.frame = (91, 65, 49) if n in ("3", "67") else WHITE
        self.envelope()
        z = self.surface(0, -0.436) + 0.212
        x = -t * 0.327
        self.panel = self.wall
        front_gable = n in ("E14", "E15", "16", "17")
        if front_gable:
            self.base = z
            self.bay(x, 3.186, self.eave)
            Plot.gable(self, x, 3.561, self.eave, 1.206, 0.731, WHITE)
            if n == "E15":
                for j in range(6):
                    b(x, -0.657, z + 2.132 + j * 0.174, 2.317, 0.069, 0.152, WHITE)
        else:
            deep = n in ("3", "65")
            plinth = (
                HEATH
                if n not in ("2", "64", "67")
                else (166, 131, 114)
                if n == "67"
                else self.wall
            )
            b(
                0,
                -0.029,
                z - 0.655,
                w - 0.019,
                0.137,
                2.848 if deep else 1.372,
                plinth,
                "brick" if plinth == HEATH else "paint",
            )
            opening(self, x, 0.149, z + 0.723, 2.392, 1.249, 3, 2, self.frame)
            mid = z + 2.977
            b(x, -0.194, mid - 0.116, 2.51, 0.529, 1.655, self.wall, "paint")
            opening(self, x, 0.466, mid + 0.104, 2.13, 1.166, 2, 1, self.frame)
            for hand in (-1, 1):
                self.angles.append((hand * 1.074, x + hand * 1.221, -0.249))
                opening(self, 0, 0.127, mid + 0.104, 0.368, 1.163, 1, 1, self.frame)
                self.angles.pop()
            b(x, -0.212, mid + 1.481, 2.919, 0.853, 0.114, DARK)
        b(
            t * (w / 2 - 0.094),
            -0.129,
            z - 0.541,
            0.081,
            0.084,
            self.eave - z + 0.548,
            DARK,
        )
        if t == 1:
            Plot.chimney(self, -w / 2 + 0.309)
        self.angles.append((t * math.pi / 2, t * w / 2, 3.388))
        self.entry(0, -0.081, 1.106, 0.099)
        opening(self, 0, 0.126, 3.533, 0.801, 1.091, 1, 1, WHITE)
        self.angles.pop()
        q = -4.589
        if n in ("1", "2", "3", "5", "6", "64", "16"):
            b(
                x,
                q,
                self.surface(x, q) - 0.255,
                3.543,
                0.219,
                1.123,
                WHITE if n == "64" else HEATH,
                "paint" if n == "64" else "brick",
            )
        if n in ("4", "65", "67", "17"):
            for j in range(11):
                py = -0.267 - j * 0.492
                px = t * 0.936 if n in ("67", "4") else 0
                b(
                    px,
                    py,
                    self.surface(px, py) - 0.316,
                    2.626 if px else w - 0.061,
                    0.499,
                    0.377,
                    (201, 186, 159) if n == "65" else (137, 127, 114),
                    "stone",
                )


def build(m, key):
    s = REGISTER[key]
    home = Gardens(rows()[key], dict(s, wall="cream", door="white"))
    home.draw()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
