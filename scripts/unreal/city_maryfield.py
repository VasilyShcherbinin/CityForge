"""Maryfield and the west-facing terminal pair on White Star Place.

Wall control comes from the surveyed street edge in each OSM ring. Dimensions
are metres relative to each lot's v2 datum. Recesses are cut on the inside.
"""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import (
    BRICK,
    DARKGREY,
    FRAME,
    IVORY,
    SLATE,
    WHITE,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/maryfield.json").read_bytes())
KEYS = REPLACE = set(REGISTER)

# Existing C2853 stays in Carpathia's register and export partition.
WHITE_STAR_81 = "way/241092573"


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: r
        for r in v["extension"] + v["buildings"]
        if r["id"] in KEYS or r["id"] == WHITE_STAR_81
    }


BUFF = (193, 151, 101)
WHEAT = (202, 163, 116)
BAND = (160, 83, 57)
RED = (145, 70, 47)
PINE = (123, 104, 80)
OXIDE = (106, 52, 43)
BROWN = (85, 58, 46)
WINE = (113, 60, 57)
TILE = (114, 79, 66)
IRON = (43, 46, 46)


class Plot(Terrace):
    def pipe(self, x, h, y=-0.109, colour=IVORY):
        self.box(x, y, -0.58, 0.08, 0.09, h + 0.58, colour, "paint")
        for z in np.arange(0.32, h, 2.154):
            self.box(x, y - 0.036, z, 0.113, 0.048, 0.064, colour, "paint")

    def bin(self, x, y, colour=(48, 91, 59)):
        z = self.surface(x, y)
        self.box(x, y, z + 0.025, 0.507, 0.598, 0.911, colour, "paint")
        self.box(x, y, z + 0.924, 0.558, 0.662, 0.087, colour, "paint")
        self.box(x, y - 0.29, z + 0.859, 0.429, 0.053, 0.058, IRON, "paint")
        for s in [-1, 1]:
            self.box(
                x + s * 0.22, y + 0.18, z - 0.082, 0.08, 0.198, 0.234, IRON, "paint"
            )

    def rail(self, x, w, z, d):
        for t in np.linspace(x - w / 2, x + w / 2, int(w / 0.113) + 1):
            self.box(t, -d, z, 0.025, 0.025, 0.962, IRON, "paint")
        for h in (z, z + 0.923):
            self.box(x, -d, h, w + 0.082, 0.05, 0.052, IRON, "paint")
            for side in (-1, 1):
                self.box(
                    x + w * 0.5 * side, -d * 0.5, h, 0.042, d, 0.046, IRON, "paint"
                )

    def star(self):
        # A recessed entrance on each inner side of the pair, a single
        # garage under the left Juliet, a broad light to its right.
        left = self.number == "2865"
        hand = 1 if left else -1
        seam = hand * self.width * 0.5
        wing = -hand * self.width * 0.259
        gate = hand * self.width * 0.238
        reveal = sh.box(gate - 0.636, -1, gate + 0.636, 0.68)
        prism(self, self.shape.difference(reveal), -1.2, 2.423, RED, "brick", roof=None)
        prism(self, self.shape, 2.423, 2.931, (177, 78, 43), "brick", roof=None)
        self.poly(
            [
                (gate - 0.636, 0, 2.423),
                (gate - 0.636, 0.68, 2.423),
                (gate + 0.636, 0.68, 2.423),
                (gate + 0.636, 0, 2.423),
            ],
            IVORY,
            "paint",
        )
        prism(
            self,
            self.shape,
            2.931,
            self.high,
            WHEAT,
            "brick",
            1,
            self.peak,
            self.pitch,
            TILE,
        )
        self.door(gate, 0.917, 2.127, OXIDE, depth=-0.614, boards=False)
        self.box(gate, 0.476, 1.32, 0.264, 0.046, 0.132, IVORY, "paint")
        self.box(
            seam - hand * 0.451, -0.051, 0.384, 0.428, 0.168, 0.567, IVORY, "paint"
        )
        if left:
            self.door(wing, 2.147, 2.196, IVORY, boards=False)
            for t in np.arange(wing - 0.969, wing + 1.04, 0.116):
                self.box(
                    t, -0.201, 0.086, 0.016, 0.022, 2.014, (178, 174, 168), "paint"
                )
            self.bin(wing + 0.374, -0.743)
            self.box(
                -self.width / 2 - 0.035, 1.568, -0.441, 0.145, 3.2, 2.106, PINE, "paint"
            )
            for h in (0.34, 1.349):
                self.box(
                    -self.width / 2 - 0.064,
                    1.568,
                    h,
                    0.193,
                    3.25,
                    0.126,
                    BROWN,
                    "paint",
                )
        else:
            opening(self, wing, 0.096, 0.706, 2.021, 1.375, 3, 1, IVORY)
            self.box(wing, -0.094, 0.006, 2.091, 0.211, 0.626, IVORY, "paint")
            for h in (0.171, 0.347, 0.534):
                self.box(wing, -0.207, h, 2.091, 0.02, 0.023, (175, 174, 166), "paint")
            self.bin(self.width / 2 - 0.389, -0.81)
        opening(self, wing, 0.049, 3.1, 1.599, 1.973, 2, 1, FRAME)
        self.rail(wing, 1.693, 3.062, 0.34)
        opening(self, gate, 0.051, 3.979, 0.599, 0.703, 1, 1, IVORY)
        for x in (wing, gate):
            opening(self, x, 0.058, 6.479, 1.023, 1.219, 1, 1, WHITE)
            self.box(x, -0.061, 7.808, 1.33, 0.179, 0.065, BUFF, "brick")
        self.pipe(-seam + hand * 0.072, 8.331, colour=IRON)
        # The stepped central gable meets at the 80/81 boundary.
        shoulder = seam - 2.435 * hand
        front = self.shape.intersection(
            sh.box(
                min(shoulder, seam + hand * 0.08),
                -0.2,
                max(shoulder, seam + hand * 0.08),
                3.985,
            )
        )
        prism(
            self,
            front,
            8.012,
            10.336,
            WHEAT,
            "brick",
            0,
            seam + hand * 0.03,
            0.497,
            TILE,
        )
        self.box(
            (shoulder + seam) / 2, -0.042, 7.993, 2.431, 0.148, 0.172, WHEAT, "brick"
        )
        beam(self, (seam, -0.065, 10.336), (shoulder, -0.065, 9.124), 0.068, IRON, 5)
        self.box(seam - hand * 0.482, 1.477, 9.72, 0.946, 0.942, 1.29, WHEAT, "brick")
        self.box(
            seam - hand * 0.482, 1.477, 10.971, 0.948, 0.984, 0.235, IVORY, "paint"
        )
        self.box(seam - hand * 0.482, 1.477, 11.206, 0.966, 1.028, 0.102, IRON, "paint")
        self.run(2)
        for z in (0.804, 3.67, 6.435):
            opening(self, wing, 0.078, z, 1.413, 1.311, 2, 1, IVORY)
        self.angles.pop()

    def framed(self, x, z, w, h=1.221, n=2, y=0, col=BROWN):
        self.box(x, y - 0.035, z - 0.173, w + 0.412, 0.146, h + 0.351, BAND, "brick")
        opening(self, x, 0.149 - y, z, w, h, n, 1, col)

    def diaper(self, x, y, z, w):
        # Pairs of stepped brick diagonals under the projecting eaves.
        for i in range(7):
            offset = (i - 3) * w / 7
            for j in {-1, 1} if i != 3 else {1}:
                self.box(
                    x + j * offset,
                    y - 0.043,
                    z + i * 0.152,
                    w * 0.239,
                    0.086,
                    0.138,
                    BAND,
                    "brick",
                )

    def flats(self):
        # The four-storey portion is offset to the left of the centre
        # of the old envelope. The stair is between this and the dormer.
        def section(a, b, h, rise, peak=5.571):
            part = self.shape.intersection(sh.box(a, -1, b, 15))
            prism(self, part, -1.41, h, BUFF, "brick", 1, peak, rise, TILE)

        section(-13, -6.91, 9.227, 0.233)
        section(-6.91, 4.467, 11.968, 0.199)
        section(4.467, 7.916, 10.844, 0.145)
        section(7.916, 15, 10.713, 0.336)
        for a, b, y, z in (
            (-12.06, -6.91, 1.048, 8.179),
            (-6.91, 4.467, 0, 10.845),
            (4.467, 6.91, 0, 10.023),
            (7.916, 14.04, 0.95, 9.161),
        ):
            self.box(
                (a + b) / 2,
                y - 0.185,
                z - 0.094,
                b - a + 0.097,
                0.586,
                0.182,
                IVORY,
                "paint",
            )
            self.pipe(a + 0.111, z, y - 0.103)
        for i in range(4):
            z = 0.822 + i * 2.685
            for x, w in [
                (-5.714, 1.318),
                (-2.746, 0.826),
                (-0.242, 1.122),
                (2.724, 1.188),
            ]:
                self.framed(
                    x,
                    z + (0.342 if w < 1 else 0),
                    w,
                    0.906 if w < 1 else 1.286,
                    1 if w < 1 else 2,
                )
        self.box(-5.716, -0.132, 4.871, 1.427, 0.192, 1.197, OXIDE, "paint")
        self.box(-1.221, -0.042, 8.626, 11.306, 0.114, 0.22, BAND, "brick")
        for x in (-4.107, -1.493, 1.254):
            self.diaper(x, 0, 8.97, 1.015)
        for i in range(3):
            z = 0.732 + i * 2.745
            self.framed(-10.871, z, 1.447, 1.286, 2, 1.05)
            self.framed(-8.226, z + 0.152, 0.868, 1.139, 1, 1.05)
            for x in (9.29, 12.434):
                self.framed(x, z, 1.223, 1.354, 2, 0.948)
            self.framed(5.637, z + 0.404, 0.88, 0.889, 1)
        self.diaper(-9.44, 1.05, 6.439, 0.832)
        self.box(7.435, 0.789, -0.385, 1.017, 0.362, 10.479, DARKGREY, "paint")
        for h in np.arange(2.188, 10, 0.403):
            self.box(7.435, 0.574, h, 1.042, 0.079, 0.039, IVORY, "paint")
        for x in (6.985, 7.882):
            self.box(x, 0.538, -0.402, 0.058, 0.069, 10.542, IVORY, "paint")
        opening(self, 7.418, -0.527, 0.279, 0.809, 1.871, 1, 1, OXIDE)
        opening(self, 5.638, 0.108, 8.863, 2.194, 0.782, 3, 1, BROWN)
        # Narrow gabled dormer above the three right-hand floors.
        dorm = sh.box(9.957, 0.767, 12.085, 4.633)
        prism(self, dorm, 8.854, 10.961, IVORY, "paint", 0, 11.021, 0.541, TILE)
        opening(self, 11.021, -0.684, 9.213, 1.79, 1.024, 3, 1, BROWN)
        self.run(3)
        for i in range(4):
            for x in (-3.431, -0.552, 3.412):
                self.framed(x, 0.793 + i * 2.672, 1.265)
        self.angles.pop()
        self.run(0)
        for z in (1.308, 4.009, 6.792):
            self.framed(1.604, z, 0.705, 0.72, 1)
        self.angles.pop()
        for lo, hi in ((-11.779, 6.135), (8.668, 13.951)):
            for x in np.arange(lo, hi, 0.178):
                z = self.surface(x, -2.271)
                self.box(x, -2.271, z - 0.106, 0.116, 0.076, 1.118, PINE, "paint")
            for z in (0.222, 0.856):
                self.box(
                    (lo + hi) / 2,
                    -2.254,
                    self.surface((lo + hi) / 2, -2.271) + z,
                    hi - lo,
                    0.069,
                    0.091,
                    BROWN,
                    "paint",
                )
        self.yard(6.369, 8.439, -2.774, 0.067)

    def hood(self, x, side, y=0, colour=WINE, board=True):
        end = 1.449
        # Door and boarded cupboard beneath a single tiled hood.
        self.door(x - side * 0.615, 0.88, 2.149, colour, depth=0.078 - y, boards=False)
        if board:
            self.box(
                x + 0.487 * side, y - 0.474, -0.424, 1.233, 1.104, 2.633, WINE, "paint"
            )
            for px in np.arange(
                x + 0.487 * side - 0.552, x + 0.487 * side + 0.568, 0.139
            ):
                self.box(px, y - 1.057, -0.276, 0.024, 0.067, 2.424, BROWN, "paint")
            self.box(
                x + side * 0.481, y - 1.095, 1.105, 0.113, 0.058, 0.671, IRON, "paint"
            )
        self.poly(
            [
                (x - end, y - 1.296, 2.162),
                (x + end, y - 1.296, 2.162),
                (x + end, y - 0.02, 2.734),
                (x - end, y - 0.02, 2.734),
            ],
            TILE,
            "tile",
        )
        for s in (-1, 1):
            beam(
                self,
                (x + s * (end - 0.031), y - 0.071, 2.72),
                (x + s * (end - 0.031), y - 1.294, 2.162),
                0.062,
                IVORY,
                6,
            )
        for j in range(5):
            self.box(
                x,
                y - 1.267 + j * 0.247,
                2.164 + j * 0.111,
                2.871,
                0.086,
                0.052,
                TILE,
                "tile",
            )
        self.box(x, y - 1.279, 2.107, 2.958, 0.163, 0.146, IVORY, "paint")

    def court(self):
        centre = sh.box(-18.354, -1, 18.319, 10)
        prism(
            self,
            self.shape.intersection(centre),
            -1.524,
            self.high,
            BUFF,
            "brick",
            1,
            self.peak,
            self.pitch,
            TILE,
        )
        for s in (-1, 1):
            end = sh.box(-26, -5, -18.354, 11) if s < 0 else sh.box(18.319, -5, 26, 11)
            prism(
                self,
                self.shape.intersection(end),
                -1.522,
                6.348,
                BUFF,
                "brick",
                0,
                s * 20.94,
                0.418,
                TILE,
            )
            self.run(4 if s < 0 else 8)
            self.framed(-0.601, 3.447, 1.942, 1.198, 3, col=WHITE)
            self.framed(0.145, 1.079, 1.551, 0.924, 2, col=BROWN)
            self.pipe(s * 2.563, 5.227)
            self.angles.pop()
        self.box(0, -0.114, 5.163, 36.352, 0.396, 0.16, IVORY, "paint")
        self.box(0, -0.021, 3.529, 36.317, 0.104, 0.17, BAND, "brick")
        for i, x in enumerate(np.linspace(-15.759, 15.759, 8)):
            col = BROWN if i in (1, 2, 5, 7) else WHITE
            self.framed(x, 3.807, 1.822, 1.057, 3, col=col)
            if i < 7:
                self.diaper(x + 2.249, 0, 3.797, 1.536)
            self.framed(x + 0.085, 1.034, 0.883, 0.84, 1, col=col)
            self.pipe(x - 1.73, 5.165)
        for i, x in enumerate((-13.482, -4.498, 4.498, 13.482)):
            self.hood(
                x,
                1 if i in (0, 3) else -1,
                colour=(IVORY, WINE, (59, 70, 86), IVORY)[i],
            )
            side = 1 if i in (0, 3) else -1
            self.yard(x - 1.5, x + 1.5, -2.579, -0.055, (166, 155, 141))
            self.bin(x + side * 1.1, -1.852)
            if i == 2:
                self.box(x + 0.368, -1.641, -0.2, 0.088, 1.127, 1.213, WINE, "paint")
        self.run(0)
        for x in np.linspace(-16.671, 16.671, 8):
            opening(self, x, 0.054, 3.722, 1.934, 1.175, 3, 1, IVORY)
            opening(self, x, 0.054, 0.336, 2.069, 1.87, 2, 1, IVORY)
        self.angles.pop()

    def west(self):
        n = self.number
        if n == "2876":
            for i in (-1, 1):
                part = self.shape.intersection(
                    sh.box(-10, -1, -1.751, 12) if i < 0 else sh.box(1.654, -1, 10, 12)
                )
                prism(self, part, -1.299, 5.234, BRICK, "brick", roof=None)
                self.hip(*part.bounds, 5.234, self.high, 1)
                opening(self, i * 5.953, 0.063, 3.369, 1.868, 1.311, 3, 1, WHITE)
                opening(self, i * 5.953, 0.063, 0.839, 1.868, 1.299, 3, 1, WHITE)
                self.door(i * 2.962, 0.887, 2.148, BROWN)
                self.pipe(i * 8.628, 5.162)
            spine = sh.box(-1.751, 0, 1.654, 4.972)
            prism(self, spine, -1.301, 3.327, BRICK, "brick", roof=SLATE)
            self.door(-0.013, 2.421, 2.302, IVORY, double=True)
            self.yard(-1.751, 1.654, 4.972, 10.169)
            return
        if n == "3047":
            mask = sh.box(-9, -1, 7.708, 11)
            prism(
                self,
                self.shape.intersection(mask),
                -1.111,
                self.high,
                BRICK,
                "brick",
                1,
                self.peak,
                self.pitch,
                TILE,
            )
            prism(
                self,
                self.shape.difference(mask),
                -1.111,
                3.524,
                BRICK,
                "brick",
                1,
                5.694,
                0.191,
                TILE,
            )
            self.hood(-1.104, -1, colour=BROWN, board=False)
            for x in (-5.2, 1.919, 5.672):
                for z in (0.935, 3.894):
                    opening(self, x, 0.064, z, 1.938, 1.416, 3, 1, IVORY)
            self.run(5)
            self.door(-1.847, 1.067, 2.17, BROWN)
            opening(self, 0.771, 0.048, 1.041, 2.249, 1.149, 3, 1, IVORY)
            self.angles.pop()
            self.pipe(7.553, 5.951)
            return
        if n == "2896":
            prism(self, self.shape, -1.327, 5.179, BRICK, "brick", roof=None)
            self.hip(*self.shape.bounds, 5.179, self.high, 0)
            for x in (-9.353, 0, 9.353):
                self.hood(x, 1, colour=BROWN)
                for q in (-2.476, 2.476):
                    for z in (1.103, 3.414):
                        opening(self, x + q, 0.065, z, 1.53, 1.185, 3, 1, IVORY)
                self.pipe(x - 4.267, 5.085)
            self.run(2)
            for x in np.linspace(-11.766, 11.766, 6):
                for z in (1.103, 3.421):
                    opening(self, x, 0.052, z, 1.704, 1.287, 3, 1, IVORY)
            self.angles.pop()
            return
        # Shared ridge on C2931, C2943, C2961 and C2975, hips only
        # at the two outside ends. Never step onto the adjoining parcel.
        end = {"2931": -1, "2975": 1}.get(n, 0)
        if end:
            eave = 5.119
            prism(self, self.shape, -1.391, eave, BRICK, "brick", roof=None)
            a, b, c, d = [(*p, eave) for p in self.q[:-1]]
            if n == "2931":
                # First corner is the near right one.
                a, b, c, d = d, a, b, c
            else:
                a, b, c, d = c, d, a, b
            e = (-self.width * 0.5 + (3.992 if end == -1 else 0), self.peak, self.high)
            f = (self.width * 0.5 - (3.901 if end == 1 else 0), self.peak, self.high)
            for face in ((a, b, f, e), (b, c, f), (c, d, e, f), (d, a, e)):
                self.poly(face, TILE, "tile")
        else:
            prism(
                self,
                self.shape,
                -1.389,
                self.high,
                BRICK,
                "brick",
                1,
                self.peak,
                self.pitch,
                TILE,
            )
        side = 1 if n in ("2931", "2961") else -1
        opening(
            self,
            -side * 0.613,
            0.091,
            3.49,
            1.548 if n != "2961" else 1.43,
            1.22,
            3,
            1,
            WHITE,
        )
        opening(self, -side * 0.899, 0.091, 0.958, 1.132, 1.059, 2, 1, IVORY)
        self.door(
            side * (self.width / 2 - 0.951),
            0.871,
            2.103,
            BROWN if side > 0 else WHITE,
            boards=False,
        )
        self.box(
            side * (self.width / 2 - 1.046),
            -0.396,
            2.192,
            1.993,
            0.861,
            0.153,
            TILE,
            "tile",
        )
        self.box(0, -0.117, 5.065, self.width, 0.214, 0.141, IVORY, "paint")
        self.pipe(self.width / 2 - 0.137, 5.098)
        self.run(1 if n in ("2931", "2961") else 0)
        for z in (1.072, 3.528):
            opening(self, 0, 0.073, z, 1.751, 1.164, 3, 1, IVORY)
        self.angles.pop()

    def generate(self):
        if self.number in ("2853", "2865"):
            self.star()
        elif self.number == "2905":
            self.flats()
        elif self.number == "3006":
            self.court()
        else:
            self.west()


def build(m, key, spec=None):
    obj = Plot(surveyed()[key], REGISTER[key] if spec is None else spec)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
