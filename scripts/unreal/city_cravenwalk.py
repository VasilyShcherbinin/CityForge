"""Craven Walk garden elevations, North Front common stairs and Jubilee Court.

The broad garden projections face away from the common stairs. Edge indices
follow the original directed OSM rings in the survey report, in metres ENU.
Archive photographs are evidence only. No external texture is required.
"""

import json
import math
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, DARK, HEATH, IVORY, REPORT, SLATE, WHITE, House
from city_manor import shrub
from precinct_north import frame, rod
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/cravenwalk.json").read_bytes())
KEYS = REPLACE = set(STUDY)
MINT = (159, 190, 155)
FOREST = (82, 128, 104)
TIMBER = (115, 81, 65)
IRON = (50, 54, 51)
OAT = (222, 217, 197)
CLAY = (167, 118, 88)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


def outlines():
    return {k: r["outline"][0] for k, r in rows().items()}


# Periphery, entrance recess, central stack, end stack, garden stack,
# corner balcony and return lights. Junction walls are intentionally blank.
FACES = {
    "C3739": {
        1: "two",
        3: "two",
        6: "two",
        7: "deck",
        9: "two",
        11: "deck",
        12: "two",
        15: "two",
        17: "twins",
        19: "two",
        22: "two",
        23: "wing",
        24: "two",
        27: "two",
        28: "end",
        29: "three",
        31: "four",
        32: "stair",
        33: "three",
        34: "end",
    },
    "C3784": {
        0: "end",
        3: "two",
        6: "one",
        7: "deck",
        9: "two",
        11: "deck",
        12: "one",
        15: "two",
        17: "twins",
        19: "one",
        22: "one",
        23: "deck",
        25: "two",
        27: "deck",
        28: "one",
        31: "two",
        33: "twins",
        35: "two",
        38: "one",
        39: "deck",
        41: "two",
        43: "deck",
        44: "one",
        47: "one",
        50: "end",
        51: "three",
        52: "stair",
        53: "four",
        55: "stair",
        57: "four",
        58: "stair",
        59: "one",
        60: "two",
    },
    "C3833": {
        0: "end",
        1: "two",
        2: "two",
        3: "wing",
        4: "two",
        5: "court",
        6: "two",
        7: "wing",
        8: "two",
        9: "two",
        10: "end",
        11: "three",
        12: "four",
        13: "three",
    },
    "C3849": {
        0: "end",
        1: "two",
        4: "two",
        5: "wing",
        6: "two",
        9: "one",
        10: "one",
        11: "end",
        12: "two",
        13: "stair",
        15: "two",
    },
}


