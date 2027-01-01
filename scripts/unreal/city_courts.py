"""Winton and Craven Streets. Interlocking three-, four- and five-storey courts."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import REPORT, WHITE
from city_garnock import Villa
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/courts.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BRICK = (141, 83, 57)
DARK = (62, 56, 51)
PALE = (214, 207, 187)
TILE = (96, 78, 63)
DASH = (169, 143, 110)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


IRON = (46, 46, 43)
MID = (170, 103, 69)
BUFF = (194, 162, 121)
GREEN = (43, 110, 68)
GREY = (81, 83, 82)


class Court(Terrace):
    def rail(self, x, y, z, w, depth=0.91):
        b = self.box
        for i in range(15):
            b(x + (i - 7) * w / 14, y, z, 0.026, 0.039, 0.989, IRON)
        for t in (-1, 1):
            xx = x + t * w / 2
            b(xx, y + depth / 2, z + 0.991, 0.047, depth + 0.069, 0.057, IRON)
            b(xx, y, z - 0.024, 0.073, 0.074, 1.142, IRON)
            b(xx, y + 0.492 * depth, z, 0.034, 0.038, 0.997, IRON)
        for h in (0.077, 0.984):
            b(x, y, z + h, w + 0.041, 0.057, 0.05, IRON)

    def sash(self, x, y, z, w=1.068, h=1.385):
        opening(self, x, -y + 0.079, z, w, h, 1, 2, WHITE)
        self.box(x, y - 0.103, z + h + 0.023, w + 0.225, 0.21, 0.128, PALE, "stone")
        self.box(x, y - 0.118, z - 0.082, w + 0.096, 0.219, 0.059, (109, 91, 74))

    def bins(self, x, y, colour):
        z = self.surface(x, y)
        self.box(x, y, z, 0.524, 0.617, 0.922, colour)
        self.box(x, y, z + 0.891, 0.563, 0.664, 0.085, colour)
        self.box(x, y - 0.33, z + 0.69, 0.107, 0.017, 0.104, WHITE)

    def house(self, idx):
        b, t, w = self.box, self.side, self.width
        top = (13.951 if idx < 3850 else 14.335) - self.z
        z = self.surface(0, -0.68) + 0.137
        prism(self, self.shape, -1.356, top, (163, 88, 57), "brick", roof=GREY)
        b(0, -0.038, top - 0.081, w + 0.004, 0.177, 0.091, PALE)
        b(0, -0.064, z + 2.722, w, 0.193, 0.122, DASH, "stone")
        door = t * (w / 2 - 0.947)
        x = -t * 0.872
        self.entry(door, 0.013, 1.062, z, False)
        for side in (-1, 1):
            b(
                door + side * 0.634,
                -0.094,
                z - 0.231,
                0.156,
                0.262,
                2.574,
                BRICK,
                "brick",
            )
        b(door, -0.058, z + 2.245, 1.451, 0.202, 0.116, BUFF)
        if idx in (3807, 3803, 3736, 3874):
            if idx == 3874:
                b(x, -0.052, z - 0.214, 2.831, 0.213, 2.524, (142, 142, 133), "stone")
            else:
                opening(self, x, 0.134, z + 0.869, 2.397, 1.264, 3, 2, WHITE)
                b(x, -0.142, z + 2.185, 2.482, 0.246, 0.112, PALE)
            if idx == 3803:
                b(door, -0.201, z, 0.834, 0.089, 1.979, (101, 68, 96))
        else:
            b(x, -0.061, z - 0.126, 2.784, 0.191, 2.471, DARK)
            for j in range(6):
                b(x, -0.143, z + 0.015 + j * 0.374, 2.614, 0.091, 0.367, WHITE)
            b(x, -0.215, z + 1.152, 0.153, 0.074, 0.047, DARK)
            if idx in (3675, 3733, 3734):
                b(x - 0.564, -0.213, z + 1.913, 0.282, 0.033, 0.171, (149, 45, 37))
        # The steel deck runs to the party line and joins the matching next plot.
        centre = -t * (w / 2 - 1.514)
        deck = z + 2.878
        b(centre, -0.623, deck - 0.203, 3.024, 1.288, 0.199, (98, 77, 59))
        b(centre, -1.25, deck - 0.167, 3.035, 0.068, 0.129, IRON)
        self.rail(centre, -1.246, deck, 2.984, 1.211)
        post = centre + t * 1.466
        b(post, -1.199, z - 0.477, 0.081, 0.083, 3.365, IRON)
        opening(self, x, 0.113, deck + 0.032, 1.363, 2.119, 2, 1, WHITE)
        b(x, -0.063, deck + 2.114, 1.601, 0.266, 0.154, PALE)
        self.sash(door, 0, deck + 1.061, 1.091, 1.017)
        self.sash(x, 0, top - 2.353, 1.126, 1.441)
        self.sash(door, 0, top - 1.918, 1.089, 0.992)
        if idx in (3733, 3870):
            b(centre, -1.225, deck + 0.082, 2.757, 0.041, 0.726, (58, 85, 65))
        if t == 1:
            xx = w / 2 - 0.055
            b(xx, -0.156, z - 0.471, 0.097, 0.126, top - z - 0.262, IRON)
            for q in (-1, 1):
                b(xx + q * 0.168, -0.223, top - 0.981, 0.365, 0.233, 0.054, IRON)
                b(xx + q * 0.337, -0.272, top - 0.958, 0.224, 0.352, 0.223, IRON)
        if idx in (3733, 3734, 3870):
            self.lathe(
                -t * 1.786,
                -0.446,
                [(0.234, z + 5.612), (0.333, z + 5.898), (0.068, z + 6.127)],
                PALE,
                12,
            )
        if idx in (3677, 3675, 3802, 3803, 3870, 3875):
            self.bins(door - t * 0.65, -1.722, (69, 99, 50))
        if idx in (3802, 3803, 3870):
            self.bins(door - t * 1.234, -1.69, (66, 84, 46))
        # Front ledge overlooking the parking area, and separate rear ironwork.
        Villa.drive(
            self,
            -w * 0.5,
            w * 0.5,
            3.685,
            (139, 133, 123) if idx not in (3805, 3875) else (173, 158, 131),
        )
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        for h in (z + 0.813, deck + 0.726, top - 2.236):
            for xx in (-1.147, 1.147):
                opening(self, xx, 0.081, h, 1.369, 1.261, 2, 2, WHITE)
        b(0, -0.563, deck - 0.176, w, 1.202, 0.138, GREY)
        self.rail(0, -1.113, deck, w - 0.183)
        self.angles.pop()

    def stair(self, idx):
        b, t, w = self.box, self.side, self.width
        top = (16.551 if idx != 3794 else 16.368) - self.z
        z = self.surface(0, -0.558) + 0.147
        prism(self, self.shape, -1.386, top, MID, "brick", roof=GREY)
        y = 1.613 if idx == 3794 else 1.412
        x = -t * (w / 2 + 1.217)
        colour = WHITE if idx == 3663 else GREEN
        for px, py, width in [(0, 0, w), (x, y, 2.497)]:
            b(px, py - 0.059, z - 1.177, width, 0.162, 3.994, BUFF, "brick")
            b(px, py - 0.047, top - 3.026, width, 0.133, 3.019, BUFF, "brick")
            b(px, py - 0.056, top - 0.109, width + 0.245, 0.348, 0.147, IRON)
            for j in range(5):
                b(
                    px,
                    py - 0.136,
                    z + 0.359 + j * 0.501,
                    width,
                    0.046,
                    0.024,
                    (128, 101, 72),
                )
            for h in (z + 3.674, z + 6.527):
                self.sash(px, py - 0.087, h, 1.143, 1.208)
        self.sash(0, -0.148, z + 1.091, 1.134, 1.122)
        self.sash(0, -0.163, top - 2.397, 0.984, 0.647)
        self.sash(x, y - 0.093, top - 2.181, 0.977, 1.237)
        b(x, y - 0.153, z - 0.073, 1.243, 0.184, 2.235, colour)
        b(x, y - 0.472, z + 2.316, 2.427, 1.038, 0.182, colour)
        for side in (-1, 1):
            opening(
                self, x + 0.237 * side, 0.261 - y, z + 1.041, 0.257, 0.913, 1, 1, WHITE
            )
        self.bins(x - 0.646, -0.741, (58, 95, 55))
        b(-t * w / 2, -0.079, z - 0.409, 0.112, 0.097, top - z - 2.39, DARK)
        self.angles.append((t * math.pi / 2, t * w / 2, 5.22))
        for y0 in (-2.714, 0.063, 2.862):
            for h in (z + 1.163, z + 3.868, z + 6.726, z + 9.626):
                self.sash(y0, 0.023, h, 1.036, 1.078)
        self.angles.pop()
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        for px in (-1.473, 1.473):
            for h in (z + 1.121, z + 3.729, z + 6.672, z + 9.556):
                self.sash(px, 0.043, h)
        self.angles.pop()

    def flats(self, idx):
        w, b = self.width, self.box
        z = self.surface(0, -0.517) + 0.124
        top = 19.635 - self.z
        prism(self, self.shape, -1.538, top, MID, "brick", roof=GREY)
        b(0, -0.074, top - 2.914, w, 0.224, 2.987, GREY, "tile")
        b(0, -0.173, top - 2.942, w, 0.279, 0.083, DARK)
        b(0, -0.065, z - 0.977, w, 0.134, 3.573, BUFF, "brick")
        b(0, -0.091, z + 2.498, w, 0.166, 0.136, (171, 125, 89))
        if idx == 3921:
            b(0, -0.103, z - 0.517, w, 0.175, top - z - 2.49, BUFF, "brick")
            for h in (z + 0.954, z + 3.517, z + 6.514, z + 9.421):
                for px in (-1.504, 1.12):
                    self.sash(px, -0.171, h)
            self.sash(0, -0.247, top - 2.324, 1.145, 1.619)
            self.rail(0, -0.782, top - 2.332, 1.417, 0.669)
            for j in range(3):
                h = z + 2.912 * j
                b(3.77, 1.012, h, 1.813, 0.122, 2.804, (45, 38, 36))
                b(3.77, 0.628, h - 0.081, 1.816, 0.943, 0.117, IRON)
                self.rail(3.77, 0.194, h, 1.711, 0.846)
            self.sash(3.793, 0.971, z + 9.497)
            self.angles.append((math.pi / 2, 4.692, 4.058))
            for h in (z + 1.066, z + 3.818, z + 6.746, z + 9.566):
                self.sash(0, 0, h)
            self.angles.pop()
        else:
            if idx == 3926:
                self.entry(-0.812, -0.172, 1.422, z, False)
                b(-0.813, -0.461, z + 2.271, 1.968, 0.776, 0.143, (41, 61, 127))
                self.bins(1.104, -0.574, GREEN)
            else:
                opening(self, 0, 0.154, z + 0.866, 2.733, 1.279, 3, 2, WHITE)
            for x in [-0.816] if idx == 3926 else [-1.335, 1.248]:
                b(x, -0.249, top - 2.468, 1.456, 0.663, 1.925, WHITE)
                self.sash(x, -0.582, top - 2.271, 1.118, 1.497)
                for h in (z + 3.611, z + 6.635, z + 9.515):
                    if idx == 3930 and x > 0:
                        b(
                            x,
                            -0.272,
                            h - 0.845,
                            2.081,
                            0.622,
                            3.025,
                            (221, 214, 176),
                            "paint",
                        )
                        opening(self, x, 0.613, h, 1.987, 1.659, 3, 2, WHITE)
                    else:
                        self.sash(x, 0, h, 1.022, 1.354 if x > 0 else 1.122)
            b(-w / 2 + 0.041, -0.145, z - 0.328, 0.072, 0.112, top - z - 2.378, DARK)
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        for h in (z + 0.852, z + 3.556, z + 6.457, z + 9.478, top - 2.293):
            opening(self, 0, 0.079, h, 1.581, 1.202, 2, 2, WHITE)
        self.angles.pop()

    def shop(self):
        b = self.box
        Villa.hip(self, self.shape, 8.884, 10.943, MID)
        for i in range(4):
            x = (i - 1.5) * 5.332
            opening(self, x + 0.511, 0.092, 0.425, 3.459, 2.174, 3, 1, DARK)
            opening(self, x - 1.886, 0.13, 0.194, 1.027, 2.413, 1, 2, WHITE)
            b(x - 1.245, -0.119, 0.077, 0.122, 0.287, 2.55, WHITE)
            b(
                x,
                -0.185,
                2.595,
                5.327,
                0.402,
                0.498,
                [WHITE, (139, 55, 44), (57, 101, 129), BUFF][i],
            )
            for h in (3.624, 6.408):
                opening(self, x, 0.086, h, 1.306, 1.457, 2, 2, DARK)
        self.angles.append((-math.pi / 2, -10.765, 4.886))
        for h in (3.507, 6.313):
            for px in (-2.27, 2.27):
                opening(self, px, 0.102, h, 1.658, 1.913, 2, 2, DARK)
                self.rail(px, -0.272, h, 1.808, 0.234)
            opening(self, 0, 0.102, h + 0.439, 0.702, 0.813, 1, 1, DARK)
        self.angles.pop()


def build(m, key):
    s = REGISTER[key]
    home = Court(rows()[key], dict(s, wall="brick", door="white"))
    if s["number"] == "shops":
        home.shop()
    elif s["number"].startswith("22-"):
        home.flats(int(s["plot"]))
    elif "-" in s["number"]:
        home.stair(int(s["plot"]))
    else:
        home.house(int(s["plot"]))
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
