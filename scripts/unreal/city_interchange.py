"""The two small buildings south of the Itchen toll plaza, Woolston. Heights relative to v2 ground."""

import json
from functools import cache
from itertools import pairwise
from math import pi
from pathlib import Path

import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import DARKGREY, FRAME, IVORY, SLATE, WHITE
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/interchange.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RED = (137, 65, 46)
PALE = (166, 157, 133)
GREY = (154, 145, 129)
LIME = (189, 181, 157)
DARK = (52, 48, 43)
PINE = (41, 98, 69)
BLUE = (41, 93, 146)
IRON = (40, 43, 49)
GLASS = (86, 88, 87)
NAVY = (46, 57, 75)
ZINC = (92, 115, 138)


class Plot(Base):
    def stop(self, x, y):
        # Slim shelter beyond the west face, planted in the paved margin.
        z = self.surface(x, y)
        self.angles.append((-pi / 2 if self.number == "1867" else pi, x, y))
        for a in (-1.366, 1.362):
            self.box(a, 0.449, z - 0.779, 0.063, 0.073, 3.155, IRON, "paint")
            self.box(a, -0.379, z - 0.835, 0.068, 0.071, 3.208, IRON, "paint")
            self.box(a, 0.014, z + 0.479, 0.03, 0.782, 1.57, (124, 145, 148), "glass")
        self.box(0, 0.432, z + 0.51, 2.68, 0.026, 1.649, (128, 151, 154), "glass")
        for level in (0.466, 2.218):
            self.box(0, 0.443, z + level, 2.788, 0.087, 0.084, DARKGREY, "paint")
        self.box(0, 0.016, z + 2.272, 3.123, 1.211, 0.164, IVORY, "paint")
        self.box(0, 0.015, z + 2.433, 3.062, 1.169, 0.054, WHITE, "paint")
        self.box(0.724, 0.402, z + 0.852, 0.694, 0.042, 1.071, RED, "paint")
        self.box(0.724, 0.369, z + 0.946, 0.563, 0.037, 0.831, WHITE, "paint")
        self.box(-0.479, 0.21, z + 0.573, 1.413, 0.272, 0.123, DARKGREY, "paint")
        self.angles.pop()

    def interchange(self):
        # Roof valleys are shared edges of the three hips. Each face meets
        # the next on the surveyed eave, with no full-height wall in between.
        cap = (69, 64, 62)
        a, b, c, d, e, f, g, h = [(x, y, 2.914) for x, y in self.q[:-1]]
        i, j, k, l = (
            (-0.172, 4.739, 5.736),
            (-0.164, 7.381, 5.768),
            (-7.115, 7.341, 5.703),
            (-7.123, 12.239, 4.729),
        )
        faces = [
            (a, b, i),
            (b, c, j, i),
            (c, d, k, j),
            (d, e, l, k),
            (e, f, l),
            (f, g, k, l),
            (g, h, j, k),
            (h, a, i, j),
        ]
        for p in faces:
            self.poly(p, cap, "tile")
        for p, r in (
            (a, i),
            (b, i),
            (i, j),
            (j, c),
            (j, k),
            (k, d),
            (k, l),
            (k, g),
            (l, f),
            (l, e),
            (h, j),
        ):
            beam(self, p, r, 0.061, DARKGREY, 6)
        for p, r in pairwise([a, b, c, d, e, f, g, h, a]):
            beam(self, p, r, 0.091, DARK, 6)
        walls = self.shape.buffer(-0.801, join_style="mitre")
        prism(self, walls, -1.849, 2.923, RED, "brick", roof=None)
        self.angles.append((0, 0, 0.801))
        for x in (-3.683, 3.691):
            self.pipe(x, -0.136, 2.813)
        self.door(-0.7, 1.277, 2.177, DARKGREY, double=True, boards=False)
        opening(self, 1.637, 0.077, 1.336, 1.577, 0.747, 2, 1, IRON)
        self.angles.pop()
        self.angles.append((-pi / 2, -10.119, 9.251))
        for x in (-4.571, -2.485, 2.167, 4.318):
            opening(self, x, 0.073, 1.163, 1.833, 1.04, 3, 1, DARKGREY)
        self.door(-0.074, 1.539, 2.148, NAVY, double=True, boards=False)
        for x in (-5.522, -3.615, -1.421, 1.135, 3.256, 5.409):
            self.box(x, -0.501, -1.426, 0.119, 0.122, 4.351, DARK, "paint")
        self.angles.pop()
        self.stop(-12.197, 10.411)
        self.bush(-10.691, 2.439, 0.63, 1.337)

    def flat(self):
        prism(self, self.shape, -1.636, 3.481, RED, "brick", roof=DARKGREY)
        head = self.shape.intersection(sh.box(0.689, 8.327, 7, 14))
        prism(self, head, 3.437, 4.608, PALE, "paint", roof=SLATE)
        for x, y, w, d in (
            (-0.77, 4.46, 0.897, 0.762),
            (0.462, 4.993, 0.892, 0.641),
            (1.741, 5.827, 0.993, 0.722),
            (-1.929, 8.991, 0.817, 0.472),
        ):
            self.box(x, y, 3.465, w, d, 0.311, (100, 100, 99), "paint")
            self.box(x, y, 3.76, w + 0.106, d + 0.096, 0.063, IVORY, "paint")
        self.run(4)
        self.box(-2.811, -0.074, 3.534, 5.792, 0.182, 0.696, (172, 161, 142), "paint")
        for x in (-4.879, -3.599, -2.383, -1.061):
            opening(self, x, 0.081, 1.255, 1.041, 1.358, 1, 1, FRAME)
        opening(self, 3.469, 0.094, 1.447, 1.358, 0.904, 1, 1, IRON)
        self.angles.pop()
        self.run(5)
        for x in (-4.631, -2.434, 0.113, 2.391):
            opening(self, x, 0.085, 1.113, 1.704, 1.554, 2, 1, IVORY)
        self.door(5.068, 0.893, 2.124, NAVY, boards=False)
        self.angles.pop()
        self.stop(-1.227, 15.631)

    def generate(self):
        if self.number == "1867":
            self.interchange()
        else:
            self.flat()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
