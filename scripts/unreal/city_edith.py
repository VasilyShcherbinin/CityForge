"""Edith Haisman Close. Individual EA roof axes and two dated terrace views."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import HEATH, IVORY, TILES, WHITE
from city_northam import ASH, BLACK, DARK, FRAME
from city_northam import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/edith.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    def casement(self, x, d, z, w, h, lights=3):
        opening(self, x, d, z, w, h, lights, 1, FRAME)
        self.box(x, -d - 0.044, z - 0.071, w + 0.131, 0.206, 0.083, FRAME, "paint")
        self.box(
            x - (w * 0.25 if lights == 2 else 0),
            -d - 0.121,
            z + h - 0.396,
            w / lights,
            0.043,
            0.049,
            FRAME,
            "paint",
        )

    def bracket(self, x, y, z):
        self.box(x, -y - 0.109, z - 0.754, 0.086, 0.115, 0.786, WHITE, "paint")
        for dx in (-0.047, 0.047):
            self.poly(
                [
                    (x + dx, -y - 0.103, z - 0.706),
                    (x + dx, -y - 0.807, z - 0.024),
                    (x + dx, -y - 0.718, z - 0.013),
                    (x + dx, -y - 0.106, z - 0.593),
                ],
                WHITE,
                "paint",
            )
        self.poly(
            [
                (x - 0.047, -y - 0.103, z - 0.706),
                (x - 0.047, -y - 0.807, z - 0.024),
                (x + 0.047, -y - 0.807, z - 0.024),
                (x + 0.047, -y - 0.103, z - 0.706),
            ],
            WHITE,
            "paint",
        )

    def porch(self, x, w, z):
        l = x - w * 0.5
        r = x + w * 0.5
        self.poly(
            [
                (l, -1.111, z),
                (r, -1.111, z),
                (r, 0.042, z + 0.591),
                (l, 0.042, z + 0.591),
            ],
            TILES,
            "tile",
        )
        self.box(x, -1.073, z - 0.094, w + 0.061, 0.163, 0.131, FRAME, "paint")
        for p in (l, r):
            self.poly(
                [
                    (p, -1.097, z - 0.043),
                    (p, -0.012, z - 0.043),
                    (p, -0.012, z + 0.613),
                ],
                IVORY,
                "paint",
            )
            self.bracket(p + (0.109 if p == l else -0.109), 0, z - 0.034)
        for i in range(1, 5):
            self.box(
                x, -1.111 + i * 0.21, z + 0.102 * i, w, 0.064, 0.042, HEATH, "tile"
            )

    def generate(self):
        n = int(self.number)
        w = self.width
        b = self.base
        h = self.hand
        gable = self.style == "gable"
        row = self.style in ("gable", "bay")
        body = self.shape.intersection(sh.box(-17, self.back, 17, self.cut))
        if row:
            self.wall = (167, 89, 62)
        else:
            self.wall = (161, 106, 67)
        z = self.high
        prism(
            self,
            body,
            -1.947,
            z,
            self.wall,
            "brick",
            0 if gable else 1,
            self.peak,
            self.pitch,
            TILES,
        )
        # Front is recessed on the northern side of the close.
        self.angles.append((0, 0, self.back))
        if gable:
            self.eave = z - w / 2 * self.pitch
            self.poly(
                [
                    (-w / 2, -0.041, z - w / 2 * self.pitch),
                    (w / 2, -0.041, z - w / 2 * self.pitch),
                    (0, -0.041, z),
                ],
                IVORY,
                "paint",
            )
            for a in (-1, 1):
                p = a * (w * 0.5 + 0.087)
                self.poly(
                    [
                        (0, -0.175, z + 0.061),
                        (p, -0.175, z - abs(p) * self.pitch + 0.061),
                        (p, -0.175, z - abs(p) * self.pitch - 0.104),
                        (0, -0.175, z - 0.104),
                    ],
                    FRAME,
                    "paint",
                )
            self.box(
                0,
                -0.045,
                b + 2.983,
                w,
                0.105,
                z - w / 2 * self.pitch - (b + 2.976),
                IVORY,
                "paint",
            )
            for side in (-1, 1):
                self.box(
                    side * (w / 2 - 0.331),
                    -0.097,
                    b + 2.982,
                    0.668,
                    0.091,
                    z - w * 0.5 * self.pitch - b - 2.997,
                    self.wall,
                    "brick",
                )
            self.box(0, -0.099, b + 2.821, w, 0.158, 0.169, (183, 126, 73), "brick")
            for u in (-1.048, 1.193):
                self.casement(
                    h * u,
                    0.159,
                    b + 3.314,
                    1.647 if u < 0 else 1.031,
                    1.328,
                    3 if u < 0 else 2,
                )
        else:
            eave = self.eave = z - (self.peak - self.back) * self.pitch
            self.box(0, -0.097, eave - 0.201, w, 0.256, 0.206, FRAME, "paint")
            self.box(0, -0.205, eave - 0.081, w, 0.147, 0.079, ASH, "paint")
            if row:
                self.box(
                    0, -0.049, b + 2.932, w, 0.133, eave - b - 3.019, IVORY, "paint"
                )
            self.casement(-h * 0.751, 0.161, b + 3.295, 1.793, 1.389)
            if row:
                self.casement(h * 1.558, 0.161, b + 3.299, 0.622, 1.377, 1)
        self.box(
            -h * (w * 0.5 - 0.083),
            -0.191,
            b - 0.578,
            0.074,
            0.118,
            self.eave - b + 0.469,
            FRAME,
            "paint",
        )
        entry = h * (0.663 if gable else w * 0.5 - 0.924)
        colour = WHITE if gable else BLACK if row else (113, 43, 49)
        self.door_leaf(entry, b, colour)
        self.box(entry, -0.224, b + 0.792, 0.349, 0.064, 0.072, (170, 128, 54), "paint")
        self.box(entry, -0.227, b - 0.351, 1.167, 0.548, 0.385, ASH, "stone")
        if not gable:
            self.box(
                entry + h * 0.678,
                -0.091,
                b + 0.386,
                0.306,
                0.202,
                0.548,
                IVORY,
                "paint",
            )
        if gable:
            self.casement(-1.039 * h, 0.12, b + 0.924, 1.685, 1.228)
            self.box(
                h * (w / 2 - 0.529),
                -0.421,
                b - 0.395,
                1.091,
                0.896,
                2.766,
                self.wall,
                "brick",
            )
            self.casement(h * (w / 2 - 0.529), 0.953, b + 1.027, 0.552, 0.916, 1)
            self.porch(h * (w * 0.25 - 0.018), w * 0.5 + 0.034, b + 2.292)
        elif row:
            self.box(
                -h * 0.633, -0.312, b - 0.341, 2.294, 0.662, 2.675, self.wall, "brick"
            )
            self.casement(-h * 0.633, 0.709, b + 0.581, 2.058, 1.554)
            self.porch(0, w - 0.032, b + 2.312)
        else:
            self.casement(-h * 0.483, 0.141, b + 0.938, 1.539, 1.256, 2)
            self.porch(entry, 1.723, b + 2.288)
            x = -h * 0.83
            g = self.surface(x, -1.036 + self.back)
            self.box(x, -1.061, g - 0.108, 0.582, 0.627, 1.124, (49, 71, 55), "paint")
            self.box(x, -1.062, g + 0.953, 0.653, 0.671, 0.153, DARK, "paint")
            if n == 15:
                self.box(
                    w * 0.5 + 1.493,
                    self.cut * 0.793,
                    b - 0.424,
                    2.975,
                    0.129,
                    2.302,
                    (95, 66, 50),
                    "paint",
                )
                for j in np.arange(0.119, 2.97, 0.177):
                    self.box(
                        w * 0.5 + j,
                        self.cut * 0.793 - 0.074,
                        b - 0.231,
                        0.153,
                        0.063,
                        2.166,
                        (91, 62, 45),
                        "paint",
                    )
        self.angles.pop()
        if n == 15:
            self.angles.append((np.pi / 2, w * 0.5, 4.94))
            self.casement(0.691, 0.137, b + 3.57, 0.684, 1.072, 1)
            self.angles.pop()
        for sign in (-1, 1):
            if gable:
                continue
            x = w * 0.5 * sign
            # White fascia along both slopes of the tile roof.
            for y in (self.back, self.cut):
                low = z - abs(y - self.peak) * self.pitch
                self.poly(
                    [
                        (x, y, low + 0.041),
                        (x, self.peak, z + 0.041),
                        (x, self.peak, z - 0.112),
                        (x, y, low - 0.112),
                    ],
                    FRAME,
                    "paint",
                )
        self.paving(sh.box(entry - 0.564, -3.145, entry + 0.564, self.back + 0.017))
        self.angles.append((np.pi, 0, self.cut))
        opening(self, 0, 0.096, b + 0.116, 1.728, 1.985, 2, 1, WHITE)
        for a in (-1, 1):
            self.casement(a * 1.026, 0.122, b + 3.441, 1.131, 1.156, 2)
        self.angles.pop()


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
