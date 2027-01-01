"""Belvidere Road and Terrace. Industrial sites and the Pitstop shop wing."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_marine import ASH, BLUE, IRON, RED, REPORT, STEEL, WHITE, Yard
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/belvidere.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


class Belvidere(Yard):
    def __init__(self, row, spec):
        super().__init__(
            row, {**spec, "finish": "charcoal"} if spec["finish"] == "blue" else spec
        )
        if spec["finish"] == "blue":
            self.wall = (83, 105, 111)
            self.role = "paint"

    def slabs(self):
        splits = {
            "southeast": (1, [3.94, 6.31, 15.081]),
            "corner": (0, [14.7, 31.27]),
            "twin": (0, [6.22, 12.44, 18.66]),
            "lower": (1, [7.3, 14.01]),
            "round": (0, [4.83, 9.85, 13.25, 17.35, 22.16, 26.55]),
        }.get(self.kind)
        if not splits:
            yield from super().slabs()
            return
        axis, cut = splits
        lower = -1
        for upper in [*cut, 130]:
            p = sh.box(-2, lower, 130, upper) if axis else sh.box(lower, -2, upper, 130)
            for g in sh.get_parts(self.shape.intersection(p)):
                if g.area > 0.001:
                    yield sh.orient_polygons(g)
            lower = upper

    def rise(self, x, y):
        if self.kind == "southeast":
            if y < 3.94:
                return 0.151
            if y < 6.31:
                return 3.81
            return 14.945 - 0.965 * abs(y - 15.081)
        if self.kind == "corner":
            return max(5.623, 9.021 - abs(x - 14.7) * 0.161)
        if self.kind == "twin":
            return 7.98 - 0.326 * abs(x % 12.44 - 6.22)
        if self.kind == "lower":
            return 3.47 if y < 7.3 else 6.167 - abs(y - 14.01) * 0.296
        if self.kind == "round":
            return 6.197 - 0.147 * abs(x - 13.25) ** 1.24
        if self.kind == "shallow":
            return 4.852 - 0.033 * y
        return super().rise(x, y)

    def warehouse_lights(self):
        if self.n == "4152":
            for x in (10.0, 18.7, 28, 36.2, 51.0, 56.94, 64.8):
                self.lightpatch(x, 9.427, 1.67, 4.374)
        if self.n == "4247":
            for x in np.arange(2.55, 49.0, 6.8):
                for y in (6.847, 18.61):
                    self.lightpatch(x, y, 1.692, 7.192)

    def pitstop(self):
        # Outer polygon also contains a separate rear shed, low link and yard.
        red = (132, 51, 45)
        cream = (225, 207, 160)
        self.box(13.62, 10.82, -1.23, 27.24, 21.62, 1.328, ASH, "stone")
        self.box(2.489, 11.645, -0.324, 4.891, 22.638, 4.484, ASH, "paint")
        self.box(10.497, 5.77, 0.047, 6.533, 6.133, 3.199, IRON, "paint")
        self.box(15.795, 17.281, -0.179, 23.739, 12.028, 3.716, STEEL, "paint")
        prism(
            self,
            sh.box(3.94, 11.227, 27.664, 23.332),
            3.43,
            5.933,
            STEEL,
            "paint",
            axis=1,
            ridge=17.28,
            rise=0.382,
            roof=WHITE,
        )
        self.box(25.917, 17.279, 3.453, 3.51, 7.641, 2.729, STEEL, "paint")
        self.box(20.621, 5.682, 0.049, 13.638, 7.716, 3.032, red, "tile")
        self.box(20.621, 5.682, 3.067, 13.638, 7.716, 2.882, cream, "paint")
        eaves = 5.925
        # Hipped slate. Short return of red ridge tiles.
        outline = [(13.67, 1.657), (27.56, 1.657), (27.56, 9.693), (13.67, 9.693)]
        south, north = (16.556, 5.675, 7.943), (24.71, 5.675, 7.943)
        crown = [[north, south], [north], [south, north], [south]]
        for i, p in enumerate(outline):
            self.poly(
                [(*p, eaves), (*outline[(i + 1) % 4], eaves), *crown[i]], IRON, "tile"
            )
        self.box(20.631, 5.675, 7.895, 8.29, 0.189, 0.149, RED, "tile")
        self.angles.append((math.pi * 0.5, 27.448, 5.682))
        self.box(0, -0.083, 5.824, 8.051, 0.287, 0.176, IRON, "paint")
        for x in (-1.827, 1.419):
            self.curtain(x, 0.123, 3.759, 1.763, 1.575, 3, 1)
            for end in (-0.909, 0.909):
                self.box(x + end, -0.22, 3.709, 0.091, 0.122, 1.689, WHITE, "paint")
        self.curtain(-1.071, 0.173, 0.37, 5.329, 1.975, 3, 1)
        self.box(0, -0.158, 2.611, 7.936, 0.443, 0.967, WHITE, "paint")
        logo(self, "PITSTOP", -2.143, 0.445, 3.069, 2.901, 0.627, RED, None)
        logo(self, "FOOD & NEWS", 0.978, 0.445, 3.031, 2.779, 0.431, BLUE, None)
        for i in range(24):
            self.box(
                -3.533 + i * 0.206,
                -0.511,
                2.471,
                0.202,
                0.841,
                0.104,
                red if i % 2 else WHITE,
                "paint",
            )
        for x, z in ((3.301, 4.845), (3.538, 3.811)):
            for a in np.linspace(0, math.tau, 16, endpoint=False):
                self.poly(
                    [
                        (x, -0.317, z),
                        *[
                            (x + 0.314 * math.cos(t), -0.308, z + 0.313 * math.sin(t))
                            for t in (a, a + math.pi / 8)
                        ],
                    ],
                    IRON,
                )
        for x in np.arange(4.37, 14.73, 0.19):
            self.box(x, -0.179, 0.025, 0.044, 0.063, 2.304, STEEL, "paint")
        for x in (-5.68, -4.79):
            self.box(x, -0.342, 0.12, 0.747, 0.686, 1.118, BLUE, "paint")
            self.box(x, -0.332, 1.183, 0.763, 0.73, 0.112, IRON, "paint")
        self.angles.pop()

    def gatehouse(self):
        self.box(6.232, 2.593, -0.677, 12.438, 5.17, 0.755, ASH, "stone")
        self.box(6.246, 3.418, 0.057, 12.432, 3.535, 5.897, STEEL, "paint")
        self.box(6.246, 3.418, 5.911, 12.485, 3.667, 0.226, IRON, "paint")
        for x in np.arange(0.206, 12.46, 0.19):
            self.box(x, 1.568, 0.21, 0.043, 0.174, 5.678, WHITE, "paint")
        self.box(12.478, 3.448, 3.387, 0.078, 3.537, 2.642, (69, 85, 74), "paint")
        self.angles.append((0, 0, 1.368))
        self.curtain(3.156, 0.106, 0.223, 5.789, 2.573, 3, 1)
        self.curtain(7.476, 0.131, 3.938, 1.417, 1.424, 2, 1)
        for x in (1.364, 5.473, 8.631):
            self.box(x, -1.14, 0, 0.126, 0.126, 1.197, (206, 159, 50), "paint")
        self.angles.pop()

    def frontage(self):
        if self.kind == "shop":
            return self.pitstop()
        if self.kind == "gatehouse":
            return self.gatehouse()
        super().frontage()
        self.warehouse_lights()
        if self.n == "4008":
            # The survey apron extends in front of the actual warehouse
            # elevation. Recess loading gates behind the lower projecting roof.
            self.angles.append((0, 29.133, 3.921))
            self.box(0, -0.025, 0.219, 35.082, 0.152, 3.522, self.wall, "paint")
            for x in (-14.52, -5.933, 1.204, 9.037):
                self.overhead(x, 5.367, 3.116, IRON if x > 7 else ASH)
            self.entry(15.046)
            self.box(0, -0.331, 3.62, 35.011, 0.883, 0.252, STEEL, "paint")
            self.angles.pop()
            self.angles.append((0, 29.133, 6.292))
            for x in np.arange(-17.31, 17.4, 1.114):
                self.box(x, -0.067, 3.691, 0.068, 0.179, 2.706, ASH, "paint")
            self.angles.pop()


def build(m, key):
    b = Belvidere(rows()[key], REGISTER[key])
    b.frontage()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
