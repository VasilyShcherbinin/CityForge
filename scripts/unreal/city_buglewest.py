"""No. 8 and two south-western frontages. EA P_13093 surveyed roof breaks."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/buglewest.json").read_bytes())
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


class BugleWest(Row):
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

    def office(self, spec):
        # SU 41871 11103. Rings also supply the collision mask.
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        main, link, shed = [
            sh.set_precision(
                sh.Polygon((np.array(r) - a) @ np.array([u, [-u[1], u[0]]]).T), 0.001
            )
            for r in spec["solid_rings"]
        ]
        body = (212, 209, 201)
        prism(self, main, -0.85, 9.79, body)
        prism(self, link, -0.9, 2.84, (195, 191, 180))
        prism(self, shed, -0.91, 3.08, (184, 177, 156))
        for poly, z in [(main, 9.76), (link, 2.82), (shed, 3.04)]:
            for l, r in pairwise(sh.orient_polygons(poly).exterior.coords):
                dx, dy = np.subtract(r, l)
                w = math.hypot(dx, dy)
                self.angles.append((math.atan2(dy, dx), *l))
                self.box(
                    w * 0.5,
                    -0.014,
                    z,
                    w + 0.091,
                    0.21,
                    0.103,
                    (135, 132, 120),
                    "ashlar",
                )
                self.angles.pop()
        # Parapet above short stacks.
        for x, y, h in [(5.29, 5.42, 0.43), (12.97, 5.49, 0.39), (12.05, 9, 1.61)]:
            self.box(x, y, 9.68, 0.72, 0.75, h, SAND, "brick")
            self.box(x, y, 9.68 + h, 0.8, 0.82, 0.122, PALE, "ashlar")
            for off in [-0.17, 0.17]:
                self.lathe(
                    x + off,
                    y,
                    [(0.145, 9.77 + h), (0.099, 10.033 + h), (0.136, 10.09 + h)],
                    TEAK,
                    9,
                )
        for x in (6.56, 11.33):
            for z, h in [(0.77, 1.98), (4.02, 1.94), (7.21, 1.44)]:
                self.panel(x, -2.605, z - 0.042, 1.58, h + 0.131, (171, 169, 159))
                self.light(x, z, 1.47, h, -2.58, WHITE, 3)
                for j in range(1, 5):
                    self.panel(x, -2.514, z + j * h / 5, 1.368, 0.026, WHITE)
                self.box(x, 2.55, z - 0.086, 1.68, 0.247, 0.112, PALE, "ashlar")
        self.box(8.93, 0.19, -0.43, 9.88, 0.29, 0.766, (190, 175, 165), "ashlar")
        self.box(8.93, 0.19, 0.33, 9.92, 0.34, 0.084, PALE, "ashlar")
        for z in (0.52, 1.44):
            self.box(8.93, 0.18, z, 9.87, 0.048, 0.049, INK, "paint")
        for j, x in enumerate(np.linspace(4.05, 13.82, 53)):
            w = 0.044 if j % 13 == 0 else 0.023
            self.box(x, 0.18, 0.407, w, w, 1.194, INK, "paint")
            self.lathe(x, 0.18, [(0.047, 1.571), (0.014, 1.711)], INK, 5)
        self.box(8.9, 1.421, -0.176, 9.72, 2.231, 0.255, (91, 97, 72), "plain")
        self.angles.append((math.pi / 2, 4, 2.63))
        self.panel(1.55, 0.026, 0.06, 1.42, 2.55, PALE)
        self.panel(1.55, 0.053, 0.1, 1.19, 2.19, INK)
        self.light(1.55, 2.32, 1.184, 0.25, 0.06, WHITE, 3)
        for z in (3.96, 7.11):
            for x in (1.87, 5.45):
                self.light(x, z, 1.08, 1.41, 0.063, WHITE, 2)
        self.angles.pop()
        self.face(0)
        for x in (4.25, 8.36, 10.87):
            self.light(x, 1.52, 0.831, 0.91, 0.045, WHITE, 1)
        self.box(8.18, -0.08, 0.47, 11.74, 0.177, 0.175, WHITE, "paint")
        self.angles.pop()
        self.angles.append((math.atan2(-2.63, 9), -1, 29.45))
        for x in (3.15, 5.56):
            self.panel(x, 0.037, 0.15, 2.27, 2.32, NIGHT)
            for z in np.arange(0.26, 2.47, 0.225):
                self.panel(x, 0.051, z, 2.24, 0.041, SLATE)
        self.angles.pop()

    def schoolside(self):
        # Front range roof halves behind the pale wall head of west_french.
        for y in (3.28, 9.92):
            p = self.plan.intersection(sh.box(0.33, y - 3.27, 26.901, y + 3.27))
            prism(self, p, 9.706, 11.92, PALE, axis=1, ridge=y, rise=0.623)
        for x in (2.55, 24.51):
            for b in (3.48, 6.516):
                self.box(x, -1.651, b + 0.031, 4.59, 0.132, 0.158, WHITE, "paint")
                for i in (-1, 1):
                    self.box(
                        x + i * 2.24,
                        -0.982,
                        b + 0.187,
                        0.094,
                        1.325,
                        0.128,
                        WHITE,
                        "paint",
                    )
            self.box(x, -0.994, 9.61, 4.72, 1.515, 0.226, PALE, "paint")
            self.box(x, -1.734, 9.784, 4.76, 0.127, 0.089, SLATE, "paint")
        for x in (5.1, 21.96):
            self.pole(x, -0.561, 0.055, 0.21, 9.782, SLATE, 8)
            for z in (0.62, 3.32, 6.4, 9.1):
                self.box(x, -0.514, z, 0.127, 0.161, 0.073, INK, "paint")

    def showroom(self):
        bronze = (98, 81, 73)
        dark = (65, 69, 72)
        prism(
            self,
            self.plan.intersection(sh.box(-20, -11, 25, -0.012)),
            -0.712,
            4.259,
            (173, 174, 167),
        )
        prism(
            self,
            self.plan.intersection(sh.box(-20, -0.012, 25, 29)),
            -0.72,
            6.39,
            (183, 184, 179),
            axis=1,
            ridge=13.92,
            rise=0.077,
            roof=(194, 193, 185),
        )
        for i in (3, 4):
            length = self.face(i)
            w = length if i == 3 else 17.684
            n = round(w / 1.73)
            self.panel(w * 0.5, 0.023, 0.06, w, 4.47, GLASS, "glass")
            for j in range(n):
                x = (j + 0.5) * w / n
                for a, h in ((0.117, 2.88), (3.01, 1.459)):
                    tone = self.rng.uniform(0.73, 1.2)
                    self.panel(
                        x,
                        0.048,
                        a,
                        w / n - 0.046,
                        h,
                        np.array((96, 121, 128) if a > 1 else (80, 100, 109)) * tone,
                        "glass",
                    )
                self.box(j * w / n, -0.068, 0.021, 0.058, 0.14, 4.556, dark, "paint")
            for z in (0.12, 3.04, 4.28):
                self.box(w * 0.5, -0.106, z, w, 0.117, 0.063, dark, "paint")
            self.box(w * 0.5, -0.11, 4.414, w + 0.367, 0.507, 2.132, bronze, "paint")
            # Shallow alternating facets give the fascia its diamond seams.
            step = w / (n * 2)
            for j in range(1, n * 2):
                for z in (4.97, 6.019):
                    x = j * step
                    y = -0.378
                    self.poly(
                        [
                            (x - step, y, z),
                            (x, y, z - 0.505),
                            (x + step, y, z),
                            (x, y, z + 0.505),
                        ],
                        np.array(bronze) * self.rng.uniform(0.941, 1.068),
                        "paint",
                    )
            logo(self, "HYUNDAI", 4.523, 0.411, 5.515, 5.306, 0.628, WHITE, None)
            logo(self, "Richmond", w - 2.865, 0.414, 5.53, 3.81, 0.379, WHITE, None)
            if i == 3:
                c = 0.56 * w
                for x in (c - 1.386, c + 1.386):
                    self.box(x, -0.64, 0.06, 0.227, 1.445, 2.919, bronze, "paint")
                    self.box(
                        x, -1.361, 0.077, 0.159, 0.076, 2.857, (119, 101, 84), "paint"
                    )
                self.box(c, -0.646, 2.88, 3.019, 1.528, 0.41, bronze, "paint")
                self.light(c, 0.065, 2.517, 2.819, 0.202, INK, 2)
                for x in (c - 0.12, c + 0.12):
                    self.box(x, -0.277, 0.793, 0.029, 0.077, 0.808, WHITE, "paint")
                for x in (1.031, 22.901):
                    self.bollard(x, 1.037)
            else:
                self.box(w + 0.775, -0.267, -0.512, 1.543, 0.909, 7.034, SLATE, "paint")
                self.panel(
                    (length + w + 1.57) / 2, 0.041, 0.13, length - w - 1.57, 5.033, PALE
                )
                for x in (w + 3.747, w + 7.578):
                    self.panel(x, 0.075, 0.14, 3.377, 3.77, dark)
                    for z in np.arange(0.244, 3.761, 0.207):
                        self.panel(x, 0.09, z, 3.324, 0.18, SLATE)
            self.angles.pop()
        for run, cols in [(-15.42, 4), (-3.53, 11)]:
            for col in range(cols):
                for row in range(6):
                    y = 1.27 + row * 1.707
                    x = run + 2.156 * col
                    self.box(
                        x,
                        y,
                        5.362 + y * 0.077,
                        2.128,
                        1.664,
                        0.275,
                        (46, 57, 65),
                        "paint",
                    )
                    self.box(
                        x,
                        y,
                        5.627 + y * 0.077,
                        2.071,
                        1.621,
                        0.027,
                        (59, 72, 84),
                        "glass",
                    )


def build(m, key):
    import west_french

    spec = REGISTER[key]
    site = BugleWest(rows()[key], spec)
    if site.n == "1913":
        west_french.build(m, key)
        site.schoolside()
    elif site.n == "1759":
        site.office(spec)
    else:
        site.showroom()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