class Court(House):
    def __init__(self, row, d):
        self.z = row["ground"]
        self.high = d["ridge"] - self.z
        self.n = d["number"]
        self.frame = WHITE
        self.ring_points = np.asarray(row["outline"][0])
        Site.__init__(self, 0, 0, self.z)

    def glazing(self, x, w, count=3):
        for h in [0.829, 3.479, 6.117]:
            self.light(x, 0.045, h, w, 1.227, count)

    def fence(self, x, d, width, z):
        b = self.box
        for h in [0.168, 1.049]:
            b(x, -d, z + h, width, 0.076, 0.087, TIMBER)
        for t in np.linspace(-width * 0.48, width * 0.48, max(3, round(width / 0.142))):
            b(x + t, -d - 0.049, z - 0.218, 0.116, 0.067, 1.517, TIMBER, "paint")
        for side in [-1, 1]:
            xx = x + side * width * 0.5
            b(xx, -d, z - 0.261, 0.136, 0.141, 1.625, (81, 54, 44))
            for u in np.arange(0.121, d, 0.164):
                b(xx, -u, z - 0.189, 0.068, 0.131, 1.491, TIMBER, "paint")

    def balcony(self, x, w, z):
        b = self.box
        for j in range(3):
            h = 0.072 + j * 2.638
            b(x, -0.058, h, w - 0.351, 0.173, 2.196, (66, 79, 76), "glass")
            for dx in [-0.418, -0.123, 0.411]:
                b(x + dx * (w - 0.193), -0.164, h, 0.067, 0.106, 2.223, WHITE)
            b(x, -0.171, h + 1.803, w - 0.268, 0.115, 0.068, WHITE)
            if not j:
                continue
            b(x, -0.514, h - 0.129, w, 1.13, 0.193, IVORY)
            b(x, -1.024, h - 0.075, w, 0.164, 0.966, MINT, "paint")
            b(x, -1.018, h + 0.873, w + 0.08, 0.212, 0.083, WHITE)
            for side in (-1, 1):
                b(x + side * (w * 0.5 - 0.061), -0.459, h, 0.121, 0.97, 0.864, OAT)
        self.fence(x, 1.846, w, z)

    def entrance(self, x, w, side, z):
        b = self.box
        b(x, -0.079, z - 0.219, w, 0.231, 7.603 - z, (135, 156, 132), "paint")
        b(x, -0.218, z - 0.298, 2.073, 0.139, 2.676 - z, IRON)
        for h in [3.257, 5.922]:
            self.light(x, 0.165, h, w - 0.139, 1.364, 5)
            b(x, -0.195, h - 0.859, w, 0.165, 0.841, FOREST, "paint")
        for s in (-1, 1):
            b(x + s * 0.987, -0.308, z - 0.092, 0.114, 0.124, 2.402 - z, IVORY)
            b(
                x + s * 0.662,
                -0.297,
                z + 0.212,
                0.459,
                0.091,
                1.841,
                (77, 84, 82),
                "glass",
            )
            b(x + s * w * 0.542, -0.146, z - 0.279, 0.219, 0.339, 7.817 - z, IVORY)
        b(x, -0.31, z + 0.046, 0.82, 0.109, 2.034, (55, 79, 66))
        b(x, -0.692, 2.344, w + 0.562, 1.62, 0.183, WHITE)
        b(x, -1.459, 2.493, w + 0.582, 0.112, 0.089, IRON)
        b(x, -0.649, z - 0.516, 2.846, 1.515, 0.547, ASH, "stone")
        b(x - side * (w * 0.5 + 0.674), -0.054, 1.561, 0.562, 0.126, 0.288, DARK)
        b(
            x + side * (w * 0.5 + 1.385),
            -1.063,
            z - 0.38,
            2.421,
            0.729,
            0.633,
            HEATH,
            "brick",
        )
        for j in [-0.762, -0.019, 0.635]:
            shrub(
                self,
                x + side * (w * 0.5 + 1.385) + j,
                1.049,
                z + 0.163,
                0.413,
                0.421 + j * 0.102,
            )

    def verge(self, w, z, rail):
        b = self.box
        d = 3.787 if rail else 3.132
        b(0, -d, z - 0.571, w, 0.217, 0.743, HEATH, "brick")
        b(0, -d, z + 0.162, w, 0.244, 0.059, ASH)
        if rail:
            for x in np.arange(-w / 2 + 0.241, w / 2 - 0.178, 0.469):
                pts = [
                    (x + t * 0.201, -d, z + 0.807 + 0.18 * math.sqrt(max(0, 1 - t * t)))
                    for t in np.linspace(-1, 1, 6)
                ]
                for a, bp in pairwise(pts):
                    rod(self, a, bp, 0.014, IRON, 5)
                for t in (-1, 1):
                    self.pole(x + t * 0.201, -d, 0.014, z + 0.212, z + 0.825, IRON, 5)
            self.box(0, -d, z + 0.64, w, 0.037, 0.042, IRON)
        else:
            for i in range(9):
                shrub(
                    self,
                    (i - 4) * 0.667,
                    0.907,
                    z - 0.169,
                    0.571,
                    1.276 + 0.236 * math.sin(i),
                )

    def draw(self):
        ring = self.ring_points
        prism(
            self,
            sh.Polygon(ring),
            -1.421,
            self.high,
            OAT if self.n == "C3739" else IVORY,
            "paint",
            roof=SLATE,
        )
        for i, (a, b) in enumerate(pairwise(ring)):
            w = frame(self, a, b)
            self.box(0, -0.041, self.high - 0.091, w, 0.166, 0.138, SLATE)
            self.box(0, -0.021, -0.567, w, 0.112, 0.697, DARK)
            self.origin = (a + b) / 2
            self.u = (b - a) / w
            self.v = np.array([-self.u[1], self.u[0]])
            z = self.surface(0, -1.313)
            kind = FACES[self.n].get(i)
            if self.n == "C3849" and i == 12:
                self.box(0, -0.51, 2.343, w, 1.301, 0.183, WHITE)
                self.box(0, -1.142, 2.466, w, 0.108, 0.129, IRON)
                self.box(-0.104, -0.295, z - 0.462, w - 0.386, 0.688, 2.811 - z, IVORY)
                for x in (-3.052, -0.034, 2.839):
                    for h in (3.477, 6.121):
                        self.light(x, 0.052, h, 1.583, 1.212, 2)
            elif kind == "stair":
                self.entrance(0, 3.061, 1 if self.n == "C3739" else -1, z)
            elif kind == "four":
                for dx in [-0.391, -0.214, 0.214, 0.391]:
                    self.glazing(dx * w, 1.639, 2)
                if self.n in ("C3739", "C3833"):
                    self.entrance(0, 3.391, -1, z)
            elif kind == "court":
                self.balcony(0, 3.185, z)
                for s in (-1, 1):
                    self.glazing(s * 4.153, 1.771)
            elif kind == "deck":
                self.balcony(0, w - 0.122, z)
            elif kind == "twins":
                for s in (-1, 1):
                    self.balcony(s * w * 0.25, w * 0.486, z)
            elif kind == "wing":
                for s in (-1, 1):
                    self.balcony(s * (w * 0.5 - 1.662), 3.189, z)
                    self.glazing(s * 1.792, 2.454)
                self.box(0, -0.066, 4.712, 0.629, 0.112, 0.219, IRON)
                if self.n == "C3833" and i == 3:
                    self.verge(8.801, z, False)
            elif kind == "end":
                self.glazing(-0.271 * w, 1.054, 2)
                self.pole(-0.44 * w, -0.089, 0.064, -0.181, self.high - 0.14, WHITE, 8)
            elif kind:
                count = {"one": 1, "two": 2, "three": 3}[kind]
                for j in range(count):
                    x = (j + 0.5 - count * 0.5) * w / count
                    span = min(w / count * 0.615, 2.413)
                    self.glazing(x, span, 2 if span < 1.735 else 3)
                if self.n == "C3784" and i == 25:
                    self.verge(10.335, z, True)
            if kind == "wing" or (self.n == "C3784" and i in (9, 25, 41)):
                for side in (-1, 1):
                    self.box(
                        side * w * 0.269,
                        2.912,
                        self.high - 0.018,
                        0.514,
                        0.668,
                        0.857,
                        OAT,
                        "paint",
                    )
                    self.box(
                        side * w * 0.269,
                        2.912,
                        self.high + 0.828,
                        0.567,
                        0.734,
                        0.062,
                        SLATE,
                    )
            self.angles.pop()

    def jubilee(self):
        a, b = self.ring_points[:2]
        w = frame(self, a, b)
        u = (b - a) / w
        v = np.array([-u[1], u[0]])
        q = (self.ring_points - (a + b) / 2) @ np.stack([u, v]).T
        p = sh.Polygon(q)
        # The lower courtyard wing and L-shaped main block have distinct caps.
        g = self.z
        low = p.intersection(sh.box(6.59, 0, 18, 8.493))
        prism(self, low, -1.267, 7.541 - g, CLAY, "brick", roof=SLATE)
        main = p.difference(low).simplify(0.033, preserve_topology=True)
        # Sloped perimeter skirt around a broad flat ridge. Split each face
        # at its intersection with the inner plateau instead of leaving fins.
        prism(self, main, -1.254, 13.429 - g, CLAY, "brick", roof=None)
        inset = 1.968
        plateau = main.buffer(-inset, join_style=2)
        prism(self, plateau, 13.432 - g, 15.156 - g, SLATE, "paint", roof=SLATE)
        skirt = main.difference(plateau)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(skirt)):
            if tri.area < 0.003:
                continue
            points = list(sh.orient_polygons(tri).exterior.coords)[:-1]
            self.poly(
                [
                    (
                        *p,
                        (
                            13.427
                            if main.boundary.distance(sh.Point(p)) < 0.04
                            else 15.159
                        )
                        - g,
                    )
                    for p in points
                ],
                SLATE,
                "tile",
            )
        self.angles.pop()
        for i, (a, b) in enumerate(pairwise(self.ring_points)):
            w = frame(self, a, b)
            if i == 7:
                for h in (0.831, 3.623, 6.411):
                    self.light(-0.78, 0.067, h, 1.414, 1.228, 2)
                    for x in [-3.248, 2.446, 5.335]:
                        self.light(x, 0.061, h + 0.414, 0.975, 0.462, 1)
                self.pole(-2.043, -0.09, 0.064, -0.367, 8.356, DARK)
                self.box(-4.964, -0.094, 3.928, 1.039, 0.209, 0.693, ASH)
                self.box(0, -0.055, 8.385, w, 0.194, 0.127, DARK)
            elif i in [0, 6]:
                for x in np.arange(-w / 2 + 1.629, w / 2, 3.231):
                    self.glazing(x, 1.498, 2)
            elif i == 2:
                self.box(1.536, -0.091, -0.466, 1.292, 0.189, 2.615, FOREST)
                self.light(-2.273, 0.064, 0.762, 1.724, 1.193)
            self.angles.pop()


