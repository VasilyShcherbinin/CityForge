"""Pear Tree Green United Reformed Church and hall, Peartree Road."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import (
    DARKGREY,
    FELT,
    FRAME,
    IVORY,
    SLATE,
    WHITE,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/peartree_urc.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


from shapely.affinity import affine_transform

BUFF = (159, 135, 97)
MASON = (201, 193, 174)
LEAD = (58, 61, 67)
STAIN = (52, 55, 64)
HEDGE = (55, 78, 49)


class Plot(Terrace):
    def lancet(self, x, d, z, w, h, centre=False, door=False):
        # Paired quarter curves meet at a cusp. Keep all wedges radial to
        # prevent the near-tangent triangles created by an edge fan.
        radius = w * 0.5
        frame = 0.217 if centre or door else 0.142
        sill = z + frame
        top = z + h - radius * 1.313

        def curve(size):
            return [
                (
                    x + sign * size * (1 - t * t),
                    top + 1.313 * size * (1.46 * t - 0.46 * t * t),
                )
                for sign in (1, -1)
                for t in (
                    np.linspace(0, 1, 9) if sign > 0 else np.linspace(1, 0, 9)[1:]
                )
            ]

        outer = curve(radius)
        inner = curve(radius - frame)
        col = IVORY if door else STAIN
        self.box(
            x,
            -d + 0.032,
            sill,
            w - 2 * frame,
            0.086,
            top - sill,
            col,
            "paint" if door else "glass",
        )
        for (a, b), (c, e) in zip(pairwise(outer), pairwise(inner)):
            self.poly([(u, -d - 0.027, v) for u, v in (a, b, e, c)], MASON, "stone")
            self.poly(
                [(u, -d - 0.016, v) for u, v in (c, e, (x, top))],
                col,
                "paint" if door else "glass",
            )
        for sign in (-1, 1):
            self.box(
                x + sign * (w - frame) / 2,
                -d + 0.029,
                z,
                frame,
                0.157,
                top - z,
                MASON,
                "stone",
            )
        self.box(x, -d + 0.014, z - 0.021, w + 0.107, 0.201, frame, MASON, "stone")
        if door:
            self.box(x, -d - 0.048, sill, 0.026, 0.04, top - sill, LEAD, "paint")
            for sign in (-1, 1):
                self.box(
                    x + sign * 0.414,
                    -d - 0.043,
                    1.764,
                    0.399,
                    0.054,
                    0.04,
                    LEAD,
                    "paint",
                )
                self.box(
                    x + sign * 0.078,
                    -d - 0.047,
                    0.962,
                    0.065,
                    0.049,
                    0.099,
                    LEAD,
                    "paint",
                )
        if centre:
            for side in (-1, 1):
                self.box(
                    x + side * 0.214,
                    -d - 0.046,
                    sill,
                    0.053,
                    0.05,
                    top - sill + 0.065,
                    MASON,
                    "stone",
                )
                beam(
                    self,
                    (x + side * 0.214, -d - 0.048, top),
                    (x, -d - 0.048, top + 0.466),
                    0.038,
                    MASON,
                    5,
                )
                beam(
                    self,
                    (x + side * 0.214, -d - 0.048, top),
                    (x + side * 0.484, -d - 0.048, top + 0.353),
                    0.038,
                    MASON,
                    5,
                )
                beam(
                    self,
                    (x + side * 0.484, -d - 0.048, top + 0.353),
                    (x + side * 0.146, -d - 0.048, top + 0.652),
                    0.032,
                    MASON,
                    5,
                )
        elif not door:
            for zz in np.arange(sill + 0.847, top, 0.871):
                self.box(x, -d - 0.021, zz, w - 2 * frame, 0.029, 0.018, LEAD, "paint")

    def face(self):
        # Parallel gable copings and square shoulders below the pinnacle.
        self.lancet(0, 0.136, -0.042, 2.033, 3.337, door=True)
        self.lancet(0, 0.135, 3.971, 1.876, 3.882, centre=True)
        self.box(0, -0.227, 3.479, 0.225, 0.278, 0.366, IRON, "paint")
        self.box(0, -0.367, 3.544, 0.167, 0.075, 0.22, FRAME, "paint")
        for sign in (-1, 1):
            self.lancet(sign * 3.128, 0.122, 1.215, 1.211, 4.664)
            x = sign * 4.714
            for bottom, top, width in ((-0.622, 2.256, 0.765), (2.256, 5.987, 0.618)):
                self.box(x, -0.197, bottom, width, 0.535, top - bottom, BUFF, "brick")
                self.box(x, -0.22, top, width + 0.091, 0.601, 0.147, MASON, "stone")
            self.box(sign * 4.486, -0.037, 6.622, 1.269, 0.409, 1.296, BUFF, "brick")
            for z, xx in ((10.394, 3.902), (8.884, 3.651)):
                zz = z - xx * 0.638
                beam(self, (0, -0.209, z), (sign * xx, -0.209, zz), 0.094, MASON, 6)
                beam(
                    self,
                    (sign * xx, -0.209, zz),
                    (sign * 5.151, -0.209, zz),
                    0.091,
                    MASON,
                    6,
                )
        self.box(0, -0.003, 8.861, 0.471, 0.571, 2.384, BUFF, "brick")
        for side in (-1, 1):
            self.box(0.251 * side, -0.269, 8.905, 0.102, 0.097, 2.457, MASON, "stone")
        self.box(0, -0.036, 11.126, 0.746, 0.723, 0.156, MASON, "stone")
        for step in range(8):
            w = 0.614 - step * 0.062
            self.box(0, -0.032, 11.246 + step * 0.196, w, w, 0.206, MASON, "stone")
        self.box(0, -0.021, 12.767, 0.114, 0.113, 0.541, MASON, "stone")
        self.box(0, -0.028, 13.037, 0.375, 0.123, 0.104, MASON, "stone")
        self.box(0, 0.038, -0.427, 10.288, 0.291, 0.777, STONE, "stone")

    def chapel(self):
        nave = self.shape.intersection(sh.box(-5.135, -0.01, 7, 18))
        prism(
            self,
            nave,
            -1.522,
            self.high,
            BUFF,
            "brick",
            0,
            self.peak,
            self.pitch,
            SLATE,
        )
        self.face()
        self.run(15)
        for x in np.linspace(-6.698, 6.683, 5):
            self.lancet(x, 0.151, 1.174, 1.362, 5.226)
            for a, b in ((-0.412, 0.702), (0.422, 1.73)):
                self.box(
                    x, -1.194, a, 0.679 if a > 0 else 2.877, 0.651, b, HEDGE, "paint"
                )
        self.box(0, -0.127, 6.998, 16.712, 0.223, 0.161, IRON, "paint")
        for x in (-7.948, 7.942):
            self.box(x, -0.093, -0.48, 0.512, 0.357, 6.682, BUFF, "brick")
            self.box(x, -0.135, 6.173, 0.647, 0.442, 0.191, MASON, "stone")
        self.angles.pop()
        self.run(13)
        self.lancet(0, 0.142, 1.127, 1.279, 5.239)
        self.angles.pop()
        # Project hall footprint into its own measured axis.
        p, q = self.q[7:9]
        o = (p + q) * 0.5
        u = (q - p) / np.linalg.norm(q - p)
        v = np.array([-u[1], u[0]])
        aligned = affine_transform(self.shape, [*u, *v, -o @ u, -o @ v])
        hall = aligned.intersection(sh.box(-5.019, -0.032, 5.061, 24.878))
        self.run(7)
        prism(
            self,
            hall,
            -1.524,
            5.969,
            (161, 122, 93),
            "brick",
            0,
            0.139,
            0.269,
            (126, 127, 118),
        )
        for x in (-2.671, 0, 2.689):
            opening(self, x, 0.06, 2.861, 1.956, 0.771, 3, 1, FRAME)
        self.door(0.523, 1.782, 2.197, DARKGREY, double=True)
        self.angles.pop()
        h = affine_transform(hall, [u[0], v[0], u[1], v[1], *o])
        link = sh.set_precision(self.shape.difference(h.union(nave)), 0.002).simplify(
            0.004
        )
        prism(self, link, -1.523, 3.287, (133, 100, 77), "brick", roof=FELT)
        self.run(12)
        self.door(0.281, 1.617, 2.214, LEAD, double=True)
        self.angles.pop()
        self.yard(-1.071, 1.082, -2.463, -0.078)
        for a, b in ((-5.119, -1.06), (1.096, 5.042)):
            for x in np.linspace(a, b, 24):
                self.box(x, -2.491, -0.37, 0.026, 0.029, 1.531, IRON, "paint")
            for z in (0.357, 0.994):
                self.box((a + b) / 2, -2.493, z, b - a, 0.044, 0.041, IRON, "paint")
        self.box(-3.316, -2.41, -0.375, 0.169, 0.152, 1.976, WHITE, "paint")
        self.box(-3.316, -2.511, 1.225, 2.125, 0.145, 0.983, IVORY, "paint")
        logo(self, "PEAR TREE GREEN", -3.316, 2.605, 1.991, 2.032, 0.219, LEAD, None)
        logo(
            self,
            "UNITED REFORMED CHURCH",
            -3.316,
            2.605,
            1.766,
            2.061,
            0.174,
            LEAD,
            None,
        )

    def generate(self):
        if self.style == "chapel":
            self.chapel()
        else:
            self.small_mass()
            self.door(-0.375, 2.529, 2.102, FRAME)
            self.run(3)
            opening(self, -0.377, 0.084, 1.131, 0.789, 0.563, 1, 1, FRAME)
            self.angles.pop()


IRON = (42, 44, 43)
STONE = (177, 162, 143)


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
