"""Church Walk, the Simnel court and Castle Square. Heights in ODN."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row

REGISTER = json.loads(Path("studies/city-pass/stmichaels.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
TEAK = (84, 52, 44)
BROWN = (60, 46, 40)
PITCH = (72, 65, 59)
GLASS = (103, 125, 132)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class Square(Row):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        self.outline = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T

    def face(self, i):
        a, b = self.outline[i : i + 2]
        dx, dy = b - a
        self.angles.append((math.atan2(dy, dx), *a))
        return math.hypot(dx, dy)

    def house(self):
        from core_square import light, roof

        w = self.w
        roof(self, w * 0.5, 4.97, w + 0.135, 10.23, 14.87, 1.87)
        for i, x in enumerate(np.linspace(0.14 * w, 0.86 * w, 4)):
            for z in (9.908, 12.526):
                if not i and z < 10:
                    continue
                light(self, x, 0.08, z, 1.196, 1.567, 3, 4, 0.146)
                self.box(
                    x, -0.065, z + 1.58, 1.411, 0.176, 0.126, (146, 81, 56), "brick"
                )
                self.box(x, -0.092, z - 0.078, 1.306, 0.261, 0.083, WARM, "ashlar")
        x = 0.14 * w
        self.box(x, -0.052, 8.83, 1.207, 0.218, 2.744, CHAR, "paint")
        for dx in (-0.219, 0.219):
            for z in (9.313, 10.256):
                self.panel(x + dx, 0.171, z, 0.356, 0.762, TEAK)
        self.box(x, -0.125, 11.551, 1.381, 0.339, 0.122, BUFF, "ashlar")
        self.box(x + 0.401, -0.176, 10.182, 0.048, 0.071, 0.105, WARM, "paint")
        self.box(0.5 * w, -0.086, 14.491, w, 0.241, 0.153, BUFF, "ashlar")
        self.box(w - 0.136, -0.11, 8.851, 0.081, 0.114, 5.901, INK, "paint")
        self.box(w * 0.5, -0.053, 8.77, w, 0.147, 0.573, BROWN, "brick")

    def arcade(self):
        w = self.w
        pitch = w / 5
        self.box(w / 2, -0.294, 12.562, w, 0.956, 0.191, CHAR, "paint")
        self.box(w / 2, -0.755, 12.674, w, 0.083, 0.123, PALE, "paint")
        self.box(w / 2, -0.139, 12.739, w, 0.531, 5.824, (159, 105, 69), "brick")
        self.box(w / 2, -0.074, 8.787, w, 0.266, 1.847, (100, 53, 44), "brick")
        self.box(w / 2, -0.17, 10.533, w, 0.104, 0.139, TEAK, "paint")
        for i in range(5):
            x = (i + 0.5) * pitch
            for dx in (-1.267, 1.267):
                self.light(x + dx, 10.979, 1.116, 1.192, 0.096, PALE, 1)
                self.panel(x + dx, 0.142, 11.978, 1.108, 0.042, WHITE)
            for z, hh in ((13.372, 1.601), (16.478, 1.192)):
                self.light(x, z, 2.507, hh, 0.427, WHITE, 2)
                self.box(x, -0.49, z - 0.096, 2.611, 0.184, 0.095, CHAR, "paint")
            if i:
                x = i * pitch + 0.045
                self.box(x, -0.441, 12.64, 0.091, 0.116, 5.94, BROWN, "paint")
                self.box(x, -0.153, 9.309, 0.119, 0.274, 3.267, TEAK, "paint")
        for x, yy, g in (
            (w - 1.053, -0.341, 1.073),
            (w - 0.493, -0.433, 0.838),
            (w + 0.281, 0.416, 0.854),
            (w + 0.303, 0.913, 0.641),
        ):
            self.box(x, yy, 9.226, 0.083, 0.085, 0.954, TEAK, "paint")
            self.lathe(
                x,
                yy,
                [
                    (0.139, 9.741),
                    (0.416, 10.012),
                    (0.479, 10.562),
                    (0.294, 10.194 + g),
                    (0.031, 10.393 + g),
                ],
                (80, 100, 51),
                8,
            )
        self.face(2)
        self.box(1.21, -0.06, 12.482, 0.063, 0.131, 5.673, INK, "paint")
        for a in np.linspace(0, math.tau, 17)[:-1]:

            def ring(t):
                return (
                    1.211 + 0.42 * math.cos(t),
                    -0.464,
                    17.902 + 0.459 * math.sin(t),
                )

            self.poly(
                [(1.21, -0.212, 17.902), ring(a), ring(a + math.pi / 8)], SLATE, "paint"
            )
        self.box(0.594, -0.126, 12.837, 0.753, 0.308, 0.632, PALE, "paint")
        self.angles.pop()
        self.box(w / 2, -0.171, 18.492, w + 0.091, 0.658, 0.174, SLATE, "paint")
        ww = self.face(3)
        for i in range(9):
            x = (i + 0.5) * ww / 9
            for j in range(3):
                self.light(
                    x,
                    10.38 + j * 2.761,
                    1.326 if i % 2 else 0.912,
                    1.208,
                    0.069,
                    PALE,
                    1 if i % 2 == 0 else 2,
                )
        self.angles.pop()
        ww = self.face(0)
        self.box(ww / 2, -0.045, 18.489, ww, 0.139, 0.178, SLATE, "paint")
        self.box(ww - 0.354, -0.075, 9.1, 0.108, 0.116, 9.444, CHAR, "paint")
        self.angles.pop()

    def garages(self):
        for x in np.linspace(-6.612, 6.612, 5) + self.w / 2:
            self.box(x, -0.103, 10.651, 0.224, 0.085, 0.052, SLATE, "paint")
            self.box(x, -0.055, 11.794, 3.267, 0.191, 0.135, TEAK, "paint")
            for a in (-1.559, 1.559):
                self.box(x + a, -0.055, 9.689, 0.065, 0.168, 2.122, SLATE, "paint")
        w = self.face(3)
        self.box(w / 2, -0.106, 11.827, w, 0.243, 0.115, SLATE, "paint")
        for x in (0.27, w - 0.275):
            self.box(x, -0.137, 9.443, 0.109, 0.119, 2.463, CHAR, "paint")
        self.angles.pop()
        # The separate bin stays beside the solid return, clear of the drive.
        self.face(0)
        self.box(3.78, -0.477, 9.637, 1.264, 0.727, 0.944, (191, 132, 31), "paint")
        self.box(3.78, -0.48, 10.56, 1.322, 0.808, 0.144, INK, "paint")
        self.box(3.78, -0.46, 10.679, 1.284, 0.667, 0.108, SLATE, "paint")
        for x in np.linspace(3.216, 4.341, 6):
            self.box(x, -0.847, 10.559, 0.037, 0.105, 0.145, CHAR, "paint")
        self.angles.pop()

    def mews(self):
        w = self.w
        for i in range(3):
            c = (i + 0.5) * w / 3
            x = c + 1.391
            self.panel(x, 0.773, 7.952, 0.871, 2.146, (155, 48, 33))
            self.light(x, 8.571, 0.585, 1.294, 0.781, TEAK, 1)
            self.box(x - 0.384, -0.821, 8.765, 0.064, 0.055, 0.137, PALE, "paint")
            self.box(x, -0.752, 10.282, 2.205, 0.146, 0.137, TEAK, "brick")
            self.box(x - 0.927, -0.753, 8.991, 0.211, 0.119, 0.296, PALE, "paint")
            self.box(c - 1.281, -0.164, 10.277, 3.142, 0.177, 0.144, TEAK, "brick")
            self.box(c - 1.281, -0.116, 15.943, 3.186, 0.284, 0.126, BROWN, "paint")
        w = self.face(3)
        self.box(w / 2, -0.079, 10.272, w, 0.177, 0.141, TEAK, "brick")
        for z in (8.734, 11.628, 14.582):
            self.light(w * 0.69, z, 0.959, 1.194, 0.078, WARM, 1)
        self.box(0.18, -0.082, 7.41, 0.113, 0.106, 8.848, TEAK, "paint")
        self.angles.pop()


def build(m, key):
    import core_square as sq

    site = Square(rows()[key], REGISTER[key])
    site.z = 0
    if key == sq.FOUR:
        sq.mass(m, sq.footprints()[key], 8.756, 14.87, sq.RUSSET)
        site.house()
    elif key == sq.NORTH:
        sq.mass(m, sq.footprints()[key], 8.786, 18.58, sq.BROWN)
        site.arcade()
    elif key == sq.GARAGE:
        sq.build(m, key)
        site.garages()
    else:
        import match_castle

        match_castle.build(m, key)
        site.mews()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
