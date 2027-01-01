"""Northam Road petrol station. ENU coordinates in metres."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from city_stmary import BLACK, DARK, IVORY, WHITE
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/northam_esso.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


from precinct_north import logo

RED = (176, 36, 39)
BLUE = (33, 56, 96)
GREEN = (59, 106, 67)
GREY = (107, 108, 105)
ISLANDS = tuple((x, y) for x in (-5.694, 1.264) for y in (-17.742, -11.614, -4.812))
SIGN = (8.43, -2.153)


class Plot(Terrace):
    def pump(self, x, y):
        h = self.surface(x, y)
        # A common post and dispenser sit on a concrete kerb. The two rows
        # stay outside the mapped service lane through the forecourt.
        self.box(x, y, h - 0.163, 1.151, 2.197, 0.328, GREY, "stone")
        self.box(x, y + 0.384, h, 0.283, 0.322, 4.788 - h, IVORY, "paint")
        self.box(x, y - 0.207, h + 0.116, 0.674, 1.027, 1.851, WHITE, "paint")
        self.box(x, y - 0.207, h + 0.161, 0.807, 1.083, 0.812, BLUE, "paint")
        self.box(x, y - 0.207, h + 1.209, 0.726, 0.777, 0.488, BLACK, "paint")
        self.box(x, y - 0.207, h + 1.311, 0.764, 0.533, 0.284, (137, 154, 156), "glass")
        for j in (-1, 1):
            self.box(
                x + j * 0.294, y - 0.776, h + 0.433, 0.055, 0.134, 1.569, BLACK, "paint"
            )
            self.box(
                x + j * 0.294, y - 0.867, h + 1.081, 0.108, 0.092, 0.388, GREEN, "paint"
            )
        self.box(x, y - 0.103, h + 2.517, 1.233, 1.481, 0.211, RED, "paint")
        self.box(x, y - 0.248, h + 1.914, 0.124, 0.123, 0.641, DARK, "paint")

    def marquee(self):
        # EA returns show a flat canopy from local y=-22.3 to the shop eave.
        self.box(-0.107, -11.328, 4.474, 15.472, 22.101, 0.511, IVORY, "paint")
        for x in (-7.851, 7.641):
            self.box(x, -11.328, 4.637, 0.086, 22.142, 0.361, RED, "paint")
            self.box(x, -11.328, 4.997, 0.122, 22.148, 0.045, GREY, "paint")
        self.box(-1.581, -22.419, 4.637, 12.585, 0.088, 0.363, RED, "paint")
        logo(self, "ESSO", 6.126, 22.511, 4.743, 2.834, 0.525, RED, WHITE)
        self.angles.append((np.pi / 2, 7.642, -11.328))
        logo(self, "ESSO", -8.932, 0.157, 4.744, 3.051, 0.633, RED, WHITE)
        self.angles.pop()
        for x, y in ISLANDS:
            self.pump(x, y)
        for x in (-2.754, 4.817):
            for y in (-3.571, -7.725, -11.725, -15.725, -19.712):
                self.box(x, y, 4.439, 0.459, 0.647, 0.041, WHITE, "paint")

    def totem(self):
        x, y = SIGN
        z = self.surface(x, y)
        self.angles.append((np.pi / 2, x, y))
        self.box(0, 0, z - 0.266, 0.477, 0.296, 5.201, GREY, "paint")
        self.box(0, 0, z + 1.345, 1.414, 0.231, 3.844, BLUE, "paint")
        for side in (0, np.pi):
            self.angles.append((side, 0, 0))
            logo(self, "ESSO", 0, 0.229, z + 4.738, 1.396, 0.803, RED, WHITE)
            logo(self, "LONDIS", 0, 0.217, z + 2.037, 1.486, 0.441, WHITE, GREEN)
            for h in (2.632, 3.216, 3.796):
                self.box(0, -0.14, z + h - 0.234, 1.288, 0.063, 0.452, DARK, "paint")
            self.angles.pop()
        self.angles.pop()

    def apron(self):
        # The two dispenser rows share one paved apron. The v2 material
        # mask leaves a patch of lawn under the middle islands. Clip the
        # paving against the northern edge of the actual 8 m terrain grid.
        from itertools import pairwise

        def position(x, y):
            north = self.origin[1] + self.u[1] * x + self.v[1] * y
            return (x, y, north)

        def clip(poly):
            out = []
            for a, b in pairwise(poly + poly[:1]):
                if a[2] < 1599.94:
                    out.append(a[:2])
                if (a[2] < 1599.94) != (b[2] < 1599.94):
                    q = (1599.94 - a[2]) / (b[2] - a[2])
                    if 0.0001 < q < 0.9999:
                        out.append((a[0] + q * (b[0] - a[0]), a[1] + q * (b[1] - a[1])))
            return out

        for left, right in pairwise(np.linspace(-9.516, 2.495, 19)):
            for back, front in pairwise(np.linspace(-21.748, -1.196, 32)):
                ring = clip(
                    [
                        position(left, back),
                        position(right, back),
                        position(right, front),
                        position(left, front),
                    ]
                )
                if len(ring) < 3:
                    continue
                self.poly(
                    [(x, y, self.surface(x, y) + 0.073) for x, y in ring],
                    (130, 126, 117),
                    "stone",
                )

    def generate(self):
        self.apron()
        prism(
            self,
            self.shape,
            -1.578,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            (93, 85, 77),
        )
        h = self.base
        for x in (-5.462, -2.468, 2.472, 5.469):
            opening(self, x, 0.125, h + 0.306, 2.795, 2.239, 2, 1, DARK)
            self.box(
                x, -0.144, h + 0.454, 2.712, 0.093, 0.484, (143, 151, 118), "paint"
            )
        for x in (-0.463, 0.463):
            opening(self, x, 0.154, h + 0.068, 0.919, 2.549, 1, 1, DARK)
        self.box(0, -0.137, h + 2.692, 15.397, 0.295, 0.924, GREEN, "paint")
        logo(self, "LONDIS", 0, 0.328, h + 3.152, 4.114, 0.825, WHITE, None)
        self.marquee()
        self.totem()


def blockers():
    key = next(iter(KEYS))
    obj = Plot(surveyed()[key], REGISTER[key])
    cells = []
    for x, y in ISLANDS:
        for d in (-0.581, 0, 0.581):
            cells.append((*map(float, obj.origin + x * obj.u + (y + d) * obj.v), 0.727))
    cells.append((*map(float, obj.origin + SIGN[0] * obj.u + SIGN[1] * obj.v), 0.449))
    return cells


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
