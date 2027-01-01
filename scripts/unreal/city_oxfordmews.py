"""Courtyard behind Seafarers Court and the diagonal bays behind Oxford Street."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/oxfordmews.json").read_bytes())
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


class OxfordCourt(Row):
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

    def paired_bay(self):
        # The two pairs share the flat white render finish, dark brick
        # damp-course and centre lock in the No 63 and 65 yard photographs.
        left = self.n in ("2089", "2045")
        width = self.w
        door = min(2.283, width - 0.404)
        cx = width * 0.5 + (0.055 if left else -0.055)
        wall = (217, 210, 189) if self.n in ("2031", "2045") else (214, 210, 200)
        joint = (143, 139, 131)
        prism(self, self.plan, -0.762, self.h, wall, "paint", roof=(97, 99, 98))
        for i in range(4):
            w = self.face(i)
            self.box(w * 0.5, -0.022, self.h - 0.081, w + 0.033, 0.104, 0.093, NIGHT)
            self.box(w * 0.5, -0.008, -0.331, w, 0.047, 0.569, CHAR, "brick")
            if i == 0:
                for z in (0.081, 0.164):
                    self.panel(w * 0.5, 0.035, z, w, 0.011, joint)
            self.angles.pop()
        self.panel(cx, 0.04, -0.026, door + 0.114, 2.199, joint)
        self.panel(cx, 0.049, 0.015, door + 0.031, 2.118, (85, 85, 78))
        self.panel(cx, 0.053, 0.03, door, 2.092, (215, 215, 208))
        for j in range(20):
            self.panel(
                cx, 0.061, 0.119 + j * 0.104, door - 0.029, 0.012, (155, 156, 150)
            )
        self.box(cx, -0.135, 2.159, door + 0.237, 0.326, 0.097, wall)
        for hand in (-1, 1):
            x = cx + hand * (door * 0.5 + 0.061)
            self.box(x, -0.076, 0.229, 0.092, 0.158, 1.903, wall)
        self.box(cx, -0.089, 0.609, 0.053, 0.071, 0.083, INK)
        self.box(cx, -0.137, 0.663, 0.094, 0.047, 0.034, CHAR)
        self.box(cx, -0.092, -0.211, door + 0.031, 0.223, 0.248, joint, "stone")
        if self.n == "2031":
            # No 63 garden gate against the exposed right cheek.
            for x in (width + 0.042, width + 1.066, width + 2.09):
                self.box(x, -0.031, -0.34, 0.09, 0.141, 2.048, BROWN)
            for j in range(18):
                x = width + 0.133 + j * 0.11
                timber = (118 + 7 * (j % 3), 82 + 3 * (j % 4), 53 + j % 5)
                self.box(
                    x, -0.075, -0.063, 0.107, 0.063, 1.774 + 0.004 * (j % 3), timber
                )
            for z in (0.362, 1.208):
                self.box(width + 1.07, 0.014, z, 2.023, 0.071, 0.092, TEAK)
            self.angles.append((math.pi, 2.97, 5.142))
            self.panel(1.417, 0.046, 0.034, 0.834, 2.073, PALE)
            self.panel(1.417, 0.073, 1.067, 0.721, 0.913, NIGHT)
            self.panel(1.417, 0.086, 1.093, 0.658, 0.862, GLASS)
            self.angles.pop()
        if self.n == "2089":
            # Climbing foliage along the blank outside of the north bay.
            for j in range(24):
                z = 0.069 + j * 0.105
                x = -0.204 + 0.113 * math.sin(j * 0.68)
                y = 0.033 + 0.115 * math.cos(j * 0.83)
                self.lathe(
                    x,
                    y,
                    [
                        (0.054, z - 0.182),
                        (0.214 + 0.059 * (j % 4), z),
                        (0.084, z + 0.261),
                    ],
                    (56 + j % 7 * 4, 91 + j % 4 * 7, 39 + j % 5 * 3),
                    7,
                )

    def garage(self):
        w = self.w
        h = self.h
        dark = (57, 55, 51)
        finish = {
            "1981": (160, 164, 160),
            "1987": (141, 149, 143),
            "2031": (198, 199, 188),
            "2045": (178, 179, 170),
            "2073": (187, 188, 177),
        }[self.n]
        prism(self, self.plan, -0.835, h, STOCK, "brick", roof=(96, 93, 89))
        for i in range(4):
            width = self.face(i)
            self.box(width * 0.5, -0.009, h - 0.219, width, 0.093, 0.194, SLATE)
            self.box(width * 0.5, -0.019, h - 0.067, width + 0.048, 0.128, 0.078, dark)
            self.angles.pop()
        door = w - 0.438
        z = 0.066
        self.panel(w * 0.5, 0.029, -0.153, door + 0.131, 2.475, dark)
        self.panel(w * 0.5, 0.048, z, door, 2.132, finish)
        for j in range(19):
            self.panel(
                w * 0.5, 0.064, z + j * 0.11, door - 0.072, 0.014, (102, 102, 99)
            )
        for x in (0.166, w - 0.166):
            self.box(x, -0.043, -0.425, 0.094, 0.126, 2.737, PALE)
        self.box(
            w * 0.5,
            -0.085,
            -0.523,
            door + 0.131,
            0.261,
            0.593,
            (123, 117, 106),
            "stone",
        )
        self.box(w * 0.5, -0.078, 2.299, w + 0.044, 0.216, 0.137, PALE, "stone")
        self.box(w * 0.5, -0.082, 0.919, 0.102, 0.062, 0.164, dark)
        self.box(w * 0.5, -0.119, 0.937, 0.209, 0.061, 0.044, SLATE)
        self.box(w * 0.5, -0.058, 0.068, door, 0.048, 0.066, INK)

    def seafarers(self, spec):
        red = (154, 84, 59)
        main = sh.Polygon(spec["extension"]["main_local"])
        stores = sh.box(-3.463, -3.919, 3.245, 6.576) - main
        yard = sh.box(3.245, -3.919, 12.549, 7) - main
        prism(self, main, -1.051, self.h, red, "brick", roof=SLATE)
        self.box(1.606, 12.241, 19.486, 1.262, 1.917, 1.114, NIGHT)
        self.box(1.606, 12.241, 20.558, 1.389, 2.053, 0.099, SLATE)
        self.angles.append((math.atan2(0.42, 17.504), -3.62, 6.366))
        self.box(8.754, -0.047, 19.329, 17.589, 0.208, 0.199, INK)
        for j in range(6):
            z = 0.781 + j * 3.141
            for x in (1.391, 4.333, 7.265, 10.215, 13.147, 16.106):
                self.panel(x, 0.029, z - 0.069, 2.754, 1.791, NIGHT)
                self.light(x - 0.461, z, 1.655, 1.644, 0.063, INK, 2)
                self.panel(x + 0.843, 0.058, z, 0.845, 1.639, (112, 116, 116))
                for t in range(8):
                    self.panel(
                        x + 0.843,
                        0.074,
                        z + 0.114 + 0.195 * t,
                        0.835,
                        0.023,
                        (71, 79, 81),
                    )
        self.angles.pop()
        self.angles.append((math.pi * 0.5, 13.884, 6.786))
        for x in (0.984, 2.569):
            for j in range(6):
                self.light(x, 0.881 + 3.12 * j, 1.258, 1.84, 0.062, INK, 2)
        self.angles.pop()

        # The narrow joint has low returns. Do not cover the whole court.
        roof = stores.intersection(sh.box(-4, -4, 3.255, 5.878))
        prism(self, roof, -0.951, 3.123, red, "brick", roof=CHAR)
        prism(self, stores - roof, -0.953, 1.184, red, "brick", roof=SLATE)
        self.box(-0.109, 0.979, 2.941, 6.893, 10.021, 0.17, INK)
        self.angles.append((math.pi * 0.5, 3.245, 0.0))
        self.box(0.979, -0.133, 2.905, 10.022, 0.318, 0.162, NIGHT)
        self.box(-3.569, -0.102, -0.418, 0.081, 0.152, 3.398, INK)
        for x, w, label, sign in (
            (-1.497, 1.592, "BIN", -0.334),
            (3.395, 1.136, "BIKE", 2.521),
        ):
            self.panel(x, 0.021, 0.268, w + 0.165, 2.206, INK)
            self.panel(x, 0.053, 0.297, w, 2.113, (70, 72, 73))
            self.panel(x, 0.074, 0.409, w - 0.158, 1.873, (79, 79, 82))
            if x < 2:
                self.panel(x, 0.092, 2.083, w, 0.314, CHAR)
                for t in range(7):
                    self.panel(
                        x + (t - 3) * 0.212, 0.113, 0.312, 0.192, 1.767, (112, 114, 111)
                    )
            else:
                self.box(x, -0.104, 1.276, w - 0.091, 0.078, 0.062, SLATE)
                for z in (0.481, 2.209):
                    self.box(x + 0.531, -0.095, z, 0.055, 0.066, 0.161, BROWN)
            self.box(sign, -0.039, 1.593, 0.382, 0.095, 0.399, WHITE)
            logo(self, label, sign, 0.106, 1.839, 0.272, 0.091, NIGHT, None)
            logo(self, "STORE", sign, 0.106, 1.716, 0.325, 0.077, NIGHT, None)
            self.box(sign, -0.113, 1.964, 0.378, 0.041, 0.029, INK)
        self.angles.pop()
        prism(self, yard, -0.661, 0.333, (136, 132, 122), "stone", roof=(146, 142, 132))
        for j in range(14):
            for t in range(16):
                x, y = 3.573 + j * 0.658, -3.583 + t * 0.658
                self.box(
                    x,
                    y,
                    0.319,
                    0.647,
                    0.647,
                    0.029,
                    (184 + (t * 7 + j * 3) % 8, 182, 173),
                    "stone",
                )
        self.lathe(3.586, 0.781, [(0.593, 0.352), (0.522, 0.384)], BROWN, 15)
        for j in range(13):
            a = math.tau * j / 13
            x, y = 3.634 + 0.189 * math.cos(a), 0.779 + 0.326 * math.sin(a)
            self.lathe(
                x,
                y,
                [(0.053, 0.353), (0.116, 0.438), (0.02, 0.654 + (j % 4) * 0.047)],
                (83 + 5 * (j % 3), 101 + j % 7, 48),
                5,
            )

        # The view to the stores has the bench to the left, inside a
        # boundary wall. Pale strips separate the lawn from through paths.
        self.box(7.911, -3.606, -0.757, 9.332, 0.259, 3.441, CLAY, "brick")
        self.box(7.911, -3.606, 2.679, 9.363, 0.328, 0.096, BROWN)
        for x in (5.718, 11.64):
            self.box(x, -1.371, 0.327, 0.084, 3.941, 0.066, PALE, "stone")
        for y in (-3.316, 0.568):
            self.box(8.68, y, 0.327, 5.878, 0.076, 0.066, PALE, "stone")
        self.box(8.68, -1.372, 0.341, 5.851, 3.833, 0.04, (115, 128, 70))
        # Split-colour planting against the wall and turf.
        for j in range(24):
            r = 0.22 + (j % 5) * 0.049
            x = 3.611 + 0.239 * j
            y = -3.211 + 0.161 * math.sin(j * 0.87)
            z = 0.731 + (j % 7) * 0.086
            self.lathe(
                x,
                y,
                [(r * 0.66, 0.278), (r, z - 0.106), (r * 0.309, z + 0.246)],
                (75 + j % 5 * 7, 111 + j % 4 * 5, 54 + j % 3 * 5),
                7,
            )
        for j in range(18):
            x = 3.63 + 0.495 * j
            z = 2.677 + math.sin(j * 0.92) * 0.173
            self.lathe(
                x,
                -3.582,
                [(0.136, z - 0.467), (0.448, z + 0.119), (0.139, z + 0.479)],
                (54 + j % 6 * 6, 79 + j % 5 * 6, 38 + j % 3 * 6),
                7,
            )
        for x in (9.641, 11.019):
            for y in (-2.843, -2.396):
                self.box(x, y, 0.354, 0.062, 0.063, 0.412, INK)
            self.box(x, -2.63, 0.742, 0.069, 0.549, 0.054, CHAR)
            self.box(x, -2.851, 0.749, 0.063, 0.063, 0.514, INK)
            self.box(x, -2.634, 0.98, 0.064, 0.479, 0.046, NIGHT)
            self.box(x, -2.402, 0.73, 0.058, 0.053, 0.259, NIGHT)
        for j in range(5):
            self.box(10.331, -2.811 + 0.09 * j, 0.793, 1.515, 0.078, 0.038, TEAK)
        for j in range(4):
            self.box(10.331, -2.825, 0.919 + 0.094 * j, 1.506, 0.039, 0.082, BROWN)


def blockers():
    result = []
    for key, spec in REGISTER.items():
        if spec["unit"] == "1785":
            points = [(x, -3.606, 0.34) for x in np.linspace(3.374, 12.41, 43)]
            points.extend((x, -2.615, 0.423) for x in np.linspace(9.62, 11.05, 8))
            points.extend((x, -3.089, 0.39) for x in np.linspace(3.58, 9.151, 22))
            points.append((3.591, 0.781, 0.481))
        elif spec["unit"] == "2031":
            points = [(x, -0.045, 0.296) for x in np.linspace(3.029, 5.052, 10)]
        else:
            continue
        m = OxfordCourt(rows()[key], spec)
        a, b = m.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        v = np.array([-u[1], u[0]])
        result.extend([(*(a + u * x + v * y), r) for x, y, r in points])
    return result


def build(m, key):
    site = OxfordCourt(rows()[key], REGISTER[key])
    if site.n == "1785":
        site.seafarers(REGISTER[key])
    elif site.n in ("2031", "2045", "2073"):
        site.paired_bay()
    else:
        site.garage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
