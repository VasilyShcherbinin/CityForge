"""Ancillary premises, replacement house, childcare centre and Bridge View."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import FRAME, IVORY, SLATE, WHITE
from city_stmary import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/swiftplots.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


# Drive grid uses the same ENU vertices as the replacement house. C1129
# was a workshop in the v2 source. Keep that parcel ID for its successor.
OPEN_YARDS = {"way/809575652": 16, "way/809942684": 26, "way/809699507": 32}
CHURCH_81 = "way/810496694"
HOUSE = REGISTER[CHURCH_81]["replacement_outline_enu"]
HOUSE_MASK = {"retire": 854, "stamp": 293, "road": 0}
assert REGISTER[CHURCH_81]["replacement_grid"] == HOUSE_MASK
assert all(
    REGISTER[k]["replacement_grid"]["retire"] == n for k, n in OPEN_YARDS.items()
)
BRICK = (160, 97, 70)
PALE = (200, 194, 177)
WOOD = (121, 89, 66)
PAVE = (147, 141, 130)
GREY = (107, 106, 109)
DARKGREY = (69, 66, 68)
WILLOW = (40, 88, 55)
GREEN = (30, 106, 58)
HEDGE = (66, 82, 51)
TILE = (109, 85, 75)
FELT = (79, 80, 78)
GLAZE = (166, 187, 192)
IRON = (72, 75, 71)


class Plot(Terrace):
    def yard(self, x0, x1, y0, y1, col=PAVE, h=0.042):
        for a, b in pairwise(np.linspace(x0, x1, 2 + int((x1 - x0) / 0.764))):
            for c, d in pairwise(np.linspace(y0, y1, 2 + int((y1 - y0) / 0.764))):
                self.poly(
                    [
                        (x, y, self.surface(x, y) + h)
                        for x, y in ((a, c), (b, c), (b, d), (a, d))
                    ],
                    col,
                    "stone",
                )

    def door(self, x, w, h, col, depth=0.064, double=False, boards=True, z=None):
        z = self.surface(x, -depth) - 0.096 if z is None else z
        self.box(
            x,
            -depth + 0.023,
            z - 0.019,
            w + 0.136,
            0.144,
            h - z + 0.097,
            IVORY,
            "paint",
        )
        self.box(x, -depth - 0.049, z, w, 0.083, h - z, col, "paint")
        if boards:
            tint = tuple(max(0, c - 21) for c in col)
            for p in np.arange(x - w / 2 + 0.123, x + w / 2 - 0.054, 0.131):
                self.box(p, -depth - 0.091, z, 0.016, 0.018, h - z, tint, "paint")
        if double:
            self.box(x, -depth - 0.095, z, 0.023, 0.022, h - z, DARKGREY, "paint")
            for i in (-1, 1):
                for t in (0.138, 0.861):
                    self.box(
                        x + i * (w / 2 - 0.216),
                        -depth - 0.103,
                        z + t * (h - z),
                        0.441,
                        0.028,
                        0.039,
                        FRAME,
                        "paint",
                    )
        self.box(
            x + 0.081 if double else x + w * 0.281,
            -depth - 0.125,
            z + 1.056,
            0.115,
            0.026,
            0.033,
            IRON,
            "paint",
        )

    def hip(self, x0, y0, x1, y1, eave, high, axis=1, cap=TILE):
        # A low hip, ridge parallel to the longer wall. Complete the return
        # slopes explicitly so the steep ends do not turn into vertical gables.
        a, b, c, d = (x0, y0, eave), (x1, y0, eave), (x1, y1, eave), (x0, y1, eave)
        dx, dy = x1 - x0, y1 - y0
        if axis:
            run = min(dx * 0.473, dy * 0.428)
            m, n = ((x0 + x1) * 0.5, y0 + run, high), ((x0 + x1) * 0.5, y1 - run, high)
            faces = [(a, b, m), (b, c, n, m), (c, d, n), (d, a, m, n)]
        else:
            run = min(dy * 0.473, dx * 0.428)
            m, n = (x0 + run, (y0 + y1) * 0.5, high), (x1 - run, (y0 + y1) * 0.5, high)
            faces = [(a, b, n, m), (b, c, n), (c, d, m, n), (d, a, m)]
        for f in faces:
            self.poly(f, cap, "tile")
        beam(self, m, n, 0.061, cap, 6)
        for p, q in pairwise([a, b, c, d, a]):
            beam(self, p, q, 0.054, DARKGREY, 5)

    def canopy(self):
        # The transparent canopy and the red garden bench are visible beyond
        # the lawn at 13 Surrey Road. Retain the private garden collision mask.
        self.yard(-1.479, 1.472, 0.04, 3.219, (172, 155, 131), 0.147)
        self.box(0, 0.035, -0.315, 2.973, 0.087, 0.463, WOOD, "paint")
        self.box(0.02, 3.155, -0.353, 3.067, 0.135, 1.984, BRICK, "brick")
        for x in (-1.331, 1.33):
            for y in (0.138, 1.68, 3.089):
                self.box(x, y, 0.06, 0.073, 0.081, 2.314, IVORY, "paint")
        for i, x in enumerate(np.linspace(-1.412, 1.413, 4)):
            self.box(
                x,
                1.607,
                2.323,
                0.067,
                3.145,
                0.109,
                WHITE if i in (0, 3) else GREY,
                "paint",
            )
            if i:
                self.box(x - 0.472, 1.601, 2.399, 0.937, 3.192, 0.028, GLAZE, "glass")
        for y in (0.035, 1.673, 3.12):
            self.box(0, y, 2.313, 3.117, 0.091, 0.127, IVORY, "paint")
        red = (136, 57, 43)
        for x in (-0.455, 0.464):
            self.box(x, 2.722, 0.128, 0.04, 0.042, 0.842, red, "paint")
            self.box(x, 2.305, 0.119, 0.039, 0.043, 0.514, red, "paint")
        for z in (0.794, 0.887, 0.979):
            self.box(0, 2.721, z, 1.198, 0.057, 0.073, red, "paint")
        self.box(0, 2.515, 0.562, 1.203, 0.518, 0.058, red, "paint")

    def nursery(self):
        # The centre strip drops from 5.1 to 4.0 m relative to local ground.
        prism(self, self.shape, -1.267, 3.242, (172, 139, 102), "brick", roof=FELT)
        for a, b in pairwise(self.q):
            beam(self, (*a, 3.254), (*b, 3.254), 0.078, (126, 124, 111), 6)
        lo, hi = -7.613, 3.719
        corners = [
            (lo, 5.113, 5.096),
            (hi, 5.113, 5.096),
            (hi, 7.862, 3.996),
            (lo, 7.862, 3.996),
        ]
        for a, b in pairwise(corners + [corners[0]]):
            self.poly([(*a[:2], 3.198), (*b[:2], 3.198), b, a], PALE, "paint")
        self.poly(corners, FELT, "paint")
        for x in np.linspace(-6.85, 2.976, 8):
            opening(self, x, -5.029, 3.571, 1.083, 1.183, 2, 1, IVORY)
        for edge, n in ((0, 6), (1, 2), (4, 2), (6, 2), (8, 2), (9, 3)):
            span = self.run(edge)
            step = span / n
            for j in range(n):
                x = -span * 0.5 + (j + 0.5) * step
                if (edge == 0 and j == 1) or (edge == 6 and j == 1):
                    self.door(x, 1.518, 2.271, WILLOW, double=True, boards=False)
                    opening(self, x, 0.178, 1.026, 1.319, 0.978, 2, 1, IVORY)
                else:
                    opening(self, x, 0.043, 0.752, step * 0.661, 1.46, 3, 2, WHITE)
            self.box(
                -span * 0.5 + 0.101, -0.07, -0.352, 0.099, 0.121, 3.559, IRON, "paint"
            )
            self.angles.pop()
        self.yard(0.821, 2.662, -2.435, -0.052)
        self.run(0)
        for x in (-5.949, -3.91):
            self.box(x, -0.294, -0.311, 0.097, 0.096, 1.788, WILLOW, "paint")
        for x in np.linspace(-5.892, -3.972, 17):
            self.box(x, -0.29, 0.069, 0.029, 0.04, 1.201, WILLOW, "paint")
        for z in (0.193, 1.187):
            self.box(-4.93, -0.281, z, 2.07, 0.042, 0.053, WILLOW, "paint")
        self.angles.pop()

    def house(self):
        # Build only over the detached footprint. Cover the remainder with a
        # drive and garden. The old 213 square metre rectangle is superseded.
        q = np.array(HOUSE) - self.origin
        outline = sh.Polygon(np.c_[q @ self.u, q @ self.v])
        self.yard(-6.501, 6.534, 0.022, 9.594)
        self.yard(-6.504, 6.512, 9.594, 16.034, (93, 104, 67))
        prism(self, outline, -1.455, 0.561, BRICK, "brick", roof=None)
        prism(self, outline, 0.546, 5.674, (213, 207, 189), "paint", roof=FELT)
        self.hip(-4.062, 1.005, 5.425, 7.475, 5.587, 7.329, 0, SLATE)
        self.hip(-4.033, 4.437, 2.872, 9.712, 5.592, 7.291, 1, SLATE)
        self.hip(-4.021, 0.517, -0.212, 4.156, 5.584, 6.998, 1, SLATE)
        for x, y in ((-2.143, 0.617), (3.068, 1.146)):
            for z in (1.016, 3.878):
                opening(self, x, 0.079 - y, z, 1.875, 1.212, 3, 1, WHITE)
                self.box(x, y - 0.068, z - 0.141, 2.067, 0.19, 0.077, PAVE, "stone")
        self.box(0.596, 1.088, 0.111, 1.091, 0.167, 2.29, IVORY, "paint")
        self.box(0.596, 0.991, 0.173, 0.935, 0.109, 2.137, FRAME, "paint")
        self.box(0.593, 0.626, 2.372, 1.752, 1.108, 0.116, SLATE, "paint")
        opening(self, 0.584, -1.043, 3.883, 1.045, 1.21, 2, 1, WHITE)
        for x, y in ((-3.859, 0.591), (5.161, 1.123)):
            self.box(x, y - 0.055, -0.226, 0.078, 0.115, 5.843, FRAME, "paint")
        self.angles.append((np.pi, -0.612, 9.554))
        opening(self, 0, 0.088, 0.272, 4.183, 2.075, 4, 1, WHITE)
        for x in (-1.523, 1.573):
            opening(self, x, 0.065, 3.901, 1.472, 1.168, 2, 1, WHITE)
        self.angles.pop()
        for u in (-np.pi / 2, np.pi / 2):
            self.angles.append((u, -3.921 if u < 0 else 5.263, 4.319))
            for z in (0.936, 3.89):
                opening(self, 0.357, 0.063, z, 1.432, 1.187, 2, 1, WHITE)
            self.angles.pop()

    def bridge(self):
        q = self.q
        west = sh.Polygon([*q[:5], *q[24:26]])
        east = sh.Polygon([*q[4:21], q[24]])
        link = sh.Polygon(q[20:25])
        assert (
            self.shape.symmetric_difference(sh.union_all([west, east, link])).area
            < 0.001
        )
        for shape, h in (
            (west.intersection(sh.box(-10, -2, 30, 8.79)), 2.861),
            (west.intersection(sh.box(-10, 8.79, 30, 40)), 5.296),
            (east, 2.346),
            (link, 2.596),
        ):
            prism(self, shape, -2.238, h, BRICK, "brick", roof=FELT)
        self.hip(-4.614, -0.208, 5.011, 9.018, 2.806, 4.851, 1)
        self.hip(-4.214, 8.662, 5.287, 19.526, 5.202, 7.381, 1)
        self.hip(2.771, 18.919, 8.368, 24.533, 2.522, 4.612, 1)
        self.run(9)
        self.hip(-4.953, -0.194, 4.614, 24.043, 2.277, 4.521, 1)
        self.angles.pop()
        for edge, n in (
            (0, 2),
            (6, 1),
            (8, 3),
            (9, 2),
            (10, 1),
            (12, 1),
            (14, 1),
            (16, 1),
            (18, 2),
            (19, 1),
            (24, 2),
        ):
            span = self.run(edge)
            z = 0.831 if edge in (0, 24) else 0.369
            for i in range(n):
                x = span * ((i + 0.5) / n - 0.5)
                opening(
                    self, x, 0.065, z, min(1.936, 0.576 * span / n), 1.142, 3, 1, WHITE
                )
                if edge == 24:
                    opening(self, x, 0.065, 3.49, 1.669, 1.175, 3, 1, IVORY)
            self.angles.pop()
        self.run(21)
        self.door(0, 1.521, 2.171, FRAME, double=True, boards=False)
        opening(self, 0, 0.178, 0.811, 1.201, 1.1, 2, 1, IVORY)
        self.box(0, -0.564, 2.216, 2.319, 1.234, 0.167, PAVE, "stone")
        self.angles.pop()
        self.yard(3.998, 5.886, 24.252, 27.716)
        self.run(25)
        for x in (-6.994, -3.735, -0.615, 4.953, 8.017):
            if x < 0:
                opening(self, x, 0.05, 3.656, 1.405, 1.187, 2, 1, WHITE)
            opening(self, x, 0.05, 1.551 if x < 0 else 1.075, 1.309, 1.145, 2, 1, WHITE)
        self.angles.pop()

    def small_mass(self):
        n = self.number
        s = self.style
        wall, role = {
            "green": ((163, 115, 85), "brick"),
            "grey": (GREY, "paint"),
            "plain": (PALE, "paint"),
            "pitched": (WOOD, "paint"),
            "timber": (WOOD, "paint"),
            "range": (BRICK, "brick"),
            "black": (IVORY, "paint"),
            "split": (IVORY, "paint"),
            "court": (PALE, "paint"),
        }.get(s, ((184, 173, 149), "paint"))
        if s in ("grey", "pitched"):
            prism(
                self,
                self.shape,
                -1.872,
                self.high,
                wall,
                role,
                0,
                self.peak,
                self.pitch,
                FELT,
            )
            for x in (-self.width * 0.5 - 0.053, self.width * 0.5 + 0.053):
                z = self.high - abs(x - self.peak) * self.pitch
                beam(
                    self,
                    (x, -0.074, z),
                    (self.peak, -0.074, self.high),
                    0.065,
                    FRAME,
                    6,
                )
            return self.high - (self.width * 0.5 + abs(self.peak)) * self.pitch

        def level(x, y):
            return self.high + x * self.peak + y * self.pitch

        tone = IVORY if n in ("0340", "1043", "0234") else DARKGREY
        for p, q in pairwise(self.q):
            self.poly(
                [(*p, -1.918), (*q, -1.918), (*q, level(*q)), (*p, level(*p))],
                wall,
                role,
            )
            beam(self, (*p, level(*p)), (*q, level(*q)), 0.048, tone, 6)
        for piece in sh.get_parts(sh.constrained_delaunay_triangles(self.shape)):
            r = sh.orient_polygons(piece).exterior.coords[:-1]
            self.poly(
                [(*p, level(*p)) for p in r], PAVE if s == "split" else FELT, "paint"
            )
        return self.high - abs(self.peak) * self.width * 0.5

    def small(self):
        s = self.style
        w = self.width
        eave = self.small_mass()
        head = min(self.base + 2.013, eave - 0.125)
        if s == "green":
            self.door(0, w - 0.598, head, GREEN)
            for z in np.linspace(0.181, head - 0.077, 7):
                self.box(0, -0.162, z, w - 0.61, 0.028, 0.017, WILLOW, "paint")
            self.box(0, -0.072, 2.161, w + 0.103, 0.15, 0.131, IVORY, "paint")
            self.box(
                -w / 2 + 0.083, -0.119, -0.132, 0.075, 0.062, 2.391, FRAME, "paint"
            )
            self.run(2)
            self.door(-0.716, 0.863, 1.977, WILLOW)
            opening(self, 1.058, 0.045, 1.015, 0.959, 0.906, 2, 1, IVORY)
            self.angles.pop()
            self.yard(-1.428, 1.397, -1.897, -0.048)
        elif s == "grey":
            self.door(0, w - 0.434, head + 0.13, GREY, double=True)
            for z in np.arange(1.94, 2.361, 0.084):
                self.box(
                    self.peak,
                    -0.019,
                    z,
                    2 * (self.high - z - 0.033) / self.pitch,
                    0.053,
                    0.016,
                    DARKGREY,
                    "paint",
                )
            self.yard(-1.845, 1.856, -2.819, -0.056, (173, 161, 139))
            self.run(2)
            opening(self, -0.758, 0.071, 0.754, 1.278, 0.994, 2, 1, FRAME)
            opening(self, 0.722, 0.061, 0.223, 1.178, 1.562, 2, 1, FRAME)
            self.angles.pop()
            self.yard(-1.789, 1.796, 8.572, 9.713, (133, 106, 77))
        elif s == "split":
            # Rear window under the high end. Two different leaves on the long
            # wall can be seen looking back towards the house at 52 Defender Road.
            opening(self, 0.185, 0.062, 0.798, 0.568, 0.922, 1, 2, IVORY)
            self.box(-0.807, -0.055, -0.193, 0.077, 0.104, 2.245, FRAME, "paint")
            self.run(1)
            self.door(-1.471, 0.861, 1.885, DARKGREY)
            self.door(1.48, 0.868, 1.874, WHITE, boards=False)
            opening(self, -0.126, 0.058, 1.381, 0.974, 0.438, 1, 1, IVORY)
            self.box(0.834, -0.096, 1.759, 0.125, 0.174, 0.148, IVORY, "paint")
            self.box(0, -0.053, -0.295, 5.036, 0.148, 0.351, DARKGREY, "paint")
            self.angles.pop()
        elif s == "court":
            self.door(0.478, 1.338, 1.992, (102, 86, 68), double=True)
            self.box(
                -0.942, -0.324, -0.154, 1.263, 0.698, 0.648, (162, 134, 93), "brick"
            )
            self.box(-0.941, -0.315, 0.471, 1.118, 0.533, 0.07, (88, 78, 58), "plain")
            self.yard(-1.684, 1.665, -1.837, -0.084)
        elif s == "double":
            for x in (-1.203, 1.201):
                self.door(x, 2.143, head, (154, 152, 143))
        elif s == "range":
            for x in (-4.496, -0.241, 4.592):
                self.door(x, 2.367, 1.93, (104, 100, 96), double=True)
            self.box(-5.974, -0.057, -0.544, 0.112, 0.121, 3.347, IRON, "paint")
        elif s == "side":
            self.run(2)
            self.door(0.872, 0.875, 1.952, FRAME)
            self.angles.pop()
            self.box(-2.111, -0.068, -0.496, 0.081, 0.096, 3.321, FRAME, "paint")
        else:
            width = {
                "black": 2.783,
                "plain": max(1.114, min(w - 0.307, 2.462)),
                "pitched": 1.072,
                "timber": 0.897,
            }.get(s, 1.365)
            self.door(
                0,
                width,
                head,
                (43, 45, 51) if s == "black" else FRAME if s == "plain" else WOOD,
                boards=s != "black",
            )
            if s == "black":
                self.box(
                    0, -0.062, head + 0.045, w + 0.042, 0.228, 0.394, WHITE, "paint"
                )
                self.box(
                    0,
                    -0.196,
                    head - 0.463,
                    width - 0.131,
                    0.027,
                    0.02,
                    DARKGREY,
                    "paint",
                )
                self.yard(-1.321, 1.32, -1.489, -0.054)
            if s in ("timber", "pitched", "mono") and w > 2.5:
                opening(self, -w * 0.359, 0.057, 1.059, 0.481, 0.565, 1, 1, PALE)

    def generate(self):
        if self.style == "paving":
            self.yard(-1.147, 1.131, 0.01, 1.777, (158, 137, 117), 0.146)
            self.yard(-1.147, 1.131, 1.777, 2.792, (97, 109, 65))
            self.box(0.013, 1.767, -0.361, 2.306, 0.074, 0.592, (145, 120, 92), "stone")
        elif self.style == "lawn":
            w = self.width / 2 - 0.018
            y = self.shape.bounds[3] - 0.044
            self.yard(-w, w - 0.469, 0.026, y, (92, 103, 63))
            self.yard(w - 0.469, w, 0.026, y, (154, 137, 110))
        elif self.style == "canopy":
            self.canopy()
        elif self.style == "nursery":
            self.nursery()
        elif self.style == "replacement":
            self.house()
        elif self.style == "bridge":
            self.bridge()
        else:
            self.small()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
