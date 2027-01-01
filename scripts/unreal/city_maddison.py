"""Maddison Street west side, through-passage end and two court shutters."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/maddison.json").read_bytes())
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


class Maddison(Row):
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

    def shutter(self, x, w=2.352):
        c = (123, 79, 57)
        self.box(x, -0.068, -0.311, w + 0.163, 0.147, 2.587, CHAR, "paint")
        for j in range(18):
            self.panel(x, 0.159, -0.211 + j * 0.136, w, 0.128, c)
        self.box(x, -0.154, 1.081, 0.108, 0.064, 0.053, INK, "paint")
        self.box(x, -0.039, 2.292, w + 0.273, 0.161, 0.211, (148, 84, 53), "brick")
        for x1 in np.linspace(x - w / 2, x + w / 2, 24):
            self.panel(x1, 0.131, 2.294, 0.014, 0.209, SAND)

    def garages(self):
        prism(
            self,
            self.plan,
            -0.813,
            4.246,
            (141, 85, 59),
            "brick",
            axis=1,
            ridge=2.723,
            rise=0.617,
            roof=(164, 99, 66),
        )
        for x in (self.w * 0.249, self.w * 0.751):
            self.shutter(x, 2.381)
        self.box(self.w / 2, -0.092, 2.518, self.w + 0.133, 0.264, 0.137, INK, "paint")
        self.box(self.w / 2, 2.704, 4.199, self.w, 0.226, 0.125, (170, 101, 68), "tile")
        for y in np.arange(0.18, 2.631, 0.311):
            self.box(
                self.w / 2,
                y,
                2.563 + y * 0.617,
                self.w,
                0.059,
                0.047,
                (131, 81, 57),
                "tile",
            )

    def six(self):
        from match_forest import lantern

        w = self.w
        prism(
            self,
            self.plan,
            -1.19,
            8.136,
            (135, 77, 50),
            "brick",
            axis=1,
            ridge=4.363,
            rise=0.511,
            roof=(127, 79, 54),
        )
        self.box(w / 2, -0.046, 2.616, w, 0.142, 3.198, WHITE, "paint")
        self.box(w / 2, -0.084, 5.764, w + 0.064, 0.213, 0.158, CHAR, "paint")
        self.light(1.437, 4.134, 1.893, 1.348, 0.145, TEAK, 2)
        self.light(4.272, 4.131, 1.128, 1.333, 0.149, TEAK, 1)
        self.box(0.107, -0.096, -0.223, 0.116, 0.117, 6.136, CHAR, "paint")
        for i in range(53):
            self.panel((i + 0.5) * w / 53, 0.073, 2.422, 0.082, 0.184, (113, 57, 36))
        x = w * 0.503
        lantern(self, x, 2.795)
        self.box(x, -0.068, -0.143, 0.971, 0.157, 2.351, (67, 37, 31), "paint")
        for s in (-1, 1):
            for j in range(2):
                self.panel(
                    x + s * 0.199, 0.154, 0.111 + j * 0.799, 0.322, 0.653, (91, 52, 46)
                )
        self.box(x, -0.177, 0.939, 0.449, 0.058, 0.072, BUFF, "paint")
        self.box(x + 0.386, -0.169, 0.83, 0.085, 0.073, 0.147, WARM, "paint")
        for a, b in pairwise(np.linspace(0, math.pi, 11)):
            self.poly(
                [
                    (x, -0.163, 1.759),
                    (x + 0.373 * math.cos(a), -0.163, 1.759 + 0.302 * math.sin(a)),
                    (x + 0.373 * math.cos(b), -0.163, 1.759 + 0.302 * math.sin(b)),
                ],
                (59, 74, 81),
                "glass",
            )
        self.face(0)
        self.box(w / 2, -0.063, 2.671, w, 0.155, 3.171, PALE, "paint")
        self.light(3.956, 4.018, 1.667, 1.392, 0.153, TEAK, 2)
        self.light(1.584, 4.017, 0.883, 1.398, 0.153, TEAK, 1)
        self.angles.pop()
        self.face(2)
        self.shutter(1.24, 2.014)
        self.shutter(3.968, 2.273)
        self.angles.pop()

    def terrace(self):
        from match_forest import lantern, planter

        n = self.n
        w = self.w
        prism(
            self,
            self.plan.intersection(sh.box(-1, -1, 9, 6.82)),
            -1.127,
            self.h,
            (134, 77, 53),
            "brick",
            axis=1,
            ridge=3.538,
            rise=0.479,
            roof=(107, 79, 57),
        )
        prism(
            self,
            self.plan.intersection(sh.box(-1, 6.82, 9, 12)),
            -1.11,
            3.031,
            (125, 77, 53),
            "brick",
            axis=1,
            ridge=8.212,
            rise=0.312,
            roof=PITCH,
        )
        self.box(w / 2, -0.092, 5.466, w, 0.228, 0.154, CHAR, "paint")
        wood = (86, 54, 44)
        x = w - 1.544
        self.box(x, -0.074, 2.654, 2.716, 0.194, 2.789, wood, "paint")
        for j in range(18):
            self.panel(
                x,
                0.181,
                2.698 + j * 0.146,
                2.662,
                0.134,
                (115 + 4 * (j % 3), 77, 58),
                "paint",
            )
        self.light(x, 3.777, 1.881, 1.396, 0.205, wood, 3)
        for s in (-1, 1):
            self.box(
                x + s * 1.317,
                -0.132,
                -0.543,
                0.338,
                0.305,
                6.012,
                (120, 63, 41),
                "brick",
            )
        self.box(x, -0.058, -0.477, 2.287, 0.136, 3.112, BROWN, "paint")
        self.box(x, -0.079, -0.165, 1.007, 0.139, 2.374, CHAR, "paint")
        self.panel(x + 0.315, 0.161, 0.439, 0.156, 1.471, (111, 97, 63))
        self.box(x - 0.108, -0.161, 1.038, 0.439, 0.063, 0.073, WARM, "paint")
        self.box(x, -0.181, 2.473, 2.583, 0.418, 0.207, BROWN, "paint")
        self.box(x - 1.754, -0.057, 1.063, 0.289, 0.134, 0.858, SAND, "brick")
        self.light(x - 1.746, 1.127, 0.243, 0.697, 0.153, wood, 1)
        if n == "2871":
            self.box(1.699, -0.061, 2.69, 3.334, 0.172, 2.751, (72, 43, 45), "paint")
            for j in range(20):
                self.panel(1.678, 0.158, 2.745 + j * 0.133, 3.262, 0.113, (96, 54, 53))
            self.light(1.691, 3.996, 2.212, 1.244, 0.171, TEAK, 3)
            self.light(1.632, 1.184, 2.917, 1.257, 0.092, TEAK, 3)
            self.panel(1.632, 0.129, 1.512, 2.896, 0.069, TEAK)
            self.box(1.645, -0.073, 0.71, 2.963, 0.146, 0.393, (91, 52, 44), "brick")
            planter(self, 2.582, 0, 1.411)
        else:
            self.box(
                (w - 3.01) / 2, -0.037, 2.642, w - 3.019, 0.113, 2.818, WHITE, "paint"
            )
            self.light(1.421, 3.919, 1.191, 1.324, 0.111, TEAK, 2)
            self.light(0.794, 1.201, 0.542, 1.149, 0.115, TEAK, 1)
            self.light(1.687, 1.201, 0.569, 1.146, 0.115, TEAK, 1)
            planter(self, 1.802, 0, 2.882)
        self.box(0.216, -0.122, -0.306, 0.094, 0.15, 5.936, CHAR, "paint")
        if n != "2871":
            lantern(self, 2.519, 2.713)
        else:
            self.box(x, -0.233, 2.697, 2.747, 0.181, 2.714, WHITE, "paint")
            self.light(x, 3.953, 1.148, 1.295, 0.33, TEAK, 2)
        for x in np.linspace(0.346, 3.26, 14):
            self.box(x, -0.381, 0.641, 0.032, 0.039, 0.447, TEAK, "paint")
        self.box(1.803, -0.372, 1.06, 2.969, 0.063, 0.047, TEAK, "paint")
        if n == "2912":
            self.face(2)
            self.light(3.756, 3.388, 1.923, 1.586, 0.092, PALE, 2)
            for x in np.linspace(0.203, 1.922, 11):
                self.box(x, -0.157, -0.3, 0.031, 0.04, 1.184, INK, "paint")
            self.box(1.07, -0.157, 0.822, 1.822, 0.058, 0.051, INK, "paint")
            self.angles.pop()
        for i in range(3, len(self.outline) - 1):
            width = self.face(i)
            if width > 2.69 and self.outline[i, 1] > 6.8:
                self.light(0.5 * width, 0.823, 1.532, 1.38, 0.123, TEAK, 2)
            self.angles.pop()


def build(m, key):
    site = Maddison(rows()[key], REGISTER[key])
    if site.n == "2855":
        site.garages()
    elif site.n == "2857":
        site.six()
    else:
        site.terrace()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
