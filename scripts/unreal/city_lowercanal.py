"""Lower Canal Walk. Surveyed heights above v2 datum, local to each selected frontage."""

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

REGISTER = json.loads(Path("studies/city-pass/lowercanal.json").read_bytes())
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


GLAZE = (80, 92, 96)


class Canal(Row):
    def deck(self, x, z, w, d, span=1.347):
        self.box(
            x,
            -d - span * 0.5,
            z - 0.127,
            w + 0.089,
            span + 0.159,
            0.169,
            SLATE,
            "paint",
        )
        for j in range(max(5, round(w / 0.217)) + 1):
            xx = x + (j / max(5, round(w / 0.217)) - 0.5) * w
            self.panel(xx, d + span, z, 0.038, 0.987, INK)
        for h in (0.111, 0.957):
            self.box(x, -d - span, z + h, w, 0.053, 0.058, INK, "paint")
        for a in (-1, 1):
            self.box(
                x + a * w * 0.5,
                -d - span * 0.5,
                z + 0.94,
                0.049,
                span,
                0.048,
                INK,
                "paint",
            )
        self.light(x, z + 0.054, min(w * 0.799, 2.083), 2.158, d + 0.066, WHITE, 3)

    def curved(self, x, z, w):
        # Shallow circular railing above the carriageway.
        for a, b in pairwise(np.linspace(-1.132, 1.132, 17)):
            aa, bb = [
                (x + math.sin(t) * w * 0.556, -math.cos(t) * 1.469 + 0.414)
                for t in (a, b)
            ]
            self.poly([(x, 0, z), (*aa, z), (*bb, z)], SLATE)
            for offset in (-0.117, 0.931):
                self.poly(
                    [
                        (*aa, z + offset),
                        (*bb, z + offset),
                        (*bb, z + offset + 0.084),
                        (*aa, z + offset + 0.084),
                    ],
                    INK,
                    "paint",
                )
            self.pole(*aa, 0.021, z - 0.027, z + 1.012, INK, 5)
        self.light(x, z + 0.043, 2.898, 2.117, 0.071, WHITE, 3)

    def fan(self, x, z, w, edge, d):
        for a, b in pairwise(np.linspace(0, math.pi, 17)):

            def curve(t, r):
                return (x + math.cos(t) * r, -d, z + math.sin(t) * r)

            self.poly(
                [curve(a, w), curve(b, w), curve(b, w + edge), curve(a, w + edge)],
                PALE,
                "stone",
            )
            self.poly(
                [(x, -d + 0.012, z), curve(a, w), curve(b, w)], (62, 47, 45), "paint"
            )

    def monument(self):
        p = self.plan
        prism(self, p, -0.93, 3.914, PALE, "stone")
        prism(self, p, 3.903, 11.871, (158, 73, 52), "brick")
        prism(self, p.buffer(-0.522), 11.849, 14.81, DARK)
        prism(self, p.buffer(0.174), 14.738, 14.938, SLATE, roof=SLATE)
        w = self.w
        for x in (2.946, w - 2.97, 11.224):
            self.panel(x, 0.053, -0.131, 3.231, 3.137, INK)
            for t in np.arange(-1.52, 1.61, 0.202):
                self.panel(x + t, 0.083, 0, 0.055, 3.01, SLATE)
        for h in np.arange(0.229, 3.848, 0.427):
            self.panel(w * 0.5, 0.039, h, w, 0.021, (166, 162, 149))
        for z in (3.82, 11.677):
            self.box(w * 0.5, -0.095, z, w, 0.287, 0.211, SAND, "stone")
        self.light(16.55, 0.064, 1.679, 2.824, 0.086, INK, 2)
        self.box(16.54, -0.629, 2.92, 3.019, 1.6, 0.111, GLAZE, "glass")
        for x in (15.318, 17.73):
            self.panel(x, 0.128, 1.085, 0.283, 1.501, INK)
        for x in np.linspace(2.365, 23.622, 5):
            for xx in (x - 1.067, x + 1.067):
                for z in (4.525, 8.135):
                    self.light(xx, z, 1.136, 2.139, 0.076, WHITE, 2)
                    self.box(xx, -0.098, z + 2.07, 1.426, 0.195, 0.147, SAND, "stone")
                    self.box(xx, -0.137, z + 2.159, 0.198, 0.15, 0.24, PALE, "stone")
                self.light(xx, 12.038, 1.484, 1.882, -0.401, WHITE, 2)
        self.box(w / 2, -0.181, 14.53, w + 0.517, 0.705, 0.278, INK, "paint")
        self.hedge(6.581, 2.523, 0.637)
        self.angles.append((math.pi, 0.5 * w, 15.84))
        for x in np.linspace(-9.417, 10.127, 8):
            for z in (4.477, 8.148):
                self.light(x, z, 1.167, 1.982, 1.069, WHITE)
        self.angles.pop()

    def green(self):
        # Timber gable with a rear pitch diminishing to the west boundary wall.
        p = self.plan
        main = p.intersection(sh.box(4.568, -0.2, 15.4, 11.08))
        annex = p.intersection(sh.box(4.46, 11.08, 16, 28))
        prism(
            self,
            main,
            -0.839,
            7.039,
            (121, 98, 65),
            "brick",
            axis=0,
            ridge=9.336,
            rise=0.871,
            roof=(139, 83, 54),
        )
        prism(
            self,
            annex,
            -0.868,
            4.482,
            (146, 122, 81),
            "brick",
            axis=0,
            ridge=8.343,
            rise=0.453,
            roof=(137, 83, 59),
        )
        prism(
            self, p - main - annex, -0.834, 2.941, (139, 122, 84), "brick", roof=SLATE
        )
        self.box(13.908, 3.075, -0.667, 1.95, 4.598, 3.683, (155, 129, 84), "brick")
        for x in (5.129, 6.719, 8.373, 10.11, 11.866, 13.75):
            self.panel(x, 0.131, 0.107, 1.541, 2.744, (143, 112, 81), "brick")
            self.panel(x, 0.158, 2.841, 1.566, 0.134, PALE)
        for x in (7.365, 10.069):
            self.light(x, 3.892, 1.542, 0.952, 0.116, PALE, 2)
        for a, b in ((4.721, 9.336), (9.336, 13.288)):
            self.beam(
                a,
                b,
                6.985 - abs(a - 9.336) * 0.867,
                6.985 - abs(b - 9.336) * 0.867,
                0.182,
                0.122,
            )
        self.box(9.484, 7.447, 6.774, 0.534, 1.029, 0.949, EARTH, "brick")
        self.box(9.484, 7.447, 7.689, 0.749, 1.143, 0.1, SLATE, "paint")
        self.angles.append((math.pi / 2, 13.045, 0))
        for x in (6.782, 8.739, 10.565):
            self.light(x, 2.893, 1.481, 0.52, 0.122, WHITE)
        self.angles.pop()
        self.angles.append((-math.pi / 2, 0, 26.73))
        for x in (1.44, 4.76, 8.08, 11.413, 14.748, 18.103, 21.462, 24.767):
            self.light(x, 0.474, 2.853, 1.97, 0.082, WHITE, 3)
        self.angles.pop()
        self.panel(9.369, 0.217, 2.09, 2.118, 0.617, WHITE)
        self.panel(9.369, 0.232, 2.351, 1.591, 0.047, INK)
        self.bollard(12.051, 0.897)

    def century(self):
        p = self.plan
        is3 = self.n == "1389"
        c = 6.969 if is3 else 9.774
        prism(self, p, -0.89, 3.123, (170, 149, 106), "brick")
        prism(self, p, 3.104, 13.784, (150, 72, 47), "brick", roof=SLATE)
        prism(self, p, 13.771, 15.753, PALE, axis=1, ridge=5.783, rise=0.237)
        self.box(c, -0.272, 1.805, 5.569, 0.601, 11.917, WHITE, "paint")
        self.fan(c, 1.754 if not is3 else 2.119, 2.115, 0.158, 0.629)
        self.panel(c, 0.639, 0.681, 1.18, 0.748, DARK)
        if is3:
            self.box(c, -0.061, 11.53, 5.322, 0.671, 3.193, WHITE, "paint")
        for z in (5.215, 8.352, 11.497) if is3 else (5.311, 8.547):
            for x in (c - 1.071, c + 1.044):
                self.light(x, z, 0.806, 0.955, 0.642, PALE, 1)
        if is3:
            # Rounded bay projects at the southern joint against Monument Court.
            for a, b in pairwise(np.linspace(math.pi, math.tau, 9)):
                v = [
                    (-0.735 + 1.962 * math.cos(t), 2.031 + 1.827 * math.sin(t))
                    for t in (a, b)
                ]
                self.poly(
                    [(*v[0], -0.59), (*v[1], -0.59), (*v[1], 12.642), (*v[0], 12.642)],
                    SAND,
                    "brick",
                )
                self.poly(
                    [(-0.735, 2.031, 12.654), (*v[0], 12.654), (*v[1], 12.654)], SLATE
                )
                self.angles.append(
                    (math.atan2(v[1][1] - v[0][1], v[1][0] - v[0][0]), *v[0])
                )
                if 3.75 < a < 5.621:
                    for z in (1.651, 4.762, 7.9, 11.064):
                        self.light(0.365, z, 0.575, 1.403, 0.072, WHITE, 1)
                self.angles.pop()
        gable = 6.922 if is3 else 8.049
        prism(
            self,
            sh.box(c - gable * 0.5, -0.686, c + gable * 0.5, 3.754),
            13.573 if is3 else 12.749,
            16.578 if is3 else 15.321,
            WHITE,
            axis=0,
            ridge=c,
            rise=0.637,
        )
        if is3:
            self.poly(
                [
                    (c - 2.706, -0.764, 14.521),
                    (c + 2.706, -0.764, 14.521),
                    (c, -0.764, 16.266),
                ],
                GLAZE,
                "glass",
            )
            self.panel(c, 0.802, 14.476, 0.167, 1.814, PALE)
        for i in (-1, 1):
            x = c + 5.054 * i
            w = 3.388 if is3 else 4.527
            for z in (3.899, 6.911, 9.936):
                self.deck(x, z, w, 0.107, 1.045)
            self.light(x, 1.166, 1.863, 1.776, 0.13, WHITE)
            for j in (-1, 1):
                self.pole(x + j * w / 2, -1.197, 0.052, 0.014, 13.548, INK)
            for x2 in np.arange(x - w * 0.5, x + w * 0.5, 0.192):
                self.panel(x2, 1.338, 0.29, 0.032, 0.948, INK)
            self.box(x, -1.338, 1.162, w, 0.052, 0.061, INK, "paint")
            self.box(x, -0.248, 13.58, w + 0.148, 1.785, 0.118, SLATE, "paint")
        if not is3:
            for x in (c - 1.085, c + 1.085):
                self.light(x, 11.635, 1.322, 1.062, 0.634, PALE)
            self.lamp(3.992, 1.642)
            self.pole(12.926, -0.201, 0.073, -0.165, 13.175, SLATE)
        self.angles.append((math.pi, c, 13.883 if is3 else 12.786))
        for x in (-4.77, 0, 4.77):
            for z in (3.779, 6.782, 9.786):
                self.light(x, z, 2.068, 1.85, 0.073, WHITE)
        self.angles.pop()

    def admiral(self):
        # Through route at the centre of the first taller gabled bay.
        p = self.plan
        gate = sh.box(1.696, -1, 5.844, 17)
        dark = (156, 139, 104)
        prism(self, p - gate, -0.865, 2.546, dark, "brick")
        prism(self, p - gate, 2.53, 5.131, WHITE)
        prism(self, p, 5.119, 13.869, WHITE)
        prism(self, p, 13.865, 14.478, PALE, axis=1, ridge=8.151, rise=0.055)

        def arc(x):
            return 3.198 + math.sqrt(max(0, 2.074**2 - (x - 3.77) ** 2))

        for a, b in pairwise(np.linspace(1.696, 5.844, 25)):
            aa, bb = arc(a), arc(b)
            self.poly(
                [(a, 0, aa), (a, 15.576, aa), (b, 15.576, bb), (b, 0, bb)],
                PALE,
                "paint",
            )
            for y in (-0.054, 15.696):
                self.poly(
                    [(a, y, aa), (b, y, bb), (b, y, 5.376), (a, y, 5.376)],
                    WHITE,
                    "paint",
                )
        for x, z in ((3.77, 15.745), (16.941, 16.874)):
            prism(
                self,
                sh.box(x - 4.129, 0.033, x + 4.129, 15.216),
                12.83,
                z,
                PALE,
                axis=0,
                ridge=x,
                rise=0.523,
            )
            self.poly(
                [
                    (x - 3.274, -0.124, z - 1.899),
                    (x + 3.274, -0.124, z - 1.899),
                    (x, -0.124, z - 0.172),
                ],
                GLAZE,
                "glass",
            )
            self.panel(x, 0.155, z - 1.899, 0.089, 1.697, PALE)
        for x in (-7.39, -3.22, 0.561, 6.953, 10.965, 14.232, 17.937, 21.487):
            for j, z in enumerate((3.327, 6.283, 9.251, 12.196)):
                if x == 10.965:
                    if j:
                        self.deck(x, z - 0.699, 2.377, 0.048, 0.931)
                    else:
                        self.light(x, z, 1.746, 1.938, 0.061, INK)
                elif x == 21.487:
                    self.panel(
                        x, 0.087, 2.623, 3.306, 11.212, EARTH, "brick"
                    ) if j == 0 else None
                    self.deck(x, z - 0.521, 3.454, 0.166, 1.234)
                else:
                    self.light(
                        x,
                        z,
                        1.491 if x < 7 else 1.017,
                        1.224 if x < 7 else 0.768,
                        0.108,
                        WHITE,
                    )
        for z in (5.411, 8.302, 11.275):
            self.curved(3.77, z, 3.841)
        for x in (-5.826, 0.61, 7.464, 10.816, 17.223):
            self.panel(x, 0.096, -0.295, 1.416, 2.667, WHITE)
            self.panel(x, 0.128, 0.05, 1.242, 2.223, INK)
        self.angles.append((math.pi, 7.126, 15.661))
        for x in (-12.8, -7.37, 0.082, 8.761, 13.515):
            for z in (3.167, 6.137, 9.114, 12.109):
                if x in (-7.37, 8.761):
                    self.deck(x, z - 0.429, 3.111, 0.53)
                else:
                    self.light(x, z, 1.953, 1.637, 0.489, WHITE)
        self.angles.pop()
        self.pole(18.903, -0.133, 0.061, -0.437, 13.812, INK)

    def frontage(self):
        {
            "1330": self.monument,
            "1350": self.green,
            "1389": self.century,
            "1451": self.century,
            "1533": self.admiral,
        }[self.n]()


def build(m, key):
    site = Canal(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
