"""High Street and Castle Way. Surveyed heights above v2 datum, local to each selected frontage."""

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

REGISTER = json.loads(Path("studies/city-pass/highcastle.json").read_bytes())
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

TERRA = (183, 102, 68)
BUFF = (192, 164, 118)
CREAM = (221, 207, 178)
GOLD = (168, 136, 69)


class Street(Row):
    def arch(self, x, z, r, d, trim, col, core=GLAZE):
        for a, b in pairwise(np.linspace(0, math.pi, 17)):

            def v(t, u):
                return (x + u * math.cos(t), -d, z + u * math.sin(t))

            self.poly([v(a, r), v(a, r + trim), v(b, r + trim), v(b, r)], col, "stone")
            self.poly([(x, -d, z), v(a, r), v(b, r)], core, "glass")

    def pediment(self, x, d, z, half, h, col):
        self.poly([(x - half, -d, z), (x + half, -d, z), (x, -d, z + h)], col, "stone")
        self.poly(
            [
                (x - half * 0.68, -d - 0.015, z + 0.069),
                (x + half * 0.68, -d - 0.015, z + 0.069),
                (x, -d - 0.015, z + h * 0.805),
            ],
            np.array(col) * 0.707,
            "stone",
        )
        self.box(x, -d * 0.49, z - 0.085, half * 2, d + 0.184, 0.118, col, "stone")

    def post(self):
        p = self.plan
        # The rear sorting halls sit substantially below the ornate street block.
        main = p.intersection(sh.box(-4, -2, 21, 7.557))
        back = (p - main).intersection(sh.box(-4, 18.83, 21, 28))
        side = (p - main).intersection(sh.box(-3, 7.557, 4.612, 11.282))
        prism(
            self, main, -0.999, 18.365, EARTH, "brick", axis=1, ridge=3.487, rise=0.973
        )
        prism(self, side, -0.999, 17.414, EARTH, "brick", ridge=2.585, rise=0.754)
        prism(
            self,
            p - main - back - side,
            -0.999,
            6.959,
            EARTH,
            "brick",
            axis=1,
            ridge=14.716,
            rise=0.422,
        )
        prism(
            self, back, -0.999, 6.947, EARTH, "brick", axis=1, ridge=22.467, rise=0.517
        )
        w = self.w
        for i in range(5):
            x = (i + 0.5) * w / 5
            self.arch(x, 3.519, 1.119, 0.236, 0.219, TERRA, (61, 58, 49))
            self.panel(x, 0.192, 0.036, 2.241, 3.502, (66, 54, 49))
            if i in (0, 4):
                self.light(x, 0.061, 1.781, 3.141, 0.212, DARK, 2)
            else:
                self.box(x, -0.111, 0.001, 2.261, 0.296, 0.959, (145, 98, 74), "stone")
                self.light(x, 0.978, 1.813, 2.49, 0.198, DARK, 3)
            for z, h in ((5.721, 3.039), (10.459, 2.552)):
                self.box(x, -0.087, z - 0.145, 2.295, 0.2, h + 0.463, TERRA, "stone")
                self.light(x, z, 1.929, h, 0.202, BUFF, 2)
                self.panel(x, 0.284, z + 0.656 * h, 2.048, 0.113, BUFF)
                self.box(x, -0.196, z + h + 0.112, 2.371, 0.223, 0.139, TERRA, "stone")
        for i in range(6):
            x = min(w - 0.136, max(0.136, w * i / 5))
            self.box(x, -0.14, -0.476, 0.419, 0.389, 3.998, EARTH, "stone")
            self.box(x, -0.152, -0.219, 0.608, 0.599, 1.126, (154, 109, 85), "stone")
            for z in (3.357, 4.979, 9.728, 13.292):
                self.box(x, -0.186, z, 0.57, 0.465, 0.167, TERRA, "stone")
            self.box(x, -0.079, 4.817, 0.291, 0.304, 9.121, (152, 81, 54), "stone")
        for z, h in (
            (4.819, 0.222),
            (5.267, 0.129),
            (9.148, 0.16),
            (9.688, 0.19),
            (13.577, 0.247),
            (14.371, 0.222),
        ):
            self.box(w / 2, -0.12, z, w, 0.401, h, TERRA, "stone")
        for x in np.arange(0.235, w - 0.1, 0.341):
            self.box(x, -0.218, 14.134, 0.152, 0.247, 0.253, TERRA, "stone")
        self.pediment(1.46, 0.696, 5.018, 1.448, 0.852, TERRA)
        for x, half, h in (
            (1.482, 1.337, 17.54),
            (w * 0.5, 3.637, 18.763),
            (w - 1.486, 1.332, 17.53),
        ):
            prism(
                self,
                sh.box(x - half, -0.273, x + half, 3.715),
                14.067,
                h,
                EARTH,
                "brick",
                ridge=x,
                rise=0.948 if half > 2 else 1.06,
            )
            for a in (-1, 1):
                self.light(x + 0.556 * a, 14.752, 0.907, 1.641, 0.327, BUFF, 1)
                head = 16.536 if half > 2 else 16.378
                self.arch(x + 0.556 * a, head, 0.403, 0.379, 0.097, TERRA)
                self.box(
                    x + (half - 0.047) * a,
                    -0.286,
                    14.376,
                    0.171,
                    0.244,
                    0.947 if half > 2 else 2.194,
                    TERRA,
                    "stone",
                )
                self.pole(
                    x + (half - 0.051) * a,
                    -0.307,
                    0.138,
                    15.138 if half > 2 else 16.446,
                    15.741 if half > 2 else 17.035,
                    TERRA,
                )
            self.pole(x, -0.29, 0.138, h - 0.245, h + 0.497, TERRA)
        self.angles.append((math.pi, w / 2, 26.378))
        for x in (-5.224, -2.612, 0, 2.612, 5.224):
            self.light(x, 1.811, 1.853, 2.071, 0.125, PALE, 3)
        self.angles.pop()

    def nextdoor(self):
        p = self.plan
        front = p.intersection(sh.box(-3, -1, 22, 9.189))
        prism(
            self,
            front,
            -0.99,
            18.333,
            (166, 82, 54),
            "brick",
            axis=1,
            ridge=4.445,
            rise=0.985,
        )
        prism(self, p - front, -0.99, 13.03, EARTH, "brick")
        w = self.w
        self.panel(w / 2, 0.035, -0.682, w, 5.321, CREAM, "ashlar")
        for z in np.arange(0.274, 4.49, 0.452):
            self.panel(w / 2, 0.051, z, w, 0.034, (137, 123, 97))
        for x in (1.673, w - 1.673):
            self.panel(x, 0.16, -0.063, 1.668, 3.976, DARK)
            self.light(x, 0.083, 1.47, 3.642, 0.196, INK, 2)
            for a in (-1, 1):
                self.box(x + a * 1.086, -0.082, 0.01, 0.38, 0.55, 4.391, CREAM, "stone")
            self.box(x, -0.327, 4.28, 2.829, 0.864, 0.248, PALE, "stone")
        for i in range(5):
            x = (i + 0.5) * w / 5
            if 0 < i < 4:
                self.arch(x, 3.026, 1.188, 0.225, 0.25, CREAM)
                self.light(x, 0.808, 2.376, 2.266, 0.187, DARK, 3)
                self.box(x, -0.159, 4.173, 0.321, 0.375, 0.349, CREAM, "stone")
            for z, h in ((5.759, 2.965), (10.689, 2.115)):
                self.panel(x, 0.125, z - 0.18, 1.94, h + 0.409, CREAM, "stone")
                self.light(x, z, 1.599, h, 0.176, PALE)
                self.box(x, -0.136, z - 0.176, 2.05, 0.378, 0.16, CREAM, "stone")
            if i in (1, 2, 3):
                self.pediment(x, 0.356, 9.018, 1.154, 0.756, CREAM)
            else:
                self.box(x, 1.478, 13.568, 3.115, 3.062, 2.364, PALE, "stone")
                self.arch(x, 15.885, 1.327, 0.139, 0.237, CREAM, ASH)
                self.light(x, 14.028, 1.866, 1.846, 0.198, PALE, 2)
                self.pediment(x, 0.217, 15.951, 1.007, 0.798, CREAM)
                self.box(x, 4.648, 17.31, 1.423, 1.268, 2.504, EARTH, "brick")
                for t in (-0.474, 0, 0.474):
                    self.pole(x + t, 4.56, 0.164, 19.799, 20.36, TERRA)
        for z in (4.681, 5.234, 7.812, 10.419, 12.751, 13.535):
            self.box(w * 0.5, -0.04, z, w, 0.218, 0.151, CREAM, "stone")
        self.box(w * 0.5, -0.176, 13.764, w, 0.661, 0.313, CREAM, "stone")
        for x in np.arange(0.189, w, 0.339):
            self.box(x, -0.188, 13.521, 0.152, 0.323, 0.271, CREAM, "stone")
        for x in (0.237, w - 0.199):
            self.pole(x, -0.423, 0.084, -0.419, 13.716, SLATE)

    def rail(self, x, z, w, d, span):
        self.light(x, z + 0.059, w * 0.847, 2.125, d + 0.031, INK, 2)
        if self.n == "2093":
            # Juliet guards on Polymond House are open metalwork.
            self.box(x, -d - span, z + 0.918, w, 0.051, 0.055, INK, "paint")
            self.box(x, -d - span, z + 0.104, w, 0.05, 0.045, SLATE, "paint")
            for j in np.linspace(x - w * 0.5, x + w * 0.5, 12):
                self.panel(j, d + span, 0.06 + z, 0.022, 0.924, INK)
            for a in (-1, 1):
                self.box(
                    x + a * w * 0.5,
                    -d - span * 0.5,
                    z + 0.918,
                    0.054,
                    span + 0.048,
                    0.061,
                    INK,
                    "paint",
                )
            return
        self.box(x, -d - span * 0.5, z - 0.153, w, span + 0.147, 0.196, SLATE, "paint")
        self.panel(x, d + span, z, w, 0.959, (96, 114, 120), "glass")
        self.box(x, -d - span, z + 0.962, w, 0.064, 0.061, INK, "paint")
        for a in (-1, 1):
            s = x + a * w * 0.5
            self.box(s, -d - span * 0.5, z + 0.966, 0.057, span, 0.061, INK, "paint")
            self.panel(s, d + span + 0.043, z, 0.056, 0.971, INK)
            self.poly(
                [
                    (s, -d, z),
                    (s, -d - span, z),
                    (s, -d - span, z + 0.956),
                    (s, -d, z + 0.956),
                ],
                GLAZE,
                "glass",
            )

    def kimber(self):
        p = self.plan
        left = p.intersection(sh.box(-14, -2, 0, 17))
        right = p.intersection(sh.box(20.895, -7, 39, 17))
        prism(self, left, -0.764, 18.814, PALE)
        prism(self, right, -0.764, 15.162, (180, 160, 132), "brick")
        prism(self, p - left - right, -0.764, 18.16, RED, "brick")
        self.box(-5.134, 3.045, 18.729, 11.664, 7.583, 0.189, SLATE, "paint")
        self.panel(-6.612, 0.067, -0.064, 8.518, 5.583, INK)
        self.light(-6.512, 0.052, 7.661, 4.946, 0.146, INK, 6)
        for z in (5.857, 8.914, 11.976, 15.037):
            self.rail(-9.337, z, 2.693, 0.131, 0.449)
            self.panel(-7.241, 0.127, z, 1.478, 2.956, (142, 113, 88))
            self.light(-5.029, z + 0.72, 1.098, 1.318, 0.153, INK, 1)
            self.rail(-2.025, z, 2.048, 0.117, 1.127)
        for x in (3.917, 10.523, 17.407):
            self.light(x, 0.148, 6.294, 5.338, 0.097, INK, 5)
            for z in (5.823, 8.861, 11.896):
                self.rail(x + 0.431, z, 3.008, 0.146, 1.316)
                self.light(x - 2.126, z + 0.075, 1.326, 2.129, 0.133, INK, 1)
            self.light(x, 15.039, 4.723, 2.495, 0.141, INK, 4)
        for x in (-10.124, -2.795, 0.809, 7.327, 13.919, 20.616):
            self.pole(x, -0.37, 0.184, -0.818, 5.681, WHITE)
            self.box(x, -0.79, 4.675, 0.183, 1.644, 0.141, SLATE, "paint")
        for x, w in ((-6.362, 8.286), (10.79, 20.531)):
            self.box(x, -0.775, 4.749, w, 1.711, 0.11, GLAZE, "glass")
            self.box(x, -1.615, 4.671, w, 0.147, 0.189, ASH, "paint")
        # 2EB0 / 2EB9: the last three bays are offset towards the road.
        # A glazed oriel wraps the corner above the steel shop canopy.
        self.angles.append((-0.06785, 20.902, -4.66))
        self.box(6.495, -0.119, 5.536, 12.97, 0.324, 9.651, WHITE, "paint")
        self.panel(6.495, 0.061, -0.13, 12.944, 5.693, GLAZE, "glass")
        for x in np.linspace(0.101, 12.877, 13):
            self.panel(x, 0.113, -0.137, 0.082, 5.682, INK)
        for z in (2.317, 4.692, 5.398):
            self.panel(6.491, 0.127, z, 12.927, 0.098, INK)
        for x in (0.132, 6.976, 12.698):
            self.pole(x, -0.317, 0.156, -0.729, 5.686, WHITE)
        self.box(6.466, -0.806, 4.739, 13.12, 1.734, 0.093, GLAZE, "glass")
        self.box(6.462, -1.63, 4.613, 13.141, 0.17, 0.218, PALE, "paint")
        for j in range(28):
            a, b = 0.012 + j * 0.459, 0.471 + j * 0.459
            left, right = (4.599, 4.339) if j % 2 == 0 else (4.339, 4.599)
            self.poly(
                [
                    (a, -1.684, left),
                    (b, -1.684, right),
                    (b, -1.684, right + 0.076),
                    (a, -1.684, left + 0.076),
                ],
                PALE,
                "paint",
            )
        self.box(6.45, -1.662, 4.331, 13.126, 0.102, 0.073, PALE, "paint")
        for z in (5.736, 8.77, 11.801):
            self.rail(3.612, z, 3.952, 0.324, 1.396)
            self.light(6.144, z + 0.082, 0.982, 2.421, 0.319, INK, 1)
            self.box(10.116, -0.403, z - 0.13, 5.752, 0.992, 2.989, INK, "paint")
            self.panel(10.116, 0.918, z + 0.015, 5.692, 2.797, (99, 127, 143), "glass")
            for x in (7.319, 8.962, 10.232, 11.629, 12.907):
                self.panel(x, 0.939, z + 0.044, 0.064, 2.743, INK)
            self.panel(10.103, 0.944, z + 1.051, 5.725, 0.063, INK)
            self.box(10.112, -0.514, z - 0.112, 5.858, 1.199, 0.164, WHITE, "paint")
            self.angles.append((math.pi / 2, 12.997, -0.922))
            self.light(1.51, z + 0.012, 3.018, 2.821, 0.058, INK, 2)
            self.box(1.514, -0.024, z - 0.121, 3.129, 0.208, 0.167, WHITE, "paint")
            self.angles.pop()
        self.box(10.091, -0.556, 14.693, 5.859, 1.242, 0.214, WHITE, "paint")
        self.angles.pop()
        self.angles.append((-math.pi / 2, -10.908, 0.189))
        for x in (-1.387, -5.738, -10.979):
            for z in (5.917, 8.963, 12.005, 15.066):
                self.light(x, z, 2.591 if x > -2 else 1.538, 2.216, 0.147, INK, 2)
        self.angles.pop()
        self.pole(2.47, -2.324, 0.069, -0.332, 3.442, INK)
        self.panel(2.47, 2.413, 2.411, 0.558, 1.036, WHITE)
        self.ring(2.47, -2.438, 3.112, 0.199, 0.254, (164, 41, 36), 24)
        from precinct_north import logo

        logo(self, "30", 2.47, 2.455, 3.096, 0.291, 0.212, INK, None)

    def polymond(self):
        p = self.plan
        wing = p.intersection(sh.box(9.568, 12.67, 24.977, 45))
        for start, stop, x in ((9.568, 16.797, 13.28), (16.797, 24.977, 20.688)):
            prism(
                self,
                wing.intersection(sh.box(start, 11, stop, 45)),
                -0.9,
                17.04,
                EARTH,
                "brick",
                ridge=x,
                rise=0.72,
            )
        p = p - wing

        def segment(x, a):
            return p.intersection(sh.box(x, -4, a, 44))

        for start, stop, x in ((-15, -6.348, -9.468), (-6.348, -0.437, -3.587)):
            prism(self, segment(start, stop), -0.831, 14.18, CREAM, ridge=x, rise=0.746)
            self.box(x, -0.347, 2.778, 6.106, 0.911, 8.906, CREAM, "paint")
            for z in (3.166, 6.075, 8.918):
                if z > 8:
                    self.rail(x, z, 1.467, 0.871, 0.248)
                    for s in (-1, 1):
                        self.light(
                            x + 1.543 * s, z + 0.977, 0.969, 0.948, 0.859, INK, 1
                        )
                else:
                    for t in (-1.542, 1.542):
                        self.rail(x + t, z, 1.482, 0.871, 0.243)
        self.panel(-8.158, 0.705, -0.332, 3.55, 3.293, (39, 35, 33))
        for x in np.arange(-9.876, -6.34, 0.224):
            self.panel(x, 0.723, -0.15, 0.053, 2.927, SLATE)
        self.light(-3.817, 0.341, 2.434, 2.176, 0.463, PALE, 9)
        for z in np.arange(0.573, 2.514, 0.254):
            self.panel(-3.817, 0.549, z, 2.419, 0.031, PALE)
        self.light(-1.48, 0.045, 0.958, 2.482, 0.267, INK, 1)
        prism(
            self,
            segment(-0.437, 13.324),
            -0.848,
            12.585,
            SAND,
            "brick",
            axis=1,
            ridge=7.577,
            rise=0.225,
        )
        for x in (1.564, 5.001, 8.527, 11.989):
            edge = x < 2 or x > 10
            self.light(
                x,
                0.123 if edge else 0.759,
                1.427,
                2.348 if edge else 1.253,
                0.096,
                INK,
                2 if edge else 1,
            )
            for z in (3.056, 6.204):
                if edge:
                    self.box(
                        x,
                        -0.348,
                        z - 0.214,
                        2.363,
                        0.827,
                        3.138,
                        (139, 98, 65),
                        "paint",
                    )
                self.light(
                    x,
                    z,
                    2.217 if edge else 1.493,
                    2.512 if edge else 1.923,
                    0.809 if edge else 0.071,
                    INK,
                    3 if edge else 1,
                )
            w = 2.47 if edge else 1.667
            self.box(x, 1.456, 10.42, w, 2.911, 1.859, SLATE, "paint")
            self.light(x, 10.669, w - 0.24, 1.494, 0.069, INK, 3 if edge else 1)
        face = segment(13.324, 19.163)
        prism(self, face, -0.85, 14.563, CREAM, ridge=16.247, rise=0.804)
        self.box(16.226, -1.585, 2.659, 5.908, 1.099, 9.321, CREAM, "paint")
        # AR1, AR3 and AR26: a timber inset above the third pair of doors,
        # with an open projecting eave. The wood stops behind the roof edge.
        self.poly(
            [(13.29, -2.16, 11.229), (19.164, -2.16, 11.229), (16.248, -2.16, 14.578)],
            (149, 108, 76),
            "paint",
        )
        for z in np.arange(11.369, 14.51, 0.157):
            w = (14.578 - z - 0.024) * 1.749
            self.panel(16.248, 2.168, z, w, 0.012, (118, 84, 57))
        for s in (-1, 1):
            x = 16.248 + s * 3.527
            z = 11.576
            self.poly(
                [
                    (16.248, -3.37, 14.591),
                    (x, -3.37, z),
                    (x, 3.26, z),
                    (16.248, 3.26, 14.591),
                ][::s],
                SLATE,
                "tile",
            )
            self.poly(
                [
                    (16.248, -3.37, 14.479),
                    (x, -3.37, z - 0.112),
                    (x, 3.26, z - 0.112),
                    (16.248, 3.26, 14.479),
                ][::-s],
                (126, 112, 97),
                "paint",
            )
            self.poly(
                [
                    (16.248, -3.37, 14.479),
                    (x, -3.37, z - 0.112),
                    (x, -3.37, z),
                    (16.248, -3.37, 14.591),
                ][::s],
                WHITE,
                "paint",
            )
            self.box(x, -0.041, z - 0.126, 0.11, 6.691, 0.127, WHITE, "paint")
        for x in (14.994, 17.595):
            for z in (3.054, 5.906, 8.758):
                self.rail(x, z, 1.617, 2.177, 0.25)
            self.light(x, 0.678, 1.451, 1.833, 1.831, INK)
        self.panel(16.239, 2.173, 11.051, 5.927, 0.322, CREAM)
        right = segment(19.163, 34)
        prism(
            self, right, -0.849, 13.236, RED, "brick", axis=1, ridge=13.039, rise=0.309
        )
        self.angles.append((-0.015, 19.183, 3.563))
        self.box(1.858, -0.163, 2.781, 3.757, 0.589, 6.302, RED, "brick")
        for x in (1.775, 4.963, 7.31, 10.131):
            for z in (0.27, 3.246, 6.197):
                wide = x in (4.963, 10.131)
                self.light(
                    x,
                    z,
                    1.611 if wide else 0.896,
                    2.487 if wide else 1.611,
                    0.485 if x < 2 else 0.138,
                    INK,
                    1,
                )
        for i in range(3):
            self.box(
                1.329,
                -0.476 - i * 0.279,
                -0.479,
                3.976,
                0.763,
                0.911 - i * 0.153,
                PALE,
                "stone",
            )
        self.box(7.409, -0.786, -0.63, 8.236, 0.316, 1.026, EARTH, "brick")
        for x in np.arange(3.36, 11.523, 0.179):
            self.panel(x, 0.88, 0.337, 0.032, 0.656, ASH)
        self.box(7.409, -0.88, 0.977, 8.226, 0.044, 0.056, ASH)
        self.angles.pop()

    def mews(self):
        prism(
            self,
            self.plan,
            -0.821,
            12.547,
            EARTH,
            "brick",
            axis=1,
            ridge=4.927,
            rise=0.623,
        )
        self.panel(-0.958, 0.112, -0.337, 4.912, 3.598, (28, 28, 27))
        for x in np.arange(-3.355, 1.477, 0.143):
            self.panel(x, 0.15, 0.04, 0.031, 2.911, SLATE)
        for z in (0.622, 2.377):
            self.panel(-0.954, 0.165, z, 4.931, 0.044, GOLD)
        self.sign(-0.958, 2.991, 5.127, 0.463, (31, 63, 59), "CASTLE MEWS", GOLD)
        self.box(-0.948, -0.591, 3.253, 5.362, 1.353, 0.264, (38, 76, 70), "paint")
        for x in (-3.438, 1.539):
            self.box(x, -0.748, 3.041, 0.139, 1.348, 0.318, GOLD, "paint")
            self.panel(x, 0.156, -0.471, 0.236, 3.799, DARK)
        self.light(3.139, 0.013, 1.168, 2.691, 0.132, INK)
        self.panel(3.139, 0.199, 0.038, 1.018, 2.028, (33, 51, 53))
        for z in (3.969, 7.345):
            for x in (-2.023, -0.921, 0.193, 3.129):
                self.light(x, z, 0.947, 2.11 if z < 5 else 1.768, 0.053, INK, 1)
                self.panel(
                    x, 0.111, z + 2.112 if z < 5 else z + 1.77, 1.158, 0.155, CREAM
                )
            self.panel(0.338, 0.039, z - 0.147, 8.235, 0.136, BUFF)
        self.box(0.343, -0.122, 9.271, 8.337, 0.3, 0.164, INK, "paint")
        self.pole(-3.606, -0.248, 0.066, -0.189, 9.385, INK)

    def narrow(self):
        w = self.w
        red = self.n == "2204"
        prism(
            self,
            self.plan,
            -0.823,
            self.h,
            EARTH if red else CREAM,
            "brick" if red else "paint",
            axis=1,
            ridge=4.921,
            rise=0.074,
        )
        self.box(w * 0.5, -0.105, 2.905, w, 0.367, 0.181, INK, "paint")
        for x in (0.174, w - 0.182):
            self.box(x, -0.107, -0.798, 0.278, 0.272, 4.233, CREAM, "stone")
            self.box(x, -0.118, 3.279, 0.378, 0.37, 0.213, CREAM, "stone")
        self.light(w * 0.432, 0.606, 1.549, 1.856, 0.102, WHITE)
        self.panel(w * 0.789, 0.126, 0.053, 0.829, 2.312, (132, 33, 34) if red else INK)
        self.panel(w * 0.789, 0.139, 2.395, 0.821, 0.227, GLAZE, "glass")
        self.box(w * 0.773, -0.29, -0.226, 1.038, 0.768, 0.348, PALE, "stone")
        for x in np.arange(0.539, w * 0.634, 0.136):
            self.panel(x, 0.549, 0.048, 0.03, 0.971, INK)
        self.panel(w * 0.373, 0.559, 0.998, w * 0.509, 0.038, INK)
        if red:
            for z in (3.695, 5.313, 6.337, 7.652, 8.821):
                self.panel(w * 0.5, 0.042, z, w, 0.139, BUFF)
            for z in (3.336, 6.43):
                self.box(
                    w * 0.5, -0.299, z - 0.258, 1.866, 0.652, 2.681, WHITE, "paint"
                )
                self.light(w * 0.5, z, 1.612, 2.237, 0.647, WHITE)
                for a in (-1, 1):
                    self.angles.append((a * 0.843, w * 0.5 + a * 1.115, -0.334))
                    self.panel(0, 0.101, z - 0.244, 0.693, 2.651, WHITE)
                    self.light(0, z, 0.529, 2.211, 0.137, WHITE, 1)
                    self.angles.pop()
            self.pediment(w * 0.5, 0.144, 9.206, w * 0.453, 0.935, EARTH)
            for x in (0.239, w * 0.5, w - 0.239):
                h = 10.108 if x == w * 0.5 else 9.352
                self.lathe(
                    x,
                    -0.106,
                    [
                        (0.081, h - 0.189),
                        (0.093, h + 0.054),
                        (0.147, h + 0.126),
                        (0.158, h + 0.217),
                        (0.086, h + 0.295),
                        (0.024, h + 0.32),
                    ],
                    DARK,
                    10,
                )
        else:
            for z in (3.637, 6.784):
                self.light(w * 0.499, z, 1.276, 1.932, 0.114, WHITE)
                self.box(
                    w * 0.499, -0.095, z + 2.011, 1.696, 0.241, 0.156, WHITE, "stone"
                )
                self.box(
                    w * 0.499, -0.095, z - 0.141, 1.559, 0.263, 0.126, WHITE, "stone"
                )
            self.box(w * 0.5, -0.094, 9.021, w, 0.293, 0.359, PALE, "stone")
        self.angles.append((math.pi, w * 0.557, 10.052))
        for z in (0.731, 3.613, 6.74):
            for x in (-0.964, 0.963):
                self.light(x, z, 1.121, 1.726, 0.148, PALE)
        self.angles.pop()

    def school(self):
        # LiDAR ground stripes occupy the south edge of the nominal polygon.
        # Keep the running surface there, not a full-width classroom volume.
        p = self.plan
        main = p.intersection(sh.box(2.291, 0.143, 13.862, 16.389))
        prism(self, p - main, -0.286, 0.013, ASH, "stone", roof=ASH)
        prism(
            self, main, -0.569, 3.685, (179, 167, 133), "brick", ridge=3.041, rise=0.006
        )
        for x in (2.394, 13.765):
            self.box(x, 8.265, 3.517, 0.183, 16.368, 0.379, PALE, "paint")
        for y in (0.148, 16.388):
            self.box(8.071, y, 3.534, 11.761, 0.226, 0.415, PALE, "paint")
        self.angles.append((math.pi / 2, 13.858, 0.144))
        for x in (2.55, 10.12):
            self.box(x, -0.562, 2.768, 4.78, 1.214, 0.118, GLAZE, "paint")
        for x in (2.379, 5.723, 9.17, 12.685, 15.031):
            self.light(
                x,
                0.068 if x == 9.17 else 0.875,
                1.428 if x > 14 else 2.363,
                2.389 if x == 9.17 else 1.557,
                0.096,
                PALE,
                3,
            )
        self.angles.pop()
        for a, x, y in ((0, 2.269, 0.142), (math.pi, 13.863, 16.387)):
            self.angles.append((a, x, y))
            for u in (1.372, 3.793, 6.299, 8.788, 10.547):
                self.light(
                    u,
                    0.122 if u == 10.547 else 0.889,
                    0.982 if u > 10 else 1.924,
                    2.381 if u > 10 else 1.497,
                    0.077,
                    PALE,
                    2,
                )
            self.angles.pop()
        self.angles.append((-math.pi / 2, 2.282, 16.378))
        for x in (2.879, 6.186, 9.395, 13.012):
            self.light(x, 0.851, 2.442, 1.606, 0.056, PALE, 3)
        self.angles.pop()

    def service(self):
        p = self.plan
        prism(self, p, -1.137, 5.031, EARTH, "brick")
        rim = p - p.buffer(-0.269, join_style="mitre")
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(rim)):
            self.poly(
                [(*v, 5.645) for v in sh.orient_polygons(tri).exterior.coords[:-1]],
                ASH,
                "stone",
            )
        for shape in [p, p.buffer(-0.269, join_style="mitre")]:
            for a, b in pairwise(shape.exterior.coords):
                self.poly(
                    [(*a, 5.015), (*b, 5.015), (*b, 5.645), (*a, 5.645)], EARTH, "brick"
                )
        for x in (0.047, 2.41, 4.964):
            self.box(x, -0.183, -0.593, 0.221, 0.579, 5.837, EARTH, "brick")
        for x in (1.248, 3.653):
            self.panel(x, 0.173, -0.364, 1.992, 3.313, DARK)
            for z in np.arange(0.174, 2.823, 0.173):
                self.panel(x, 0.198, z, 1.835, 0.039, SLATE)
            self.panel(x, 0.115, 4.109, 1.463, 0.422, INK)
        self.box(6.398, 4.286, 5.02, 0.764, 0.872, 1.512, ASH, "paint")
        self.pole(6.392, 4.274, 0.261, 6.432, 6.84, SLATE)

    def corner(self):
        # Both West Street corners have high perimeter ledges at different levels.
        union = self.n == "2538"
        p = self.plan
        ledge = 8.628 if union else 10.731
        wall = EARTH if union else (159, 104, 76)
        prism(self, p, -0.812, ledge, wall, "brick")
        prism(
            self,
            p.buffer(-0.092, join_style="mitre"),
            ledge - 0.017,
            11.49 if union else 12.73,
            SLATE,
        )
        prism(
            self,
            p.buffer(-0.807, join_style="mitre"),
            11.441 if union else 12.683,
            self.h,
            ASH,
        )
        if not union:
            self.box(3.089, 8.39, 13.32, 3.014, 1.953, 0.761, ASH, "paint")
            self.box(8.576, 10.026, 13.347, 6.009, 2.148, 0.382, SLATE, "paint")
        for i in (0, 1, 2, 6) if union else (0, 1, 2, 3):
            j = 0 if union else 2
            a, b = self.edges[i]
            u = (self.edges[j][1] - self.edges[j][0]) / self.w
            turn = np.array([u, [-u[1], u[0]]]).T
            anchor = self.edges[j][0]
            x, y = (a - anchor) @ turn
            delta = (b - a) @ turn
            w = np.linalg.norm(delta)
            self.angles.append((math.atan2(delta[1], delta[0]), x, y))
            self.box(w * 0.5, -0.123, ledge - 0.142, w, 0.53, 0.153, PALE, "stone")
            if union:
                for z, h in ((0.889, 2.564), (4.854, 2.729), (9.041, 1.864)):
                    if i == 6 and z < 8:
                        continue
                    d = -0.027 if z > 8 else 0.078
                    self.light(w * 0.5, z, w * 0.829, h, d, ASH, round(w / 1.219))
                    self.box(
                        w * 0.5,
                        -d - 0.069,
                        z + h,
                        w * 0.851,
                        0.139,
                        0.107,
                        PALE,
                        "paint",
                    )
                if i == 1:
                    self.light(w * 0.5, 0.057, 2.651, 3.567, 0.199, INK)
                    self.box(w * 0.5, -0.576, 3.727, 3.381, 1.22, 0.158, SLATE, "paint")
            else:
                count = round(w / 3.243)
                for x in np.linspace(w / count * 0.5, w - w / count * 0.5, count):
                    for z in (1.174, 4.238, 7.284, 10.886):
                        d = -0.038 if z > 10 else 0.087
                        if i == 3 and z < 2 and abs(x - w * 0.5) < w * 0.153:
                            self.light(x, 0.083, 2.287, 2.689, d, INK)
                            self.box(x, -0.481, 2.93, 2.884, 0.958, 0.116, ASH, "paint")
                            continue
                        self.light(x, z, 1.886, 1.559, d, PALE, 2)
                        self.box(
                            x,
                            -d - 0.045,
                            z - 0.094,
                            2.041,
                            0.189,
                            0.121,
                            CREAM,
                            "stone",
                        )
            self.angles.pop()

    def frontage(self):
        {
            "1729": self.school,
            "2377": self.service,
            "2454": self.corner,
            "2538": self.corner,
            "2055": self.nextdoor,
            "2068": self.kimber,
            "2093": self.polymond,
            "2114": self.post,
            "2190": self.mews,
            "2204": self.narrow,
            "2216": self.narrow,
        }[self.n]()


def build(m, key):
    site = Street(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
