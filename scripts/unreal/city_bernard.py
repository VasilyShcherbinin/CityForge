"""Historic Bernard Street, Latimer Gate and adjoining blocks.

Mapped names and IDs are left intact even where the physical addresses
disagree with OSM. See the study for the inferred terrace numbering.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, DARK, HEATH, IVORY, REPORT, SLATE, WHITE
from city_college import College
from city_polygon import BLUE, INK, PolygonStreet
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/bernard.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Bernard(PolygonStreet):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        self.actual = spec["locator"]
        if self.kind == "latimer":
            self.base += 0.681
            self.door = BLUE
        if self.kind == "bow":
            self.door = INK
        if self.kind == "angular":
            self.door = BLUE

    def masonry(self):
        n = self.number
        if n in ("Bridge", "Market"):
            # The gross outline includes the entrance pavement, including
            # strips of near-ground DSM returns at the side of each court.
            bounds = (
                sh.box(-26, 4.379, 18.934, 22.177).union(
                    sh.box(-26, 15, -8.742, 55.547)
                )
                if n == "Bridge"
                else sh.box(-25, 3.882, 16.811, 19.132)
                .union(sh.box(-25, 18, -7.816, 36.512))
                .union(sh.box(10.438, 18, 15.961, 38.61))
            )
            self.wall = (195, 173, 138)
            self.live = self.shape.intersection(bounds)
            tall = (
                self.live.intersection(sh.box(-25, 15.198, -8.742, 61))
                if n == "Bridge"
                else sh.Polygon()
            )
            if not tall.is_empty:
                prism(self, tall, -1.57, 21.416, self.wall, self.role, roof=SLATE)
            prism(
                self,
                self.live.difference(tall),
                -1.54,
                self.high,
                self.wall,
                self.role,
                roof=SLATE,
            )
            prism(
                self,
                self.shape.difference(self.live),
                -0.744,
                0.093,
                ASH,
                "stone",
                roof=ASH,
            )
            return
        main = self.shape.intersection(sh.box(-41, -1, 41, self.cut))
        prism(
            self,
            main,
            -1.35,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak if self.pitch else None,
            self.pitch,
            self.tile,
        )
        for y, end, h in self.tail:
            prism(
                self,
                self.shape.intersection(sh.box(-41, y, 41, end)),
                -1.34,
                h,
                self.wall,
                self.role,
                roof=SLATE,
            )
        if self.kind in ("bow", "angular", "latimer", "arched", "pair"):
            if self.kind in ("angular", "bow", "arched") and self.eave < 8.933:
                self.box(
                    self.x,
                    0.06,
                    self.eave - 0.133,
                    self.w,
                    0.214,
                    9.08 - self.eave,
                    self.wall,
                )
                self.eave = 8.947
            self.box(self.x, -0.091, self.eave - 0.117, self.w, 0.241, 0.191, IVORY)
            self.box(self.x, -0.117, self.eave + 0.031, self.w, 0.294, 0.083, DARK)
            for a, c in pairwise(self.q):
                if a[0] - c[0] > 2.355 and min(a[1], c[1]) > 4:
                    self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
                    for j in range(3):
                        self.sash(
                            0, self.base + 0.414 + j * 2.623, 1.357, 1.48, 0.057, 2
                        )
                    self.angles.pop()

    def tripartite(self, x, z, curved):
        b = self.box
        if curved:
            angles = np.linspace(-1.032, 1.032, 8)
            points = [
                (x + 1.78 * math.sin(a), 0.917 - 1.78 * math.cos(a)) for a in angles
            ]
        else:
            points = [
                (x - 1.59, 0.024),
                (x - 1.042, -0.687),
                (x + 1.042, -0.687),
                (x + 1.59, 0.024),
            ]
        for a, c in pairwise(points):
            w = math.dist(a, c)
            self.angles.append(
                (
                    math.atan2(c[1] - a[1], c[0] - a[0]),
                    (a[0] + c[0]) / 2,
                    (a[1] + c[1]) / 2,
                )
            )
            b(0, 0.049, z, w + 0.067, 0.21, 2.763, self.wall, "paint")
            self.sash(0, z + 0.591, w - 0.123, 1.892, 0.073, 3 if w > 1.431 else 1)
            b(0, -0.067, z + 2.644, w + 0.135, 0.315, 0.163, IVORY)
            b(0, -0.078, z + 2.789, w + 0.176, 0.376, 0.052, SLATE)
            self.angles.pop()
            for h, colour in ((z, IVORY), (z + 2.817, SLATE)):
                self.poly([(*a, h), (*c, h), (x, 0.032, h)], colour, "paint")

    def pediment(self, x, z):
        b = self.box
        b(x, -0.17, z, 1.952, 0.378, 0.147, IVORY)
        for s in (-1, 1):
            b(x + s * 0.796, -0.147, z - 0.339, 0.169, 0.274, 0.346, ASH, "ashlar")
            self.poly(
                [
                    (x, -0.415, z + 0.507),
                    (x + s * 1.061, -0.415, z + 0.139),
                    (x + s * 1.071, -0.415, z + 0.284),
                    (x, -0.415, z + 0.637),
                ][::s],
                IVORY,
                "paint",
            )
        self.poly(
            [
                (x - 0.899, -0.235, z + 0.089),
                (x + 0.899, -0.235, z + 0.089),
                (x, -0.235, z + 0.544),
            ],
            (193, 181, 159),
            "ashlar",
        )

    def arched_head(self, x, z, w):
        # Iron radial bars over a dark semicircular fanlight.
        for a, c in pairwise(np.linspace(0, math.pi, 13)):
            edge = [
                (x + w * 0.5 * math.cos(t), -0.193, z + w * 0.5 * math.sin(t))
                for t in (a, c)
            ]
            self.poly([(x, -0.192, z), *edge], INK, "glass")
        for a in np.linspace(0, math.pi, 7):
            self.poly(
                [
                    (x, -0.215, z),
                    (
                        x + w * 0.5 * math.cos(a - 0.019),
                        -0.215,
                        z + w * 0.5 * math.sin(a - 0.019),
                    ),
                    (
                        x + w * 0.5 * math.cos(a + 0.019),
                        -0.215,
                        z + w * 0.5 * math.sin(a + 0.019),
                    ),
                ],
                WHITE,
                "paint",
            )
        for a, c in pairwise(np.linspace(0, math.pi, 21)):
            self.poly(
                [
                    (x + r * math.cos(t), -0.221, z + r * math.sin(t))
                    for r, t in (
                        (w * 0.5, a),
                        (w * 0.5 + 0.12, a),
                        (w * 0.5 + 0.12, c),
                        (w * 0.5, c),
                    )
                ],
                IVORY,
                "paint",
            )

    def historic(self):
        n = self.actual
        k = self.kind
        b = self.box
        z = self.base
        dx = self.x + self.hand * (self.w / 2 - 0.863)
        x = self.x - self.hand * 0.841
        side = n == "121"
        if side:
            self.angles.append((-math.pi / 2, -self.w / 2, 3.41))
            self.portal(0, True)
            self.angles.pop()
            x = 0
        else:
            self.portal(dx, k not in ("latimer", "pair"))
            if k not in ("latimer", "pair"):
                self.arched_head(dx, z + 2.089, 1.041)
                b(dx, -0.168, z + 2.707, 1.781, 0.423, 0.116, IVORY)
                for s in (-1, 1):
                    b(dx + s * 0.684, -0.178, z + 2.419, 0.151, 0.294, 0.332, IVORY)

        if n == "123":
            # The corner property has a second door facing John Street.
            self.angles.append((math.pi / 2, self.w / 2, 4.2))
            self.portal(0, False)
            self.sash(0, 4.311, 0.854, 1.103)
            self.angles.pop()
        latimer = k == "latimer"
        if latimer:
            for j in range(4):
                b(
                    dx,
                    -0.66 - 0.252 * j,
                    z - 1.192,
                    1.282,
                    0.331,
                    1.145 - 0.183 * j,
                    ASH,
                    "stone",
                )
            for s in (-1, 1):
                for j in range(6):
                    b(
                        dx + s * 0.662,
                        -0.123,
                        z + j * 0.37,
                        0.151,
                        0.283,
                        0.346,
                        IVORY,
                        "ashlar",
                    )
            self.sash(x, -0.236, 1.231, 0.753, 0.084, 2)
            b(dx, -0.17, z + 2.349, 1.891, 0.451, 0.169, IVORY)
        if not latimer:
            for j in range(7):
                b(self.x, -0.033, z + 0.423 * j, self.w, 0.046, 0.017, ASH)
        self.sash(x, z + 0.498, 1.439, 1.957, 0.082, 2)
        top = 8.723 if latimer else 7.248 if k != "pair" else 6.554
        self.sash(x, top, 1.223, 1.403, 0.081, 2)
        h = 4.55 if latimer else 3.896
        if latimer or n in ("115", "119"):
            self.sash(x, h, 1.335, 2.328, 0.097, 2)
            self.pediment(x, h + 2.512)
            if not latimer:
                b(x, -0.38, h - 0.211, 1.853, 0.762, 0.17, ASH)
                self.rail(x, -0.729, 1.672, h - 0.092)
            else:
                b(self.x, -0.114, 3.878, self.w, 0.246, 0.178, IVORY)
                b(self.x, -0.101, 4.099, self.w, 0.169, 0.071, ASH)
        else:
            self.tripartite(x, 3.138 if k != "pair" else 2.883, k == "bow")
        if latimer or k == "angular" or n in ("123", "131", "133"):
            self.dormer(self.x, 1.39, self.eave + 0.18, 1.386)
            if n not in ("121", "133"):
                b(
                    self.x + self.w * 0.456,
                    self.peak,
                    self.high - 0.914,
                    0.627,
                    0.759,
                    1.642,
                    IVORY,
                )
                for j in (-1, 0, 1):
                    self.pole(
                        self.x + self.w * 0.456,
                        self.peak + j * 0.208,
                        0.076,
                        self.high + 0.698,
                        self.high + 1.101,
                        HEATH,
                    )
        if k in ("bow", "latimer", "pair"):
            width = self.w - 1.873
            self.rail(
                self.x - self.hand * 0.869, -1.897, width, self.surface(x, -1.897)
            )
        if n in ("95", "87"):
            logo(self, "LATIMER GATE", self.x, 0.124, 2.409, 1.233, 0.184, INK, None)
        if n in ("87", "91", "93"):
            self.wheelies(x, -2.442, 2)
        if n == "125":
            self.pole(dx, -2.334, 0.047, -0.567, 3.866, SLATE)
            b(dx, -2.368, 3.323, 0.683, 0.098, 0.398, (223, 179, 45))

    def apartment(self):
        b = self.box
        bridge = self.number == "Bridge"
        # Break the long outside face at the change of height so the
        # extra storey is glazed and its band ends at the actual step.
        ring = np.asarray(sh.orient_polygons(self.live).exterior.coords)
        edges = []
        for a, c in pairwise(ring):
            if (
                bridge
                and (a[1] - 15.198) * (c[1] - 15.198) < 0
                and max(a[0], c[0]) < -20
            ):
                joint = a + (c - a) * ((15.198 - a[1]) / (c[1] - a[1]))
                edges.extend([(a, joint), (joint, c)])
            else:
                edges.append((a, c))
        for a, c in edges:
            width = np.linalg.norm(c - a)
            if width < 3.415:
                continue
            x, y = (a + c) / 2
            self.angles.append((math.atan2(*(c - a)[::-1]), x, y))
            levels = 7 if bridge and y > 15.199 and x < -8.7 else 6 if bridge else 5
            top = 21.438 if levels == 7 else self.high
            dh = top / levels
            count = round(width / 3.072)
            size = width / count
            b(0, -0.047, 0.041, width, 0.127, dh - 0.12, INK)
            b(0, -0.089, top - 0.242, width, 0.171, 0.201, SLATE)
            # The north and street-side returns are pale. Red brick faces
            # the interior, apart from the white central stair bay.
            end = y > 34 and abs(c[1] - a[1]) < 0.34
            court = y > 19 and abs(x) < 14.8 and width > 4
            inner = end or court and (bridge or abs(x) > 5)
            if not inner:
                b(
                    0,
                    -0.059,
                    dh,
                    width - 0.022,
                    0.096,
                    top - dh - 0.3,
                    (224, 216, 192) if y > 19 and abs(x) < 5 else (201, 185, 154),
                    "brick",
                )
            if bridge and levels == 7 and x < -20:
                b(0, -0.139, top - 1.226, width, 0.063, 1.052, (215, 213, 198))
            if inner:
                b(
                    0,
                    -0.089,
                    dh,
                    width - 0.011,
                    0.095,
                    top - dh - 0.281,
                    (165, 89, 54),
                    "brick",
                )
            for j in range(count):
                u = size * (j + 0.5 - count / 2)
                balcony = j % 4 in (1, 2) and count > 5 and not end
                for k in range(levels):
                    z = dh * k + 0.367
                    w = 1.62 if balcony else 1.199
                    b(u, -0.189, z, w + 0.203, 0.194, 2.193, INK)
                    b(u, -0.304, z + 0.083, w, 0.073, 1.997, (63, 81, 97), "glass")
                    b(u, -0.357, z + 0.619, w, 0.045, 0.066, INK)
                    if balcony and k > 0:
                        b(u, -0.659, z - 0.226, size - 0.143, 1.234, 0.128, SLATE)
                        b(
                            u,
                            -1.23,
                            z - 0.082,
                            size - 0.244,
                            0.072,
                            0.893,
                            (100, 123, 133),
                            "glass",
                        )
                        b(u, -1.245, z + 0.797, size - 0.112, 0.082, 0.083, ASH)
                        for s in (-1, 1):
                            b(
                                u + s * (size / 2 - 0.1),
                                -0.698,
                                z - 0.121,
                                0.083,
                                1.162,
                                0.948,
                                INK,
                            )
                    elif end and not bridge and k > 0 and (j == 0 or j == count - 1):
                        b(u, -0.319, z - 0.313, w, 0.117, 0.596, (147, 160, 72))
                    elif inner and k > 0 and (j % 3 == 2):
                        b(u, -0.311, z - 0.061, w, 0.126, 0.387, (142, 163, 76))
            if not bridge and y < 5:
                b(width * 0.347, -0.451, 3.674, 2.732, 0.157, 2.416, INK)
                logo(
                    self,
                    "MARKET QUARTER",
                    width * 0.347,
                    0.581,
                    4.166,
                    2.326,
                    0.372,
                    WHITE,
                    None,
                )
            if y < 5:
                b(-width * 0.17, -0.244, 0.126, 4.247, 0.541, 2.718, INK)
                self.light(-width * 0.17, 0.558, 0.216, 3.885, 2.38, 4)
            self.angles.pop()
        # Spacing of the two arrays and a white service box.
        # The rectangles stop before parapets and the short north step.
        plant = sh.box(-18.602, 10.148, -14.871, 14.544)
        b(-16.737, 12.346, self.high + 0.011, 3.731, 4.396, 0.944, (212, 214, 207))
        for x in np.arange(-19.594, 18.9, 3.077):
            for y in np.arange(6.244, 55.415, 2.351):
                span = sh.box(x - 1.356, y - 1.014, x + 1.356, y + 1.014)
                if not self.live.contains(span) or plant.intersects(span):
                    continue
                if bridge and x < -6 and abs(y - 15.198) < 1.04:
                    continue
                if bridge and -16.423 < x < -14.108 and y > 18:
                    continue
                if not bridge and (-16.638 < x < -14 or 12.146 < x < 14.817 and y < 17):
                    continue
                h = 21.429 if bridge and x < -8.7 and y > 15.198 else self.high
                b(x, y, h + 0.076, 2.682, 2.009, 0.122, (57, 74, 91))
                for du in (-0.882, 0, 0.882):
                    b(x + du, y, h + 0.207, 0.021, 2.017, 0.026, ASH)
                b(x, y, h + 0.212, 2.687, 0.028, 0.019, ASH)

    def gallery(self):
        b = self.box
        x = self.x
        z = self.base
        dx = x + self.hand * 1.289

        if self.number == "A7":
            # BLB 204192 and the second view of No 85 agree on a single
            # window axis on No 83. The bay belongs wholly to No 85.
            xw = x + 0.801
            door = x - self.w * 0.5 + 0.744
            self.portal(door, True)
            logo(
                self,
                "83",
                door,
                0.188,
                self.base + 1.47,
                0.392,
                0.227,
                (213, 189, 105),
                None,
            )
            for sill, w, h in (
                (0.603, 1.253, 1.741),
                (3.396, 1.176, 1.885),
                (6.241, 1.193, 1.677),
            ):
                self.sash(xw, sill, w, h, 0.071, 4)
                for y in (0.249, 0.756):
                    b(
                        xw,
                        -0.163,
                        sill + h * y,
                        w - 0.11,
                        0.051,
                        0.026,
                        self.frame,
                        "paint",
                    )
            b(x, -0.052, 3.065, self.w, 0.216, 0.039, (163, 154, 141), "paint")
            b(
                x + self.w * 0.477,
                -0.092,
                -0.29,
                0.083,
                0.081,
                self.eave + 0.381,
                INK,
                "paint",
            )
            self.rail(x + 0.728, -1.375, self.w - 1.652, self.surface(x, -1.375))
            self.wheelies(x + 2.29, -1.768, 1)
            self.wheelies(x + 0.296, -1.783, 1)
            return

        if self.kind == "pair":
            self.portal(dx, True)
            for j in range(3):
                self.sash(
                    x - self.hand * 1.285, z + 0.53 + j * 2.613, 1.261, 1.666, 0.059, 2
                )
                if j:
                    self.sash(dx, z + 0.531 + j * 2.613, 1.261, 1.666, 0.059, 2)
            return
        self.portal(dx, False)
        self.sash(x - self.hand * 1.275, z + 0.665, 1.161, 1.425, 0.074, 2)
        b(x, -0.581, 2.737, self.w, 1.228, 0.179, SLATE)
        self.rail(x, -1.154, self.w - 0.295, 2.911)
        for s in (-1, 1):
            u = x + s * 1.275
            self.sash(u, 3.123, 1.327, 1.291, 0.055, 2)
            self.arched_head(u, 4.508, 1.372)
            self.sash(u, 6.137, 1.262, 1.419, 0.061, 2)
        n = self.number
        if self.actual.startswith("J"):
            # The eastern five Jessie Terrace plots have paired top lights
            # breaking the eaves and the western five have a higher cornice.
            self.rail(x - 0.795, -2.034, self.w - 1.747, self.surface(x, -2.034))
            b(x + 2.412, -0.617, -0.268, 0.172, 1.259, 3.029, IVORY)
            b(x - 2.27, 4.83, self.high - 0.912, 0.53, 0.68, 1.583, ASH)
            for s in (-1, 1):
                u = x + s * 1.275
                if int(n) > 5:
                    b(u, -0.253, 7.672, 1.558, 0.833, 0.147, SLATE)
                if n == "6":
                    b(u, -0.288, 3.215, 1.195, 0.384, 0.219, INK)
                    b(u, -0.298, 3.409, 1.283, 0.382, 0.136, (59, 96, 50))
            if n == "10":
                for i in range(3):
                    self.pole(x - 3.176 - 1.808 * i, -2.32, 0.085, -0.39, 0.988, INK)
            if n == "8":
                self.angles.append((math.pi / 2, x + 0.418, -0.14))
                self.pole(0, 0, 0.145, 1.681, 1.742, HEATH)
                self.angles.pop()
        if n in ("109", "9", "7", "5", "3", "2"):
            self.wheelies(
                x - 1.101 if self.actual.startswith("J") else x + 0.811, -1.516, 2
            )
        if n == "107":
            self.pole(x + 1.915, -2.168, 0.084, -0.54, 8.548, SLATE)

    def red_pair(self):
        # Openings follow the inset party return and the existing bay,
        # which is already part of the original footprint.
        b = self.box
        self.frame = WHITE
        for a, c in pairwise(self.q):
            if max(a[1], c[1]) > 2.397 or c[0] - a[0] < 0.461:
                continue
            w = np.linalg.norm(c - a)
            x, y = (a + c) / 2
            self.angles.append((math.atan2(*(c - a)[::-1]), x, y))
            if x * self.hand > 1.163 and min(a[1], c[1]) > 0.54 and w > 1.207:
                self.portal(0, False)
                College.gable(self, 0, 1.857, 2.474, 2.94, IVORY, IVORY, -1)
                self.sash(0, 4.209, 0.57, 1.471)
            else:
                b(0, 0.023, -0.413, w + 0.017, 0.187, 3.169, IVORY, "paint")
                self.sash(0, 0.748, w - 0.272, 1.741, 0.153, 1 if w < 1.52 else 2)
                self.sash(0, 3.915, w - 0.243, 1.749, 0.131)
            for level in (2.747, 3.538, 5.757):
                b(0, -0.144, level, w + 0.031, 0.246, 0.091, IVORY)
            self.angles.pop()
        u = -self.hand * 0.913
        if self.number == "104":
            self.rail(u, -1.218, 3.701, self.surface(u, -1.218))
        for s in (-1, 1):
            self.pole(u + s * 1.926, -1.369, 0.096, -0.366, 0.825, ASH)

    def rail(self, x, y, width, z):
        super().rail(x, y, width, z)
        if self.kind in ("latimer", "bow", "pair"):
            for u in np.linspace(x - width / 2, x + width / 2, round(width / 0.149)):
                self.poly(
                    [
                        (u - 0.044, y, z + 0.817),
                        (u + 0.044, y, z + 0.817),
                        (u, y, z + 1.021),
                    ],
                    INK,
                    "paint",
                )

    def slab(self):
        b = self.box
        self.angles.append((-0.0126, -0.18, 0.249))
        for j in range(4):
            z = j * 2.671
            b(0, -0.083, z + 0.082, 39.435, 0.293, 0.304, WHITE)
            for i in range(12):
                x = (i - 5.5) * 3.263
                if i in (2, 5, 8, 11):
                    b(x, -0.122, z + 0.34, 3.15, 0.152, 2.241, INK)
                    if j or i not in (5, 11):
                        self.light(x, 0.222, z + 0.837, 2.831, 1.405, 3)
                        b(x, -0.571, z + 0.286, 3.167, 1.149, 0.098, ASH)
                        b(
                            x,
                            -1.093,
                            z + 0.373,
                            3.214,
                            0.116,
                            0.735,
                            (106, 134, 140),
                            "glass",
                        )
                        b(x, -1.117, z + 1.103, 3.221, 0.096, 0.063, WHITE)
                        for s in (-1, 1):
                            b(
                                x + s * 1.55,
                                -0.639,
                                z + 0.357,
                                0.113,
                                1.183,
                                0.856,
                                WHITE,
                            )
                    else:
                        self.light(x, 0.249, 0.158, 2.421, 2.373, 2)
                        b(x, -0.674, 2.503, 3.233, 1.533, 0.129, IVORY)
                else:
                    self.light(x, 0.062, z + 1.056, 3.066, 1.41, 3)
        self.angles.pop()

    def works(self):
        n = self.number
        b = self.box
        if n == "R2":
            b(0, -0.066, 0.074, 4.513, 0.177, 3.361, SLATE)
            for h in np.arange(0.17, 3.35, 0.194):
                b(0, -0.172, h, 4.514, 0.065, 0.036, ASH)
            return
        if n == "R1":
            for i in range(3):
                b(0, 4.231 + i * 4.35, self.high - 0.456, 11.717, 1.789, 0.554, SLATE)
                b(
                    0,
                    4.231 + i * 4.35,
                    self.high + 0.078,
                    11.45,
                    1.542,
                    0.121,
                    (107, 121, 123),
                    "glass",
                )
            return
        b(0, -0.057, 6.379, 16.555, 0.401, 0.267, INK)
        self.portal(-6.677, False)
        for i in range(5):
            x = -6.397 + i * 3.176
            if i:
                self.light(x, 0.069, 1.161, 2.43, 1.317, 4)
            self.light(x, 0.062, 4.161, 2.43, 1.528, 4)
        b(-6.677, -0.62, 2.662, 2.053, 1.45, 0.222, ASH)

    def plain(self):
        block = self.number == "Round"
        self.portal(-2.665, False)
        for a, c in pairwise(self.q):
            if a[1] > c[1] and not block:
                continue
            w = np.linalg.norm(c - a)
            if w < 6.5:
                continue
            self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
            count = round(w / 2.612)
            for j in range(4 if block else 2):
                for i in range(count):
                    x = w / count * (i + 0.5 - count / 2)
                    if not j and i <= 1 and min(a[1], c[1]) < 0.3 and c[0] - a[0] > 7:
                        continue
                    self.sash(
                        x,
                        0.914 + j * (2.697 if block else 3.21),
                        1.321,
                        1.688,
                        0.058,
                        2,
                    )
            self.angles.pop()
        if not block:
            self.box(
                3.633, self.peak, self.high - 1, 0.771, 0.932, 1.833, HEATH, "brick"
            )

    def frontage(self):
        if self.number in ("Bridge", "Market"):
            self.apartment()
        elif self.number == "StBernard":
            self.slab()
        elif self.kind == "works":
            self.works()
        elif self.kind == "red":
            self.red_pair()
        elif self.kind == "plain":
            self.plain()
        elif self.kind == "arched" or self.number == "A7":
            self.gallery()
        else:
            self.historic()


def build(m, key):
    b = Bernard(rows()[key], REGISTER[key])
    b.masonry()
    b.frontage()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)


def blockers():
    key = "way/183447741"
    m = Bernard(rows()[key], REGISTER[key])
    rail = (m.w - 1.652) / 2
    door = 0.744 - m.w * 0.5
    points = [(0.296, -1.783, 0.424), (2.29, -1.768, 0.424)]
    points.extend((0.728 + dx, -1.375, 0.23) for dx in np.linspace(-rail, rail, 17))
    points.extend((door + dx, -0.584, 0.47) for dx in (-0.446, 0, 0.446))
    return [(*(m.origin + (m.x + x) * m.u + y * m.v), r) for x, y, r in points]
