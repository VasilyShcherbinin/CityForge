"""Orchard Place. Surveyed heights above v2 datum, local to each selected frontage."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import Row
from city_orchardlane import EARTH, INK, PALE, SLATE, WHITE
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/orchardplace.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
SAND = (199, 175, 128)
ASH = (155, 156, 152)
DARK = (74, 69, 63)
RED = (161, 74, 44)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


class Place(Row):
    def rail(self, x, d, z, w):
        self.box(x, -d, z, w, 0.051, 0.925, (127, 142, 146), "glass")
        for height in (z, z + 0.894):
            self.box(x, -d, height, w + 0.061, 0.076, 0.061, SLATE, "paint")
        for a in np.linspace(x - w / 2, x + w / 2, math.ceil(w / 1.84) + 1):
            self.box(a, -d, z, 0.055, 0.083, 0.973, INK, "paint")

    def balcony(self, x, d, z, w, span=1.02):
        self.box(
            x, -d - span / 2, z - 0.133, w + 0.093, span + 0.192, 0.17, INK, "paint"
        )
        self.rail(x, d + span, z, w)
        for i in (-1, 1):
            self.box(
                x + w * 0.5 * i,
                -d - span * 0.5,
                z,
                0.052,
                span,
                0.91,
                (128, 145, 159),
                "glass",
            )
            self.box(
                x + w * 0.5 * i,
                -d - span * 0.5,
                z + 0.91,
                0.077,
                span,
                0.068,
                SLATE,
                "paint",
            )
        self.light(x, z + 0.041, min(w - 0.118, 2.35), 2.198, d + 0.033, WHITE, 3)

    def shutter(self, x, d, w, h):
        self.panel(x, d, 0.018, w, h, INK)
        for z in np.arange(0.113, h - 0.05, 0.155):
            self.panel(x, d + 0.014, z, w - 0.205, 0.144, ASH)

    def shed(self):
        prism(self, self.plan, -0.55, self.h, EARTH, "brick", roof=SLATE)
        self.box(
            self.w / 2,
            -0.047,
            self.h - 0.14,
            self.w + 0.109,
            0.141,
            0.176,
            PALE,
            "paint",
        )
        self.shutter(self.w / 2, 0.071, 2.42, 2.154)
        self.pole(0.18, -0.075, 0.048, -0.241, self.h, INK, 8)
        if self.n == "1362":
            self.hedge(0.182, 0.497, 0.638)
        else:
            self.light(4.474, 1.38, 0.759, 0.592, 0.064, PALE, 2)

    def works(self):
        n = self.n
        if n in ("2082", "2118"):
            roof = (103, 98, 89)
            prism(
                self,
                self.plan,
                -0.79,
                self.h,
                EARTH,
                "brick",
                axis=0,
                ridge=5.161,
                rise=0.434,
                roof=roof,
            )
            for y in np.arange(2.64, 16.24, 5.32):
                for x in (1.892, 7.401):
                    self.poly(
                        [
                            (i, j, self.h - abs(i - 5.161) * 0.434 + 0.052)
                            for i, j in (
                                (x, y),
                                (x + 1.1, y),
                                (x + 1.1, y + 1.65),
                                (x, y + 1.65),
                            )
                        ],
                        (173, 173, 155),
                        "glass",
                    )
            # Geograph 4737176 shows two main openings in total across the
            # pair. Small high lights occupy the wall between the two bays.
            x = 5.129
            w = 3.427 if n == "2082" else 3.753
            self.panel(x, 0.061, -0.218, w, 3.685, (45, 42, 39))
            self.panel(x, 0.082, 3.461, w + 0.38, 0.188, PALE)
            self.panel(x, 0.107, 3.798, w * 0.681, 0.387, DARK)
            self.panel(x, 0.143, 3.947, w * 0.549, 0.071, SAND)
            for side in (-1, 1):
                jamb = x + side * (w * 0.5 + 0.103)
                self.box(jamb, -0.086, -0.381, 0.238, 0.253, 4.076, EARTH, "brick")
                for z in (0.604, 1.283, 2.114, 2.783, 3.283):
                    self.panel(jamb, 0.223, z, 0.305, 0.134, PALE)
            for i in (-1, 1):
                self.panel(x + i * w * 0.25, 0.147, 0.042, w * 0.46, 3.304, DARK)
            self.pole(0.231, -0.146, 0.071, -0.453, 4.119, INK, 8)
            if n == "2118":
                self.panel(11.296, 0.055, -0.349, 2.889, 4.251, WHITE)
                self.light(11.338, 1.344, 1.977, 1.23, 0.107, INK)
                self.panel(11.389, 0.087, 3.053, 1.573, 0.467, PALE)
                self.panel(11.347, 0.133, 3.213, 1.081, 0.097, EARTH)
                self.light(1.936, 1.647, 1.341, 0.942, 0.081, SAND)
            else:
                self.light(10.912, 1.665, 1.412, 0.937, 0.079, SAND)
                self.light(1.493, 1.287, 1.061, 1.847, 0.083, INK)
            return
        if n == "2175":
            low = self.plan.intersection(sh.box(-10, -2, -4.512, 20))
            side = self.plan.intersection(sh.box(8.833, -2, 17, 20))
            prism(self, low, -0.66, 3.162, ASH, roof=SLATE)
            prism(self, side, -0.66, 3.91, PALE, roof=ASH)
            prism(
                self,
                self.plan - low - side,
                -0.66,
                self.h,
                PALE,
                axis=0,
                ridge=3.837,
                rise=0.522,
                roof=(105, 104, 96),
            )
            # Low front office is clad in horizontal metal sheets.
            for z in np.arange(0.187, 4.057, 0.192):
                self.panel(-2.243, -1.198, z, 4.396, 0.048, ASH)
            self.box(4.233, -0.121, 4.048, 8.632, 0.331, 0.163, PALE, "paint")
            for z in np.arange(4.192, 6.46, 0.149):
                half = (6.538 - z) / 0.522
                self.panel(3.837, 0.043, z, 2 * min(3.822, half), 0.029, ASH)
            self.panel(4.37, 0.06, -0.23, 8.654, 4.285, DARK)
            self.panel(2.11, 0.103, 0.238, 4.047, 3.773, (112, 128, 129), "glass")
            for x in np.arange(0.154, 4.145, 0.31):
                self.panel(x, 0.143, 0.263, 0.043, 3.805, INK)
            for z in np.arange(0.268, 4.05, 0.318):
                self.panel(2.12, 0.147, z, 4.142, 0.041, INK)
            for x in (0.121, 4.279, 8.523):
                self.box(x, -0.091, -0.297, 0.284, 0.333, 4.405, EARTH, "brick")
            self.panel(3.97, 0.104, 4.677, 3.132, 0.698, WHITE)
            self.panel(3.97, 0.129, 4.887, 2.173, 0.27, (150, 121, 72))
            self.shutter(-6.458, 0.827, 3.236, 2.632)
            for x in (-3.5, -2.28, -1.06):
                self.light(x, 1.327, 0.923, 0.986, -1.168, INK)
            self.shutter(11.578, -4.182, 4.941, 2.812)
            return
        link = self.plan.intersection(sh.box(-1, -2, 7.51, 12))
        prism(self, link, -0.571, 3.311, PALE, roof=ASH)
        prism(self, self.plan - link, -0.62, 3.742, ASH, roof=(142, 141, 137))
        self.shutter(3.801, 0.064, 5.692, 2.65)
        self.panel(3.938, 0.062, 2.852, 7.321, 0.37, ASH)
        self.light(11.418, 1.368, 5.212, 1.269, 0.065, PALE, 6)
        self.pole(0.174, -0.082, 0.064, -0.258, 3.254, ASH, 8)
        self.panel(3.811, 0.094, 2.708, 5.715, 0.139, SLATE)
        self.box(11.448, -0.048, 3.457, 7.496, 0.194, 0.294, PALE, "paint")

    def terrace(self):
        if self.n == "2043":
            tail = self.plan.intersection(sh.box(-2, 7.92, 15, 15))
            prism(self, self.plan - tail, -0.913, self.h, RED, "brick")
            prism(self, tail, -0.566, 13.025, RED, "brick")
            self.box(3.518, 2.456, self.h - 0.227, 7.143, 7.936, 0.294, ASH, "paint")
            self.hedge(3.012, 6.512, 2.061)
            self.pole(1.989, -1.376, 0.067, -0.171, self.h, PALE, 8)
            for i in range(4):
                z = i * 2.871
                self.light(6.946, z + 0.947, 0.851, 1.109, 0.081, WHITE, 1)
                self.light(4.447, z + 0.94, 1.484, 1.178, 0.083, WHITE, 2)
                self.balcony(1.86, 0.062, z + 0.153, 3.25, 1.319) if i else self.light(
                    1.716, 0.342, 2.94, 2.35, 0.043, INK, 3
                )
            self.angles.append((-math.pi / 2, -0.048, 7.319))
            for i in range(4):
                self.light(1.684, i * 2.871 + 0.679, 1.195, 1.751, 0.118, WHITE)
                self.light(5.513, i * 2.871 + 0.761, 2.298, 1.489, 0.104, WHITE, 3)
            self.angles.pop()
        elif self.n == "1992":
            tower = self.plan.intersection(sh.box(0.04, -0.2, 4.241, 6.371))
            prism(self, self.plan - tower, -0.721, 13.743, (156, 122, 87), "brick")
            prism(self, tower, -0.721, self.h, SAND, "brick")
            self.box(2.154, 3.307, self.h - 0.027, 4.438, 6.848, 0.165, INK, "paint")
            for z in np.arange(1.47, 16.5, 2.936):
                self.light(1.873, z, 0.719, 0.78, 0.14, INK, 1)
            for j in range(5):
                z = j * 2.676
                self.light(-4.393, z + 0.841, 1.992, 1.198, -1.585, WHITE, 2)
                for x, d in ((-1.64, -1.575), (6.443, -1.291)):
                    if j:
                        self.balcony(x, d, z + 0.197, 2.525, 1.239)
                    else:
                        self.light(x, 0.259, 1.879, 1.988, d, WHITE)
            self.hedge(-2.58, 5.89, -0.578)
        else:
            step = self.plan.intersection(sh.box(-20, -1, -4.027, 24))
            wings = self.plan.intersection(sh.box(-4.027, 13.612, 30, 23))
            prism(self, step, -0.641, 16.758, RED, "brick")
            prism(self, wings, -0.671, 16.983, SAND, "brick")
            prism(self, self.plan - step - wings, -0.656, self.h, (214, 189, 139))
            self.panel(-2.053, -1.317, 2.719, 4.126, 14.102, RED, "brick")
            self.panel(21.424, 0.387, 3.371, 6.64, 13.423, RED, "brick")
            self.box(
                7.154, -0.219, 3.807, 14.26, 0.612, 15.794, (182, 186, 191), "paint"
            )
            self.box(7.045, 0.71, 19.629, 15.804, 3.353, 0.298, SLATE, "paint")
            for x in np.arange(0.152, 14.227, 1.479):
                self.panel(x, 0.531, 3.869, 0.022, 15.681, ASH)
            for j in range(5):
                z = j * 3.045 + 4.274
                self.panel(7.194, 0.532, z - 0.36, 14.124, 0.03, ASH)
                for x in (1.004, 4.106, 10.139, 13.35):
                    self.light(x, z + 0.407, 1.389, 1.391, 0.573, WHITE)
            for x in (3.518, 10.641):
                self.light(x, 1.472, 2.937, 1.582, 0.084, INK, 3)
            for x, d in ((-2.081, -1.319), (16.33, -0.216), (19.699, 0.432)):
                for j in range(4):
                    self.balcony(x, d, 4.11 + j * 3.12, 2.227)
            for j in range(5):
                self.light(23.119, 4.372 + j * 3.136, 0.872, 1.01, 0.446, WHITE, 1)
                self.light(-9.805, 3.687 + j * 2.729, 1.154, 1.162, -2.042, WHITE)
                if j < 4:
                    self.balcony(-6.187, -2.032, 3.754 + j * 3.053, 2.177)
            for x, d in ((-0.944, -1.238), (16.181, -0.226)):
                self.light(x, 0.046, 1.939, 2.585, d, INK)
                self.box(x, -d - 0.542, 2.782, 4.074, 1.459, 0.173, SLATE, "paint")
            self.panel(-7.32, -2.058, -0.19, 5.366, 3.158, INK)
            for x in np.arange(-9.935, -4.731, 0.187):
                self.panel(x, -2.031, 0.103, 0.046, 2.6, SLATE)
            self.lamp(8.279, 1.805)
            self.hedge(7.08, 2.315, 0.652)
            for j in range(6):
                for x in (3.122, 6.721, 10.087):
                    self.angles.append((math.pi / 2, 24.859, 0))
                    self.light(x, j * 3.11 + 1.081, 1.616, 1.412, 0.081, INK)
                    self.angles.pop()

    def heights(self):
        p = self.plan
        prism(self, p, -0.87, 9.41, WHITE)
        pent = p.intersection(sh.box(0.123, 1.762, 23.5, 10.041)).union(
            p.intersection(sh.box(10.79, 7.62, 16.051, 14.33))
        )
        prism(self, pent, 9.382, self.h, PALE)
        for a, b in pairwise(pent.exterior.coords):
            self.poly(
                [
                    (*a, self.h - 0.195),
                    (*b, self.h - 0.195),
                    (*b, self.h + 0.072),
                    (*a, self.h + 0.072),
                ],
                INK,
                "paint",
            )
        for x in (1.68, 5.029, 7.737, 10.395, 15.911, 18.706, 21.41, 24.246):
            for z in (3.95, 6.873):
                self.light(x, z, 1.367, 1.812, 0.088, INK)
                self.panel(x, 0.04, z - 0.847, 1.869, 0.092, PALE)
            if x < 23:
                self.light(x, 10.124, 1.719, 1.631, -1.691, INK)
            self.light(x, 0.554, 1.061, 1.743, 0.056, INK, 1)
        for x in (3.529, 11.628, 14.621, 22.519):
            self.box(x, -0.131, 2.892, 0.251, 0.312, 6.432, WHITE, "paint")
        self.rail(12.04, -0.297, 9.404, 23.986)
        self.light(12.814, 0.05, 1.45, 2.484, 0.079, INK)
        self.lamp(20.443, 1.186)
        # The two faces of the angled, projecting rear stair are independently glazed.
        for j in (0, 1, 2, 3, 4, 5, 9, 10, 13):
            a, b = self.local_edges[j]
            dx, dy = b - a
            w = math.hypot(dx, dy)
            self.angles.append((math.atan2(dy, dx), *a))
            if j in (4, 5):
                self.box(w / 2, -0.244, 2.974, w, 0.525, 6.422, WHITE, "paint")
                for z in (3.936, 6.944):
                    self.light(w / 2, z, 2.449, 1.982, 0.568, INK, 3)
                self.rail(w / 2, 0.208, 9.396, w)
                self.light(w / 2, 0.311, 1.033, 1.892, 0.082, INK)
            else:
                count = max(1, round(w / 2.957))
                for x in (np.arange(count) + 0.5) * w / count:
                    for z in (0.626, 3.817, 6.798):
                        self.light(x, z, 1.433, 1.733, 0.058, INK)
            self.angles.pop()

    @property
    def local_edges(self):
        t, x, y = self.angles[1]
        return (np.array(self.edges) - [x, y]) @ np.array(
            [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
        )

    def frontage(self):
        if self.n in ("1362", "2089"):
            self.shed()
        elif self.n in ("1882", "1992", "2043"):
            self.terrace()
        elif self.n == "2138":
            self.heights()
        else:
            self.works()


def build(m, key):
    if REGISTER[key]["unit"] == "2089":
        from city_oxfordmews import OxfordCourt

        site = OxfordCourt(rows()[key], REGISTER[key])
        site.paired_bay()
    else:
        site = Place(rows()[key], REGISTER[key])
        site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)


def blockers():
    # Form a narrow collision edge to the ivy-clad pier of the No 65 pair.
    key = "way/183433991"
    m = Place(rows()[key], REGISTER[key])
    a, b = m.edges[REGISTER[key]["front"]]
    u = (b - a) / np.linalg.norm(b - a)
    v = np.array([-u[1], u[0]])
    return [(*(a - u * 0.224 + v * 0.053), 0.394)]
