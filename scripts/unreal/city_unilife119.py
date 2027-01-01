"""119 High Street. Main range on ODN levels, survey base predates the building."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import Row
from city_marine import paved
from city_orchardlane import EARTH, INK, PALE, SLATE
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/unilife119.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
SAND = (199, 175, 128)
ASH = (155, 156, 152)
DARK = (74, 69, 63)
RED = (161, 74, 44)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


# The extant 123-124 High Street study prevents a defensible reconstruction of
# the detached three-storey annex. Only the confirmed main range is included.
FFL = (10.667, 13.442, 16.217, 18.992)
STONE = (209, 202, 189)
BRICK = (156, 72, 47)
TOP = (72, 70, 65)
DULL = (130, 112, 97)


class University(Row):
    def __init__(self, row, spec):
        super().__init__(row, spec)
        self.z = 0
        self.angles[1] = (0, 0, 0)
        self.outline = np.array(spec["wing"])
        self.plan = sh.Polygon(self.outline)

    def side(self, j):
        a, b = self.outline[j : j + 2]
        v = b - a
        self.angles.append((math.atan2(v[1], v[0]), *a))
        return np.linalg.norm(v)

    def stacks(self, j, count, base, brick, *, glass=False, project=False):
        w = self.side(j)
        pitch = w / count
        for i in range(count):
            x = (i + 0.5) * pitch
            col = BRICK if brick else STONE
            depth = 0.165 if project and i in (4, 5, 8, 11) else 0.052
            if project and i in (4, 5, 8, 11):
                self.box(x, -0.14, 8.327, pitch - 0.067, 0.328, 13.29, DULL, "brick")
                depth = 0.337
            self.panel(
                x,
                depth,
                base,
                pitch - 0.039,
                21.64 - base,
                col,
                "brick" if brick else "paint",
            )
            for z in FFL:
                self.panel(
                    x,
                    depth + 0.042,
                    z + 0.013,
                    pitch - 0.491,
                    2.542,
                    EARTH if brick else (168, 165, 160),
                )
                self.panel(
                    x,
                    depth + 0.055,
                    z + 0.074,
                    pitch - 0.659,
                    2.426,
                    col,
                    "brick" if brick else "paint",
                )
                self.light(
                    x, z + 0.537, min(1.667, pitch - 0.771), 1.858, depth + 0.081, INK
                )
                self.panel(
                    x, depth + 0.104, z + 0.181, min(1.666, pitch - 0.771), 0.298, TOP
                )
            if glass:
                self.panel(x, depth + 0.112, 6.014, pitch - 0.022, 4.511, PALE, "stone")
                self.light(x, 6.331, pitch - 0.534, 3.376, depth + 0.162, INK, 3)
                self.panel(x, depth + 0.209, 9.711, pitch - 0.47, 0.209, INK)
            else:
                self.light(
                    x,
                    base + 0.373,
                    min(1.478, pitch - 0.633),
                    min(2.095, 9.737 - base),
                    depth + 0.136,
                    INK,
                )
        self.box(w / 2, -0.121, 21.563, w, 0.323, 0.192, INK, "paint")
        self.angles.pop()

    def high(self):
        north = self.n == "2201"
        colour = BRICK if north else STONE
        prism(
            self,
            self.plan,
            4.374,
            21.767,
            colour,
            "brick" if north else "paint",
            roof=(125, 125, 111),
        )
        # Recessed upper storey stops short of the street edge. Keep the public
        # entrance recess below the planting terrace and the separate roof bands.
        set_back = self.plan.intersection(
            sh.Polygon([(-1000, 377), (-951.15, 370), (-948.91, 404), (-1000, 414)])
        )
        prism(self, set_back, 21.656, 24.573, TOP, roof=(103, 108, 109))
        for a, b in pairwise(sh.orient_polygons(set_back).exterior.coords):
            dx, dy = np.subtract(b, a)
            length = math.hypot(dx, dy)
            if length < 3:
                continue
            self.angles.append((math.atan2(dy, dx), *a))
            n = max(1, round(length / 3.118))
            for x in (np.arange(n) + 0.5) * length / n:
                self.light(x, 22.328, 1.374, 1.634, 0.043, INK)
            self.angles.pop()
        self.stacks(0 if north else 5, 4 if north else 3, 6.35, north, glass=True)
        self.stacks(3 if north else 2, 12, 7.431, north)
        if not north:
            w = self.side(7)
            self.panel(w / 2, 0.09, 6.004, w, 15.751, INK)
            self.light(w / 2, 6.351, 2.254, 3.448, 0.139, SLATE, 3)
            self.box(w / 2, -0.892, 10.063, w + 0.193, 1.961, 0.227, EARTH, "paint")
            for i, c in enumerate([(98, 110, 190), (45, 153, 166), (159, 66, 74)]):
                self.box(
                    w / 2 - 0.426 + i * 0.335,
                    -1.632,
                    10.236,
                    0.303,
                    0.342,
                    0.931 - i * 0.189,
                    c,
                    "paint",
                )
            self.angles.pop()
        for y in (0.92, 2.27):
            a, b = self.outline[3:5] if north else self.outline[2:4]
            step = (b - a) / 13
            for i in range(1, 12):
                x0, y0 = a + i * step
                self.box(
                    x0,
                    y0 + (-y if north else y),
                    24.587,
                    2.469,
                    1.177,
                    0.139,
                    (63, 70, 78),
                    "glass",
                )

    def castle(self):
        prism(self, self.plan, 5.587, 21.761, STONE, roof=(119, 123, 114))
        pent = self.plan.buffer(-3.012, join_style="mitre")
        prism(self, pent, 21.681, 24.581, SLATE, roof=(90, 96, 99))
        self.stacks(0, 14, 8.197, False, project=True)
        for j in (1, 7):
            self.stacks(j, 6, 8.23, False)
        for j in (2, 6):
            self.stacks(j, 2 if j == 2 else 4, 7.861, True)
        # Only cover the obsolete internal vehicle loop; realigned Castle Way
        # remains separate. All paving follows the street terrain triangulation.
        m = Site(0, 0, 0)
        for ring, colour in [
            (
                [
                    (-1006.02, 420.09),
                    (-994.452, 403.967),
                    (-979.656, 401.684),
                    (-977.917, 421.967),
                    (-994.84, 422.76),
                ],
                (148, 144, 133),
            ),
            (
                [
                    (-999.2, 382.866),
                    (-981.774, 380.583),
                    (-980.558, 387.174),
                    (-998.092, 390.663),
                ],
                (150, 146, 130),
            ),
        ]:
            paved(m, sh.Polygon(ring), colour, 0.093)
        self.parts["plain"].extend(m.parts["plain"])

    def frontage(self):
        if self.n == "2214":
            self.castle()
        else:
            self.high()


def build(m, key):
    site = University(rows()[key], REGISTER[key])
    site.frontage()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
