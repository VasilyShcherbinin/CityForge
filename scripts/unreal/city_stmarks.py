"""Brintons Road shop corners and St Marks Road returns.

Both the historical Polish shop and a later registered office refer to
46 Brintons Road. Use a number there until a recent sign is established.
"""

import json
from functools import cache
from pathlib import Path

import shapely as sh
from city_hewittsend import Plot as House
from city_swiftplots import BRICK, DARKGREY, FRAME, IVORY, PALE, SLATE, WHITE
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/stmarks.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


CLAY = (146, 76, 53)
INK = (52, 55, 62)
PINE = (35, 86, 75)
OAK = (98, 68, 51)
CARBON = (64, 60, 60)


class Plot(House):
    def corner46(self):
        # The tree at the east side is taller than the low flat extension.
        # Track the roof under it from the west slope and the rear returns.
        main = sh.box(-6, -1, 6, 9.961)
        prism(
            self, self.shape.intersection(main), -1.753, 6.914, PALE, "paint", roof=None
        )
        self.hip(-3.45, 0, 3.562, 9.961, 6.914, self.high, 1, SLATE)
        side = sh.box(-6, 9.961, 1.355, 22.886)
        prism(
            self,
            self.shape.intersection(side),
            -1.646,
            6.861,
            CLAY,
            "brick",
            0,
            -1.481,
            0.497,
            SLATE,
        )
        inner = sh.box(1.355, 9.961, 5, 14.924)
        prism(
            self,
            self.shape.intersection(inner),
            -1.654,
            5.626,
            CLAY,
            "brick",
            roof=SLATE,
        )
        rear = self.shape.intersection(sh.box(-6, 22.886, 6, 34))
        prism(self, rear, -1.832, 3.313, CLAY, "brick", roof=CARBON)
        prism(
            self,
            self.shape.intersection(sh.box(1.355, 14.924, 5, 22.886)),
            -1.809,
            3.078,
            CLAY,
            "brick",
            roof=CARBON,
        )
        self.display(0, 6.884, INK, "46", -1)
        for x in (-2.154, 0.039, 2.231):
            self.sash_window(x, 4.163, 1.053, 1.478)
        self.pipe(3.273, 6.81, colour=DARKGREY)
        self.box(0.014, -0.094, 6.795, 6.964, 0.217, 0.175, IVORY, "paint")
        self.run(5)
        self.box(10.841, -0.091, 3.224, 9.841, 0.153, 0.172, IVORY, "paint")
        for x in (7.788, 12.916):
            self.sash_window(x, 4.127, 1.095, 1.434)
        logo(self, "ST MARKS ROAD", 14.474, 0.152, 3.686, 2.231, 0.246, INK, WHITE)
        opening(self, 13.043, 0.094, 0.694, 3.125, 1.642, 3, 1, INK)
        self.door(6.884, 0.941, 2.192, DARKGREY, boards=False)
        for x in (-5.142, -1.071, 2.888):
            opening(self, x, 0.057, 3.721, 1.126, 1.352, 2, 1, IVORY)
        for x in (-12.796, -9.458):
            opening(self, x, 0.094, 1.492, 1.641, 0.78, 3, 1, FRAME)
        self.pipe(5.356, 6.608, colour=INK)
        self.pipe(-6.711, 5.661, colour=INK)
        self.angles.pop()

    def usaver(self):
        # The return runs right back to the gap in the terrace.
        prism(
            self,
            self.shape.intersection(sh.box(-4, -2, 4, 6.914)),
            -1.576,
            self.high,
            BRICK,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(
            self,
            self.shape.intersection(sh.box(-4, 6.914, 4, 20)),
            -1.575,
            8.186,
            BRICK,
            "brick",
            0,
            0.253,
            0.612,
            SLATE,
        )
        w = self.width
        self.display(0, w, (212, 202, 172), "-", 1)
        amber = (240, 153, 32)
        red = (178, 43, 23)
        b = self.base
        self.box(0, -0.536, b + 2.448, w - 0.06, 0.137, 0.753, amber, "paint")
        self.box(0, -0.615, b + 2.431, w - 0.06, 0.075, 0.186, red, "paint")
        logo(self, "U SAVER", 0.127, 0.642, b + 2.867, w * 0.422, 0.376, red, None)
        logo(
            self,
            "GENERAL STORE",
            -w * 0.362,
            0.642,
            b + 2.846,
            w * 0.226,
            0.128,
            INK,
            None,
        )
        logo(
            self,
            "DISCOUNTED   BEER   WINES",
            0,
            0.673,
            b + 2.512,
            w * 0.864,
            0.135,
            IVORY,
            None,
        )
        for j in range(3):
            x = -0.578 + (j - 1) * (w - 1.685) / 3
            self.box(
                x,
                -0.422,
                b + 1.79,
                (w - 1.758) / 3,
                0.047,
                0.288,
                (38, 136, 182),
                "paint",
            )
            for dx in (-0.316, 0.156):
                self.box(x + dx, -0.456, b + 1.847, 0.299, 0.017, 0.085, WHITE, "paint")
        for x in (-1.17, 1.043):
            opening(self, x, 0.097, 4.272, 1.219, 1.418, 2, 1, WHITE)
            self.box(x, -0.238, 5.264, 1.241, 0.043, 0.052, WHITE, "paint")
        self.box(0, -0.062, 6.964, self.width + 0.041, 0.151, 0.103, IVORY, "paint")
        self.pipe(-2.497, 6.958, colour=INK)
        self.run(1)
        self.box(-4.897, -0.079, 3.269, 6.781, 0.137, 0.122, IVORY, "paint")
        self.pipe(-1.433, 6.739, colour=INK)
        for x in (-5.271, 0.406, 4.406, 6.771):
            self.sash_window(x, 4.163, 1.079, 1.443)
        logo(self, "ST MARKS ROAD", -6.889, 0.122, 3.657, 2.24, 0.265, INK, IVORY)
        opening(self, -5.903, 0.083, 0.878, 2.686, 1.589, 3, 1, PINE)
        self.door(0.645, 0.976, 2.154, PINE, boards=False)
        opening(self, 5.516, 0.073, 1.171, 1.809, 1.274, 3, 1, IVORY)
        self.angles.pop()

    def northbrook(self):
        # The main fall is almost twice as steep as the return to the lane.
        prism(
            self,
            self.shape.intersection(sh.box(-5, -1, 5, self.peak)),
            -1.401,
            self.high,
            CLAY,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(
            self,
            self.shape.intersection(sh.box(-5, self.peak, 5, 21)),
            -1.396,
            self.high,
            CLAY,
            "brick",
            1,
            self.peak,
            0.167,
            SLATE,
        )
        # Northbrook side of the corner in the No 32B exterior.
        self.box(-3.591, -0.042, -0.75, 0.458, 0.185, 6.648, IVORY, "paint")
        opening(self, -1.758, 0.102, 4.378, 2.647, 1.044, 4, 1, WHITE)
        self.box(-1.758, -0.257, 4.998, 1.33, 0.084, 0.071, WHITE, "paint")
        self.box(-2.973, -0.19, 3.215, 0.287, 0.425, 0.198, DARKGREY, "paint")
        self.box(-1.962, -0.136, 2.879, 0.249, 0.207, 0.377, IVORY, "paint")
        self.box(0.984, -0.058, -0.382, 2.795, 0.171, 2.954, DARKGREY, "paint")
        for j in range(20):
            self.box(
                0.984, -0.152, -0.272 + j * 0.142, 2.636, 0.083, 0.139, FRAME, "paint"
            )
        self.box(0.984, -0.167, 2.554, 2.862, 0.288, 0.149, WHITE, "paint")
        self.sash_window(2.598, 3.954, 1.132, 1.441)
        self.pipe(3.609, 5.631, colour=INK)
        self.box(0, -0.086, 5.673, 7.652, 0.168, 0.116, IVORY, "paint")
        self.run(6)
        self.door(1.436, 0.884, 2.118, DARKGREY, boards=False)
        for x in (-5.688, -0.329, 5.452):
            self.sash_window(x, 3.715, 1.103, 1.176)
            self.sash_window(x, 0.921, 1.117, 1.246)
        logo(self, "NORTHBROOK ROAD", -7.824, 0.136, 2.961, 2.427, 0.295, INK, WHITE)
        self.pipe(7.889, 5.536, colour=INK)
        self.angles.pop()

    def pair(self):
        n = self.number
        hand = 1 if n == "4427" else -1
        main = self.shape.intersection(sh.box(-4, -1, 4, 7.708))
        rear = self.shape.intersection(sh.box(-4, 7.708, 4, 16))
        prism(
            self,
            main,
            -1.545,
            self.high,
            CLAY,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(
            self,
            rear,
            -1.549,
            5.953 if hand == 1 else 5.598,
            BRICK,
            "brick",
            0,
            hand * 1.728,
            0.376,
            SLATE,
        )
        door = hand * (self.width / 2 - 0.751)
        self.arch(door, 0, IVORY)
        self.door(
            door, 0.895, self.base + 1.893, CARBON if hand == 1 else OAK, boards=False
        )
        self.sash_window(-hand * 0.698, 3.712, 1.073, 1.488)
        x = -hand * 0.678
        # Shallow canted bay, following the Northbrook street photographs.
        cap = sh.Polygon(
            [
                (x - 1.137, 0),
                (x - 1.137, -0.334),
                (x - 0.763, -0.768),
                (x + 0.763, -0.768),
                (x + 1.137, -0.334),
                (x + 1.137, 0),
            ]
        )
        prism(self, cap, -0.885, 2.593, CLAY, "brick", roof=SLATE)
        opening(self, x, 0.812, 0.832, 1.341, 1.511, 2, 2, WHITE)
        for side in (-1, 1):
            self.angles.append((side * 0.86, x + side * 0.952, -0.549))
            opening(self, 0, 0.058, 0.83, 0.321, 1.507, 1, 2, WHITE)
            self.angles.pop()
        self.box(x, -0.473, 2.546, 2.416, 1.039, 0.153, WHITE, "paint")
        self.box(0, -0.073, 5.764, self.width, 0.154, 0.148, IVORY, "paint")
        self.pipe(-hand * (self.width * 0.5 - 0.141), 5.757, colour=DARKGREY)
        self.box(x, -1.401, -0.666, 2.434, 0.173, 1.21, CLAY, "brick")
        self.box(x, -1.401, 0.532, 2.488, 0.231, 0.074, IVORY, "stone")

    def generate(self):
        n = self.number
        if n == "4319":
            self.corner46()
        elif n == "4342":
            self.usaver()
        elif n == "4407":
            self.northbrook()
        elif n == "4398":
            prism(
                self,
                self.shape,
                -1.694,
                self.high,
                BRICK,
                "brick",
                0,
                self.peak,
                self.pitch,
                SLATE,
            )
            self.door(-1.435, 0.893, 2.047, FRAME, boards=False)
            opening(self, 0.658, 0.068, 0.944, 1.783, 1.278, 3, 1, IVORY)
            for x in (-1.14, 0.994):
                opening(self, x, 0.073, 3.449, 1.183, 1.167, 2, 1, IVORY)
            self.pipe(2.244, 5.016, colour=DARKGREY)
        else:
            self.pair()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
