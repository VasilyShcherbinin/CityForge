"""Small measured roof pair behind Nos 203 and 205 Victoria Road."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/gardenvictoria.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
TEAK = (84, 52, 44)
BROWN = (60, 46, 40)
PITCH = (72, 65, 59)
GLASS = (103, 125, 132)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class Garden(Row):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        self.outline = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T

    def face(self, i):
        a, b = self.outline[i : i + 2]
        dx, dy = b - a
        self.angles.append((math.atan2(dy, dx), *a))
        return math.hypot(dx, dy)

    def pair(self):
        slate = (89, 84, 80)
        crimson = (131, 78, 61)
        prism(
            self,
            self.plan.intersection(sh.box(0, 0, 2.47, 2.054)),
            -0.432,
            2.822,
            crimson,
            "brick",
            axis=1,
            ridge=0.961,
            rise=0.688,
            roof=slate,
        )
        prism(
            self,
            self.plan.intersection(sh.box(2.47, 0, 6, 1.101)),
            -0.4,
            2.269,
            (128, 108, 86),
            "paint",
            axis=1,
            ridge=1.109,
            rise=0.159,
            roof=(103, 110, 101),
        )
        self.box(1.248, 0.965, 2.768, 2.528, 0.128, 0.125, (137, 103, 80), "tile")
        self.box(1.239, -0.038, 2.078, 2.54, 0.133, 0.114, INK, "paint")
        self.box(1.311, -0.051, -0.148, 0.983, 0.11, 2.094, (111, 95, 78), "paint")
        for x in np.linspace(0.896, 1.731, 8):
            self.box(x, -0.105, 0.018, 0.086, 0.043, 1.878, (138, 114, 90), "paint")
        self.box(1.316, -0.138, 1.631, 0.941, 0.053, 0.084, TEAK, "paint")
        self.box(1.318, -0.136, 0.386, 0.941, 0.057, 0.083, TEAK, "paint")
        self.box(4.235, -0.046, 2.003, 3.558, 0.113, 0.105, PITCH, "paint")
        for x in np.linspace(2.544, 5.887, 28):
            self.box(x, -0.017, -0.113, 0.065, 0.058, 2.125, (117, 99, 78), "paint")
        self.box(4.213, 1.102, 0.059, 3.532, 0.111, 0.17, BROWN, "paint")
        # The high fence follows the party line. Leave the narrow strip open.
        for x in (0.091, 2.429, 4.181, 5.862):
            self.box(x, 2.354, -0.277, 0.116, 0.131, 2.066, (120, 110, 81), "paint")
        self.box(2.965, 2.323, -0.276, 5.914, 0.082, 1.947, (126, 112, 87), "paint")
        for z in (0.24, 1.51):
            self.box(2.971, 2.254, z, 5.786, 0.091, 0.082, (117, 101, 79), "paint")


def build(m, key):
    site = Garden(rows()[key], REGISTER[key])
    site.pair()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
