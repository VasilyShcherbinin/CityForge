"""Unit 1 of the Glenmore Centre, Cable Street."""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import IVORY, WHITE
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/glenmore.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


from precinct_north import logo

NAVY = (29, 46, 69)
BLUE = (42, 73, 116)
CLAD = (168, 176, 182)
BRICK = (141, 99, 77)
SEAM = (92, 103, 113)


class Plot(Terrace):
    def mass(self):
        # Ridge and step heights from 7 May 2024 EA returns. Retain the taper
        # of the northern wall behind the Peel Street gardens.
        main = self.shape.intersection(sh.box(-32, -1, 32, self.cut))
        annex = self.shape.difference(main)
        prism(self, self.shape, -1.227, 2.726, BRICK, "brick", roof=None)
        prism(
            self, main, 2.726, self.high, CLAD, "paint", 1, self.peak, self.pitch, SEAM
        )
        prism(self, annex, 2.726, self.back, CLAD, "paint", 1, self.cut, 0.187, SEAM)
        for z in np.arange(2.738, self.eave, 0.304):
            self.box(0, -0.022, z, self.width, 0.047, 0.036, SEAM, "paint")
        for x in np.linspace(-self.width * 0.5, self.width * 0.5, 7):
            self.box(x, -0.07, 2.691, 0.128, 0.157, self.eave - 2.68, NAVY, "paint")
            self.box(x, -0.043, -0.422, 0.082, 0.118, 3.199, NAVY, "paint")
        self.box(
            0,
            -0.101,
            self.eave - 0.123,
            self.width + 0.151,
            0.233,
            0.154,
            NAVY,
            "paint",
        )
        self.box(0, -0.091, 2.673, self.width, 0.133, 0.086, NAVY, "paint")
        for j, x in enumerate(np.linspace(-self.width * 0.5, self.width * 0.5, 7)[:-1]):
            opening(self, x + 1.904, 0.083, 4.171, 2.444, 0.946, 2, 1, WHITE)
            if j >= 3:
                opening(self, x + 1.657, 0.111, 1.109, 0.802, 1.176, 1, 1, NAVY)

    def west(self):
        for i in (5, 6):
            w = self.run(i)
            a, b = self.q[i : i + 2, 1]
            self.box(0, -0.063, 2.663, w, 0.134, 0.086, NAVY, "paint")

            def cap(x, a=a, b=b):
                y = a + (b - a) * x
                return (
                    self.back - (y - self.cut) * 0.187
                    if y > self.cut
                    else self.high - abs(self.peak - y) * self.pitch
                )

            # Pressed horizontal panel seams ending just inside the verge.
            ridge = (a - self.peak) / (a - b)
            breaks = [0, 1] if i == 5 else [0, ridge, 1]
            if i == 5:
                breaks.insert(1, (a - self.cut) / (a - b))
            for l, r in pairwise(breaks):
                start = (l - 0.5) * w
                end = (r - 0.5) * w
                left = cap(l + 1e-5)
                right = cap(r - 1e-5)
                self.poly(
                    [
                        (start, -0.119, left - 0.112),
                        (end, -0.119, right - 0.112),
                        (end, -0.119, right + 0.048),
                        (start, -0.119, left + 0.048),
                    ],
                    NAVY,
                    "paint",
                )
                for z in np.arange(2.738, max(left, right) - 0.035, 0.304):
                    x0, x1 = start, end
                    if z > min(left, right) - 0.042:
                        t = start + (end - start) * (z + 0.042 - left) / (right - left)
                        if left < right:
                            x0 = t
                        else:
                            x1 = t
                    if x1 - x0 > 0.061:
                        self.box(
                            (x1 + x0) / 2,
                            -0.023,
                            z,
                            x1 - x0,
                            0.052,
                            0.033,
                            SEAM,
                            "paint",
                        )
            for t in [0, 0.5, 1] if i == 5 else [0, ridge, 1]:
                self.box(
                    (t - 0.5) * w,
                    -0.074,
                    2.679,
                    0.102,
                    0.137,
                    cap(t) - 2.64,
                    NAVY,
                    "paint",
                )
            if i == 5:
                self.box(-0.704, -0.099, -0.313, 3.728, 0.204, 3.537, NAVY, "paint")
                self.box(-0.704, -0.211, -0.166, 3.484, 0.051, 3.206, BLUE, "paint")
                for z in np.arange(0.135, 3.038, 0.128):
                    self.box(-0.704, -0.241, z, 3.462, 0.037, 0.024, NAVY, "paint")
                self.box(2.54, -0.097, -0.336, 1.124, 0.198, 2.665, NAVY, "paint")
                self.box(2.54, -0.211, 1.482, 0.864, 0.048, 0.632, WHITE, "paint")
                self.box(2.905, -0.226, 0.859, 0.051, 0.11, 0.322, IVORY, "paint")
            else:
                logo(
                    self, "RBM", 1.711, 0.119, 2.341, 1.324, 0.421, (154, 35, 25), WHITE
                )
            self.angles.pop()

    def forecourt(self):
        # The blue gate and return wall stop at the workshop side of the
        # through route. Leave the loading apron open to service vehicles.
        self.box(-14.855, 0.13, -0.516, 3.937, 0.214, 2.934, BRICK, "brick")
        self.box(-14.855, 0.13, 2.403, 3.945, 0.261, 0.092, (151, 78, 49), "brick")
        for j in np.linspace(-19.756, -16.847, 22):
            self.box(j, 0.156, -0.448, 0.043, 0.074, 2.51, BLUE, "paint")
        for z in (0.381, 1.883):
            self.box(-18.33, 0.141, z, 2.981, 0.052, 0.063, BLUE, "paint")
        self.box(-19.789, 0.142, -0.36, 0.122, 0.151, 2.542, BLUE, "paint")
        self.box(-19.141, 0.076, 0.958, 0.589, 0.047, 0.751, WHITE, "paint")
        for line, z in zip(("DO NOT", "OBSTRUCT", "GATES"), (1.56, 1.335, 1.11)):
            logo(self, line, -19.141, 0.074, z, 0.56, 0.183, NAVY, None)
        for y in np.linspace(1.117, 12.871, 6):
            x = -12.892 + y * 0.163
            self.paving_stripe(x, y)

    def paving_stripe(self, x, y):
        self.poly(
            [
                (a, b, self.surface(a, b) + 0.027)
                for a, b in [
                    (x - 5.176, y),
                    (x - 0.504, y),
                    (x - 0.504, y + 0.07),
                    (x - 5.176, y + 0.07),
                ]
            ],
            IVORY,
            "paint",
        )

    def generate(self):
        self.mass()
        self.west()
        self.forecourt()


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
