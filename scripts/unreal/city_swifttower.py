"""Tower House estate at Swift Road. ENU metres relative to the survey edge."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_stmary import FRAME, IVORY, WHITE
from city_stmary import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/swifttower.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


YELLOW = (183, 150, 105)
RED = (139, 78, 55)
TILE = (118, 92, 78)
PAVE = (140, 135, 126)
RAIL = (176, 176, 170)
DOOR = (53, 42, 41)
HEDGE = (57, 75, 35)
BLUE = (124, 159, 168)
SEAL = (75, 72, 68)


class Plot(Terrace):
    def store(self):
        prism(self, self.shape, -0.951, self.high, RED, "brick", roof=SEAL)
        n = 3 if self.style == "garden" else 6
        for edge in (self.edge, (self.edge + 2) % 4):
            w = self.run(edge)
            self.box(
                0, -0.035, self.high - 0.092, w + 0.135, 0.148, 0.096, IVORY, "paint"
            )
            for i in range(n):
                x = (i + 0.5) * w / n - w / 2
                if edge == self.edge:
                    opening(
                        self, x, 0.047, self.high - 0.658, 0.474, 0.426, 1, 1, WHITE
                    )
                else:
                    self.box(
                        x,
                        -0.041,
                        -0.286,
                        0.968,
                        0.126,
                        self.high + 0.134,
                        IVORY,
                        "paint",
                    )
                    self.box(
                        x,
                        -0.116,
                        -0.144,
                        0.876,
                        0.075,
                        self.high - 0.047,
                        DOOR,
                        "paint",
                    )
                    self.box(
                        x + 0.322, -0.161, 0.883, 0.086, 0.052, 0.047, RAIL, "paint"
                    )
            self.angles.pop()

    def crest(self, depth):
        # The roof is continuous over the balcony cutouts. Each gable is a
        # different brick from the long elevations across the lawn.
        h, p, g = self.high, self.peak, self.pitch
        e = self.width * 0.5
        side = h - p * g
        back = h - (depth - p) * g
        for a, b in ((-0.293, p), (p, depth + 0.287)):
            self.poly(
                [
                    (x, y, h - abs(y - p) * g)
                    for x, y in (
                        (-e - 0.126, a),
                        (e + 0.126, a),
                        (e + 0.126, b),
                        (-e - 0.126, b),
                    )
                ],
                TILE,
                "tile",
            )
        beam(self, (-e - 0.141, p, h), (e + 0.141, p, h), 0.076, (139, 100, 79), 8)
        for sign in (-1, 1):
            x = e * sign
            # Side faces continue behind the front recess.
            pts = [
                (x, 0, -1.227),
                (x, depth, -1.227),
                (x, depth, back),
                (x, p, h),
                (x, 0, side),
            ]
            self.poly(pts[::sign], RED, "brick")
            self.box(
                x - sign * 0.062,
                0.604,
                -1.216,
                0.129,
                1.215,
                side + 1.211,
                RED,
                "brick",
            )
            for a, b in ((-0.305, p), (p, depth + 0.296)):
                beam(
                    self,
                    (x + sign * 0.12, a, h - abs(a - p) * g),
                    (x + sign * 0.12, b, h - abs(b - p) * g),
                    0.058,
                    IVORY,
                    5,
                )
        self.box(
            0, -0.228, side - 0.276, self.width + 0.327, 0.14, 0.145, FRAME, "paint"
        )
        self.box(
            0,
            depth + 0.226,
            back - 0.257,
            self.width + 0.326,
            0.143,
            0.131,
            FRAME,
            "paint",
        )
        self.box(0, 0.479, side - 0.198, self.width, 1.478, 0.135, IVORY, "paint")
        self.box(
            0, depth - 0.427, back - 0.184, self.width, 1.345, 0.132, IVORY, "paint"
        )
        stacks = {
            "single": [-4.204, 3.679],
            "west": [-13.516, -5.48, 5.777, 13.747],
            "east": [-13.337, -5.401, 5.952, 14.092],
        }
        for x in stacks[self.style]:
            self.box(x, p - 0.104, h - 0.577, 0.554, 1.174, 1.846, YELLOW, "brick")
            self.box(x, p - 0.104, h + 1.252, 0.647, 1.221, 0.088, SEAL, "stone")

    def balcony(self, x, z, w):
        self.box(x, 0.45, z - 0.145, w + 0.065, 1.448, 0.169, PAVE, "stone")
        opening(self, x - 0.579, -1.13, z + 0.092, 0.71, 1.955, 1, 1, WHITE)
        opening(self, x + 0.424, -1.135, z + 0.858, 0.958, 1.173, 2, 1, IVORY)
        for i, t in enumerate(np.linspace(x - w / 2 + 0.028, x + w / 2 - 0.028, 14)):
            self.box(
                t, -0.192, z, 0.029 if i % 13 else 0.052, 0.041, 1.069, RAIL, "paint"
            )
        for t in (0.093, 1.033):
            self.box(x, -0.191, z + t, w + 0.029, 0.058, 0.051, RAIL, "paint")

    def walk(self, x, y0, y1, w):
        for a, b in pairwise(np.linspace(y0, y1, 8)):
            self.poly(
                [
                    (t, y, self.surface(t, y) + 0.038)
                    for t, y in (
                        (x - w * 0.5, a),
                        (x + w * 0.5, a),
                        (x + w * 0.5, b),
                        (x - w * 0.5, b),
                    )
                ],
                PAVE,
                "stone",
            )

    def entrance(self, x):
        # White reveals and return legs behind a steel-framed glazed door.
        for i in (-1, 1):
            self.box(x + i * 1.085, 0.276, -0.753, 0.152, 0.857, 2.988, IVORY, "paint")
            self.box(x + i * 1.091, 0.826, -1.038, 0.181, 0.31, 3.288, YELLOW, "brick")
        self.box(x, 0.34, 2.158, 2.34, 1.045, 0.085, WHITE, "paint")
        self.box(x, 0.327, -0.561, 2.319, 1.065, 0.685, PAVE, "stone")
        self.box(x, 0.724, 0.103, 2.095, 0.169, 2.083, DOOR, "paint")
        opening(self, x, -0.58, 0.242, 1.932, 1.775, 3, 1, DOOR)
        self.box(x + 0.264, 0.414, 0.971, 0.048, 0.048, 0.293, RAIL, "paint")
        self.box(x, -0.056, 2.293, 0.874, 0.097, 0.183, (49, 95, 77), "paint")
        self.box(x, -0.109, 2.339, 0.624, 0.023, 0.058, IVORY, "paint")
        self.walk(x, -6.455, -0.091, 1.413)
        side = -1 if self.style == "west" else 1
        t = x + side * 2.585
        self.box(
            t,
            -0.721,
            self.surface(t, -0.721) - 0.245,
            1.427,
            0.909,
            1.545,
            HEDGE,
            "plain",
        )
        t = x + side * 1.088
        self.box(
            t,
            -3.715,
            self.surface(t, -3.715) - 0.252,
            0.102,
            0.112,
            0.956,
            SEAL,
            "paint",
        )
        self.box(
            t,
            -3.715,
            self.surface(t, -3.715) + 0.685,
            0.115,
            0.124,
            0.11,
            RAIL,
            "paint",
        )

    def section(self, x, w, depth):
        half = w / 2
        core = half - 2.445
        side = self.high - self.peak * self.pitch
        # Cut out the central lobby, leaving enough buff wall for its sign.
        self.box(x, 0.324, 2.195, 2.152, 0.648, side - 2.19, YELLOW, "brick")
        for sign in (-1, 1):
            self.box(
                x + sign * (core + 1.073) / 2,
                0.325,
                -1.058,
                core - 1.073,
                0.65,
                side + 1.064,
                YELLOW,
                "brick",
            )
            self.box(
                x + sign * (core - 0.055),
                0.606,
                -1.051,
                0.117,
                1.219,
                side + 1.055,
                YELLOW,
                "brick",
            )
            centre = x + sign * (core + 1.214)
            self.box(centre, 1.245, -1.055, 2.445, 0.184, side + 1.051, IVORY, "paint")
            self.box(
                x + sign * (core + 0.014),
                -0.044,
                -0.721,
                0.061,
                0.091,
                side + 0.615,
                FRAME,
                "paint",
            )
            for i in range(3):
                z = 0.128 + i * 2.441
                self.balcony(centre, z, 2.147)
                opening(
                    self, x + sign * 5.847, 0.043, z + 0.765, 1.692, 1.207, 3, 1, WHITE
                )
                opening(
                    self,
                    x + sign * (2.293 if i else 1.985),
                    0.042,
                    z + 0.766,
                    1.672 if i else 0.769,
                    1.208,
                    3 if i else 2,
                    1,
                    WHITE,
                )
        self.entrance(x)
        # Rear utility bays enclosed by translucent blue-grey lower panels.
        self.angles.append((np.pi, x, depth))
        back = self.high - (depth - self.peak) * self.pitch
        self.box(0, 0.329, -1.124, w - 0.021, 0.671, back + 1.135, YELLOW, "brick")
        for sign in (-1, 1):
            centre = sign * (half - 1.323)
            self.box(centre, -0.124, 0.231, 2.326, 0.287, back - 0.464, IVORY, "paint")
            for i in range(3):
                z = 0.117 + i * 2.417
                if i == 0:
                    opening(self, centre, 0.275, z + 0.163, 2.099, 1.901, 3, 1, WHITE)
                else:
                    self.box(
                        centre, -0.291, z + 0.087, 2.214, 0.068, 0.88, BLUE, "paint"
                    )
                    opening(self, centre, 0.267, z + 1.023, 2.119, 1.124, 3, 1, WHITE)
                for t, u in ((6.114, 0.865), (3.516, 1.804)):
                    opening(
                        self,
                        t * sign,
                        0.035,
                        z + 0.843,
                        u,
                        1.127,
                        2 if u < 1 else 3,
                        1,
                        WHITE,
                    )
        for i in range(3):
            opening(self, 0, 0.035, 0.957 + 2.414 * i, 1.927, 1.124, 3, 1, WHITE)
        self.angles.pop()

    def generate(self):
        if self.style in ("garden", "store"):
            self.store()
            return
        depth = self.shape.bounds[3]
        self.crest(depth)
        if self.style == "single":
            self.section(0, self.width, depth)
            opening_axis = self.width * 0.5
            self.angles.append((-np.pi * 0.5, -opening_axis, 5.814))
            opening(self, 0, 0.036, 1.053, 0.703, 0.764, 1, 1, WHITE)
            self.angles.pop()
            for x in (-9.83, -7.936, -6.105):
                self.box(
                    x,
                    -5.537,
                    self.surface(x, -5.537) - 0.241,
                    0.134,
                    0.144,
                    1.155,
                    DOOR,
                    "paint",
                )
        else:
            for x in (-self.width / 4, self.width / 4):
                self.section(x, self.width / 2, depth)
            self.box(
                0,
                0.469,
                -1.206,
                0.213,
                1.765,
                self.high - self.peak * self.pitch + 1.21,
                RED,
                "brick",
            )
            if self.style == "east":
                x = self.width * 0.25 - 1.006
                for y in (-3.536, -2.102, -0.682):
                    self.box(
                        x,
                        y,
                        self.surface(x, y) - 0.264,
                        0.049,
                        0.051,
                        1.427,
                        RAIL,
                        "paint",
                    )
                self.box(x, -2.107, 0.977, 0.055, 2.906, 0.058, RAIL, "paint")


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
