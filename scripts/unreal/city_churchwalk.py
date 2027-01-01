"""St Michael's Street industrial and bank ranges with two yard wings on Bugle Street."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/churchwalk.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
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


class Walk(Row):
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

    def arch(self, x, z, w, h, r, door=False):
        # Stone ring above a sash. Slightly pointed segment at the top key.
        from precinct_north import rod

        d = 0.123
        c = (188, 183, 174)
        if door:
            self.box(x, -0.067, z, w, 0.129, h, (42, 48, 52), "paint")
            for s in (-1, 1):
                for i in range(3):
                    self.panel(
                        x + s * 0.427,
                        0.162,
                        z + 0.166 + i * 0.846,
                        0.683,
                        0.741,
                        (54, 61, 65),
                    )
            self.box(x + 0.105, -0.171, z + 1.128, 0.077, 0.078, 0.215, BUFF, "paint")
        else:
            self.light(x, z, w, h, d, WHITE, 1)
            self.panel(x, 0.16, z + 0.486 * h, w, 0.072, WHITE)
        for s in (-1, 1):
            self.box(x + s * (w * 0.5 + 0.079), -0.108, z, 0.186, 0.248, h, c, "ashlar")
        arc = [
            (x + (w * 0.5 + 0.063) * math.cos(t), -0.15, z + h + r * math.sin(t))
            for t in np.linspace(0, math.pi, 13)
        ]
        for j, (a, b) in enumerate(pairwise(arc)):
            self.poly([(x, -0.138, z + h), a, b], (55, 62, 65), "glass")
            rod(self, a, b, 0.146, WHITE if j % 3 == 1 else c, 5, "ashlar")
        self.box(x, -0.135, z + h + r - 0.071, 0.304, 0.315, 0.327, PALE, "ashlar")
        if not door:
            self.box(x, -0.122, z - 0.131, w + 0.472, 0.384, 0.128, c, "ashlar")

    def hoist(self):
        from core_square import roof

        # Facing north. The 2024 point cloud rises to the ridge then flattens.
        w = self.w
        v = self.plan.intersection(sh.box(-1, 1.42, 16, 10))
        prism(
            self,
            v.intersection(sh.box(-1, 0, 16, 5.74)),
            -1.12,
            12.558,
            (144, 78, 62),
            "brick",
            axis=1,
            ridge=5.74,
            rise=0.574,
            roof=SLATE,
        )
        prism(
            self,
            v.intersection(sh.box(-1, 5.74, 16, 10)),
            -1.12,
            12.558,
            (132, 83, 67),
            "brick",
            roof=PITCH,
        )
        self.angles.append((0, w / 2, 1.42))
        for s in (-1, 1):
            for x in (s * 2.613, s * 5.191):
                self.arch(x, 0.557, 1.377, 2.071, 0.347)
                self.arch(x, 4.219, 1.379, 1.909, 0.37)
                self.light(x, 7.772, 1.375, 1.973, 0.121, WHITE, 1)
                self.panel(x, 0.17, 8.776, 1.286, 0.076, WHITE)
                for j in (-1, 1):
                    self.box(
                        x + j * 0.768,
                        -0.085,
                        7.699,
                        0.191,
                        0.224,
                        2.136,
                        PALE,
                        "ashlar",
                    )
                self.box(x, -0.124, 7.642, 1.914, 0.356, 0.163, PALE, "ashlar")
                self.box(x, -0.119, 9.747, 1.884, 0.285, 0.227, PALE, "ashlar")
            for i in range(24):
                self.box(
                    s * 6.787,
                    -0.094,
                    i * 0.418,
                    0.292 + 0.149 * (i % 2),
                    0.222,
                    0.386,
                    PALE,
                    "ashlar",
                )
            self.box(s * 3.961, -0.091, 3.315, 4.485, 0.183, 0.616, PALE, "ashlar")
            self.box(
                s * 3.961, -0.194, 3.418, 4.233, 0.047, 0.383, (192, 188, 179), "ashlar"
            )
            self.box(s * 6.401, -0.114, -0.329, 0.109, 0.221, 10.622, INK, "paint")
            self.box(
                s * 4.018,
                -0.079,
                -0.536,
                5.963,
                0.205,
                0.893,
                (167, 163, 156),
                "ashlar",
            )
        self.arch(0, -0.284, 2.038, 2.558, 0.976, True)
        for z, w1, d in (
            (10.017, w, 0.222),
            (10.137, w, 0.352),
            (10.26, w + 0.093, 0.427),
        ):
            self.box(0, -d / 2, z, w1, d, 0.102, WHITE if d < 0.4 else INK, "ashlar")
        self.box(0, -0.314, 3.385, 2.836, 0.718, 6.883, PALE, "ashlar")
        for z in (3.693, 7.317):
            self.light(0, z, 1.895, 2.504, 0.691, WHITE, 2)
            self.panel(0, 0.741, z + 0.993, 1.824, 0.039, WHITE)
            for s in (-1, 1):
                self.box(
                    1.298 * s, -0.721, z - 0.228, 0.161, 0.181, 3.475, WHITE, "ashlar"
                )
        for z in (3.204, 6.767, 10.114):
            self.box(0, -0.402, z, 3.012, 0.864, 0.198, WHITE, "ashlar")
        self.angles.append((math.pi * 0.5, 0, 0.683))
        roof(self, 0, 0, 3.363, 3.251, 10.395, 1.175)
        self.angles.pop()
        self.poly(
            [(-1.475, -1.007, 10.361), (1.475, -1.007, 10.361), (0, -1.007, 11.499)],
            WHITE,
            "paint",
        )
        self.panel(0, 1.019, 10.464, 0.513, 0.296, CHAR)
        self.panel(0, 1.019, 10.899, 0.293, 0.129, CHAR)
        logo(
            self, "COOKSEY, SON & BURCH", -3.961, 0.239, 3.613, 4.412, 0.347, INK, None
        )
        logo(self, "PROVISION MERCHANTS", 3.961, 0.239, 3.613, 4.412, 0.347, INK, None)
        self.light(0, 0.038, 1.82, 2.184, 0.198, INK, 2)
        self.panel(0, 0.247, 0.741, 1.767, 0.068, INK)
        self.box(0, -0.463, 3.463, 2.218, 0.726, 0.091, CHAR, "paint")
        for t in np.linspace(-1.012, 1.012, 15):
            self.box(t, -0.834, 3.518, 0.032, 0.029, 0.926, CHAR, "paint")
        self.box(0, -0.83, 4.438, 2.079, 0.055, 0.072, CHAR, "paint")
        self.angles.pop()
        w = self.face(4)
        for x in np.linspace(1.863, w - 1.864, 5):
            for j in range(3):
                self.light(x, 1.122 + 3.32 * j, 1.235, 1.719, 0.091, PALE, 2)
        self.angles.pop()

    def buff(self):

        p = self.plan.intersection(sh.box(-1, 1.54, 16, 11))
        prism(
            self,
            p,
            -1.084,
            12.226,
            (164, 127, 82),
            "brick",
            axis=1,
            ridge=4.632,
            rise=0.577,
            roof=SLATE,
        )
        self.angles.append((0, self.w / 2, 1.54))
        stone = (119, 97, 73)
        for z, d in ((3.541, 0.327), (3.714, 0.227), (7.265, 0.211), (10.267, 0.238)):
            self.box(0, -0.101, z, self.w, d, 0.153, stone, "ashlar")
        for i in range(28):
            self.box(
                (i - 13.5) * 0.398, -0.139, 10.092, 0.174, 0.334, 0.237, stone, "ashlar"
            )
        for s in (-1, 1):
            self.box(s * 5.466, -0.284, -0.56, 0.09, 0.128, 11.143, BROWN, "paint")
        x = -4.573
        self.arch(x, -0.179, 1.12, 2.608, 0.614, True)
        self.box(x, -0.153, -0.124, 1.124, 0.116, 2.483, (142, 139, 117), "paint")
        self.light(x, 1.935, 0.917, 0.381, 0.231, PALE, 1)
        for s in (-1, 1):
            self.box(
                x + s * 0.79, -0.129, -0.367, 0.163, 0.307, 10.731, stone, "ashlar"
            )
            self.box(x + s * 0.613, -0.306, -0.036, 0.059, 0.222, 0.263, BROWN, "paint")
        for j, mid in enumerate((x, -1.645, 2.739)):
            for floor in range(3):
                if j == 0 and floor == 0:
                    continue
                z = (0.681, 4.311, 7.831)[floor]
                hh = (2.228, 2.075, 1.812)[floor]
                count = 1 if j == 0 else (2 if floor else 3)
                step = 1.172 if floor else 1.041
                for i in range(count):
                    cx = mid + step * (i - (count - 1) / 2)
                    self.light(cx, z, step - 0.194, hh, 0.146, (182, 173, 154), 1)
                    self.panel(cx, 0.196, z + hh * 0.586, step - 0.207, 0.043, PALE)
                    self.box(cx, -0.097, z + hh, step, 0.305, 0.186, stone, "ashlar")
                    for s in (-1, 1):
                        self.box(
                            cx + s * (step / 2 - 0.022),
                            -0.113,
                            z,
                            0.071,
                            0.238,
                            hh,
                            stone,
                            "ashlar",
                        )
                        if floor != 1:
                            self.poly(
                                [
                                    (cx + s * 0.044, -0.197, z + hh),
                                    (cx + s * (step * 0.5 - 0.069), -0.197, z + hh),
                                    (
                                        cx + s * (step * 0.5 - 0.069),
                                        -0.197,
                                        z + hh - 0.153,
                                    ),
                                ][::-s],
                                stone,
                                "ashlar",
                            )
                span = step * count
                self.box(
                    mid, -0.122, z - 0.141, span + 0.226, 0.374, 0.167, stone, "ashlar"
                )
                if floor == 1:
                    self.box(
                        mid,
                        -0.167,
                        z + hh + 0.142,
                        span + 0.437,
                        0.459,
                        0.121,
                        stone,
                        "ashlar",
                    )
                if floor == 0:
                    for i in (-1, 0, 1):
                        self.box(
                            mid + i * step,
                            -0.094,
                            -0.037,
                            0.147,
                            0.247,
                            0.634,
                            stone,
                            "ashlar",
                        )
                        self.box(
                            mid + i * step,
                            -0.144,
                            z + hh + 0.122,
                            0.285,
                            0.326,
                            0.184,
                            stone,
                            "ashlar",
                        )
        self.box(-4.121, 4.583, 11.304, 0.941, 1.271, 1.494, CLAY, "brick")
        for y in (4.244, 4.918):
            self.box(-4.121, y, 12.79, 0.347, 0.343, 0.428, TEAK, "brick")
        self.angles.pop()
        w = self.face(3)
        for i in range(3):
            for x in np.linspace(1.166, w - 1.208, 3):
                self.light(x, 1.053 + i * 3.358, 1.275, 1.688, 0.089, PALE, 2)
        self.angles.pop()

    def service(self):
        prism(self, self.plan, -1.311, 4.813, (173, 170, 158), "ashlar")
        w = self.w
        # Low, almost blank wall beside the taller three arched bank bays.
        for j in range(14):
            z = -0.65 + j * 0.397
            for i in range(8):
                a = max(0.02, (i - 0.5 * (j % 2)) * 1.029)
                b = min(w - 0.02, (i + 1 - 0.5 * (j % 2)) * 1.029)
                if b - a < 0.028:
                    continue
                v = self.rng.integers(-12, 13)
                self.panel(
                    (a + b) / 2,
                    0.022,
                    z,
                    b - a - 0.019,
                    0.377,
                    np.array((190, 187, 174)) + v,
                    "ashlar",
                )
        self.box(w / 2, -0.044, 4.789, w, 0.142, 0.123, SLATE, "paint")
        self.box(3.96, -0.059, 0.716, 3.767, 0.131, 0.921, (75, 72, 66), "ashlar")
        for x in (2.618, 3.533, 4.448, 5.363):
            self.light(x, 0.809, 0.785, 0.723, 0.157, CHAR, 1)
        self.box(3.975, -0.122, 0.71, 3.847, 0.305, 0.093, (106, 100, 93), "ashlar")
        self.box(w - 0.107, -0.132, -0.513, 0.116, 0.144, 5.284, INK, "paint")
        self.box(4.275, 4.962, 4.728, 3.449, 3.911, 2.715, BUFF, "brick")
        self.box(4.275, 4.962, 7.383, 3.579, 4.018, 0.158, SLATE, "paint")
        self.box(2.224, 11.967, 4.764, 1.474, 3.941, 0.967, PALE, "paint")
        for j in range(7):
            self.box(
                4.238, 2.969, 5.775 + 0.139 * j, 2.077, 0.151, 0.063, SLATE, "paint"
            )
        self.face(0)
        self.box(5.34, -0.053, -0.311, 1.41, 0.149, 2.469, SLATE, "paint")
        self.light(5.34, 1.311, 1.053, 0.578, 0.139, PALE, 2)
        self.angles.pop()

    def longhall(self):
        prism(
            self,
            self.plan.intersection(sh.box(4.89, -1, 28, 11)),
            -1.211,
            8.393,
            (177, 152, 107),
            "brick",
            axis=1,
            ridge=4.64,
            rise=0.932,
            roof=(102, 96, 90),
        )
        prism(
            self,
            self.plan.intersection(sh.box(-9, 4.01, 4.89, 11)),
            -1.211,
            2.654,
            (156, 134, 93),
            "brick",
        )
        for i in range(6):
            x = 6.736 + i * 3.488
            self.light(x, 2.231, 2.214, 1.364, 0.099, PALE, 3)
            self.box(
                x - 1.543, -0.097, -0.356, 0.261, 0.236, 4.206, (167, 142, 102), "brick"
            )
            if i == 4:
                self.box(x, -0.125, -0.49, 2.253, 0.271, 2.713, (74, 42, 39), "paint")
                self.box(x, -0.277, -0.358, 0.074, 0.066, 2.591, CHAR, "paint")
                self.panel(x + 0.483, 0.283, 1.276, 0.469, 0.311, PALE)
                self.box(
                    x - 1.428,
                    -0.437,
                    -0.261,
                    0.582,
                    0.635,
                    1.183,
                    (57, 81, 57),
                    "paint",
                )
                self.box(
                    x - 1.428, -0.441, 0.857, 0.629, 0.687, 0.112, (45, 62, 52), "paint"
                )
        self.box(15.616, -0.091, 3.945, 21.573, 0.242, 0.147, CHAR, "paint")
        self.box(25.94, -0.109, -0.348, 0.124, 0.127, 4.306, SLATE, "paint")
        self.face(6)
        for x in [1.516, 4.615, 11.461, 14.614]:
            self.light(x, 0.743, 1.227, 1.446, 0.075, WARM, 2)
        self.angles.pop()

    def crosshall(self):
        prism(
            self,
            self.plan.intersection(sh.box(-2, -1, 14.321, 13)),
            -1.151,
            8.101,
            (174, 153, 113),
            "brick",
            axis=1,
            ridge=4.559,
            rise=0.814,
            roof=(140, 138, 131),
        )
        prism(
            self,
            self.plan.intersection(sh.box(14.321, -1, 28, 13)),
            -1.151,
            5.137,
            (165, 133, 98),
            "brick",
        )
        for i in range(4):
            x = 1.827 + 3.167 * i
            self.light(x, 1.584, 1.875, 2.006, 0.102, WARM, 3)
            for m, c, d in ((0.764, INK, 0.069), (0.661, GLASS, 0.096)):
                self.poly(
                    [
                        (x - m, 1.32, 5.466 + d),
                        (x + m, 1.32, 5.466 + d),
                        (x + m, 3.025, 6.854 + d),
                        (x - m, 3.025, 6.854 + d),
                    ],
                    c,
                    "glass" if m < 0.7 else "paint",
                )
        self.box(6.966, 10.929, 2.887, 14.742, 0.236, 0.176, INK, "paint")
        self.face(7)
        for x in (1.15, 4.317, 7.484, 10.651, 13.818):
            self.light(x, 1.113, 1.249, 1.137, 0.105, PALE, 2)
            self.box(x, -0.114, 0.975, 1.349, 0.292, 0.131, WARM, "ashlar")
        self.box(9.099, -0.083, -0.385, 1.215, 0.176, 2.683, BROWN, "paint")
        self.angles.pop()
        self.face(5)
        self.box(3.59, -0.09, 4.96, 7.311, 0.204, 0.191, SLATE, "paint")
        for x in (1.213, 3.563, 5.922):
            self.light(x, 2.888, 1.571, 1.452, 0.081, PALE, 2)
        self.box(1.254, -0.038, -0.375, 1.393, 0.095, 2.518, TEAK, "paint")
        self.angles.pop()


def build(m, key):
    site = Walk(rows()[key], REGISTER[key])
    {
        "2184": site.crosshall,
        "2205": site.longhall,
        "2292": site.buff,
        "2295": site.hoist,
        "2352": site.service,
    }[site.n]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
