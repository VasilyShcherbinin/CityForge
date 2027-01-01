"""Church Mews on the service court behind 136 Church Road. Heights relative to v2 ground."""

import json
from functools import cache
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, WHITE, WOOD
from city_swiftplots import Plot as Hall
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/churchmews.json").read_bytes())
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

    def light(self, x, y, z, w=1.325, h=1.198):
        opening(self, x, 0.083 - y, z, w, h, 2, 1, WHITE)
        self.box(
            x, y - 0.052, z + h + 0.093, w + 0.201, 0.146, 0.193, (153, 75, 52), "brick"
        )
        for px in np.arange(x - w / 2 - 0.02, x + w / 2 + 0.126, 0.128):
            self.box(
                px,
                y - 0.135,
                z + h + 0.098,
                0.014,
                0.021,
                0.185,
                (181, 116, 93),
                "brick",
            )

    def porch(self, x):
        for s in (-1, 1):
            t = x + s * 0.593
            self.door(t, 0.91, 2.243, IVORY, boards=False)
            for sub in (-0.118, 0.118):
                opening(self, t + sub, 0.221, 1.209, 0.103, 0.716, 1, 1, WHITE)
            self.box(t, -0.211, 0.949, 0.246, 0.038, 0.053, DARKGREY, "paint")
            self.box(t, -0.263, 0.041, 1.101, 0.563, 0.114, (131, 123, 117), "stone")
        for i in range(7):
            self.box(
                x,
                -0.995 + i * 0.153,
                2.401 + i * 0.081,
                3.228,
                0.176,
                0.083,
                SLATE,
                "tile",
            )
        self.box(x, -1.043, 2.352, 3.252, 0.143, 0.133, IRON, "paint")
        for s in (-1, 1):
            beam(
                self,
                (x + s * 1.367, -0.106, 1.754),
                (x + s * 1.367, -0.842, 2.438),
                0.054,
                DARK,
                5,
            )
            self.box(x + s * 1.357, -0.095, 1.713, 0.106, 0.173, 1.198, DARK, "paint")
            self.box(x + s * 1.468, -0.207, 1.912, 0.202, 0.188, 0.311, IVORY, "paint")

    def dormer(self, x, y):
        prism(
            self,
            sh.box(x - 0.982, y, x + 0.982, y + 3.294),
            5.831,
            8.575,
            IVORY,
            "paint",
            0,
            x,
            0.624,
            SLATE,
        )
        opening(self, x, 0.069 - y, 6.358, 1.351, 1.176, 2, 1, WHITE)
        for side in (-1, 1):
            beam(
                self,
                (x, y - 0.113, 8.611),
                (x + side * 1.117, y - 0.113, 7.921),
                0.091,
                WHITE,
                5,
            )
        for i in range(4):
            self.box(
                x,
                y - 0.084,
                7.798 + 0.132 * i,
                1.806 - 0.338 * i,
                0.052,
                0.019,
                (171, 165, 155),
                "paint",
            )

    def south(self):
        # Two offsets in one surveyed parcel, each with a separately
        # measured crest and a pair of dormers over the parking court.
        for a, b, peak, cut in ((-5, 4.494, 4.493, 9.168), (4.494, 15, 5.576, 10.455)):
            main = self.shape.intersection(sh.box(a, -1, b, cut))
            prism(self, main, -1.446, self.high, BRICK, "brick", 1, peak, 0.686, SLATE)
            back = self.shape.intersection(sh.box(a, cut, b, 14))
            prism(self, back, -1.421, 3.089, BRICK, "brick", 1, cut, 0.211, SLATE)
            crest = peak + 0.306
            # Solar panels parallel to the rear slope seen in aerial imagery.
            for x in np.linspace(max(-4.178, a + 0.44), min(13.92, b) - 1.416, 6):
                for y in (crest, crest + 1.745):
                    self.poly(
                        [
                            (xx, yy, self.high - 0.686 * (yy - peak) + 0.046)
                            for xx, yy in (
                                (x, y),
                                (x + 1.157, y),
                                (x + 1.157, y + 1.641),
                                (x, y + 1.641),
                            )
                        ],
                        (47, 57, 71),
                        "glass",
                    )
        for i in (5, 7):
            self.run(i)
            self.porch(0)
            for x in (-3.377, -1.193, 1.193, 3.377):
                self.light(x, 0, 3.639, 1.207, 1.296)
            for s in (-1, 1):
                self.light(s * 2.778, 0, 0.901)
                self.dormer(s * 2.259, 0.635)
                self.pipe(s * 4.491, -0.091, 5.798, IRON)
            self.box(0, -0.142, 5.759, 9.195, 0.274, 0.236, IVORY, "paint")
            self.box(0, -0.319, 5.971, 9.213, 0.146, 0.096, IRON, "paint")
            self.box(0, -0.037, 2.872, 9.131, 0.127, 0.067, (165, 94, 70), "brick")
            self.angles.pop()
        self.run(7)
        logo(self, "CHURCH MEWS", 4.014, 0.121, 2.169, 0.998, 0.288, DARK, WHITE)
        self.angles.pop()
        for x, y in (
            (-4.091, -0.944),
            (-3.621, -0.965),
            (3.871, -0.51),
            (4.107, -1.144),
            (13.298, 0.159),
        ):
            self.bush(x, y, 0.439, 0.872)
        self.yard(-3.387, 3.336, -2.299, -0.05, (158, 139, 123))
        self.yard(5.637, 12.423, -1.931, 0.759, (158, 139, 123))

    def north(self):
        # The lower block has 0.7 m clearance within the mapped envelope
        # for the canopy, entrance thresholds and adjoining access road.
        # Narrow break between north ridges. The medium-height returns
        # behind the gap suggest a gate. This is still a private plot.
        for lo, hi, x in ((-10, -0.791, -4.814), (0.086, 10, 4.467)):
            part = self.shape.intersection(sh.box(lo, 0.738, hi, 7.671))
            prism(
                self,
                part,
                -1.676,
                self.high,
                BRICK,
                "brick",
                1,
                self.peak,
                self.pitch,
                SLATE,
            )
            self.angles.append((0, 0, 0.738))
            self.porch(x)
            for q in (x - 2.547, x + 2.547):
                self.light(q, 0, 0.926)
                self.light(q, 0, 3.446)
            self.light(x, 0, 3.455, 0.966, 1.191)
            self.box(x, -0.103, 5.278, 7.976, 0.235, 0.139, WHITE, "paint")
            self.pipe(x - 3.785, -0.148, 5.317, IRON)
            self.angles.pop()
        self.yard(-0.79, 0.085, 0.047, 7.821)
        self.box(-0.357, 2.762, -0.666, 0.888, 0.139, 2.404, WOOD, "paint")
        self.angles.append((pi, -0.121, 7.671))
        for x in (-6.57, -2.819, 2.561, 6.483):
            self.light(x, 0, 3.531)
            self.light(x, 0, 0.95)
        self.angles.pop()

    def generate(self):
        if self.number == "1065":
            self.south()
        else:
            self.north()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
