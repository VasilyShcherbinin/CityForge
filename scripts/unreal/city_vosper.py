"""Centenary Quay, Vosper Road. Opposing gabled and continuous pitched rows."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_northam import ASH, BLACK, DARK, FRAME, SLATE
from city_northam import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/vosper.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
ZINC = (78, 83, 89)
PANEL = (195, 188, 170)
BOARD = (150, 99, 65)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    def balcony(self, x, z, d, glass):
        self.box(x, -d / 2, z - 0.17, 1.596, d + 0.116, 0.211, ZINC, "paint")
        for side in (-1, 1):
            p = x + 0.764 * side
            self.box(p, -d, z, 0.054, 0.054, 1.076, ZINC, "paint")
            self.box(p, -d * 0.5, z + 1.039, 0.059, d, 0.051, ZINC, "paint")
            if glass:
                self.box(
                    p,
                    -d * 0.5,
                    z + 0.057,
                    0.025,
                    d - 0.082,
                    0.937,
                    (122, 143, 152),
                    "glass",
                )
            else:
                for y in np.arange(0.117, d - 0.01, 0.131):
                    self.box(p, -y, z, 0.025, 0.025, 1.01, ZINC, "paint")
        self.box(x, -d, z + 1.039, 1.578, 0.054, 0.057, ZINC, "paint")
        if glass:
            self.box(x, -d, z + 0.053, 1.512, 0.022, 0.934, (110, 144, 151), "glass")
        else:
            for p in np.arange(-0.681, 0.688, 0.128):
                self.box(x + p, -d, z, 0.025, 0.025, 1.047, ZINC, "paint")

    def generate(self):
        n = int(self.number)
        odd = n % 2
        w = self.width
        h = self.hand
        b = self.base
        # Southern townhouses have a gable to each plot. The northern
        # roof ends before the rear limit of the mapped parcel.
        body = (
            self.shape if odd else self.shape.intersection(sh.box(-8, -1, 8, self.cut))
        )
        prism(
            self,
            body,
            -1.907,
            self.high,
            self.wall,
            "brick",
            0 if odd else 1,
            self.peak,
            self.pitch,
            SLATE,
        )
        entry = h * (w * 0.5 - 0.938)
        self.box(entry, -0.069, b - 0.273, 1.038, 0.156, 2.46, BLACK, "paint")
        self.box(entry, -0.152, b + 1.264, 0.191, 0.038, 0.688, ZINC, "glass")
        self.box(entry, -0.179, b + 0.611, 0.433, 0.068, 0.081, ASH, "paint")
        self.box(entry + 0.363, -0.194, b + 0.985, 0.071, 0.095, 0.109, ASH, "paint")
        self.box(entry, -0.243, b - 0.389, 1.229, 0.534, 0.421, ASH, "stone")
        self.box(
            entry - h * 0.726, -0.131, b + 1.936, 0.098, 0.148, 0.319, FRAME, "paint"
        )
        if odd:
            self.eave = self.high - w * 0.5 * self.pitch
            x = -h * 0.865
            self.box(0, -0.099, b + 2.387, w, 0.338, 0.248, ZINC, "paint")
            self.box(x, -0.065, b - 0.187, 2.893, 0.159, 2.447, ZINC, "paint")
            for p in np.linspace(-1.304, 1.304, 17):
                self.box(x + p, -0.151, b - 0.138, 0.157, 0.076, 2.346, BOARD, "paint")
            self.box(x, -0.214, b + 1.129, 0.202, 0.078, 0.038, ZINC, "paint")
            for sign in (-1, 1):
                for rise in (0, 0.126):
                    self.poly(
                        [
                            (0, -0.167, self.high + rise),
                            (sign * w / 2, -0.167, self.eave + rise),
                            (sign * w / 2, -0.167, self.eave + rise - 0.131),
                            (0, -0.167, self.high + rise - 0.131),
                        ],
                        ZINC,
                        "paint",
                    )
            upper = n in (5, 7, 11, 15)
            for j in range(2):
                z = b + 2.813 + 2.784 * j
                has_panel = j == 1 and n != 3
                a = h * 1.223
                if has_panel:
                    self.box(0.128 * h, -0.046, z, 1.569, 0.104, 2.019, PANEL, "paint")
                big = -a if j == 1 and upper else a
                opening(self, big, 0.105, z, 1.118, 1.957, 1, 1, ZINC)
                opening(self, -big, 0.125, z, 0.617, 1.972, 1, 2, ZINC)
                if j == int(upper):
                    self.balcony(big, z, 0.908, False)
            if n in (1, 15):
                side = -1 if n == 1 else 1
                for y in np.arange(-2.179, -0.21, 0.444):
                    self.box(
                        side * (w / 2 - 0.192),
                        y,
                        b - 0.248,
                        0.274,
                        0.276,
                        1.339,
                        self.wall,
                        "brick",
                    )
                for level in (0.016, 0.392, 0.764, 1.156):
                    self.box(
                        side * (w / 2 - 0.192),
                        -1.257,
                        b + level,
                        0.296,
                        2.366,
                        0.177,
                        self.wall,
                        "brick",
                    )
            self.paving(sh.box(-w / 2 + 0.076, -3.711, w / 2 - 0.076, -0.172))
        else:
            x = -h * 1.193
            opening(self, x, 0.101, b + 0.832, 1.211, 1.141, 1, 1, ZINC)
            self.box(0, -0.086, self.eave - 0.082, w, 0.312, 0.182, ZINC, "paint")
            self.box(0, -0.054, b + 2.65, w, 0.155, 0.254, ZINC, "paint")
            z = b + 2.916
            if n in (6, 8, 12):
                self.box(-0.057 * h, -0.045, z, 1.513, 0.111, 2.183, PANEL, "paint")
            opening(self, entry, 0.125, z, 1.051, 2.132, 1, 1, ZINC)
            opening(self, x, 0.123, z, 0.599, 2.114, 1, 1, ZINC)
            self.balcony(entry, z, 1.021, True)
            self.paving(sh.box(-w / 2 + 0.07, -2.814, w / 2 - 0.07, -0.152))
            g = self.surface(x, -2.62)
            self.rail(x * 0.86, 2.632, g - 0.158, w * 0.48, 1.065)
            self.box(x, -0.81, b - 0.211, 0.581, 0.614, 1.148, (58, 79, 62), "paint")
            self.box(x, -0.813, b + 0.885, 0.623, 0.667, 0.128, DARK, "paint")
            for dx in (-0.38, 0.38):
                self.box(
                    x + dx, -2.213, g - 0.166, 0.762, 0.64, 0.832, (68, 89, 46), "paint"
                )
        # Drain to party edge and garden openings on opposite wall.
        self.box(
            -w * 0.5 + 0.061,
            -0.181,
            b - 0.324,
            0.079,
            0.113,
            self.eave - b + 0.264,
            ZINC,
            "paint",
        )
        rear = max(body.exterior.coords, key=lambda p: p[1])[1]
        for i, (p, q) in enumerate(zip(body.exterior.coords, body.exterior.coords[1:])):
            if min(p[1], q[1]) < rear - 0.696:
                continue
            self.angles.append(
                (
                    np.arctan2(q[1] - p[1], q[0] - p[0]),
                    (q[0] + p[0]) / 2,
                    (q[1] + p[1]) / 2,
                )
            )
            opening(self, 0, 0.112, b + 0.054, 2.332, 2.118, 2, 1, ZINC)
            for j in range(1, 2 + odd):
                for sign in (-1, 1):
                    opening(
                        self,
                        sign * 0.981,
                        0.123,
                        b + 0.512 + j * 2.62,
                        1.113,
                        1.472,
                        1,
                        1,
                        ZINC,
                    )
            self.angles.pop()


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
