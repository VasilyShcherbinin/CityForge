"""Back ranges on the High Street. Preserve the previously verified frontages."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/innyards.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (154, 82, 56)
TEAL = (62, 76, 76)

SASH = (219, 211, 194)
OAK = (57, 44, 36)
TILE = (126, 78, 54)


class Inn(Row):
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

    def door(self, x, col, h=2.137, w=0.994):
        self.panel(x, 0.053, -0.178, w, h + 0.178, INK)
        self.panel(x, 0.073, 0.027, w - 0.11, h - 0.069, col)
        self.box(x - w * 0.331, -0.115, 0.888, 0.124, 0.074, 0.042, SLATE)

    def lamp(self, x, z):
        self.box(x, -0.12, z, 0.405, 0.242, 0.254, INK)
        self.box(x, -0.263, z + 0.051, 0.355, 0.062, 0.162, PALE)

    def sash(self, x, z, w=1.113, h=1.611):
        self.light(x, z, w, h, 0.074, SASH, 2)
        for j in (1, 2, 3):
            self.panel(
                x, 0.122, z + h * j / 4, w - 0.061, 0.032 if j != 2 else 0.074, SASH
            )
        self.box(x, -0.124, z - 0.125, w + 0.199, 0.277, 0.113, PALE, "stone")

    def rear(self):
        p = self.plan.intersection(sh.box(1.342, -1, 11, 25))
        prism(
            self,
            p,
            -1.117,
            self.h,
            (214, 207, 185),
            axis=0,
            ridge=4.723,
            rise=0.519,
            roof=TILE,
        )
        self.angles.append((-math.pi * 0.5, 1.342, 20.235))
        self.box(10.088, -0.1, 6.409, 20.213, 0.279, 0.186, INK)
        for i in range(9):
            x = 1.262 + i * 2.522
            if x < 20.16:
                self.sash(x, 3.982, 0.949, 1.651)
                if i in (0, 3, 6):
                    tone = ((77, 116, 123), (134, 67, 45), (111, 45, 39))[i // 3]
                    self.door(x, tone, 2.162, 1.179)
                    self.light(x, 1.085, 0.858, 0.719, 0.116, tone, 3)
                else:
                    self.sash(x, 0.726, 1.12, 1.619)
            self.box(0.053 + i * 2.504, -0.041, -0.179, 0.112, 0.106, 6.682, OAK)
        for z in (2.744, 3.375, 5.928):
            self.box(10.089, -0.061, z, 20.153, 0.117, 0.104, OAK)
        self.angles.pop()
        self.box(4.434, 3.124, 7.768, 0.714, 0.894, 1.682, (149, 87, 65), "brick")
        self.box(4.434, 3.124, 9.357, 0.79, 0.984, 0.124, PALE)
        for y in (2.886, 3.404):
            self.lathe(
                4.43, y, [(0.151, 9.453), (0.108, 9.799), (0.147, 9.93)], TILE, 9
            )
        self.face(6)
        for x in (2.112, 4.687):
            self.sash(x, 0.916)
            self.sash(x, 4.119)
        self.angles.pop()

    def court(self):
        west = sh.box(-5, -4, 12.424, 9)
        lower = self.plan.intersection(west)
        prism(
            self,
            lower,
            -1.318,
            9.084 + 2.286,
            (218, 213, 198),
            axis=1,
            ridge=5.239,
            rise=0.485,
            roof=SLATE,
        )
        east = self.plan - west
        pitch = sh.box(10, -5, 38, 2.724)
        prism(
            self,
            east.intersection(pitch),
            -1.318,
            self.h,
            (222, 216, 203),
            axis=1,
            ridge=0.159,
            rise=0.944,
            roof=(97, 70, 57),
        )
        prism(
            self,
            east - pitch,
            -1.318,
            11.584,
            (211, 205, 184),
            axis=1,
            ridge=5.721,
            rise=0.456,
            roof=SLATE,
        )
        for i in (0, 2, 3):
            w = self.face(i)
            top = 9.904 if i == 0 else 11.031 if i == 2 else 9.123
            self.box(
                w * 0.5, -0.132, top - 0.268, w + 0.036, 0.312, 0.154, SASH, "stone"
            )
            for x in (0.163, w - 0.179):
                self.box(x, -0.137, -0.691, 0.093, 0.144, top + 0.533, TEAL)
            count = 4 if i == 0 else 7 if i == 2 else 2
            for j in range(count):
                x = (j + 0.5) * w / count
                if j == 0:
                    self.door(x, TEAL, 2.415, 1.295)
                    self.lamp(x, 2.671)
                else:
                    self.sash(x, 0.764)
                self.sash(x, 3.846)
                self.sash(x, 6.964)
                if i == 2:
                    self.sash(x, 9.339, 0.89, 1.016)
            self.angles.pop()
        self.box(27.151, 0.332, 12.754, 0.681, 0.736, 1.399, CLAY, "brick")
        self.box(27.151, 0.332, 14.109, 0.791, 0.814, 0.127, PALE)

    def bank(self):
        p = self.plan - sh.box(-2, 4.712, 22.986, 10)
        added = sh.box(22.986, 4.712, 36.0, 8.0)
        prism(
            self,
            p - added,
            -1.119,
            self.h,
            (221, 215, 195),
            axis=1,
            ridge=1.089,
            rise=0.426,
            roof=SLATE,
        )
        prism(
            self,
            p.intersection(added),
            -1.118,
            10.34,
            (220, 213, 196),
            roof=(105, 100, 92),
        )
        self.angles.append((math.pi, 22.986, 4.712))
        self.box(11.546, -0.104, 10.069, 23.156, 0.241, 0.132, SASH)
        for j in range(8):
            x = (j + 0.5) * 2.877
            for z in (0.92, 4.09, 7.321):
                self.sash(x, z, 1.173, 1.494)
            if j in (1, 5):
                self.box(x + 1.232, -0.174, -0.448, 0.113, 0.096, 10.648, INK)
        self.angles.pop()
        for j in (1, 2, 3):
            w = self.face(j)
            for x in np.arange(1.41, w - 0.5, 2.79):
                for z in (1.128, 4.211, 7.341):
                    self.sash(x, z)
            self.angles.pop()

    def star(self):
        stop = sh.box(-1, -1, 9, 13.845)
        prism(
            self,
            self.plan.intersection(stop),
            -1.498,
            self.h,
            (114, 67, 56),
            "brick",
            axis=0,
            ridge=3.676,
            rise=0.462,
            roof=(85, 75, 66),
        )
        beyond = self.plan - stop
        prism(self, beyond, -1.494, 5.113, (221, 209, 182), roof=SLATE)
        prism(self, beyond, 5.113, 7.918, (127, 79, 70), "brick", roof=(139, 124, 108))
        self.box(5.662, 18.556, 7.836, 0.242, 0.271, 0.358, SLATE)
        self.box(5.662, 18.556, 8.141, 0.327, 0.365, 0.077, INK)
        self.box(4.73, 17.887, 7.883, 0.188, 0.211, 0.141, SLATE)
        for i in (1, 2):
            w = self.face(i)
            if i == 1:
                self.box(w * 0.5, -0.093, 11.329, w + 0.036, 0.264, 0.214, INK)
                for x in (1.319, 4.512, 7.683, 10.506):
                    for z in (0.683, 3.629, 6.585, 9.311):
                        self.sash(x, z, 0.937, 1.312)
            else:
                self.box(1.042, -0.102, 11.306, 2.081, 0.251, 0.186, INK)
                self.box(11.597, -0.136, 7.784, 19.283, 0.314, 0.213, PALE)
                self.box(11.597, -0.091, 5.042, 19.262, 0.244, 0.151, SASH)
                self.box(11.597, -0.072, 2.364, 19.271, 0.171, 0.116, TEAL)
                for j in range(7):
                    x = 3.232 + j * 2.514
                    self.sash(x, 5.771, 0.831, 1.301)
                    if j in (0, 4):
                        self.door(x, TEAL)
                        self.lamp(x, 2.778)
                    else:
                        self.sash(x, 0.727, 1.015, 1.233)
                    if j not in (0, 6):
                        self.sash(x, 3.202, 0.887, 1.162)
                for x in (2.109, 5.913, 15.679, 20.877):
                    self.box(x, -0.191, -0.486, 0.117, 0.109, 8.232, INK)
            self.angles.pop()

    def ridge(self):
        top = sh.box(-1, -1, 9, 6.531)
        prism(
            self,
            self.plan.intersection(top),
            -0.922,
            self.h,
            (122, 78, 64),
            "brick",
            roof=(88, 83, 77),
        )
        prism(
            self,
            self.plan - top,
            -0.921,
            6.16,
            (156, 85, 63),
            "brick",
            axis=0,
            ridge=0,
            rise=0.13,
            roof=(131, 78, 56),
        )
        w = self.face(1)
        self.box(19.837, -0.091, 5.054, 26.461, 0.244, 0.145, TEAL)
        for x in (1.754, 8.569, 17.745, 27.384):
            self.door(x, TEAL)
            self.lamp(x, 2.598)
        for x in np.arange(2.504, w - 1.111, 3.338):
            self.light(x, 3.423, 1.831, 0.98, 0.073, INK, 3)
        self.angles.pop()

    def castle(self):
        wing = sh.box(-10, 28.266, 8, 39)
        prism(
            self, self.plan - wing, -1.164, self.h, (185, 171, 152), roof=(97, 103, 102)
        )
        prism(
            self,
            self.plan.intersection(wing),
            -1.164,
            8.611,
            (186, 173, 157),
            roof=(119, 122, 119),
        )
        for i in (0, 1, 2, 3, 4, 5, 6, 7):
            w = self.face(i)
            h = 8.628 if i in (3, 4, 5, 6) else self.h
            self.box(w * 0.5, -0.025, h - 0.038, w + 0.036, 0.145, 0.196, SLATE)
            self.box(w * 0.5, -0.057, h - 0.436, w + 0.021, 0.145, 0.184, PALE)
            if i in (4, 6, 7):
                self.box(0.661, -0.118, -0.688, 1.286, 0.304, h + 0.516, CLAY, "brick")
                for j, x in enumerate(np.arange(2.346, w - 0.499, 2.951)):
                    if j:
                        self.light(x, 0.904, 1.431, 1.465, 0.082, WHITE, 2)
                    else:
                        self.door(x, TEAL)
                    for z in (3.476, 6.204):
                        self.light(x, z, 1.478, 1.379, 0.081, WHITE, 2)
            self.angles.pop()
        self.box(3.826, 2.822, 9.356, 3.754, 5.426, 0.713, (80, 86, 88))


def build(m, key):
    site = Inn(rows()[key], REGISTER[key])
    {
        "2444": site.rear,
        "2463": site.court,
        "2480": site.bank,
        "2673": site.star,
        "2742": site.ridge,
        "2841": site.castle,
    }[site.n]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
