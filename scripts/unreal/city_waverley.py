"""Waverley Road, Freemantle. Individual terraces and the lodge along the bend."""

import json
import math
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    CLAY,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
    House,
    roof,
)
from city_inkerman import Plot
from special_sites import Site

REGISTER = json.loads(Path("studies/city-pass/waverley.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
PALETTE = {
    "cream": (226, 214, 190),
    "white": WHITE,
    "grey": (177, 178, 182),
    "brown": (98, 65, 51),
    "red": (158, 43, 38),
    "black": (38, 39, 39),
    "mint": (165, 191, 159),
    "blue": (43, 55, 89),
    "brick": (162, 75, 54),
}


@cache
def rows():
    v = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


class Terrace(House):
    def __init__(self, r, s):
        p = np.array(r["outline"][0])
        a, b = p[s["edge"] : s["edge"] + 2]
        self.width = np.linalg.norm(b - a)
        self.u = (b - a) / self.width
        self.v = np.array([-self.u[1], self.u[0]])
        self.origin = (a + b) / 2
        self.q = (p - self.origin) @ np.stack((self.u, self.v)).T
        Site.__init__(self, *self.origin, r["ground"], math.atan2(*self.u[::-1]))
        self.shape = sh.Polygon(self.q)
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "0", self.q, self.v, self.origin
        )
        self.eave = self.high - self.peak * self.pitch
        self.base = max(
            -0.31,
            min(
                0.549,
                self.surface(0, -0.51)
                + (0.298 if s["number"] in ("29", "27", "24", "30") else 0.158),
            ),
        )
        self.side = s["hand"]
        self.number = s["number"]
        self.frame = PALETTE["brown"] if self.number == "30" else FRAME
        self.wall = PALETTE[s["wall"]]
        self.role = "brick" if s["wall"] in ("brown", "brick") else "paint"
        self.door = PALETTE[s["door"]]
        self.single = False
        self.tile = TILES if self.number in ("23", "21") else SLATE

    def crown(self, x, z, width):
        a, b = width / 2, width / 2 + 0.126
        self.poly(
            [
                (x - a, -0.176, z),
                (x + a, -0.176, z),
                (x + b, -0.176, z + 0.211),
                (x - b, -0.176, z + 0.211),
            ],
            IVORY,
            "paint",
        )
        self.box(x, -0.091, z + 0.194, 2 * b + 0.071, 0.211, 0.063, IVORY)

    def arch_head(self, x, z, color):
        for j in range(18):
            a, b = j * math.pi / 18, (j + 1) * math.pi / 18
            self.poly(
                [
                    (x + r * math.cos(t), -0.262, z + r * math.sin(t))
                    for r, t in [(0.533, a), (0.674, a), (0.674, b), (0.533, b)]
                ],
                color,
                "paint",
            )

    def span_roof(self, a, b, h, axis=1, p=0, s=0.0):
        import shapely as sh
        from west_gate import prism

        face = self.shape.intersection(sh.box(-25, a, 25, b))
        prism(
            self,
            face,
            -1.4,
            h,
            self.wall,
            self.role,
            axis,
            p if s else None,
            s,
            self.tile,
        )

    def chimney_dish(self, x, z):
        self.box(x, -0.169, z - 0.078, 0.046, 0.328, 0.147, (49, 48, 51))
        for i in range(16):

            def v(j):
                a = math.pi * j / 8
                return (x + 0.221 * math.cos(a), -0.272, z + 0.208 * math.sin(a))

            self.poly([(x, -0.365, z), v(i), v(i + 1)], (162, 161, 154), "paint")
        self.box(x + 0.111, -0.374, z - 0.055, 0.038, 0.304, 0.034, (49, 48, 51))

    def shared_end(self):
        """The street photograph shows one long veranda and a separate end light."""
        from port_harbour import opening

        b = self.box
        n, z, w = self.number, self.base, self.width
        lip, crest = 15.495 - self.z, 17.102 - self.z
        self.high, self.peak = crest, 3.083
        self.wall = (194, 186, 160)
        self.tile = (112, 90, 72)
        if n == "1A":
            self.span_roof(-4, 4.617, crest, 1, 3.083, 0.519)
            self.span_roof(4.617, 14.618, 6.487, 0, 0.827, 0.491)
            self.span_roof(14.618, 24, 3.984, 0, 0.661, 0.449)
            upper = [(-0.673, 1.287, 2), (1.276, 0.504, 1)]
            opening(self, -0.667, 0.094, z + 0.802, 1.309, 1.202, 2, 1, WHITE)
            b(-0.667, -0.201, z + 1.701, 1.332, 0.041, 0.072, WHITE)
            for x, zz in ((-2.106, 2.485), (-1.888, 1.955)):
                self.chimney_dish(x, z + zz)
            door = 1.355
            self.entry(door, 0, 1.043, z, False, drain=False, label=False)
            b(door, -0.212, z + 0.759, 0.629, 0.047, 0.973, (65, 72, 74), "glass")
            b(door + 0.837, -0.124, z + 0.216, 0.36, 0.185, 0.264, (78, 72, 67))
            lo, hi = 0.584, w * 0.5
        else:
            self.span_roof(-4, 7.594, crest, 1, 3.107, 0.495)
            self.span_roof(7.594, 11.691, 2.458)
            self.span_roof(11.691, 20, 2.166)
            upper = [(-1.247, 1.168, 2), (1.027, 0.869, 1)]
            opening(self, 1.037, 0.083, z + 0.746, 0.941, 1.182, 1, 1, WHITE)
            b(1.037, -0.191, z + 1.502, 0.95, 0.039, 0.058, WHITE)
            b(0.382, -0.152, z - 0.346, 0.091, 0.126, lip - z + 0.315, (49, 48, 51))
            self.chimney_dish(0.658, z + 2.548)
            door = -1.163
            self.entry(door - 0.264, 0, 1.023, z, False, drain=False, label=False)
            b(
                door - 0.264,
                -0.231,
                z + 0.177,
                0.793,
                0.037,
                1.694,
                (81, 91, 93),
                "glass",
            )
            opening(self, door + 0.433, 0.13, z + 0.186, 0.562, 1.694, 1, 1, WHITE)
            b(door + 0.433, -0.252, z + 0.678, 0.578, 0.061, 0.048, WHITE)
            lo, hi = -w * 0.5, 0.148
            Plot.chimney(self, 1.804)
        for x, ww, cnt in upper:
            opening(self, x, 0.075, z + 3.086, ww, 1.089, cnt, 1, WHITE)
            b(x, -0.179, z + 3.911, ww, 0.043, 0.049, WHITE)
        b(0, -0.036, lip - 0.091, w, 0.134, 0.087, (49, 48, 51))
        top = 12.953 - self.z
        for t in range(8):
            b(
                (lo + hi) / 2,
                -1.274 + t * 0.172,
                top + t * 0.046,
                hi - lo,
                0.191,
                0.068,
                IVORY,
                "tile",
            )
        b((lo + hi) / 2, -1.354, top - 0.081, hi - lo, 0.069, 0.095, WHITE)
        for xx in [lo + 0.107, hi - 0.069] if n == "1A" else [hi - 0.099]:
            b(xx, -0.092, top - 0.585, 0.084, 0.143, 0.843, IVORY)
            for j in range(6):
                b(
                    xx,
                    -0.19 - 0.156 * j,
                    top - 0.441 + 0.087 * j,
                    0.068,
                    0.192,
                    0.125,
                    IVORY,
                )
        self.angles.append((np.pi, 0, max(self.q[:, 1])))
        self.light(0.18, 0.102, z + 0.816, 1.391, 1.061)
        self.angles.pop()
        self.flags(0, w - 0.038, 4.776, (152, 143, 121))

    def flags(self, x, w, depth, stone=(161, 152, 140)):
        for j in range(round(depth / 0.46)):
            y = -0.218 - 0.46 * j
            self.box(x, y, self.surface(x, y) - 0.336, w, 0.458, 0.375, stone, "stone")

    def brown_half(self):
        """Number 32. The other half of the gable, number 34, is outside the map."""
        from port_harbour import opening

        b = self.box
        w, z = self.width, self.base
        self.wall = (132, 104, 79)
        p = w / 2 + 0.032

        def roof_z(t):
            return 7.763 - abs(t - p) * 0.581

        self.span_roof(-2, 20, 7.763, 0, p, 0.581)
        for dy in (0, -max(self.q[:, 1])):
            a = -w / 2 - 0.109
            y = -0.101 + dy
            self.poly(
                [
                    (x, y, roof_z(x) + delta)
                    for x, delta in ((a, -0.147), (p, -0.147), (p, 0.027), (a, 0.027))
                ],
                WHITE,
                "paint",
            )

        for x, bottom, ww in [(-0.457, 3.306, 1.887), (-0.796, 0.887, 1.744)]:
            opening(self, x, 0.095, z + bottom, ww, 1.102, 3, 1, WHITE)
            b(x, -0.204, z + bottom + 0.792, ww / 3, 0.063, 0.069, WHITE)
            b(
                x,
                -0.149,
                z + bottom - 0.116,
                ww + 0.137,
                0.231,
                0.096,
                (99, 77, 67),
                "brick",
            )
        door = 1.216
        self.entry(door, 0, 0.999, z, False, drain=False, label=False)
        b(door, -0.217, z + 0.823, 0.757, 0.036, 1.067, (81, 97, 98), "glass")
        b(door, -0.228, z + 0.714, 0.23, 0.038, 0.032, (49, 48, 51))
        for a in (-1, 1):
            b(door + a * 0.274, -0.208, z + 0.102, 0.049, 0.035, 0.477, IVORY)
        # Number set diagonally down the left reveal.
        for k, (x, y) in enumerate([(-1.987, 1.852), (-1.864, 1.711)]):
            for j in range(3):
                b(x, -0.073, z + y + j * 0.069, 0.099, 0.109, 0.024, (49, 48, 51))
            for j in (0, 1):
                b(
                    x + (0.042 if not k or j else -0.042),
                    -0.074,
                    z + y + 0.026 + j * 0.068,
                    0.018,
                    0.108,
                    0.052,
                    (49, 48, 51),
                )
        b(-w / 2 + 0.076, -0.117, z - 0.234, 0.076, 0.141, 5.193, (176, 174, 164))
        self.flags(0, w - 0.068, 4.372, (149, 145, 129))
        self.angles.append((np.pi, 0, 9.876))
        opening(self, 0.57, 0.083, z + 3.085, 1.564, 1.246, 2, 1, WHITE)
        opening(self, 0.1, 0.076, z + 0.176, 2.557, 1.913, 3, 1, WHITE)
        self.angles.pop()

    def stone_porch(self):
        """Number 3 is marked on the gabled porch to the right of 5."""
        import shapely as sh
        from port_harbour import opening
        from west_gate import prism

        b, z, w = self.box, self.base, self.width
        self.wall = (154, 132, 102)
        self.high = 7.571
        self.peak = 4.948
        self.span_roof(-2, 9.582, 7.571, 1, 4.948, 0.511)
        self.span_roof(9.582, 12.352, 5.25, 0, 1.48, 0.479)
        self.span_roof(12.352, 18, 2.371)
        self.angles.append((np.pi, 0, 15.467))
        self.light(-0.854, 0.088, z + 0.839, 1.313, 1.138)
        self.angles.pop()
        # Break up the ashlar cladding in courses of varied widths.
        for j in range(20):
            x = -w / 2
            c = 0
            while x < w / 2 - 0.021:
                span = min(
                    w / 2 - x, (0.417, 0.788, 0.509, 0.317, 0.574)[(j + c * 2) % 5]
                )
                if span > 0.054:
                    tint = [
                        (183, 153, 112),
                        (192, 165, 129),
                        (170, 141, 95),
                        (195, 167, 126),
                    ][(j * 3 + c) % 4]
                    b(
                        x + span / 2,
                        -0.014,
                        z - 0.136 + 0.261 * j,
                        span - 0.017,
                        0.081,
                        0.241,
                        tint,
                        "ashlar",
                    )
                x += span
                c += 1
        b(0, -0.109, 4.965, w, 0.144, 0.089, (49, 48, 51))
        opening(self, 1.248, 0.126, z + 3.206, 0.973, 1.124, 1, 2, IVORY)
        self.light(1.147, 0.106, z + 0.761, 1.24, 1.209)
        a = -0.964
        prism(
            self,
            sh.box(a - 0.961, -1.483, a + 0.961, 0.022),
            -0.621,
            z + 2.561,
            IVORY,
            "paint",
            0,
            a,
            0.451,
            TILES,
        )
        b(a, -1.566, z + 2.021, 2.014, 0.101, 0.097, WHITE)
        for sg in (-1, 1):
            self.poly(
                [
                    (a + sg * u, -1.614, z + 2.562 - u * 0.451 + dz)
                    for u, dz in (
                        (0, -0.074),
                        (0.971, -0.074),
                        (0.971, 0.043),
                        (0, 0.043),
                    )
                ],
                WHITE,
                "paint",
            )
        self.entry(a + 0.462, -1.534, 0.941, z, False, drain=False)
        opening(self, a - 0.459, 1.536, z + 0.571, 0.747, 1.389, 1, 1, WHITE)
        for t in (-1, 1):
            self.angles.append((-t * np.pi / 2, a + t * 0.975, -0.761))
            opening(self, 0, 0.038, z + 0.528, 1.237, 1.414, 1, 1, IVORY)
            self.angles.pop()
        # Smooth base below the glass, with a raised brick soldier course.
        b(a - 0.458, -1.532, z - 0.297, 0.982, 0.129, 0.807, (163, 149, 130), "stone")
        for i in range(7):
            b(
                a - 0.458 + 0.142 * (i - 3),
                -1.588,
                z + 0.449,
                0.126,
                0.107,
                0.083,
                (121, 98, 72),
                "brick",
            )
        self.flags(a + 0.421, 1.824, 4.496)
        Plot.chimney(self, -w / 2 + 0.357)

    def garden_end(self, n):
        """The No.9 rear gallery uniquely resolves the middle and western houses."""
        from port_harbour import opening

        z, w, b = self.base, self.width, self.box
        self.high = 17.452 - self.z
        self.peak = 5.268
        self.span_roof(-2, 11, self.high, 1, self.peak, 0.584)
        self.entry(self.side * 1.166, 0, 1.03, z, False, drain=False)
        self.light(-self.side * 0.914, 0.072, z + 0.912, 1.541, 1.021)
        self.light(-self.side * 0.913, 0.075, z + 3.202, 1.619, 1.107)
        self.light(self.side * 0.928, 0.074, z + 3.775, 0.537, 0.568, 1)
        for j in range(6):
            b(
                self.side * 1.04,
                -1.063 + 0.192 * j,
                z + 2.132 + j * 0.055,
                2.173,
                0.215,
                0.087,
                TILES,
                "tile",
            )
        self.flags(1.046 * self.side, 1.237, 3.798)
        self.angles.append((np.pi, 0, max(self.q[:, 1])))
        self.frame = WHITE if n == "9A" else (98, 70, 54)
        x = -0.095 if n == "9A" else 0.132
        opening(self, x, 0.106, z + 3.326, 1.897, 1.189, 2, 1, self.frame)
        b(x, -0.147, z + 3.217, 1.972, 0.215, 0.097, self.frame)
        opening(self, x, 0.089, z + 0.677, 2.843, 1.517, 3, 1, self.frame)
        b(0, -0.076, 4.933, w, 0.179, 0.102, self.frame)
        if n == "11":
            b(w / 2 - 0.112, -0.146, z - 0.198, 0.088, 0.173, 5.14, (49, 48, 51))
            for i in range(7):
                b(
                    0.967 + 0.239 * np.cos(i * 1.64),
                    -0.31,
                    z - 0.273 + 0.337 * i,
                    0.939,
                    0.63,
                    0.579,
                    (63, 85, 47),
                    "paint",
                )
        # v2 already includes the garden fence beside No.9.
        self.angles.pop()

    def identified(self):
        n = self.number
        if n == "32":
            return self.brown_half()
        if n in ("1", "1A"):
            return self.shared_end()
        if n == "3":
            return self.stone_porch()
        if n in ("9A", "11"):
            return self.garden_end(n)
        w, z, b = self.width, self.base, self.box
        if n == "8":
            self.high, self.peak, self.pitch, self.cut = 7.55, 5.133, 0.487, 9.953
            self.eave = self.high - self.peak * self.pitch
            self.back = 4.712
            self.envelope()
            self.entry(-1.109, 0, 0.944, z, False, drain=False)
            b(-1.109, -0.117, z + 2.104, 0.869, 0.175, 0.164, (59, 64, 72), "glass")
            self.crown(-1.109, z + 2.272, 0.974)
            Plot.chimney(self, w / 2 - 0.252)
            x = 0.972
            b(0.972, -4.314, z - 0.273, 1.847, 0.247, 1.063, (194, 191, 179), "stone")
        else:
            self.span_roof(-1, 9.572, 7.876, 1, 5.52, 0.482)
            self.span_roof(9.572, 13.486, 6.48, 0, 0.713, 0.497)
            self.span_roof(13.486, 19, 3.186, 0, 0.773, 0.418)
            self.entry(1.096, -0.554, 0.947, z, False, drain=False)
            for t in (-1, 1):
                b(1.096 + t * 0.523, -0.271, z - 0.053, 0.078, 0.699, 2.055, WHITE)
            self.light(0.382, 0.582, z + 0.414, 0.287, 1.536, 1)
            for i in range(6):
                b(
                    0.994,
                    -0.741 + 0.137 * i,
                    z + 2.106 + i * 0.076,
                    1.652,
                    0.159,
                    0.082,
                    TILES,
                    "tile",
                )
            x = -0.769
        for bottom in (0.742, 3.289):
            self.light(x, 0.079, z + bottom, 1.034, 1.322, 1)
            b(x, -0.191, z + bottom + 0.691, 1.053, 0.058, 0.056, WHITE)
            if n == "8":
                self.crown(x, z + bottom + 1.314, 1.048)
        self.flags((-1.096 if n == "8" else 1.096), 1.217, 4.436)

    def draw(self):
        if self.number in ("8", "12", "32", "1", "1A", "3", "9A", "11"):
            return self.identified()
        self.envelope()
        n, z, w, side = self.number, self.base, self.width, self.side
        b = self.box
        x = -side * (w / 2 - 1.116)
        dx = side * (w / 2 - 0.781)
        if n in ("25", "27"):
            # Paired access recess lies between these homes. Access remains
            # blocked in the driving grid and is not a navigable tunnel.
            dx -= side * 0.635
            b(
                side * (w / 2 - 0.279),
                -0.053,
                z - 0.36,
                0.558,
                0.171,
                2.665,
                (29, 27, 26),
            )
            b(side * (w / 2 - 0.279), -0.172, z - 0.261, 0.551, 0.295, 0.301, SLATE)
            if n == "27":
                self.light(dx, 0.059, z + 3.162, 0.504, 1.267, 1)
            for j in range(3):
                b(
                    dx,
                    -0.296 - j * 0.315,
                    z - 0.71,
                    1.065,
                    0.339,
                    0.708 - 0.103 * j,
                    SLATE,
                    "stone",
                )
        broad = n in (
            "1",
            "1A",
            "3",
            "9",
            "9A",
            "10",
            "11",
            "25",
            "27",
            "32",
            "Waverley",
        )
        sash = 1.882 if broad else 1.063
        panes = 3 if broad else 1
        self.light(x, 0.081, z + 3.132, sash, 1.207, panes)
        if n == "29":
            self.single = True
            self.bay(x, 2.137, z + 2.378)
        else:
            self.light(x, 0.079, z + 0.756, sash, 1.263, panes)
        if n in ("25", "27"):
            for bottom in (0.756, 3.132):
                b(x, -0.215, z + bottom + 0.959, sash, 0.042, 0.053, WHITE)
                for offset in (-0.416, 0.416):
                    b(x + offset, -0.22, z + bottom, 0.042, 0.031, 1.213, WHITE)
        if n in ("2", "6"):
            bottom = self.surface(x, -4.589)
            colour = WHITE if n == "6" else (119, 89, 69)
            for j in range(16):
                b(
                    x + (j - 7.5) * 0.143,
                    -4.589,
                    bottom - 0.227,
                    0.12,
                    0.093,
                    1.252,
                    colour,
                )
            b(x, -4.633, bottom + 0.797, 2.289, 0.082, 0.081, colour)
            if n == "6":
                b(0, -0.056, z - 0.211, w, 0.119, 0.543, SLATE)
        if n in ("24", "28"):
            for i in range(-3, 4):
                b(x + i * 0.144, -0.212, z + 2.586, 0.053, 0.091, 0.458, WHITE)
            b(x, -0.178, z + 2.492, 1.199, 0.219, 0.102, WHITE)
        if n in ("1", "1A", "9", "9A", "11"):
            self.light(dx, 0.064, z + 3.674, 0.579, 0.623, 1)
        if n == "Waverley":
            Plot.gable(
                self, 0, w, self.eave, min(1.598, self.high - self.eave), 0.151, WHITE
            )
            self.light(-4.226, -2.13, z + 3.172, 1.347, 1.182)
            self.light(-4.226, -2.13, z + 0.816, 1.347, 1.182)
        self.entry(dx, 0, 1.029, z, False)
        if n in ("2", "4", "6", "8", "21", "23", "29"):
            self.crown(x, z + 4.361, sash)
            if n != "29":
                self.crown(x, z + 2.031, sash)
            self.crown(dx, z + 2.063, 1.029)
        if n in ("7", "15", "28"):
            self.arch_head(dx, z + 1.982, HEATH if n == "7" else WHITE)
        if n in ("24", "26"):
            # Both plots terminate in the same brick arch. Only make the
            # half on our own frontage, down to the outside jamb.
            x0 = side * w / 2
            arch_z = 10.83 - self.z
            for j in range(18):
                a = j * math.pi / 36
                e = (j + 1) * math.pi / 36
                self.poly(
                    [
                        (x0 - side * r * math.cos(t), -0.279, arch_z + r * math.sin(t))
                        for r, t in [(1.244, a), (1.411, a), (1.411, e), (1.244, e)][
                            ::-side
                        ]
                    ],
                    CLAY if n == "26" else IVORY,
                    "brick",
                )
            b(
                x0 - side * 1.329,
                -0.149,
                z - 0.247,
                0.165,
                0.296,
                arch_z - z + 0.259,
                CLAY if n == "26" else IVORY,
                "brick",
            )
            if n == "26":
                b(x, -0.143, z + 2.963, 1.205, 0.276, 0.091, HEATH)
        if n == "19":
            b(dx, -0.133, z + 2.102, 1.131, 0.383, 0.081, SLATE)
        if n == "30":
            for i in range(3):
                b(
                    dx,
                    -0.264 - i * 0.283,
                    z - 0.72,
                    1.198,
                    0.292,
                    0.714 - i * 0.103,
                    HEATH,
                    "brick",
                )
        if n in ("1", "1A", "3", "9", "9A", "11", "17", "5"):
            for j in range(6):
                b(
                    dx,
                    -1.021 + 0.187 * j,
                    z + 2.119 + 0.051 * j,
                    1.536,
                    0.202,
                    0.083,
                    IVORY if n in ("1", "1A", "3") else TILES,
                    "tile",
                )
        if n in ("2", "4", "8", "15", "19", "21", "24", "28", "29"):
            Plot.chimney(self, w / 2 - 0.292)
        for j in range(8):
            y = -0.326 - 0.572 * j
            b(
                0,
                y,
                self.surface(0, y) - 0.359,
                w - 0.087,
                0.569,
                0.396,
                (148, 128, 115) if n == "23" else (157, 151, 141),
                "stone",
            )
            if n not in ("2", "9", "28", "1A", "3"):
                t = -w / 2 + 0.086
                b(
                    t,
                    y,
                    self.surface(t, y) - 0.233,
                    0.156,
                    0.575,
                    0.813,
                    HEATH if n != "24" else (129, 89, 62),
                    "brick" if n != "24" else "paint",
                )
        if n in ("4", "5", "19", "23", "27", "29"):
            z0 = self.surface(x, -4.631)
            b(
                x,
                -4.631,
                z0 - 0.294,
                1.913,
                0.196,
                0.841,
                IVORY if n == "5" else HEATH,
                "brick",
            )
            b(x, -4.631, z0 + 0.533, 1.943, 0.232, 0.079, IVORY)


def build(m, key):
    house = Terrace(rows()[key], REGISTER[key])
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
