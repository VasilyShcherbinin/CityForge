"""Eastgate Street. Surveyed heights above v2 datum, local to each selected frontage."""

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
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/eastgate.json").read_bytes())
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


class Eastgate(Row):
    def lip(self, p, h):
        for a, b in pairwise(sh.orient_polygons(p).exterior.coords):
            dx, dy = np.array(b) - a
            w = math.hypot(dx, dy)
            if w < 0.1:
                continue
            self.angles.append((math.atan2(dy, dx), *a))
            self.box(w * 0.5, 0, h - 0.144, w, 0.162, 0.17, PALE, "paint")
            self.angles.pop()

    def wing(self):
        # 2024 replacement behind the retained bank. Preserve its original junction.
        self.angles[1] = (0, 0, 0)
        p = sh.Polygon(REGISTER["way/183772290"]["wing"])
        prism(self, p, -0.932, self.h, (183, 162, 135), "brick", roof=SLATE)
        self.lip(p, self.h)
        for j, (a, b) in enumerate(pairwise(p.exterior.coords)):
            if j == 3:
                continue
            dx, dy = np.array(b) - a
            w = math.hypot(dx, dy)
            self.angles.append((math.atan2(dy, dx), *a))
            count = 4 if j == 1 else 12
            for i in range(count):
                x = (i + 0.5) * w / count
                if i in (0, count - 1):
                    self.panel(x, 0.056, 0, w / count, 15.241, INK)
                for z in np.arange(0.857, 14.5, 3.054):
                    self.panel(x, 0.078, z - 0.189, 1.976, 2.225, SLATE)
                    self.light(x, z, 1.534, 1.883, 0.105, INK)
            self.angles.pop()
        for y in (536.989, 543.877):
            for i in range(15):
                self.box(
                    -898.341 + i * 2.143,
                    y,
                    self.h + 0.032,
                    2.033,
                    2.717,
                    0.137,
                    (60, 68, 80),
                    "glass",
                )
        self.box(-896.022, 540.496, self.h - 0.08, 6.33, 2.43, 0.896, ASH, "paint")

    def dolphin(self):
        p = self.plan.intersection(sh.box(-4, -1, 5.478, 18))
        prism(
            self,
            p,
            -0.946,
            self.h,
            WHITE,
            axis=0,
            ridge=1.612,
            rise=0.804,
            roof=(97, 88, 73),
        )
        prism(self, self.plan - p, -0.986, 1.243, EARTH, "brick", roof=PALE)
        for x in (1.467, 4.014):
            for z in (0.827, 4.051, 7.397):
                self.light(x, z, 1.051, 1.764, 0.129, WHITE, 2)
        self.angles.append((math.pi / 2, 5.478, 0))
        for x in np.arange(1.929, 13, 2.855):
            for z in (2.207, 5.23, 8.096):
                self.light(x, z, 1.128, 1.594, 0.061, WHITE)
        self.pole(11.253, -0.098, 0.061, -0.577, 10.624, INK)
        self.angles.pop()
        self.box(0.596, 9.631, 12.174, 1.296, 1.111, 2.053, EARTH, "brick")
        self.box(0.596, 9.631, 14.181, 1.46, 1.284, 0.181, PALE, "stone")

    def service(self):
        # lattice screens the true flank of the service yard
        p = self.plan.intersection(sh.box(0.751, 2.672, 16, 15))
        screen = self.plan.intersection(sh.box(-0.787, -1, 5.61, 2.663))
        prism(self, p, -0.993, self.h, (104, 75, 60), "brick", roof=SLATE)
        prism(
            self,
            self.plan - p - screen,
            -0.893,
            4.077,
            (132, 104, 86),
            "brick",
            roof=DARK,
        )
        self.box(2.419, 1.568, -0.579, 4.681, 2.131, 2.458, EARTH, "brick")
        for x in (0.112, 2.406, 4.735):
            self.box(x, 0.181, -0.264, 0.113, 0.234, 6.894, ASH, "paint")
        for i in range(7):
            z = 0.609 + i * 0.836
            for j in range(8):
                x = j * 0.586 + 0.035
                self.beam(x, x + 0.56, z, z + 0.824, 0.084, 0.052)
                self.beam(x, x + 0.56, z + 0.824, z, 0.084, 0.048)
        for z in (0.581, 3.092, 6.456):
            self.box(2.429, 0.028, z, 4.85, 0.145, 0.128, ASH, "paint")
        self.box(-1.993, 3.072, -0.498, 3.372, 0.309, 2.177, (49, 69, 103), "paint")
        self.box(9.466, 2.437, -0.439, 8.583, 0.288, 2.28, (113, 72, 59), "brick")
        self.box(9.466, 2.437, 1.811, 8.612, 0.331, 0.113, PALE, "paint")
        self.light(8.163, 3.048, 1.654, 1.441, -2.436, PALE)
        for x in (3.099, 10.864):
            self.box(x, 4.768, 6.451, 1.456, 0.762, 0.891, ASH, "paint")
            self.box(x, 4.381, 6.786, 1.255, 0.077, 0.402, INK, "paint")

    def legion(self):
        low = self.plan.intersection(sh.box(-0.022, -2, 15, 10.216))
        high = self.plan - low
        brown = (104, 83, 70)
        prism(self, low, -0.776, 4.356, brown, "brick", roof=(88, 79, 83))
        prism(self, high, -0.776, self.h, brown, "brick", roof=(89, 79, 81))
        self.lip(low, 4.356)
        for part in sh.get_parts(high):
            if part.area > 0.2:
                self.lip(part, self.h)
        for x in (1.804, 4.486, 7.128, 9.856, 12.469):
            self.light(x, 2.283, 1.869, 1.463, 0.069, PALE)
        # Both side faces of the offset are very slightly skewed.
        self.angles.append((-math.pi / 2, 0.233, 4.861))
        self.panel(3.469, 0.07, 2.641, 0.81, 1.077, (43, 46, 61))
        self.panel(3.469, 0.091, 3.012, 0.669, 0.191, (145, 63, 38))
        self.angles.pop()
        self.angles.append((0.004, -4.68, 4.804))
        self.panel(2.114, 0.12, 0.023, 2.687, 2.312, INK)
        for z in np.arange(0.061, 2.31, 0.121):
            self.panel(2.114, 0.142, z, 2.557, 0.093, SLATE)
        self.light(2.141, 4.372, 1.892, 1.26, 0.091, PALE)
        self.light(4.056, 1.62, 0.735, 0.749, 0.088, PALE, 1)
        self.box(2.124, -0.137, 2.689, 3.117, 0.133, 1.006, (35, 43, 63), "paint")
        for k, (word, w) in enumerate(
            (("SOUTHAMPTON", 2.81), ("ROYAL BRITISH", 2.464), ("LEGION", 1.414))
        ):
            logo(
                self,
                word,
                2.117,
                0.211,
                3.45 - k * 0.259,
                w,
                0.193,
                (196, 153, 82),
                None,
            )
        for x in (0.634, 3.529):
            for y in (-0.434, -1.694):
                self.pole(x, y, 0.029, -0.279, 0.967, SLATE)
            self.box(x, -1.065, 0.911, 0.041, 1.341, 0.059, SLATE, "paint")
        self.angles.pop()
        self.pole(-0.852, -0.764, 0.047, -0.662, 2.953, SLATE)
        for a, b in pairwise(np.linspace(0, math.tau, 21)):
            self.poly(
                [(-0.852, -0.824, 2.59)]
                + [
                    (-0.852 + 0.342 * math.cos(t), -0.824, 2.59 + 0.342 * math.sin(t))
                    for t in (a, b)
                ],
                (184, 33, 37),
                "paint",
            )
        self.panel(-0.852, 0.861, 2.537, 0.515, 0.108, WHITE)

    def shelter(self):
        prism(self, self.plan, 2.499, self.h, (111, 107, 98), roof=(95, 92, 78))
        for a, b in pairwise(self.plan.exterior.coords):
            if a[1] < 0.5 and b[1] < 0.5:
                self.poly(
                    [(*a, -0.669), (*b, -0.669), (*b, 2.564), (*a, 2.564)],
                    EARTH,
                    "brick",
                )
        for x in np.linspace(0.114, 17.364, 7):
            self.box(x, 7.09, -0.672, 0.181, 0.193, 3.271, SLATE, "paint")
        self.box(8.736, 7.321, 2.358, 17.674, 0.267, 0.344, ASH, "paint")

    def star(self):
        p = self.plan.intersection(sh.box(-1, -1, 17.277, 7.887))
        wing = self.plan - p
        # Clear a cartway beneath the centre and spring the intrados from both jambs.
        opening = sh.box(3.9, -2, 11.37, 9)
        red = (134, 72, 53)
        roof = (103, 74, 54)
        prism(
            self,
            p - opening,
            -0.918,
            self.h,
            red,
            "brick",
            axis=1,
            ridge=3.678,
            rise=0.803,
            roof=roof,
        )
        prism(
            self,
            p.intersection(opening),
            3.142,
            self.h,
            red,
            "brick",
            axis=1,
            ridge=3.678,
            rise=0.803,
            roof=roof,
        )
        prism(
            self,
            wing,
            -0.924,
            8.382,
            red,
            "brick",
            axis=0,
            ridge=18.135,
            rise=0.403,
            roof=roof,
        )

        def arc(x):
            return 2.45 + 0.59 * (1 - ((x - 7.635) / 3.735) ** 2)

        for a, b in pairwise(np.linspace(3.9, 11.37, 17)):
            aa, bb = arc(a), arc(b)
            self.poly(
                [(a, 0, aa), (a, 7.834, aa), (b, 7.834, bb), (b, 0, bb)],
                (94, 72, 61),
                "brick",
            )
            for y in (-0.014, 7.857):
                self.poly(
                    [(a, y, aa), (b, y, bb), (b, y, 3.17), (a, y, 3.17)], red, "brick"
                )
                self.poly(
                    [(a, y, aa), (b, y, bb), (b, y, bb + 0.187), (a, y, aa + 0.187)],
                    (162, 88, 64),
                    "brick",
                )
        for x in (1.365, 4.803, 7.568, 10.497, 14.151):
            self.light(x, 4.272, 1.926 if x != 7.568 else 0.919, 1.414, 0.152, PALE)
        self.angles.append((math.pi, 15.374, 7.901))
        for x, w in [
            (1.136, 2.038),
            (3.612, 1.634),
            (7.102, 0.836),
            (9.989, 2.041),
            (12.909, 1.498),
        ]:
            self.light(x, 4.163, w, 1.357, 0.128, PALE, 3 if w > 1.67 else 2)
            self.box(x, -0.087, 5.532, w + 0.206, 0.237, 0.126, red, "brick")
        self.sign(7.586, 3.582, 2.923, 0.756, PALE)
        self.panel(7.586, 0.276, 3.585, 1.616, 0.086, RED)
        for x, w in ((1.26, 1.74), (3.513, 1.411), (9.234, 2.101), (13.525, 1.859)):
            q = sh.box(x - w * 0.5, -0.062, x + w * 0.5, 3.633)
            prism(
                self,
                q,
                6.953,
                9.261,
                red,
                "brick",
                axis=0,
                ridge=x,
                rise=0.915,
                roof=roof,
            )
            self.light(x, 7.097, w * 0.86, 1.089, 0.149, PALE, 3)
        self.angles.pop()
        self.angles.append((-math.pi / 2 - 0.0137, 15.703, 23.608))
        for x in np.arange(1.446, 15.583, 2.932):
            self.light(x, 4.063, 1.206, 1.671, 0.18, PALE, 2)
            self.light(x, 1.052, 1.012, 1.309, 0.154, INK, 2)
        self.angles.pop()
        for i in range(6):
            self.light(16.846 + i * 0.732, 3.986, 0.472, 1.435, 0.184, PALE, 1)
        for x in (1.924, 13.119):
            self.box(x, 4.936, 9.322, 0.618, 0.739, 2.048, red, "brick")
            self.box(x, 4.936, 11.34, 0.73, 0.86, 0.179, PALE, "stone")
        # Open helical fire escape facing the hotel court.
        cx, cy = 2.741, 9.142
        self.pole(cx, cy, 0.097, -0.662, 8.365, SLATE)
        for i in range(41):
            a = i * math.tau / 16
            self.angles.append((a, cx, cy))
            self.box(0.579, 0, i * 0.187 - 0.031, 1.113, 0.312, 0.061, ASH, "paint")
            self.pole(1.061, 0, 0.026, i * 0.187, i * 0.187 + 0.956, SLATE, 6)
            self.box(1.057, 0, i * 0.187 + 0.912, 0.062, 0.457, 0.063, SLATE, "paint")
            self.angles.pop()
        for z in (3.614, 7.456):
            self.box(cx, 8.267, z, 1.84, 1.119, 0.112, ASH, "paint")
        self.pole(11.692, 10.912, 0.05, -0.714, 4.137, INK)
        self.box(11.692, 10.912, 4.054, 0.31, 0.31, 0.51, PALE, "paint")
        self.box(11.692, 10.912, 4.548, 0.403, 0.403, 0.079, INK, "paint")

    def corner(self):
        end = self.n == "2740"
        prism(
            self,
            self.plan,
            -0.683,
            self.h,
            EARTH,
            "brick",
            axis=0 if end else 1,
            ridge=3.584 if end else 1.896,
            rise=0.535 if end else 0.636,
            roof=(126, 67, 47) if end else (73, 73, 67),
        )
        for x in [3.365] if end else [2.375, 7.088]:
            self.panel(x, 0.053, 0, 3.561, 3.167, DARK)
            for z in np.arange(0.12, 3.121, 0.176):
                self.panel(x, 0.085, z, 3.363, 0.164, ASH if end else SLATE)
            self.box(x, -0.094, 3.17, 3.794, 0.246, 0.183, PALE, "paint")
        self.pole(0.224, -0.092, 0.068, -0.689, 4.755, INK)
        if not end:
            self.angles.append((math.pi / 2, 10.122, -0.013))
            self.light(2.463, 3.718, 1.642, 1.194, 0.089, PALE)
            self.angles.pop()

    def frontage(self):
        {
            "2506": self.dolphin,
            "2542": self.wing,
            "2578": self.service,
            "2580": self.legion,
            "2638": self.shelter,
            "2664": self.star,
            "2740": self.corner,
            "2764": self.corner,
        }[self.n]()


def build(m, key):
    site = Eastgate(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
