"""Hazel Road quay buildings. Surveyed structural envelopes and current address cues.. Heights relative to v2 ground."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import DARKGREY, IVORY, SLATE, WHITE
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/hazelquays.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RED = (137, 65, 46)
PALE = (166, 157, 133)
GREY = (154, 145, 129)
LIME = (189, 181, 157)
DARK = (52, 48, 43)
PINE = (41, 98, 69)
BLUE = (41, 93, 146)
IRON = (40, 43, 49)
GLASS = (86, 88, 87)
NAVY = (46, 57, 75)
ZINC = (92, 115, 138)


class Plot(Base):
    def marine(self):
        # Work from the May 2024 workshop shell and the visible 2026 identity.
        # North/south arm heights diverge around an open inset in the east wall.
        zinc = (53, 62, 71)
        offwhite = (201, 197, 185)
        prism(self, self.shape, -1.238, 2.779, offwhite, "paint", roof=None)
        prism(
            self,
            self.shape.intersection(sh.box(-19, -2, 1.998, 39)),
            2.776,
            6.975,
            zinc,
            "paint",
            0,
            -7.949,
            0.093,
            (174, 169, 155),
        )
        for y0, y1, h in (
            (-1, 12.926, 5.718),
            (12.926, 24.982, 2.964),
            (24.982, 39, 3.889),
        ):
            prism(
                self,
                self.shape.intersection(sh.box(1.998, y0, 19, y1)),
                2.774,
                h,
                zinc,
                "paint",
                roof=(109, 110, 108),
            )
        self.run(6)
        self.course(6.073, IRON)
        for i, x in enumerate(np.arange(-18.21, 18.297, 0.234)):
            self.box(
                x,
                -0.016,
                2.788,
                0.058,
                0.081,
                3.282,
                (68, 74, 81) if i % 3 else (64, 71, 81),
                "paint",
            )
        for x, w in ((-13.911, 4.619), (-6.113, 4.688), (15.441, 3.921)):
            opening(self, x, 0.126, 3.249, w, 1.901, 5, 2, DARKGREY)
        self.shutter(-14.619, 3.868, 2.329, GREY)
        self.shutter(15.531, 3.693, 2.245, GREY)
        self.shutter(11.039, 4.682, 5.106, (93, 107, 117))
        for x in (-10.549, -8.413):
            self.door(x, 0.802, 2.013, DARKGREY, boards=False)
            opening(self, x, 0.14, 0.337, 0.688, 1.464, 1, 1, IRON)
        self.door(-9.721, 0.931, 5.089, IRON, depth=0.154, z=2.761, boards=False)
        self.box(-8.636, -0.793, 2.646, 3.663, 1.527, 0.172, SLATE, "paint")
        for x in (-10.388, -6.913):
            self.box(x, -1.431, -0.679, 0.097, 0.092, 3.362, IRON, "paint")
        for j in range(17):
            x = -6.733 + j * 0.254
            z = 2.631 - 0.169 * j
            self.box(x, -0.837, z, 0.284, 1.316, 0.092, SLATE, "paint")
            self.box(x, -1.458, z, 0.032, 0.041, 1.074, DARKGREY, "paint")
        for z in (0.298, 0.599, 1.011):
            beam(
                self,
                (-10.413, -1.458, z + 2.811),
                (-6.839, -1.458, z + 2.811),
                0.027,
                SLATE,
                6,
            )
            beam(
                self,
                (-6.839, -1.458, z + 2.811),
                (-2.561, -1.458, z - 0.085),
                0.027,
                SLATE,
                6,
            )
        for x in np.linspace(-10.38, -6.938, 17):
            self.box(x, -1.456, 2.712, 0.039, 0.051, 1.082, SLATE, "paint")
        logo(self, "LANDAU", 0.29, 0.143, 4.586, 5.92, 0.974, IVORY, None)
        logo(
            self,
            "SUPERMARINE QUAY",
            5.589,
            0.143,
            3.658,
            5.082,
            0.484,
            (181, 50, 35),
            None,
        )
        self.box(2.674, -0.117, 4.091, 9.992, 0.112, 0.045, IVORY, "paint")
        # Swept aircraft motif assembled from original geometry.
        for sign in (-1, 1):
            pts = [
                (3.623 + sign * u, -0.221, 4.506 + sign * v)
                for u, v in ((0.043, 0.127), (2.756, 0.817), (0.063, -0.143))
            ]
            self.poly(pts[::-1], WHITE, "paint")
        self.box(3.6, -0.227, 4.222, 0.217, 0.059, 0.817, IVORY, "paint")
        self.box(3.601, -0.259, 4.413, 0.212, 0.057, 0.227, RED, "paint")
        self.yard(-18.257, 18.284, -4.992, -0.024, (102, 99, 93))
        self.angles.pop()
        self.run(0)
        for z, h in ((0.775, 1.184), (3.528, 1.177)):
            for x in (
                (-5.116, -3.029, -0.909, 1.186, 3.202, 5.012)
                if z < 2
                else (-3.781, 3.062)
            ):
                opening(
                    self,
                    x,
                    0.106,
                    z,
                    1.041 if z < 2 else 3.392,
                    h,
                    2 if z < 2 else 5,
                    1,
                    IVORY,
                )
        self.angles.pop()
        self.run(2)
        self.door(-1.578, 1.746, 2.331, IRON, boards=False, double=True)
        self.angles.pop()
        self.run(7)
        for x in (-13.448, -7.741, -2.015, 4.456, 11.742):
            opening(self, x, 0.075, 3.416, 3.712, 1.263, 4, 1, IVORY)
        self.angles.pop()

    def strips(self, axis, offsets, runs, high, peak, pitch):
        # Translucent strips seen as darker rectangles against the roof in plan.
        for x in offsets:
            for a, b in runs:
                self.poly(
                    [
                        (
                            *((x + t, y) if axis else (y, x + t)),
                            high - pitch * abs(y - peak) + 0.046,
                        )
                        for t, y in [(-0.39, a), (0.39, a), (0.39, b), (-0.39, b)]
                    ],
                    (94, 108, 110),
                    "glass",
                )

    def extension(self):
        base = self.shape
        rear = base.intersection(sh.box(-10, 27.5, 10, 55))
        head = base.intersection(sh.box(-2.1, -2, 10, 10.9))
        prism(
            self,
            base.intersection(sh.box(-10, -1, 10, 27.5)).difference(
                sh.box(-2.1, -2, 10, 10.9)
            ),
            -1.76,
            5.832,
            GREY,
            "paint",
            0,
            -5.1,
            0.119,
            SLATE,
        )
        prism(self, head, -1.76, 9.383, PALE, "paint", 1, 4.72, 0.103, SLATE)
        prism(self, rear, -1.76, 7.625, PALE, "paint", 1, 27.48, 0.053, SLATE)
        self.shutter(1.332, 4.17, 4.233, (85, 96, 105))
        opening(self, 1.35, 0.075, 5.62, 4.541, 1.256, 5, 1, IVORY)
        self.run(1)
        for x in [-11.22, -5.71, 0.107]:
            opening(self, x, 0.074, 2.716, 3.375, 1.014, 4, 1, IVORY)
        for x in [5.305, 10.746, 16.226, 21.341]:
            opening(self, x, 0.074, 3.787, 3.554, 1.193, 4, 1, IVORY)
        self.pipe(2.486, -0.085, 4.556)
        self.angles.pop()

    def return_wing(self):
        rear = self.shape.intersection(sh.box(-16, 10.367, 5, 32))
        prism(
            self,
            self.shape.difference(rear),
            -1.684,
            4.995,
            GREY,
            "paint",
            1,
            4.663,
            0.198,
            (151, 152, 144),
        )
        prism(
            self, rear, -1.684, 6.043, PALE, "paint", 0, -4.84, 0.179, (164, 166, 159)
        )
        self.strips(
            1,
            np.arange(-10.9, 12.9, 2.43),
            [(0.837, 3.981), (5.51, 8.762)],
            4.995,
            4.663,
            0.198,
        )
        self.strips(
            0,
            [12.712, 15.393, 18.935, 22.422],
            [(-8.13, -5.633), (-4.223, -1.239)],
            6.043,
            -4.84,
            0.179,
        )
        for x in [-5.6, 1.1, 8.214]:
            self.shutter(x, 3.831, 3.508, (113, 118, 114))
        self.door(-10.396, 1.092, 2.426, NAVY)
        for x in [-12.818, -2.728, 12.883]:
            self.pipe(x, -0.077, 4.012)

    def river_store(self):
        narrow = self.number == "3474"
        axis = 0 if narrow else 1
        prism(
            self,
            self.shape,
            -1.796,
            self.high,
            GREY,
            "paint",
            axis,
            self.peak,
            self.pitch,
            (152, 154, 144),
        )
        if narrow:
            self.strips(
                0,
                [2.193, 4.823, 7.373],
                [(-6.637, -3.115), (2.613, 5.852)],
                self.high,
                self.peak,
                self.pitch,
            )
            self.run(2)
            self.shutter(0.173, 4.748, 4.327, DARKGREY)
            self.door(4.713, 1.094, 2.336, IRON)
            self.angles.pop()
        else:
            self.run(3)
            self.shutter(0, 4.438, 5.348, (121, 121, 114))
            self.angles.pop()
            for x in [-5.94, -2.034, 1.87, 5.791]:
                opening(self, x, 0.069, 4.17, 2.863, 1.449, 3, 1, IVORY)
        for x in [-self.width * 0.48, self.width * 0.48]:
            self.pipe(x, -0.09, 4.812 if narrow else 7.807)
        for x in np.linspace(-self.width * 0.488, self.width * 0.488, 38):
            self.box(
                x,
                -0.013,
                0.174,
                0.048,
                0.039,
                self.high - self.pitch * abs((x if narrow else 0) - self.peak) - 0.212,
                PALE,
                "paint",
            )

    def generate(self):
        {
            "2345": self.marine,
            "3430": self.extension,
            "3444": self.return_wing,
            "3452": self.river_store,
            "3474": self.river_store,
        }[self.number]()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
