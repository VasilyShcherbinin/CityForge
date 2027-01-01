"""Marsh Lane, Chapel Street, St Mary Street. See studies/city-pass/marshlane.json."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_orchardlane import Facade
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/marshlane.json").read_bytes())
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


LIGHT = (201, 166, 114)
BRICK = (142, 76, 55)
SOOT = (80, 67, 59)
METAL = (48, 58, 65)
BROWN = (86, 68, 57)
DEANERY = {"2651": 5, "2719": 0, "2770": 1, "2829": 1}
TERRACE = {"3217", "3220", "3223", "3225"}


class Halls(Facade):
    def __init__(self, r, info):
        super().__init__(r, info)
        if self.n != "3077":
            j = DEANERY.get(self.n, {"3270": 6, "2868": 0}.get(self.n, 1))
            a, b = self.edges[j]
            u = (b - a) / np.linalg.norm(b - a)
            self.angles[1] = (math.atan2(u[1], u[0]), *a)
            pts = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T
            self.edges = list(pairwise(pts))
            self.plan = sh.set_precision(sh.Polygon(pts), 0.001)

    def block(self, p, h, n, color=BRICK, axis=1, ridge=None, slope=0, cap=SLATE):
        prism(
            self,
            p,
            -1.66,
            h,
            color,
            "brick",
            axis=axis,
            ridge=ridge,
            rise=slope,
            roof=cap,
        )
        self.volumes.append((sh.orient_polygons(p), h, n))

    def massing(self):
        p = self.plan
        h = self.h
        if self.n == "2651":
            q = p.intersection(
                sh.Polygon([(4.52, 1.33), (70, 1.33), (70, 65), (-3, 65)])
            )
            prism(self, p - q, -1.15, 0.046, (119, 119, 117))
            high = q.intersection(sh.box(-10, 0, 22.16, 16.93))
            end = q.intersection(sh.box(46.28, -12, 80, 29))
            self.block(high, h, 7)
            self.block(end, 17.03, 6)
            self.block((q - high) - end, 15.77, 5)
        elif self.n in DEANERY:
            self.block(p, h, 9 if self.n == "2719" else 8, (157, 87, 61))
        elif self.n == "2868":
            q = p - sh.Polygon(
                [
                    (-5, -5),
                    (33, -5),
                    (33, 4.62),
                    (16.76, 4.62),
                    (16.76, 3.41),
                    (-5, 3.41),
                ]
            )
            prism(self, p - q, -1.15, 0.043, (122, 121, 116))
            rear = q.intersection(sh.box(-10, 25.63, 40, 50))
            yard = sh.box(9.2, 14.45, 20.93, 25.63)
            self.block(rear, 15.25, 5)
            self.block(yard, 5.31, 1)
            main = (q - rear) - yard
            self.block(main, h - 2.31, 6)
            # Tapered dark upper floor.
            self.volumes[-1] = (main, h, 6)
            core = main.buffer(-0.77, join_style="mitre")
            prism(self, core, h - 2.37, h, SLATE, roof=SLATE)

            corners = np.array(sh.orient_polygons(main).exterior.coords)[:-1]
            offsets = np.roll(corners, -1, axis=0) - corners
            offsets = offsets / np.linalg.norm(offsets, axis=1)[:, None]
            normals = np.column_stack((-offsets[:, 1], offsets[:, 0]))
            before = np.roll(normals, 1, axis=0)
            inners = (
                corners
                + 0.77 * (before + normals) / (1 + (before * normals).sum(1))[:, None]
            )
            for i, b in enumerate(corners):
                self.poly(
                    [
                        (*corners[i - 1], h - 2.37),
                        (*b, h - 2.37),
                        (*inners[i], h),
                        (*inners[i - 1], h),
                    ],
                    SLATE,
                    "tile",
                )
        elif self.n == "3077":
            # North frontage rises over the shorter Steeple axis.
            east = p.intersection(sh.box(-402, 690, -330, 780))
            west = p.intersection(sh.box(-500, 690, -440, 780))
            middle = (p - east).intersection(sh.box(-410.5, 690, -402, 733.11))
            self.block(west, 15.2, 5)
            self.block(((p - west) - east) - middle, h, 6, (158, 126, 100))
            self.block(middle, 15.217, 5)
            self.block(east, 9.88, 3)
        elif self.n == "3270":
            west = p.intersection(sh.box(-5, 11.22, 35, 45))
            middle = p.intersection(sh.box(35, 11.22, 65, 45))
            east = p.intersection(sh.box(83.8, -3, 99, 45))
            self.block(((p - west) - middle) - east, h, 4, EARTH, 1, 5.61, 0.62, BROWN)
            self.block(middle, 14.2, 4, EARTH, 0, 44.57, 0.55, BROWN)
            self.block(east, 12.91, 3, EARTH, 0, 90.9, 0.61, BROWN)
            # Raised west stair wing, following the diagonal of St Mary's Place.
            a, b = self.edges[0]
            u = (b - a) / np.linalg.norm(b - a)
            from shapely.affinity import affine_transform

            local = affine_transform(
                west, [u[0], u[1], -u[1], u[0], -a @ u, a[0] * u[1] - a[1] * u[0]]
            )
            self.angles.append((math.atan2(u[1], u[0]), *a))
            hip = sh.Polygon([(-25, -25), (5.53, 5.53), (-25, 36.06)])
            self.block(local - hip, h, 4, EARTH, 1, 5.53, 0.619, BROWN)
            prism(
                self,
                local.intersection(hip),
                -1.66,
                h,
                EARTH,
                "brick",
                axis=0,
                ridge=5.53,
                rise=0.619,
                roof=BROWN,
            )
            self.angles.pop()
            self.volumes[-1] = (west, h, 4)
        elif self.n == "3312":
            for x0, x1, z, k in [
                (-6, 24, h, 4),
                (24, 39, 13.16, 3),
                (39, 76, 11.84, 3),
            ]:
                self.block(
                    p.intersection(sh.box(x0, -8, x1, 19)),
                    z,
                    k,
                    EARTH,
                    1,
                    6.7,
                    0.473,
                    SLATE,
                )
        elif self.n == "3221":
            self.block(p, h, 1, (148, 95, 69), 1, 6.57, 0.177)
        else:
            self.block(p, h, 3, EARTH, 1, 4.52, 0.6)

    def rail(self, x, d, w, h=0.94, z=0):
        for a in (0.17, h):
            self.box(x, -d, z + a, w, 0.05, 0.05, INK, "paint")
        for a in np.linspace(-w / 2, w / 2, 1 + round(w / 0.53)):
            self.panel(x + a, d + 0.03, z - 0.03, 0.043, h + 0.056, INK)

    def arch(self, x, z, r, h, d, col):
        for a, b in pairwise(np.linspace(0, math.pi, 17)):
            self.poly(
                [
                    (x, -d, z),
                    (x + r * math.cos(a), -d, z + h * math.sin(a)),
                    (x + r * math.cos(b), -d, z + h * math.sin(b)),
                ],
                col,
                "brick",
            )

    def deanery(self, j, w, h, n, bottom, c, u):
        self.box(0, -0.158, h - 0.22, w + 0.65, 0.839, 0.236, METAL, "paint")
        if w < 2:
            return
        dz = (h - 0.46) / n
        front = self.n != "2651" and j == DEANERY[self.n]
        if bottom < 0.12:
            self.panel(0, 0.028, -0.61, w, dz + 0.77, SOOT, "brick")
        for k in range(n):
            if k * dz < bottom - 0.13:
                continue
            z = k * dz + 0.908
            if front:
                x = -w / 2 + 1.44
                wide = k >= n - 2
                if wide:
                    x += 0.987
                self.box(
                    x,
                    -0.318,
                    k * dz + 0.2,
                    4.39 if wide else 2.42,
                    0.655,
                    dz,
                    METAL,
                    "paint",
                )
                self.light(
                    x,
                    k * dz + 0.31,
                    4.08 if wide else 2.13,
                    dz - 0.19,
                    0.655,
                    SLATE,
                    4 if wide else 2,
                )
                self.light(w * 0.31, z, 0.89, 1.24, 0.072, SOOT, 1)
                if k >= n - 2:
                    self.light(w * 0.175, z, 0.89, 1.24, 0.072, SOOT, 1)
                continue
            count = max(1, round(w / 3.33))
            for i in range(count):
                x = w * ((i + 0.5) / count - 0.5)
                if w > 24 and i == 0 and self.n in {"2719", "2770", "2829"}:
                    self.light(x - 0.23, z, 2.56, 0.48, 0.059, INK, 2)
                elif w > 25 and i == count // 2 and k == 0:
                    self.light(x, 0.17, 2.39, 2.36, 0.083, INK, 3)
                    self.box(x, -0.665, 2.58, 3.1, 1.42, 0.16, SLATE, "paint")
                else:
                    self.light(x, z, min(1.11, w * 0.72), 1.16, 0.078, SOOT, 1)
                    if i % 4 == 2 and w / count > 3.04:
                        self.light(x + 1.038, z, 0.52, 1.16, 0.076, SOOT, 1)
        if front:
            self.box(
                0, -1.953, -0.531, w + 0.058, 0.375, 2.523, (148, 135, 112), "brick"
            )
            self.box(0, -1.953, 1.978, w + 0.114, 0.432, 0.09, PALE)
        elif self.n == "2719" and w > 36:
            self.hedge(-w * 0.22, 0.31 * w, 2.61)
            self.hedge(w * 0.251, 0.236 * w, 2.61)

    def chantry(self, j, w, h, n, bottom, c, u):
        if w < 1.587 or n < 2:
            return
        front = abs(u[1]) < 0.01 and u[0] > 0.9 and c[1] < 5
        dz = 3.09
        if n == 6:
            self.box(0, -0.127, 15.472, w + 0.415, 0.461, 0.238, SLATE, "paint")
            count = max(1, round(w / 1.68))
            for i in range(count):
                x = w * ((i + 0.5) / count - 0.5)
                self.light(x, 12.86, w / count - 0.053, 2.01, 0.064, PALE, 1)
                if i % 3 != 0:

                    def frame(z):
                        return 0.324 * (z - 15.71) - 0.051

                    for z, length, span, col, d in [
                        (16, 0.146e1, 1.05, INK, 0.012),
                        (16.119, 1.2, 0.82, PALE, 0.024),
                    ]:
                        self.poly(
                            [
                                (x + a * span, frame(b) - d, b)
                                for a, b in (
                                    (-0.5, z),
                                    (0.5, z),
                                    (0.5, z + length),
                                    (-0.5, z + length),
                                )
                            ],
                            col,
                            "paint",
                        )
        count = 3 if front else max(1, round(w / 4.417))
        for i in range(count):
            a = w / count
            x = (i + 0.5) * a - w * 0.5
            if front:
                self.panel(x, 0.029, 0.07, 0.792 * a, 6.56, LIGHT, "brick")
                self.arch(x, 6.629, 0.396 * a, 0.431, 0.029, LIGHT)
                if c[0] < 14 and i < 2:
                    self.panel(x, 0.071, -0.16, a * 0.99, 3.45, INK)
                    if i == 1:
                        self.panel(x, 0.078, 0.19, a * 0.93, 2.76, (120, 53, 45))
                        for z in np.arange(0.27, 2.9, 0.153):
                            self.panel(x, 0.088, z, a * 0.929, 0.028, SOOT)
                else:
                    self.light(x, 0.19, 0.736 * a, 2.947, 0.089, INK, 3)
            for k in range(1 if front else 0, min(4, n)):
                if dz * k < bottom - 0.15:
                    continue
                for side in (-1, 1) if a > 3 else (0,):
                    self.light(
                        x + side * a * 0.154,
                        dz * k + 1.068,
                        1.026,
                        1.735,
                        0.079,
                        WHITE,
                        1,
                    )
        if front and c[0] < 14:
            self.panel(0.326 * w, 0.085, 3.414, 1.237, 0.703, WHITE)
            self.lamp(-0.442 * w, 2.59)

    def balconies(self, j, w, h, n, bottom, c, u):
        if w < 2.02:
            return
        dz = h / n
        if w > 3:
            self.box(0, -0.08, h - 0.117, w, 0.189, 0.181, PALE)
        front = j == 16
        if bottom < 0.12:
            self.panel(0, 0.032, -0.29, w, dz + 0.39, (102, 76, 61), "brick")
        if front:
            self.panel(0, 0.039, dz, w, h - dz - 0.13, (201, 194, 174))
        for k in range(n):
            z = dz * k
            if z < bottom - 0.15:
                continue
            if front:
                self.light(0, z + 0.19, 4.713, 2.317, 0.091, PALE, 5)
                if k:
                    self.box(0, -0.836, z - 0.129, 5.03, 1.695, 0.161, (181, 163, 128))
                    self.rail(0, 1.649, 4.984, 1.054, z)
                for s in (-1, 1):
                    for x in (3.65, 5.119):
                        self.light(x * s, z + 0.811, 0.862, 1.498, 0.077, SOOT, 1)
            else:
                count = max(1, round(w / 3.366))
                for i in range(count):
                    x = w * ((i + 0.5) / count - 0.5)
                    self.light(x, z + 0.799, min(1.613, 0.69 * w), 1.443, 0.081, INK)
        if front:
            self.box(
                -w * 0.147, -2.449, -0.45, w * 0.624, 0.34, 1.45, (121, 78, 63), "brick"
            )
            self.hedge(-w * 0.154, w * 0.61, 1.85)
            self.panel(w * 0.282, 0.087, 1.58, 1.01, 0.729, WHITE)

    def kimber(self, j, w, h, n):
        e = 10.89 if n == 4 else 8.24
        dz = e / n
        if w < 2.33:
            return
        self.panel(0, 0.023, -0.23, w, 0.715, LIGHT, "brick")
        if j in (0, 6, 16, 19, 21, 25):
            self.box(0, -0.061, e, w, 0.268, 0.215, SLATE, "paint")
        has_stair = j in (0, 6, 18, 22, 25)
        count = max(1, round(w / 3.12))
        if has_stair and count % 2 == 0:
            count += 1
        for i in range(count):
            x = w * ((i + 0.5) / count - 0.5)
            tower = has_stair and i == count // 2
            if tower:
                self.box(x, -0.338, -0.28, 2.863, 0.789, e + 0.68, BRICK, "brick")
                for s in (-1, 1):
                    self.box(
                        x + s * 1.368,
                        -0.721,
                        0.31,
                        0.165,
                        0.074,
                        e + 0.031,
                        LIGHT,
                        "brick",
                    )
                    for z in np.arange(0.57, e, 0.355):
                        self.panel(
                            x + s * 1.231, 0.764, z, 0.264, 0.174, LIGHT, "brick"
                        )
                for d in (0.733, -0.89):
                    self.poly(
                        [
                            (x - 1.43, -d, e + 0.31),
                            (x + 1.43, -d, e + 0.31),
                            (x, -d, e + 2.283),
                        ],
                        BRICK,
                        "brick",
                    )
                for s in (-1, 1):
                    self.poly(
                        [
                            (x + s * 1.525, -0.86, e + 0.238),
                            (x, -0.86, e + 2.365),
                            (x, 3.02, e + 2.365),
                            (x + s * 1.525, 3.02, e + 0.238),
                        ],
                        BROWN,
                        "tile",
                    )
                    self.poly(
                        [
                            (x + s * 1.54, -0.874, e + 0.155),
                            (x, -0.874, e + 2.291),
                            (x, -0.874, e + 2.409),
                            (x + s * 1.54, -0.874, e + 0.341),
                        ],
                        PALE,
                        "paint",
                    )
            for k in range(n):
                if tower:
                    self.light(
                        x,
                        k * dz + 0.587,
                        1.622,
                        1.812 if k < 2 else 1.352,
                        0.761,
                        WHITE,
                        2,
                    )
                else:
                    self.light(
                        x,
                        k * dz + 0.726,
                        min(1.42, w / count * 0.731),
                        1.259,
                        0.072,
                        WHITE,
                        2,
                    )
        for k in range(1, n):
            self.panel(0, 0.041, k * dz - 0.13, w, 0.174, (198, 173, 132), "brick")
        if j == 0:
            self.hedge(0, w - 0.5, 1.91)
            self.rail(0, 4.446, w)
            self.lamp(-0.386 * w, 4.28)

    def moxon(self, j, w, h, n):
        e = {14.42: 10.752, 13.16: 9.26}.get(h, 8.218)
        if w < 1.96:
            return
        dz = e / n
        self.panel(0, 0.032, -0.53, w, dz + 0.53, SOOT, "brick")
        self.panel(0, 0.035, e - dz, w, dz - 0.145, LIGHT, "brick")
        if j not in (0, 14):
            self.box(0, -0.125, e - 0.237, w + 0.188, 0.35, 0.179, SLATE, "paint")
        if j == 0:
            self.poly(
                [
                    (-w * 0.5, -0.033, e - 0.02),
                    (w * 0.5, -0.033, e - 0.02),
                    (0, -0.033, h - 0.043),
                ],
                LIGHT,
                "brick",
            )
            self.panel(0, 0.044, dz, 5.71, 2 * dz, BRICK, "brick")
            self.arch(0, 3 * dz, 2.855, 3.68, 0.044, BRICK)
            self.arch(0, 3 * dz, 2.136, 2.84, 0.058, LIGHT)
            self.panel(0, 0.048, -0.48, 6.955, dz + 0.48, LIGHT, "brick")
            for side in (-1, 1):
                self.panel(side * 4.086, 0.043, 0.07, 2.46, dz * 3, SOOT, "brick")
                for k in range(n):
                    for row in (1.211, 4.083):
                        x = side * row
                        z = k * dz + 0.669
                        self.panel(x, 0.078, z - 0.207, 1.613, 1.795, LIGHT, "brick")
                        self.light(x, z, 1.315, 1.376, 0.091, WHITE, 2)
            self.hedge(0, 6.3, 1.32)
            self.rail(0, 2.171, w, 1.68)
            self.panel(0, 0.064, 1.695, 1.632, 0.615, WHITE)
        elif j == 1:
            self.panel(-0.665, 0.064, 1.19, 2.279, dz * 2.622, SOOT, "brick")
            for k in (1, 2):
                z = k * dz + 1.233
                self.ring(-0.67, -0.083, z, 0.61, 0.75, WHITE, 21)
                self.ring(-0.67, -0.077, z, 0.01, 0.627, GLASS, 21)
            self.light(0, 0.026, 2.645, 2.349, 0.089, SLATE, 3)
            self.box(0, -0.599, 2.538, 3.451, 1.238, 0.149, INK)
            self.panel(0, 0.105, 2.771, 1.873, 0.555, WHITE)
            self.box(0, -3.18, 0.869, 4.762, 0.109, 0.115, WHITE)
            for s in (-2, 0, 2):
                self.panel(s, 3.242, 0.877, 0.472, 0.114, RED)
            self.box(-2.5, -3.18, -0.21, 0.32, 0.35, 1.439, INK)
        else:
            count = max(1, round(w / 3.3))
            if j in (3, 7, 11, 17, 21, 25):
                self.panel(0, 0.038, 0.006, 2.477, dz * (n - 1), SOOT, "brick")
            for i in range(count):
                x = w * ((i + 0.5) / count - 0.5)
                for k in range(n):
                    self.light(x, k * dz + 0.729, 1.288, 1.28, 0.079, WHITE, 2)

    def chapel(self, j, w):
        if self.n == "3221":
            if j == 3:
                self.panel(2.391, 0.05, 2.77, 3.05, 0.829, WHITE)
                self.panel(2.391, 0.066, 3.165, 2.36, 0.141, (70, 92, 106))
                self.light(-2.889, 0.052, 1.527, 2.263, 0.079, SOOT, 2)
                self.rail(0.372, 1.478, w * 0.79)
            elif j in (1, 4):
                self.box(0, -0.03, 3.517, w, 0.13, 0.136, INK)
                for x in np.linspace(-w * 0.426, w * 0.426, 6):
                    self.light(x, 1.803, 1.631, 0.9, 0.066, INK, 2)
        elif j in (1, 3):
            side = 1 if self.n in ("3217", "3223") else -1
            for i in range(3):
                for s in (-1, 1):
                    x = 1.149 * s
                    if not i and j == 3 and side == s:
                        self.panel(x, 0.028, 0.05, 1.118, 2.224, INK)
                        self.light(x, 1.17, 0.619, 0.85, 0.059, WHITE, 1)
                        self.box(x, -0.317, 2.317, 1.617, 0.794, 0.162, PALE)
                    else:
                        self.light(x, 2.538 * i + 0.807, 1.405, 1.433, 0.067, WHITE, 2)
            self.box(0, -0.08, 7.967, w, 0.229, 0.15, INK)
            if j == 1:
                self.hedge(0, w - 0.043, 2.12)

    def frontage(self):
        self.massing()
        for j, w, h, n, bottom, c, u in self.surfaces():
            if self.n in DEANERY:
                self.deanery(j, w, h, n, bottom, c, u)
            elif self.n == "2868":
                self.chantry(j, w, h, n, bottom, c, u)
            elif self.n == "3077":
                self.balconies(j, w, h, n, bottom, c, u)
            elif j is not None:
                if self.n == "3270":
                    self.kimber(j, w, h, n)
                elif self.n == "3312":
                    self.moxon(j, w, h, n)
                else:
                    self.chapel(j, w)


def build(m, key):
    site = Halls(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
