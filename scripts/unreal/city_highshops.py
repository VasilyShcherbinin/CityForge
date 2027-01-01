"""Upper rows and shop details mounted to the original surveyed High Street shells."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo

REGISTER = json.loads(Path("studies/city-pass/highshops.json").read_bytes())
KEYS = set(REGISTER)
REPLACE = set()
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
TEAK = (84, 52, 44)
BROWN = (60, 46, 40)
PITCH = (72, 65, 59)
GLASS = (103, 125, 132)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class HighShop(Row):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        self.outline = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T

    def face(self, i):
        a, b = self.outline[i : i + 2]
        dx, dy = b - a
        self.angles.append((math.atan2(dy, dx), *a))
        return math.hypot(dx, dy)

    def narrow(self):
        x = self.w * 0.5
        if self.n == "2380":
            for c in (x - 1.12, x + 1.12):
                self.light(c, 3.807, 1.18, 1.882, 0.324, INK, 2)
                self.panel(c, 0.387, 5.38, 1.17, 0.05, INK)
            for dx in (-1, 1):
                self.box(
                    x + dx * 2.063, -0.291, 3.38, 0.137, 0.103, 2.593, NIGHT, "paint"
                )
            self.box(x, -0.294, 5.849, 4.24, 0.174, 0.107, NIGHT, "paint")
            # Circular projecting blade at the junction with the white bay.
            c = x + 1.95
            self.box(c, -0.746, 3.316, 0.056, 1.071, 0.059, INK, "paint")
            self.box(c, -1.04, 2.71, 0.049, 0.048, 0.64, INK, "paint")
            from precinct_north import rod

            rod(
                self,
                (c - 0.08, -1.046, 2.873),
                (c + 0.08, -1.046, 2.873),
                0.419,
                WHITE,
                18,
                "paint",
            )
            self.panel(x - 1.529, 0.38, 0.721, 0.423, 0.68, WHITE)
            for j in range(5):
                self.panel(x - 1.529, 0.392, 0.824 + 0.097 * j, 0.321, 0.028, TEAK)
        else:
            self.box(x, -0.554, 9.028, 3.706, 0.837, 0.257, WHITE, "paint")
            self.box(x, -0.571, 9.284, 3.794, 0.853, 0.061, SLATE, "paint")
            for s in (-1, 1):
                self.beam(x + s * 0.785, x + s * 1.591, 6.382, 5.993, 0.106, 0.881)
                self.angles.append((s * math.pi / 2, x + s * 1.82, -0.524))
                self.panel(0, 0.033, 6.452, 0.594, 2.527, WHITE)
                self.panel(0, 0.036, 3.472, 0.578, 2.367, NIGHT)
                self.panel(0, 0.052, 3.615, 0.47, 2.146, PALE)
                for z in (3.678, 4.74):
                    self.panel(0, 0.066, z, 0.43, 0.941, GLASS, "glass")
                self.angles.pop()
                self.box(x + s * 1.86, -0.484, 3.372, 0.083, 0.792, 5.709, INK, "paint")
            for j, col in enumerate((WHITE, BUFF, PALE)):
                q = x - 1.809 + 0.664 * j
                self.panel(q, 0.345, 0.837, 0.517, 0.692, col)
                self.panel(q, 0.36, 1.251, 0.482, 0.217, (145, 54, 41))
                self.panel(q, 0.36, 0.938, 0.427, 0.122, NIGHT)

    def entrance(self):
        import west_high as wh

        # Three white lights between the long shop and the brick seam.
        w = np.linalg.norm(self.outline[3] - self.outline[1])
        self.angles.append((0, w * 0.5, -0.142))
        wh.skin(self, w, 10.04, wh.BUFF)
        for x in (-3.27, 0, 3.27):
            wh.win(self, x, 3.775, 1.196, 2.286, 1, 1, WHITE)
            self.panel(x, 0.143, 5.59, 1.21, 0.067, WHITE)
            self.panel(x, 0.151, 3.782, 0.051, 2.245, WHITE)
            wh.win(self, x, 7.306, 1.173, 1.174, 1, 1, WHITE)
            if x:
                self.box(x, -0.124, 7.258, 1.277, 0.155, 0.072, WHITE, "paint")
            elif not x:
                self.panel(x, 0.159, 3.807, 1.056, 0.274, NIGHT)
                logo(self, "OCEAN", x, 0.16, 3.949, 0.958, 0.249, WHITE, None)
        self.panel(3.27, 0.158, 3.808, 1.059, 0.27, NIGHT)
        logo(self, "GYM", 3.27, 0.16, 3.947, 0.933, 0.249, WHITE, None)
        self.box(0, -0.009, -0.37, w - 0.07, 0.208, 3.731, NIGHT, "paint")
        self.box(-3.578, -0.138, -0.217, 2.451, 0.138, 2.672, TEAK, "paint")
        self.light(-3.6, 0.429, 1.591, 1.794, 0.232, TEAK, 2)
        self.panel(-3.59, 0.299, 1.764, 1.587, 0.052, TEAK)
        self.box(-3.56, -0.17, 2.454, 2.598, 0.19, 0.777, CHAR, "paint")
        self.box(1.297, -0.157, 2.454, w - 2.639, 0.188, 0.775, (41, 69, 95), "paint")
        self.box(0, -0.211, 3.224, w, 0.186, 0.093, CHAR, "paint")
        for a, b in [(-2.26, 0.91), (1.003, 3.38), (3.419, 4.773)]:
            u = (a + b) * 0.5
            self.panel(u, 0.134, 0.079, b - a, 2.317, (34, 34, 35), "glass")
            for v in (a, b):
                self.box(v, -0.197, -0.066, 0.069, 0.193, 2.523, TEAK, "paint")
            self.box(u, -0.173, 1.982, b - a, 0.112, 0.071, TEAK, "paint")
            if a < 0:
                for j in range(2):
                    self.box(
                        u,
                        -0.251,
                        -0.38,
                        b - a - 0.079,
                        0.911 - j * 0.43,
                        0.46 + j * 0.089,
                        PALE,
                        "stone",
                    )
            if a == 1.003:
                self.panel(u, 0.341, 0.165, 0.542, 2.239, INK)
                for j, ch in enumerate("FYEO"):
                    logo(
                        self, ch, u, 0.354, 2.134 - j * 0.524, 0.535, 0.477, WHITE, None
                    )
                for v in np.linspace(a + 0.04, b - 0.04, 19):
                    self.box(v, -0.278, 0.118, 0.028, 0.03, 1.181, INK, "paint")
                    self.lathe(v, -0.278, [(0.057, 1.273), (0.009, 1.429)], INK, 5)
                for z in (0.199, 1.106, 1.222):
                    self.box(u, -0.282, z, b - a, 0.042, 0.038, INK, "paint")
        self.box(-0.34, -0.276, 2.312, 0.255, 0.193, 0.209, PALE, "paint")
        self.box(-0.34, -0.349, 2.336, 0.201, 0.097, 0.164, WHITE, "paint")
        self.box(w * 0.5 - 0.12, -0.104, 3.321, 0.113, 0.177, 6.704, NIGHT, "paint")
        self.angles.pop()

    def cafe(self):
        # Existing glazing stays in the original plane. Small applied panels
        # register the otherwise blank display at street level.
        w = self.w
        for a, b in (
            (0.157, w * (0.4 if self.n == "2645" else 0.69) - 0.621),
            (w * (0.4 if self.n == "2645" else 0.69) + 0.623, w - 0.149),
        ):
            self.panel((a + b) * 0.5, 0.337, 2.069, b - a, 0.042, WHITE)
            for x in np.linspace(a, b, 1 + round((b - a) / 0.818)):
                self.panel(x, 0.344, 2.069, 0.032, 0.329, WHITE)
        if self.n == "2645":
            for u in (0.821, 3.674, 5.39):
                self.panel(u, 0.311, 0.738, 0.917, 0.068, CHAR)
                self.panel(u, 0.313, 0.239, 0.052, 0.501, CHAR)
                for side in (-1, 1):
                    v = u + side * 0.247
                    self.panel(v, 0.325, 0.493, 0.276, 0.32, (176, 95, 53))
                    self.panel(v, 0.33, 0.428, 0.317, 0.068, TEAK)
                    self.panel(v, 0.333, 0.201, 0.034, 0.228, PALE)
            for x in (1.011, 3.803, 5.324):
                self.panel(x, 0.323, 1.878, 0.023, 0.157, CHAR)
                self.panel(x, 0.33, 1.824, 0.146, 0.068, WARM)
            for s in (-1, 1):
                self.box(
                    w * 0.4 + s * 0.572,
                    -0.31,
                    0.058,
                    0.064,
                    0.132,
                    2.272,
                    BROWN,
                    "paint",
                )
        else:
            x = w * 0.243
            self.panel(x, 0.347, 0.726, 0.911, 1.263, TEAK)
            self.panel(x, 0.356, 0.774, 0.817, 1.168, INK)
            for j in range(7):
                self.panel(
                    x,
                    0.363,
                    0.922 + j * 0.126,
                    0.513 + 0.068 * (j % 3),
                    0.029,
                    WHITE if j % 3 else (106, 161, 119),
                )
            self.box(x - 1.004, -0.334, 1.894, 0.429, 0.279, 0.186, TEAK, "paint")
            for j in range(16):
                self.panel(
                    x - 1 + self.rng.uniform(-0.23, 0.23),
                    0.474 + j * 0.002,
                    self.rng.uniform(1.599, 2.225),
                    0.075,
                    0.167,
                    self.rng.choice([(90, 118, 62), (81, 96, 52), (115, 143, 87)]),
                    "plain",
                )


def build(m, key):
    import core_high
    import west_high

    site = HighShop(rows()[key], REGISTER[key])
    if site.n in ("2380", "2392"):
        west_high.build(m, key)
        site.narrow()
    elif site.n == "2428":
        site.entrance()
    else:
        core_high.build(m, key)
        site.cafe()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