def build(m, key):
    p = Court(rows()[key], STUDY[key]["design"])
    if p.n == "C3728":
        p.jubilee()
    else:
        p.draw()
    for role, parts in p.parts.items():
        m.parts[role].extend(parts)


def blockers():
    out = []
    for key, d in STUDY.items():
        n = d["design"]["number"]
        if n == "C3728":
            continue
        ring = np.asarray(rows()[key]["outline"][0])
        for i, kind in FACES[n].items():
            a, b = ring[i : i + 2]
            w = np.linalg.norm(b - a)
            u = (b - a) / w
            v = np.array([-u[1], u[0]])
            spans = []
            if kind in ("twins", "deck"):
                spans.append((0, w, 1.846))
            if kind == "court":
                spans.append((0, 3.185, 1.846))
            if kind == "wing":
                for s in (-1, 1):
                    spans.append((s * (w * 0.5 - 1.662), 3.189, 1.846))
            if n == "C3784" and i == 25:
                spans.append((0, 10.335, 3.787))
            if n == "C3833" and i == 3:
                spans.append((0, 8.801, 3.132))
            for x, width, depth in spans:
                for t in np.arange(x - width / 2 + 0.113, x + width / 2, 0.378):
                    out.append([*((a + b) / 2 + u * t - v * depth), 0.209])
    return out
