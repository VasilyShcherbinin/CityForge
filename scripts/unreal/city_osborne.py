"""The Osborne. Historical pub and adjoining buildings on a single mapped lot."""

import json
from functools import lru_cache
from pathlib import Path

import shapely as sh
from city_stmary import (
    BLACK,
    DARK,
    FRAME,
    IVORY,
    SLATE,
    TILES,
    WHITE,
)
from city_stmary import Plot as Terrace
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/osborne.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
EARTH = (163, 91, 59)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    def mass(self):
        # One OSM feature contains a partly open court, rear tenements, a shop
        # and a two-storey pub. Retain the mapped lateral limits of each return.
        rest = self.shape

        def take(x, y, a, b):
            nonlocal rest
            mask = sh.box(x, y, a, b)
            part = rest.intersection(mask)
            rest = rest.difference(mask)
            return part

        main = take(-7.451, -4, 9, 8.711)
        # Follow the clipped corner rather than extending a rectangular hip
        # above the hanging sign.
        prism(self, main, -1.433, 5.965, IVORY, "paint", roof=SLATE)
        e = 5.965
        a, b, c, d, r, l = (
            (-6.289, -0.204, e),
            (6.237, -0.204, e),
            (7.274, 1.532, e),
            (7.21, 8.912, e),
            (-7.613, 8.912, e),
            (-7.613, -0.518, e),
        )
        h, k = (-3.033, 4.142, 7.973), (2.902, 4.142, 7.973)
        for patch in (
            [a, b, k, h],
            [b, c, k],
            [c, d, k],
            [d, r, h, k],
            [r, l, h],
            [l, a, h],
        ):
            self.poly(patch, SLATE, "tile")
        for edge in (20, 21, 22):
            span = self.run(edge)
            self.box(0, -0.097, 5.853, span + 0.146, 0.258, 0.125, DARK, "paint")
            self.angles.pop()
        apron = take(-17.131, -4, -7.451, 10.459)
        self.body(apron, 3.129)
        self.body(take(-4.46, 8.711, 8, 16.153), 5.886)
        self.body(take(-5.435, 10.023, 3.911, 25), 3.238)
        shop = take(3.911, 9.718, 18, 25)
        prism(self, shop, -1.531, 7.793, WHITE, "paint", 0, 9.162, 0.311, SLATE)
        rear = take(-22.612, 14.522, -12.826, 25)
        prism(self, rear, -1.331, 7.246, EARTH, "brick", 1, 18.082, 0.453, TILES)
        self.body(take(-34, 7, -22.612, 25), 3.224)
        self.paving(rest)
        self.rail(-19.592, 0.016, -0.256, 5.191, 1.534)
        self.run(26)
        opening(self, 0, 0.102, self.base + 0.242, 9.869, 2.261, 7, 1, DARK)
        for i in range(4):
            opening(self, -4.131 + i * 2.73, 0.094, 3.711, 1.439, 1.694, 1, 2, FRAME)
        self.box(0, -0.132, 2.671, 11.768, 0.311, 0.646, (46, 68, 113), "paint")
        self.angles.pop()

    def arch_light(self, x, w, sag):
        low = self.base + 1.127
        top = self.base + 2.528
        # Broad segmental lights with a continuous stone edging.
        for j in range(16):
            f, g = j / 8 - 1, (j + 1) / 8 - 1
            a, c = x + f * w * 0.5, x + g * w * 0.5
            l, r = top - sag * f * f, top - sag * g * g
            self.poly(
                [(a, -0.141, low), (c, -0.141, low), (c, -0.141, r), (a, -0.141, l)],
                (52, 58, 61),
                "glass",
            )
            self.poly(
                [
                    (a, -0.224, l),
                    (c, -0.224, r),
                    (c, -0.224, r + 0.078),
                    (a, -0.224, l + 0.078),
                ],
                WHITE,
                "paint",
            )
            self.poly(
                [(a, -0.224, l), (c, -0.224, r), (c, 0.004, r), (a, 0.004, l)],
                IVORY,
                "paint",
            )
            self.poly(
                [
                    (a, -0.224, l + 0.078),
                    (c, -0.224, r + 0.078),
                    (c, 0.004, r + 0.078),
                    (a, 0.004, l + 0.078),
                ],
                WHITE,
                "paint",
            )
        self.box(x, -0.109, low - 0.099, w + 0.226, 0.347, 0.119, WHITE, "paint")
        for s in (-1, 1):
            self.box(
                x + s * (w * 0.5 + 0.055),
                -0.094,
                low,
                0.123,
                0.244,
                top - low - sag + 0.046,
                WHITE,
                "paint",
            )
        self.box(x, -0.198, top - 0.016, 0.153, 0.13, 0.201, IVORY, "paint")

    def facade(self, edge):
        w = self.run(edge)
        b = self.base
        self.box(0, -0.031, -0.431, w, 0.131, 0.692 + b, BLACK, "paint")
        self.box(0, -0.106, b + 2.885, w, 0.269, 0.514, BLACK, "paint")
        for z in (2.806, 3.407):
            self.box(0, -0.138, b + z, w + 0.097, 0.381, 0.089, DARK, "paint")
        if edge == 21:
            self.door_leaf(0, b, BLACK, True)
            self.box(0, -0.135, b + 1.928, 1.123, 0.29, 0.796, DARK, "paint")
            self.box(0, -0.506, 5.384, 0.074, 1.059, 0.078, BLACK, "paint")
            self.box(0, -0.742, 4.15, 0.115, 0.747, 1.265, BLACK, "paint")
            self.box(0, -0.742, 4.293, 0.139, 0.633, 0.934, (143, 164, 107), "paint")
            self.angles.pop()
            return
        long = edge == 20
        logo(
            self,
            "THE OSBORNE",
            0,
            0.376,
            b + 3.147,
            4.201,
            0.469,
            (214, 189, 132),
            BLACK,
        )
        for x in [-4.004, -1.462, 1.365, 4.124] if long else [-2.063, 0.628]:
            opening(self, x, 0.125, 3.694, 1.121, 1.81, 1, 2, WHITE)
            self.box(x, -0.149, 5.516, 1.387, 0.293, 0.113, WHITE, "paint")
        entry = 0.227 if long else 2.711
        self.door_leaf(entry, b, BLACK, True)
        self.box(entry, -0.104, b + 1.953, 1.041, 0.23, 0.686, BLACK, "paint")
        self.arch_light(4.046 if long else -1.868, 2.759, 0.25)
        self.arch_light(1.742 if long else 0.684, 0.537, 0.196)
        if long:
            self.arch_light(-4.361, 1.786, 0.315)
            opening(self, -1.936, 0.106, b + 1.097, 1.746, 1.211, 1, 1, IVORY)
            self.box(-1.936, -0.296, b + 2.512, 2.664, 0.692, 0.18, IVORY, "paint")
        for x in [-5.867, -0.785, 0.858, 5.87] if long else [-3.537, 1.534, 3.54]:
            self.box(x, -0.069, 3.468, 0.298, 0.234, 2.39, IVORY, "paint")
            for j in range(3):
                self.box(
                    x,
                    -0.129,
                    5.471 + j * 0.138,
                    0.403 + 0.069 * j,
                    0.299 + 0.071 * j,
                    0.142,
                    WHITE,
                    "paint",
                )
        for x in [-5.838, -3.177, 2.315, 5.861] if long else [-3.53, 1.52, 3.55]:
            self.box(x, -0.083, b + 0.243, 0.248, 0.244, 2.638, IVORY, "paint")
        self.angles.pop()

    def tables(self, x):
        b = self.surface(x, -0.714)
        self.box(x, -0.714, b, 0.073, 0.073, 0.743, BLACK, "paint")
        self.box(x, -0.714, b + 0.719, 0.626, 0.613, 0.064, DARK, "paint")
        for s in (-1, 1):
            self.box(
                x + s * 0.647, -0.714, b + 0.419, 0.391, 0.426, 0.058, EARTH, "paint"
            )
            for d in (0.137, -0.137):
                for a in (0.146, -0.146):
                    self.box(
                        x + s * (0.647 + a),
                        -0.714 + d,
                        b - 0.117,
                        0.031,
                        0.036,
                        0.551,
                        BLACK,
                        "paint",
                    )
            self.box(
                x + s * 0.819, -0.714, b + 0.452, 0.051, 0.429, 0.371, EARTH, "paint"
            )

    def generate(self):
        self.mass()
        for edge in (20, 21, 22):
            self.facade(edge)
        for x in (-4.052, -1.738, 3.684):
            self.tables(x)
        self.run(22)
        self.tables(-1.88)
        self.angles.pop()
        self.run(17)
        logo(self, "BOURNE RD", 1.818, 0.122, 1.473, 1.369, 0.271, BLACK, WHITE)
        for x in (0, 1.795):
            self.box(x, -0.031, 1.771, 0.714, 0.108, 0.931, BLACK, "paint")
            self.box(x, -0.096, 1.867, 0.583, 0.023, 0.715, (123, 81, 64), "paint")
        self.angles.pop()


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
