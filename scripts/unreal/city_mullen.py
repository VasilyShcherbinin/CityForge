"""Brook Cottage and the adjoining estate at Mullen Close, Peartree."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_shamrock import Plot as Terrace
from city_swiftplots import (
    BRICK,
    DARKGREY,
    FRAME,
    IVORY,
    PALE,
    SLATE,
    WHITE,
    WOOD,
)
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/mullen.json").read_bytes())
REGISTER_BY_PLOT = {v["plot"]: v for v in REGISTER.values()}
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


OAK = (162, 131, 98)
STONE = (209, 188, 161)
CLAY = (159, 92, 67)
IRON = (45, 50, 53)
GLASS = (95, 115, 123)


class Plot(Terrace):
    def cottage(self):
        # Two roof axes. Extend the rear slope into the main one, trimming the
        # exposed return at the line where the two roof planes intersect.
        split = self.q[5, 1]
        main = self.shape.intersection(sh.box(-7, -1, 7, split))
        wing = self.shape.intersection(sh.box(0.137, split, 7, 11))
        prism(
            self,
            main,
            -1.53,
            self.high,
            BRICK,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(self, wing, -1.532, 6.812, BRICK, "brick", 0, 2.413, 0.727, SLATE)

        def valley(x):
            return self.peak + (self.high - 6.812 + abs(x - 2.413) * 0.727) / self.pitch

        for x in (0.142, 4.94):
            y = valley(x)
            pts = [
                (x, y, 6.812 - abs(x - 2.413) * 0.727),
                (2.413, valley(2.413), 6.812),
                (2.413, split + 0.007, 6.812),
                (x, split + 0.007, 6.812 - abs(x - 2.413) * 0.727),
            ]
            self.poly(pts if x < 2.413 else pts[::-1], SLATE, "tile")
            beam(self, pts[0], pts[1], 0.051, DARKGREY, 5)
            beam(self, (x, 9.071, pts[0][-1]), (2.413, 9.071, 6.812), 0.095, IVORY, 6)
        for x in (-4.999, 4.998):
            for y in (-0.091, 6.505):
                beam(
                    self,
                    (x, y, self.high - abs(y - self.peak) * self.pitch),
                    (x, self.peak, self.high),
                    0.09,
                    IVORY,
                    6,
                )
            self.box(x * 0.971, -0.051, -0.351, 0.088, 0.114, 5.276, IRON, "paint")
        self.box(0, -0.053, 4.839, 10.157, 0.198, 0.123, IRON, "paint")
        beam(
            self,
            (-5.063, self.peak, self.high),
            (5.058, self.peak, self.high),
            0.093,
            CLAY,
            6,
        )
        self.box(-4.634, 3.133, 6.316, 0.68, 1.013, 2.141, BRICK, "brick")
        self.box(-4.634, 3.133, 8.247, 0.841, 1.114, 0.185, STONE, "stone")
        for y in (2.912, 3.38):
            beam(self, (-4.634, y, 8.401), (-4.634, y, 8.787), 0.178, CLAY, 8)

        # Pale lintels, tall ground lights, a single narrow sash over the entry.
        def sash(x, z, w, h, d=0.045, panes=2):
            opening(self, x, d, z, w, h, panes, 2, WHITE)
            self.box(
                x, -d - 0.043, z + h + 0.032, w + 0.194, 0.18, 0.134, STONE, "stone"
            )
            self.box(x, -d - 0.051, z - 0.134, w + 0.227, 0.204, 0.112, STONE, "stone")

        for x, w in ((-3.157, 1.143), (-0.684, 0.578), (2.427, 1.428)):
            sash(x, 3.303, w, 1.296, panes=1 if w < 1 else 2)
            if w > 1:
                sash(x, 0.524, w, 1.752)
        self.run(2)
        sash(1.562, 1.139, 0.876, 0.965)
        sash(1.292, 3.422, 0.593, 1.119, panes=1)
        self.angles.pop()
        self.run(4)
        sash(0.132, 3.254, 1.191, 1.247)
        self.angles.pop()
        self.angles.append((np.pi, 0, 6.49))
        sash(3.317, 3.219, 1.272, 1.338)
        sash(3.317, 0.211, 1.432, 1.985)
        sash(0.624, 3.281, 0.485, 1.194, panes=1)
        self.angles.pop()
        self.porch()
        self.conservatory()
        # Gate opening remains clear across the paved drive.
        for z in (0.536, 1.122):
            self.box(-1.102, -2.507, z, 7.198, 0.044, 0.051, IRON, "paint")
        for x in np.linspace(-4.689, 2.482, 51):
            self.box(x, -2.51, 0.369, 0.022, 0.024, 0.872, IRON, "paint")
        self.box(-1.104, -2.504, -0.28, 7.211, 0.133, 0.816, BRICK, "brick")
        self.box(2.475, -2.504, -0.348, 0.309, 0.321, 1.817, BRICK, "brick")
        self.box(2.479, -2.504, 1.462, 0.368, 0.372, 0.074, STONE, "stone")
        self.yard(2.689, 4.859, -2.667, -0.074)
        self.yard(-4.733, 2.423, -2.43, -1.557, (92, 115, 67))

    def porch(self):
        centre = -0.684
        self.door(centre, 0.916, 2.329, (90, 63, 42))
        self.box(centre, -0.664, -0.297, 1.665, 1.375, 0.693, STONE, "stone")
        top = (centre, -1.343, 3.171)
        for dx in (-0.96, 0.96):
            x = centre + dx
            q = [
                (x, -1.348, 2.342),
                (centre, -1.348, 3.219),
                (centre, 0.024, 3.219),
                (x, 0.024, 2.342),
            ]
            self.poly(q if dx < 0 else q[::-1], SLATE, "tile")
            beam(self, (x, -1.344, 2.321), top, 0.074, OAK, 6)
            beam(
                self,
                (centre, -1.345, 2.524),
                (centre + dx * 0.44, -1.345, 2.761),
                0.052,
                OAK,
                6,
            )
            self.box(
                centre + dx * 0.764, -1.249, 0.287, 0.098, 0.117, 2.177, OAK, "paint"
            )
            self.box(
                centre + dx * 0.759, -0.648, 2.336, 0.116, 1.364, 0.132, OAK, "paint"
            )
        self.box(centre, -1.277, 2.331, 1.61, 0.136, 0.145, OAK, "paint")
        self.box(centre, -1.328, 2.432, 0.104, 0.111, 0.697, OAK, "paint")

    def conservatory(self):
        self.box(-0.792, 7.588, -0.496, 1.883, 2.237, 1.354, BRICK, "brick")
        self.box(-1.735, 7.602, 0.856, 0.058, 2.226, 1.323, GLASS, "glass")
        self.box(-0.777, 8.711, 0.172, 1.907, 0.066, 2.048, GLASS, "glass")
        self.poly(
            [
                (-1.782, 6.463, 2.242),
                (0.177, 6.463, 2.911),
                (0.177, 8.748, 2.911),
                (-1.782, 8.748, 2.242),
            ],
            GLASS,
            "glass",
        )
        self.poly(
            [(-1.743, 8.721, 2.203), (0.148, 8.721, 2.878), (0.148, 8.721, 2.204)],
            GLASS,
            "glass",
        )
        for y in np.linspace(6.479, 8.73, 5):
            beam(self, (-1.769, y, 2.237), (0.18, y, 2.915), 0.034, IRON, 4)
            self.box(-1.755, y, 0.777, 0.073, 0.055, 1.49, IRON, "paint")
        for x in np.linspace(-1.748, 0.118, 5):
            self.box(x, 8.749, 0.128, 0.057, 0.059, 2.132, IRON, "paint")
        self.box(-0.803, 8.741, 2.157, 1.947, 0.094, 0.092, IRON, "paint")
        self.box(-1.762, 7.609, 2.162, 0.1, 2.293, 0.101, IRON, "paint")
        for y in np.arange(9.11, 10.372, 0.165):
            self.box(-1.356, y, -0.169, 4.16, 0.157, 0.543, WOOD, "paint")
        self.yard(-4.486, -1.857, 6.515, 8.943)

    def canopy(self, survey, bays):
        # The low return strip continues between the stair entrances.
        reach, top = survey["reach_m"], survey["relative_top_m"]
        span = self.width - 0.48
        self.box(0, -reach / 2, top - 0.142, span, reach + 0.038, 0.111, IVORY, "paint")
        self.box(
            0,
            -reach / 2,
            top - 0.036,
            span + 0.037,
            reach + 0.052,
            0.036,
            IRON,
            "paint",
        )
        self.box(
            0, -reach - 0.028, top - 0.063, span + 0.043, 0.039, 0.055, FRAME, "paint"
        )
        for i in range(bays):
            x = (i + 0.5 - bays * 0.5) * self.width / bays
            for dx in (-0.72, 0.72):
                beam(
                    self,
                    (x + dx, 0.012, top - 0.43),
                    (x + dx, -reach * 0.7, top - 0.121),
                    0.042,
                    IRON,
                    5,
                )

    def flats(self):
        brick = (146, 123, 101) if self.number == "2982" else (129, 102, 87)
        prism(
            self,
            self.shape,
            -1.56,
            self.high,
            brick,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        bays = 5 if self.number == "3094" else 3
        step = self.width / bays
        for end in (3, 1):
            self.run(end)
            y = 0 if end == 3 else self.q[1, 1]
            eave = self.high - abs(y - self.peak) * self.pitch
            self.box(
                0,
                -0.054,
                eave - 0.113,
                self.width + 0.118,
                0.223,
                0.163,
                WHITE,
                "paint",
            )
            self.box(
                0, -0.141, eave - 0.142, self.width + 0.103, 0.067, 0.078, IRON, "paint"
            )
            for i in range(bays):
                x = (i + 0.5 - bays * 0.5) * step
                if self.number != "2982":
                    self.box(
                        x,
                        -0.013,
                        2.481,
                        step - 0.129,
                        0.047,
                        eave - 2.596,
                        PALE,
                        "paint",
                    )
                    for z in np.arange(2.671, eave - 0.227, 0.198):
                        self.box(
                            x, -0.039, z, step - 0.14, 0.012, 0.011, FRAME, "paint"
                        )
                for dx in (-2.171, 2.171):
                    opening(self, x + dx, 0.076, 0.919, 1.731, 1.293, 2, 1, WHITE)
                    opening(self, x + dx, 0.086, 3.171, 1.727, 1.361, 2, 2, WHITE)
                if end == 3:
                    self.door(x, 0.951, 2.134, (64, 81, 92), boards=False, z=-0.062)
                    opening(self, x, 0.214, 0.873, 0.539, 1.079, 1, 1, FRAME)
                    opening(self, x, 0.075, 3.763, 0.982, 0.557, 1, 1, IVORY)
                else:
                    for z in (1.433, 3.797):
                        opening(self, x, 0.083, z, 0.788, 0.556, 1, 1, IVORY)
                self.box(
                    x - step * 0.467,
                    -0.085,
                    -0.533,
                    0.091,
                    0.086,
                    eave + 0.407,
                    IVORY,
                    "paint",
                )
            if end == 3:
                self.canopy(REGISTER_BY_PLOT[self.number]["canopy"], bays)
            self.angles.pop()
        for i in range(bays):
            x = (i + 0.5 - bays * 0.5) * step
            self.yard(x - 0.803, x + 0.814, -1.64, -0.108)

    def generate(self):
        if self.style == "flats":
            self.flats()
        elif self.style == "garages":
            self.garages()
        elif self.style == "cottage":
            self.cottage()
        elif self.style == "one":
            self.small_mass()
            self.door(0, 2.576, 2.298, (147, 134, 117))
        elif self.style == "shed":
            self.small_mass()
            self.door(0.306, 0.861, 1.928, DARKGREY)
        else:
            self.small_mass()
            self.door(-1.022, 0.922, 2.032, WOOD)
            opening(self, 1.296, 0.05, 1.256, 0.998, 0.748, 2, 1, WHITE)


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
