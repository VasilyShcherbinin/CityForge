"""Orchard Lane flats and Kings House. Plans use local ENU and EA roof breaks."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/orchardlane.json").read_bytes())
KEYS = REPLACE = set(REGISTER)

WHITE = (228, 226, 211)
PALE = (205, 205, 195)
BUFF = (169, 148, 109)
RED = (180, 43, 62)
INK = (48, 51, 52)
EARTH = (128, 77, 60)
GLASS = (76, 91, 99)
SLATE = (77, 80, 82)
GREEN = (83, 97, 57)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


class Facade(Site):
    """Track a frontage with x increasing to the right and negative y outside."""

    def __init__(self, r, info):
        super().__init__(0, 0, r["ground"])
        self.n = info["unit"]
        self.plan = sh.set_precision(sh.Polygon(r["outline"][0]), 0.001)
        self.edges = list(pairwise(np.array(r["outline"][0])))
        self.h = info["height"]
        self.volumes = []

    def surfaces(self, threshold=1.4):
        for p, h, levels in self.volumes:
            for shape in sh.get_parts(p):
                if shape.area < 0.05:
                    continue
                for a, b in pairwise(
                    np.array(sh.orient_polygons(shape).exterior.coords)
                ):
                    u = b - a
                    width = np.linalg.norm(u)
                    if width < threshold:
                        continue
                    u = u / width
                    c = (a + b) * 0.5
                    out = np.array([u[1], -u[0]])
                    bottom = max(
                        (
                            z
                            for q, z, _ in self.volumes
                            if q.contains(sh.Point(c + out * 0.018))
                        ),
                        default=0,
                    )
                    if bottom > h - 0.54:
                        continue
                    j = next(
                        (
                            i
                            for i, line in enumerate(self.edges)
                            if sh.distance(sh.LineString(line), sh.Point(c)) < 0.004
                        ),
                        None,
                    )
                    self.angles.append((math.atan2(u[1], u[0]), *c))
                    yield j, width, h, levels, bottom, c, u
                    self.angles.pop()

    def panel(self, x, d, z, w, h, col, role="paint"):
        a, b = x - w * 0.5, x + w * 0.5
        self.poly([(a, -d, z), (b, -d, z), (b, -d, z + h), (a, -d, z + h)], col, role)

    def light(self, x, z, w, h, d=0.067, frame=WHITE, n=2):
        self.panel(x, d, z, w, h, frame)
        tint = self.rng.uniform(0.67, 1.19)
        self.panel(
            x,
            d + 0.016,
            z + 0.068,
            w - 0.139,
            h - 0.144,
            np.array(GLASS) * tint,
            "glass",
        )
        for i in range(1, n):
            self.panel(
                x + (i / n - 0.5) * w, d + 0.028, z + 0.055, 0.054, h - 0.113, frame
            )
        if h > 1.221:
            self.panel(x, d + 0.031, z + 0.744 * h, w - 0.066, 0.043, frame)
        self.panel(x, d + 0.061, z - 0.055, w + 0.061, 0.063, PALE)

    def hedge(self, x, w, d=1.75):
        self.box(x, -d, -0.432, w, 0.761, 1.232, (68, 86, 45), "plain")
        num = max(1, round(w / 0.784))
        for i in range(num):
            self.box(
                x + w * ((i + 0.5) / num - 0.5),
                -d,
                0.727,
                w / num * 0.99,
                0.704,
                self.rng.uniform(0.164, 0.312),
                GREEN,
                "plain",
            )

    def lamp(self, x, d):
        self.pole(x, -d, 0.071, -0.531, 5.321, INK, 8)
        self.box(x, -d - 0.185, 5.223, 0.252, 0.525, 0.137, INK, "paint")
        self.box(x, -d - 0.253, 5.206, 0.193, 0.347, 0.022, WHITE, "paint")


# R red balcony, G pale balcony, A access gallery, S stair slits,
# B broad casements, T narrow casements, X plain field. Indices
# refer to v2 rings, including the link between offset wings.
ELEVATIONS = {
    "2361": {
        0: "TBSBT",
        1: "GBG",
        2: "TGBT",
        3: "TRSRT",
        4: "TTXGT",
        5: "TSBT",
        6: "GWSWT",
        7: "RBR",
    },
    "2393": {
        0: "TRBBRT",
        1: "X",
        2: "RBR",
        3: "TBSBT",
        4: "RBR",
        5: "RTSBT",
        6: "BSB",
        7: "XTT",
    },
    "2496": {
        0: "TGBT",
        1: "TRSRT",
        2: "GBG",
        3: "TRSRT",
        4: "XTRT",
        5: "TTGT",
        6: "TGBT",
        7: "GBG",
    },
    "2602": {
        0: "TTGT",
        1: "TRSRT",
        2: "GGT",
        3: "TRSRT",
        4: "XTRT",
        5: "TGTT",
        6: "TGBT",
        7: "GBG",
    },
    "2731": {
        0: "TGBT",
        1: "TRSRT",
        2: "GBG",
        3: "TRSRT",
        4: "XTRT",
        5: "TGTG",
        6: "TGBT",
        7: "TGBT",
    },
}
WINGS = {"2522", "2598", "2690"}
PLANT = {
    "2361": [(-723.1, 468.1, 5, 5.37, 26.55)],
    "2393": [(-648.3, 481, 5.18, 5.4, 26.94)],
    "2496": [
        (-710.21, 532.128, 13.73, 6.831, 13.128),
        (-688.58, 521.1, 12.37, 6.512, 13.166),
    ],
    "2602": [
        (-707.43, 573.42, 5.312, 6.931, 13.105),
        (-686.12, 562.51, 5.41, 6.453, 13.077),
    ],
    "2731": [
        (-698.08, 610.625, 3.104, 2.881, 12.674),
        (-677.81, 598.672, 3.056, 2.973, 12.645),
    ],
    "2522": [
        (-647.92, 534.24, 2.53, 3.85, 12.684),
        (-629.743, 536.2, 2.437, 3.814, 12.621),
        (-610.344, 534.01, 2.46, 3.843, 12.707),
    ],
    "2598": [
        (-645.64, 567.16, 2.588, 3.717, 12.734),
        (-627.63, 568.82, 2.579, 3.474, 12.624),
        (-608.44, 566.54, 2.487, 3.468, 12.647),
    ],
    "2690": [
        (-642.352, 599.25, 2.602, 3.704, 12.754),
        (-624.64, 602.123, 2.653, 3.83, 12.638),
        (-605.87, 599.01, 2.55, 3.651, 12.693),
    ],
}


class Orchard(Facade):
    def mass(self):
        n = self.n
        if n in {"2361", "2393"}:
            # Continue the tower side to the south before clipping the link.
            a, b = self.edges[6 if n == "2361" else 5]
            v = b - a
            v = v / np.linalg.norm(v)
            inside = np.array([-v[1], v[0]])
            zone = sh.Polygon(
                [
                    a - v * 19,
                    b + v * 19,
                    b + v * 19 + inside * 41,
                    a - v * 19 + inside * 41,
                ]
            )
            zone = sh.set_precision(zone, 0.001)
            self.volumes = [
                (self.plan.intersection(zone), self.h, 9),
                (self.plan.difference(zone), 10.779, 4),
            ]
        else:
            self.volumes = [(self.plan, self.h, 4)]
        for p, h, _ in self.volumes:
            prism(
                self, p, -1.473, h, EARTH if n == "2792" else BUFF, "brick", roof=SLATE
            )
        for x, y, w, d, z in PLANT.get(n, []):
            self.angles.append((0.12, x, y))
            self.box(0, 0, self.h - 0.08, w, d, z - self.h + 0.057, PALE, "paint")
            self.box(0, 0, z - 0.071, w + 0.136, d + 0.125, 0.071, SLATE, "paint")
            self.angles.pop()

    def gallery(self, x, w, z, h, colour):
        self.panel(x, 0.021, z, w, h, (79, 77, 71))
        self.light(x, z + 0.126, w * 0.854, h - 0.386, 0.074, n=3)
        self.box(x, -0.377, z - 0.032, w + 0.017, 0.797, 0.133, WHITE, "paint")
        self.box(x, -0.737, z + 0.091, w, 0.089, 0.798, WHITE, "paint")
        self.panel(x, 0.796, z + 0.136, w - 0.174, 0.708, colour)
        self.panel(x, 0.807, z + 0.137, 0.037, 0.704, PALE)
        for s in (-1, 1):
            self.box(x + w * 0.486 * s, -0.388, z, 0.107, 0.793, h, PALE, "paint")
        self.panel(x, 0.821, z + 0.904, w, 0.037, SLATE)

    def screen(self, x, w):
        # Geometric open concrete screen visible in OI1 and OF0.
        self.panel(x, 0.093, 0.028, w, 2.302, WHITE)
        for i in range(7):
            for j in range(9):
                self.panel(
                    x + w * ((i + 0.5) / 7 - 0.5),
                    0.115,
                    0.111 + j * 0.241,
                    w * 0.077,
                    0.143,
                    (107, 104, 92),
                )

    def mural(self, x, w):
        self.panel(x, 0.072, 0.126, w, 2.201, (178, 146, 82))
        self.panel(x, 0.091, 0.331, w * 0.75, 1.76, (149, 80, 57))
        self.panel(x, 0.105, 0.488, w * 0.587, 1.472, PALE)
        self.panel(x, 0.117, 0.539, w * 0.167, 1.274, (180, 98, 62))

    def entrance(self, x):
        self.light(x, 0.068, 1.876, 2.198, 0.164, n=2)
        self.box(x, -0.316, 2.277, 2.286, 0.724, 0.114, WHITE, "paint")
        self.panel(
            x + 0.533, 0.221, 0.224, 0.566, 1.917, RED if self.n == "2393" else INK
        )
        self.panel(x + 0.294, 0.241, 0.893, 0.051, 0.257, WHITE)

    def estate(self, j, w, h, levels, bottom, centre):
        n = self.n
        pitch = (h - 0.676) / levels
        if n in WINGS:
            order = {
                0: "X",
                1: "TRBBRTTRBBRT",
                2: "X",
                3: "TRBBRT",
                4: "X",
                5: "BTSB",
                6: "X",
                7: "BTSBBTSB",
            }.get(j, "T")
        else:
            order = ELEVATIONS[n].get(j, "WTW")
        if n == "2393" and j == 5 and w < 12:
            order = "RTS" if centre[1] > 483 else "BT"
        if n == "2361" and j == 6 and w < 12:
            order = "GTS" if centre[1] > 472 else "BT"
        if w / len(order) < 1.518:
            order = "T" * max(1, round(w / 2.41))
        dx = w / len(order)
        self.box(0, -0.066, h - 0.736, w + 0.019, 0.223, 0.717, WHITE, "paint")
        self.box(0, -0.101, h - 0.056, w + 0.036, 0.292, 0.087, SLATE, "paint")
        for level in range(levels):
            z = pitch * level
            if z < bottom - 0.089:
                continue
            self.box(0, -0.049, z - 0.061, w + 0.022, 0.143, 0.177, WHITE, "paint")
        for i, kind in enumerate(order):
            x = dx * (i - (len(order) - 1) * 0.5)
            if kind == "X":
                if n in WINGS and j in {0, 4}:
                    self.box(
                        w * 0.074,
                        -0.213,
                        -0.227,
                        0.758,
                        0.506,
                        h + 0.398,
                        BUFF,
                        "brick",
                    )
                continue
            if kind in "RG":
                for sign in (-1, 1):
                    self.box(
                        x + sign * 0.5 * dx,
                        -0.095,
                        bottom,
                        0.057,
                        0.204,
                        h - bottom - 0.039,
                        PALE,
                        "paint",
                    )
            for level in range(levels):
                z = pitch * level
                if z < bottom - 0.089:
                    continue
                if not level:
                    if (kind == "S" and (n != "2393" or j != 5)) or (
                        kind == "T" and j == 4 and i == 1
                    ):
                        self.entrance(x)
                        continue
                    if n in WINGS and kind == "R":
                        if i % 6 == 1:
                            self.screen(x, dx * 0.944)
                            self.entrance(x + dx)
                        elif i % 6 == 4:
                            self.light(x, 0.214, dx * 0.92, 2.047, 0.123, n=3)
                        continue
                    if kind in "RG" and (j == 4 or levels == 9):
                        if n == "2731" and j == 4:
                            self.mural(x, dx * 0.901)
                        else:
                            self.panel(x, 0.048, 0.069, dx * 0.942, pitch - 0.155, PALE)
                        continue
                if kind in "RG":
                    self.gallery(
                        x, dx * 0.981, z, pitch, RED if kind == "R" else (180, 179, 169)
                    )
                elif kind == "S":
                    self.light(x, z + 1.162, dx * 0.61, 0.494, n=1)
                    self.light(x, z + 0.137, dx * 0.614, 0.524, n=1)
                else:
                    span = (
                        min(4.613, dx * 0.928)
                        if kind == "B"
                        else min(1.863, dx * 0.781)
                    )
                    if n in WINGS and i % 6 == 2 and j in {1, 3} and not level:
                        continue
                    self.light(x, z + 0.951, span, 1.341, n=4 if kind == "B" else 2)
        if n in WINGS and j == 1:
            self.hedge(w * 0.228, w * 0.234)
            self.lamp(-w * 0.385, 2.41)
            for s in (-1, 1):
                self.pole(s * w * 0.39, -2.13, 0.061, -0.442, 0.806, INK, 8)
        if n in {"2731", "2602", "2496"} and j == 4:
            if n != "2731":
                self.hedge(-w * 0.37, w * 0.26, 1.881)
            self.lamp(-w * 0.196, 2.911)
            self.pole(-w * 0.423, -2.436, 0.086, -0.426, 0.798, INK, 8)
            if n == "2496":
                self.box(-w * 0.171, -2.094, -0.127, 0.569, 0.507, 1.142, INK, "paint")
                self.box(-w * 0.171, -2.094, 1.026, 0.636, 0.571, 0.107, SLATE, "paint")
        if n == "2361" and j == 3:
            for x in (-5.453, -2.376, 0.719):
                self.lathe(
                    x,
                    -2.477,
                    [(0.864, -0.243), (0.864, 0.79), (0.718, 0.79)],
                    EARTH,
                    16,
                )
                self.lathe(
                    x,
                    -2.477,
                    [(0.726, 0.776), (0.712, 1.163), (0.064, 1.415)],
                    GREEN,
                    14,
                )
        if n == "2393" and j == 6:
            self.hedge(-w * 0.274, w * 0.323)
            self.lamp(w * 0.355, 2.392)

    def kings(self, j, w):
        if w < 1.44:
            return
        self.box(0, -0.114, self.h - 0.284, w, 0.302, 0.257, PALE, "stone")
        main = j in {4, 6, 8}
        if main:
            for x in (-0.456 * w, 0.456 * w):
                self.box(x, -0.213, -0.242, 0.392, 0.506, self.h - 0.047, PALE, "stone")
            self.box(0, -0.348, 2.494, 3.596, 0.842, 0.276, WHITE, "stone")
            for sign in (-1, 1):
                self.box(
                    sign * 1.266, -0.479, -0.371, 0.196, 0.256, 2.88, WHITE, "stone"
                )
                self.light(sign * 0.619, 0.06, 1.131, 2.213)
            self.hedge(0, w * 0.78, 2.431)
            self.pole(0.43 * w, -2.295, 0.074, -0.523, 1.167, INK, 8)
        for level in range(4):
            z = level * 3.06 + 0.726
            if main:
                for sign in (-1, 1):
                    self.light(sign * w * 0.314, z, w * 0.216, 1.743, n=3)
                    if level:
                        self.light(sign * 0.866, z, 0.904, 1.488, n=1)
                if not level:
                    for x in (-1.464, 0, 1.464):
                        self.box(
                            x, -0.092, 2.901, 0.175, 0.21, 9.517, (127, 62, 40), "brick"
                        )
            else:
                count = max(1, round(w / 2.721))
                for i in range(count):
                    x = (i - (count - 1) * 0.5) * w / count
                    sw = min(1.69 if i % 2 else 0.971, w / count * 0.68)
                    self.light(x, z, sw, 1.642, n=1 + (sw > 1))
                    if not level and j in (20, 27, 34):
                        self.box(x, -1.344, -0.38, 0.036, 0.04, 1.441, INK, "paint")
        if j in (20, 27, 34):
            self.box(0, -1.344, 1.052, w, 0.066, 0.056, INK, "paint")
            for x in np.linspace(-w * 0.48, w * 0.48, max(2, round(w / 0.296))):
                self.panel(x, 1.365, -0.213, 0.042, 1.306, INK)

    def frontage(self):
        self.mass()
        if self.n == "2792":
            for x, y in [(-644, 630), (-629, 633), (-616, 633), (-599, 627)]:
                self.box(x, y, self.h - 0.094, 1.021, 1.387, 1.108, EARTH, "brick")
        for j, w, h, levels, bottom, centre, _ in self.surfaces():
            if self.n == "2792":
                self.kings(j, w)
            else:
                self.estate(j, w, h, levels, bottom, centre)


def build(m, key):
    site = Orchard(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
