"""Derby Road. Rebuild from the measured way and EA roof cross sections.

Inferred street numbering is only used in the study register and recipe.
The geometry and ground alignment use the way identifiers throughout.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, COLOURS, DARK, HEATH, REPORT, SLATE, WHITE
from city_northbrook import Northbrook
from city_northumberland import Northumberland
from old_landmarks import tube
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/derby.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Derby(Northumberland):
    def __init__(self, row, spec):
        super().__init__(row, spec)
        if self.number == "Back":
            # The two ridges behind the terrace run east to west. Work in
            # the release frame to keep the stepped eaves on the EA rows.
            self.origin = np.array([-320.0, 1493.0])
            self.u, self.v = np.eye(2)
            Site.__init__(self, *self.origin, self.z, 0)
            self.q = np.asarray(row["outline"][0]) - self.origin
            self.shape = sh.Polygon(self.q)
            self.w, self.depth = self.shape.bounds[2:]
            self.skew = None
            self.high, self.cut = 8.054, 36.14
        if self.number in ("15", "29", "38", "74"):
            self.frame = (81, 59, 44)
        if self.number == "13":
            self.wall = (156, 161, 169)
        if self.number == "42":
            self.wall = (210, 156, 130)
        if self.number == "27":
            self.wall = (144, 58, 46)
        if self.number == "Return":
            # First five metres of the apparent front touch the adjoining
            # corner house. Place the entrance on the exposed section.
            self.x, self.w = 0.09, 2.814

    def profile(self, row):
        Northbrook.profile(self, row)
        n = self.number
        if n in ("16", "18", "20", "22", "24"):
            self.high = {
                "16": 9.012,
                "18": 9.95,
                "20": 9.965,
                "22": 10.041,
                "24": 9.521,
            }[n]
            self.pitch = 0.278 if n == "16" else 0.488
            self.peak = self.cut / 2
            if n == "24":
                self.tail = [(self.cut, self.depth, 7.244)]
        elif n in ("Angle", "Return", "49", "21", "47"):
            self.cut = self.depth
            self.tail = []
            self.peak = self.depth / 2
            self.high, self.pitch = {
                "Angle": (8.131, 0.358),
                "Return": (7.11, 0.315),
                "49": (8.421, 0.489),
                "21": (7.182, 0.392),
                "47": (7.268, 0.393),
            }[n]
        elif n == "23":
            self.tail = [(self.cut, self.depth, 3.081)]
        elif n == "74":
            self.tail = [(self.cut, 17.331, 5.593), (17.331, self.depth, 3.178)]
        self.eave = self.high - self.peak * self.pitch

    def yard_block(self):
        # EA profiles show two independent pitched ranges with a much
        # lower triangular north end, and one shallow projecting annex.
        west = self.shape.intersection(sh.box(-2, -1, 9.9, 48))
        prism(self, west, -1.108, 4.372, self.wall, self.role, roof=SLATE)
        for low, high, ridge, rise, slope in (
            (-1, 9.28, 5.12, 4.614, 0.096),
            (9.28, 21.29, 16.528, 7.478, 0.438),
            (21.29, 36.14, 28.84, 8.054, 0.511),
            (36.14, 48, 41.613, 4.34, 0.141),
        ):
            part = self.shape.intersection(sh.box(9.9, low, 33, high))
            prism(
                self, part, -1.209, rise, self.wall, self.role, 1, ridge, slope, SLATE
            )
        for a, b in pairwise(self.q):
            span = np.linalg.norm(b - a)
            if span < 5:
                continue
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
            count = int(span // 4)
            for i in range(count):
                u = (i - (count - 1) * 0.5) * span / count
                if i == 1:
                    self.box(u, -0.048, -0.333, 3.012, 0.205, 3.317, ASH)
                    for j in range(10):
                        self.box(u, -0.164, 0.028 + j * 0.29, 2.86, 0.052, 0.268, SLATE)
                else:
                    self.light(u, 0.044, 1.574, 2.214, 0.897, 4)
            self.angles.pop()

    def broad(self):
        n = self.number
        x = self.x
        if n == "21":
            self.portal(x, True)
            for s in (-1, 1):
                self.light(x + s * 2.447, 0.058, 0.845, 1.946, 1.294)
                self.trim(x + s * 2.477, 3.517, 1.237, 1.595, 1)
            self.garden(x - 2.42, 3.27, 2.32)
            self.dish(x - 2.665)
            return
        if n == "47":
            for sg in (-1, 1):
                self.portal(x + sg * 0.792, True)
                self.window_bay(x + sg * 2.756)
                self.trim(x + sg * 2.756, 3.517, 1.273, 1.406, 1)
            self.dish(x + 3.817)
            self.garden(x - 2.778, 2.92, 2.364)
            for u in np.linspace(x + 1.531, x + 4.197, 19):
                self.box(
                    u,
                    -2.377,
                    self.surface(u, -2.377) - 0.292,
                    0.134,
                    0.093,
                    1.276,
                    (103, 91, 81),
                )
            for u in (-2.073, -2.716):
                g = self.surface(u, -1.849)
                self.box(u, -1.849, g - 0.184, 0.581, 0.536, 1.167, COLOURS["green"])
                self.box(u, -1.849, g + 0.938, 0.612, 0.569, 0.098, COLOURS["green"])
            return
        if n == "Return":
            self.portal(x, False)
            self.light(x, 0.043, 3.583, 1.312, 1.377)
            for z in (0.731, 3.403):
                self.light(3.99, -2.015, z, 1.623, 1.239)
                self.angles.append((math.pi / 2, 6.397, 3.417))
                self.light(0, 0.043, z, 1.348, 1.198)
                self.angles.pop()
            return
        count = max(3, round(self.w / 2.196))
        for i in range(count):
            a = x + (i - (count - 1) * 0.5) * self.w / count
            self.light(a, 0.041, 3.514, 1.386, 1.29)
            if i == count // 2:
                self.portal(a, False)
            else:
                self.light(a, 0.042, 0.865, 1.439, 1.264)
        if self.skew:
            self.angles.pop()

    def dish(self, x):
        self.box(x, -0.146, 3.016, 0.064, 0.346, 0.081, DARK)
        for a, b in pairwise(np.linspace(0, math.tau, 14)):
            self.poly(
                [
                    (x, -0.248, 3.133),
                    *(
                        (x + 0.258 * math.cos(t), -0.339, 3.133 + 0.219 * math.sin(t))
                        for t in (a, b)
                    ),
                ],
                (75, 79, 82),
                "paint",
            )

    def end_row(self, n, x, dx):
        from port_harbour import opening
        from precinct_north import logo

        b = self.box
        z = self.base
        canopy = n in ("74", "80")
        self.frame = (151, 96, 47) if n == "74" else WHITE
        depth = 0.407 if canopy else 0.182
        width = 2.381 if n != "72" else 2.586
        if n in ("72", "78"):
            opening(self, x, depth, z + 0.77, width, 1.459, 4, 1, self.frame)
            if n == "78":
                b(x, -depth - 0.028, z + 1.864, width, 0.093, 0.081, WHITE)
            b(x, -0.098, z + 2.251, width + 0.241, 0.374, 0.164, WHITE)
            b(x, -0.105, z + 2.435, width + 0.367, 0.398, 0.089, ASH)
        else:
            self.light(x, depth, z + 0.776, width, 1.439, 2 if canopy else 3)
        b(x, -depth * 0.414, z - 0.228, width + 0.093, depth, 0.995, self.wall, "brick")
        for sg in (-1, 1):
            b(
                x + sg * width * 0.49,
                -depth * 0.48,
                z + 0.757,
                0.109,
                depth + 0.061,
                1.496,
                self.frame,
            )
        if n == "76":
            for h in (1.104, 1.428, 1.745):
                b(x, -depth - 0.114, z + h, width, 0.052, 0.028, WHITE)
        if n in ("74", "80"):
            self.leaded(x, depth + 0.123, z + 0.782, width - 0.053, 1.413)
        if canopy:
            self.hood(self.x, self.w * 0.982, z + 2.477)
            for sg in (-1, 1):
                a = self.x + sg * (self.w * 0.5 - 0.22)
                for i in range(9):
                    b(
                        a,
                        -0.133 - 0.1 * i,
                        z + 1.736 + 0.076 * i,
                        0.076,
                        0.147,
                        0.132,
                        DARK,
                    )
        upper = 2.054 if n != "72" else 2.377
        if n == "72":
            opening(self, x, 0.099, 3.494, upper, 1.254, 4, 1, WHITE)
        else:
            self.light(x, 0.087, 3.541, upper, 1.239, 3)
            if n == "80":
                self.leaded(x, 0.211, 3.551, upper - 0.014, 1.209)
        g = self.surface(x, -2.37)
        span = self.w * 0.615
        b(x, -2.377, g - 0.425, span, 0.227, 1.21, self.wall, "brick")
        b(x, -2.377, g + 0.766, span + 0.056, 0.249, 0.154, (121, 71, 51), "brick")
        if n == "72":
            for u in np.linspace(x - span * 0.38, x + span * 0.38, 4):
                b(u, -2.499, g + 0.342, 0.356, 0.048, 0.343, DARK)
                for i in range(12):
                    a = i * math.pi / 6
                    b(
                        u + 0.145 * math.cos(a),
                        -2.541,
                        g + 0.515 + 0.137 * math.sin(a),
                        0.076,
                        0.071,
                        0.058,
                        ASH,
                    )
                    b(
                        u + 0.062 * math.cos(2 * a),
                        -2.549,
                        g + 0.515 + 0.065 * math.sin(2 * a),
                        0.053,
                        0.069,
                        0.062,
                        ASH,
                    )
        if n in ("72", "76", "78"):
            for i in (-1, 1):
                a = x + i * 0.364
                b(a, -1.625, g - 0.167, 0.568, 0.581, 1.147, COLOURS["green"])
                b(
                    a,
                    -1.623,
                    g + 0.953,
                    0.607,
                    0.618,
                    0.084,
                    COLOURS["green"] if i == 1 else (52, 86, 132),
                )
        if canopy:
            b(
                x + self.hand * span * 0.456,
                -2.375,
                g - 0.117,
                0.264,
                0.289,
                1.19,
                self.wall,
                "brick",
            )
            for u in np.linspace(dx - 0.607, dx + 0.607, 11):
                b(u, -2.337, g - 0.062, 0.027, 0.06, 0.885, DARK)
            for h in (0.13, 0.694):
                b(dx, -2.337, g + h, 1.243, 0.049, 0.046, DARK)
            if n == "74":
                for u in (x - 0.65, x + 0.65):
                    b(u, -2.593, g - 0.311, 0.055, 0.071, 1.001, DARK)
                b(x, -2.593, g + 0.471, 1.376, 0.073, 0.297, WHITE)
                logo(self, "DERBY ROAD", x, 2.649, g + 0.622, 1.251, 0.152, DARK, None)
            if n == "80":
                for a in range(9):
                    y = -0.381 - a * 0.218
                    b(
                        dx,
                        y,
                        self.surface(dx, y) - 0.351,
                        1.127,
                        0.212,
                        0.38,
                        (154, 84, 53),
                        "brick",
                    )
        tube(
            self,
            self.x - self.hand * (self.w / 2 - 0.066),
            -0.118,
            [(-0.376, 0.053), (self.eave, 0.053)],
            DARK,
            8,
        )
        if self.hand > 0:
            self.flue(self.x - self.w * 0.398)

    def front(self):
        n, k = self.number, self.kind
        x = self.x - self.hand * self.w * 0.174
        dx = self.x + self.hand * (self.w / 2 - 0.824)
        z = self.base
        if n == "15":
            self.angles.append((0, 0, -0.619))
        self.portal(
            dx, k in ("bay", "square", "arch", "tall") or k == "shelter" and n != "17"
        )
        if n in ("72", "74", "76", "78", "80"):
            self.end_row(n, x, dx)
            return
        if n == "15":
            self.angles.pop()
            self.box(
                self.x,
                -0.278,
                z - 0.437,
                self.w * 0.989,
                0.617,
                2.812,
                self.wall,
                "brick",
            )
            self.light(self.x + 0.53, 0.671, z + 0.57, 2.292, 1.641, 3)
            self.leaded(self.x + 0.53, 0.796, z + 0.576, 2.277, 1.628)
            self.light(self.x - 1.071, 0.678, z + 0.57, 0.616, 1.641, 1)
            self.hood(self.x, self.w * 0.993, z + 2.471)
        if n == "17":
            self.box(dx - 0.818, -0.238, z + 1.067, 0.303, 0.127, 0.395, DARK, "paint")
            self.box(dx - 0.818, -0.322, z + 1.354, 0.281, 0.078, 0.04, ASH)
            self.poly(
                [
                    (dx + 0.427, -0.979, z + 2.72),
                    (dx + 0.427, -0.09, z + 2.04),
                    (dx + 0.427, -0.09, z + 2.168),
                    (dx + 0.427, -0.899, z + 2.772),
                ],
                WHITE,
                "paint",
            )
            for i in range(10):
                self.box(
                    dx + (i - 4.5) * 0.116,
                    -2.412,
                    self.surface(dx, -2.412) - 0.099,
                    0.025,
                    0.033,
                    0.884,
                    DARK,
                    "paint",
                )
            for h in (0.107, 0.698):
                self.box(
                    dx,
                    -2.412,
                    self.surface(dx, -2.412) + h,
                    1.161,
                    0.055,
                    0.031,
                    DARK,
                    "paint",
                )
        if n == "15":
            self.dish(self.x + 1.858)
        elif k == "bay" or k == "shelter":
            self.window_bay(x)
            if n == "30":
                # Wrap the dark green band along the three faces of the cap.
                points = [
                    (-1.316, 0.028),
                    (-0.799, -0.677),
                    (0.799, -0.677),
                    (1.316, 0.028),
                ]
                for a, c in pairwise(points):
                    u, v = np.subtract(c, a)
                    self.angles.append(
                        (math.atan2(v, u), x + (a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
                    )
                    self.box(
                        0,
                        -0.166,
                        z + 2.334,
                        math.hypot(u, v) + 0.173,
                        0.166,
                        0.128,
                        (42, 89, 59),
                    )
                    self.angles.pop()
            if k == "shelter":
                self.hood(self.x, self.w * 0.986, z + 2.754)
        elif k == "square":
            self.square_bay(x, z, 2.299)
            if n == "42":
                self.tile = (145, 76, 49)
                self.hood(x, 2.617, z + 2.571)
        else:
            self.light(x, 0.057, z + 0.788, 2.336, 1.281, 3)
            if k == "hood":
                self.hood(self.x, self.w * 0.982, z + 2.477)
        if k == "tall":
            for h in (3.227, 5.719):
                self.light(x, 0.053, z + h, 1.383, 1.306)
                self.light(dx, 0.049, z + h, 0.806, 1.297, 1)
        elif n == "15":
            for a in (-0.986, 0.752):
                self.light(self.x + a, 0.047, 3.577, 1.169, 1.313, 2)
                self.leaded(self.x + a, 0.168, 3.586, 1.163, 1.305)
        elif n == "17":
            self.light(x, 0.055, 3.571, 2.063, 1.418, 3)
            self.box(x, -0.192, 4.672, 0.713, 0.04, 0.056, WHITE, "paint")
        elif n in (
            "11",
            "29",
            "33",
            "34",
            "38",
            "44",
            "68",
        ):
            self.light(x, 0.042, 3.546, 1.893, 1.231, 3)
            if n in ("29", "38"):
                self.leaded(x, 0.153, 3.548, 1.892, 1.223)
                self.leaded(x, 0.164, z + 0.79, 2.319, 1.274)
        elif n == "62":
            self.light(x, 0.047, 3.557, 1.204, 1.158, 2)
        elif n in ("13", "70"):
            self.trim(x, 3.491, 1.237, 1.476, 1)
            self.light(dx, 0.036, 3.527, 0.716, 1.37, 1)
        else:
            self.trim(x, 3.489, 1.226, 1.481, 1)
        if n in ("13", "27"):
            self.box(self.x, -0.03, -0.485, self.w, 0.087, 0.976, self.panel, "paint")
        if n in ("23", "25", "33", "41", "45", "46"):
            self.dish(self.x - self.hand * 1.65)
        if n == "33":
            for j in range(-4, 5):
                for s in (-1, 1):
                    self.box(
                        dx + 0.149 * j,
                        -0.049,
                        4.224 + s * (4 - abs(j)) * 0.143,
                        0.162,
                        0.104,
                        0.159,
                        (115, 89, 62),
                        "brick",
                    )
        if n == "68":
            for h in (3.168, 4.946):
                self.box(
                    self.x,
                    -0.049,
                    h,
                    self.w,
                    0.119,
                    0.118,
                    COLOURS["buffbrick"],
                    "brick",
                )
        tube(
            self,
            self.x - self.hand * (self.w / 2 - 0.068),
            -0.09,
            [(-0.427, 0.056), (self.eave, 0.056)],
            DARK,
            8,
        )
        if self.hand > 0:
            self.flue(self.x - self.w * 0.398)
        if n in ("42", "36", "62"):
            wall = self.wall if n == "42" else WHITE if n == "36" else (106, 108, 107)
            g = self.surface(x, -2.377)
            width = self.w * (0.766 if n == "62" else 0.64)
            self.box(x, -2.377, g - 0.359, width, 0.189, 1.163, wall)
            self.box(x, -2.377, g + 0.802, width + 0.047, 0.222, 0.064, ASH)
            self.box(
                x - self.hand * (width / 2 - 0.064),
                -1.231,
                g - 0.299,
                0.157,
                2.343,
                1.135,
                wall,
            )
        else:
            self.garden(x, self.w * 0.617, 2.377)
        if n in ("13", "15", "17", "28", "36", "38", "41", "45", "60"):
            for j in range(2 if n in ("17", "45", "60") else 1):
                t = x + (j - 0.5) * 0.603
                ground = self.surface(t, -1.683)
                self.box(
                    t, -1.683, ground - 0.116, 0.565, 0.563, 1.046, COLOURS["green"]
                )
                self.box(
                    t,
                    -1.683,
                    ground + 0.911,
                    0.597,
                    0.597,
                    0.088,
                    COLOURS["green"] if not j else (53, 81, 122),
                )
        if n in ("15", "45"):
            if n == "15":
                x = self.x - self.w * 0.514
            h = self.surface(x, -3.361)
            tube(
                self,
                x,
                -3.361,
                [(h - 0.196, 0.041), (h + 2.812, 0.037)]
                if n == "15"
                else [(h - 0.196, 0.089), (h + 5.703, 0.073)],
                HEATH,
                10,
                "paint",
            )
            if n == "15":
                self.box(x, -3.455, h + 2.392, 0.454, 0.042, 0.311, WHITE)
                self.box(
                    x - 0.106, -3.481, h + 2.49, 0.139, 0.015, 0.136, (54, 86, 145)
                )


def build(m, key):
    b = Derby(rows()[key], REGISTER[key])
    if b.kind == "back":
        b.yard_block()
    else:
        b.shell()
        if b.kind == "broad":
            b.broad()
        else:
            b.front()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
