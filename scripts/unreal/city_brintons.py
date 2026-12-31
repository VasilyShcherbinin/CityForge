"""Brintons Road, St Mary's. Individually fitted street fronts and roof sections.

Way IDs control replacement. Projected road points and party-wall counts
suggest the numbering of the unaddressed plots but do not prove it.
"""

import itertools
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, COLOURS, DARK, HEATH, IVORY, REPORT, SLATE, WHITE
from city_college import College
from city_northbrook import Northbrook
from old_landmarks import tube
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/brintons.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Brintons(Northbrook):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        if self.number == "84":
            self.wall = (198, 144, 85)
            self.role = "brick"
        if self.number == "24":
            self.frame = (103, 57, 46)
        # The western shops and three skewed houses need an independent
        # front frame. Keep the roof axes aligned to their party walls.
        self.skew = None
        if self.w < 0.5:
            a, b = max(
                zip(self.q[:-1], self.q[1:], strict=True),
                key=lambda pair: pair[1][0] - pair[0][0],
            )
            self.skew = (math.atan2(*(b - a)[::-1]), *(a + b) / 2)
            self.w = np.linalg.norm(b - a)
            self.x = 0

    def profile(self, r):
        super().profile(r)
        if self.kind in ("block", "return"):
            self.cut = self.depth
            self.tail = []
            self.peak = self.depth / 2
            self.high = {
                "S1": 9.414,
                "S2": 9.692,
                "S3": 9.607,
                "S4": 9.310,
                "S9": 10.018,
            }[self.number]
            self.pitch = 0.257 if self.number in ("S1", "S9") else 0.1
            self.eave = self.high - self.peak * self.pitch
        if self.number == "S8":
            self.peak = 7.831
            self.high = 7.52
            self.pitch = 0.218
            self.eave = self.high - self.peak * self.pitch

    def shell(self):
        # Eaves trim follows the true slanted edge below.
        if self.skew:
            width = self.w
            main = self.shape.intersection(sh.box(-40, -1, 40, self.cut))
            prism(
                self,
                main,
                -1.24,
                self.high,
                self.wall,
                self.role,
                1,
                self.peak,
                self.pitch,
                self.tile,
            )
            for y, end, h in self.tail:
                part = self.shape.intersection(sh.box(-40, y, 40, end))
                prism(self, part, -1.24, h, self.wall, self.role, roof=SLATE)
            for a, b in itertools.pairwise(self.q):
                if a[0] - b[0] < 1.6 or a[1] < 2:
                    continue
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                self.light(0, 0.052, 0.761, 1.201, 1.311)
                self.angles.pop()
            self.angles.append(self.skew)
            self.box(0, -0.066, self.eave - 0.104, width, 0.219, 0.127, IVORY)
            self.box(0, -0.132, self.eave + 0.011, width, 0.215, 0.093, DARK)
        else:
            super().shell()

    def larger(self):
        floors = 2 if self.kind == "pair" else 3
        count = max(2, round(self.w / 2.26))
        for j in range(count):
            x = self.x + (j + 0.5 - count / 2) * self.w / count
            entry = (j == 0 or j == count - 1) if floors == 2 else j == count // 2
            if entry:
                self.portal(x, False)
                self.box(x, -0.38, 2.403, 1.76, 0.872, 0.106, IVORY)
            else:
                self.light(x, 0.056, 0.654, 1.634, 1.576, 3)
            for i in range(1, floors):
                self.light(x, 0.052, 0.673 + i * 2.642, 1.534, 1.428, 2)
        if floors == 3:
            if self.kind == "block":
                # Muted green spandrel strip between narrow lights in the
                # nearby flats. The precise glazing pattern is uncertain.
                px = self.x + (0.5 - count / 2) * self.w / count
                for h in (2.26, 4.783, 7.404):
                    self.box(
                        px, -0.079, h, 1.512, 0.171, 0.932, (104, 112, 78), "paint"
                    )
                self.box(
                    self.x, -3.121, -0.491, self.w * 0.741, 0.254, 1.303, HEATH, "brick"
                )
                for j in range(-2, 3):
                    px = self.x + j * self.w * 0.128
                    h = self.surface(px, -2.328)
                    tube(
                        self,
                        px,
                        -2.328,
                        [
                            (h, 0.185),
                            (h + 0.874, 0.602),
                            (h + 1.733 + 0.263 * math.sin(j), 0.183),
                        ],
                        (56 + 4 * j, 89, 46),
                        9,
                        "paint",
                    )
            for i in (1, 2):
                self.box(self.x, -0.111, 2.642 * i, self.w, 0.227, 0.112, ASH)
            for sign in (-1, 1):
                self.box(
                    self.x + sign * (self.w / 2 - 0.129),
                    -0.143,
                    -0.544,
                    0.243,
                    0.302,
                    self.eave + 0.472,
                    HEATH,
                    "brick",
                )
        if self.skew:
            self.angles.pop()

    def boundary(self, x):
        n = self.number
        if n != "28":
            w = self.w * 0.632
            y = -2.588
            z = self.surface(x, y)
            c = ASH if n == "22" else HEATH
            self.box(x, y, z - 0.516, w, 0.238, 1.112, c, "brick")
            self.box(x, y, z + 0.571, w, 0.251, 0.082, c, "brick")
            for i in (-1, 1):
                self.box(
                    x + i * (w / 2 - 0.143),
                    y,
                    z - 0.436,
                    0.274,
                    0.302,
                    1.268,
                    HEATH,
                    "brick",
                )
            if n == "22":
                for i in range(9):
                    self.box(
                        x + (i - 4) * w / 10, y, z + 0.591, 0.024, 0.055, 0.353, DARK
                    )
                self.box(x, y, z + 0.934, w, 0.061, 0.034, DARK)
                # Street name plate on the grey garden wall. Do not bake
                # unreadable text from the listing into the geometry.
                self.box(x, y - 0.174, z + 0.527, 1.44, 0.066, 0.289, DARK)
                self.box(x, y - 0.202, z + 0.558, 1.374, 0.031, 0.215, IVORY)
                for sign in (-1, 1):
                    self.box(
                        x + sign * 0.682,
                        y - 0.166,
                        z - 0.275,
                        0.061,
                        0.084,
                        1.074,
                        DARK,
                    )
            if n == "24":
                for j in range(5):
                    u = x + (j - 2) * 0.382
                    h = self.surface(u, -1.93)
                    tube(
                        self,
                        u,
                        -1.93,
                        [
                            (h, 0.21),
                            (h + 0.766, 0.443),
                            (h + 1.116 + 0.121 * math.cos(j), 0.197),
                        ],
                        (72 + 4 * j, 97 + j, 52),
                        8,
                        "paint",
                    )
            if n == "32":
                h = self.surface(x, -3.67)
                tube(
                    self,
                    x,
                    -3.67,
                    [
                        (h - 0.22, 0.074),
                        (h + 0.778, 0.072),
                        (h + 0.819, 0.094),
                        (h + 0.873, 0.041),
                    ],
                    DARK,
                    12,
                )
            if n in ("40", "104", "116"):
                h = self.surface(x, -3.019)
                tube(self, x, -3.019, [(h - 0.132, 0.029), (h + 2.473, 0.029)], DARK, 8)
                self.box(x, -3.019, h + 1.912, 0.387, 0.041, 0.561, WHITE)
                self.box(
                    x - 0.098, -3.048, h + 2.312, 0.128, 0.026, 0.128, (50, 81, 119)
                )
                for i in range(3):
                    self.box(x, -3.048, h + 2.016 + i * 0.072, 0.27, 0.025, 0.016, DARK)
        else:
            self.box(
                self.x + self.w * 0.47,
                -1.253,
                -0.469,
                0.173,
                2.518,
                1.129,
                IVORY,
                "paint",
            )
        bins = {
            "28": 4,
            "30": 2,
            "32": 2,
            "34": 2,
            "36": 1,
            "38": 2,
            "40": 2,
            "82": 2,
            "84": 2,
            "86": 1,
            "106": 2,
            "118": 1,
        }.get(n, 0)
        for j in range(bins):
            u = x + (j - (bins - 1) * 0.5) * 0.602
            h = self.surface(u, -1.856)
            c = COLOURS["green"] if j % 2 == 0 else (59, 82, 58)
            self.box(u, -1.856, h - 0.094, 0.539, 0.517, 0.976, c)
            self.box(u, -1.856, h + 0.872, 0.565, 0.547, 0.081, c)
            for s in (-1, 1):
                self.box(u + s * 0.229, -1.702, h - 0.032, 0.072, 0.152, 0.167, DARK)

    def leaded(self, x, d, z, w, h):
        """Diagonal glazing bars clipped to the central pane."""
        for sign in (-1, 1):
            for j in range(-14, 15):
                b = j * 0.194
                lo = max(-w * 0.5, -h * 0.5 - b)
                hi = min(w * 0.5, h * 0.5 - b)
                if hi - lo < 0.051:
                    continue
                self.poly(
                    [
                        (x + t, -d, z + h * 0.5 + sign * (t + b) + offset)
                        for t, offset in (
                            (lo, -0.009),
                            (hi, -0.009),
                            (hi, 0.009),
                            (lo, 0.009),
                        )
                    ],
                    ASH,
                    "plain",
                )

    def terrace(self):
        n = self.number
        k = self.kind
        x = self.x - self.hand * self.w * 0.178
        dx = self.x + self.hand * (self.w * 0.5 - 0.806)
        if n == "86":
            self.box(self.x, -0.027, -0.381, self.w, 0.066, 3.348, WHITE, "paint")
        if n == "118":
            self.angles.append((0, 0, -0.524))
            self.box(
                self.x, 0.288, -0.473, self.w - 0.166, 0.581, 3.065, IVORY, "paint"
            )
        self.portal(dx, k not in ("hood", "porch", "diamond"))
        if n in ("24", "26", "38"):
            self.angles.append((0, 0, -0.012))
            College.arch_trim(
                self, dx, COLOURS["buffbrick"] if n == "24" else DARK, 0.768
            )
            self.angles.pop()
        if k in ("porch", "diamond"):
            self.kind = "flat"
        elif k == "hood":
            self.kind = "bay"
        if k == "hood":
            # No separate pointed tile cap below the full porch at 106.
            points = [(-1.31, 0), (-0.773, -0.67), (0.773, -0.67), (1.31, 0)]
            for i, (a, b) in enumerate(itertools.pairwise(points)):
                vx, vy = np.subtract(b, a)
                w = math.hypot(vx, vy)
                self.angles.append(
                    (math.atan2(vy, vx), x + (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                )
                self.box(0, 0.086, -0.386, w + 0.029, 0.224, 2.931, self.wall, "brick")
                self.light(0, 0.084, self.base + 0.804, w - 0.15, 1.466, 1)
                self.angles.pop()
        else:
            self.window_bay(x)
        self.kind = k
        if n == "118":
            self.leaded(x, 0.201, self.base + 0.786, 2.418, 1.381)
            self.angles.pop()
            for px in (-1.617, -0.306):
                self.box(px, -0.081, 4.801, 0.142, 0.154, 0.237, (150, 43, 32))
        if n in ("32", "106"):
            self.leaded(x, 0.879, self.base + 0.803, 1.419, 1.455)
        if k in ("hood", "porch"):
            s = self.w / 2
            self.poly(
                [
                    (-s, -1.1, 2.648),
                    (s, -1.1, 2.648),
                    (s, 0.031, 3.158),
                    (-s, 0.031, 3.158),
                ],
                self.tile,
                "tile",
            )
            self.box(0, -1.012, 2.539, self.w, 0.184, 0.138, DARK)
        if k == "diamond":
            for j in range(-3, 4):
                for sign in (1, -1) if abs(j) < 3 else (1,):
                    self.box(
                        x + 0.156 * j,
                        -0.051,
                        3.11 + sign * (3 - abs(j)) * 0.095,
                        0.163,
                        0.124,
                        0.099,
                        (102, 101, 98),
                        "brick",
                    )
        if n == "28":
            for s in (-1, 1):
                self.light(self.x + s * self.w * 0.246, 0.041, 3.609, 1.291, 1.304, 2)
        elif n in ("30", "32", "34", "36", "106", "118"):
            self.light(x, 0.053, 3.559, 2.053, 1.312, 3)
            if n in ("32", "106", "118"):
                self.leaded(x, 0.162, 3.567, 2.033, 1.286)
        else:
            self.trim(x, 3.537, 1.252, 1.426, 1)
        if n in ("26", "32", "34", "38", "40", "84", "104", "106", "118"):
            px = self.x + {
                "32": 0.315,
                "38": 1.527,
                "106": 1.967,
                "104": -1.803,
                "118": -1.584,
            }.get(n, self.hand * -1.723)
            self.box(px, -0.161, 3.083, 0.061, 0.318, 0.091, DARK)
            angles = np.linspace(0, math.tau, 14)
            for a, b in itertools.pairwise(angles):
                self.poly(
                    [
                        (px, -0.26, 3.253),
                        *(
                            (
                                px + 0.264 * math.cos(t),
                                -0.354,
                                3.253 + 0.211 * math.sin(t),
                            )
                            for t in (a, b)
                        ),
                    ],
                    DARK,
                    "paint",
                )
        if self.hand > 0:
            self.flue(self.x - self.w * 0.397)
        tube(
            self,
            self.x - self.hand * (self.w / 2 - 0.074),
            -0.103,
            [(-0.422, 0.055), (self.eave, 0.055)],
            DARK,
            8,
        )
        self.boundary(x)
        if self.skew:
            self.angles.pop()


def build(m, key):
    b = Brintons(rows()[key], REGISTER[key])
    b.shell()
    if b.kind in ("block", "pair", "return"):
        b.larger()
    elif b.kind == "wing":
        b.portal(b.x, False)
        b.light(b.x, 0.058, 3.524, 1.339, 1.254)
        for z in (0.758, 3.515):
            b.light(-1.327, -3.832, z, 1.378, 1.236)
    else:
        b.terrace()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
