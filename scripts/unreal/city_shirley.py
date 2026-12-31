"""Shirley Road. Joined Anglo City House offices, parade, houses and Supreme House.

Preserve original survey origins and rebuild the two office parts independently.
The register records dated front elevations separately from inferred neighbours.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_stmary import (
    ASH,
    BLACK,
    DARK,
    FRAME,
    IRON,
    IVORY,
    SLATE,
    TILES,
    WHITE,
)
from city_stmary import Plot as Terrace
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/shirley.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
EARTH = (163, 91, 59)
GREY = (129, 131, 132)
TEAL = (42, 92, 72)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    def canopy(self, x, w, d, z, rise):
        # Hipped entrance hood. Its back edge meets the face of the building.
        foot = [
            (x - w / 2, 0, z),
            (x - w / 2, -d, z),
            (x + w / 2, -d, z),
            (x + w / 2, 0, z),
        ]
        self.box(x, -d / 2, z - 0.119, w, d, 0.143, BLACK, "paint")
        for p, q in pairwise(foot):
            self.poly([p, q, (x, 0, z + rise)], TILES, "tile")

    def anglo(self):
        main = self.number == "37301"
        shift = self.z - 11.41
        low = 1.999 - shift
        top = 11.205 - shift
        self.box(
            -4.769 if main else 0,
            -0.107,
            top - 0.087,
            20.634 if main else self.width,
            0.265,
            0.142,
            DARK,
            "paint",
        )
        # The long frontage is split at a redundant collinear node. Both outer
        # oriels and the six single central lights belong to that same elevation.
        bays = [-13.766, 4.174] if main else [4.593]
        for x in bays:
            self.box(x, -0.382, low + 2.412, 2.727, 0.958, 6.791, self.wall, "brick")
            self.box(x, -0.448, top - 0.083, 2.845, 1.122, 0.167, DARK, "paint")
            for i in range(3):
                opening(
                    self,
                    x,
                    0.905 if i else 0.126,
                    low + 0.652 + i * 3.046,
                    2.383,
                    1.575,
                    2,
                    2,
                    BLACK,
                )
        lights = (
            [-10.82, -8.98, -6.491, -4.756, -2.288, -0.495]
            if main
            else [-3.768, -1.213, 1.356]
        )
        for i in range(3):
            for x in lights:
                if main and not i and -7.8 < x < -2.06:
                    continue
                z = low + 0.68 + i * 3.041
                opening(self, x, 0.102, z, 1.015, 1.522, 1, 2, BLACK)
                self.box(x, -0.056, z + 1.624, 1.304, 0.172, 0.208, EARTH, "brick")
        if not main:
            return
        x = -4.671
        opening(self, x, 0.133, low, 3.697, 2.419, 4, 1, BLACK)
        self.box(x, -0.678, low + 2.438, 4.496, 1.564, 0.626, EARTH, "brick")
        logo(self, "ANGLO CITY HOUSE", x, 1.482, low + 2.778, 4.261, 0.384, WHITE, None)
        for s in (-1, 1):
            self.box(
                x + s * 2.074,
                -1.022,
                low - 0.071,
                0.242,
                0.414,
                2.645,
                self.wall,
                "brick",
            )
        self.box(x, -0.691, low - 1.191, 4.543, 1.418, 1.191, ASH, "stone")
        for j in range(5):
            self.box(
                x,
                -1.533 - 0.265 * j,
                low - 1.203,
                4.524,
                0.291,
                1.079 - j * 0.13,
                ASH,
                "stone",
            )
        for sign in (-1, 1):
            a = x + sign * 5.412
            self.box(a, -1.448, -0.083, 6.013, 1.758, 2.272, self.wall, "brick")
            self.box(a, -1.466, 2.143, 6.12, 1.835, 0.109, EARTH, "brick")
            for j in range(5):
                shrub(
                    self,
                    a - 2.241 + j * 1.101,
                    1.307,
                    2.176,
                    0.817,
                    0.793 + 0.367 * (j % 2),
                )
        # Three levels continue down Millbrook Road East.
        span = self.run(0)
        for i in range(3):
            for a in np.linspace(-span / 2 + 1.934, span / 2 - 1.937, 5):
                opening(
                    self, a, 0.117, low + 0.681 + i * 3.041, 1.145, 1.524, 1, 2, BLACK
                )
        self.angles.pop()

    def supreme(self):
        # Architect's completed-project photo gives three groups of three
        # punched lights with continuous dark ribbon glazing on the upper level.
        for i in range(4):
            w = self.run(i)
            self.box(0, -0.214, 10.251, w + 0.215, 0.618, 0.234, BLACK, "paint")
            self.box(0, -0.173, 9.696, w, 0.481, 0.566, IVORY, "paint")
            for x in np.arange(-w / 2 + 0.287, w / 2, 0.721):
                self.box(x, -0.308, 9.713, 0.103, 0.661, 0.565, DARK, "paint")
            for z in (0.295, 0.691, 1.081, 4.078, 7.137):
                self.box(0, -0.044, z, w, 0.158, 0.102, EARTH, "brick")
            for sign in (-1, 1):
                self.box(
                    sign * 3.936, -0.187, -0.416, 0.106, 0.129, 10.587, BLACK, "paint"
                )
            for j in (-1, 0, 1):
                if i == 3 and j:
                    continue
                centre = j * w / 3
                opening(self, centre, 0.133, 8.164, w / 3 - 0.552, 1.486, 10, 1, DARK)
                for level in (0, 1):
                    if i == 0 and not j and level == 0:
                        continue
                    for dx in (-1, 0, 1):
                        x = centre + dx * w * 0.102
                        z = 1.291 + 3.314 * level
                        self.box(
                            x, -0.093, z - 0.172, 1.677, 0.235, 2.072, EARTH, "brick"
                        )
                        opening(self, x, 0.255, z, 1.272, 1.708, 2, 1, DARK)
            if i in (0, 3):
                logo(
                    self,
                    "SUPREME",
                    0 if i == 0 else 6.413,
                    0.168 if i == 0 else 0.177,
                    7.522 if i == 0 else 5.445,
                    4.146,
                    0.647,
                    WHITE,
                    None,
                )
            if i == 0:
                logo(
                    self,
                    "SUPREME HOUSE",
                    -10.174,
                    0.145,
                    3.7,
                    2.581,
                    0.264,
                    IVORY,
                    None,
                )
            self.angles.pop()
        opening(self, 0, 0.142, 0.274, 3.482, 2.731, 3, 1, BLACK)
        self.canopy(0, 6.356, 2.816, 3.283, 1.068)
        for x in (-2.378, 2.378):
            self.box(x, -2.124, -0.621, 0.472, 0.467, 3.831, self.wall, "brick")
        self.box(0, -1.253, -0.714, 5.268, 2.519, 0.985, EARTH, "brick")
        for i in range(3):
            self.box(
                0,
                -2.601 - 0.241 * i,
                -0.872,
                4.055,
                0.271,
                1.004 - 0.14 * i,
                EARTH,
                "brick",
            )
        self.rail(3.811, 2.446, -0.293, 2.451, 1.263)
        # Bus shelter parallel to the eastern entrance boundary.
        x = 9.164
        for dx in (-1.458, 1.458):
            self.box(x + dx, -2.144, -0.708, 0.088, 0.096, 2.673, GREY, "paint")
        self.box(x, -2.144, -0.197, 2.85, 0.042, 2.125, (125, 149, 152), "glass")
        self.box(x, -2.657, 1.934, 3.344, 1.397, 0.139, GREY, "paint")
        self.box(x, -2.686, 2.047, 3.368, 1.458, 0.054, (63, 122, 174), "paint")
        self.box(x, -2.423, 0.091, 2.907, 0.451, 0.111, IRON, "paint")
        self.box(x + 1.984, -2.647, -0.705, 0.084, 0.079, 3.401, IRON, "paint")
        self.box(x + 2.219, -2.649, 1.991, 0.577, 0.088, 0.668, (55, 126, 164), "paint")
        self.paving(sh.box(-11.43, -3.428, 11.309, -0.088))

    def parade(self):
        b = self.base
        w = self.width
        self.display(0, w, self.sign, "-", self.hand)
        if self.number == "37310":
            self.box(0, -0.549, b + 3.292, 0.159, 1.576, 0.096, BLACK, "paint")
            self.box(0, -1.222, b + 3.111, 0.117, 0.122, 0.238, BLACK, "paint")
            self.box(1.834, -0.981, b - 0.215, 0.662, 0.814, 1.136, DARK, "paint")
            self.box(1.834, -0.972, b + 0.886, 0.733, 0.866, 0.123, BLACK, "paint")
            self.box(0, -1.225, b + 2.466, 1.516, 0.119, 0.758, self.sign, "paint")
            logo(self, self.label, 0, 1.312, b + 2.865, 1.411, 0.317, WHITE, None)
            opening(self, 0, 0.142, b + 3.834, 2.516, 1.709, 3, 1, BLACK)
            self.box(0, -0.138, b + 5.601, 2.811, 0.379, 0.133, ASH, "stone")
        if self.number == "37311":
            self.poly(
                [
                    (-w / 2, -0.374, b + 2.712),
                    (-w / 2, -1.182, b + 2.242),
                    (w / 2, -1.182, b + 2.242),
                    (w / 2, -0.374, b + 2.712),
                ],
                (122, 102, 83),
                "paint",
            )
            self.box(0, -1.145, b + 2.008, w - 0.041, 0.156, 0.251, IVORY, "paint")
        self.box(w / 2 - 0.11, -0.206, b - 0.354, 0.095, 0.115, 2.953, BLACK, "paint")

    def apartments(self):
        b = self.base
        w = self.width
        count = 8 if w > 18 else 4
        d = self.eave - b
        for j, x in enumerate(np.linspace(-w / 2, w / 2, count * 2 + 1)[1::2]):
            entry = j in (count // 2 - 1, count - 1)
            for i in range(3 if count == 8 else 2):
                if i == 0 and entry:
                    opening(self, x, 0.129, b, 1.126, 2.13, 1, 1, DARK)
                    self.box(x, -0.458, b + 2.206, 1.865, 1.055, 0.146, IRON, "paint")
                    self.box(x, -0.398, b - 0.477, 1.327, 0.862, 0.485, ASH, "stone")
                else:
                    z = b + 0.636 + i * ((d - 0.157) / (3 if count == 8 else 2))
                    opening(self, x, 0.117, z, 1.522, 1.341, 2, 1, FRAME)
                    if count == 8 and j in (1, 4, 6) and i:
                        self.rail(x, 0.353, z - 0.261, 1.886, 0.903)
            if j % 3 == 0:
                self.box(
                    x - 1.204, -0.139, b - 0.175, 0.104, 0.142, d + 0.17, DARK, "paint"
                )
        self.box(0, -0.136, self.eave - 0.187, w - 0.013, 0.378, 0.193, IRON, "paint")

    def generate(self):
        front = self.shape
        if self.cut:
            mask = sh.box(-36, -1, 36, self.cut)
            rear = front.difference(mask)
            self.body(rear, self.back)
            front = front.intersection(mask)
        prism(
            self,
            front,
            -2.232,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak if self.pitch else None,
            self.pitch,
            SLATE,
        )
        s = self.style
        if s == "anglo":
            self.anglo()
        elif s == "supreme":
            self.supreme()
        elif s == "shop":
            self.parade()
        elif s == "house":
            w = self.width
            self.victorian()
            self.rail(-self.hand * 0.728, 1.536, self.base - 0.739, w - 1.678, 0.817)
            self.box(
                -self.hand * (w / 2 - 0.139),
                -0.179,
                -0.414,
                0.113,
                0.139,
                self.eave + 0.367,
                BLACK,
                "paint",
            )
        elif s == "apartments":
            self.apartments()
        else:
            w = self.width
            if w > 10:
                for j in (-1, 0, 1):
                    opening(
                        self,
                        j * 4.539,
                        0.138,
                        self.base + 0.116,
                        3.961,
                        2.296,
                        4,
                        1,
                        BLACK,
                    )
                self.band(0, w, self.sign, "-")
            else:
                self.display(0, w, self.sign, self.label, self.hand)
                opening(self, 0, 0.117, self.base + 3.941, 2.063, 1.582, 2, 1, FRAME)


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
