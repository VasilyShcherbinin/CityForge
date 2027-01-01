"""Carolyn Close, Woolston. Detached bungalows and a stepped run of semis.

Model the measured attached garages separately from the full-height houses.
The UPRN evidence and partial views for the infill garage are recorded in
the address study. Units are ENU metres above each v2 ground datum.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    CHARCOAL,
    COLOURS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    SLATE,
    WHITE,
)
from city_church import Plot as Church
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/carolyn.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


def frame(r, edge):
    p = np.asarray(r["outline"][0])
    a, b = p[edge : edge + 2]
    width = np.linalg.norm(b - a)
    origin = (a + b) * 0.5
    u = (b - a) / width
    if not sh.Polygon(p).exterior.is_ccw:
        u = -u
    v = np.array([-u[1], u[0]])
    return (p - origin) @ np.stack((u, v)).T, u, v, origin, width


MINT = (169, 197, 182)
YELLOW = (174, 134, 69)
IRON = (77, 78, 80)
RED = (147, 33, 31)
TILE = (111, 90, 74)


class Plot(Church):
    def __init__(self, r, s):
        self.n = n = s["plot"]
        self.number = n
        self.style = s["style"]
        self.wall = COLOURS[s["finish"][0]]
        self.door = YELLOW if s["finish"][1] == "yellow" else COLOURS[s["finish"][1]]
        self.frame = FRAME
        self.tile = SLATE
        self.q, self.u, self.v, self.origin, self.width = frame(r, s["edge"])
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.shape = sh.Polygon(self.q)
        self.base = self.surface(0, -0.277) + 0.126
        self.hand = -1 if n in ("2", "4", "6", "8") else 1
        self.high = float(r["height"])
        self.peak = self.pitch = 0
        if self.style == "bungalow":
            self.peak = {"1": 4.457, "15": 4.017, "12": 4.821}.get(n, 3.972)
            self.high = {
                "1": 4.716,
                "15": 4.854,
                "12": 5.167,
                "13": 4.774,
                "14": 4.692,
            }[n]
            self.pitch = 0.521 if n != "12" else 0.451
        if self.style in ("semi", "pair"):
            self.peak = 3.961 if n == "10-11" else 4.496
            self.high = {
                "2": 7.465,
                "3": 7.393,
                "4": 7.541,
                "5": 7.48,
                "6": 7.573,
                "7": 7.492,
                "8": 7.493,
                "9": 7.514,
                "10-11": 7.39,
            }[n]
            self.pitch = 0.538
        self.eave = self.high - self.pitch * self.peak

    def garage(self, x, y, width, hue, height):
        z = self.surface(x, y - 0.263) + 0.094
        h = max(1.668, height - z - 0.264)
        self.box(
            x, y - 0.048, z - 0.196, width - 0.127, 0.151, h + 0.226, IRON, "paint"
        )
        for i in range(11):
            self.box(
                x,
                y - 0.132,
                z + i * h / 11,
                width - 0.257,
                0.076,
                h / 11 - 0.009,
                hue,
                "paint",
            )
        self.box(
            x,
            y - 0.08,
            height - 0.176,
            width + 0.029,
            0.211,
            0.167,
            ASH,
            "stone",
        )
        self.box(x, y - 0.189, z + h * 0.394, 0.206, 0.058, 0.065, CHARCOAL, "paint")
        self.box(x, y - 0.25, z - 0.333, width - 0.066, 0.626, 0.343, ASH, "stone")

    def bend_garage(self):
        # No. 15 photograph. Recess the shutter behind masonry cheeks,
        # retain the OSM angle and the lower independent shed at the left.
        cover = self.width / 2
        jamb = 1.164
        prism(
            self,
            self.shape.difference(sh.box(-jamb, -1, jamb, 0.277)),
            -0.882,
            2.355,
            self.wall,
            "brick",
            roof=SLATE,
        )
        sill = self.surface(0, -0.19) + 0.065
        self.box(0, 0.142, sill - 0.267, jamb * 2, 0.498, 0.27, ASH, "stone")
        self.box(0, 0.227, sill, 2 * jamb, 0.135, 2.125, CHARCOAL, "paint")
        self.box(0, 0.029, 2.118, 2 * cover + 0.119, 0.283, 0.225, IRON, "stone")
        self.box(0, 0.101, 2.337, 2 * cover + 0.163, 0.471, 0.048, ASH, "stone")
        self.box(0, 0.019, 2.028, 2.466, 0.114, 0.088, FRAME, "paint")
        for side in (-1, 1):
            self.box(
                side * 1.129, 0.067, sill, 0.078, 0.113, 2.037 - sill, FRAME, "paint"
            )
        for i in range(10):
            height = (2.02 - sill) / 10
            self.box(
                0,
                0.132,
                sill + i * height,
                2.167,
                0.075,
                height - 0.011,
                (192, 143, 63),
                "paint",
            )
        self.box(0, 0.077, sill + 0.818, 0.172, 0.059, 0.095, CHARCOAL, "paint")
        self.box(0, 0.043, sill + 0.871, 0.213, 0.051, 0.038, DARK, "paint")

    def store(self):
        if self.n == "G1704":
            return self.bend_garage()
        prism(self, self.shape, -1.027, self.high, self.wall, "brick", roof=SLATE)
        if self.style == "double":
            for side in (-1, 1):
                self.garage(
                    side * self.width * 0.25,
                    0,
                    self.width * 0.476,
                    self.door,
                    self.high,
                )
        else:
            self.garage(0, 0, self.width - 0.147, self.door, self.high)
        if self.n == "G4131":
            # Both flank photographs resolve the red door to the left. Only
            # the white one has an OSM ring. Fit the red one inside the gap.
            x = -2.765
            self.box(x, 2.707, -0.834, 2.687, 5.395, 3.243, HEATH, "brick")
            self.garage(x, 0.012, 2.45, RED, 2.409)
            for i in range(3):
                for j in range(2):
                    self.box(
                        (i - 1) * 0.634,
                        -0.171,
                        0.52 + j * 0.826,
                        0.551,
                        0.056,
                        0.633,
                        IVORY,
                        "paint",
                    )

    def entrance(self, x, d, z):
        self.box(x, -d - 0.073, z - 0.01, 1.27, 0.194, 2.113, WHITE, "paint")
        self.box(x, -d - 0.177, z + 0.038, 0.913, 0.096, 1.964, self.door, "paint")
        for j in (-1, 1):
            self.box(
                x + j * 0.161,
                -d - 0.231,
                z + 0.934,
                0.188,
                0.047,
                0.875,
                (70, 82, 88),
                "glass",
            )
            self.box(
                x + j * 0.553,
                -d - 0.185,
                z + 0.129,
                0.105,
                0.042,
                1.817,
                (87, 93, 94),
                "glass",
            )
        logo(
            self,
            self.number,
            x + 0.911,
            d + 0.147,
            z + 1.527,
            0.262,
            0.151,
            WHITE,
            DARK,
        )
        self.box(x, -d - 0.239, z + 0.779, 0.263, 0.057, 0.059, ASH, "paint")
        self.box(x + 0.353, -d - 0.271, z + 0.967, 0.053, 0.056, 0.154, ASH, "paint")
        self.box(x, -d - 0.274, z - 0.295, 1.426, 0.714, 0.334, ASH, "stone")

    def stack(self, x):
        self.box(
            x, self.peak, self.high - 0.843, 0.634, 0.574, 1.557, (139, 93, 63), "brick"
        )
        self.box(x, self.peak, self.high + 0.692, 0.743, 0.677, 0.104, ASH, "stone")
        self.box(x, self.peak, self.high + 0.795, 0.33, 0.32, 0.248, TILE, "tile")

    def wall_edge(self, x, y, w, col):
        for idx in range(4):
            centre = x + (idx - 1.5) * w * 0.25
            z = self.surface(centre, y)
            self.box(centre, y, z - 0.322, w / 4, 0.182, 0.807, col, "brick")
            self.box(centre, y, z + 0.494, w / 4, 0.223, 0.068, ASH, "stone")
        for dx in (-0.5, 0.5):
            xx = x + w * dx
            self.box(
                xx, y, self.surface(xx, y) - 0.276, 0.239, 0.241, 0.992, col, "brick"
            )

    def bungalow(self):
        z = self.base
        n = self.n
        w = self.width
        body = self.shape.intersection(
            sh.box(-w * 0.5 - 0.21, -1, w * 0.5 + 0.008, 9.94)
        )
        if n in ("13", "14"):
            annex = self.shape.difference(body)
            prism(self, annex, -1.14, 2.482, self.wall, "brick", roof=SLATE)
            self.garage(w / 2 + 1.431, self.q[1, 1], 2.57, FRAME, 2.482)
        prism(
            self,
            body,
            -1.242,
            self.high,
            self.wall,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        self.box(0, -0.064, self.eave - 0.135, w, 0.221, 0.151, WHITE, "paint")
        self.stack(2.108)
        x = w * 0.246
        width = w * 0.466
        trim = YELLOW if n == "15" else MINT
        self.box(
            x,
            -0.299,
            z - 0.474,
            width,
            0.758,
            self.eave - z + 0.484,
            self.wall,
            "brick",
        )
        self.gable(x, width + 0.345, self.eave, 1.546, 0.94, self.wall)
        # Narrow coloured infill stops at the verge boards.
        self.box(
            x, -0.719, z + 0.231, 2.683, 0.132, self.eave - z - 0.231, trim, "paint"
        )
        for j in range(12):
            h = 1.366 * j / 12
            self.box(
                x,
                -0.982,
                self.eave + h,
                min(2.68, (width + 0.224) * (1 - (h + 0.165) / 1.562)),
                0.142,
                0.118,
                trim,
                "paint",
            )
        opening(
            self, x, 0.875, z + 0.771, 2.466, 1.318, 4 if n == "14" else 3, 1, FRAME
        )
        self.box(x, -1.006, z + 1.785, 2.432, 0.072, 0.063, WHITE, "paint")
        self.box(x, -0.939, z + 0.649, 2.738, 0.317, 0.094, WHITE, "paint")
        self.light(-w * 0.314, 0.082, z + 0.828, 2.213, 1.247, 3)
        self.entrance(-0.888, 0.056, z)
        if n == "14":
            self.box(x, -0.929, z + 2.154, 2.866, 0.517, 0.119, IVORY, "paint")
            self.box(x, -0.938, z + 2.251, 3.042, 0.594, 0.065, ASH, "stone")
        for side in (-1, 1):
            self.angles.append((side * math.pi * 0.5, w * side * 0.5, 4.24))
            self.light(0, 0.099, z + 0.983, 1.298, 0.962, 2)
            self.angles.pop()
        self.angles.append((math.pi, 0, 7.963 if n != "12" else 9.794))
        for x in (-2.647, 1.774):
            self.light(x, 0.071, z + 0.774, 2.108, 1.267, 3)
        self.angles.pop()
        self.wall_edge(
            -1.259, -4.722, w - 0.947, HEATH if n == "15" else COLOURS["buff"]
        )
        if n == "15":
            for i in range(7):
                for j in range(3):
                    self.box(
                        5.432 + i * 0.231,
                        -0.276,
                        z + j * 0.226,
                        0.128,
                        0.117,
                        0.212,
                        IVORY,
                        "paint",
                    )
                self.box(
                    5.432 + i * 0.231,
                    -0.276,
                    z + 0.656,
                    0.238,
                    0.219,
                    0.056,
                    IVORY,
                    "paint",
                )

    def semi(self, side, w):
        z = self.base
        n = self.n
        x = -side * 1.347
        d = side * 1.851
        if n == "4":
            self.box(d, -0.456, z - 0.448, 2.593, 1.078, 2.716, self.wall, "brick")
            for t in (-1, 1):
                self.light(d + t * 0.944, 1.071, z + 0.756, 0.518, 1.313, 1)
            # Compact pyramidal hood over the blue front door and both sidelights.
            p = [
                (d + q, -r, z + 2.241)
                for q, r in [
                    (-1.458, 1.318),
                    (1.458, 1.318),
                    (1.458, -0.064),
                    (-1.458, -0.064),
                ]
            ]
            for i in range(4):
                self.poly([p[i - 1], p[i], (d, -0.021, z + 3.177)], TILE, "tile")
            self.box(d, -1.271, z + 2.151, 2.906, 0.17, 0.121, WHITE, "paint")
            self.entrance(d, 1.047, z)
        else:
            self.entrance(d, 0.057, z)
        # Tile hanging between the two main casements. The left pair also
        # has a low tiled panel under the lounge glazing.
        for start, end in [(2.162, 3.11)] + (
            [(0.079, 0.701)] if n in ("2", "3") else []
        ):
            for h in np.arange(start, end, 0.128):
                self.box(x, -0.093, z + h, 2.444, 0.222, 0.117, TILE, "tile")
        for j in (0, 1):
            opening(
                self,
                x,
                0.162,
                z + 0.778 + j * 2.396,
                2.254,
                1.308,
                4 if n in ("3", "4") else 3,
                1,
                FRAME,
            )
            self.box(
                x, -0.279, z + 1.794 + j * 2.396, 2.234, 0.055, 0.067, WHITE, "paint"
            )
            if n == "3" and j == 0:
                self.box(x, -0.279, z + 1.237, 2.263, 0.051, 0.042, WHITE, "paint")
            self.box(
                x, -0.163, z + 0.624 + 2.396 * j, 2.536, 0.296, 0.088, DARK, "paint"
            )
        self.light(d, 0.082, z + 3.591, 1.286, 1.069)
        if n != "10-11":
            self.angles.append((side * math.pi * 0.5, side * w / 2, 4.323))
            self.light(0, 0.097, z + 3.591, 1.269, 1.083)
            self.angles.pop()
        self.box(0, -0.089, self.eave - 0.143, w, 0.244, 0.144, WHITE, "paint")
        self.box(
            -side * (w * 0.5 - 0.097),
            -0.145,
            z - 0.416,
            0.079,
            0.096,
            self.eave - z + 0.333,
            WHITE,
            "paint",
        )
        self.stack(-side * 1.348)
        if n in ("2", "3", "4", "5"):
            self.wall_edge(
                -side * 1.298, -5.638, 3.837, HEATH if n != "3" else COLOURS["buff"]
            )
            left, right = sorted((side * 0.583, side * w * 0.521))
            for i in range(5):
                self.poly(
                    [
                        (a, y, self.surface(a, y) + 0.046)
                        for a, y in [
                            (left, -1.146 * (i + 1)),
                            (right, -1.146 * (i + 1)),
                            (right, -1.146 * i),
                            (left, -1.146 * i),
                        ]
                    ],
                    (132, 122, 110) if n != "4" else (158, 119, 98),
                    "stone",
                )

    def semis(self):
        w = self.width
        n = self.n
        cut = 8.16 if n == "10-11" else 9.224 if n in ("4", "9") else 8.625
        body = self.shape.intersection(sh.box(-w / 2 - 0.016, -1, w / 2 + 0.016, cut))
        annex = self.shape.difference(body)
        prism(
            self,
            body,
            -1.459,
            self.high,
            self.wall,
            "brick",
            1,
            self.peak,
            self.pitch,
            SLATE,
        )
        prism(self, annex, -1.247, 2.61, self.wall, "brick", roof=SLATE)
        if n in ("2", "8", "9"):
            _, y = self.q[5] if n != "9" else self.q[4]
            bay = (
                abs(self.q[:, 0].min()) - w * 0.5
                if n != "9"
                else self.q[:, 0].max() - w * 0.5
            )
            self.garage(self.hand * (w + bay) / 2, y, bay - 0.145, WHITE, 2.606)
        for side in (-1, 1):
            self.light_rear(side * w * 0.256, cut)
        if n == "10-11":
            for side in (-1, 1):
                self.angles.append((0, side * w * 0.25, 0))
                self.number = "10" if side < 0 else "11"
                self.semi(side, w * 0.5)
                self.angles.pop()
        else:
            self.semi(self.hand, w)

    def light_rear(self, x, cut):
        self.angles.append((math.pi, x, cut))
        self.light(0, 0.067, 3.147, 1.826, 1.226)
        self.angles.pop()

    def shrub(self, x, y, r, h, seed):
        # Low garden clumps behind garden walls. Keep clearance to main door
        # and the adjoining driveway. Tall tree coverage stays in the street layer.
        rng = np.random.default_rng(seed)
        z = self.surface(x, y)
        colours = [
            (83, 105, 52),
            (68, 85, 44),
            (86, 105, 64),
            (60, 91, 61),
            (99, 113, 63),
        ]
        for j in range(4):
            dx, dy = rng.uniform(-0.53, 0.53, size=2) * r
            radius = r * rng.uniform(0.49, 0.83)
            height = h * rng.uniform(0.68, 1.15)
            self.lathe(
                x + dx,
                y + dy,
                [
                    (0.095, z - 0.12),
                    (radius, z + height * 0.371),
                    (radius * 0.813, z + height * 0.753),
                    (0.042, z + height),
                ],
                colours[(seed + j) % 5],
                8,
            )
        if seed == 40:
            for j in range(9):
                t = math.tau * j / 9
                x1, y1 = x + r * 0.628 * math.cos(t), y + r * 0.528 * math.sin(t)
                self.lathe(
                    x1,
                    y1,
                    [
                        (0.067, z + h * 0.649),
                        (0.137, z + h * 0.863),
                        (0.042, z + h * 0.982),
                    ],
                    (168, 95, 133),
                    6,
                )

    def garden(self):
        n = self.n
        if n in ("1", "14", "15"):
            for j in range(10):
                self.shrub(
                    -5.15 + j * 0.972,
                    -3.613,
                    0.611,
                    0.821 if n == "15" else 0.591 if j % 2 else 0.816,
                    int(n) * 10 + j,
                )
            if n != "15":
                self.shrub(-2.821, -1.218, 0.844, 1.267, 6)
                self.shrub(4.577, -1.431, 0.664, 0.966, 8)
        if n == "3":
            for i in range(5):
                self.shrub(-2.758 + i * 0.698, -4.562, 0.359, 0.526, 30 + i)
        if n == "4":
            self.shrub(2.632, -4.628, 0.771, 0.862, 40)
            self.shrub(-0.254, -1.631, 0.402, 0.551, 41)
        if n == "5":
            self.shrub(0.276, -1.178, 0.74, 1.727, 52)
            self.shrub(-1.242, -1.492, 0.557, 0.644, 58)

    def generate(self):
        if self.style in ("garage", "double"):
            self.store()
        elif self.style == "bungalow":
            self.bungalow()
        else:
            self.semis()
        self.garden()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
