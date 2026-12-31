"""Hill Street. EA-measured staggered terraces and four floors at Hill House."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_northam import ASH, DARK, FRAME, SLATE
from city_northam import Plot as Terrace
from city_stmary import Plot as Shop
from city_vosper import Plot as Quay
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/hillstreet.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
ZINC = (78, 83, 89)
PANEL = (195, 188, 170)
BOARD = (150, 99, 65)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    run = Shop.run
    balcony = Quay.balcony

    def block(self):
        # Two arms with individual low-pitched ridges and extended returns.
        mask = sh.box(-23, 10.584, 17, 32)
        for shape, axis, peak, top in (
            (self.shape.intersection(mask), 0, -10.163, 12.596),
            (self.shape.difference(mask), 1, 6.322, 12.953),
        ):
            prism(
                self, shape, -2.138, top, self.wall, self.role, axis, peak, 0.218, SLATE
            )
        for i in (0, 2, 4, 6, 7, 8, 9, 10):
            span = self.run(i)
            count = max(2, round(span / 3.345))
            for j, x in enumerate(
                np.linspace(-span * 0.5, span * 0.5, 2 * count + 1)[1::2]
            ):
                for l in range(4):
                    if i == 6 and l == 0 and j == 1:
                        opening(
                            self, x, 0.139, self.base + 0.021, 2.127, 2.422, 2, 1, DARK
                        )
                        self.box(
                            x,
                            -0.532,
                            self.base + 2.56,
                            2.853,
                            1.269,
                            0.198,
                            ZINC,
                            "paint",
                        )
                    elif i in (4, 6, 8, 9) and j == 0 and l > 0:
                        z = self.base + 2.895 * l
                        opening(self, x, 0.136, z, 1.481, 2.144, 2, 1, FRAME)
                        self.balcony(x, z, 1.029, False)
                    else:
                        opening(
                            self,
                            x,
                            0.138,
                            self.base + 0.691 + l * 2.895,
                            1.525,
                            1.414,
                            2,
                            1,
                            FRAME,
                        )
            self.angles.pop()

    def generate(self):
        if self.style == "flats":
            return self.block()
        prism(
            self,
            self.shape,
            -2.137,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        b = self.base
        front = self.q[self.q[:, 1] < 0.3, 0]
        w = np.ptp(front)
        x = (front.min() + front.max()) * 0.5
        # No. 18 shares the leftmost continuation of its collinear front
        # edge with No. 17. Only the east-facing segment is exposed.
        if self.number == "01801":
            w, x = self.width, 0
        h = self.hand
        entry = x + h * (w * 0.5 - 0.947)
        self.door_leaf(entry, b, DARK, True)
        self.box(entry, -0.369, b + 2.138, 1.382, 0.848, 0.115, ZINC, "paint")
        self.box(entry, -0.351, b - 0.597, 1.273, 0.837, 0.626, ASH, "stone")
        self.box(entry, -0.878, b - 0.647, 1.273, 0.333, 0.525, ASH, "stone")
        if self.number == "01805":
            # The approach slopes down at the road end of the terrace.
            for j in range(1, 5):
                y = -0.878 - 0.261 * j
                foot = self.surface(entry, y) - 0.189
                self.box(
                    entry,
                    y,
                    foot,
                    1.273,
                    0.278,
                    b - 0.121 - 0.136 * j - foot,
                    ASH,
                    "stone",
                )
        window = x - h * 0.905
        wide = w > 5
        self.box(
            entry,
            -0.101,
            b + 2.354,
            1.622,
            0.244,
            self.eave - b - 2.401,
            PANEL,
            "paint",
        )
        for j in range(3):
            z = b + (self.eave - b) / 3 * j + 0.593
            if j:
                opening(self, entry, 0.247, z + 0.212, 0.977, 1.092, 1, 1, DARK)
            opening(self, window, 0.118, z, 2.134 if wide else 1.473, 1.334, 2, 1, DARK)
        self.box(x, -0.058, self.eave - 0.123, w - 0.026, 0.241, 0.158, ZINC, "paint")
        self.box(
            x + h * (w * 0.5 - 0.119),
            -0.182,
            b - 0.473,
            0.099,
            0.113,
            self.eave - b + 0.427,
            ZINC,
            "paint",
        )
        self.paving(sh.box(entry - 0.641, -2.053, entry + 0.641, -0.665))
        g = self.surface(window, -1.215)
        self.box(window, -1.215, g - 0.148, 1.791, 0.458, 0.443, ASH, "stone")
        self.box(window, -1.215, g + 0.254, 1.718, 0.398, 0.419, (78, 92, 54), "paint")
        # Follow each rear edge, allowing for offset boundaries and end plots.
        for i, (p, q) in enumerate(zip(self.q, self.q[1:])):
            if min(p[1], q[1]) < 10.25:
                continue
            width = self.run(i)
            opening(self, 0, 0.112, b + 0.046, 2.406, 2.184, 2, 1, DARK)
            for j in (1, 2):
                for sign in (-1, 1):
                    opening(
                        self,
                        sign * 0.243 * width,
                        0.143,
                        b + 0.503 + (self.eave - b) / 3 * j,
                        1.441,
                        1.413,
                        2,
                        1,
                        DARK,
                    )
            self.angles.pop()


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
