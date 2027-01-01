"""Braeside Road hip bungalow and the Surrey Road end plot."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import DARK, FRAME, IVORY, SLATE, WHITE
from city_stmary import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/braeside.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


BRICK = (152, 76, 56)
HIP = (156, 102, 80)
WALL = (210, 207, 194)
WOOD = (141, 102, 61)
GREEN = (34, 65, 49)


class Plot(Terrace):
    def braeside(self):
        # Follow the site datum over the steeply falling plot. The high brick
        # base below the white band increases toward the rear and north.
        prism(self, self.shape, -2.639, 1.174, BRICK, "brick", roof=None)
        prism(self, self.shape, 1.174, 3.061, WALL, "paint", roof=None)
        x0, x1 = -5.373, 2.651
        front, back = 1.116, 11.426
        eave = 3.041
        a, b, c, d = (
            (x0, front, eave),
            (x1, front, eave),
            (x1, back, eave),
            (x0, back, eave),
        )
        ridge = (-1.384, 5.086, 6.602)
        end = (-1.384, 7.394, 6.602)
        # The front projection sits over the main hip and dies into its pitch.
        e, f = (-2.626, -0.172, eave), (2.652, -0.172, eave)
        r, m = (0.014, 2.457, 5.15), (0.014, 3.491, 5.15)
        for p in (
            (a, b, ridge),
            (b, c, end, ridge),
            (c, d, end),
            (d, a, ridge, end),
            (e, f, r),
            (f, (x1, 5.227, eave), m, r),
            ((-2.626, 5.227, eave), e, r, m),
        ):
            self.poly(p, HIP, "tile")
        for p, q in (
            (a, ridge),
            (b, ridge),
            (c, end),
            (d, end),
            (ridge, end),
            (e, r),
            (f, r),
            (r, m),
        ):
            beam(self, p, q, 0.082, (164, 118, 91), 7)
        # Sloping rooflight faces the road immediately left of the second hip.
        for w, h, z, col, role in (
            (0.713, 0.593, 0.041, SLATE, "paint"),
            (0.59, 0.495, 0.067, (136, 168, 170), "glass"),
        ):
            self.poly(
                [
                    (
                        -1.268 + i,
                        j + 3.608,
                        eave
                        + (j + 3.608 - front) * (6.602 - eave) / (5.086 - front)
                        + z,
                    )
                    for i, j in (
                        (-w / 2, -h / 2),
                        (w / 2, -h / 2),
                        (w / 2, h / 2),
                        (-w / 2, h / 2),
                    )
                ],
                col,
                role,
            )
        self.box(0.29, 5.115, 4.381, 0.515, 0.508, 2.579, BRICK, "brick")
        self.box(0.29, 5.115, 6.935, 0.586, 0.581, 0.117, (128, 106, 92), "stone")
        self.box(0.29, 5.115, 7.032, 0.205, 0.195, 0.321, HIP, "brick")
        # White-framed projecting bow, split into straight central panels
        # and individually rotated outer lights.
        for a0, b0 in pairwise(
            [(-2.409, 0.046), (-1.637, -0.188), (1.657, -0.188), (2.407, 0.046)]
        ):
            mid = (np.array(a0) + b0) * 0.5
            dx, dy = np.subtract(b0, a0)
            w = np.hypot(dx, dy)
            self.angles.append((np.arctan2(dy, dx), *mid))
            opening(
                self, 0, 0.048, 1.412, w - 0.103, 1.343, 2 if w > 1 else 1, 1, FRAME
            )
            self.angles.pop()
        self.box(0.013, -0.136, 2.903, 5.256, 0.179, 0.121, IVORY, "paint")
        self.box(-3.897, 1.115, 2.903, 2.925, 0.171, 0.121, IVORY, "paint")
        self.box(-5.119, 1.139, 0.682, 0.091, 0.096, 2.257, IVORY, "paint")
        opening(self, -4.319, -1.117, 1.397, 1.241, 1.196, 1, 1, FRAME)
        self.box(-3.074, 1.123, 0.668, 0.944, 0.249, 2.188, WHITE, "paint")
        self.box(-3.074, 0.979, 0.746, 0.824, 0.081, 2.029, GREEN, "paint")
        for j in range(2):
            for x in (-3.257, -2.891):
                self.box(
                    x,
                    0.935,
                    0.93 + 0.649 * j,
                    0.276,
                    0.045,
                    0.534,
                    (40, 73, 55),
                    "paint",
                )
        for a0, b0 in pairwise(np.linspace(0, np.pi, 13)):
            self.poly(
                [
                    (-3.074, 0.919, 2.362),
                    (-3.074 + 0.321 * np.cos(a0), 0.918, 2.362 + 0.321 * np.sin(a0)),
                    (-3.074 + 0.321 * np.cos(b0), 0.918, 2.362 + 0.321 * np.sin(b0)),
                ],
                (129, 137, 132),
                "glass",
            )
        self.box(-3.074, 0.893, 1.616, 0.261, 0.052, 0.055, (151, 124, 64), "paint")
        # Keep the front walk and rail within the eastern terrain boundary.
        for i in range(7):
            self.box(
                -3.074,
                0.737 - 0.526 * i,
                0.314,
                1.068,
                0.542,
                0.422 + i * 0.071,
                (146, 138, 127),
                "stone",
            )
        for j in (0, 3, 6):
            self.box(
                -2.497,
                0.732 - 0.526 * j,
                0.408 + 0.071 * j,
                0.042,
                0.046,
                1.117,
                FRAME,
                "paint",
            )
        beam(self, (-2.497, 0.736, 1.541), (-2.497, -2.436, 1.965), 0.031, FRAME, 5)
        # Rear dormer and awning. Face these openings down the garden.
        self.box(-1.311, 8.577, 4.023, 3.029, 1.827, 1.672, IVORY, "paint")
        self.box(-1.311, 8.577, 5.678, 3.195, 2.046, 0.134, SLATE, "paint")
        self.run(4)
        opening(self, -0.05, -1.797, 4.337, 2.548, 1.164, 3, 1, FRAME)
        opening(self, -1.903, 0.112, 1.371, 1.828, 1.294, 2, 1, FRAME)
        opening(self, 1.189, 0.112, 0.711, 1.777, 2.076, 2, 1, FRAME)
        for i in range(19):
            self.box(
                -1.04 + i * 0.243,
                -0.168,
                2.857,
                0.244,
                0.365,
                0.141,
                GREEN if i % 2 else IVORY,
                "paint",
            )
        self.box(1.372, -1.239, 0.456, 4.748, 2.479, 0.184, WOOD, "paint")
        for x in (-0.934, 3.613):
            for y in (-0.286, -2.396):
                self.box(x, y, -2.641, 0.112, 0.114, 3.321, WOOD, "paint")
        for x in np.linspace(-0.931, 3.611, 29):
            self.box(x, -2.414, 0.586, 0.043, 0.053, 1.026, WOOD, "paint")
        self.box(1.337, -2.414, 1.579, 4.693, 0.11, 0.095, WOOD, "paint")
        self.angles.pop()

    def surrey(self):
        # Two narrow ridges and an independent lower rear return. The
        # small square roof on the street end sits below the eaves.
        rest = self.shape

        def mass(x, y, r, t, h, p=None, g=0, axis=0):
            nonlocal rest
            mask = sh.box(x, y, r, t)
            piece = rest.intersection(mask)
            rest = rest.difference(mask)
            prism(self, piece, -1.653, h, WALL, "paint", axis, p, g, SLATE)

        mass(-12, -5, -5.9, -0.371, 6.836, -8.284, 0.813)
        mass(-12, -5, -5.866, 6, 7.698, -8.321, 0.872)
        mass(-6, -5, -1.627, 6, 7.74, -3.69, 0.827)
        mass(-2, -5, 1.819, 6, 5.364, 2.415, 0.429, 1)
        mass(1, -5, 6, 6, 2.643, 1.84, 0.128)
        assert rest.is_empty
        for x in (-8.24, -3.709):
            self.box(x, 4.104, 6.879, 1.424, 0.68, 2.163, BRICK, "brick")
            self.box(x, 4.104, 9.012, 1.583, 0.766, 0.183, (136, 117, 98), "stone")
            for i in range(3):
                self.box(
                    x + (i - 1) * 0.481,
                    4.104,
                    9.173,
                    0.227,
                    0.27,
                    0.369,
                    BRICK,
                    "brick",
                )
        for x, y in ((-8.238, 3.608), (-2.748, 0.081)):
            for z in (1.016, 3.738):
                opening(self, x, y, z, 1.651, 1.469, 2, 2, FRAME)
                self.box(x, -y, 1.49 + z, 1.866, 0.14, 0.127, BRICK, "brick")
        self.door_leaf(-0.412, 0.143, GREEN)
        self.box(-0.412, -0.107, 2.527, 1.542, 0.514, 0.17, SLATE, "paint")
        opening(self, 0.844, 0.127, 2.948, 1.121, 1.162, 2, 1, FRAME)
        self.box(3.019, -0.102, -0.334, 1.989, 0.205, 2.553, (89, 96, 88), "paint")
        for z in np.arange(0.239, 2.23, 0.156):
            self.box(3.019, -0.221, z, 1.953, 0.048, 0.018, DARK, "paint")
        for x in (-4.171, 1.675, 4.155):
            self.box(x, -0.07, -0.127, 0.092, 0.137, 2.559, DARK, "paint")

    def generate(self):
        if self.style == "hip":
            self.braeside()
        else:
            self.surrey()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
