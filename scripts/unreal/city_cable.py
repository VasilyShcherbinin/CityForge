"""Units 2 to 7 of the Glenmore Centre, Cable Street."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import DARK, IVORY, WHITE
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/cable.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


from precinct_north import logo

NAVY = (29, 46, 69)
BLUE = (42, 73, 116)
CLAD = (190, 192, 190)
BRICK = (141, 99, 77)
SEAM = (92, 103, 113)


class Plot(Terrace):
    def mass(self, i):
        # Preserve each cadastral outline and fit the observed shallow folds.
        # The ridge on Unit 5 is perpendicular to the other five units.
        axis = int(i != 5)
        prism(self, self.shape, -1.419, 0.285, BRICK, "brick", roof=None)
        prism(
            self,
            self.shape,
            0.285,
            self.high,
            CLAD,
            "paint",
            axis,
            self.peak,
            self.pitch,
            roof=None,
        )

        def top(a):
            return self.high - self.pitch * abs(a[axis] - self.peak)

        for side in (-1, 1):
            mask = (
                (
                    sh.box(-50, -50, 50, self.peak)
                    if axis
                    else sh.box(-50, -50, self.peak, 50)
                )
                if side < 0
                else (
                    sh.box(-50, self.peak, 50, 50)
                    if axis
                    else sh.box(self.peak, -50, 50, 50)
                )
            )
            for tri in sh.get_parts(
                sh.constrained_delaunay_triangles(self.shape.intersection(mask))
            ):
                pts = sh.orient_polygons(tri).exterior.coords[:-1]
                self.poly([(*p, top(p)) for p in pts], (159, 164, 163), "paint")
        for edge, (a, b) in enumerate(pairwise(self.q)):
            span = self.run(edge)
            lo = min(top(a), top(b))
            # Steel panel seams are small raised strips, not cuts into the source plan.
            for j, z in enumerate(np.arange(0.336, lo - 0.088, 0.326)):
                self.box(0, -0.026, z, span, 0.057, 0.025, SEAM, "paint")
            t = (
                (self.peak - a[axis]) / (b[axis] - a[axis])
                if abs(a[axis] - b[axis]) > 0.021
                else 0
            )
            stops = (0, t, 1) if 0.004 < t < 0.996 else (0, 1)
            for l, r in pairwise(stops):
                x, y = (l - 0.5) * span, (r - 0.5) * span
                z, h = top(a + l * (b - a)), top(a + r * (b - a))
                self.poly(
                    [
                        (x, -0.066, z - 0.117),
                        (y, -0.066, h - 0.117),
                        (y, -0.066, h + 0.055),
                        (x, -0.066, z + 0.055),
                    ],
                    NAVY,
                    "paint",
                )
            self.box(
                -span / 2, -0.033, 0.244, 0.144, 0.145, top(a) - 0.194, NAVY, "paint"
            )
            if span > 5:
                for x in np.linspace(-span * 0.5, span * 0.5, round(span / 3.76) + 1)[
                    1:-1
                ]:
                    self.box(x, -0.057, 0.229, 0.078, 0.102, lo - 0.26, NAVY, "paint")
            self.angles.pop()

    def goods(self, x, w, h, n):
        self.box(x, -0.122, -0.334, w + 0.196, 0.252, h + 0.441, NAVY, "paint")
        self.box(x, -0.254, -0.209, w, 0.044, h + 0.198, BLUE, "paint")
        for z in np.arange(0.292, h, 0.341):
            self.box(x, -0.277, z, w, 0.029, 0.011, NAVY, "paint")
        for k in np.linspace(-w * 0.296, w * 0.296, n):
            opening(self, k + x, 0.318, 1.957, 0.553, 0.302, 1, 1, DARK)

    def entrance(self, x, n):
        self.box(x, -0.136, -0.306, 1.81, 0.284, 2.657, NAVY, "paint")
        if n != 6:
            for sign in (-1, 1):
                opening(self, x + 0.393 * sign, 0.204, 0.062, 0.739, 2.093, 1, 5, WHITE)
        else:
            self.box(x, -0.271, -0.263, 1.487, 0.073, 2.429, BLUE, "paint")
        logo(self, str(n), x, 0.224, 3.112, 0.689, 0.596, NAVY, None)

    def light(self, x, z, w=1.964, n=3, shutter=False):
        self.box(x, -0.139, z - 0.159, w + 0.227, 0.28, 1.161, NAVY, "paint")
        if shutter:
            self.box(x, -0.272, z, w, 0.039, 0.854, BLUE, "paint")
        else:
            opening(self, x, 0.21, z, w, 0.848, n, 1, WHITE)

    def bay(self, x, y, w, d):
        def stripe(x, y, a, b):
            self.poly(
                [
                    (u, v, self.surface(u, v) + 0.035)
                    for u, v in [(x, y), (x + a, y), (x + a, y + b), (x, y + b)]
                ],
                IVORY,
                "paint",
            )

        stripe(x - w / 2, y - d, w, 0.077)
        for s in (-1, 1):
            stripe(x + s * w * 0.5 - 0.034, y - d, 0.068, d)

    def stepped(self, i):
        # Reverse elevation is visible behind the pumps. The service entrances
        # are on the opposite side, facing the numbered car spaces on the plan.
        self.entrance(-1.661, i)
        self.light(-1.481, 4.372, 1.653, 2)
        self.goods(1.013, 2.598, 3.246, 2)
        edge = {2: 0, 3: 1, 4: 2}[i]
        span = self.run(edge)
        self.box(span * 0.5 - 0.316, -0.116, -0.153, 0.083, 0.117, 6.181, NAVY, "paint")
        self.box(-0.739, -0.113, 4.351, 0.186, 0.122, 0.111, DARK, "paint")
        self.box(-0.739, -0.186, 4.361, 0.142, 0.034, 0.074, WHITE, "paint")
        self.angles.pop()

    def unit5(self):
        self.entrance(-6.071, 5)
        self.goods(0.162, 3.46, 4.118, 2)
        self.box(6.823, -0.082, -0.861, 0.422, 0.329, 3.238, BRICK, "brick")
        self.run(3)
        for x in (-1.166, 1.216):
            self.light(x, 1.062, 1.153, 1, True)
            self.light(x, 4.297, 1.151, 1)
        self.angles.pop()
        for j in range(3):
            self.bay(-5.442 + 2.589 * j, -0.374, 2.523, 4.484)
        self.bay(5.029, -0.377, 2.49, 4.484)

    def joint(self):
        # Unit 7 has a glazed pair, 6 has a closed blue shutter visible in
        # the second, later photograph. The wall steps around the rear.
        self.box(0, -0.146, 0.156, 0.164, 0.174, 6.035, NAVY, "paint")
        for n, x in ((7, -13.017), (6, 0.008)):
            self.entrance(x + 2.143, n)
            self.goods(x + 10.052, 3.53, 4.295, 3)
            center = x + (5.793 if n == 7 else 2.111)
            self.light(center, 4.18, 2.117)
            if n == 7:
                self.light(center, 1.16, 2.016, 2, True)
            corner = x + (0.227 if n == 7 else 12.901)
            self.box(corner, -0.124, -0.722, 0.531, 0.321, 2.962, BRICK, "brick")
            self.box(corner, -0.293, -0.189, 0.077, 0.091, 6.333, NAVY, "paint")
            for j in range(3):
                self.bay(x + 2.002 + 2.548 * j, -0.449, 2.491, 4.493)
        span = self.run(3)
        self.box(0, -0.112, -0.714, span, 0.271, 2.927, BRICK, "brick")
        self.angles.pop()

    def generate(self):
        i = int(self.label)
        self.mass(i)
        if i < 5:
            self.stepped(i)
        elif i == 5:
            self.unit5()
        else:
            self.joint()


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
