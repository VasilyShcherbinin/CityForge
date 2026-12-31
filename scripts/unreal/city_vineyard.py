"""Vineyard Close. Follow the pedestrian fronts even when the car park is nearer."""

import json
import math
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    BRASS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
    House,
    roof,
)
from port_harbour import opening
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/vineyard.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Home(House):
    def __init__(self, row, s):
        p = np.array(row["outline"][0])
        a, b = (p[2], p[3]) if s["face"] == "East" else (p[0], p[1])
        self.width = np.linalg.norm(b - a)
        self.u = (b - a) / self.width
        self.v = np.array([-self.u[1], self.u[0]])
        self.origin = (a + b) / 2
        self.q = (p - self.origin) @ np.stack((self.u, self.v)).T
        Site.__init__(self, *self.origin, row["ground"], math.atan2(*self.u[::-1]))
        self.n = n = s["number"]
        self.side = s["hand"]
        self.wall = {
            "brick": (170, 89, 62),
            "blue": (147, 173, 199),
            "cream": (218, 209, 185),
        }[s["wall"]]
        self.role = "brick" if s["wall"] == "brick" else "paint"
        self.door = {
            "white": WHITE,
            "dark": (52, 49, 47),
            "navy": (47, 55, 69),
            "green": (51, 99, 72),
            "brown": (97, 67, 48),
            "red": (138, 54, 40),
            "timber": (154, 93, 49),
        }[s["door"]]
        self.frame = (74, 48, 34) if n in (26, 27, 32, 33, 34, 35) else FRAME
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            row, "0", self.q, self.v, self.origin
        )
        self.base = max(-0.36, min(0.54, self.surface(0, -0.616) + 0.128))
        if n <= 9:
            self.base = 14.76 - self.z
        elif "landing" in s:
            self.base = s["landing"] - self.z

    def approach(self, dx):
        b = self.box
        z = self.base
        n = self.n
        # Walk down to the outer footway, keeping each step above the sloped terrain.
        reach = 5.734 if n <= 9 else 2.947 if n not in (29, 30, 31) else 1.964
        count = math.ceil(reach / 0.33)
        step = reach / count
        previous = z
        z0 = z + 0.817
        for j in range(count):
            v = -(j + 0.5) * step
            top = max(self.surface(dx, v) + 0.063, z - 0.159 * j)
            if j < 2:
                top = z
            if abs(top - previous) < 0.042:
                top = previous
            previous = top
            b(
                dx,
                v,
                top - 0.542,
                1.187,
                step + 0.002,
                0.54,
                ASH if n != 7 else (153, 82, 58),
                "stone",
            )
            if n in (6, 7, 8, 9):
                x = dx + self.side * 0.646
                if j % 3 == 0:
                    self.pole(x, v, 0.021, top - 0.378, top + 0.816, SLATE, 7)
                if j:
                    for k in range(6):
                        self.poly(
                            [
                                (
                                    x + 0.024 * math.cos(h * math.pi / 3),
                                    y,
                                    t + 0.024 * math.sin(h * math.pi / 3),
                                )
                                for y, t, h in [
                                    (v + step, z0, k),
                                    (v, top + 0.817, k),
                                    (v, top + 0.817, k + 1),
                                    (v + step, z0, k + 1),
                                ]
                            ],
                            SLATE,
                        )
                z0 = top + 0.817
        if n in (9, 17, 18, 29, 30, 37):
            x = -self.side * (self.width / 2 - 0.085)
            for k in range(18):
                y = -0.097 - k * 0.149
                b(
                    x,
                    y,
                    self.surface(x, y) - 0.203,
                    0.088,
                    0.143,
                    1.168 if n == 9 else 0.889,
                    HEATH,
                    "paint",
                )

    def front(self):
        b = self.box
        n, z, side = self.n, self.base, self.side
        w = self.width
        trim = (127, 75, 57) if self.role == "paint" else self.wall
        dx = side * (w / 2 - 0.961)
        x = -side * (w / 2 - 1.019)
        if n == 25:
            # Blue end wing reaches into the front garden beside the porch.
            b(x, -1.279, z - 0.721, 1.924, 2.638, 3.087, self.wall, "paint")
            self.light(x, 2.641, z + 0.935, 0.795, 1.079)
            for j in range(12):
                b(
                    x,
                    -2.645 + j * 0.231,
                    z + 2.285 + j * 0.083,
                    2.021,
                    0.252,
                    0.109,
                    TILES,
                    "tile",
                )
            b(x, -2.757, z + 2.217, 2.026, 0.112, 0.116, IVORY)
        else:
            self.light(x, 0.064, z + 0.894, 1.199, 1.106)
            b(x, -0.073, z + 2.112, 1.475, 0.12, 0.173, trim, "brick")
        self.light(x, 0.056, z + 3.422, 0.589, 1.126, 1)
        self.light(dx, 0.069, z + 3.416, 1.207, 1.138)
        deep = 0.619 if n in (11, 12, 30, 31) else 0.083
        if deep > 0.1:
            b(dx, -deep / 2, z - 0.344, 1.519, deep, 2.546, self.wall, self.role)
        b(dx, -deep, z - 0.127, 1.019, 0.155, 2.239, FRAME)
        b(dx, -deep - 0.071, z + 0.02, 0.904, 0.119, 2.007, self.door, "paint")
        if n in (4, 7, 18, 27, 28, 29, 30, 31, 37, 38):
            opening(self, dx, deep + 0.144, z + 1.164, 0.609, 0.708, 2, 1, self.door)
        b(dx, -deep - 0.147, z + 0.884, 0.242, 0.039, 0.057, BRASS)
        b(dx + side * 0.331, -deep - 0.158, z + 0.961, 0.062, 0.048, 0.123, BRASS)
        # Half of the common tiled hood above the pair of entrance doors.
        cx = side * (w / 2 - 0.841)
        if n in (10, 29, 36, 39, 40, 1):
            cx = dx
        for j in range(6):
            b(
                cx,
                -1.092 + j * 0.193,
                z + 2.231 + j * 0.093,
                1.677,
                0.221,
                0.116,
                TILES if n >= 10 else SLATE,
                "tile",
            )
        b(cx, -1.131, z + 2.175, 1.681, 0.122, 0.107, IVORY)
        b(cx - side * 0.738, -0.478, z + 2.058, 0.077, 0.979, 0.131, IVORY)
        self.approach(dx)

    def draw(self):
        q = self.q
        shape = sh.Polygon(q)
        prism(
            self,
            shape.intersection(sh.box(-25, -1, 25, self.cut)),
            -1.82,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            TILES,
        )
        if self.cut < q[:, 1].max() - 0.1:
            prism(
                self,
                shape.intersection(sh.box(-25, self.cut, 25, 20)),
                -1.82,
                self.back,
                self.wall,
                self.role,
                roof=SLATE,
            )
        eave = self.high - self.pitch * self.peak
        self.box(0, -0.048, eave - 0.095, self.width, 0.23, 0.119, IVORY)
        self.box(0, -0.148, eave - 0.018, self.width, 0.151, 0.103, DARK)
        self.front()
        rear = q[:, 1].max()
        self.angles.append((math.pi, 0, rear))
        self.light(-0.633, 0.085, 0.901, 1.437, 1.172)
        self.box(1.03, -0.087, -0.18, 0.966, 0.182, 2.27, self.door, "paint")
        if self.cut > rear - 0.1:
            self.light(0, 0.089, 3.402, 1.556, 1.212)
        self.angles.pop()


def build(m, key):
    home = Home(rows()[key], REGISTER[key])
    home.draw()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
