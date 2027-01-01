"""Peel Street painted houses and the adjacent garage."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import DARK, FRAME, SLATE, WHITE
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/peel.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


class Plot(Terrace):
    def garage(self):
        # The inset between the workshop and No. 34 has a distinct lower
        # ridge at 6.9 m in 2024 EA data, and is visible in both listing views.
        outline = sh.Polygon(
            [(-6.087, 0.113), (-2.073, 0.113), (-2.073, 7.385), (-5.837, 7.385)]
        )
        prism(
            self,
            outline,
            -1.448,
            6.921,
            (154, 85, 59),
            "brick",
            1,
            3.846,
            0.542,
            (126, 122, 109),
        )
        self.box(-4.061, -0.011, 2.636, 4.022, 0.276, 2.407, (178, 185, 191), "paint")
        for h in np.arange(2.805, 5.022, 0.291):
            self.box(-4.061, -0.162, h, 3.992, 0.042, 0.024, DARK, "paint")
        self.box(
            -4.104,
            -0.014,
            self.base - 0.251,
            2.721,
            0.271,
            2.684,
            (39, 80, 144),
            "paint",
        )
        for i in (-1, 1):
            self.box(
                -4.061 + 1.941 * i,
                -0.193,
                -0.281,
                0.121,
                0.164,
                5.339,
                (29, 59, 81),
                "paint",
            )

    def header(self, x, z, w):
        self.box(x, -0.09, z, w + 0.098, 0.184, 0.208, (157, 82, 48), "brick")
        for p in np.arange(x - w * 0.5 + 0.063, x + w * 0.5, 0.121):
            self.box(
                p, -0.188, z + 0.005, 0.009, 0.016, 0.196, (201, 167, 135), "paint"
            )

    def generate(self):
        left = self.number == "4945"
        w = self.width
        b = self.base
        mask = sh.box(-5, -1, 5, self.cut)
        surface = (218, 210, 190)
        prism(
            self,
            self.shape.intersection(mask),
            -1.564,
            self.high,
            surface,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(
            self,
            self.shape.difference(mask),
            -1.359,
            self.back,
            surface,
            "brick",
            0,
            self.hand * w * 0.5,
            0.455,
            SLATE,
        )
        if left:
            self.garage()
        door = self.hand * (w * 0.5 - 0.676)
        self.door_leaf(door, b, WHITE, not left)
        self.header(door, b + 2.013, 1.013)
        light = -self.hand * 0.546
        for level in range(2):
            z = b + 0.731 + 2.871 * level
            opening(self, light, 0.077, z, 1.859 if left else 1.658, 1.297, 3, 1, FRAME)
            self.header(light, z + 1.328, 1.893 if left else 1.68)
        self.box(0, -0.073, self.eave - 0.113, w, 0.192, 0.134, DARK, "paint")
        self.box(
            -self.hand * (w * 0.5 - 0.109),
            -0.129,
            -0.396,
            0.073,
            0.124,
            self.eave + 0.361,
            DARK,
            "paint",
        )
        if left:
            self.box(-1.463, -0.231, b + 2.399, 0.163, 0.422, 0.218, DARK, "paint")
            for j in range(16):
                a, c = j * np.pi / 8, (j + 1) * np.pi / 8
                self.poly(
                    [
                        (-1.434, -0.439, b + 2.789),
                        (
                            -1.434 + 0.261 * np.cos(a),
                            -0.472,
                            b + 2.789 + 0.261 * np.sin(a),
                        ),
                        (
                            -1.434 + 0.261 * np.cos(c),
                            -0.472,
                            b + 2.789 + 0.261 * np.sin(c),
                        ),
                    ],
                    (108, 112, 114),
                    "paint",
                )
            self.box(
                -0.706, -1.658, b - 0.441, 2.507, 0.201, 0.856, (149, 83, 61), "brick"
            )
            self.box(
                -0.706, -1.658, b + 0.419, 2.583, 0.233, 0.083, (181, 98, 68), "brick"
            )
            self.box(
                w * 0.5 - 0.082,
                -0.814,
                b - 0.219,
                0.153,
                1.736,
                0.618,
                (151, 88, 63),
                "brick",
            )
            for x in (-1.293, -0.714, 0.015):
                self.box(
                    x, -0.577, b - 0.136, 0.333, 0.304, 0.373, (105, 94, 78), "paint"
                )
                self.box(
                    x, -0.577, b + 0.219, 0.319, 0.292, 0.249, (79, 97, 56), "paint"
                )
        else:
            for x in (0.662, 1.332):
                self.box(
                    x, -0.612, b - 0.162, 0.531, 0.644, 1.121, (73, 110, 58), "paint"
                )
                self.box(
                    x, -0.612, b + 0.926, 0.589, 0.704, 0.088, (60, 94, 53), "paint"
                )
        for edge in [0, 2] if left else [3, 5]:
            self.run(edge)
            for z in (0.852, 3.737):
                opening(self, 0, 0.098, z, 0.762, 0.972, 1, 2, FRAME)
                self.header(0, z + 1.014, 0.852)
            self.angles.pop()


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
