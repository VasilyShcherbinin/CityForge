"""Western Docks pumping hall and two separate low service plots."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/pumphouse.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (154, 82, 56)
TEAL = (62, 76, 76)


class Port(Row):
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

    def hall(self):
        # Retain the original plan at grade. The crown centres reflect
        # the survey rather than a symmetrical division of this outline.
        prism(self, self.plan, -1.182, 7.683, CLAY, "brick", roof=(91, 82, 75))
        for j, (x0, x1, c) in enumerate(
            ((-0.235, 8.369, 3.18), (8.369, 21.186, 13.58))
        ):
            left, right = [(x0, -0.164, 7.729), (x1, -0.164, 7.729)]
            far, near = [(x1, 25.896, 7.729), (x0, 25.896, 7.729)]
            a = (c, 4.718, self.h)
            b = (c, 18.988, self.h)
            for patch in (
                [left, right, a],
                [right, far, b, a],
                [far, near, b],
                [near, left, a, b],
            ):
                self.poly(patch, (103 + 7 * j, 83 + 4 * j, 69), "tile")
            self.box(
                c, 11.815, self.h - 0.041, 0.191, 14.276, 0.126, (125, 97, 77), "tile"
            )
        self.box(8.367, 12.835, 7.718, 1.735, 24.946, 0.473, SLATE)
        for i in range(6):
            w = self.face(i)
            self.box(w * 0.5, -0.087, 6.236, w + 0.071, 0.234, 1.428, (207, 191, 160))
            self.box(w * 0.5, -0.168, 6.131, w + 0.089, 0.329, 0.132, PALE)
            self.box(w * 0.5, -0.136, 7.444, w + 0.088, 0.384, 0.192, PALE)
            self.box(w * 0.5, -0.176, 7.637, w + 0.278, 0.464, 0.132, INK)
            count = (4, 2, 7, 4, 2, 7)[i]
            for j in range(count):
                span = w / count
                x = (j + 0.5) * span
                self.panel(x, 0.214, 6.47, span - 0.602, 0.729, (189, 175, 153))
                self.panel(x, 0.228, 6.521, span - 0.765, 0.624, (222, 208, 179))
                self.box(x, -0.069, 1.44, span - 0.665, 0.171, 0.112, PALE)
                self.panel(x, 0.048, 1.578, span - 0.849, 4.468, (60, 56, 49))
                self.panel(x, 0.062, 1.626, span - 0.993, 4.313, (77, 86, 84), "glass")
                for dx in np.linspace(-0.274, 0.274, 6):
                    self.box(x + dx * span, -0.081, 1.62, 0.061, 0.101, 4.323, INK)
                for z in (2.423, 3.228, 4.033, 4.838, 5.643):
                    self.panel(x, 0.136, z, span - 0.978, 0.066, INK)
                if (i, j) in ((0, 2), (3, 1), (5, 4)):
                    self.door(x, (52, 54, 47), 1.382, span - 0.878)
                    self.panel(x, 0.103, 0.032, 0.031, 1.245, INK)
            self.angles.pop()
        self.box(17.011, -0.109, 1.817, 0.207, 0.181, 0.521, TEAL)
        for j in range(16):
            t = math.tau * j / 16
            self.box(
                17.011 + 0.407 * math.cos(t),
                -0.201,
                2.053 + 0.407 * math.sin(t),
                0.159,
                0.128,
                0.148,
                (226, 220, 189),
            )
        self.box(8.379, -0.165, -0.221, 0.124, 0.202, 7.745, INK)
        for i in (0, 1, 2, 3, 4, 5):
            w = self.face(i)
            self.box(w * 0.5, -0.016, -0.357, w, 0.062, 0.615, (107, 60, 48), "brick")
            self.angles.pop()

    def booth(self):
        prism(
            self,
            self.plan,
            -0.689,
            0.112,
            (133, 132, 122),
            "stone",
            roof=(143, 141, 131),
        )
        hut = self.plan.intersection(sh.box(0, 0.558, 2.62, 7.645))
        prism(self, hut, 0.084, self.h, (196, 191, 174), roof=(199, 196, 182))
        self.box(1.281, 4.098, 2.741, 2.776, 7.269, 0.215, PALE)
        for angle, x, y in ((math.pi * 0.5, 2.62, 0.558), (-math.pi * 0.5, 0, 7.645)):
            self.angles.append((angle, x, y))
            self.door(1.16, TEAL)
            for u in (2.613, 4.035, 5.454):
                self.light(u, 1.019, 1.309, 1.298, 0.047, INK)
            self.angles.pop()
        self.angles.append((0, 0, 0.558))
        self.light(1.311, 1.033, 1.736, 1.281, 0.062, TEAL, 2)
        self.angles.pop()

    def yard(self):
        upper = self.plan.intersection(sh.box(0.684, -1, 6, 23))
        prism(
            self,
            upper,
            -0.762,
            5.18,
            CLAY,
            "brick",
            axis=0,
            ridge=0.684,
            rise=0.092,
            roof=(129, 123, 111),
        )
        prism(self, self.plan - upper, -0.763, 4.078, CLAY, "brick", roof=SLATE)
        for i in (1, 3, 5, 7, 9, 11, 13):
            w = self.face(i)
            self.box(w * 0.5, -0.069, 4.612, w + 0.024, 0.161, 0.176, SLATE)
            if i in (3, 7, 11):
                self.panel(w * 0.5, 0.031, -0.071, w - 0.279, 3.522, INK)
                self.panel(w * 0.5, 0.051, -0.03, w - 0.418, 3.376, (104, 107, 98))
                for z in np.linspace(0.075, 3.276, 20):
                    self.panel(w * 0.5, 0.066, z, w - 0.484, 0.024, (75, 77, 73))
                self.box(w * 0.5, -0.128, 3.374, w - 0.177, 0.226, 0.189, SLATE)
                self.lamp(w * 0.5, 3.796)
            self.angles.pop()


def build(m, key):
    site = Port(rows()[key], REGISTER[key])
    {"2105": site.hall, "2286": site.booth, "2241": site.yard}[site.n]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
