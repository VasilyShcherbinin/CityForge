"""Canal House on Canal Walk. Horizontal metres from OSM point 6, vertical ODN.

The 2022 Birch Architects front and the completed AWA photograph supersede
the 2019 front. FFLs and slab levels are from SCC 22/00733/DIS doc 1720005.
"""

import json
import math
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_orchardlane import Facade
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/canalwalk.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
FFL = (5.640, 8.640, 11.565, 14.490, 17.415)
LAVA = (184, 174, 161)
ALLOY = (107, 106, 100)
FRAME = (45, 48, 49)
DARK = (60, 64, 65)
BRICK = (138, 72, 51)


class CanalHouse(Facade):
    def __init__(self, r, info):
        super().__init__(r, info)
        a, b = self.edges[6]
        u = b - a
        self.angles[1] = (math.atan2(u[1], u[0]), *a)
        u = u / np.linalg.norm(u)
        self.z = 0
        self.plan = sh.Polygon(
            (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T
        )
        # Small margins record the ground where the OSM outline includes
        # uncovered strips. Back of the Walls and Elias lie outside this plan.
        prism(self, self.plan, 4.26, 5.31, (130, 131, 128))
        main = self.plan.intersection(sh.box(1.26, 1.61, 22.5, 13.21))
        main = main - sh.box(1, 10.98, 2.21, 14)
        prism(self, main, 4.81, 17.415, LAVA, "brick", roof=ALLOY)
        self.box(11.425, 13.776, 4.78, 6.98, 1.155, 12.57, LAVA, "brick")
        self.box(10.173, 6.761, 17.412, 13.46, 8.821, 2.733, ALLOY, "paint")
        self.box(10.152, 6.681, 19.953, 14.41, 10.001, 0.237, DARK, "paint")
        self.box(17.98, 10.89, 17.388, 2.627, 2.249, 3.165, LAVA, "brick")
        self.box(11.476, 12.311, 17.372, 2.213, 1.28, 3.221, DARK, "paint")
        self.front()
        self.returns()
        self.street()

    def unit(self, x, y, z, w, h, n=2, opens=True):
        self.panel(x, -y + 0.032, z, w, h, FRAME)
        tint = self.rng.uniform(0.67, 1.197)
        self.panel(
            x,
            -y + 0.05,
            z + 0.059,
            w - 0.11,
            h - 0.12,
            np.array([88, 97, 98]) * tint,
            "glass",
        )
        for i in range(1, n):
            self.panel(x + (i / n - 0.5) * w, -y + 0.061, z, 0.064, h, FRAME)
        if opens:
            self.panel(x, -y + 0.069, z + h * 0.288, w, 0.061, FRAME)

    def guard(self, x, y, z, w):
        self.box(x, y, z, w, 0.059, 1.057, (133, 152, 159), "glass")
        self.box(x, y, z + 1.036, w, 0.072, 0.051, (144, 146, 146), "paint")
        for t in np.linspace(x - w / 2, x + w / 2, round(w / 1.184) + 1):
            self.panel(t, -y + 0.046, z, 0.023, 1.046, FRAME)

    def balcony(self, x, y, z, blind=False):
        self.box(x, y + 0.51, z - 0.163, 2.456, 1.192, 0.239, DARK, "paint")
        self.box(x - 1.202, y + 0.556, z - 0.109, 0.106, 1.071, 1.211, DARK, "paint")
        if blind:
            self.box(x, y, z, 2.427, 0.071, 1.157, ALLOY, "paint")
        else:
            self.guard(x, y, z + 0.048, 2.411)

    def front(self):
        # The two paired upper bays project beyond the glazing line.
        for x, y, w, z in (
            (9.319, 0.727, 7.441, 11.374),
            (17.292, 0.721, 3.844, 8.471),
        ):
            self.box(x, (y + 1.756) * 0.5, z, w, 1.756 - y, 17.322 - z, LAVA, "brick")
            self.box(x, 1.117, 17.306, w + 0.065, 0.878, 0.096, DARK, "paint")
        self.box(1.581, 1.43, 8.451, 0.659, 0.39, 2.914, DARK, "paint")
        self.box(10.23, 1.567, 8.464, 17.762, 0.126, 2.852, DARK, "paint")
        self.box(4.933, 1.354, 11.377, 7.319, 0.675, 6.41, LAVA, "brick")
        for i, z in enumerate(FFL[1:4], 1):
            if i == 1:
                self.unit(8.949, 1.456, z + 0.081, 7.421, 2.43, 7)
                self.unit(1.997, 1.456, z + 0.081, 1.442, 2.43, 2)
            else:
                for x in (7.213, 11.04):
                    self.unit(x, 0.723, z + 0.467, 1.732, 1.771)
            self.unit(17.169, 0.717, z + 0.467, 1.734, 1.771)
            for x, y in (
                (4.18, 1.415 if i == 1 else 1.011),
                (14.232, 1.427),
                (20.439, 1.618),
            ):
                if x > 12:
                    self.box(x, 1.516, z - 0.08, 2.326, 0.339, 2.922, ALLOY, "paint")
                self.unit(x, min(y, 1.311), z + 0.067, 2.185, 2.206, 2, False)
                self.balcony(x, min(y, 1.313) - 0.938, z, x == 14.232 and i == 1)
        for x, w, n in (
            (3.046, 3.423, 3),
            (6.327, 0.566, 1),
            (8.226, 1.153, 1),
            (10.528, 1.761, 2),
            (14.225, 1.897, 2),
            (16.332, 0.953, 1),
        ):
            self.unit(x, 1.597, 5.593, w, 2.412, n, x < 13)
        self.panel(19.412, -1.497, 5.413, 4.782, 2.781, FRAME)
        for z in np.arange(5.533, 8.139, 0.091):
            self.panel(19.418, -1.454, z, 4.628, 0.044, DARK)
        for x in (18.887, 20.382):
            self.panel(x, -1.418, 5.444, 0.053, 2.714, FRAME)
        self.guard(13.211, 0.872, 17.431, 11.068)
        for x, w, n in (
            (5.502, 3.054, 3),
            (10.047, 1.364, 1),
            (12.831, 0.907, 1),
            (15.439, 1.637, 2),
        ):
            self.unit(x, 2.341, 17.484, w, 1.976, n, False)

    def returns(self):
        self.angles.append((-math.pi / 2, 1.26, 9.742))
        self.panel(3.804, 0.042, 8.406, 8.382, 2.945, DARK)
        self.unit(4.973, -0.073, 8.701, 6.287, 2.443, 6)
        self.unit(6.168, -0.044, 5.588, 3.877, 2.617, 4)
        for z in FFL[1:4]:
            self.unit(0.243, -0.065, z + 0.074, 2.691, 2.356, 2, False)
            self.balcony(0.243, -0.846, z)
            self.unit(2.153, -0.084, z + 0.102, 1.074, 2.314, 1)
        for z in FFL[2:4]:
            self.unit(4.221, -0.045, z + 1.633, 0.93, 0.611, 1, False)
        self.angles.pop()
        self.angles.append((math.pi, 14.844, 14.353))
        for z in FFL[:4]:
            self.unit(1.535, 0, z + 0.847, 0.873, 1.03, 1, False)
            self.unit(6.033, 0, z + 0.872, 0.578, 0.977, 1, False)
            self.unit(9.679, 1.143, z + 0.872, 0.578, 0.977, 1, False)
        self.angles.pop()

    def street(self):
        self.box(7.27, -0.209, 4.712, 12.344, 0.224, 1.204, BRICK, "brick")
        self.box(7.27, -0.209, 5.904, 12.381, 0.251, 0.092, BRICK, "brick")
        for z in (5.979, 6.569):
            self.box(7.27, -0.209, z, 12.311, 0.046, 0.036, FRAME, "paint")
        for x in np.arange(1.131, 13.44, 0.157):
            self.panel(x, 0.237, 5.978, 0.027, 0.617, FRAME)
        self.box(0.297, -0.209, 4.564, 1.59, 0.319, 3.053, BRICK, "brick")
        self.pole(9.32, -0.812, 0.059, 4.511, 11.431, FRAME, 10)
        self.box(9.32, -1.029, 11.389, 0.24, 0.631, 0.136, DARK, "paint")
        self.box(9.32, -1.142, 11.372, 0.217, 0.334, 0.037, (218, 216, 193), "paint")


def build(m, key):
    data = json.loads(REPORT.read_bytes())
    r = next(r for r in data["extension"] + data["buildings"] if r["id"] == key)
    site = CanalHouse(r, REGISTER[key])
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
