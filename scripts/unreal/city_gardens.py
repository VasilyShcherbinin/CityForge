"""Swift Gardens including the four plots beside unnamed service ways."""

import json
import math
from functools import cache
from pathlib import Path

import shapely as sh
from city_bryanston import DARK, HEATH, REPORT, WHITE
from city_inkerman import Plot
from city_manor import shrub
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/gardens.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Gardens(Terrace):
    def hip(self):
        t, w, n = self.side, self.width, self.number
        main = self.shape.intersection(sh.box(-6, -0.1, 6, 9.632))
        tail = (
            self.shape.difference(main)
            if n != "66"
            else self.shape.intersection(sh.box(-6, 9.632, 6, 26))
        )
        self.eave = (
            20.918 if n in ("1", "2") else 20.104 if n in ("5", "6") else 20.076
        ) - self.z
        self.high = (
            23.464 if n in ("1", "2") else 22.565 if n in ("5", "6") else 22.331
        ) - self.z
        prism(self, main, -1.457, self.eave, self.wall, "paint", roof=self.tile)
        prism(self, tail, -1.457, self.back, self.wall, "paint", roof=self.tile)
        outer = t * (w / 2 + 0.231)
        party = -t * (w / 2 + 0.035)
        a = (outer, -0.353, self.eave)
        c = (outer, 9.862, self.eave)
        d = (party, 9.862, self.eave)
        e = (party, -0.353, self.eave)
        p = (outer - t * 3.361, 4.765, self.high)
        q = (party, 4.765, self.high)
        for f in ([a, c, p], [c, d, q, p], [e, a, p, q]):
            self.poly(f if t > 0 else f[::-1], (111, 77, 59), "tile")
        self.box(0, -0.139, self.eave - 0.124, w + 0.223, 0.389, 0.138, WHITE)
        self.box(0, -0.321, self.eave - 0.088, w + 0.236, 0.098, 0.119, DARK)
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        opening(self, -t * 0.79, 0.121, 0.904, 1.594, 1.148, 2, 1, WHITE)
        self.angles.pop()

    def bow(self, x, z):
        self.box(x, -0.18, z - 0.034, 2.333, 0.493, 1.653, self.wall, "paint")
        self.box(x, -0.342, z - 0.041, 1.948, 0.455, 1.701, self.wall, "paint")
        opening(self, x, 0.581, z + 0.109, 1.981, 1.397, 2, 1, self.frame)
        for h in (-1, 1):
            self.angles.append((h * 1.069, x + h * 1.156, -0.321))
            opening(self, 0, 0.104, z + 0.109, 0.532, 1.397, 1, 1, self.frame)
            self.angles.pop()
        self.box(x, -0.297, z + 1.567, 2.844, 0.818, 0.086, WHITE)
        if self.number in ("1", "5", "66"):
            self.box(x, -0.568, z + 1.219, 1.985, 0.101, 0.047, WHITE)
            self.box(
                x,
                -0.391,
                z + 0.002,
                2.375,
                0.519,
                0.098,
                DARK if self.number == "66" else WHITE,
            )

    def garden(self):
        t, w, n, b = self.side, self.width, self.number, self.box
        if n in ("1", "2", "5", "6", "64", "66", "67"):
            for j in range(12):
                x = t * (w / 2 + 0.078)
                y = -5.476 + j * 0.435
                b(
                    x,
                    y,
                    self.surface(x, y) - 0.406,
                    0.18,
                    0.436,
                    1.071,
                    WHITE if n == "64" else HEATH,
                    "paint" if n == "64" else "brick",
                )
        if n in ("1", "2", "5", "6", "66", "67"):
            for j in range(9):
                y = -0.847 - 0.477 * j
                x = -t * 0.427
                if n not in ("67", "2"):
                    b(
                        x,
                        y,
                        self.surface(x, y) - 0.221,
                        3.876,
                        0.481,
                        0.265,
                        (94, 105, 61),
                    )
            if n in ("1", "5", "6", "66", "67"):
                for j in range(5):
                    x = -t * (1.822 - j * 0.633)
                    y = -3.787 + j * 0.174
                    if n in ("1", "5", "66"):
                        # Keep the common drive clear. These stay over the existing bed.
                        sizes = {
                            "1": (0.29, 0.37, 0.19, 0.29, 0.31),
                            "5": (0.35, 0.27, 0.31, 0.21, 0.22),
                            "66": (1.69, 1.72, 1.57, 1.24, 0.67),
                        }
                        h = sizes[n][j]
                        for dx, dy, h0 in (
                            (-0.14, 0.099, h * 0.827),
                            (0.113, -0.052, h),
                        ):
                            shrub(
                                self,
                                x + dx,
                                -y + dy,
                                self.surface(x, y) - 0.073,
                                0.365 if n == "66" else 0.273,
                                h0,
                            )
                        continue
                    shrub(
                        self,
                        x,
                        -y,
                        self.surface(x, y) - 0.138,
                        0.443 + j * 0.037,
                        1.725 if n == "66" else 1.278 if n == "67" else 0.706,
                    )
        if n == "64":
            y = -3.386
            x = -1.462
            z = self.surface(x, y)
            b(x, y, z - 0.38, 0.083, 0.112, 2.404, WHITE)
            b(x + 0.231, y, z + 1.352, 0.609, 0.083, 0.649, (38, 71, 109))
            b(x + 0.231, y - 0.062, z + 1.352, 0.602, 0.074, 0.125, WHITE)
        if n == "4":
            y = -2.713
            b(
                -1.491,
                y,
                self.surface(-1.491, y) - 0.317,
                1.574,
                4.378,
                0.379,
                (120, 122, 71),
            )
        if n == "2":
            x = 2.938
            b(x, -0.922, self.surface(x, -0.922), 0.467, 0.526, 0.921, (58, 89, 63))
        if n == "67":
            for j in range(2):
                x = 2.112 * j - 0.021
                y = -5.166
                z = self.surface(x, y)
                b(x, y, z - 0.34, 0.292, 0.316, 1.626, (147, 126, 88), "stone")
                for i in range(5):
                    b(x, y, z + 0.143 + i * 0.205, 0.301, 0.324, 0.026, (213, 204, 172))

    def garden_ends(self):
        """Measured hips beside the lane and around the southern return."""
        t, n, w, b = self.side, self.number, self.width, self.box
        eave, crest, end, back = {
            "E7": (19.506, 21.906, 8.257, 17.069),
            "E14": (19.738, 22.747, 11.382, 16.911),
            "E15": (19.738, 22.747, 11.382, 17.264),
            "W63": (19.352, 22.448, 9.734, 17.019),
        }[n]
        self.eave = e = eave - self.z
        self.high = h = crest - self.z
        self.tile = (121, 76, 58) if n == "E7" else (94, 78, 66)
        colour = (
            (210, 198, 165) if n == "W63" else (221, 213, 193) if n == "E7" else WHITE
        )
        front = self.shape.intersection(sh.box(-5, -1, 5, end))
        tail = self.shape.intersection(sh.box(-5, end, 5, 20))
        prism(self, front, -1.514, e, colour, "paint", roof=self.tile)
        prism(self, tail, -1.514, back - self.z, HEATH, "brick", roof=DARK)
        # Sharing the high side with the opposite half only on the paired plots.
        t = 1 if n == "W63" else t
        outer = t * (w * 0.5 + 0.124)
        inner = -t * (w * 0.5 + (0.132 if n == "E7" else 0.007))
        a = (outer, -0.134, e)
        c = (outer, end + 0.104, e)
        d = (inner, end + 0.104, e)
        f = (inner, -0.134, e)
        if n == "E7":
            p, q = (0.221, 2.758, h), (0.221, 5.176, h)
        elif n == "W63":
            p, q = (inner, 4.568, h), (inner, 5.376, h)
        else:
            p, q = (inner, 4.238, h), (inner, 7.426, h)
        for face in ([a, c, q, p], [c, d, q], [f, a, p]):
            self.poly(face if t > 0 else face[::-1], self.tile, "tile")
        if n == "E7":
            self.poly([f, p, q, d], self.tile, "tile")
        else:
            self.poly([d, f, p, q] if t < 0 else [f, p, q, d], colour, "paint")
        b(0, -0.121, e - 0.112, w + 0.157, 0.147, 0.131, WHITE)
        b(0, -0.207, e - 0.03, w + 0.157, 0.078, 0.075, DARK)
        b(outer, end * 0.5, e - 0.128, 0.119, end + 0.238, 0.126, WHITE)
        z = self.surface(0, -0.316) + 0.104
        self.wall = colour
        if n in ("E14", "E15"):
            x = -t * 0.179
            width = 3.054
            depth = 0.401
            b(0, -0.036, z - 0.602, w - 0.027, 0.124, 3.036, HEATH, "brick")
            b(x, -0.182, z - 0.617, width, depth + 0.034, e - z + 0.5, HEATH, "brick")
            b(x, -0.212, z + 2.306, width + 0.133, depth + 0.051, e - z - 2.369, WHITE)
            for k in range(8):
                b(x, -0.452, z + 2.2 + k * 0.162, width + 0.172, 0.105, 0.143, WHITE)
            b(x, -0.514, z + 3.471, width + 0.22, 0.104, 0.081, DARK)
            for level in (z + 0.787, z + 3.567):
                opening(self, x, 0.541, level, width - 0.014, 1.331, 2, 1, WHITE)
                b(x, -0.661, level + 1.041, width, 0.071, 0.065, WHITE)
                b(x, -0.496, level - 0.075, width + 0.168, 0.231, 0.087, WHITE)
            self.peak = 4.174
            self.pitch = (h - e) / 4.174
            Plot.gable(self, x, 3.677, e - 0.029, 1.342, 0.592, WHITE)
            for j in range(8):
                b(
                    x,
                    -0.603,
                    e + 0.028 + 0.147 * j,
                    3.199 - 0.383 * j,
                    0.038,
                    0.129,
                    (214, 214, 207),
                )
            if n == "E15":
                Plot.chimney(self, -w * 0.5 + 0.374)
        else:
            x = -0.547 if n == "E7" else -0.273
            b(0, -0.049, z - 0.612, w, 0.154, 1.318, HEATH, "brick")
            opening(self, x, 0.176, z + 0.754, 2.434, 1.517, 3, 1, WHITE)
            b(x, -0.303, z + 1.959, 2.433, 0.074, 0.046, WHITE)
            self.bow(x, e - 1.76)
            b(x, -0.712, e - 0.498, 1.991, 0.057, 0.061, WHITE)
            if n == "E7":
                for row in range(14):
                    span = 0.421 if row % 2 else 0.312
                    b(
                        -w * 0.5 + span * 0.5,
                        -0.037,
                        z + 0.683 + row * 0.329,
                        span,
                        0.156,
                        0.325,
                        HEATH,
                        "brick",
                    )
                b(
                    -w * 0.5 + 0.438,
                    2.021,
                    e - 0.139,
                    0.584,
                    0.649,
                    1.43,
                    HEATH,
                    "brick",
                )
                b(
                    -w * 0.5 + 0.438,
                    2.021,
                    e + 1.289,
                    0.666,
                    0.743,
                    0.157,
                    HEATH,
                    "brick",
                )
        t = -1 if n == "E7" else t
        b(t * (w * 0.5 - 0.108), -0.142, z - 0.472, 0.063, 0.082, e - z + 0.455, DARK)
        self.angles.append((t * math.pi / 2, t * w / 2, 4.911))
        self.entry(0, -0.084, 1.034, 0.1)
        opening(self, 0, 0.124, e - 1.928, 0.743, 1.073, 1, 1, WHITE)
        b(t * 1.461, -0.112, z - 0.261, 0.072, 0.121, e - z + 0.273, DARK)
        self.angles.pop()
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        opening(
            self,
            0 if n == "E7" else (1.064 if n in ("E15", "W63") else -0.517),
            0.083,
            0.866,
            1.232,
            1.143,
            2,
            1,
            WHITE,
        )
        self.angles.pop()

    def draw(self):
        if self.number in ("E7", "W63", "E14", "E15"):
            return self.garden_ends()
        t, n, w, b = self.side, self.number, self.width, self.box
        if n == "G":
            prism(self, self.shape, -1.14, 2.204, HEATH, "brick", roof=DARK)
            b(0, -0.062, -0.137, w - 0.34, 0.16, 2.144, (96, 99, 87))
            return
        self.wall = {
            "2": (182, 175, 162),
            "3": (181, 167, 141),
            "5": (214, 194, 151),
            "1": (235, 224, 210),
            "66": (219, 213, 199),
            "64": (219, 195, 144),
            "67": (204, 186, 163),
            "16": (42, 99, 77),
            "17": (218, 209, 172),
        }.get(n, WHITE)
        self.role = "paint"
        self.frame = (91, 65, 49) if n in ("3", "67") else WHITE
        revised = n in ("1", "2", "4", "5", "6", "64", "66", "67")
        if n in ("1", "2", "5", "6", "66", "67"):
            self.hip()
        else:
            self.envelope()
        z = self.surface(0, -0.436) + 0.212
        x = -t * 0.327
        self.panel = self.wall
        front_gable = n in ("E14", "E15", "16", "17")
        if front_gable:
            self.base = z
            self.bay(x, 3.186, self.eave)
            Plot.gable(self, x, 3.561, self.eave, 1.206, 0.731, WHITE)
            if n == "E15":
                for j in range(6):
                    b(x, -0.657, z + 2.132 + j * 0.174, 2.317, 0.069, 0.152, WHITE)
        else:
            deep = n in ("3", "65")
            plinth = (
                HEATH
                if n not in ("2", "64", "67")
                else (166, 131, 114)
                if n == "67"
                else self.wall
            )
            b(
                0,
                -0.029,
                z - 0.655,
                w - 0.019,
                0.137,
                2.848 if deep else 1.372,
                plinth,
                "brick" if plinth == HEATH else "paint",
            )
            opening(
                self,
                x,
                0.149,
                z + 0.723,
                2.392,
                1.249,
                4 if revised and n in ("4", "67") else 3,
                2,
                self.frame,
            )
            if revised:
                self.bow(x, self.eave - 1.735)
            else:
                mid = z + 2.977
                b(x, -0.194, mid - 0.116, 2.51, 0.529, 1.655, self.wall, "paint")
                opening(self, x, 0.466, mid + 0.104, 2.13, 1.166, 2, 1, self.frame)
                for hand in (-1, 1):
                    self.angles.append((hand * 1.074, x + hand * 1.221, -0.249))
                    opening(self, 0, 0.127, mid + 0.104, 0.368, 1.163, 1, 1, self.frame)
                    self.angles.pop()
                b(x, -0.212, mid + 1.481, 2.919, 0.853, 0.114, DARK)
        b(
            t * (w / 2 - 0.094),
            -0.129,
            z - 0.541,
            0.081,
            0.084,
            self.eave - z + 0.548,
            DARK,
        )
        if t == 1:
            Plot.chimney(self, -w / 2 + 0.309)
        self.angles.append((t * math.pi / 2, t * w / 2, 3.388))
        if n in ("1", "5", "66"):
            # All three have a red brick return. The forward half is visible from the lane.
            b(t * 1.156, -0.046, z - 0.682, 8.962, 0.141, 1.395, HEATH, "brick")
            b(t * 2.022, -0.135, z - 0.314, 0.079, 0.095, self.eave - z + 0.317, DARK)
            if n == "1":
                from city_swift import rooflet

                rooflet(self, 0, 2.103, 1.753, 0.613, 0.291, (155, 92, 55))
            if n == "5":
                b(-2.42, -0.094, z + 1.517, 0.207, 0.111, 0.222, DARK)
        self.entry(0, -0.081, 1.106, 0.099)
        opening(self, 0, 0.126, 3.533, 0.801, 1.091, 1, 1, WHITE)
        self.angles.pop()
        q = -4.589
        if revised:
            self.garden()
        if n in ("3", "16"):
            b(
                x,
                q,
                self.surface(x, q) - 0.255,
                3.543,
                0.219,
                1.123,
                WHITE if n == "64" else HEATH,
                "paint" if n == "64" else "brick",
            )
        if n in ("4", "65", "67", "17"):
            for j in range(11):
                py = -0.267 - j * 0.492
                px = t * 0.936 if n in ("67", "4") else 0
                b(
                    px,
                    py,
                    self.surface(px, py) - 0.316,
                    2.626 if px else w - 0.061,
                    0.499,
                    0.377,
                    (201, 186, 159) if n == "65" else (137, 127, 114),
                    "stone",
                )


def build(m, key):
    s = REGISTER[key]
    home = Gardens(rows()[key], dict(s, wall="cream", door="white"))
    home.draw()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
