"""Lake Road and service plots. Shared shed and workshop treatments. Heights relative to v2 ground."""

import json
from functools import cache
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, TILE, WHITE, WOOD
from city_swiftplots import Plot as Hall
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/lakereturns.json").read_bytes())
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


class Plot(Hall):
    def pipe(self, x, y, h, colour=DARK):
        beam(self, (x, y, -0.628), (x, y, h), 0.056, colour, 7)
        for z in np.arange(0.33, h, 1.782):
            self.box(x, y, z, 0.14, 0.141, 0.051, colour, "paint")

    def bush(self, x, y, r, h):
        z = self.surface(x, y)
        self.box(x, y, z - 0.19, 0.092, 0.095, h * 0.721, WOOD, "paint")
        ring = np.linspace(0, 2 * pi, 9)
        rr = [
            (0.83 * r, 0.19),
            (0.96 * r, 0.474),
            (0.731 * r, 0.829),
            (0.27 * r, 0.991),
        ]
        for i, ((r0, a), (r1, b)) in enumerate(pairwise(rr)):
            for j, (u, v) in enumerate(pairwise(ring)):
                col = (64 + (j % 3) * 3 + i * 4, 84 + i * 6 + (j % 2) * 7, 42 + i * 7)
                self.poly(
                    [
                        (x + radius * cos(t), y + radius * sin(t), z + frac * h)
                        for t, radius, frac in (
                            (u, r0, a),
                            (v, r0, a),
                            (v, r1, b),
                            (u, r1, b),
                        )
                    ],
                    col,
                    "paint",
                )
        self.poly(
            [
                (x + rr[-1][0] * cos(u), y + rr[-1][0] * sin(u), z + 0.991 * h)
                for u in ring[:-1]
            ],
            (85, 111, 65),
            "paint",
        )

    def course(self, z, colour, w=None, offset=0):
        self.box(
            0,
            -0.036 - offset,
            z,
            self.width + 0.037 if w is None else w,
            0.103,
            0.07,
            colour,
            "paint",
        )

    def fence(self, x0, x1, y, z, col=WOOD):
        for x in np.linspace(x0, x1, int((x1 - x0) / 1.716) + 2):
            self.box(x, y, -1.193, 0.077, 0.074, 1.259 + z, DARK, "paint")
        for x in np.arange(x0 + 0.052, x1, 0.142):
            self.box(x, y, -0.92, 0.138, 0.034, 0.92 + z, col, "paint")
        self.box((x0 + x1) * 0.5, y, z, x1 - x0, 0.072, 0.04, WOOD, "paint")

    def shutter(self, x, w, h, col):
        self.box(x, -0.037, -1.133, w + 0.169, 0.148, h + 1.266, IVORY, "paint")
        self.box(x, -0.127, -1.191, w, 0.053, h + 1.191, col, "paint")
        low = self.surface(x, 0)
        for z in np.arange(h - 0.186, low - 0.335, -0.186):
            self.box(
                x,
                -0.159,
                z,
                w,
                0.024,
                0.018,
                tuple(max(c - 22, 0) for c in col),
                "paint",
            )
        self.box(x, -0.182, low + 0.819, 0.123, 0.032, 0.053, IRON, "paint")

    def boarded(self, x, w, h, c, offset=0.0):
        for i, z in enumerate(np.arange(-0.342, h - 0.102, 0.147)):
            self.box(
                x,
                -0.026 - offset,
                z,
                w,
                0.061,
                0.133,
                tuple(v + (i % 3) * 2 for v in c),
                "paint",
            )

    def shed(self, c, cap, axis=0):
        prism(
            self,
            self.shape,
            -1.63,
            self.high,
            c,
            "paint",
            axis,
            self.peak if self.pitch else None,
            self.pitch,
            cap,
        )
        if axis:
            self.course(self.eave - 0.074, cap, offset=-self.shape.bounds[1])
        else:
            for x in (-self.width / 2, self.width / 2):
                beam(
                    self,
                    (x, -0.054, self.high - abs(x - self.peak) * self.pitch - 0.029),
                    (self.peak, -0.054, self.high - 0.029),
                    0.055,
                    cap,
                    5,
                )

    def setback(self, depth, half):
        # A drive ends on this garden parcel. Recess its threshold beyond the
        # last half-metre collision cells without moving the surveyed ridge.
        self.shape = self.shape.intersection(sh.box(-half, depth, half, 12))
        self.width = 2 * half
        self.yard(-half, half, 0.29, depth, (132, 128, 122))

    def generate(self):
        if self.number == "0871":
            # The long workshop runs across the north yard. Both side walls
            # are much longer than the shallow front walls at the roadside.
            prism(
                self,
                self.shape,
                -1.719,
                4.987,
                BRICK,
                "brick",
                0,
                -0.208,
                0.451,
                (141, 89, 68),
            )
            beam(self, (-0.208, -0.028, 4.99), (-0.208, 15.51, 4.99), 0.087, TILE, 6)
            self.run(2)
            self.shutter(-0.64, 3.806, 3.156, DARKGREY)
            self.door(2.158, 0.902, 2.144, NAVY, boards=False)
            self.angles.pop()
            self.run(1)
            for x in (-5.304, -1.801, 1.837, 5.296):
                opening(self, x, 0.064, 1.731, 2.415, 1.155, 5, 2, DARKGREY)
            for x in (-7.352, 7.363):
                self.pipe(x, -0.147, 3.24)
            self.course(3.233, IRON, 15.538)
            self.angles.pop()
        elif self.number == "0902":
            prism(self, self.shape, -1.417, self.high, PALE, "brick", roof=SLATE)
            self.course(2.347, BLUE)
            self.door(-4.174, 0.918, 2.057, BLUE, boards=False)
            for x in (-2.283, 0.187, 2.872):
                opening(self, x, 0.064, 1.012, 1.831, 1.171, 3, 1, WHITE)
            self.run(2)
            self.course(2.388, NAVY, 10.21)
            for x in (-4.63, 4.672):
                self.pipe(x, -0.166, 2.431)
            self.angles.pop()
        elif self.number == "0814":
            self.setback(0.718, 1.217)
            self.shed(GREY, TILE, 1)
            self.angles.append((0, 0, 0.718))
            self.door(-0.619, 0.861, 2.05, DARKGREY)
            opening(self, 0.583, 0.07, 1.137, 0.794, 0.724, 2, 1, IVORY)
            self.angles.pop()
        elif self.number == "0817":
            self.shed(WOOD, DARKGREY, 1)
            self.run(2)
            self.boarded(0.0, 4.119, 1.926, WOOD)
            self.door(0.278, 0.763, 1.797, (105, 87, 67), depth=0.118)
            self.course(1.894, DARK, 4.233)
            self.angles.pop()
        elif self.number == "0953":
            # EA returns are restricted to the west part. Preserve the
            # garden boundary, leave the open part of the old rectangle free.
            self.yard(-2.509, 2.55, 0.042, 2.831, (103, 112, 78))
            self.fence(-2.471, 2.46, 2.792, 1.797)
            self.bush(-1.532, 1.532, 1.027, 2.789)
            self.bush(-0.403, 2.449, 1.593, 4.835)
            self.bush(-1.653, 2.341, 1.173, 4.149)
        elif self.number == "0980":
            self.shed((109, 86, 72), DARK, 1)
            self.door(0.174, 0.718, 1.774, WOOD)
            self.boarded(-0.78, 0.638, 1.951, (109, 86, 72))
        elif self.number == "1063":
            self.yard(-1.296, 1.283, 0.031, 3.791)
            self.fence(-1.219, 1.24, 0.523, 2.058)


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
