"""Two Woolston housing groups on bent and stepped plans."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, TILE, WHITE
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/dockhomes.json").read_bytes())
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


class Plot(Base):
    def foundry_arc(self):
        # Corresponding east and west vertices follow the eight-address curve.
        # Maintain a continuous, gradually rising ridge over all four pairs.
        q = self.q
        levels = [4.976, 5.042, 5.199, 5.294, 5.426]
        ends = [8.078, 8.148, 8.31, 8.424, 8.561]
        ridges = [0.529 * q[i] + 0.471 * q[9 - i] for i in range(5)]
        for i in range(4):
            a, b, c, d = q[i], q[i + 1], q[8 - i], q[9 - i]
            h0, h1 = levels[i : i + 2]
            p, r = ridges[i : i + 2]
            u, v = ends[i : i + 2]
            for x, y, h, j in ((a, b, h0, h1), (c, d, h1, h0)):
                self.poly(
                    [(*x, -1.527), (*y, -1.527), (*y, j), (*x, h)], BRICK, "brick"
                )
            for pts in [
                [(*a, h0), (*b, h1), (*r, v), (*p, u)],
                [(*p, u), (*r, v), (*c, h1), (*d, h0)],
            ]:
                self.poly(pts, SLATE, "tile")
            beam(self, (*p, u + 0.037), (*r, v + 0.037), 0.074, DARKGREY, 6)
            for edge in (i, 8 - i):
                self.run(edge)
                front = edge >= 5
                span = np.linalg.norm(q[edge + 1] - q[edge])
                z = (h0 + h1) * 0.5 - 4.956
                for hand in (-1, 1):
                    x = hand * span * 0.316
                    opening(self, x, 0.079, z + 0.712, 1.568, 1.497, 2, 1, IRON)
                    opening(self, x, 0.079, z + 3.221, 1.309, 1.406, 2, 1, IRON)
                    ent = hand * span * 0.107
                    opening(self, ent, 0.079, z + 3.434, 0.599, 1.129, 1, 1, IRON)
                    if front:
                        self.door(ent, 0.977, z + 2.277, NAVY, boards=False)
                        opening(self, ent, 0.187, z + 1.246, 0.487, 0.753, 1, 1, IRON)
                        self.box(
                            ent, -0.461, z + 2.376, 1.719, 1.012, 0.167, IRON, "paint"
                        )
                        self.box(
                            ent, -0.458, z + 2.315, 1.683, 0.957, 0.069, IVORY, "paint"
                        )
                    else:
                        opening(self, ent, 0.079, z + 0.146, 1.305, 2.115, 2, 1, IRON)
                self.pipe(-span * 0.46, -0.099, h0 - 0.074)
                self.box(
                    0, -0.055, h0 - 0.117, span + 0.026, 0.171, 0.103, DARKGREY, "paint"
                )
                self.angles.pop()
        for i, j, idx in [(0, 9, 0), (5, 4, 4)]:
            a, b = q[j], q[i]
            h = levels[idx]
            self.poly([(*a, -1.483), (*b, -1.483), (*b, h), (*a, h)], BRICK, "brick")
            self.poly([(*a, h), (*b, h), (*ridges[idx], ends[idx])], BRICK, "brick")

    def hip(self, corners, bottom, top, col=TILE):
        center = np.mean(corners, axis=0)
        peak = (*center, top)
        for a, b in pairwise([*corners, corners[0]]):
            self.poly([(*a, bottom), (*b, bottom), peak], col, "tile")
            beam(self, (*a, bottom), peak, 0.057, DARKGREY, 6)

    def jack(self):
        q = self.q
        brown = (160, 108, 68)
        knee = np.array([4.492, 10.063])
        prism(
            self,
            sh.Polygon([q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[11], q[12]]),
            -1.51,
            8.445,
            brown,
            "brick",
            roof=None,
        )
        self.hip([q[0], q[1], knee, q[12]], 8.445, 10.764)
        self.hip([q[2], q[3], q[5], knee], 8.445, 10.935)
        prism(
            self,
            sh.Polygon([q[6], q[7], q[8], q[9], q[10], q[11]]),
            -1.61,
            5.816,
            brown,
            "brick",
            roof=None,
        )
        self.hip([q[11], q[8], q[9], q[10]], 5.816, 7.829)
        for i in (0, 2, 3, 5, 8, 9, 10, 11, 12):
            self.run(i)
            w = np.linalg.norm(q[i + 1] - q[i])
            levels = 2 if 8 <= i <= 10 else 3
            top = 5.816 if levels == 2 else 8.445
            self.box(0, -0.056, top - 0.146, w + 0.043, 0.201, 0.151, IVORY, "paint")
            self.box(0, -0.145, top - 0.052, w + 0.073, 0.123, 0.099, DARK, "paint")
            self.pipe(w * 0.472, -0.094, top - 0.069)
            for j in range(levels):
                z = 0.794 + 2.687 * j
                for x in [0] if w < 5.9 else [-w * 0.293, w * 0.24]:
                    if i == 2 and j == 0 and x < 0:
                        continue
                    opening(
                        self,
                        x,
                        0.081,
                        z,
                        1.583 if i in (9, 11) else 1.312,
                        1.248,
                        3,
                        2,
                        WHITE,
                    )
                    self.box(
                        x,
                        -0.083,
                        z - 0.088,
                        1.64,
                        0.131,
                        0.092,
                        (159, 118, 86),
                        "stone",
                    )
            if i in (0, 9, 12):
                self.door(0, 0.965, 2.163, (78, 52, 46))
                self.box(0, -0.314, 2.255, 1.477, 0.653, 0.187, DARKGREY, "paint")
            self.angles.pop()

    def generate(self):
        if self.number == "1775":
            self.jack()
        else:
            self.foundry_arc()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
