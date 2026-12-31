"""Swift Gardens including the four plots beside unnamed service ways."""

import json
import math
from functools import cache
from pathlib import Path

import shapely as sh
from city_bryanston import DARK, HEATH, REPORT, WHITE
from city_inkerman import Plot
from city_manor import shrub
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
    def hip(self):
        t, w, n = self.side, self.width, self.number
        main = self.shape.intersection(sh.box(-6, -0.1, 6, 9.632))
        tail = self.shape.difference(main)
        self.eave = (
            20.918 if n in ("1", "2") else 20.104 if n in ("5", "6") else 20.076
        ) - self.z
        self.high = (
            23.464 if n in ("1", "2") else 22.565 if n in ("5", "6") else 22.331
        ) - self.z
        prism(self, main, -1.457, self.eave, self.wall, "paint", roof=self.tile)
        prism(self, tail, -1.457, self.back, self.wall, "paint", roof=self.tile)
        outer = t * (w / 2 + 0.231)
        party = -t * (w / 2 + 0.035)
        a = (outer, -0.353, self.eave)
        c = (outer, 9.862, self.eave)
        d = (party, 9.862, self.eave)
        e = (party, -0.353, self.eave)
        p = (outer - t * 3.361, 4.765, self.high)
        q = (party, 4.765, self.high)
        for f in ([a, c, p], [c, d, q, p], [e, a, p, q]):
            self.poly(f if t > 0 else f[::-1], (111, 77, 59), "tile")
        self.box(0, -0.139, self.eave - 0.124, w + 0.223, 0.389, 0.138, WHITE)
        self.box(0, -0.321, self.eave - 0.088, w + 0.236, 0.098, 0.119, DARK)
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        opening(self, -t * 0.79, 0.121, 0.904, 1.594, 1.148, 2, 1, WHITE)
        self.angles.pop()

    def bow(self, x, z):
        self.box(x, -0.18, z - 0.034, 2.333, 0.493, 1.653, self.wall, "paint")
        self.box(x, -0.342, z - 0.041, 1.948, 0.455, 1.701, self.wall, "paint")
        opening(self, x, 0.581, z + 0.109, 1.981, 1.397, 2, 1, self.frame)
        for h in (-1, 1):
            self.angles.append((h * 1.069, x + h * 1.156, -0.321))
            opening(self, 0, 0.104, z + 0.109, 0.532, 1.397, 1, 1, self.frame)
            self.angles.pop()
        self.box(x, -0.297, z + 1.567, 2.844, 0.818, 0.086, WHITE)

    def garden(self):
        t, w, n, b = self.side, self.width, self.number, self.box
        if n in ("1", "2", "5", "6", "64", "66", "67"):
            for j in range(12):
                x = t * (w / 2 + 0.078)
                y = -5.476 + j * 0.435
                b(
                    x,
                    y,
                    self.surface(x, y) - 0.406,
                    0.18,
                    0.436,
                    1.071,
                    WHITE if n == "64" else HEATH,
                    "paint" if n == "64" else "brick",
                )
        if n in ("1", "2", "5", "6", "66", "67"):
            for j in range(9):
                y = -0.847 - 0.477 * j
                x = -t * 0.427
                if n not in ("67", "2"):
                    b(
                        x,
                        y,
                        self.surface(x, y) - 0.221,
                        3.876,
                        0.481,
                        0.265,
                        (94, 105, 61),
                    )
            if n in ("1", "5", "6", "66", "67"):
                for j in range(5):
                    x = -t * (1.822 - j * 0.633)
                    y = -3.787 + j * 0.174
                    shrub(
                        self,
                        x,
                        -y,
                        self.surface(x, y) - 0.138,
                        0.443 + j * 0.037,
                        1.725 if n == "66" else 1.278 if n == "67" else 0.706,
                    )
        if n == "64":
            y = -3.386
            x = -1.462
            z = self.surface(x, y)
            b(x, y, z - 0.38, 0.083, 0.112, 2.404, WHITE)
            b(x + 0.231, y, z + 1.352, 0.609, 0.083, 0.649, (38, 71, 109))
            b(x + 0.231, y - 0.062, z + 1.352, 0.602, 0.074, 0.125, WHITE)
        if n == "4":
            y = -2.713
            b(
                -1.491,
                y,
                self.surface(-1.491, y) - 0.317,
                1.574,
                4.378,
                0.379,
                (120, 122, 71),
            )
        if n == "2":
            x = 2.938
            b(x, -0.922, self.surface(x, -0.922), 0.467, 0.526, 0.921, (58, 89, 63))
        if n == "67":
            for j in range(2):
                x = 2.112 * j - 0.021
                y = -5.166
                z = self.surface(x, y)
                b(x, y, z - 0.34, 0.292, 0.316, 1.626, (147, 126, 88), "stone")
                for i in range(5):
                    b(x, y, z + 0.143 + i * 0.205, 0.301, 0.324, 0.026, (213, 204, 172))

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
        revised = n in ("1", "2", "4", "5", "6", "64", "66", "67")
        if n in ("1", "2", "5", "6", "66", "67"):
            self.hip()
        else:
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
                if n not in ("2", "64", "67", "66")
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
            opening(
                self,
                x,
                0.149,
                z + 0.723,
                2.392,
                1.249,
                4 if revised and n in ("4", "67") else 3,
                2,
                self.frame,
            )
            if revised:
                self.bow(x, self.eave - 1.735)
            else:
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
        if revised:
            self.garden()
        if n in ("3", "16"):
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
