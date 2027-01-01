"""Grouped service fronts in Woolston and Itchen. See the register for exposure and scope."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, WHITE
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/eastbays.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RED = (137, 65, 46)
PALE = (166, 157, 133)
GREY = (154, 145, 129)
LIME = (189, 181, 157)
DARK = (52, 48, 43)
PINE = (41, 98, 69)
BLUE = (41, 93, 146)
IRON = (40, 43, 49)
GLASS = (86, 88, 87)
NAVY = (46, 57, 75)
ZINC = (92, 115, 138)


class Plot(Base):
    def edge_top(self, x=0):
        return self.high - self.pitch * abs(x - self.peak)

    def leaf(self, x, w, h, col, depth=0.031):
        z = min(self.surface(x, 0) - 0.253, h - 1.6)
        self.box(x, -depth, z, w + 0.096, 0.089, h - z + 0.047, IVORY, "paint")
        self.box(x, -depth - 0.046, z, w, 0.039, h - z, col, "paint")
        tint = tuple(max(0, c - 23) for c in col)
        for t in np.arange(h - 0.145, z + 0.084, -0.144):
            self.box(x, -depth - 0.067, t, w, 0.018, 0.012, tint, "paint")
        self.box(x, -depth - 0.103, h - 0.998, 0.126, 0.038, 0.041, IRON, "paint")

    def shared(self, n):
        cnt = 2 if n == "1432" else 3
        # Recess doors slightly behind the footprint where the apron is on a drive cell.
        if n == "1432":
            self.width -= 0.231
            self.shape = self.shape.intersection(sh.box(-10, -1, self.width * 0.5, 12))
        self.angles.append((0, 0, 0.368))
        prism(
            self,
            sh.affinity.translate(
                self.shape.intersection(sh.box(-10, 0.368, 10, 24)), 0, -0.368
            ),
            -1.392,
            self.high,
            RED,
            "brick",
            1,
            self.peak,
            self.pitch,
            (96, 90, 86),
        )
        self.course(self.edge_top() - 0.111, DARK)
        w = self.width / cnt
        for i in range(cnt):
            x = (i - (cnt - 1) * 0.5) * w
            self.leaf(
                x,
                w - 0.297,
                min(self.edge_top() - 0.172, 2.323),
                IVORY if cnt == 3 else GREY,
            )
        self.angles.pop()

    def narrow(self, n):
        outer = n in ("0999", "3563", "3564", "3888")
        mat = {
            "0999": RED,
            "0987": (175, 146, 95),
            "3888": (159, 127, 98),
            "3563": GREY,
            "3564": GREY,
        }.get(n, (180, 177, 165))
        inset = n in ("0987", "0999", "3881", "4147")
        if n == "3881":
            self.width -= 0.192
            self.shape = self.shape.intersection(sh.box(-10, -1, self.width * 0.5, 12))
        shape = self.shape
        if inset:
            shape = sh.affinity.translate(
                shape.intersection(sh.box(-12, 0.419, 12, 22)), 0, -0.419
            )
            self.angles.append((0, 0, 0.419))
        prism(
            self,
            shape,
            -1.827,
            self.high,
            mat,
            "brick" if n in ("0987", "0999") else "paint",
            0 if outer else 1,
            self.peak,
            self.pitch,
            SLATE,
        )
        w = self.width
        if outer:
            for x in (-w * 0.5, w * 0.5):
                self.poly(
                    [
                        (x, -0.057, self.edge_top(x)),
                        (self.peak, -0.057, self.high),
                        (self.peak, -0.057, self.high - 0.099),
                        (x, -0.057, self.edge_top(x) - 0.099),
                    ],
                    DARK if n == "0999" else IVORY,
                    "paint",
                )
        else:
            self.course(self.edge_top() - 0.073, SLATE)
        if n == "0999":
            top = min(self.edge_top(w * 0.5), self.edge_top(-w * 0.5))
            self.poly(
                [
                    (-w * 0.488, -0.043, top),
                    (w * 0.49, -0.043, top),
                    (self.peak, -0.043, self.high - 0.017),
                ],
                WHITE,
                "paint",
            )
            self.door(0.012, w - 0.218, top - 0.106, IRON, double=True)
            self.angles.pop()
            self.run(2)
            opening(self, 0.47, 0.064, 0.961, 0.891, 0.974, 2, 1, WHITE)
            self.door(-2.377, 0.828, 1.93, IVORY)
            self.angles.pop()
        elif n == "3888":
            self.door(1.114, 0.833, 2.123, WHITE, boards=False)
            opening(self, 1.114, 0.187, 0.958, 0.677, 1.062, 1, 1, IRON)
            opening(self, -0.476, 0.075, 0.901, 1.328, 1.193, 2, 1, WHITE)
        elif n in ("3563", "3564"):
            self.leaf(
                0,
                w - 0.334,
                2.405 if n == "3563" else 2.219,
                (220, 198, 155) if n == "3563" else IVORY,
            )
            if n == "3564":
                self.box(
                    w * 0.5 - 0.076, -0.023, -0.462, 0.145, 0.127, 2.85, RED, "brick"
                )
        elif n == "0987":
            self.leaf(0, w - 0.624, 1.729, (134, 38, 27))
            self.course(1.798, IVORY)
        elif n == "3881":
            self.door(0.01, w - 0.304, 1.719, (41, 36, 32), double=True, z=-0.627)
            for x in (-w * 0.47, w * 0.47):
                self.box(x, -0.052, -0.702, 0.111, 0.138, 2.577, WHITE, "paint")
            self.angles.pop()
            self.run(3)
            opening(self, -1.141, 0.087, 1.292, 1.027, 0.327, 2, 1, IVORY)
            self.angles.pop()
        elif n == "3600":
            opening(self, -0.04, 0.097, 1.659, 1.339, 0.39, 3, 1, DARKGREY)
            self.run(3)
            for z in np.arange(0.153, 1.975, 0.272):
                self.course(z, DARKGREY)
            for x in (-2.599, -1.304, 0, 1.316, 2.54):
                self.box(x, -0.078, -0.561, 0.141, 0.16, 2.508, GREY, "paint")
            self.angles.pop()
        else:
            self.leaf(0, w - 0.346, 1.793, IVORY)
            if n == "3840":
                self.run(1)
                for x in (-1.642, -0.337, 1.03):
                    opening(self, x, 0.076, 1.224, 0.896, 0.393, 1, 1, IVORY)
                self.angles.pop()

    def generate(self):
        n = self.number
        if n in ("0244", "1432", "1437"):
            self.shared(n)
        elif n == "0255":
            side = self.shape.intersection(sh.box(1.43, -1, 12, 12))
            prism(self, side, -1.53, 3.538, RED, "brick", 1, 1.606, 0.047, SLATE)
            prism(
                self,
                self.shape.intersection(sh.box(-10, -1, 1.43, 12)),
                -1.594,
                self.high,
                BRICK,
                "brick",
                1,
                self.peak,
                self.pitch,
                DARK,
            )
            self.box(-0.71, -0.038, -0.41, 3.266, 0.114, 2.818, WHITE, "paint")
            self.box(-0.71, -0.089, -0.455, 3.04, 0.076, 2.734, IRON, "paint")
            self.box(-2.615, -0.073, 2.008, 0.166, 0.181, 0.191, IVORY, "paint")
            self.pipe(1.243, -0.088, 2.648, WHITE)
        elif n == "1663":
            prism(
                self,
                self.shape,
                -1.59,
                self.high,
                RED,
                "brick",
                1,
                self.peak,
                self.pitch,
                DARKGREY,
            )
            self.course(2.104, IVORY)
            opening(self, -0.374, 0.078, 0.534, 2.337, 1.34, 3, 1, WHITE)
            self.door(1.609, 0.754, 1.919, (70, 56, 49))
            self.yard(-1.734, 1.804, -0.949, -0.018, (168, 160, 143))
        elif n == "2771":
            prism(
                self,
                self.shape,
                -1.34,
                self.high,
                IVORY,
                "paint",
                1,
                self.peak,
                self.pitch,
                SLATE,
            )
            self.course(2.152, DARK)
            self.door(-1.807, 0.879, 1.964, IVORY)
            opening(self, -1.807, 0.179, 1.215, 0.623, 0.641, 1, 1, WHITE)
            opening(self, 0.233, 0.081, 0.913, 1.516, 0.91, 2, 1, WHITE)
            opening(self, 2.245, 0.081, 1.291, 0.918, 0.512, 2, 1, WHITE)
            self.pipe(1.45, -0.091, 2.165, WHITE)
        else:
            self.narrow(n)


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
