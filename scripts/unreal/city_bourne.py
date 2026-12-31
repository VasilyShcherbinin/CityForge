"""Bourne Road. Shared-hip pairs and the stepped Brookside Court frontage."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_garnock import Villa
from city_stmary import (
    CLAY,
    DARK,
    FRAME,
    IVORY,
    SLATE,
    TILES,
    WHITE,
)
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/bourne.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
EARTH = (163, 91, 59)
GREY = (129, 131, 132)
TEAL = (42, 92, 72)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    def hood(self, x, w, z):
        a, b = x - w / 2, x + w / 2
        self.box(x, -0.831, z - 0.094, w, 0.153, 0.137, FRAME, "paint")
        self.poly(
            [
                (a, -0.906, z),
                (b, -0.906, z),
                (b, 0.012, z + 0.564),
                (a, 0.012, z + 0.564),
            ],
            TILES,
            "tile",
        )
        for p in (a, b):
            self.poly(
                [(p, -0.906, z), (p, 0.012, z + 0.564), (p, 0.012, z)], FRAME, "paint"
            )

    def pair(self):
        w = self.width
        b = self.base
        first = self.number == "22842"
        for s in (-1, 1):
            x = s * w * 0.266
            self.box(
                s * w * 0.249,
                -0.023,
                -0.649,
                w * 0.498,
                0.081,
                self.eave + 0.579,
                IVORY if s < 0 else WHITE,
                "paint",
            )
            self.box(x, -0.234, -0.672, 2.371, 0.516, b + 1.317, CLAY, "brick")
            self.box(x, -0.212, b + 0.613, 2.329, 0.431, 1.554, FRAME, "paint")
            opening(self, x, 0.457, b + 0.681, 2.21, 1.344, 3, 1, FRAME)
            opening(self, x, 0.104, b + 3.394, 1.894, 1.122, 3, 1, FRAME)
            for y, z in ((-0.53, b + 1.735), (-0.169, b + 4.216)):
                self.box(x, y, z, 0.628, 0.052, 0.044, FRAME, "paint")
            self.door_leaf(0.691 * s, b, WHITE, (s > 0) == first)
            left = s < 0 and first
            span = w * 0.5 - (0.383 if left else 1.289)
            cx = s * (w * 0.5 - 0.218 - span * 0.5)
            self.box(cx, -1.798, -1.102, span, 0.202, b + 2.123, EARTH, "brick")
            self.box(cx, -1.798, b + 0.923, span + 0.033, 0.226, 0.049, DARK, "paint")
            if left:
                self.box(
                    cx, -1.91, b + 0.287, span - 0.298, 0.067, 0.371, IVORY, "paint"
                )
                for p in np.linspace(cx - span * 0.417, cx + span * 0.417, 12):
                    for d in (-0.064, 0.064):
                        for k in (0.398, 0.536):
                            self.box(
                                p + d, -1.947, b + k, 0.092, 0.034, 0.106, DARK, "paint"
                            )
        self.rail(0.715, 1.796, b - 0.142, 1.021, 0.946)
        self.box(
            0,
            -0.446,
            -0.328,
            0.202,
            0.933,
            b + 3.247,
            EARTH if first else WHITE,
            "brick" if first else "paint",
        )
        self.hood(0, w - 0.621, b + 2.216)
        if not first:
            self.box(
                w * 0.5 + 0.467,
                0.296,
                -0.601,
                0.908,
                0.101,
                2.426,
                (106, 85, 63),
                "paint",
            )
            for i in range(7):
                self.box(
                    w * 0.5 + 0.088 + i * 0.122,
                    0.231,
                    -0.421,
                    0.023,
                    0.032,
                    2.198,
                    DARK,
                    "paint",
                )

    def dormer(self, x, z, depth):
        self.box(x, depth * 0.5, z - 0.221, 1.497, depth + 0.132, 1.662, WHITE, "paint")
        self.poly(
            [
                (x - 0.769, -0.092, z + 1.409),
                (x + 0.769, -0.092, z + 1.409),
                (x, -0.092, z + 2.082),
            ],
            WHITE,
            "paint",
        )
        for i in (-1, 1):
            self.poly(
                [
                    (x, -0.171, z + 2.122),
                    (x + i * 0.918, -0.171, z + 1.328),
                    (x + i * 0.918, depth, z + 1.328),
                    (x, depth, z + 2.122),
                ],
                SLATE,
                "tile",
            )
        opening(self, x, 0.113, z + 0.055, 1.186, 1.201, 2, 1, WHITE)

    def court(self):
        main = self.shape.intersection(sh.box(-6.694, -1, 9, 18))
        self.body(main, 7.292)
        prism(self, main, 7.213, 9.218, self.wall, "brick", 1, 6.637, 0.283, SLATE)
        prism(
            self,
            self.shape.difference(main),
            -1.493,
            6.219,
            self.wall,
            "brick",
            1,
            6.335,
            0.518,
            SLATE,
        )
        b = self.base
        self.box(2.859, -0.053, b + 2.714, 4.531, 0.141, 4.172, IVORY, "paint")
        for x in (-4.964, -2.247, 1.634, 4.019):
            self.dormer(x, 6.998, 3.924)
            for z in (b + 0.628, b + 3.581):
                balcony = x in (-2.247, 4.019)
                opening(
                    self,
                    x,
                    0.135,
                    z - 0.419 * balcony,
                    1.197,
                    1.981 if balcony else 1.351,
                    2,
                    1,
                    FRAME,
                )
                if balcony:
                    self.rail(x, 0.338, z - 0.413, 1.341, 0.882)
        for x in (-6.251, -0.281, 6.121):
            self.box(x, -0.202, -0.375, 0.098, 0.126, 7.673, DARK, "paint")
        self.rail(0, 0.94, b - 0.183, 12.334, 0.988)
        self.run(7)
        self.box(1.447, -0.327, -1.053, 2.931, 0.778, 5.367, EARTH, "brick")
        self.box(1.447, -0.338, 2.447, 2.968, 0.823, 1.951, IVORY, "paint")
        opening(self, 1.447, 0.805, 2.831, 2.279, 1.104, 3, 1, FRAME)
        self.door_leaf(-0.811, b, FRAME, True)
        opening(self, -2.146, 0.156, b + 0.721, 1.341, 1.282, 2, 1, FRAME)
        for x in (-2.28, 1.212):
            self.dormer(x, 3.615 if x < 0 else 4.392, 2.441)
        self.angles.pop()

    def generate(self):
        if self.style == "court":
            return self.court()
        main = self.shape
        if self.cut and self.number == "93962":
            court = self.shape.intersection(sh.box(0.489, 6.697, 9, 16))
            self.paving(court)
            main = main.difference(court)
            annex = main.intersection(sh.box(-10, self.cut, 6, 19))
            self.body(annex, self.back)
            main = main.difference(annex)
        elif self.cut:
            main = main.intersection(sh.box(-32, -4, 32, self.cut))
            self.body(self.shape.difference(main), self.back)
        if self.number == "93962":
            # Low side strip along the boundary to No. 11 with open ground behind.
            flank = main.intersection(sh.box(1.313, -1, 8, 10))
            self.body(flank, 2.453)
            main = main.difference(flank)
            self.door_leaf(2.21, self.base, FRAME, True)
            for i in (0, 1):
                for x in (-2.117, 0.131):
                    opening(
                        self,
                        x,
                        0.104,
                        self.base + 0.736 + 2.594 * i,
                        1.498,
                        1.239,
                        2,
                        1,
                        FRAME,
                    )
            prism(
                self,
                main,
                -1.416,
                self.high,
                self.wall,
                self.role,
                1,
                self.peak,
                self.pitch,
                TILES,
            )
            return
        if self.style == "pair":
            Villa.hip(self, main, self.eave, self.high, WHITE, "paint", TILES)
            return self.pair()
        prism(
            self,
            main,
            -1.419,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            TILES,
        )
        for edge in [11, 13] if self.style == "block" else [self.edge]:
            w = self.run(edge)
            self.door_leaf(-w / 2 + 0.736, self.base, FRAME, True)
            for i in range(self.count):
                x = w * ((i + 0.5) / self.count - 0.5)
                for j in range(3 if self.style == "block" else 2):
                    if j or i:
                        opening(
                            self,
                            x,
                            0.118,
                            self.base + 0.624 + j * 2.676,
                            min(1.591, w / self.count - 0.487),
                            1.284,
                            2,
                            1,
                            FRAME,
                        )
            self.hood(0.0, w - 0.299, self.base + 2.166)
            self.angles.pop()


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
