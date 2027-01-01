"""Stone classrooms of the converted Old School on Peartree Road."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import (
    BRICK,
    IVORY,
    SLATE,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/oldschool.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RUBBLE = (153, 148, 132)
CORN = (184, 162, 125)
SOOT = (93, 92, 86)
IRON = (54, 57, 54)
DARK_OAK = (87, 51, 39)
PICK = (103, 110, 91)


class Plot(Terrace):
    def mullion(self, x, d, z, width, height, n=4):
        opening(self, x, d, z, width, height, n, 3, CORN)
        for u in np.linspace(x - width * 0.5, x + width * 0.5, n + 1):
            self.box(
                u, -d - 0.118, z - 0.057, 0.088, 0.124, height + 0.158, CORN, "stone"
            )
        self.box(
            x,
            -d - 0.125,
            z + height * 0.716,
            width + 0.116,
            0.129,
            0.112,
            CORN,
            "stone",
        )
        for u in (z - 0.147, z + height + 0.088):
            self.box(x, -d - 0.092, u, width + 0.294, 0.241, 0.097, CORN, "stone")

    def verge(self, x, y, height, radius, drop):
        for dx in (-radius, radius):
            beam(self, (x, y, height), (x + dx, y, height - drop), 0.092, CORN, 5)

    def stack(self, x, y, z, h):
        self.box(x, y, z, 0.733, 0.972, h, RUBBLE, "stone")
        self.box(x, y, z + h - 0.164, 0.898, 1.138, 0.217, SOOT, "stone")
        self.box(x, y, z + h - 0.402, 0.814, 1.066, 0.109, CORN, "stone")

    def ironwork(self, a, b, opening_x=0):
        for l, r in ((a, opening_x - 0.817), (opening_x + 0.824, b)):
            if r - l < 0.2:
                continue
            for t in (0.28, 1.378):
                self.box((l + r) / 2, -0.718, t, r - l, 0.033, 0.037, IRON, "paint")
            for x in np.linspace(l, r, int((r - l) * 6.22) + 1):
                z = self.surface(x, -0.715)
                self.box(
                    x,
                    -0.716,
                    z - 0.135,
                    0.026,
                    0.029,
                    max(0.41, 1.768 - z),
                    IRON,
                    "paint",
                )
            for x in (l, r):
                self.box(x, -0.719, -0.658, 0.105, 0.113, 2.416, IRON, "paint")

    def chapel(self):
        # Long gable roof and the perpendicular projection on the Peartree face.
        body = self.shape.intersection(sh.box(-14, 1.106, 11, 9))
        prism(
            self,
            body,
            -1.641,
            self.high,
            RUBBLE,
            "stone",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        transept = self.shape.intersection(sh.box(-3.472, -1, 3.472, 8.057))
        prism(self, transept, -1.639, 8.027, RUBBLE, "stone", 0, -0.104, 1.037, SLATE)
        self.mullion(-0.088, 0.046, 1.644, 2.408, 2.788)
        opening(self, -0.069, 0.052, 5.722, 0.461, 0.84, 1, 1, CORN)
        self.verge(-0.104, -0.016, 8.064, 3.486, 3.631)
        for x in (-0.508, 0.299):
            self.box(x, 0.129, 7.376, 0.186, 0.447, 1.465, CORN, "stone")
        self.box(-0.104, 0.132, 7.924, 0.996, 0.457, 0.439, CORN, "stone")
        self.verge(-0.104, 0.079, 9.332, 0.548, 0.659)
        self.mullion(-5.465, -1.043, 1.667, 2.172, 1.986, 3)
        self.stack(-7.67, 1.21, 3.452, 3.987)
        self.stack(2.884, 4.575, 6.419, 2.549)
        # The small lancet over the right entry rises into a dormer.
        prism(
            self,
            sh.box(3.761, 1.179, 5.88, 3.571),
            3.722,
            6.303,
            RUBBLE,
            "stone",
            0,
            4.831,
            1.041,
            SLATE,
        )
        opening(self, 4.813, -1.122, 4.225, 1.012, 1.048, 2, 1, CORN)
        self.verge(4.831, 1.124, 6.315, 1.099, 1.142)
        self.door(5.451, 1.227, 2.77, DARK_OAK, -1.333, z=0.42)
        self.mullion(8.388, -1.334, 1.691, 1.572, 1.518, 3)
        self.poly(
            [
                (3.499, 0.129, 3.016),
                (7.412, 0.129, 3.016),
                (7.412, 1.438, 3.742),
                (3.499, 1.438, 3.742),
            ],
            SLATE,
            "tile",
        )
        self.box(5.457, 0.148, 2.891, 3.946, 0.137, 0.162, CORN, "paint")
        for x in (3.603, 5.457, 7.321):
            self.box(x, 0.132, -0.321, 0.123, 0.124, 3.346, CORN, "paint")
            for s in (-1, 1):
                beam(
                    self,
                    (x, 0.133, 2.408),
                    (x + 0.506 * s, 0.133, 2.932),
                    0.057,
                    CORN,
                    5,
                )
        prism(
            self,
            sh.box(-11.833, -0.074, -9.018, 1.169),
            -0.935,
            4.194,
            RUBBLE,
            "stone",
            0,
            -10.422,
            1.066,
            SLATE,
        )
        self.door(-10.439, 1.136, 2.583, DARK_OAK, 0.131, z=0.419)
        self.verge(-10.422, -0.146, 4.207, 1.456, 1.54)
        self.run(0)
        self.mullion(-0.336, 0.076, 4.247, 1.211, 1.265, 2)
        self.box(-0.339, -0.267, -0.688, 2.751, 0.646, 4.449, RUBBLE, "stone")
        self.mullion(-0.339, 0.623, 1.311, 2.249, 1.904, 4)
        self.angles.pop()
        self.ironwork(-12.156, 9.413, 5.451)
        self.yard(4.577, 6.315, -0.761, 1.322)

    def north(self):
        # The grass strip beyond the Seaward Road end is below the masonry
        # and clear of the high slope. Keep the surveyed private plot mask.
        west = self.shape.intersection(sh.box(-12, -1, 4.237, 7.912))
        body = self.shape.intersection(sh.box(-0.827, 0.119, 6.268, 11))
        annex = self.shape.intersection(sh.box(4.239, -0.01, 12, 3.36))
        rear = self.shape.intersection(sh.box(4.242, 3.339, 12, 9.159))
        prism(
            self,
            west,
            -1.841,
            self.high,
            RUBBLE,
            "stone",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(self, body, -1.744, 8.752, RUBBLE, "stone", 0, 2.036, 1.018, SLATE)
        prism(self, annex, -1.738, 6.294, RUBBLE, "stone", 1, 1.734, 1.091, SLATE)
        prism(self, rear, -1.762, 7.971, RUBBLE, "stone", 1, 6.126, 1.163, SLATE)
        self.yard(-10.953, -0.816, 7.893, 9.75, PICK)
        self.run(6)
        self.mullion(1.047, 0.066, 1.483, 2.861, 3.693)
        opening(self, 1.047, 0.095, 6.691, 0.308, 0.782, 1, 1, CORN)
        self.verge(1.047, -0.083, 9.189, 3.967, 4.423)
        self.angles.pop()
        self.mullion(-8.468, 0.044, 2.082, 2.458, 2.041, 3)
        self.mullion(-3.322, 0.046, 1.861, 2.351, 2.392, 3)
        self.mullion(2.057, 0.053, 1.721, 2.518, 2.941, 4)
        self.verge(2.037, -0.17, 8.785, 3.299, 3.376)
        self.stack(-6.14, 0.101, 3.054, 4.89)
        self.box(-6.137, 0.021, -0.751, 1.084, 0.851, 4.013, RUBBLE, "stone")
        self.stack(2.038, 4.981, 7.848, 2.559)
        self.mullion(7.897, 0.063, 1.783, 2.261, 2.054, 3)
        self.ironwork(-10.678, 10.723, 9.707)
        self.box(-10.633, -0.699, -0.422, 0.31, 0.294, 2.605, BRICK, "brick")
        self.box(-10.632, -0.694, 2.144, 0.409, 0.365, 0.144, IRON, "paint")
        # Street plate is on the perpendicular gate line.
        self.run(6)
        logo(self, "SEAWARD ROAD", 3.711, 0.347, 1.182, 1.646, 0.233, IRON, IVORY)
        for x in (3.063, 4.362):
            self.box(x, -0.269, -0.543, 0.069, 0.082, 1.729, IRON, "paint")
        self.angles.pop()

    def generate(self):
        if self.style == "bell":
            self.chapel()
        else:
            self.north()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
