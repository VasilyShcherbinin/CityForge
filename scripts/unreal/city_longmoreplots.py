"""Ancillary buildings on Longmore Avenue and Florence Road, Woolston."""

import json
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_swiftplots import (
    BRICK,
    DARKGREY,
    FELT,
    FRAME,
    IVORY,
    WHITE,
    WOOD,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/longmoreplots.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


# Line behind the old red garage front at 8 Florence Road.
GATE = [(885.639, 112.278), (882.628, 113.527)]
RED = (135, 51, 48)
BLUE = (54, 83, 113)


class Plot(Terrace):
    def gate(self):
        self.yard(-1.634, 1.63, -0.337, 6.119, (151, 123, 112), 0.068)
        for x in (-1.631, 1.63):
            self.box(x, 0.761, -0.481, 0.088, 0.139, 2.227, FRAME, "paint")
        for x in (-0.808, 0.808):
            self.box(x, 0.761, -0.347, 1.614, 0.081, 1.452, RED, "paint")
            for p in np.arange(x - 0.709, x + 0.741, 0.145):
                self.box(p, 0.717, -0.291, 0.014, 0.019, 1.386, (98, 39, 37), "paint")
            opening(self, x, -0.733, 1.067, 1.539, 0.561, 2, 1, FRAME)
            self.box(x, 0.759, 1.614, 1.642, 0.11, 0.068, RED, "paint")
            self.box(x, 0.759, 1.051, 1.638, 0.115, 0.04, FRAME, "paint")
        self.box(0.007, 0.692, -0.427, 0.042, 0.032, 2.102, FRAME, "paint")
        self.box(0.057, 0.675, 0.847, 0.156, 0.044, 0.053, DARKGREY, "paint")

    def generate(self):
        n = self.number
        if n == "1319":
            self.gate()
            return
        if n == "1229":
            prism(
                self,
                self.shape,
                -1.231,
                self.high,
                WOOD,
                "paint",
                1,
                self.peak,
                self.pitch,
                FELT,
            )
            self.door(0.128, 1.438, 2.053, WOOD, double=True)
            for y in (0.042, self.peak, 4.274):
                self.box(
                    0.007,
                    y,
                    self.high - abs(y - self.peak) * self.pitch - 0.063,
                    3.808,
                    0.135,
                    0.093,
                    DARKGREY,
                    "paint",
                )
            return
        if n == "1256":
            cover = self.shape.intersection(sh.box(-4, -1, 4, 5.927))
            left = cover.intersection(sh.box(-4, -1, -1.228, 7))
            right = cover.intersection(sh.box(-1.228, -1, 4, 7))
            for p, pitch in ((left, 0.098), (right, self.pitch)):
                prism(
                    self,
                    p,
                    -1.147,
                    self.high,
                    BRICK,
                    "brick",
                    0,
                    self.peak,
                    pitch,
                    FELT,
                )
            self.door(-1.981, 1.818, 2.172, WOOD, double=True)
            self.door(0.404, 0.882, 1.962, DARKGREY)
            opening(self, 1.982, 0.064, 0.815, 1.326, 0.691, 2, 1, IVORY)
            self.yard(-3.128, 3.124, 5.934, 7.182)
            return
        if n == "1347":
            self.yard(-1.069, 1.076, 3.138, 5.358)
            self.shape = self.shape.intersection(sh.box(-2, -1, 2, 3.128))
            self.q = np.array(self.shape.exterior.coords)
        e = self.small_mass()
        if n == "1226":
            self.door(0, 2.291, 2.085, IVORY, double=True)
            self.run(0)
            opening(self, 0.651, 0.073, 1.059, 2.103, 0.906, 3, 1, WHITE)
            self.door(-1.251, 0.92, 2.073, WOOD)
            self.box(0, -0.054, 2.297, 5.21, 0.154, 0.133, IVORY, "paint")
            self.angles.pop()
        elif n == "1474":
            self.door(1.379, 1.959, 2.012, WOOD, double=True)
            opening(self, -0.984, 0.067, 0.749, 1.562, 0.632, 3, 1, WHITE)
        elif n == "0919":
            self.door(-1.063, 1.823, 2.02, WOOD, double=True)
            opening(self, 1.162, 0.063, 1.287, 1.891, 0.672, 3, 1, WHITE)
        elif n == "1347":
            self.door(0.254, 0.946, 1.818, WOOD)
        else:
            shade = (
                BLUE
                if n in ("0634", "0776")
                else IVORY
                if n in ("0689", "0950")
                else WOOD
            )
            self.door(0, self.width - 0.508, min(2.098, e - 0.155), shade, double=True)
            if n == "0634":
                for x in np.arange(-1.407, 1.433, 0.172):
                    z = self.high + self.peak * x
                    beam(
                        self,
                        (x, 0.013, z),
                        (x, 5.781, z + self.pitch * 5.781),
                        0.024,
                        DARKGREY,
                        5,
                    )
            if n == "0776":
                self.yard(-1.131, 1.152, -2.778, -0.131)
            if n in ("0689", "0597", "0950"):
                self.run(3 if n == "0689" else 0)
                opening(self, 0.354, 0.051, 0.921, 1.427, 0.627, 2, 1, IVORY)
                self.angles.pop()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
