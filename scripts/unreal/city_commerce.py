"""City Commerce Centre, Central Bridge and the service yard."""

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

REGISTER = json.loads(Path("studies/city-pass/commerce.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (154, 82, 56)
TEAL = (62, 76, 76)


class Works(Row):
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

    def portal(self, x, w, entry_left, hue, door, mark="", unit=""):
        sig = -1 if entry_left else 1
        c = x - sig * w * 0.248
        g = x + sig * w * 0.248
        self.panel(g, 0.076, -0.174, w * 0.49, 4.982, (77, 98, 110), "glass")
        for t in (-1.487, -0.492, 0.492, 1.487):
            self.box(g + w * 0.159 * t, -0.105, -0.086, 0.091, 0.123, 5.046, hue)
        for z in (0.18, 1.118, 2.118, 3.077, 4.781):
            self.box(g, -0.121, z, w * 0.489, 0.132, 0.082, hue)
        self.box(g + w * 0.124 * sig, -0.192, 1.062, 0.041, 0.078, 0.303, PALE)
        self.panel(c, 0.07, -0.257, 0.485 * w, 5.024, door)
        self.box(c, -0.154, 4.638, 0.5 * w, 0.324, 0.307, hue)
        for q in (-0.228, 0.228):
            self.box(c + q * w, -0.105, -0.075, 0.116, 0.211, 4.847, hue)
        for z in np.arange(0.229, 4.63, 0.305):
            self.panel(c, 0.084, z, w * 0.446, 0.021, np.asarray(door) * 0.778)
        if unit != "23":
            for dx in (-0.139, 0, 0.139):
                for z in (
                    (1.642, 2.065)
                    if unit == "15"
                    else (1.764,)
                    if unit != "6"
                    else (3.862,)
                ):
                    self.panel(c + dx * w, 0.105, z, w * 0.084, 0.309, INK)
                    self.panel(
                        c + dx * w,
                        0.113,
                        z + 0.046,
                        w * 0.072,
                        0.218,
                        (121, 130, 124),
                        "glass",
                    )
        for q in (-0.148, 0.148):
            self.box(c + w * q, -0.221, 4.754, 0.212, 0.241, 0.141, PALE)
        if mark:
            hue = (175, 79, 42) if mark == "VIKING" else (62, 63, 62)
            self.box(g, -0.143, 5.024, w * 0.48, 0.168, 0.939, hue)
            logo(self, mark, g, 0.252, 5.709, w * 0.422, 0.309, WHITE, None)
        if unit:
            onglass = unit == "23"
            if onglass:
                self.box(g - 1.067, -0.196, 2.309, 0.861, 0.131, 0.566, (135, 133, 129))
            logo(
                self,
                unit,
                g - 1.067 if onglass else c + w * 0.128,
                0.289 if onglass else 0.118,
                2.751 if onglass else 1.33,
                0.594,
                0.392,
                WHITE if onglass else INK,
                None,
            )

    def skin(self, edge, tone, h=6.211):
        width = self.face(edge)
        self.box(width * 0.5, -0.018, h - 0.027, width + 0.046, 0.172, 0.127, SLATE)
        n = max(1, round(width / 1.185))
        for j in range(n):
            x = width * (j + 0.5) / n
            self.panel(x, 0.031, -0.184, width / n - 0.016, h + 0.164, tone)
            self.box(j * width / n, -0.051, -0.219, 0.039, 0.058, h + 0.182, TEAL)
        return width

    def lights(self, axis, span, middle, half, top, rate, spacing):
        for x in np.arange(span[0], span[1], spacing):
            for side in (-1, 1):
                pts = []
                for a, b in (
                    (x - 0.493, 0.717),
                    (x + 0.493, 0.717),
                    (x + 0.493, half),
                    (x - 0.493, half),
                ):
                    y = middle + side * b
                    pts.append(
                        (*((a, y) if axis == 1 else (y, a)), top - b * rate + 0.033)
                    )
                self.poly(
                    pts if side == (1 if axis == 1 else -1) else pts[::-1],
                    (118, 136, 139),
                    "glass",
                )

    def bridge(self):
        prism(
            self,
            self.plan,
            -0.978,
            self.h,
            (125, 134, 126),
            axis=1,
            ridge=7.065,
            rise=0.089,
            roof=(151, 153, 144),
        )
        self.lights(1, (4.24, 98), 7.065, 5.472, self.h, 0.089, 4.43)
        for edge, n, shade in (
            (10, 4, (113, 130, 129)),
            (8, 7, (76, 79, 84)),
            (6, 3, (162, 157, 125)),
        ):
            w = self.skin(edge, shade, 6.461 if edge != 8 else 6.29)
            for j in range(n):
                unit = {
                    10: ("5A", "5", "4", "3"),
                    8: ("12", "11", "10", "9", "8", "7", "6"),
                    6: ("15", "14", "13"),
                }[edge][j]
                door = (
                    (156, 51, 37)
                    if unit in ("6", "7", "8", "9")
                    else (163, 117, 55)
                    if unit in ("10", "11")
                    else (164, 103, 112)
                    if edge == 6
                    else (81, 89, 88)
                )
                hue = (
                    (98, 59, 49)
                    if unit in ("10", "11")
                    else (106, 65, 69)
                    if edge == 6
                    else (55, 62, 67)
                )
                self.portal(
                    (j + 0.5) * w / n,
                    w / n,
                    j % 2 == 0,
                    hue,
                    door,
                    "VIKING" if unit == "6" else "",
                    unit if unit in ("6", "10", "11", "15") else "",
                )
            self.angles.pop()
        for edge in (0, 2, 4):
            w = self.skin(edge, (135, 138, 127), 6.526)
            for x in (w * 0.083, w * 0.844):
                self.panel(x, 0.059, -0.206, 1.247, 2.438, TEAL)
                self.box(x, -0.073, 1.202, 1.216, 0.064, 0.053, PALE)
            self.angles.pop()

    def end(self):
        prism(
            self,
            self.plan,
            -0.964,
            self.h,
            (123, 147, 121),
            axis=0,
            ridge=7.518,
            rise=0.084,
            roof=(140, 148, 134),
        )
        self.lights(0, (2.01, 43), 7.518, 5.066, self.h, 0.084, 3.596)
        for a, b in ((0.67, 7.403), (7.635, 14.333)):
            self.poly(
                [
                    (x, y, self.h - 0.084 * abs(x - 7.518) + 0.024)
                    for x, y in ((a, 13.955), (b, 13.955), (b, 26.376), (a, 26.376))
                ],
                (188, 183, 164),
            )
        self.skin(0, (151, 172, 147), 6.489)
        self.angles.pop()
        w = self.face(3)
        for j in range(6):
            x = w * (j + 0.5) / 6
            tone = (137, 159, 127) if j in (0, 5) else (70, 80, 88)
            self.panel(x, 0.033, -0.187, w / 6, 6.647, tone)
            for t in range(6):
                self.box(
                    x - w / 12 + t * w / 36, -0.062, 4.796, 0.033, 0.092, 1.651, TEAL
                )
            self.portal(
                x,
                w / 6,
                j % 2 == 0,
                (47, 78, 71) if j == 5 else TEAL,
                (67, 70, 71) if j == 5 else (82, 94, 103),
                unit="23" if j == 5 else "",
            )
        self.box(w * 0.5, -0.066, 6.429, w + 0.033, 0.18, 0.08, INK)
        self.angles.pop()

    def island(self):
        side = sh.box(0, -5, 36, 0.12)
        prism(
            self,
            self.plan - side,
            -0.981,
            self.h,
            (115, 130, 127),
            axis=1,
            ridge=7.713,
            rise=0.099,
            roof=(146, 148, 142),
        )
        prism(
            self,
            self.plan.intersection(side),
            -0.856,
            6.707,
            (119, 133, 129),
            axis=1,
            ridge=-4.345,
            rise=0.084,
            roof=(147, 150, 144),
        )
        self.lights(1, (2.941, 34), 7.713, 2.756, self.h, 0.099, 3.147)
        for i in (0, 2, 6, 8):
            w = self.skin(i, (111, 119, 119))
            self.portal(
                w * 0.5, min(w - 0.617, 9.115), i in (2, 6), TEAL, (102, 113, 116)
            )
            self.angles.pop()


def build(m, key):
    site = Works(rows()[key], REGISTER[key])
    {"2341": site.bridge, "2398": site.end, "2442": site.island}[site.n]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
