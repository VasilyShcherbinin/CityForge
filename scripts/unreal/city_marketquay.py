"""Town Quay, Mayflower Park and Market Place. Surveyed heights above v2 datum, local to each selected frontage."""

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
from city_orchardlane import EARTH, INK, PALE, SLATE, WHITE
from precinct_north import logo
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/marketquay.json").read_bytes())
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


GLAZE = (80, 92, 96)

TERRA = (183, 102, 68)
BUFF = (192, 164, 118)
CREAM = (221, 207, 178)
GOLD = (168, 136, 69)

BLUE = (59, 102, 139)
METAL = (125, 133, 139)
BROWN = (139, 105, 79)
MINT = (141, 169, 137)


class Quay(Row):
    def lintel(self, x, z, w, d, h):
        for a, b in pairwise(np.linspace(0, math.pi, 13)):

            def pt(t, edge):
                return (
                    x + (w * 0.5 + edge) * math.cos(t),
                    -d,
                    z + (h + edge) * math.sin(t),
                )

            self.poly([pt(a, 0), pt(a, 0.067), pt(b, 0.067), pt(b, 0)], WHITE, "paint")
            self.poly([(x, -d, z), pt(a, 0), pt(b, 0)], GLAZE, "glass")

    def brace(self, x, z, w, d):
        for a, b, t, r in [
            (0, 0, -2.728, 0.036),
            (-w, w, -2.593, -2.593),
            (-0.47 * w, 0, -1.219, -2.528),
            (0.47 * w, 0, -1.219, -2.528),
            (-w, 0, -2.565, 0),
            (0, w, 0, -2.566),
        ]:
            v = np.array([b - a, r - t])
            s, u = 0.058 * np.array([-v[1], v[0]]) / np.linalg.norm(v)
            self.poly(
                [
                    (x + a + s, -d, z + t + u),
                    (x + a - s, -d, z + t - u),
                    (x + b - s, -d, z + r - u),
                    (x + b + s, -d, z + r + u),
                ],
                WHITE,
                "paint",
            )

    def office_bay(self, x, arched=False, d=0.071, w=2.612):
        self.lintel(x, 2.812, w, d + 0.033, 0.394)
        self.light(x, 0.163, w, 2.632, d, WHITE, 1)
        self.panel(x, d + 0.041, 0.034, w, 0.592, WHITE)
        self.panel(x, d + 0.057, 1.372, w, 0.109, WHITE)
        for z in (4.321, 7.878, 11.528):
            h = 1.712 if z > 10 and arched else 1.977
            self.light(x, z, w, h, d, WHITE, 3)
            self.panel(x, d + 0.048, z - 0.53, w, 0.532, WHITE)
            if z > 10 and arched:
                self.lintel(x, z + h, w, d + 0.017, 0.448)
                self.panel(x, d + 0.039, z + h - 0.012, 0.054, 0.453, WHITE)

    def courses(self, w, d=0.047):
        for z in (0.161, 1.597, 2.786, 4.277, 7.719, 11.374):
            self.panel(w * 0.5, d, z, w, 0.116, SLATE)
        self.panel(w * 0.5, d, 14.124, w, 0.163, WHITE)

    def waterside(self):
        p = self.plan
        prism(self, p, -0.986, 4.834, (163, 131, 85), "brick")
        # Three transversal ridges meeting the principal north-south ridge.
        a = p.intersection(sh.box(-1, -1, 23.64, 7.882))
        b = p.intersection(sh.box(-1, 7.882, 23.64, 15.185))
        c = p.intersection(sh.box(7.067, 15.185, 23.64, 22.694))
        for area, y in ((a, 3.994), (b, 11.742), (c, 18.929)):
            prism(self, area, 4.833, 17.173, RED, "brick", axis=1, ridge=y, rise=0.8)
        prism(
            self,
            p.intersection(sh.box(7.061, -1, 23.63, 22.624)),
            4.832,
            18.562,
            RED,
            "brick",
            ridge=15.537,
            rise=0.515,
        )
        prism(
            self, (p - a - b - c), 4.831, 15.143, RED, "brick", ridge=15.574, rise=0.502
        )
        # Southern marina side, two double bays and the white stair reveal.
        self.courses(23.505, 0.087)
        for x in (2.02, 5.348, 9.579, 12.949, 20.688):
            self.office_bay(x, x > 7, 0.139)
        self.box(16.969, -0.175, 3.418, 1.628, 0.513, 11.67, WHITE, "paint")
        for z in (4.26, 7.81, 11.426):
            self.light(16.977, z, 1.491, 2.104, 0.462, WHITE, 1)
        self.light(16.944, 0.117, 1.322, 2.523, 0.131, WHITE, 1)
        for x in (0.216, 7.472, 23.364):
            self.pole(x, -0.214, 0.079, -0.422, 14.396, BLUE, 8)
        # West-facing car park side with white tie rods, yellow courses and blue pipes.
        self.angles.append((-math.pi / 2, 0, 15.192))
        self.courses(15.17)
        for x in (2.047, 5.545, 9.653, 13.12):
            self.office_bay(x, True)
        for x in (3.457, 11.193):
            self.brace(x, 17.028, 3.565, 0.137)
        for x in (0.113, 7.246, 15.048):
            self.pole(x, -0.198, 0.081, -0.262, 14.347, BLUE, 8)
        for x in (7.419, 10.736, 13.945):
            self.lathe(
                x,
                -1.037,
                [
                    (0.127, -0.401),
                    (0.114, 0.691),
                    (0.139, 0.743),
                    (0.078, 0.883),
                    (0.011, 0.918),
                ],
                BLUE,
                10,
            )
            self.pole(x, -1.037, 0.121, 0.483, 0.542, GOLD, 10)
        self.angles.pop()
        # East side is recognisable by three portholes above a metal service door.
        self.angles.append((math.pi / 2, 23.552, 0.023))
        self.courses(22.584, 0.071)
        for x in (5.93, 9.908, 13.141, 17.121, 20.768):
            self.office_bay(x, x > 8, 0.114)
        for x in (11.742, 18.929):
            self.brace(x, 17.036, 3.633, 0.143)
        for z in (5.292, 8.879, 12.411):
            self.ring(2.869, -0.174, z, 0.063, 0.896, SLATE, 28)
            self.ring(2.869, -0.196, z, 0.563, 0.656, WHITE, 28)
            self.panel(2.869, 0.207, z - 0.047, 1.209, 0.071, WHITE)
        self.panel(2.856, 0.128, -0.157, 2.141, 3.017, (152, 143, 127))
        for z in np.arange(0.24, 2.81, 0.147):
            self.panel(2.85, 0.144, z, 2.124, 0.041, ASH)
        for x in (4.066, 15.183, 22.544):
            self.pole(x, -0.216, 0.084, -0.228, 14.39, BLUE, 8)
        for z in (4.298, 7.861):
            self.light(25.108, z, 2.14, 1.839, 0.178, PALE, 3)
        self.angles.pop()
        # Entrance faces into the re-entrant corner.
        self.angles.append((-math.pi / 2, 7, 27.689))
        for x in (1.959, 5.201, 8.813):
            for z in (4.274, 7.837):
                self.light(x, z, 2.493, 1.997, 0.133, WHITE, 3)
        self.light(9.893, 0.092, 3.883, 2.823, 0.111, INK, 3)
        self.box(9.754, -1.38, 3.151, 5.021, 3.124, 0.864, SLATE, "paint")
        for x in (7.785, 11.048):
            self.pole(x, -2.369, 0.211, -0.46, 3.187, INK, 10)
        logo(self, "WATERSIDE PLACE", 9.751, 2.951, 3.45, 3.824, 0.307, WHITE, None)
        self.angles.pop()
        self.angles.append((math.pi, 23.539, 27.664))
        for x in (2.204, 5.547, 10.903, 14.111):
            for z in (0.853, 4.264, 7.836):
                self.light(x, z, 2.166, 1.972, 0.162, WHITE, 3)
        self.angles.pop()

    def kiosk(self):
        # Only the smaller footprint is enclosed. A broad canopy extends to the play area.
        p = sh.box(3.06, 1.53, 9.16, 6.193)
        prism(self, p, -0.661, 2.734, (164, 135, 104), "brick")
        self.box(5.17, 3.769, 2.677, 8.568, 4.959, 0.264, (111, 109, 99), "paint")
        self.panel(6.078, -1.466, 2.239, 5.776, 0.273, SLATE)
        self.box(5.17, 3.769, 2.923, 8.769, 5.037, 0.177, SLATE, "paint")
        self.light(6.116, 0.765, 3.983, 1.411, -1.484, PALE, 3)
        self.box(6.136, 1.327, 0.81, 4.292, 0.501, 0.129, PALE, "paint")
        for x in (1.223, 2.883):
            self.pole(x, 1.528, 0.077, -0.358, 2.78, ASH, 8)
            self.pole(x, 6.056, 0.077, -0.367, 2.78, ASH, 8)
        self.angles.append((-math.pi / 2, 3.061, 6.194))
        self.light(2.369, 0.897, 3.337, 1.344, 0.055, INK, 2)
        self.box(2.371, -0.187, 0.839, 3.706, 0.531, 0.126, PALE, "paint")
        self.angles.pop()
        self.angles.append((math.pi / 2, 9.163, 1.53))
        self.light(1.228, 0.083, 1.154, 2.091, 0.05, INK, 1)
        self.angles.pop()

    def southern(self):
        # The deck face continues across the old building boundary between plots.
        for z in (1.676, 7.456, 13.236):
            self.box(
                self.w * 0.5,
                1.368,
                z - 0.182,
                self.w - 0.158,
                2.298,
                0.221,
                PALE,
                "paint",
            )
            self.box(
                self.w * 0.5, 0.231, z, self.w - 0.184, 0.109, 1.027, MINT, "paint"
            )
            self.box(
                self.w * 0.5,
                0.23,
                z + 1.003,
                self.w - 0.207,
                0.067,
                0.062,
                SLATE,
                "paint",
            )
        for x in np.linspace(0.405, self.w - 0.452, 5):
            self.pole(x, 0.336, 0.098, -1.72, 14.399, ASH, 8)
        for i in range(4):
            x = self.w * (i + 0.5) / 4
            for j, z in enumerate((-1.196, 1.691, 4.579, 7.465, 10.352, 13.24)):
                self.light(x, z, 2.124 if j % 2 else 1.557, 2.124, -2.414, INK, 2)

    def market(self):
        p = self.plan
        if self.n == "2128":
            body = p.intersection(sh.box(-1, 2.467, 19, 11))
            prism(self, body, -2.547, 16.195, BROWN, "brick", roof=ASH)
            self.southern()
            self.angles.append((-math.pi / 2, -0.053, 7.273))
            for z in (2.363, 5.253, 8.143, 11.033, 13.923):
                self.light(2.071, z, 0.994, 1.912, 0.142, INK)
            self.angles.pop()
        elif self.n == "2136":
            body = p - sh.box(11.469, 10.772, 29, 17)
            # Brick base and pale setback at the eastern street end.
            prism(self, body, -2.507, 9.756, (161, 130, 96), "brick")
            prism(
                self, body - sh.box(-2, 10.568, 6.548, 16), 9.75, 10.223, BROWN, "brick"
            )
            top = body.intersection(sh.box(1.117, 2.364, 28, 14)).difference(
                sh.box(0, 10.243, 5.564, 15)
            )
            prism(self, top, 10.19, 16.112, WHITE, roof=ASH)
            # The main arrival elevation faces east.
            self.angles.append((-math.pi / 2, -0.006, 13.224))
            for t in (4.89, 9.804):
                self.panel(t, 0.16, 3.019, 4.044, 5.391, SLATE)
                for z in (3.096, 5.873):
                    self.light(t, z, 2.684, 2.382, 0.187, INK, 3)
                    self.box(t, -0.43, z - 0.071, 4.11, 0.857, 0.135, PALE, "paint")
                    self.panel(t, 0.893, z, 4.039, 1.073, GLAZE, "glass")
                    for j in np.arange(-1.95, 2, 0.496):
                        self.panel(t + j, 0.916, z, 0.034, 1.109, ASH)
                    self.box(t, -0.913, z + 1.052, 4.071, 0.046, 0.057, INK, "paint")
                self.light(t, 0.085, 2.084, 2.631, 0.114, INK)
            for x in (4.737, 7.661):
                for z in (10.947, 13.76):
                    self.light(x, z, 1.045, 1.992, -1.043, INK)
            self.box(10.668, -0.622, -0.428, 3.645, 0.605, 0.904, ASH, "stone")
            self.hedge(10.671, 3.558, 0.621)
            self.angles.pop()
            for x in (
                2.318,
                5.106,
                8.186,
                11.397,
                14.612,
                17.732,
                20.844,
                23.979,
                26.025,
            ):
                for z in (0.11, 2.97, 5.85):
                    self.light(
                        x, z + 0.159, 1.238 if x < 7 else 1.903, 2.214, 0.133, INK, 2
                    )
                for z in (10.962, 13.79):
                    self.light(x, z, 1.029, 1.976, -2.303, INK)
            self.angles.append((math.pi, 27.308, 13.219))
            for x in (1.547, 5.304, 9.053, 12.719):
                for z in (-1.166, 1.728, 4.624, 7.489, 10.348, 13.204):
                    self.light(x, z, 1.863, 2.193, -2.362, INK)
            for z in (1.728, 7.489, 13.204):
                self.box(7.814, 1.441, z - 0.155, 15.463, 2.181, 0.221, PALE, "paint")
                self.box(7.814, 0.347, z, 15.462, 0.093, 1.004, MINT, "paint")
                self.box(7.814, 0.337, z + 1.038, 15.477, 0.049, 0.05, SLATE, "paint")
            for x in (0.351, 4.138, 7.934, 11.781, 15.423):
                self.pole(x, 0.376, 0.085, -1.634, 14.337, ASH, 8)
            for x in (17.573, 20.396, 23.041):
                for z in (1.715, 4.598, 7.493, 10.337, 13.287):
                    self.light(x, z, 1.476, 1.935, 0.106, INK, 2)
            self.angles.pop()
        elif self.n == "2150":
            # Historical polygons cut through a continuous terrace. Keep the top ledges level in ODN.
            rear = p.intersection(sh.box(20.083, -1, 30, 12))
            lower = p.intersection(sh.box(10.29, -1, 20.083, 12))
            part = p.intersection(sh.box(10.29, 3.24, 15.849, 12))
            prism(self, rear, -0.833, 5.461, EARTH, "brick")
            prism(self, lower, -0.87, 10.288, BROWN, "brick")
            prism(self, p - lower - rear, -0.776, 16.548, BROWN, "brick", roof=ASH)
            prism(self, part, 10.27, 16.538, WHITE, roof=ASH)
            for x in (1.63, 4.993, 8.061):
                for z in (0.543, 3.491, 6.443, 9.363, 12.286):
                    self.light(x, z, 1.872, 2.237, 0.086, INK, 2)
                    self.box(x, -0.048, z - 0.071, 2.186, 0.26, 0.096, BUFF, "stone")
            for x in (11.876, 15.205, 18.517):
                for z in (0.414, 3.408, 6.423):
                    self.light(x, z, 1.584, 2.113, 0.102, INK)
            for z in (10.939, 13.818):
                self.light(12.508, z, 1.604, 2.091, -3.166, INK)
            self.panel(23.369, 0.071, -0.039, 3.28, 3.094, DARK)
            for z in np.arange(0.143, 3.022, 0.204):
                self.panel(23.369, 0.089, z, 3.061, 0.158, ASH)
            self.pole(19.937, -0.164, 0.074, -0.422, 10.212, INK, 8)
        elif self.n == "2134":
            prism(
                self, p, -0.811, 9.208, EARTH, "brick", axis=1, ridge=4.348, rise=0.247
            )
            for x in (0.809, 3.825, 7.399, 10.124, 13.373):
                for z in (3.36, 5.891):
                    self.light(x, z, 1.322, 1.486, 0.113, PALE)
            self.panel(4.573, 0.094, -0.183, 2.861, 2.667, SLATE)
            self.light(11.831, 0.08, 1.151, 2.297, 0.101, INK)
            self.pole(0.072, -0.163, 0.064, -0.363, 7.973, SLATE)
            self.box(self.w * 0.5, -0.103, 7.957, self.w, 0.289, 0.183, INK, "paint")
        elif self.n == "2224":
            prism(
                self,
                p,
                -0.972,
                7.612,
                EARTH,
                "brick",
                ridge=4.337,
                rise=0.601,
                roof=(112, 93, 74),
            )
            for a, b in ((-0.273, 4.337), (4.337, 10.062)):
                self.beam(
                    a,
                    b,
                    7.587 - abs(a - 4.337) * 0.601,
                    7.587 - abs(b - 4.337) * 0.601,
                    0.162,
                    0.124,
                )
            self.box(7.682, -0.391, 2.421, 1.922, 0.888, 0.163, SLATE, "paint")
            self.light(2.583, 3.433, 1.291, 1.061, 0.064, PALE)
            self.light(5.678, 3.443, 1.249, 1.063, 0.063, PALE)
            self.panel(7.643, 0.087, -0.042, 1.462, 2.222, SLATE)
            self.panel(2.659, 0.085, 0.877, 2.431, 0.936, INK)
            for x in (0.168, 9.86):
                self.pole(x, -0.179, 0.077, -0.346, 4.221, SLATE, 8)
        elif self.n == "2272":
            shell = p.intersection(sh.box(3.164, -1, 15, 8))
            prism(self, shell, -0.896, 6.339, EARTH, "brick")
            self.box(5.397, -0.051, 6.137, 4.527, 0.186, 0.247, ASH, "paint")
            self.light(4.441, 3.671, 1.263, 1.476, 0.091, PALE)
            self.panel(6.279, 0.093, -0.158, 1.314, 2.492, SLATE)
            self.pole(3.291, -0.132, 0.059, -0.235, 6.305, INK, 8)
            self.angles.append((0.691, 7.693, 0.018))
            self.light(2.796, 3.687, 1.417, 1.468, 0.132, PALE)
            self.angles.pop()


def build(m, key):
    info = REGISTER[key]
    r = rows()[key]
    site = Quay(r, info)
    if site.n == "1205":
        site.waterside()
    elif site.n == "1654":
        site.kiosk()
    elif site.n != "1702":
        site.market()
    if "solid_ring" in info and site.n != "2150":
        delta = sh.Polygon(r["outline"][0]).difference(sh.Polygon(info["solid_ring"]))
        ground = Site(0, 0, 0)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(delta)):
            if tri.area > 0.004:
                paved(ground, tri, (145, 143, 132), 0.047)
        m.parts["plain"].extend(ground.parts["plain"])
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
