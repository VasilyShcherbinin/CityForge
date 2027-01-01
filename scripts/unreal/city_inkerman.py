"""Inkerman Road in Woolston, built from the survey and address-level study.

The courts in the west, the modern semis, Knightwood Court and the eastern
Victorian pairs need different street axes. The study distinguishes measured
but inferred plans from houses seen in numbered photographs.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    CHARCOAL,
    CLAY,
    COLOURS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    SLATE,
    WHITE,
    House,
    frame_for,
    roof,
)
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/inkerman.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


def frame(r, n):
    q, u, v, o = frame_for(r, "0")
    if n in {"1", "3", "13", "15", "40E"}:
        v = np.array([-v[1], v[0]]) * np.sign(v[0])
    elif n == "48":
        v = -v
    elif n == "11":
        v = np.array([v[1], -v[0]])
    else:
        return q, u, v, o
    p = np.asarray(r["outline"][0])
    u = np.array([v[1], -v[0]])
    mat = np.stack([u, v]).T
    q = p @ mat
    o = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min()]) @ mat.T
    return (p - o) @ mat, u, v, o


class Plot(House):
    def __init__(self, r, s):
        self.plot = n = s["plot"]
        self.number = "40" if n == "40E" else "" if n == "END" else n
        self.q, self.u, self.v, self.origin = frame(r, n)
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.rng = np.random.default_rng(int(r["id"][4:]))
        self.shape = sh.Polygon(self.q)
        self.width = np.ptp(self.q[:, 0])
        self.wall, self.panel, self.door = [COLOURS[c] for c in s["finish"]]
        self.frame = FRAME
        self.tile = SLATE
        self.single = False
        self.role = "paint" if n == "58" else "brick"
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "0", self.q, self.v, self.origin
        )
        self.base = self.surface(0, -0.516) + 0.152
        if n == "40E":
            # Three levels at the east apartment block, shallow upper roof.
            self.high = 10.02
            self.pitch = 0.164
        if n == "52":
            self.high = 9.264
            self.peak = 6.47
            self.pitch = 0.426
        if n in ("45", "47"):
            # Align the shared canopy and gable at one world level.
            self.base = 18.073 - self.z
            self.high = 23.302 - self.z + self.peak * self.pitch
        self.eave = self.high - self.peak * self.pitch
        self.face = [
            (a, b)
            for a, b in pairwise(self.q)
            if b[0] - a[0] > 1.67 and max(a[1], b[1]) < 4.823
        ]
        self.old = n in {
            "55",
            "57",
            "58",
            "59",
            "60",
            "61",
            "62",
            "64",
            "66",
            "68",
            "70",
            "72",
        }
        self.hand = -1 if n in {"55", "59", "60", "64", "68", "72"} else 1

    def chimney(self, x):
        z = self.high - 0.896
        self.box(x, self.peak, z, 0.591, 0.769, 1.492, HEATH, "brick")
        self.box(x, self.peak, z + 1.412, 0.67, 0.837, 0.14, ASH)
        for dy in (-0.184, 0.184):
            self.pole(x, self.peak + dy, 0.124, z + 1.53, z + 1.92, CLAY, 8)

    def gable(self, x, width, bottom, height, depth, colour, trim=WHITE):
        # Front cross roof cut back into the main slope, with projecting boards.
        a = width / 2
        face = -depth
        reach = min(self.peak, height / self.pitch) + 0.13
        self.poly(
            [(x - a, face, bottom), (x + a, face, bottom), (x, face, bottom + height)],
            colour,
            "paint",
        )
        for side in (-1, 1):
            x1 = x + a * side
            self.poly(
                [
                    (x1, face, bottom),
                    (x1, 0.041, bottom),
                    (x, 0.041, bottom + height),
                    (x, face, bottom + height),
                ][::side],
                self.tile,
                "tile",
            )
            self.poly(
                [
                    (x1, 0.041, bottom),
                    (x, reach, bottom + height),
                    (x, 0.041, bottom + height),
                ][::side],
                self.tile,
                "tile",
            )
            self.poly(
                [
                    (x1, face - 0.055, bottom),
                    (x, face - 0.055, bottom + height),
                    (x, face - 0.055, bottom + height - 0.151),
                    (x1, face - 0.055, bottom - 0.151),
                ][::side],
                trim,
                "paint",
            )
        self.box(x, face + 0.038, bottom - 0.113, width, 0.087, 0.126, trim, "paint")

    def approach(self, x, width, kind):
        y = -2.867
        c = (167, 60, 40) if self.plot in ("66", "68") else self.wall
        z = self.surface(x, y)
        if kind == "picket":
            for u in np.arange(x - width * 0.5, x + width * 0.5, 0.174):
                self.box(u, y, z - 0.336, 0.111, 0.075, 1.206, (176, 158, 129), "paint")
            for h in (0.218, 0.674):
                self.box(x, y + 0.069, z + h, width, 0.087, 0.087, ASH)
        else:
            self.box(x, y, z - 0.676, width, 0.243, 1.087, c, "brick")
            for d in (-1, 1):
                self.box(
                    x + d * (width - 0.323) * 0.5,
                    y,
                    z - 0.653,
                    0.334,
                    0.356,
                    1.429,
                    c,
                    "brick",
                )
            if self.plot in ("66", "68"):
                self.box(x, y, z + 0.748, width, 0.045, 0.041, IVORY, "paint")
                for dx in np.arange(-width / 2 + 0.281, width / 2 - 0.223, 0.163):
                    self.box(x + dx, y, z + 0.392, 0.021, 0.024, 0.356, IVORY, "paint")

    def victorian(self):
        n = self.plot
        hand = self.hand
        x = hand * self.width * 0.182
        d = -hand * (self.width * 0.5 - 0.867)
        w = min(2.86, self.width * 0.525)
        z = self.base
        if n in ("58", "60", "62", "64"):
            self.bay(x, w, self.eave)
            if n in ("58", "60"):
                col = COLOURS["blue"] if n == "58" else WHITE
                self.entry(d, 0, 1.074, z, False)
                for a, b in pairwise(np.linspace(0, math.pi, 17)):
                    self.poly(
                        [
                            (d + r * math.cos(t), -0.226, z + 1.982 + r * math.sin(t))
                            for t, r in ((a, 0.51), (a, 0.674), (b, 0.674), (b, 0.51))
                        ],
                        col,
                        "paint",
                    )
                for j in [-1, 1]:
                    self.box(
                        d + j * 0.596, -0.093, z, 0.154, 0.199, 1.955, WHITE, "paint"
                    )
                if n == "58":
                    self.box(
                        x, -0.655, z - 0.151, w * 0.677, 0.059, 0.248, col, "paint"
                    )
            else:
                self.entry(d, 0, 1.172, z)
        else:
            self.single = True
            self.bay(x, w, z + 2.458)
            self.single = False
            self.box(
                x,
                -0.082,
                z + 2.48,
                w + 0.062,
                0.199,
                self.eave - z - 2.466,
                self.wall,
                self.role,
            )
            self.gable(
                x,
                w + 0.258,
                self.eave,
                1.076,
                0.259,
                self.wall,
                DARK if n == "72" else IVORY,
            )
            trim = self.panel
            for dx in (-0.511, 0.511):
                self.light(x + dx, 0.233, z + 3.307, 0.837, 1.495, 1)
            self.box(x, -0.282, z + 4.795, 2.144, 0.18, 0.157, trim, "paint")
            if n == "70":
                self.box(x, -0.753, z + 2.235, w * 0.758, 0.117, 0.17, DARK, "paint")
            if n == "68":
                self.box(
                    x, -0.647, z - 0.49, w * 0.681, 0.081, 1.091, (168, 58, 39), "paint"
                )
            self.entry(d, 0, 1.18, z)
        self.light(d, 0.052, z + 3.293, 0.764, 1.481, 1)
        if n in ("55", "58", "59", "64", "68", "72"):
            self.chimney(hand * (self.width * 0.5 - 0.424))
        if n in ("59", "61", "66", "68", "70", "72", "64"):
            self.approach(x, w + 0.341, "picket" if n in ("64", "70") else "brick")

    def square(self):
        # 51-53: plain eave with two upper sashes above a square shallow bay.
        left = self.plot == "51"
        x = 0.843 if left else 0
        z = self.base
        self.box(x, -0.351, -0.628, 3.276, 0.776, z + 3.461, self.wall, "brick")
        self.box(x, -0.361, z + 2.805, 3.477, 0.94, 0.102, SLATE, "tile")
        for dx in (-0.641, 0.641):
            self.light(x + dx, 0.782, z + 0.754, 1.031, 1.486, 1)
            self.light(x + dx * 0.84, 0.065, z + 3.523, 0.816, 1.586, 1)
        self.box(x, -0.795, z + 2.24, 2.766, 0.142, 0.174, WHITE, "paint")
        self.box(x, -0.123, z + 5.107, 2.263, 0.172, 0.128, IVORY, "paint")
        if left:
            self.entry(-2.238, 4.298, 1.132, z)
            self.chimney(0.885)
            self.approach(x, 3.591, "brick")
        else:
            self.angles.append((math.pi * 0.5, self.width / 2, 2.363))
            self.entry(0, 0, 1.109, z)
            self.angles.pop()

    def flats(self):
        """49. Three views pin the street wall, courtyard and rear entrance."""
        # The returns show pitched ends separated by a broad, nearly level crown.
        self.eave = 5.866
        self.high = 8.214
        self.pitch = 0.773
        self.peak = 3.033
        for a, b, ridge in (
            (-1, 3.033, 3.033),
            (3.033, 8.926, None),
            (8.926, 14, 8.926),
        ):
            prism(
                self,
                self.shape.intersection(sh.box(-9, a, 9, b)),
                -1.437,
                self.high,
                self.wall,
                "brick",
                1,
                ridge,
                self.pitch,
                self.tile,
            )
        z = self.base

        def paired(x, front):
            # Flat 3 shows a rectangular front infill. The diagonal bracing
            # visible on the rear at Flat 1 does not continue round the house.
            self.gable(
                x,
                3.668,
                5.859,
                1.952,
                0.181,
                (168, 171, 170) if front else IVORY,
                WHITE,
            )
            if front:
                self.box(x, -0.216, 5.918, 1.078, 0.084, 0.912, WHITE, "paint")
                self.box(
                    x, -0.272, 5.997, 0.921, 0.034, 0.741, (137, 148, 151), "paint"
                )
                for side in (-1, 1):
                    self.poly(
                        [
                            (x + side * dx, -0.292, h)
                            for dx, h in (
                                (0.004, 7.481),
                                (0.004, 7.618),
                                (1.543, 5.988),
                                (1.429, 5.988),
                            )
                        ][::side],
                        SLATE,
                        "paint",
                    )
            else:
                self.box(x, -0.214, 5.906, 0.109, 0.074, 1.627, WHITE, "paint")
            for i in (-1, 1):
                if not front:
                    self.poly(
                        [
                            (x + i * xx, -0.239, h)
                            for xx, h in (
                                (0.015, 5.881),
                                (0.162, 5.881),
                                (0.989, 6.712),
                                (0.921, 6.787),
                            )
                        ],
                        WHITE,
                        "paint",
                    )
                for h in (0.753, 3.449):
                    mid = x + i * 0.837
                    self.light(mid, 0.052, z + h, 1.057, 1.367, 1)
                    self.box(
                        mid, -0.168, z + h + 0.649, 1.059, 0.043, 0.053, FRAME, "paint"
                    )
                    self.box(
                        mid,
                        -0.066,
                        z + h + 1.374,
                        1.214,
                        0.162,
                        0.164,
                        (166, 89, 62),
                        "brick",
                    )
            for h in (0.756, 3.45):
                self.light(-2.673 if front else 2.821, 0.039, z + h, 0.452, 1.325, 1)

        self.box(0, -0.065, 5.735, 6.581, 0.236, 0.108, FRAME, "paint")
        paired(-0.635, True)
        self.light(2.322, 0.061, z + 3.454, 0.974, 1.364, 1)
        self.door = (173, 194, 193)
        self.entry(2.269, 0, 1.161, z, False)
        self.gable(2.269, 1.788, z + 2.243, 0.872, 0.836, self.wall)
        self.box(2.269, -0.543, z + 2.109, 1.317, 0.087, 0.083, FRAME, "paint")
        for side in (-1, 1):
            x = 2.269 + side * 0.632
            self.box(x, -0.376, z + 1.994, 0.096, 0.826, 0.144, WHITE, "paint")
            self.poly(
                [
                    (x - 0.052, -y, z + h)
                    for y, h in (
                        (0.134, 1.443),
                        (0.134, 1.626),
                        (0.572, 2.012),
                        (0.695, 2.012),
                    )
                ],
                FRAME,
                "paint",
            )
        self.box(2.971, -0.073, z + 1.268, 0.205, 0.087, 0.141, CHARCOAL, "paint")
        # The rear door occupies the recessed right-hand return.
        self.angles.append((math.pi, 0, 12.535))
        paired(0.825, False)
        self.angles.pop()
        self.angles.append((math.pi, 0, 10.25))
        self.box(-2.186, -0.069, z - 0.115, 1.032, 0.178, 2.221, FRAME, "paint")
        self.box(
            -2.186, -0.159, z - 0.084, 0.895, 0.054, 2.081, COLOURS["blue"], "paint"
        )
        self.gable(-2.186, 1.695, z + 2.197, 0.741, 0.684, self.wall)
        self.angles.pop()
        # Four bins on the private frontage. Keep the side drive and the
        # approach to the threshold clear of the former oversized bin row.
        for i in range(4):
            x = 2.159
            y = -2.352 - i * 0.648
            a = self.surface(x, y)
            self.box(x, y, a + 0.081, 0.496, 0.547, 0.827, COLOURS["green"], "paint")
            self.box(x, y, a + 0.881, 0.539, 0.593, 0.074, (51, 82, 68), "paint")
            for u in (-0.161, 0.161):
                self.box(x + u, y, a - 0.054, 0.092, 0.128, 0.194, DARK, "paint")

    def knightwood(self):
        z = self.base
        w = self.width
        self.box(
            0, -0.039, z + 2.554, w, 0.139, self.eave - z - 2.54, self.panel, "paint"
        )
        self.box(0, -0.149, z + 2.491, w + 0.22, 0.294, 0.148, WHITE, "paint")
        for x, width, count in [
            (-3.823, 1.946, 3),
            (0.228, 1.747, 2),
            (4.133, 0.783, 1),
        ]:
            tall = x == 0.228
            self.light(
                x,
                0.128,
                z + (0.228 if tall else 0.826),
                width,
                2.048 if tall else 1.248,
                count,
            )
            self.light(
                x,
                0.16,
                z + (2.884 if tall else 3.619),
                width,
                2.052 if tall else 1.217,
                count,
            )
        self.box(0.228, -0.473, z + 3.762, 1.981, 0.054, 0.059, DARK, "paint")
        self.box(0.228, -0.371, z + 2.777, 1.986, 0.442, 0.093, DARK, "paint")
        for x in np.linspace(-0.719, 1.171, 15):
            self.box(x, -0.472, z + 2.81, 0.036, 0.037, 0.956, DARK, "paint")
        for x in (-2.704, 2.477):
            self.box(
                x, 1.395, self.eave - 0.105, 1.914, 3.021, 1.601, CHARCOAL, "paint"
            )
            self.box(x, 1.393, self.eave + 1.467, 2.051, 3.146, 0.121, DARK, "paint")
            self.light(x, 0.161, self.eave + 0.051, 1.657, 1.307, 3)
        for x in (-4.945, -2.424, 0.088, 2.609):
            # Follow the tilted forecourt instead of levelling it.
            for i in range(10):
                y = -0.515 - 0.451 * i
                self.box(
                    x,
                    y,
                    self.surface(x, y) + 0.023,
                    0.088,
                    0.457,
                    0.019,
                    IVORY,
                    "paint",
                )

    def semis(self):
        # Each of the two separate records carries half the gable over the party wall.
        side = 1 if self.plot == "45" else -1
        z = self.base
        edge = side * self.width * 0.5
        x = edge - side * 1.25
        y = edge - side * 4.265
        self.entry(x, 0, 1.254, z, False)
        self.light(x, 0.053, z + 3.134, 1.223, 1.323)
        self.light(y, 0.061, z + 0.786, 2.051, 1.334, 3)
        self.light(y, 0.064, z + 3.169, 1.977, 1.267, 3)
        for a in [x, y]:
            self.box(
                a,
                -0.16,
                z + 3.774,
                1.226 if a == x else 1.978,
                0.057,
                0.047,
                WHITE,
                "paint",
            )
        inner = edge - side * 2.46
        h = self.eave
        self.poly(
            [(inner, -0.124, h), (edge, -0.124, h), (edge, -0.124, h + 1.228)][::side],
            CLAY,
            "brick",
        )
        self.poly(
            [(inner, -0.245, h), (edge, -0.245, h + 1.228), (edge, 3.144, h + 1.228)][
                ::side
            ],
            self.tile,
            "tile",
        )
        self.poly(
            [
                (inner, -0.272, h),
                (edge, -0.272, h + 1.228),
                (edge, -0.272, h + 1.061),
                (inner, -0.272, h - 0.167),
            ][::-side],
            IVORY,
            "paint",
        )
        self.poly(
            [
                (inner, -1.031, z + 2.226),
                (edge, -1.031, z + 2.226),
                (edge, 0.157, z + 2.899),
                (inner, 0.157, z + 2.899),
            ][::side],
            SLATE,
            "tile",
        )
        self.box(x, -1.026, z + 2.164, 2.522, 0.14, 0.127, WHITE, "paint")
        self.box(inner, -0.823, z - 0.346, 0.128, 0.128, 2.636, DARK, "paint")
        if side == 1:
            for dx in (-0.854, 0.854):
                for step in range(4):
                    u = -1.029 - step * 0.618
                    top = z + 0.836 - step * 0.062
                    self.box(
                        x + dx,
                        u,
                        z - 0.48,
                        0.041,
                        0.043,
                        top - z + 0.48,
                        FRAME,
                        "paint",
                    )
                    self.box(x + dx, u, top, 0.045, 0.668, 0.056, FRAME, "paint")

    def court(self):
        # Resolve each actual front wall separately, including the diagonal
        # return at number 11 and the apartment block's multiple setbacks.
        n = self.plot
        for j, (a, b) in enumerate(self.face):
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            w = np.linalg.norm(b - a)
            hand = (
                1
                if n
                in (
                    "1",
                    "5",
                    "9",
                    "13",
                    "4A",
                    "6",
                    "10",
                    "14",
                    "18",
                    "22",
                    "28",
                    "32",
                    "36",
                    "29",
                    "33",
                    "37",
                    "42",
                    "46",
                    "41",
                    "50",
                )
                else -1
            )
            z = self.base
            if n == "40E":
                count = max(1, round(w / 2.29))
                for x in np.linspace(-w / 2, w / 2, count + 1)[:-1]:
                    c = x + w / (count * 2)
                    for level in range(3):
                        if level == 0 and j == 1:
                            self.entry(c, 0, 1.176, z)
                        else:
                            self.light(
                                c,
                                0.051,
                                z + 0.764 + level * 2.606,
                                min(1.534, w * 0.374),
                                1.277,
                            )
            elif n == "11" and j == 1:
                for h in (0.819, 3.293):
                    self.light(0, 0.071, z + h, 2.223, 1.302, 3)
            else:
                dx = hand * (w * 0.5 - 1.048)
                offset = -hand * 0.941
                span = min(2.732, w - 2.687)
                self.entry(dx, 0, 1.212, z)
                self.light(offset, 0.059, z + 0.746, span, 1.321, 3)
                self.light(offset, 0.055, z + 3.216, span - 0.238, 1.201, 2)
                self.light(dx, 0.061, z + 3.308, 1.121, 1.106)
                if w > 6.92:
                    for level in (0.871, 3.318):
                        self.light(
                            -hand * (w * 0.5 - 0.709), 0.049, z + level, 0.765, 1.061, 1
                        )
                if n in ("41", "43", "50", "1", "3", "13", "15"):
                    self.box(
                        offset,
                        -0.029,
                        z + 2.119,
                        span + 0.164,
                        0.114,
                        1.004,
                        self.panel,
                        "paint",
                    )
            self.angles.pop()

    def mixed(self):
        # The broad No. 2 and 56 footprints both contain low and tall returns.
        # Local roof samples distinguish these from the main street block.
        if self.plot == "2":
            low = self.shape.intersection(sh.box(-18, -1, 1.04, 18))
            high = self.shape.difference(low)
            self.high = 7.223
            self.eave = 5.153
            prism(self, low, -1.479, 3.824, self.wall, "brick", 1, 3.131, 0.344, SLATE)
            prism(
                self,
                high,
                -1.479,
                self.high,
                self.wall,
                "brick",
                0,
                5.431,
                0.467,
                SLATE,
            )
            for x in (-8.081, -5.117, -1.932):
                self.light(x, 0.072, 0.785, 2.073, 1.294, 3)
            self.entry(3.04, 1.706, 1.216, 0.171)
            for x in (5.399, 8.213):
                for z in (0.828, 3.612):
                    self.light(x, -1.619, z, 1.842, 1.279)
        else:
            tall = sh.box(0.084, -1, 9, 10.252)
            upper = sh.box(-9, 6.28, 9, 18.472).difference(tall)
            self.high = 8.372
            self.eave = 5.942
            prism(
                self,
                self.shape.intersection(tall),
                -1.477,
                self.high,
                CLAY,
                "brick",
                1,
                5.101,
                0.501,
                SLATE,
            )
            prism(
                self,
                self.shape.intersection(upper),
                -1.477,
                5.789,
                IVORY,
                "paint",
                roof=SLATE,
            )
            prism(
                self,
                self.shape.difference(tall.union(upper)),
                -1.477,
                2.953,
                IVORY,
                "paint",
                roof=SLATE,
            )
            self.entry(1.362, 0.019, 1.064, 0.082)
            for z in (0.764, 3.499):
                self.light(4.427, 0.063, z, 2.457, 1.417, 3)
            self.light(1.362, 0.068, 3.525, 1.387, 1.282)
            self.light(-3.218, -0.361, 0.728, 3.527, 1.398, 4)

    def west_road(self):
        # The sales photograph faces the eastern return from West Road.
        from city_gainsford import long_hip

        tile = (147, 99, 76)
        b = self.box
        long_hip(self, -1, 9.512, 3.571, 5.177, 7.428, self.wall, "brick", tile)
        long_hip(self, 9.512, 18, 2.438, 5.173, 6.831, self.wall, "brick", tile)
        b(-0.621, 4.782, 6.37, 0.912, 0.896, 1.945, self.wall, "brick")
        b(-0.621, 4.782, 8.264, 1.059, 0.989, 0.128, HEATH, "brick")
        b(0.997, 13.091, 6.474, 0.549, 0.465, 0.931, self.wall, "brick")
        b(0.997, 13.091, 7.371, 0.678, 0.571, 0.118, IVORY)
        # Broad bedroom opening over a white panel and concealed doorway.
        self.angles.append((-math.pi * 0.5, -3.705, 5.741))
        b(0, -0.179, -0.191, 3.731, 0.455, 5.385, self.wall, "brick")
        b(0, -0.469, 2.291, 3.246, 0.263, 1.122, IVORY, "paint")
        self.light(0, 0.511, 3.453, 3.124, 1.507, 5)
        b(0, -0.378, 5.089, 3.852, 0.893, 0.178, IVORY)
        b(0, -0.796, 5.221, 4.028, 0.162, 0.106, CHARCOAL)
        for a in (-1, 1):
            self.poly(
                [
                    (a * 2.051, -0.823, 5.293),
                    (a * 2.051, 0.551, 5.293),
                    (0, 0.547, 6.064),
                ][::a],
                tile,
                "tile",
            )
        self.poly(
            [(-2.051, -0.823, 5.293), (2.051, -0.823, 5.293), (0, 0.547, 6.064)],
            tile,
            "tile",
        )
        b(0.724, -0.467, 0.032, 1.116, 0.193, 2.184, WHITE)
        b(0.724, -0.572, 0.083, 0.968, 0.082, 2.051, CHARCOAL)
        b(0.724, -0.633, 1.32, 0.719, 0.041, 0.694, (72, 88, 90), "glass")
        self.light(-0.861, 0.415, 0.882, 1.416, 1.189)
        for i in (-2.489, 3.638):
            for z in (0.852, 3.452):
                self.light(i, 0.081, z, 1.02, 1.237)
        self.angles.pop()
        self.angles.append((-math.pi * 0.5, -1.616, 10.613))
        self.light(0.018, 0.084, 3.569, 1.392, 1.041)
        self.light(0.021, 0.082, 0.923, 1.357, 1.173)
        self.angles.pop()
        for z in (0.847, 3.416):
            self.light(-0.178, 0.088, z, 2.377, 1.399, 3)
        self.angles.append((math.pi, 0.98, 16.853))
        self.light(0, 0.084, 1.123, 1.551, 0.926)
        self.angles.pop()
        # Two wall runs follow the surveyed bend. The gate is on the longer
        # garden return, with a small timber cap below the brick piers.
        for i, (p, q) in enumerate(
            pairwise([(-6.523, 0.18), (-9.792, 11.932), (-11.387, 16.413)])
        ):
            length = math.dist(p, q)
            self.angles.append((math.atan2(q[1] - p[1], q[0] - p[0]), *p))
            z = self.surface(*p) - 0.368
            if not i:
                b(length * 0.5, 0, z, length, 0.337, 1.621 - z, (126, 75, 56), "brick")
                b(length * 0.5, 0, 1.571, length, 0.385, 0.091, (103, 80, 70), "brick")
            else:
                for j in range(26):
                    b(
                        (j + 0.5) * length / 26,
                        0,
                        z,
                        length / 26 - 0.011,
                        0.172,
                        1.437 - z,
                        (143 + 3 * (j % 3), 135, 122),
                        "paint",
                    )
                for j in (1, 12, 24):
                    b(
                        (j + 0.5) * length / 26,
                        -0.097,
                        z,
                        0.082,
                        0.119,
                        1.467 - z,
                        HEATH,
                    )
                b(length - 0.141, 0, z, 0.281, 0.446, 1.774 - z, self.wall, "brick")
            b(0.155, 0, z, 0.351, 0.456, 1.773 - z, self.wall, "brick")
            self.angles.pop()

    def generate(self):
        if self.plot == "END":
            return self.west_road()
        if self.plot in ("2", "56"):
            self.mixed()
            return
        if self.plot == "49":
            return self.flats()
        self.envelope()
        if self.old:
            self.victorian()
        elif self.plot in ("51", "53"):
            self.square()
        elif self.plot == "52":
            self.knightwood()
        elif self.plot in ("45", "47"):
            self.semis()
        else:
            self.court()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
