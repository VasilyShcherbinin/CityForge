"""Queen's Terrace, south-facing facades along Queen's Park.

OSM ground-floor tenants occasionally disagree with the listed numbering.
Physical frontage and position within each photograph take precedence here.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_bryanston import ASH, HEATH, IVORY, REPORT, SLATE, WHITE
from city_oxford import NAVY, Oxford
from city_polygon import INK
from precinct_north import logo

REGISTER = json.loads(Path("studies/city-pass/queens.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


class Queens(Oxford):
    def historic_row(self):
        n = self.number
        b = self.box
        w = self.w
        h = self.eave
        self.angles.append(self.edge)
        b(0, -0.112, h - 0.332, w, 0.331, 0.292, IVORY)
        b(0, -0.143, h - 0.041, w, 0.412, 0.139, WHITE)
        for s in (-1, 1):
            x = s * (w / 2 - 0.147)
            b(x, -0.109, 3.072, 0.247, 0.246, h - 3.331, IVORY)
            for i in range(3):
                b(
                    x,
                    -0.186,
                    h - 0.667 + i * 0.124,
                    0.337 + i * 0.104,
                    0.321,
                    0.112,
                    WHITE,
                )
        for j in range(7):
            b(0, -0.055, 0.598 + j * 0.379, w, 0.135, 0.022, ASH)
        if n in ("561", "565", "568", "567"):
            x = -self.hand * 0.484
            self.tripartite(x, 3.349, True)
            self.sash(x, 6.899, 1.296, 1.932, 0.118, 3)
        if n == "567":
            self.shop(0, w, self.sign, INK, False)
            self.rail(-0.281, -1.233, w - 0.612, 3.558)
            for s in (-1, 1):
                b(s * 1.511, -1.315, 3.891, 0.648, 0.216, 0.283, (73, 98, 52))
            b(2.092, -0.781, 2.651, 0.997, 0.157, 1.079, INK)
            logo(self, "BAR", 2.09, 0.882, 3.371, 0.729, 0.248, WHITE, None)
            self.wheelies(-1.73, -1.176, 1)
        elif n in ("561", "565", "568"):
            self.portal(self.hand * (w * 0.5 - 0.823), True)
            if n == "561":
                b(-0.711, -0.103, -0.116, 1.826, 0.261, 2.961, INK)
                self.frame = INK
                self.light(-0.711, 0.251, 0.581, 1.46, 1.683, 2)
                b(0.603, -0.142, 1.262, 0.617, 0.124, 0.381, (42, 108, 107))
                self.lamp(-2.573, -1.789)
            else:
                self.sash(-self.hand * 0.732, 0.263, 1.744, 2.328, 0.134, 3)
                if n == "565":
                    self.wheelies(2.076, -0.813, 1)
        elif n == "552":
            for z in (3.888, 6.865, 9.927):
                self.sash(-0.274, z, 1.766, 1.811, 0.138, 4)
            self.portal(1.944, True)
            self.light(-0.776, 0.15, 0.168, 1.897, 2.291, 4)
            self.rail(-2.19, -1.162, 1.183, 0.093)
            self.wheelies(0.784, -0.876, 1)
            verts = [
                (x, y, z)
                for x, y, z in (
                    (-2.153, -1.226, 2.382),
                    (0.763, -1.226, 2.382),
                    (0.763, -0.122, 3.226),
                    (-2.153, -0.122, 3.226),
                )
            ]
            self.poly(verts, SLATE, "paint")
            self.poly([(a, c, h - 0.052) for a, c, h in verts[::-1]], SLATE, "paint")
            b(-0.695, -1.214, 2.169, 2.92, 0.121, 0.22, SLATE)
            logo(self, "TERRACE", -2.281, 0.274, 1.52, 1.252, 0.322, WHITE, NAVY)
            self.lamp(-2.815, -1.743)
        elif n == "548":
            for s in (-1, 1):
                x = s * 2.712
                self.tripartite(x, 3.583, True)
                for z in (7.033, 10.245):
                    self.sash(x, z, 1.297, 1.655, 0.151, 3)
                self.portal(s * 4.808, False)
                b(x, -0.347, 0.056, 2.857, 0.892, 2.986, self.wall)
                self.frame = INK
                self.light(x, 0.82, 0.891, 2.626, 1.877, 4)
                self.frame = WHITE
                for i in range(6):
                    b(
                        s * 5.336,
                        -0.141,
                        9.407 + i * 0.438,
                        0.279 if i % 2 else 0.414,
                        0.347,
                        0.392,
                        IVORY,
                    )
            self.portal(0, False)
            self.arched_head(0, 2.464, 1.552)
            b(0, -0.214, 3.058, w, 1.511, 0.401, self.wall)
            b(0, -0.116, 9.236, w, 0.454, 0.268, IVORY)
            b(0, -0.127, 3.442, 0.181, 0.294, 5.716, IVORY)
            logo(self, self.sign, 0, 0.341, 8.05, 2.967, 0.442, INK, None)
        else:
            xs = [0.44] if n == "562" else [-3.271, 3.341]
            for x in xs:
                self.tripartite(x, 3.589, True)
                self.sash(x, 0.725, 1.741, 2.023, 0.142, 3)
                self.sash(x, 7.22, 1.263, 1.661, 0.116, 3)
                self.sash(x, 10.281, 1.325, 1.463, 0.122, 3)
                self.rail(x, -1.027, 3.353, 0.074)
            if n == "562":
                self.portal(-1.746, True)
                b(1.969, -0.153, 2.943, 0.371, 0.113, 0.33, (169, 139, 52))
            else:
                for s in (-1, 1):
                    self.portal(0.573 * s, False)
                self.arched_head(0, 2.337, 2.216)
                self.sash(0.182, 10.238, 1.229, 1.528, 0.148, 3)
        self.angles.pop()

    def curtain(self, x, d, z, w, h, a, c):
        # Continuous dark aluminium framed curtain wall.
        b = self.box
        b(x, -d, z, w, 0.113, h, (41, 62, 76), "glass")
        for u in np.linspace(x - w * 0.497, x + w * 0.497, a + 1):
            b(u, -d - 0.071, z, 0.07, 0.096, h, INK)
        for v in np.linspace(z, z + h, c + 1):
            b(x, -d - 0.091, v, w, 0.108, 0.081, INK)

    def seafarers(self):
        b = self.box
        self.frame = IVORY
        b(0, -0.099, 11.716, self.w, 0.331, 8.216, (90, 97, 108))
        b(0, -0.198, 11.61, self.w, 0.482, 0.211, IVORY)
        for x in (-7.161, 7.161):
            for i in (1, 2):
                self.sash(x, 1.023 + i * 3.536, 1.359, 1.919, 0.111, 2)
            self.light(x, 0.181, 0.501, 1.445, 2.517, 2)
            for j in range(3):
                b(
                    x,
                    -0.461 - j * 0.262,
                    -0.452,
                    1.932,
                    0.524,
                    0.919 - 0.116 * j,
                    ASH,
                    "stone",
                )
            self.planter(x - 0.974, -1.001, 0.422)
            b(x, -0.136, 3.072, 1.839, 0.351, 0.176, IVORY)
        for i in range(3):
            z = 1.426 + i * 3.383
            self.sash(0, z, 4.16, 1.987, 0.172, 6)
            for s in (-1, 1):
                self.sash(s * 3.543, z, 1.267, 1.976, 0.166, 2)
        for s in (-1, 1):
            self.pole(s * 4.987, -0.437, 0.046, 10.141, 13.733, IVORY)
            b(s * 4.987, -0.312, 10.33, 0.214, 0.423, 0.263, ASH)
        b(0, -0.369, 4.189, 8.416, 1.208, 0.244, IVORY)
        self.rail(0, -0.978, 8.423, 4.444)
        logo(
            self, "SEAFARERS COURT", 0, 0.318, 7.395, 8.614, 0.777, WHITE, (54, 73, 79)
        )
        self.frame = INK
        for x in np.linspace(-6.607, 6.607, 5):
            self.sash(x, 12.554, 1.561, 1.882, 0.352, 2)
            self.sash(x, 16.511, 1.512, 1.483, 0.351, 2)

    def gate(self):
        b = self.box
        gate = self.number == "001"
        w = self.w
        for x in np.linspace(-w * 0.387, w * 0.387, 5 if gate else 3):
            self.curtain(
                x,
                0.096,
                3.38 if gate else 0.272,
                w * 0.153 if gate else w * 0.261,
                11.526 if gate else 12.423,
                3,
                6,
            )
            if gate:
                self.curtain(x, 0.093, 0.237, 4.179, 2.201, 3, 1)
            else:
                self.sash(x, 13.535, 1.877, 1.611, 0.196, 2)
        if gate:
            self.curtain(0, 0.082, 15.235, w - 0.321, 2.516, 20, 1)
            logo(self, "QUEENS GATE", -9.821, 0.318, 2.848, 4.651, 0.488, IVORY, INK)
            for x in (-7.438, 9.739):
                b(x, -0.197, 0.217, 1.021, 0.187, 1.824, (166, 39, 47))
        else:
            b(0, -0.152, 12.673, w, 0.379, 0.362, ASH)
            b(0, -0.157, 15.897, w, 0.486, 2.851, SLATE)
            for x in np.linspace(-6.012, 6.012, 4):
                self.sash(x, 16.694, 1.466, 1.274, 0.441, 2)
            logo(self, "M", 5.619, 0.266, 1.403, 1.571, 0.844, WHITE, NAVY)
            self.light(-5.641, 0.226, 0.216, 2.426, 2.953, 2)

    def hotel(self):
        b = self.box
        # Corner cupola over the double-sided entrance hood.
        self.lathe(
            -18.916,
            1.946,
            [
                (2.426, 18.978),
                (2.431, 19.437),
                (2.204, 20.269),
                (1.592, 21.105),
                (0.918, 21.741),
                (0.161, 21.871),
            ],
            SLATE,
            12,
        )
        self.pole(-18.916, 1.946, 0.107, 21.783, 22.362, INK)
        for a, c in pairwise(self.q):
            if min(a[0], c[0]) > -17.6 or max(a[1], c[1]) > 4.21:
                continue
            self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
            for i in range(4):
                z = 4.617 + i * 3.654
                self.curtain(0, 0.135, z, math.dist(a, c), 2.146, 1, 1)
            self.angles.pop()
        for side in (False, True):
            if side:
                self.angles.append((-math.pi / 2, -19.742, 8.988))
            w = 16.294 if side else 40.62
            b(0, -0.074, 15.581, w, 0.209, 3.67, SLATE)
            for x in np.linspace(
                -5.227 if side else -14.673, 4.371 if side else 15.421, 4 if side else 7
            ):
                self.curtain(x, 0.21, 16.413, 1.763, 1.697, 2, 1)
                b(x, -0.193, 18.128, 2.031, 0.48, 0.143, ASH)
            for x in (
                (-2.032, 2.827, 7.677)
                if side
                else (-8.713, -3.312, 2.087, 7.482, 12.891)
            ):
                self.curtain(x, 0.114, 4.317, 3.993, 10.546, 3, 6)
                for a, c in pairwise(np.linspace(0.283, math.pi - 0.283, 18)):
                    self.poly(
                        [
                            (x, -0.171, 14.007),
                            (
                                x + 2.076 * math.cos(a),
                                -0.171,
                                14.007 + 1.515 * math.sin(a),
                            ),
                            (
                                x + 2.076 * math.cos(c),
                                -0.171,
                                14.007 + 1.515 * math.sin(c),
                            ),
                        ],
                        (43, 58, 70),
                        "glass",
                    )
                self.curtain(x, 0.107, 0.825, 3.721, 2.047, 3, 1)
                b(x, -0.089, 2.923, 3.972, 0.211, 0.374, HEATH, "brick")
            if side:
                self.angles.pop()
        for x in (-13.861, 17.328):
            for z in (4.743, 8.442, 12.072):
                self.curtain(x, 0.124, z, 2.844, 1.934, 2, 1)
        for side in (False, True):
            self.angles.append(
                (-math.pi / 2, -19.911, 2.441) if side else (0, -17.997, 0)
            )
            self.curtain(0, 0.421, 0.254, 4.088, 2.89, 4, 2)
            for i in range(3):
                b(
                    0,
                    -0.577 - 0.296 * i,
                    -0.672,
                    4.091,
                    0.641,
                    0.955 - 0.091 * i,
                    ASH,
                    "stone",
                )
            b(0, -0.611, 3.171, 4.597, 1.535, 1.371, INK)
            logo(self, "SECOND NATURE", 0, 1.422, 3.889, 3.963, 0.382, WHITE, None)
            self.planter(1.616, -0.811, 0.697)
            self.angles.pop()
        self.lamp(-12.778, -1.563)
        self.pole(-7.841, -1.526, 0.049, -0.651, 3.432, INK)
        logo(self, "20", -7.841, 1.64, 3.116, 0.519, 0.457, INK, WHITE)

    def frontage(self):
        self.masonry()
        if self.number == "981":
            self.hotel()
        elif self.number == "999":
            self.seafarers()
        elif self.number in ("996", "001"):
            self.angles.append(self.edge)
            self.gate()
            self.angles.pop()
        elif self.number == "571":
            self.angles.append((math.pi, 2.997, 7.701))
            for j in range(3):
                for i in range(4):
                    self.sash(
                        (i - 1.5) * 2.693, 0.871 + j * 2.741, 1.218, 1.394, 0.097, 2
                    )
            self.angles.pop()
        else:
            self.historic_row()


def build(m, key):
    building = Queens(rows()[key], REGISTER[key])
    building.frontage()
    for role, parts in building.parts.items():
        m.parts[role].extend(parts)
