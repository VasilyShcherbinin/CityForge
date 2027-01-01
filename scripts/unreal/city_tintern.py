"""Tintern Grove. Preserve the distinct short loft terrace and north-side garages."""

import json
from functools import lru_cache
from math import cos, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import (
    ASH,
    BLACK,
    CHARCOAL,
    FRAME,
    IRON,
    IVORY,
    TILES,
)
from city_stmary import Plot as Terrace
from old_landmarks import tube
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/tintern.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BROWN = (100, 70, 49)
SOLDIER = (119, 108, 96)
WOOD = (148, 108, 73)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    def hood(self, x, w, z, d):
        self.poly(
            [
                (x - w / 2, -d, z),
                (x + w / 2, -d, z),
                (x + w / 2, 0.013, z + 0.518),
                (x - w / 2, 0.013, z + 0.518),
            ],
            TILES,
            "tile",
        )
        self.box(x, -d, z - 0.084, w + 0.028, 0.119, 0.103, CHARCOAL, "paint")
        for dx in (-0.468 * w, 0.468 * w):
            self.box(x + dx, -0.189, z - 0.436, 0.086, 0.296, 0.897, BROWN, "paint")
            self.poly(
                [(x + dx, -d, z), (x + dx, 0, z + 0.508), (x + dx, 0, z - 0.022)],
                BROWN,
                "paint",
            )

    def band_light(self, x, z, w, h, m=2):
        opening(self, x, 0.125, z, w, h, m, 1, FRAME)
        for top in (False, True):
            self.box(
                x,
                -0.072,
                z + h + 0.089 if top else z - 0.183,
                w + 0.293,
                0.205,
                0.198 if top else 0.124,
                SOLDIER,
                "brick",
            )

    def recessed_light(self, b):
        # The house immediately right of No 9 has a top opener over the
        # right pane only. The header continues to the next entrance.
        x = -1.063
        opening(self, x, 0.088, b + 0.613, 1.266, 1.381, 2, 1, FRAME)
        if self.number == "86255":
            self.box(x + 0.315, -0.223, b + 1.613, 0.662, 0.062, 0.075, FRAME, "paint")
            for u in (0.068, 0.563):
                self.box(x + u, -0.218, b + 1.675, 0.033, 0.047, 0.283, IVORY, "paint")
            self.box(x + 0.315, -0.232, b + 1.945, 0.548, 0.046, 0.041, IVORY, "paint")
            # Leafless stems behind the shared fence at the left of the drive.
            for j in range(13):
                t = j * 2.4
                y = -2.051 - 0.32 * sin(t)
                self.poly(
                    [
                        (-1.842, y, b + 0.084),
                        (-1.798, y, b + 0.084),
                        (-1.693 + cos(t) * 0.398, y, b + 1.39 + 0.29 * sin(2 * t)),
                    ],
                    BROWN,
                    "paint",
                )
        for h in (2.081, self.eave - b - 0.294):
            self.box(
                -1.121, -0.047, b + h, 1.959, 0.179, 0.205, (132, 132, 129), "brick"
            )
            for j in range(18):
                self.box(
                    -2.046 + j * 0.108,
                    -0.138,
                    b + h,
                    0.008,
                    0.012,
                    0.205,
                    (182, 176, 164),
                    "stone",
                )
        self.box(
            -1.083, -0.139, self.eave - 0.069, 2.062, 0.235, 0.1, CHARCOAL, "paint"
        )
        self.box(
            -1.965,
            -0.137,
            b - 0.165,
            0.087,
            0.118,
            self.eave + 0.082,
            CHARCOAL,
            "paint",
        )
        if self.number == "86226":
            self.box(-2.012, -2.614, b - 0.393, 0.184, 4.629, 0.917, self.wall, "brick")
            self.box(-2.012, -2.614, b + 0.517, 0.202, 4.684, 0.083, IRON, "stone")
            for j in range(25):
                self.box(
                    -2.012,
                    -0.463 - j * 0.179,
                    b + 0.576,
                    0.073,
                    0.135,
                    0.538,
                    WOOD,
                    "paint",
                )
            for h in (0.636, 1.014):
                self.box(-1.956, -2.604, b + h, 0.062, 4.447, 0.082, BROWN, "paint")

    def attic(self):
        b = self.base
        # A central roof light in the pitched tile field, aligned to slope in 3D.
        x = 0.283
        for w, depth, h, c, r in (
            (0.973, 0.829, 0.059, BLACK, "paint"),
            (0.857, 0.731, 0.088, (109, 143, 159), "glass"),
        ):
            ring = []
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                y = 1.666 + j * depth * 0.5
                ring.append((x + i * w * 0.5, y, self.eave + y * self.pitch + h))
            self.poly(ring, c, r)
        self.box(
            x,
            1.318,
            self.eave + 1.318 * self.pitch + 0.116,
            0.944,
            0.046,
            0.056,
            FRAME,
            "paint",
        )
        # Lower tiled hood occupies the same side of the plot as the entry.
        self.box(0.986, -0.311, -0.451, 2.143, 0.684, 3.27, self.wall, "brick")
        self.angles.append((0, 0, -0.636))
        self.door_leaf(0.457, b, FRAME, False)
        if self.number == "86226":
            for x in (0.331, 0.577):
                opening(self, x, 0.224, b + 0.904, 0.061, 0.794, 1, 1, FRAME)
        else:
            opening(self, 0.457, 0.218, b + 0.872, 0.501, 0.858, 1, 1, FRAME)
        self.box(0.485, -0.272, b + 0.634, 0.388, 0.035, 0.065, IRON, "paint")
        self.box(1.67, -0.124, b + 0.428, 0.453, 0.209, 0.631, FRAME, "paint")
        self.box(0.968, -0.109, b + 2.103, 2.072, 0.241, 0.167, SOLDIER, "brick")
        self.hood(0.947, 2.292, b + 2.327, 0.694)
        for j in range(15):
            self.box(
                0.034 + j * 0.129,
                -0.234,
                b + 2.107,
                0.009,
                0.025,
                0.151,
                (180, 165, 142),
                "stone",
            )
        for v in np.linspace(0, 1, 6):
            self.box(
                0.947,
                -0.704 + 0.697 * v,
                b + 2.332 + 0.517 * v,
                2.284,
                0.04,
                0.036,
                (91, 73, 69),
                "tile",
            )
        self.box(-0.117, -0.164, b - 0.149, 0.061, 0.113, 2.556, CHARCOAL, "paint")
        self.angles.pop()
        self.recessed_light(b)
        self.paving(sh.box(-1.765, -4.175, 1.907, -0.092))
        self.box(1.973, -2.451, b - 0.291, 0.093, 3.634, 1.175, WOOD, "paint")
        for h in (0.093, 0.79):
            self.box(1.902, -2.451, b + h, 0.06, 3.654, 0.078, BROWN, "paint")
        for j in range(20):
            self.box(
                1.917,
                -0.738 - j * 0.177,
                b - 0.084,
                0.027,
                0.014,
                0.949,
                BROWN,
                "paint",
            )
        self.box(1.964, -4.238, b - 0.221, 0.119, 0.124, 1.192, BROWN, "paint")
        self.poly(
            [
                (-0.235, -0.651, b + 2.843),
                (2.122, -0.651, b + 2.843),
                (2.122, 0.036, self.eave + 0.059),
                (-0.235, 0.036, self.eave + 0.059),
            ],
            TILES,
            "tile",
        )
        for x in (-0.135, 2.069):
            self.poly(
                [
                    (x, -0.647, b + 2.813),
                    (x, 0.041, b + 2.813),
                    (x, 0.041, self.eave + 0.032),
                ],
                self.wall,
                "brick",
            )
        self.run(1)
        self.band_light(-1.191, 0.99, 0.613, 1.034, 1)
        self.hood(0.67, 2.261, 2.334, 0.788)
        self.door_leaf(1.036, 0.213, FRAME, True)
        self.band_light(0.107, 0.958, 0.497, 1.119, 1)
        self.angles.pop()
        if self.number == "86235":
            # Cordyline between the drive and timber fence, visible in two listings.
            a = -1.714
            tube(self, a, -1.522, [(b - 0.187, 0.084), (b + 2.12, 0.081)], BROWN, 7)
            for i in range(27):
                ang = i * 2.399
                x, y = cos(ang), sin(ang)
                h = 2.028 + 0.953 * i / 27
                r = 0.727 - 0.344 * i / 27
                self.poly(
                    [
                        (a - 0.065 * y, -1.522 + 0.065 * x, b + 1.936),
                        (a + 0.065 * y, -1.522 - 0.065 * x, b + 1.936),
                        (a + r * x, -1.522 + r * y, b + h),
                    ],
                    (72 + i % 6 * 7, 86, 49),
                    "plain",
                )

    def family(self):
        b = self.base
        if self.width < 6:
            h = self.hand
            self.box(0, -0.074, b + 2.944, self.width, 0.188, 0.187, SOLDIER, "brick")
            self.band_light(-h * 1.169, b + 0.69, 1.279, 1.347, 1)
            self.band_light(-h * 1.169, b + 3.532, 1.166, 1.115, 1)
            self.band_light(h * 1.171, b + 3.536, 0.543, 1.083, 1)
            self.door_leaf(h * 0.854, b, FRAME, False)
            opening(self, h * 0.854, 0.243, b + 0.869, 0.511, 0.846, 1, 1, FRAME)
            self.hood(h * 0.967, 3.174, b + 2.389, 0.926)
            self.box(h * 1.949, -0.143, b + 0.277, 0.47, 0.243, 0.619, FRAME, "paint")
            self.box(h * 1.893, -0.139, b + 1.174, 0.574, 0.235, 0.663, IVORY, "paint")
            self.box(h * 0.105, -0.447, b - 0.121, 0.084, 0.604, 2.497, BROWN, "paint")
            for j in range(9):
                self.box(
                    h * 0.105,
                    -0.613,
                    b + 1.417 + j * 0.112,
                    0.409,
                    0.053,
                    0.026,
                    WOOD,
                    "paint",
                )
            for j in range(4):
                self.box(
                    h * 0.105 + (j - 1.5) * 0.119,
                    -0.629,
                    b + 1.412,
                    0.024,
                    0.038,
                    0.923,
                    WOOD,
                    "paint",
                )
            self.box(
                -h * 2.278,
                -0.156,
                b - 0.292,
                0.079,
                0.114,
                self.eave - b + 0.259,
                BLACK,
                "paint",
            )
            self.paving(sh.box(-2.231, -2.312, 2.113, -0.122))
            self.box(
                -h * 2.184, -1.472, b - 0.441, 0.21, 2.161, 0.945, self.wall, "brick"
            )
        else:
            self.door_leaf(0, b, FRAME, True)
            self.hood(0, 1.897, b + 2.364, 0.923)
            for x in (-2.043, 2.043):
                self.band_light(x, b + 0.721, 1.634, 1.548)
                self.band_light(x, b + 3.704, 1.347, 1.435)
            self.band_light(0, b + 3.683, 0.545, 1.393, 1)
        i = int(np.argmax(np.minimum(self.q[:-1, 1], self.q[1:, 1])))
        self.run(i)
        opening(self, -0.726, 0.103, 0.18, 1.688, 2.131, 2, 1, FRAME)
        self.band_light(1.183, 0.94, 1.044, 1.183)
        for x in (-1.171, 1.171):
            self.band_light(x, 3.423, 1.113, 1.194)
        self.angles.pop()

    def generate(self):
        prism(
            self,
            self.shape,
            -1.635,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            TILES,
        )
        if self.style == "loft":
            self.attic()
        elif self.style == "garage":
            if self.number == "86246":
                self.band_light(0, 0.897, 1.036, 1.159, 1)
            else:
                self.box(0, -0.072, -0.209, 2.199, 0.191, 2.497, IVORY, "paint")
                for h in np.arange(0.114, 2.197, 0.187):
                    self.box(0, -0.184, h, 2.173, 0.033, 0.022, ASH, "paint")
                self.box(0, -0.211, 1.119, 0.294, 0.068, 0.042, BLACK, "paint")
        else:
            self.family()


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
