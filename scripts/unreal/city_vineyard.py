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

    def surveyed(self):
        """Entrances from numbered exterior views. Keep each half within its own plot."""
        from old_holyrood import beam

        n, z, b = self.n, self.base, self.box
        hand = self.side
        w = self.width
        dx = hand * (w / 2 - 0.962)
        x = -hand * (w / 2 - 1.017)
        if n == 40:
            # This is the wider L-shaped half of the pair. Its original
            # left wing remains measured, only the party end appears at 39.
            x = 0.616
            self.light(-2.236, 0.051, z + 0.879, 1.501, 1.041, 2)
            self.light(-2.264, 0.055, z + 3.437, 1.516, 1.118, 2)
        if n == 33:
            self.frame = (77, 44, 35)
        if n == 27:
            self.frame = (63, 40, 34)
        if n == 37:
            self.door = (216, 208, 207)
        if n == 15:
            self.door = (79, 49, 42)
        if n == 13:
            self.door = (239, 232, 214)
        if n == 14:
            self.door = (80, 54, 43)
        if n == 36:
            self.door = (67, 57, 46)

        if n in (1, 15, 22, 39):
            edge = -hand * (w / 2 - 0.071)
            self.pole(
                edge,
                -0.093,
                0.048,
                z - 0.744,
                self.high - self.pitch * self.peak - 0.013,
                IVORY if n == 39 else SLATE,
                7,
            )
        for a, d, h, ww, c in (
            (x, 0.068, z + 0.938, 1.182, 1 if n in (22, 28) else 2),
            (x, 0.059, z + 3.477, 0.602, 1),
            (dx, 0.062, z + 3.484, 1.209, 1 if n == 22 else 2),
        ):
            opening(self, a, d, h, ww, 1.041, c, 1, self.frame)
            b(a, -d - 0.119, h - 0.114, ww + 0.173, 0.208, 0.058, IVORY, "ashlar")
            if n == 27:
                for sign in (-1, 1):
                    for off in np.arange(-1.32, 1.36, 0.225):
                        # Oblique lead came clipped at the perimeter.
                        yy0 = max(-0.513, off - ww * 0.573)
                        yy1 = min(0.513, off + ww * 0.573)
                        if yy1 - yy0 < 0.064:
                            continue
                        beam(
                            self,
                            (
                                a + sign * (yy0 - off) / 1.17,
                                -d - 0.107,
                                h + 0.521 + yy0,
                            ),
                            (
                                a + sign * (yy1 - off) / 1.17,
                                -d - 0.107,
                                h + 0.521 + yy1,
                            ),
                            0.008,
                            SLATE,
                            4,
                        )
        b(
            x,
            -0.061,
            z + 2.103,
            1.412,
            0.109,
            0.179,
            HEATH if self.role == "paint" else self.wall,
            "brick",
        )
        deep = 0.082
        if n == 39:
            # Individually enclosed porch at the lower right end. The
            # window looks down the drive, not towards adjoining No.40.
            deep = 1.118
            b(dx, -0.537, z - 0.783, 1.298, 1.138, 2.983, self.wall, "brick")
            self.angles.append((math.pi * 0.5, dx + 0.648, -0.513))
            opening(self, 0, 0.039, z + 0.949, 0.435, 0.871, 1, 1, IVORY)
            self.angles.pop()
            b(dx, -1.303, z - 0.734, 1.288, 0.479, 0.721, ASH, "stone")
            b(0.011, -0.114, z + 4.148, 0.191, 0.11, 0.227, (148, 42, 31), "paint")
        if n in (1, 13, 14, 15, 16, 21, 22, 27, 28, 33, 37):
            # Lighter spine directly between each pair of doors. At the
            # two projecting corners the neighbour's return forms the side.
            centre = hand * (w / 2 - 0.071)
            b(
                centre,
                -0.246,
                z - 0.376,
                0.127,
                0.566,
                2.615,
                self.wall if n in (1, 13, 14, 37) else IVORY,
                self.role,
            )
        if n in (13, 14, 21, 22):
            p = dx - hand * 0.599
            self.ring(p, -0.135, z + 1.217, 0.012, 0.077, IVORY, 14)
            b(p, -0.107, z + 1.539, 0.111, 0.109, 0.089, SLATE, "paint")
        if n in (21, 22):
            b(dx, -0.149, z + 2.058, 0.227, 0.09, 0.073, DARK, "paint")
        if n == 21:
            opening(self, dx + 0.624, 0.14, z + 0.961, 0.124, 0.948, 1, 1, DARK)
        if n == 22:
            # Glazed roundel in the upper field of the cream door.
            b(dx - 0.861, -0.179, z + 1.817, 0.119, 0.138, 0.223, DARK, "paint")
        trim = IVORY if n not in (14, 15, 27, 33) else self.door
        b(dx, -deep, z - 0.125, 1.033, 0.167, 2.252, trim)
        b(dx, -deep - 0.078, z + 0.022, 0.901, 0.119, 2.018, self.door, "paint")
        if n in (13, 27, 33):
            for side in (-1, 1):
                opening(
                    self,
                    dx + 0.143 * side,
                    deep + 0.186,
                    z + 1.041,
                    0.124,
                    0.737,
                    1,
                    1,
                    self.door,
                )
        if n in (21, 22, 39):
            rr = 0.195 if n == 22 else 0.233
            if n != 22:
                opening(
                    self, dx, deep + 0.189, z + 0.914, 0.423, 0.563, 1, 1, self.door
                )
            # Bring the round glass flush to either the plain leaf
            # or the outer surface of the lower rectangular light.
            inset = 0.149 if n == 22 else 0.306
            if n != 22:
                b(dx, -deep - 0.195, z + 1.481, 0.463, 0.152, 0.161, self.door, "paint")
            self.ring(dx, -deep - inset, z + 1.434, 0.01, rr, (77, 90, 96), 18)
            self.ring(
                dx, -deep - inset - 0.012, z + 1.434, rr - 0.013, rr + 0.023, IVORY, 18
            )
        if n == 37:
            b(dx, -deep - 0.158, z + 0.695, 0.192, 0.052, 0.211, DARK, "paint")
        b(dx, -deep - 0.151, z + 0.839, 0.221, 0.048, 0.056, BRASS)
        b(dx + hand * 0.329, -deep - 0.152, z + 0.944, 0.053, 0.049, 0.117, BRASS)
        single = n in (1, 36, 39, 40)
        cx = dx if single else hand * (w / 2 - 0.836)
        sw = 1.526 if single else 1.665
        depth = 1.382 if n == 39 else 1.05
        fascia = SLATE if n in (1, 13, 14, 15, 16, 27, 33) else IVORY
        if n == 22:
            fascia = (191, 169, 142)
        for j in range(6):
            b(
                cx,
                -depth + (j + 0.48) * depth / 6,
                z + 2.236 + j * 0.099,
                sw,
                depth / 6 + 0.028,
                0.121,
                TILES if n != 1 else SLATE,
                "tile",
            )
        b(cx, -depth, z + 2.189, sw, 0.107, 0.116, fascia)
        for sign in (-1, 1) if single else (-hand,):
            xa = cx + sign * (sw / 2 - 0.063)
            b(xa, -depth * 0.494, z + 2.119, 0.083, depth, 0.126, fascia)
            if n != 39:
                beam(
                    self,
                    (xa, -0.097, z + 1.681),
                    (xa, -depth + 0.067, z + 2.192),
                    0.048,
                    fascia,
                    5,
                )
        if n == 37:
            # Trellis fixed below the white light. Lower fencing does not
            # extend into the footpath.
            for j in range(5):
                a = x - 0.596 + j * 0.221
                beam(
                    self,
                    (a, -0.097, z + 0.012),
                    (a + 0.387, -0.097, z + 0.74),
                    0.023,
                    HEATH,
                    4,
                )
                beam(
                    self,
                    (a, -0.101, z + 0.74),
                    (a + 0.387, -0.101, z + 0.012),
                    0.023,
                    HEATH,
                    4,
                )
        if n == 39:
            # Step down from the white outer leaf to meet the pitched drive.
            for i in range(4):
                y = -1.734 - i * 0.351
                top = max(self.surface(dx, y) + 0.032, z - 0.115 - i * 0.103)
                b(dx, y, top - 0.541, 1.286, 0.355, 0.537, ASH, "stone")
        else:
            self.approach(dx)

    def draw(self):
        n = self.n
        if n == 21:
            self.wall = (207, 208, 189)
        if n in (1, 13, 14, 36, 37):
            self.wall = (164, 94, 69)
        if n in (39, 40):
            self.wall = (162, 100, 67)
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
        if self.n in (1, 13, 14, 15, 16, 21, 22, 27, 28, 33, 36, 37, 39, 40):
            self.surveyed()
        else:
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
