"""Hewitts Road end courts and both Millbrook Road East junction returns."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_maryfield import Plot as House
from city_swiftplots import BRICK, DARKGREY, FRAME, IVORY, PALE, SLATE, TILE, WHITE
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/hewittsend.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


GREY = (175, 174, 170)
TURQUOISE = (60, 160, 161)
DARK = (58, 54, 52)
DARK_RED = (141, 70, 53)


class Plot(House):
    def sash_window(self, x, z, w=1.113, h=1.472, col=IVORY):
        opening(self, x, 0.066, z, w, h, 1, 2, col)
        self.poly(
            [
                (x - w * 0.5 - 0.117, -0.073, z + h + 0.092),
                (x + w * 0.5 + 0.117, -0.073, z + h + 0.092),
                (x + w * 0.5 + 0.249, -0.073, z + h + 0.356),
                (x - w * 0.5 - 0.249, -0.073, z + h + 0.356),
            ],
            col,
            "paint",
        )
        self.box(x, -0.081, z - 0.165, w + 0.249, 0.243, 0.107, col, "paint")

    def terrace_end(self):
        # 1B is the pale left member of the pair, with a narrow side
        # path to the garden and a glazed conservatory at the far end.
        main = sh.box(-1.892, -1, 3, 7.397)
        rear = sh.box(-1.892, 7.397, 3, 10)
        prism(
            self,
            self.shape.intersection(main),
            -1.141,
            self.high,
            GREY,
            "paint",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(
            self,
            self.shape.intersection(rear),
            -1.147,
            2.921,
            IVORY,
            "paint",
            1,
            7.397,
            0.192,
            SLATE,
        )
        self.yard(-2.618, -1.894, 0.009, 9.364, (134, 124, 116))
        self.arch(-1.072, 0, WHITE)
        self.door(-1.072, 0.91, self.base + 1.896, TURQUOISE, boards=False)
        for z in np.arange(0.32, 1.752, 0.411):
            opening(self, -0.901, 0.22, self.base + z, 0.171, 0.117, 1, 1, TURQUOISE)
        self.sash_window(0.963, 0.839, 1.187, 1.391, WHITE)
        self.sash_window(0.963, 3.912, 1.187, 1.399, WHITE)
        self.box(0.411, -0.049, -0.543, 4.601, 0.144, 0.712, DARKGREY, "paint")
        self.box(0.411, -0.115, 5.983, 4.652, 0.241, 0.122, DARK, "paint")
        self.pipe(-1.792, 5.982, colour=GREY)
        self.box(-2.302, 0.318, -0.231, 0.826, 0.169, 2.014, (72, 66, 58), "paint")
        self.run(1)
        opening(self, -0.287, 0.071, 0.418, 3.652, 1.824, 4, 1, WHITE)
        self.angles.pop()
        self.angles.append((-np.pi / 2, -1.892, 3.733))
        for x in (-1.813, 1.715):
            opening(self, x, 0.047, 1.813, 0.643, 0.663, 1, 1, WHITE)
        self.angles.pop()
        self.box(2.212, 3.812, 7.287, 0.781, 0.881, 1.346, DARK_RED, "brick")
        self.box(2.212, 3.812, 8.564, 0.867, 0.975, 0.13, DARKGREY, "paint")

    def side_path(self):
        # Dark hip and two different upper lights visible beyond the
        # left garden of 1B. Lower rear projection steps down again.
        part = self.shape.intersection(sh.box(-4, -1, 4, 8.195))
        prism(self, part, -1.45, 6.609, IVORY, "paint", roof=None)
        self.hip(-3.418, 0, 3.418, 8.196, 6.609, self.high, 1, SLATE)
        rem = self.shape.difference(part)
        prism(self, rem, -1.46, 6.471, IVORY, "paint", 0, 1.741, 0.277, SLATE)
        self.run(1)
        opening(self, -2.982, 0.072, 4.418, 1.319, 1.253, 2, 1, WHITE)
        opening(self, 0.196, 0.072, 4.578, 0.582, 0.896, 1, 1, WHITE)
        self.pipe(-4.068, 6.573, colour=DARK)
        self.box(0, -0.102, 6.506, 8.536, 0.199, 0.132, DARK, "paint")
        self.angles.pop()
        self.box(0, -0.097, 6.518, self.width + 0.092, 0.212, 0.116, DARK, "paint")
        self.pipe(-3.273, 6.499, colour=DARK)
        self.door(-1.293, 0.968, 2.079, (91, 80, 68), boards=False)
        opening(self, 1.272, 0.065, 0.986, 1.423, 1.326, 2, 1, WHITE)
        for x in (-1.491, 1.332):
            opening(self, x, 0.061, 4.354, 1.274, 1.296, 2, 1, WHITE)
        self.box(0.056, 2.914, 7.919, 0.741, 0.673, 0.757, DARK_RED, "brick")
        for x in (-0.135, 0.216):
            self.pole(x, 2.914, 0.136, 8.636, 8.981, DARK_RED, 7)
        for x in (-3.389, -1.889):
            self.box(x, -0.54, -0.58, 0.111, 0.076, 1.96, DARK, "paint")
        for z in np.arange(0.1, 1.329, 0.153):
            self.box(-2.631, -0.54, z, 1.561, 0.106, 0.115, DARK, "paint")

    def blue_gate(self):
        front = sh.box(-11, -1, 11, 3.412)
        prism(
            self,
            self.shape.intersection(front),
            -1.58,
            6.805,
            DARK_RED,
            "brick",
            1,
            1.937,
            0.541,
            TILE,
        )
        prism(
            self,
            self.shape.difference(front),
            -1.584,
            self.high,
            DARK_RED,
            "brick",
            1,
            self.peak,
            self.pitch,
            TILE,
        )
        for x in (-4.959, 0.196, 4.829):
            opening(self, x, 0.084, 3.591, 1.792, 1.506, 2, 1, WHITE)
            self.door(x + 0.962, 0.887, 2.13, IVORY, boards=False)
            opening(self, x - 0.678, 0.084, 0.894, 1.535, 1.359, 2, 1, WHITE)
        self.box(0, -0.097, 5.689, self.width, 0.212, 0.12, IVORY, "paint")
        for x in (-7.321, 7.415):
            self.pipe(x, 5.702)
        self.run(15)
        self.door(0, 1.944, 2.13, (39, 78, 131), double=True)
        self.angles.pop()
        self.run(11)
        opening(self, -0.072, 0.05, 3.55, 1.168, 1.524, 2, 1, WHITE)
        self.angles.pop()
        self.run(12)
        opening(self, 0.084, 0.058, 3.55, 1.519, 1.524, 2, 1, WHITE)
        self.angles.pop()

    def return46a(self):
        # Old 46A polygon includes a private open strip and a low roof.
        main = sh.box(-6, -1, 0.417, 6)
        back = sh.box(0.417, -1, 2.517, 6)
        prism(
            self,
            self.shape.intersection(main),
            -1.183,
            self.high,
            DARK_RED,
            "brick",
            0,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(
            self,
            self.shape.intersection(back),
            -1.18,
            2.854,
            DARK_RED,
            "brick",
            roof=SLATE,
        )
        self.yard(2.518, 5.562, 0.029, 5.121)
        self.box(4.051, 0.117, -0.339, 3.076, 0.228, 1.171, DARK_RED, "brick")
        self.box(4.051, 0.117, 0.831, 3.108, 0.268, 0.064, (133, 128, 126), "stone")
        self.door(1.456, 0.925, 2.155, DARKGREY, boards=False)
        opening(self, -2.394, 0.082, 0.944, 1.841, 1.311, 2, 1, WHITE)
        opening(self, -2.414, 0.082, 3.533, 1.568, 1.125, 2, 1, WHITE)
        self.pipe(-5.451, 4.745, colour=DARK)
        self.box(1.456, -0.132, 2.613, 1.982, 0.286, 0.147, DARKGREY, "paint")
        logo(self, "46A", 1.476, 0.072, 2.368, 0.784, 0.249, IVORY, DARK)

    def millbrook42(self):
        main = sh.box(-5, -1, 5, 8.532)
        rear = sh.box(-0.536, 8.532, 5, 19)
        prism(
            self,
            self.shape.intersection(main),
            -1.34,
            self.high,
            PALE,
            "paint",
            1,
            self.peak,
            self.pitch,
            TILE,
        )
        prism(
            self,
            self.shape.intersection(rear),
            -1.344,
            6.917,
            BRICK,
            "brick",
            0,
            1.785,
            0.439,
            TILE,
        )
        prism(
            self,
            self.shape.difference(main).difference(rear),
            -1.338,
            3.278,
            PALE,
            "paint",
            roof=SLATE,
        )
        for x in (-2.631, 2.578):
            for z in (1.049, 4.181):
                self.sash_window(x, z, 1.122, 1.469, WHITE)
        self.sash_window(-0.015, 4.181, 0.928, 1.467, WHITE)
        self.door(-0.015, 0.935, 2.153, DARK, boards=False)
        self.box(0, -0.044, 3.094, 7.93, 0.153, 0.145, IVORY, "paint")
        self.pipe(3.767, 6.101, colour=DARKGREY)
        self.run(1)
        self.box(-4.721, -0.038, 3.094, 8.543, 0.15, 0.145, IVORY, "paint")
        self.sash_window(-6.352, 4.092, 0.926, 1.415)
        self.sash_window(-2.697, 4.092, 0.926, 1.415)
        for x in (1.389, 5.356):
            for z in (0.951, 3.643):
                opening(self, x, 0.066, z, 1.146, 1.349, 2, 1, WHITE)
        logo(self, "HEWITTS ROAD", -7.68, 0.123, 2.736, 1.89, 0.272, DARK, WHITE)
        self.angles.pop()

    def millbrook46(self):
        main = self.shape.intersection(sh.box(-5, -1, 5, 9.196))
        rear = self.shape.intersection(sh.box(-5, 9.196, 5, 19))
        prism(
            self,
            main,
            -1.34,
            self.high,
            DARK_RED,
            "brick",
            1,
            self.peak,
            self.pitch,
            TILE,
        )
        prism(self, rear, -1.35, 8.247, DARK_RED, "brick", 0, -0.218, 0.428, TILE)
        cross = main.intersection(sh.box(-2.571, -1, 1.939, 5.963))
        prism(self, cross, 6.089, 8.848, DARK_RED, "brick", 0, -0.254, 0.793, TILE)
        for x in (-2.278, 1.965):
            self.sash_window(x, 4.351, 1.082, 1.354, WHITE)
        self.sash_window(1.965, 1.029, 1.106, 1.386, WHITE)
        self.door(-2.026, 0.947, 2.192, FRAME, boards=False)
        self.pipe(-3.519, 6.335, colour=DARKGREY)
        self.yard(-3.647, -0.804, -1.878, 0.013)
        self.run(3)
        for x in (-3.615, -0.957, 2.851):
            self.sash_window(x, 4.119, 1.079, 1.356)
        self.door(-3.614, 0.936, 2.191, IVORY, boards=False)
        for x in (-0.957, 2.851):
            self.sash_window(x, 1.147, 1.082, 1.352)
        self.angles.pop()
        self.run(8)
        for z in (1.064, 4.16):
            opening(self, 0, 0.083, z, 1.451, 1.381, 2, 1, IVORY)
        self.angles.pop()

    def generate(self):
        {
            "4122": self.blue_gate,
            "4125": self.side_path,
            "4140": self.terrace_end,
            "4371": self.return46a,
            "4444": self.millbrook42,
            "4463": self.millbrook46,
        }[self.number]()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
