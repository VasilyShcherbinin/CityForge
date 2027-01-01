"""Howell Close and the Kent Street steps, Northam."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from city_stmary import DARK, FRAME, WHITE
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/howell.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


TILE = (101, 82, 65)
BRICK = (145, 77, 56)
FENCE = (99, 74, 61)
GREY = (94, 93, 88)


class Plot(Terrace):
    def rear_wall(self, w):
        self.box(0, -4.536, -0.947, w, 0.128, 2.842, FENCE, "paint")
        self.box(0, -4.543, 1.865, w, 0.181, 0.089, GREY, "paint")
        self.box(w * 0.5 - 0.074, -4.594, -0.977, 0.159, 0.178, 3.006, GREY, "paint")
        for x in np.linspace(-w * 0.5 + 0.258, w * 0.5 - 0.258, 14):
            self.box(x, -4.613, -0.308, 0.024, 0.042, 2.164, (79, 64, 52), "paint")
        self.box(w * 0.5 - 0.047, -2.242, -0.863, 0.086, 4.541, 2.589, FENCE, "paint")

    def facade(self, i, rear):
        width = self.run(i)
        b = self.base
        eave = (
            self.high
            - (self.peak if not rear else self.shape.bounds[-1] - self.peak)
            * self.pitch
        )
        self.box(0, -0.059, eave - 0.135, width, 0.206, 0.136, DARK, "paint")
        self.box(
            width * 0.5 - 0.062,
            -0.142,
            -0.581,
            0.076,
            0.098,
            eave + 0.556,
            DARK,
            "paint",
        )
        hand = 1 if rear else self.hand
        entry = hand * 1.247
        if rear:
            self.door_leaf(entry, b, FRAME, True)
            opening(self, -entry, 0.094, b + 0.646, 1.837, 1.426, 2, 1, FRAME)
            if self.style == "millbankback":
                self.rear_wall(width)
        else:
            self.door_leaf(entry, b, WHITE, True)
            opening(self, -entry, 0.086, b + 0.678, 1.793, 1.369, 3, 1, FRAME)
            self.box(entry, -0.394, b + 2.227, 1.562, 0.851, 0.125, WHITE, "paint")
            self.box(entry, -0.395, b + 2.341, 1.632, 0.883, 0.066, DARK, "paint")
            for p in (-0.604, 0.604):
                self.box(
                    entry + p, -0.145, b + 1.861, 0.084, 0.236, 0.418, WHITE, "paint"
                )
            self.box(entry, -0.442, b - 0.328, 1.407, 0.967, 0.339, GREY, "stone")
        for level in range(1, self.count):
            for s in (-1, 1):
                x = 1.204 * s
                tall = level == 1 and self.count == 3 and s < 0
                z = b + level * 2.499 + (0.383 if tall else 1.094)
                h = 1.736 if tall else 1.046
                opening(self, x, 0.079, z, 1.386, h, 2, 1, FRAME)
                if not tall:
                    self.box(
                        x - 0.318,
                        -0.139,
                        z + 0.701,
                        0.648,
                        0.042,
                        0.056,
                        WHITE,
                        "paint",
                    )
        self.angles.pop()

    def generate(self):
        prism(
            self,
            self.shape,
            -1.548,
            self.high,
            BRICK,
            "brick",
            1,
            self.peak,
            self.pitch,
            TILE,
        )
        self.facade(self.edge, False)
        self.facade(
            {"4913": 0, "4932": 3, "4947": 0, "4970": 0}.get(self.number, 3), True
        )


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
