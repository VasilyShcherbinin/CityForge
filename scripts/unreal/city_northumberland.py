"""Northumberland Road near Northam. Plans retain the original way IDs.

The evidence register uses address ranges on each side of the junctions
as locators. No model depends on a live website or external photograph.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_brintons import Brintons
from city_bryanston import ASH, COLOURS, DARK, HEATH, IVORY, REPORT, SLATE, WHITE
from city_college import College
from city_northbrook import Northbrook
from old_landmarks import tube
from precinct_north import logo

REGISTER = json.loads(Path("studies/city-pass/northumberland.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Northumberland(Brintons):
    def profile(self, row):
        Northbrook.profile(self, row)
        n = self.number
        # The first raised properties differ from the lower cottages
        # beyond. Fit the two-storey rear separately from the kitchen.
        if n in ("8", "10", "12", "14"):
            self.high = {"8": 9.061, "10": 9.535, "12": 9.953, "14": 10.023}[n]
            self.pitch = 0.491
            self.peak = 4.21
        elif n in ("24", "53"):
            self.high = 7.494
            self.peak = 4.866
            self.pitch = 0.146 if n == "24" else 0.051
            self.cut = 9.73 if n == "24" else 9.59
            self.tail = [(self.cut, self.depth, 6.284)]
        elif n == "15":
            self.peak = 4.154
            self.cut = 8.414
            self.high = 7.846
            self.pitch = 0.461
            self.tail = [(self.cut, self.depth, 5.712)]
        elif n == "67":
            self.tail = [(self.cut, 18.281, 5.414), (18.281, self.depth, 2.993)]
        elif n == "28":
            self.tail = [(self.cut, 16.575, 5.811), (16.575, self.depth, 3.246)]
        elif n == "45":
            self.tail = [
                (self.cut, 11.978, 3.286),
                (11.978, 14.186, 5.042),
                (14.186, self.depth, 2.862),
            ]
        self.eave = self.high - self.pitch * self.peak

    def hood(self, x, w, z):
        self.box(x, -0.491, z - 0.119, w, 0.988, 0.134, IVORY)
        self.poly(
            [
                (x - w / 2, -1.02, z),
                (x + w / 2, -1.02, z),
                (x + w / 2, 0.036, z + 0.569),
                (x - w / 2, 0.036, z + 0.569),
            ],
            self.tile,
            "tile",
        )
        for i in range(5):
            self.box(
                x, -0.989 + i * 0.197, z + 0.104 * i, w, 0.084, 0.047, self.tile, "tile"
            )
        for s in (-1, 1):
            u = x + s * (w / 2 - 0.126)
            self.poly(
                [(u, -0.918, z - 0.108), (u, 0, z - 0.728), (u, 0, z - 0.139)],
                HEATH,
                "brick",
            )

    def square_bay(self, x, z, w=2.421, depth=0.481):
        self.box(
            x,
            -depth * 0.5,
            z - 0.627,
            w + 0.197,
            depth + 0.055,
            3.003,
            self.panel,
            "paint",
        )
        self.light(x, depth + 0.058, z + 0.751, w, 1.426, 3)
        self.box(x, -depth * 0.52, z + 2.324, w + 0.313, depth + 0.274, 0.146, IVORY)
        self.box(x, -depth * 0.52, z + 2.438, w + 0.348, depth + 0.286, 0.09, SLATE)

    def front(self):
        n = self.number
        k = self.kind
        z = self.base
        x = self.x - self.hand * self.w * 0.173
        dx = self.x + self.hand * (self.w / 2 - 0.798)
        if n == "23":
            self.box(
                self.x, -0.029, -0.49, self.w, 0.074, 3.532, (199, 126, 113), "paint"
            )
        self.portal(dx, k in ("bay", "point", "square") and n not in ("8", "13", "30"))
        if k == "point":
            self.square_bay(x, z, 2.229, 0.582)
            College.gable(
                self, x, 2.581, z + 2.523, z + 3.282, WHITE, (142, 78, 52), -1
            )
        elif k == "bay":
            self.window_bay(x)
        elif k == "square":
            self.square_bay(x, z)
        elif k == "hood":
            self.light(x, 0.059, z + 0.746, 2.341, 1.392, 3)
            self.hood(self.x, self.w * 0.961, z + 2.446)
        else:
            self.light(x, 0.048, z + 0.782, 2.158, 1.274, 3)
        if n in ("8", "10", "12", "14"):
            self.trim(x, z + 3.573, 1.361, 1.543, 1)
            self.light(dx, 0.041, z + 3.59, 0.815, 1.212, 1)
            if n in ("12", "14"):
                self.light(x, 0.049, z + 5.934, 1.142, 0.878, 1)
        elif n in ("24", "53", "72"):
            for s in (-1, 1):
                self.light(self.x + s * self.w * 0.231, 0.041, 3.63, 1.271, 1.319)
        elif n in ("13", "22", "28", "30", "43", "45", "49", "64", "66", "68", "74"):
            self.light(x, 0.049, 3.584, 1.93, 1.008 if n == "45" else 1.207, 3)
            if n in ("28", "68"):
                self.leaded(x, 0.152, 3.594, 1.911, 1.168)
                self.leaded(x, 0.162, z + 0.757, 2.32, 1.351)
        else:
            self.trim(x, 3.52, 1.271, 1.416, 1)
        tube(
            self,
            self.x - self.hand * (self.w / 2 - 0.061),
            -0.093,
            [(-0.361, 0.053), (self.eave, 0.053)],
            DARK,
            8,
        )
        if n in ("18", "20", "30", "44", "46", "48", "64", "66", "68"):
            px = self.x - self.hand * (self.w * 0.388)
            self.box(px, -0.166, 3.189, 0.054, 0.374, 0.071, DARK)
            for a, b in pairwise(np.linspace(0, math.tau, 13)):
                self.poly(
                    [
                        (px, -0.245, 3.354),
                        *(
                            (
                                px + 0.252 * math.cos(t),
                                -0.355,
                                3.354 + 0.216 * math.sin(t),
                            )
                            for t in (a, b)
                        ),
                    ],
                    (78, 82, 85),
                    "paint",
                )
        self.yard(x)
        if self.skew:
            self.angles.pop()
        if self.hand == 1 and n not in ("24", "53", "28", "64", "66"):
            self.flue(self.x - self.w * 0.408)

    def yard(self, x):
        n = self.number
        w = self.w * 0.614
        y = -2.452
        z = self.surface(x, y)
        c = IVORY if n in ("44", "46", "48") else ASH if n == "18" else HEATH
        role = "brick" if c == HEATH else "stone"
        self.box(x, y, z - 0.367, w, 0.223, 0.932, c, role)
        self.box(x, y, z + 0.528, w, 0.266, 0.106, c, role)
        if n == "46":
            for i in range(10):
                for j in range(2):
                    self.box(
                        x + (i - 4.5) * w / 10,
                        y,
                        z + 0.601 + j * 0.233,
                        0.135,
                        0.172,
                        0.235,
                        WHITE,
                    )
            for h in (0.817, 1.03):
                self.box(x, y, z + h, w, 0.212, 0.049, WHITE)
        if n in ("8", "21", "27", "37", "44", "56", "64", "66"):
            for j in range(15):
                u = x + (j - 7) * w / 16
                self.box(u, y, z + 0.527, 0.029, 0.037, 0.481, DARK)
            self.box(x, y, z + 0.946, w, 0.053, 0.041, DARK)
        if n in ("13", "15", "21", "35", "70"):
            for j in range(5):
                u = x + (j - 2) * 0.417
                h = z + 1.281 + 0.163 * math.cos(j)
                tube(
                    self,
                    u,
                    -1.711,
                    [(z - 0.154, 0.197), (h - 0.48, 0.421), (h, 0.181)],
                    (60 + j * 4, 99, 52),
                    9,
                    "paint",
                )
        if n in ("13", "18", "28", "30", "37", "48", "58", "68", "72", "74"):
            for j in range(2 if n in ("13", "18", "28", "58", "68") else 1):
                u = x + (j - 0.5) * 0.617
                h = self.surface(u, -1.63)
                self.box(u, -1.631, h - 0.088, 0.511, 0.538, 0.967, COLOURS["green"])
                self.box(
                    u,
                    -1.631,
                    h + 0.819,
                    0.559,
                    0.592,
                    0.091,
                    (51, 82, 121) if j else COLOURS["green"],
                )
        if n in ("18", "44", "48", "66"):
            h = self.surface(x, -3.137)
            tube(self, x, -3.137, [(h - 0.191, 0.042), (h + 2.579, 0.042)], DARK, 9)
            self.box(x, -3.151, h + 2.163, 0.415, 0.069, 0.361, IVORY)
            self.box(x - 0.11, -3.195, h + 2.369, 0.124, 0.039, 0.134, (41, 76, 139))
        if n == "64":
            # Street bin sits off the front path, just beyond the name plate.
            px = x + 1.292
            h = self.surface(px, -3.747)
            self.box(px, -3.747, h - 0.096, 0.526, 0.516, 1.058, (36, 58, 87))
            self.box(px, -3.747, h + 0.938, 0.555, 0.537, 0.131, (47, 71, 103))
            self.box(px, -4.012, h + 0.734, 0.396, 0.041, 0.113, DARK)
            for s in (-1, 1):
                self.box(x + s * 0.817, y - 0.291, z - 0.266, 0.089, 0.098, 1.201, DARK)
            self.box(x, y - 0.292, z + 0.601, 1.752, 0.107, 0.326, IVORY)
            logo(
                self,
                "NORTHUMBERLAND RD",
                x,
                -y + 0.37,
                z + 0.831,
                1.61,
                0.131,
                DARK,
                IVORY,
            )


def build(m, key):
    b = Northumberland(rows()[key], REGISTER[key])
    b.shell()
    b.front()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
