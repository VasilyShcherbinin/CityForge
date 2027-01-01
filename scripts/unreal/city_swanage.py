"""Swanage Close. Five terraces with distinct entrance and cladding systems."""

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
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
    House,
)
from city_laurel import driveway
from city_manor import shrub
from port_harbour import opening as framed_opening
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/swanage.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BUFF = (186, 149, 103)
PALE = (215, 216, 210)
RED = (169, 52, 44)


@cache
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


def opening(m, x, d, z, w, h, n, r, c):
    m.backing(x, d, z, w, h)
    framed_opening(m, x, d, z, w, h, n, r, c)


class Court(House):
    def __init__(self, row, s):
        p = np.asarray(row["outline"][0])
        i = s["edge"]
        a, b = p[i : i + 2]
        self.width = np.linalg.norm(b - a)
        self.u = (b - a) / self.width
        self.v = np.array([-self.u[1], self.u[0]])
        self.origin = (a + b) / 2
        self.q = (p - self.origin) @ np.stack((self.u, self.v)).T
        Site.__init__(self, *self.origin, row["ground"], math.atan2(*self.u[::-1]))
        self.n = n = s["number"]
        self.side = s["hand"]
        self.frame = FRAME
        self.wall = (
            (108, 82, 74)
            if 9 <= n <= 17
            else (74, 94, 111)
            if n == 23
            else (220, 191, 151)
            if n == 35
            else BUFF
        )
        self.role = "paint" if n in (23, 35) else "brick"
        self.door = {
            7: RED,
            16: (164, 66, 33),
            17: (37, 88, 69),
            23: DARK,
            34: (46, 82, 61),
        }.get(n, WHITE)
        fit = s["roof_fit"]
        self.cut = fit["cut"]
        self.peak = fit["axis"]
        self.pitch = fit["slope"]
        self.high = fit["ridge"] - row["ground"]
        self.back = fit["return_odn"] - row["ground"]
        self.base = max(-0.37, min(self.surface(0, -0.415) + 0.114, 0.49))

    def facade(self):
        n, z, side, w = self.n, self.base, self.side, self.width
        b = self.box
        eave = self.high - self.pitch * self.peak
        if n == 35:
            self.end_canopy(eave + 1.976 * self.pitch)
            driveway(self, w - 0.119, 5.45, ASH)
            return
        b(0, -0.087, eave - 0.145, w, 0.251, 0.206, IVORY)
        b(0, -0.207, eave + 0.011, w, 0.131, 0.119, DARK)
        if n > 7:
            tint = (
                (87, 70, 59)
                if 18 <= n <= 26
                else (161, 178, 176)
                if n in (27, 28, 30)
                else PALE
            )
            tile = 18 <= n <= 26
            count = 13 if tile else 17
            step = (eave - 0.15 - z - 2.31) / count
            for i in range(count):
                b(
                    0,
                    -0.063,
                    z + 2.31 + i * step,
                    w - 0.058,
                    0.155,
                    step - 0.008,
                    tint,
                    "tile" if tile else "paint",
                )
            b(0, -0.107, z + 2.249, w, 0.145, 0.068, IVORY)
            if tile or n == 34:
                b(
                    side * (w / 2 - 0.114),
                    -0.153,
                    -0.52,
                    0.227,
                    0.391,
                    eave + 0.721,
                    BUFF,
                    "brick",
                )
        x = -side * 1.233
        dx = side * 1.502
        full = n in (1, 3, 5, 9, 10, 13, 15, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34)
        if n in (1, 2, 3, 9, 16):
            self.court_panel(z)
        elif n in (15, 30):
            self.paired_sashes(z)
        else:
            if full:
                b(x, -0.161, z + 2.09, 1.579, 0.091, 0.993, PALE, "paint")
            self.light(
                x,
                0.199,
                z + (0.22 if full and n > 7 else 0.893),
                1.481 if full else 1.365,
                1.843 if full and n > 7 else 1.202,
            )
            self.light(
                x,
                0.188,
                z + (3.012 if full else 3.417),
                1.482 if full else 1.336,
                1.464 if full else 0.974,
            )
        self.light(dx, 0.192, z + 3.681, 1.137, 0.647)
        porch = n == 7
        depth = 0.812 if porch else 0.157
        if porch:
            b(dx, -0.397, z - 0.115, 1.29, 0.818, 2.431, RED, "paint")
            b(dx, -0.44, z + 2.289, 1.336, 0.966, 0.245, RED, "paint")
            b(dx, -0.94, z + 2.324, 1.041, 0.041, 0.127, IVORY)
        b(dx, -0.06, z - 0.133, 1.132, 0.234, 2.24, self.door)
        b(dx, -depth, z - 0.104, 1.195, 0.156, 2.243, RED if porch else WHITE, "paint")
        b(dx, -depth - 0.113, z + 0.012, 0.919, 0.134, 2.018, self.door, "paint")
        if n != 23:
            opening(
                self,
                dx,
                depth + 0.19,
                z + (0.267 if porch else 1.223),
                0.736,
                1.643 if porch else 0.592,
                3 if porch else 2,
                6 if porch else 1,
                self.door,
            )
        b(dx + side * 0.344, -depth - 0.255, z + 0.931, 0.078, 0.066, 0.112, BRASS)
        self.court_entry(z)
        if n == 16:
            b(0.437, -0.133, z - 0.044, 0.918, 0.234, 2.312, WHITE, "paint")
            for i in range(11):
                b(
                    2.263,
                    -0.211,
                    z + 0.037 + i * 0.195,
                    0.604,
                    0.102,
                    0.156,
                    WHITE,
                    "paint",
                )
        if n == 29:
            b(-2.21, -0.149, z - 0.137, 1.019, 0.244, 2.422, IVORY, "paint")
            b(-2.222, -0.251, z + 0.049, 0.808, 0.157, 1.95, WHITE, "paint")
            b(-0.658, -0.142, z - 0.047, 0.802, 0.226, 2.282, WHITE, "paint")
            opening(self, -0.647, 0.297, z + 1.063, 0.659, 0.998, 1, 1, WHITE)
            b(-1.437, -0.192, z - 0.213, 2.781, 0.433, 0.243, (125, 58, 45), "brick")
        if not porch:
            b(dx, -depth - 0.231, z + 0.841, 0.266, 0.032, 0.062, BRASS)
        b(dx, -depth - 0.224, z - 0.447, 1.421, 0.614, 0.46, ASH, "stone")
        driveway(
            self,
            w - 0.119,
            5.45,
            (163, 101, 77) if n == 1 else (194, 179, 147) if n == 7 else ASH,
        )
        for i in range(10):
            y = -0.274 - i * 0.545
            if n in (1, 2):
                x0 = -w / 2 + 0.114
                b(
                    x0,
                    y,
                    self.surface(x0, y) - 0.238,
                    0.198,
                    0.545,
                    0.642,
                    BUFF,
                    "brick",
                )

    def light(self, x, d, z, w, h, count=2):
        self.backing(x, d, z, w, h)
        super().light(x, d, z, w, h, count)

    def backing(self, x, d, z, w, h):
        # The imported frames project ahead of brick and cladding. Give each a
        # deep reveal into its supporting wall, including sloping footprint edges.
        self.box(x, -d * 0.48 + 0.053, z - 0.047, w + 0.11, d + 0.161, h + 0.097, FRAME)

    def court_panel(self, z):
        n, b = self.n, self.box
        if n == 1:
            # Tall paired casement behind a slim Juliet rail.
            x = -1.292
            opening(self, x, 0.151, z + 0.836, 1.353, 1.228, 2, 1, WHITE)
            opening(self, x, 0.147, z + 2.727, 1.342, 1.917, 2, 2, WHITE)
            for a in (-0.688, 0.688):
                b(x + a, -0.319, z + 2.626, 0.039, 0.104, 1.266, ASH)
            b(x, -0.369, z + 3.786, 1.648, 0.057, 0.068, IVORY)
            self.pole(self.width / 2 - 0.064, -0.138, 0.049, -0.092, 5.131, IVORY)
        elif n in (9, 16):
            x = 1.373 if n == 9 else -1.281
            opening(self, x, 0.194, z + 0.984, 1.444, 1.187, 2, 1, WHITE)
            b(x, -0.139, z + 0.042, 1.588, 0.276, 0.889, WHITE)
            if n == 16:
                opening(self, x, 0.184, z + 2.652, 1.436, 1.752, 2, 2, WHITE)
            else:
                b(x, -0.135, z + 2.576, 1.604, 0.234, 0.761, WHITE)
                opening(self, x, 0.19, z + 3.364, 1.448, 1.036, 2, 1, WHITE)
            b(x, -0.215, z - 0.15, 1.732, 0.409, 0.342, (130, 86, 69), "stone")
        else:
            x = 1.379 if n == 2 else -1.379
            opening(self, x, 0.169, z + 0.96, 1.381, 1.178, 2, 1, WHITE)
            b(x, -0.158, z + 0.054, 1.531, 0.19, 0.846, IVORY)
            b(x, -0.155, z + 2.657, 1.541, 0.192, 0.787, WHITE)
            opening(self, x, 0.164, z + 3.499, 1.361, 1.143, 2, 1, WHITE)
            b(x + 0.342, -0.278, z + 4.294, 0.684, 0.056, 0.043, WHITE)

    def court_entry(self, z):
        n, b = self.n, self.box
        if n in (1, 2):
            s = self.side
            # Shared pair around the downpipe, low red infill to the neighbour.
            b(s * 0.521, -0.105, z - 0.019, 0.871, 0.255, 2.231, WHITE)
            opening(self, s * 0.521, 0.229, z + 1.278, 0.717, 0.761, 1, 2, WHITE)
            b(
                s * 0.521,
                -0.198,
                z - 0.1,
                0.903,
                0.237,
                1.312,
                BUFF if n == 1 else RED,
                "brick" if n == 1 else "paint",
            )
            b(s * 2.212, -0.116, z - 0.043, 0.563, 0.224, 2.248, WHITE)
            opening(self, s * 2.212, 0.188, z + 0.982, 0.384, 1.117, 1, 1, WHITE)
            b(s * 1.623, -0.492, z - 0.011, 1.785, 0.458, 0.097, (139, 78, 64), "brick")
        elif n in (9, 22, 23, 24, 25):
            x = self.side * 2.176
            b(x, -0.148, z - 0.106, 0.745, 0.317, 2.369, WHITE)
            if n in (24, 25):
                for i in range(8):
                    b(
                        x,
                        -0.296,
                        z + 0.128 + i * 0.252,
                        0.736,
                        0.073,
                        0.217,
                        (69, 131, 62) if n == 24 else (48, 77, 134),
                        "paint",
                    )
            elif n == 9:
                opening(self, x, 0.291, z + 1.184, 0.669, 0.952, 1, 1, WHITE)
            else:
                for j in range(3):
                    b(
                        x,
                        -0.297,
                        z + 0.099 + j * 0.684,
                        0.659,
                        0.109,
                        0.622,
                        IVORY,
                        "paint",
                    )
            if n == 23:
                b(-1.5, -0.329, z + 0.22, 0.813, 0.083, 1.764, DARK, "paint")
                for i in range(3):
                    zz = z + 0.565 + i * 0.559
                    self.poly(
                        [
                            (-1.503 + dx, -0.388, zz + dz)
                            for dx, dz in (
                                (0, -0.188),
                                (0.144, 0),
                                (0, 0.188),
                                (-0.144, 0),
                            )
                        ],
                        (79, 99, 104),
                        "glass",
                    )
            if n == 24:
                b(
                    0.301,
                    -0.147,
                    z + 0.14,
                    0.742,
                    0.187,
                    2.091,
                    (186, 154, 118),
                    "paint",
                )
                for j in range(6):
                    b(0.305, -0.267, z + 0.321 + j * 0.314, 0.717, 0.065, 0.029, IVORY)
                for j in range(3):
                    b(0.04 + j * 0.263, -0.254, z + 0.165, 0.024, 0.063, 2.028, IVORY)

    def paired_sashes(self, z):
        """Distinguish the vertically ribbed lower panel at 15 from the plain infill at 30."""
        b = self.box
        if self.n == 15:
            x = 1.438
            opening(self, x, 0.192, z + 1.043, 1.479, 1.116, 2, 1, WHITE)
            b(x, -0.158, z + 0.053, 1.636, 0.196, 0.93, WHITE)
            for i in range(19):
                b(
                    x + (i - 9) * 0.076,
                    -0.258,
                    z + 0.093,
                    0.068,
                    0.057,
                    0.84,
                    (126, 144, 132),
                    "paint",
                )
            opening(self, x, 0.203, z + 2.672, 1.469, 1.612, 2, 1, WHITE)
            b(x, -0.322, z + 3.438, 1.516, 0.048, 0.053, WHITE)
            self.pole(self.width / 2 - 0.065, -0.217, 0.052, -0.16, 4.746, WHITE)
        else:
            x = -1.337
            for level in (z + 0.069, z + 2.816):
                b(x, -0.159, level, 1.733, 0.208, 0.847, WHITE)
                b(x, -0.271, level + 0.045, 1.586, 0.036, 0.724, PALE)
                opening(self, x, 0.203, level + 0.899, 1.563, 1.129, 2, 1, WHITE)
                b(x + 0.394, -0.322, level + 1.696, 0.789, 0.05, 0.068, WHITE)
            self.pole(-self.width / 2 + 0.082, -0.199, 0.047, -0.16, 5.387, WHITE)

    def forecourt(self):
        """Small planted strips visible against the shared walls."""
        b = self.box
        if self.n == 15:
            z = self.surface(1.414, -0.553) + 0.061
            b(1.414, -0.52, z, 1.114, 0.372, 0.188, (93, 74, 66), "paint")
            for i in range(4):
                shrub(
                    self,
                    0.979 + 0.278 * i,
                    0.52,
                    z + 0.155,
                    0.154,
                    0.175 + 0.029 * (i % 2),
                )
        if self.n == 30:
            x = -1.456
            for j in range(6):
                y = -0.168 - j * 0.313
                b(
                    x,
                    y,
                    self.surface(x, y) - 0.156,
                    2.369,
                    0.317,
                    0.239,
                    (82, 103, 54),
                    "plain",
                )
                for i in range(2):
                    py = y + 0.151 * i
                    b(
                        -2.681,
                        py,
                        self.surface(-2.681, py) - 0.07,
                        0.041,
                        0.119,
                        0.729,
                        IVORY,
                    )
            for dz in (0.214, 0.483):
                b(
                    -2.647,
                    -0.939,
                    self.surface(-2.647, -0.939) + dz,
                    0.041,
                    1.871,
                    0.064,
                    IVORY,
                )
            for x, r, h in (
                (-2.347, 0.321, 0.956),
                (-2.068, 0.212, 0.438),
                (-0.941, 0.224, 0.447),
            ):
                shrub(self, x, 0.42, self.surface(x, -0.42) + 0.071, r, h)

    def garden(self):
        """Local positive X now points to the viewer's right when standing in the rear garden."""
        b = self.box
        eave = self.high - self.pitch * (self.cut - self.peak)
        b(0, -0.041, eave - 0.163, self.width, 0.162, 0.181, IVORY)
        b(0, -0.126, eave - 0.025, self.width, 0.083, 0.072, DARK)
        if self.n == 7:
            opening(self, -1.44, 0.111, 4.195, 0.738, 0.546, 2, 1, WHITE)
            opening(self, 1.183, 0.112, 3.868, 1.49, 1.148, 2, 1, WHITE)
            b(1.183, -0.229, 4.649, 1.568, 0.049, 0.045, WHITE)
            opening(self, 1.135, 0.107, 0.181, 1.657, 1.891, 4, 4, WHITE)
            return
        if self.n == 6:
            self.pole(-2.85, -0.117, 0.051, -0.114, eave, WHITE)
            opening(self, -0.964, 0.108, 3.886, 1.488, 1.159, 2, 1, WHITE)
            b(-1.344, -0.227, 4.693, 0.773, 0.053, 0.048, WHITE)
            opening(self, 1.386, 0.111, 4.119, 0.714, 0.675, 1, 1, WHITE)
            b(1.386, -0.228, 4.464, 0.742, 0.053, 0.036, WHITE)
            self.pole(2.258, 0.149, 0.029, eave - 0.169, eave + 0.855, DARK, 8)
            for j in range(3):
                b(2.26, 0.213 * j, eave + 0.623, 0.396, 0.037, 0.029, DARK)
            b(2.26, 0.20, eave + 0.606, 0.036, 0.501, 0.064, DARK)
            # White boards terminate at the party seam. Do not fence off the path beyond.
            for i in range(8):
                b(-2.819, -0.362, -0.073 + i * 0.212, 0.057, 0.739, 0.201, PALE)
            b(-2.813, -0.698, -0.247, 0.091, 0.078, 1.955, ASH)
        else:
            side = self.side
            x = side * 1.416
            for i in range(15):
                step = (eave - 2.445) / 15
                b(
                    0,
                    -0.053,
                    2.303 + i * step,
                    self.width - 0.074,
                    0.157,
                    step - 0.012,
                    PALE,
                    "paint",
                )
            b(x, -0.155, 2.57, 1.549, 0.147, 0.938, IVORY)
            opening(self, x, 0.189, 3.50, 1.399, 1.181, 2, 1, WHITE)
            b(x, -0.314, 4.249, 1.433, 0.054, 0.054, WHITE)
            if self.n == 11:
                self.pole(-2.843, -0.181, 0.053, -0.109, eave, DARK)
        self.light(self.side * 1.051, 0.104, 0.897, 1.642, 1.143)

    def end_gable(self):
        b = self.box
        # The side of 31 is blind. Keep the timber return tight to the wall.
        eave = self.high - self.pitch * self.peak
        for i in range(2):
            b(-2.939, 3.956, 2.637 + i * 0.564, 0.052, 7.896, 0.029, DARK)
        for a, c in ((0.0, self.peak), (self.peak, 7.88)):
            z1 = self.high - self.pitch * abs(a - self.peak)
            z2 = self.high - self.pitch * abs(c - self.peak)
            self.poly(
                [
                    (-2.951, a, z1),
                    (-2.951, c, z2),
                    (-2.951, c, z2 - 0.124),
                    (-2.951, a, z1 - 0.124),
                ],
                DARK,
                "paint",
            )
        timber = (57, 78, 61)
        for i in range(34):
            y = 0.647 + i * 0.148
            b(-2.933, y, -0.13, 0.095, 0.133, 1.894, timber, "paint")
        for y in (0.66, 2.29, 3.89, 5.48):
            b(-2.98, y, -0.174, 0.123, 0.135, 1.967, (73, 88, 71), "paint")
        for z in (0.243, 1.46):
            b(-2.979, 3.088, z, 0.072, 4.92, 0.105, timber, "paint")
        self.pole(-2.846, 7.849, 0.029, eave - 0.634, eave + 0.54, DARK, 8)
        b(-2.846, 7.849, eave + 0.517, 0.036, 0.486, 0.035, DARK)

    def end_canopy(self, eave):
        """35 has a short room and a full-width canopy ahead of the upper wall."""
        b = self.box
        w, z = self.width, self.base
        b(-w / 2 + 1.053, 0.962, z - 0.578, 2.084, 2.014, 2.982, self.wall, "paint")
        self.angles.append((math.pi / 2, -1.053, 1.284))
        b(0, -0.036, z - 0.107, 1.201, 0.194, 2.227, IVORY)
        b(0, -0.16, z, 0.962, 0.127, 2.027, WHITE, "paint")
        opening(self, 0, 0.216, z + 1.21, 0.747, 0.601, 2, 1, WHITE)
        b(0, -0.245, z + 0.876, 0.254, 0.061, 0.039, BRASS)
        self.angles.pop()
        self.light(-2.032, 0.104, z + 1.125, 0.822, 0.869, 1)
        for i in range(13):
            b(
                0.0,
                -0.042 + 0.161 * i,
                z + 2.288 + 0.039 * i,
                w,
                0.183,
                0.081,
                TILES,
                "tile",
            )
        b(0, -0.157, z + 2.197, w, 0.098, 0.146, IVORY)
        b(w / 2 - 0.162, 0.107, z - 0.282, 0.132, 0.123, 2.652, DARK)
        self.angles.append((0, 0, 1.976))
        b(0, -0.053, eave - 0.16, w, 0.167, 0.218, IVORY)
        b(0, -0.136, eave + 0.02, w, 0.108, 0.119, DARK)
        for i in range(16):
            step = (eave - z - 2.836) / 16
            b(
                0,
                -0.047,
                z + 2.704 + i * step,
                w - 0.076,
                0.141,
                step - 0.014,
                RED,
                "tile",
            )
        for x in (-1.215, 1.423):
            opening(self, x, 0.14, z + 3.406, 1.237, 0.894, 2, 1, WHITE)
        self.light(1.572, 0.121, z + 0.981, 1.279, 1.042)
        self.light(-0.35, 0.134, z + 1.241, 0.622, 0.681, 1)
        self.angles.pop()

    def return_lights(self):
        b = self.box
        n = self.n
        self.angles.append((math.pi, 0, self.cut))
        if n in (6, 7, 11, 12):
            self.garden()
        else:
            self.light(self.side * 0.891, 0.063, 3.417, 1.553, 1.102)
            if n not in (16, 35):
                self.light(self.side * 1.06, 0.064, 0.922, 1.665, 1.114)
        self.angles.pop()
        if n == 1:
            # Flush rooflight over the kitchen under a side-falling pitch.
            def pane(left, right, y0, y1, dz, c, role):
                self.poly(
                    [
                        (x, y, self.back - (2.94 - x) * 0.347 + dz)
                        for x, y in ((left, y0), (right, y0), (right, y1), (left, y1))
                    ],
                    c,
                    role,
                )

            pane(0.512, 1.662, 9.572, 11.243, 0.027, IVORY, "paint")
            pane(0.587, 1.587, 9.645, 11.172, 0.047, DARK, "glass")
            self.angles.append((-math.pi / 2, -0.206, 10.444))
            self.light(0, 0.078, 1.103, 1.891, 1.031, 3)
            self.angles.pop()
        if n == 16:
            self.angles.append((math.pi, 0, 10.384))
            b(1.166, -0.041, -0.195, 3.164, 0.107, 2.439, IVORY)
            opening(self, 1.154, 0.092, 0.181, 1.256, 1.893, 2, 1, WHITE)
            for x in (0.085, 2.217):
                opening(self, x, 0.092, 0.864, 0.713, 1.199, 1, 1, WHITE)
            b(1.17, -0.216, 1.789, 3.083, 0.061, 0.046, WHITE)
            self.angles.pop()
            self.angles.append((math.pi / 2, 0.469, 9.132))
            opening(self, 0, 0.097, 0.883, 2.211, 1.182, 3, 1, WHITE)
            b(0, -0.217, 1.78, 2.296, 0.048, 0.047, WHITE)
            self.angles.pop()
        if n == 35:
            self.angles.append((math.pi, 0, 15.083))
            b(
                0,
                -0.014,
                -0.19,
                self.width - 0.075,
                0.062,
                2.994,
                (215, 194, 162),
                "paint",
            )
            opening(self, 0.467, 0.123, 0.193, 1.953, 2.017, 2, 1, WHITE)
            b(0.467, -0.344, -0.47, 2.246, 0.732, 0.668, (148, 89, 62), "brick")
            b(0.467, -0.37, 0.169, 2.29, 0.756, 0.056, ASH, "stone")
            self.angles.pop()

    def draw(self):
        shape = sh.Polygon(self.q)
        prism(
            self,
            shape.intersection(
                sh.box(-25, 1.976 if self.n == 35 else -1, 25, self.cut)
            ),
            -1.79,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        if self.cut < self.q[:, 1].max() - 0.1:
            prism(
                self,
                shape.intersection(sh.box(-25, self.cut, 25, 25)),
                -1.79,
                self.back,
                self.wall,
                self.role,
                ridge=2.94 if self.n == 1 else None,
                rise=0.347,
                roof=SLATE,
            )
        self.facade()
        self.forecourt()
        if self.n == 31:
            self.end_gable()
        self.return_lights()


def build(m, key):
    h = Court(rows()[key], REGISTER[key])
    h.draw()
    for role, parts in h.parts.items():
        m.parts[role].extend(parts)
