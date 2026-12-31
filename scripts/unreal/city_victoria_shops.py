"""Victoria Road shopping parade and Breacon House, Woolston.

Model from each actual street edge in the OSM ring. The slope between
the commercial frontage and its back yard can reach two metres. Roof
profiles therefore use the original plot datum while shop thresholds
follow the triangular pavement. Dimensions in the register are in metres:
crest, ridge setback, gradient, shop depth (zero for full lot), rear height.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    CHARCOAL,
    CLAY,
    COLOURS,
    DARK,
    FRAME,
    IVORY,
    SLATE,
    TILES,
    WHITE,
)
from city_church import Plot as Church
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/victoria_shops.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


PALETTE = {
    **COLOURS,
    "lime": (149, 180, 88),
    "scarlet": (176, 34, 28),
    "black": (34, 31, 30),
    "blush": (222, 194, 192),
    "navy": (25, 49, 106),
    "bronze": (110, 80, 58),
    "blue": (32, 91, 147),
    "wine": (121, 40, 43),
    "taupe": (135, 126, 116),
    "sky": (160, 189, 215),
    "purple": (135, 64, 124),
    "yellow": (239, 209, 129),
}
IRON = (72, 77, 79)
GOLD = (231, 183, 62)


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


class Plot(Church):
    def __init__(self, r, s):
        self.style = s["style"]
        self.number = s["plot"]
        self.edge = s["edge"]
        self.q, self.u, self.v, self.origin, self.width = frame(r, self.edge)
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.shape = sh.Polygon(self.q)
        self.wall, self.sign = [PALETTE[c] for c in s["finish"]]
        self.role = (
            "brick" if s["finish"][0] in ("red", "brown", "buffbrick") else "paint"
        )
        self.base = self.surface(0, -0.27) + 0.119
        self.frame = FRAME
        self.tile = (
            TILES
            if self.style in ("corner", "shoe", "club", "box", "flatbay", "oriel")
            else SLATE
        )
        self.high, self.peak, self.pitch, self.cut, self.back = s["roof"]
        self.eave = self.high - self.peak * self.pitch
        self.count = s["lights"]
        self.hand = {"C": 0, "L": -1, "R": 1}[s["entry"]]
        self.label = s["label"]

    def body(self, shape, high):
        prism(self, shape, -2.067, high, self.wall, self.role, roof=SLATE)

    def paving(self, shape):
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(shape)):
            self.poly(
                [
                    (x, y, self.surface(x, y) + 0.036)
                    for x, y in sh.orient_polygons(tri).exterior.coords[:-1]
                ],
                ASH,
                "stone",
            )

    def court(self, shape, wall):
        # Open EA returns behind no. 18 and the eastern strip at no. 40.
        # Follow the surveyed limit with brick, preserving the v2 parcel.
        # A hardstanding over the sloping yard, just clear of the terrain.
        self.paving(shape)
        for a, b in pairwise(shape.exterior.coords):
            dx, dy = np.subtract(b, a)
            span = math.hypot(dx, dy)
            if span < 0.219:
                continue
            mid = (np.asarray(a) + b) * 0.5
            self.angles.append((math.atan2(dy, dx), *mid))
            top = self.surface(0, 0) + wall
            self.box(0, 0, -2.261, span, 0.173, top + 2.261, CLAY, "brick")
            self.box(0, 0, top, span, 0.218, 0.104, ASH, "stone")
            self.angles.pop()

    def mass(self):
        shape = self.shape
        if self.style == "library":
            # The mapped library includes the apron outside Breacon House.
            # Recess the front glazing behind this strip. Its signage remains
            # at ground level and the upper levels return into the corner.
            self.paving(shape.intersection(sh.box(-50, -10, 50, 2.82)))
            self.body(shape.intersection(sh.box(-50, 2.82, 50, 3.82)), 4.11)
            # Sloping end of the terrace with three setbacks towards the quay.
            self.body(shape.intersection(sh.box(-50, 3.82, 50, 4.73)), 10.072)
            self.body(shape.intersection(sh.box(-50, 4.73, 50, 8.62)), 15.21)
            self.body(shape.intersection(sh.box(-50, 8.62, 4.189, 14.54)), 19.15)
            self.body(shape.intersection(sh.box(4.189, 8.62, 50, 14.54)), 10.177)
            self.body(shape.intersection(sh.box(-50, 14.54, 50, 40)), 19.15)
            return
        if self.style == "nursery":
            low = shape.intersection(sh.box(-50, -7, -1.55, 40))
            self.body(low, 5.41)
            main = shape.difference(low)
            self.body(main.intersection(sh.box(-10, 16.53, 50, 40)), 4.53)
            self.body(main.intersection(sh.box(-10, -7, 50, 16.53)), self.high)
            return
        if self.style == "housing":
            cap = 19.03 if self.number == "692981" else 19.94
            self.body(shape.intersection(sh.box(-50, -5, 50, cap)), self.high)
            self.body(shape.intersection(sh.box(-50, cap, 50, 50)), 4.916)
            return
        if self.cut:
            shop = shape.intersection(sh.box(-90, -10, 90, self.cut))
            rear = shape.difference(shop)
            if self.number == "018159":
                self.court(rear, 1.712)
            elif self.number == "454489":
                self.court(rear.intersection(sh.box(-50, 0, -0.742, 30)), 1.598)
                self.body(rear.intersection(sh.box(-0.742, 0, 50, 30)), self.back)
            elif self.number == "454490":
                self.body(rear.intersection(sh.box(-50, 0, 50, 14.78)), 8.267)
                self.body(rear.intersection(sh.box(-50, 14.78, 50, 50)), 2.26)
            elif self.number == "018162":
                self.body(rear.intersection(sh.box(-50, 0, 50, 18.23)), 4.087)
                self.body(rear.intersection(sh.box(-50, 18.23, 50, 50)), 8.942)
            else:
                prism(self, rear, -1.92, self.back, CLAY, "brick", roof=SLATE)
            shape = shop
        if self.style == "corner":
            self.hip_end(shape)
        else:
            prism(
                self,
                shape,
                -1.81,
                self.high,
                self.wall,
                self.role,
                1,
                self.peak if self.pitch else None,
                self.pitch,
                self.tile,
            )
        if self.number in ("018159", "454489", "454490", "018162"):
            return
        for a, b in pairwise(self.q):
            length = np.linalg.norm(b - a)
            # End walls clear of neighbouring properties carry secondary lights.
            mid = (a + b) / 2
            if mid[1] < self.shape.bounds[3] - 1.8 or length < 3.1:
                continue
            top = (
                self.back
                if self.cut
                else self.high - self.pitch * abs(mid[1] - self.peak)
            )
            if top < 3.1:
                continue
            self.angles.append((math.atan2(*(b - a)[::-1]), *mid))
            n = math.ceil(length / 3.9)
            for j in range(max(1, int(top // 2.9))):
                for i in range(n):
                    self.light(
                        (i + 0.5 - n * 0.5) * length / n,
                        0.046,
                        top - 2.04 - j * 2.86,
                        1.17,
                        1.24,
                    )
            self.angles.pop()

    def hood(self, x, w, z, d, c):
        self.poly(
            [
                (x + a * w / 2, y, h)
                for a, y, h in [
                    (-1, -d, z),
                    (1, -d, z),
                    (1, 0.022, z + 0.314),
                    (-1, 0.022, z + 0.314),
                ]
            ],
            c,
            "tile",
        )
        self.box(x, -d, z - 0.132, w, 0.097, 0.151, c, "paint")

    def dormer(self, x, w, h, d, gabled=True):
        z = self.eave + 0.133
        # Project the face forward from the slope and stop the cheeks in it.
        depth = min(self.peak, (h + 0.211) / self.pitch) - d
        self.box(x, d + depth / 2, z, w, depth, h, WHITE, "paint")
        self.light(x, 0.053 - d, z + 0.148, w - 0.36, h - 0.291, 2)
        if gabled:
            self.angles.append((0, x, d))
            self.gable(0, w + 0.133, z + h, 0.566, 0.091, self.tile)
            self.angles.pop()
        else:
            self.box(
                x, d + depth / 2, z + h, w + 0.174, depth + 0.18, 0.13, IRON, "paint"
            )

    def upper(self):
        w = self.width
        s = self.style
        z = self.base
        if not self.count or s == "mission":
            return
        self.box(
            0,
            -0.046,
            self.eave - 0.18,
            w - 0.014,
            0.211,
            0.154,
            IRON if self.pitch else IVORY,
            "paint",
        )
        if s in ("oriel", "flatbay"):
            wide = min(3.24, w - 0.57)
            self.box(
                0, -0.304, z + 3.186, wide, 0.741, self.eave - z - 3.148, WHITE, "paint"
            )
            self.light(0, 0.723, z + 3.994, wide - 0.253, 1.784, 3)
            self.box(0, -0.431, z + 3.149, wide + 0.19, 0.74, 0.11, IRON, "paint")
            if s == "oriel":
                self.gable(0, wide + 0.164, self.eave, 1.537, 0.871, self.wall)
            else:
                self.dormer(0, 1.178, 1.49, 0.642, False)
            return
        if s in ("dormer", "box", "corner", "loft", "shoe"):
            if s == "shoe":
                for t in (-1, 1):
                    self.dormer(1.293 * t, 1.231, 1.455, 0.631)
            else:
                self.dormer(
                    0,
                    3.144 if s == "loft" else 1.854,
                    1.444,
                    0.742,
                    s in ("corner", "dormer"),
                )
        if self.pitch and s in ("sash", "loft", "peking", "awning", "corner"):
            self.box(
                w * 0.5 - 0.302,
                self.peak,
                self.high - 0.78,
                0.496,
                1.037,
                1.631,
                CLAY,
                "brick",
            )
            self.box(
                w * 0.5 - 0.302, self.peak, self.high + 0.847, 0.608, 1.15, 0.108, ASH
            )
            for dy in (-0.329, 0, 0.329):
                self.box(
                    w * 0.5 - 0.302,
                    self.peak + dy,
                    self.high + 0.953,
                    0.19,
                    0.19,
                    0.309,
                    TILES,
                    "tile",
                )
        step = w / self.count
        for i in range(self.count):
            x = (i + 0.5 - self.count * 0.5) * step
            width = min(1.113, step * 0.63)
            height = min(1.782, self.eave - z - 4.252)
            base = z + 3.949
            if s == "blank":
                self.box(x, -0.068, z + 4.067, width, 0.163, 1.485, ASH, "paint")
                self.box(
                    x, -0.137, z + 4.068, width - 0.083, 0.079, 1.4, IVORY, "paint"
                )
                continue
            if s in ("clinic", "bookie", "peking", "shoe", "shutter"):
                width = step * 0.597
                height = 1.23
                if s == "shoe":
                    base = z + 4.491
                    height = 1.795
                    width = step * 0.688
                if s == "bookie":
                    width = 2.873
            if self.number == "018155":
                width = 2.81 if i else 1.56
                height = 1.17
            if s == "martins":
                self.box(
                    x - step * 0.5 + 0.08,
                    -0.052,
                    z + 3.21,
                    0.118,
                    0.155,
                    3.764,
                    IVORY,
                    "paint",
                )
                height = 2.17
            if s == "deck":
                for level in (0, 1):
                    self.light(x, 0.095, z + 4 + level * 3.02, 1.726, 1.66, 2)
                continue
            if s == "shutter":
                for j in range(14):
                    self.box(
                        0,
                        -0.033,
                        z + 3.355 + 0.184 * j,
                        w - 0.021,
                        0.116,
                        0.17,
                        IVORY,
                        "paint",
                    )
            self.light(
                x,
                0.137 if s == "shutter" else 0.056,
                base,
                width,
                max(0.91, height),
                max(1, round(width / 0.8)),
            )
            if self.pitch:
                self.box(
                    x,
                    -0.091,
                    base + height + 0.08,
                    width + 0.218,
                    0.19,
                    0.118,
                    IVORY,
                    "ashlar",
                )
        if s == "corner":
            for edge in (4, 5):
                a, b = self.q[edge : edge + 2]
                p = (a + b) / 2
                if edge == 4:
                    p = a * 0.17 + b * 0.83
                self.angles.append((math.atan2(*(b - a)[::-1]), *p))
                span = 6.6 if edge == 4 else np.linalg.norm(a - b)
                self.box(0, -0.04, -0.45, span, 0.127, z + 3.627, WHITE, "paint")
                for x in (-1.82, 1.82) if edge == 4 else (0,):
                    self.light(x, 0.061, z + 3.937, 1.079, 1.618, 1)
                logo(
                    self,
                    "A1 CARPETS",
                    0,
                    0.151,
                    z + 1.84,
                    span - 0.29,
                    0.47,
                    self.sign,
                    WHITE,
                )
                self.angles.pop()

    def frontage(self):
        w = self.width
        z = self.base
        s = self.style
        band = self.sign
        ink = DARK if np.mean(band) > 144 else WHITE
        if self.number in ("259854", "259853", "982183"):
            ink = PALETTE["navy"]
        if s in ("aquatic", "awning") or self.number == "259852":
            ink = GOLD
        if s == "corner":
            ink = PALETTE["lime"]
        if self.number == "018155":
            ink = PALETTE["scarlet"]
        trim = (
            PALETTE["wine"]
            if s in ("cafe", "peking") or self.number == "454491"
            else DARK
            if s in ("loft", "awning", "parapet")
            else WHITE
        )
        self.box(
            0,
            -0.03,
            z - 0.551,
            w - 0.035,
            0.092,
            3.628,
            CLAY if self.number == "454491" else WHITE if s == "corner" else band,
            "paint",
        )
        for x in (-w / 2 + 0.126, w / 2 - 0.126):
            self.box(x, -0.085, z - 0.448, 0.213, 0.186, 3.198, self.wall, "paint")
        door = min(1.644, w * 0.273)
        if self.hand:
            door = min(1.21, door)
        xc = self.hand * (w / 2 - door / 2 - 0.399)
        if s in ("bookie", "clinic"):
            xc = -w * 0.336
        if s == "cafe":
            xc = -w * 0.233
        if self.number == "054449":
            xc = 0.236
        if s == "aquatic":
            xc = w * 0.327
        if s == "shutter":
            for j in range(16):
                self.box(
                    0,
                    -0.14,
                    z + j * 0.154,
                    w - 0.625,
                    0.121,
                    0.149,
                    (106, 110, 109),
                    "paint",
                )
        else:
            opening(
                self,
                xc,
                0.173,
                z + 0.086,
                door,
                2.206,
                2 if door > 1.43 else 1,
                1,
                trim,
            )
            self.box(xc + 0.212, -0.323, z + 0.79, 0.054, 0.079, 0.381, ASH, "paint")
            self.box(xc, -0.26, z - 0.182, door + 0.22, 0.45, 0.191, ASH, "stone")
            for left, right in (
                (-w * 0.5 + 0.316, xc - door * 0.5 - 0.202),
                (xc + door * 0.5 + 0.202, w * 0.5 - 0.316),
            ):
                wid = right - left
                if wid < 0.258:
                    continue
                x = (left + right) * 0.5
                sill = 0.717 if s in ("peking", "loft", "cafe") else 0.384
                if s == "aquatic" and x < 0:
                    for j, text in enumerate(("FISH", "BIRDS", "REPTILES", "PETS")):
                        logo(
                            self,
                            text,
                            left + 1.655,
                            0.176,
                            z + 2.134 - 0.484 * j,
                            2.676,
                            0.381,
                            GOLD,
                            None,
                        )
                else:
                    opening(
                        self,
                        x,
                        0.145,
                        z + sill,
                        wid,
                        2.336 - sill,
                        max(1, round(wid / 1.486)),
                        1,
                        trim,
                    )
                self.box(x, -0.264, z + 1.977, wid, 0.072, 0.052, trim, "paint")
        height = 1.18 if s in ("aquatic", "carers", "shoe") else 0.724
        if self.label != "-":
            logo(
                self,
                self.label,
                0,
                0.293,
                z + 2.541 + height / 2,
                w - (0.716 if self.number == "454490" else 0.046),
                height,
                ink,
                band,
            )
        else:
            self.box(0, -0.214, z + 2.54, w - 0.088, 0.19, height, band, "paint")
        self.box(0, -0.127, z + 2.55 + height, w - 0.017, 0.37, 0.083, IRON, "paint")
        if s == "awning":
            for j in range(20):
                self.hood(
                    w * (j - 9.5) / 21,
                    w / 21,
                    z + 2.291,
                    0.899,
                    WHITE if j % 2 else DARK,
                )
        if s == "cafe":
            wood = (98, 70, 55)
            self.hood(0.55, w - 1.47, z + 2.312, 1.711, CHARCOAL)
            for x in (-0.651, 1.071, 2.831):
                y = -1.34
                level = self.surface(x, y)
                for t in (-0.473, 0.473):
                    self.box(
                        x + t, y, level - 0.191, 0.092, 1.364, 0.906, wood, "paint"
                    )
                    self.box(
                        x + t * 0.91,
                        y,
                        level + 0.423,
                        0.249,
                        1.405,
                        0.085,
                        wood,
                        "paint",
                    )
                self.box(x, y, level + 0.73, 0.65, 1.443, 0.089, wood, "paint")
            for x in (-1.48, 1.18, 3.802):
                self.box(
                    x,
                    -2.357,
                    self.surface(x, -2.357) - 0.155,
                    0.117,
                    0.115,
                    1.17,
                    wood,
                    "paint",
                )
            self.box(1.161, -2.368, z - 0.175, 5.3, 0.092, 0.891, wood, "paint")
        if self.number in ("259852", "054449", "454490", "018162", "454488"):
            x = -w * 0.5 + 0.413
            self.box(x, -0.565, z + 3.495, 0.07, 1.131, 0.069, IRON, "paint")
            self.box(x, -0.79, z + 2.93, 0.138, 0.68, 0.56, band, "paint")

    def bank(self):
        w = self.width
        z = self.base
        self.box(0, -0.045, z - 1.04, w, 0.126, 2.179, IVORY, "ashlar")
        for side in (-1, 1):
            x = side * 2.69
            self.box(x, -0.072, z + 1.032, 2.124, 0.195, 3.652, IVORY, "ashlar")
            opening(self, x, 0.212, z + 1.21, 1.711, 3.347, 1, 4, ASH)
            self.box(x, -0.177, z + 0.996, 2.32, 0.342, 0.178, IVORY, "ashlar")
            self.box(x, -0.147, z + 0.245, 1.213, 0.159, 0.587, ASH, "ashlar")
            x = side * 1.117
            self.box(x, -0.28, z - 0.337, 0.408, 0.589, 3.598, IVORY, "ashlar")
            for level in (-0.234, 2.87):
                self.box(x, -0.327, z + level, 0.523, 0.664, 0.409, ASH, "ashlar")
        for x in (-3.04, 0, 3.04):
            self.box(x, -0.088, z + 5.163, 2.396, 0.107, 0.567, IVORY, "ashlar")
        for y, h in [(0.13, 4.59), (0.241, 4.82), (0.14, 5.857)]:
            self.box(0, -y * 0.5, z + h, w + 0.039, y + 0.089, 0.134, IVORY, "ashlar")
        wood = (128, 82, 48)
        self.box(0, -0.138, z + 0.05, 1.944, 0.192, 3.56, wood, "paint")
        for side in (-1, 1):
            for height in (0.479, 1.784):
                self.box(
                    side * 0.462,
                    -0.257,
                    z + height,
                    0.641,
                    0.088,
                    1.015,
                    (146, 95, 59),
                    "paint",
                )
            self.box(side * 0.112, -0.347, z + 1.1, 0.046, 0.081, 0.323, GOLD, "paint")
        logo(self, "13", 0, 0.652, z + 3.415, 2.66, 0.362, DARK, IVORY)
        self.box(0, -0.21, z + 3.595, 2.27, 0.537, 0.951, IVORY, "ashlar")
        self.box(0, -0.317, z + 4.502, 2.842, 0.676, 0.205, ASH, "ashlar")
        self.box(0, -0.39, z - 0.198, 2.42, 0.851, 0.272, ASH, "stone")

    def club(self):
        w = self.width
        z = self.base
        wine = PALETTE["wine"]
        self.box(0, -0.064, z - 0.805, w, 0.178, 4.288, (122, 70, 57), "brick")
        for x in (-3.713, 0, 3.713):
            self.dormer(x, 1.932, 1.777, 0.393, False)
        for side in (-1, 1):
            x = side * (w / 2 - 0.892)
            self.box(x, -0.208, z - 0.426, 1.563, 0.211, 4.373, wine, "paint")
            self.box(x, -0.323, z + 0.064, 1.224, 0.164, 2.455, (78, 43, 34), "paint")
            for t in (-1, 1):
                self.box(x + 0.683 * t, -0.371, z, 0.172, 0.347, 3.381, wine, "paint")
            self.light(x, 0.089, z + 4.913, 0.774, 1.81, 1)
            self.box(x, -0.121, z + 6.937, 0.173, 0.181, 0.782, wine, "paint")
            x = side * 2.194
            self.box(x, -0.068, z + 0.903, 3.72, 0.316, 2.501, wine, "paint")
            opening(self, x, 0.286, z + 1.106, 3.476, 1.917, 3, 1, DARK)
            self.box(x, -0.41, z + 2.692, 3.542, 0.059, 0.088, DARK, "paint")
            self.box(x, -0.355, z + 3.223, 3.777, 0.902, 0.202, wine, "paint")
            self.box(x, -0.299, z + 3.47, 3.444, 0.816, 3.463, WHITE, "paint")
            self.light(x, 0.748, z + 4.391, 3.093, 2.252, 3)
            self.hood(x, 3.828, z + 7.089, 1.006, SLATE)
        logo(
            self, "WOOLSTON", 0.892 - w / 2, 0.601, z + 2.98, 1.677, 0.275, DARK, WHITE
        )
        logo(
            self,
            "SOCIAL CLUB",
            0.892 - w / 2,
            0.601,
            z + 2.697,
            1.677,
            0.275,
            DARK,
            WHITE,
        )

    def pub(self):
        z = self.base
        w = self.width
        red = PALETTE["scarlet"]
        self.box(0, -0.042, z + 2.44, w - 0.06, 0.126, 0.624, red, "paint")
        for x in (-5.582, -1.994, 1.534, 5.766):
            self.light(x, 0.071, z + 3.617, 1.086, 1.322, 1)
        for x in (-5.627, 1.738, 5.937):
            self.light(x, 0.066, z + 0.775, 1.09, 1.28, 1)
        for x in (-2.884, 3.898):
            opening(self, x, 0.099, z + 0.03, 1.026, 2.058, 1, 2, WHITE)
            self.box(x, -0.184, z + 0.039, 0.872, 0.066, 0.876, WHITE, "paint")
        logo(self, "VICTORIA", 0.063, 0.206, z + 2.792, 3.476, 0.463, WHITE, red)
        for x in (-5.141, 4.139):
            self.box(x, 3.816, 5.746, 0.771, 0.582, 2.022, CLAY, "brick")
            for t in (-0.17, 0.17):
                self.box(x + t, 3.816, 7.78, 0.177, 0.191, 0.317, TILES, "tile")
        self.box(-4.316, -0.856, z - 0.473, 5.847, 0.122, 1.251, IRON, "paint")
        self.box(4.211, -0.612, z + 3.452, 0.146, 1.31, 0.124, DARK, "paint")
        self.box(4.211, -0.983, z + 2.423, 0.151, 0.732, 1.111, IRON, "paint")

    def balcony(self, x, z):
        self.box(x, -0.606, z - 0.145, 2.63, 1.33, 0.156, IRON, "paint")
        for t in np.linspace(-1.265, 1.265, 12):
            self.box(x + t, -1.196, z, 0.028, 0.047, 0.983, IRON, "paint")
        for y in (0.327, 0.967):
            self.box(x, -1.196, z + y, 2.61, 0.054, 0.056, IRON, "paint")
            for side in (-1, 1):
                self.box(
                    x + side * 1.28, -0.591, z + y, 0.062, 1.233, 0.063, IRON, "paint"
                )

    def quay(self):
        w = self.width
        z = self.base
        s = self.style
        if s == "nursery":
            # Narrow strip of the preschool fronts the Breacon House block.
            self.box(0, -0.13, z - 0.417, w, 0.298, 5.506, IVORY, "paint")
            for x in (-5.427, -1.516, 2.821, 6.121):
                opening(self, x, 0.343, z + 1.577, 2.591, 0.83, 2, 1, ASH)
            logo(self, "YMCA", -5.488, 0.379, z + 3.98, 3.81, 0.826, DARK, None)
            logo(self, "NURSERY", -5.488, 0.38, z + 3.214, 3.621, 0.585, DARK, None)
            for x in (0.623, 3.872, 6.76):
                for h in (6.08, 8.79):
                    self.light(x, 0.083, h, 1.39, 1.423, 1)
            return
        if s == "supermarket":
            self.box(0, -0.139, z + 0.444, w, 0.42, 5.3, IVORY, "paint")
            for x in np.linspace(-w * 0.5 + 0.911, w * 0.5 - 0.91, 9):
                self.box(x, -0.321, z - 0.54, 0.207, 0.268, 6.611, IRON, "paint")
            for j in range(4):
                opening(
                    self,
                    -w / 2 + 2.977 + 4.362 * j,
                    0.457,
                    z + 0.162,
                    4.115,
                    3.112,
                    3,
                    1,
                    IRON,
                )
            self.box(0, -0.792, z + 3.609, w, 1.99, 0.344, IRON, "paint")
            logo(
                self,
                "LIDL",
                -8.841,
                0.657,
                z + 4.719,
                3.862,
                1.475,
                GOLD,
                PALETTE["navy"],
            )
            return
        if s == "library":
            self.angles.append((0, 0, 2.741))
            self.box(0, -0.073, z - 0.588, w, 0.208, 4.588, IVORY, "paint")
            opening(self, 0, 0.157, z + 0.196, w - 0.678, 2.856, 7, 1, IRON)
            logo(
                self,
                "WOOLSTON LIBRARY",
                0,
                0.367,
                z + 3.496,
                w - 0.16,
                0.653,
                WHITE,
                PALETTE["navy"],
            )
            for j in range(5):
                self.light(
                    2.518,
                    0.089 - (1.079 if j < 2 else 1.989 if j < 4 else 5.879),
                    4.306 + j * 2.805,
                    1.35,
                    1.677,
                )
            self.angles.pop()
            return
        if s == "apartments":
            for edge, (a, b) in enumerate(pairwise(self.q)):
                if edge == 2:
                    continue
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
                span = np.linalg.norm(b - a)
                if span > 2.22:
                    count = round(span / 3.145)
                    for j in range(3):
                        for i in range(count):
                            x = (i + 0.5 - count * 0.5) * span / count
                            if edge == 1 and i == 2 and j == 0:
                                opening(
                                    self, x, 0.106, z + 0.122, 1.616, 2.272, 2, 1, IRON
                                )
                            else:
                                self.light(
                                    x, 0.066, z + 0.831 + 3.023 * j, 1.402, 1.646, 2
                                )
                self.angles.pop()
            return
        count = 4 if self.number == "692981" else 5
        rise = (self.high - 4.21) / count
        self.box(0, -0.049, z - 0.423, w, 0.194, 4.413, IVORY, "paint")
        self.box(0, -0.049, self.high - rise, w, 0.211, rise + 0.083, IRON, "paint")
        self.box(
            -w * 0.153,
            -0.119,
            z + 0.057,
            3.115,
            0.339,
            self.high - z - 0.066,
            IVORY,
            "paint",
        )
        for j in range(count):
            for i, p in enumerate((-0.417, -0.26, -0.153, -0.018, 0.131, 0.281, 0.414)):
                x = p * w
                floor = 4.036 + j * rise
                if i == 2:
                    opening(self, x, 0.326, floor + 0.648, 2.316, 1.669, 1, 1, ASH)
                elif i in (3, 6):
                    opening(self, x, 0.147, floor + 0.144, 1.823, 2.189, 2, 1, IRON)
                    self.balcony(x, floor)
                else:
                    opening(self, x, 0.146, floor + 0.781, 1.14, 1.521, 1, 1, IRON)
        for x in (-w * 0.414, -w * 0.282):
            opening(self, x, 0.186, z + 1.443, 2.43, 0.84, 2, 1, IRON)
        opening(self, w * 0.195, 0.196, z + 0.237, w * 0.535, 3.131, 10, 1, IRON)
        self.box(w * 0.195, -0.613, z + 3.486, w * 0.571, 1.429, 0.133, IRON, "paint")

    def hip_end(self, shape):
        # Clipped corner at Keswick Road. The tiled end slope runs into the
        # ridge behind the street dormer. Carry the hip over the chamfer.
        prism(self, shape, -1.81, self.eave, self.wall, self.role, roof=None)
        left = (-1.467, self.peak, self.high)
        x, _ = self.q[0]
        x2, y2 = self.q[1]
        right = (x + (x2 - x) * self.peak / y2, self.peak, self.high)
        front = [(*p, self.eave) for p in (self.q[5], self.q[6], self.q[0])]
        rear = shape.intersection(sh.LineString([(-50, self.cut), (50, self.cut)]))
        a, b = sorted(rear.coords)
        self.poly([front[1], front[2], right, left], TILES, "tile")
        self.poly([front[0], front[1], left], TILES, "tile")
        self.poly([(*a, self.eave), front[0], left], TILES, "tile")
        self.poly([left, right, (*b, self.eave), (*a, self.eave)], TILES, "tile")
        self.poly([front[2], (*b, self.eave), right], self.wall, "paint")

    def trim(self):
        s = self.style
        w = self.width
        z = self.base
        if s == "stone":
            for i in range(5):
                x = w * (i - 2) / 4.117
                self.box(x, -0.102, z + 3.321, 0.226, 0.299, 4.758, ASH, "ashlar")
                for h in (3.242, 7.566):
                    self.box(x, -0.143, z + h, 0.436, 0.384, 0.219, IVORY, "ashlar")
            for h in (7.719, 8.03):
                self.box(0, -0.199, z + h, w + 0.148, 0.42, 0.179, ASH, "ashlar")
        if s == "bookie":
            red = PALETTE["scarlet"]
            self.poly(
                [
                    (x, -0.299, z + h)
                    for x, h in [
                        (-3.14, 2.548),
                        (2.439, 2.548),
                        (3.198, 3.254),
                        (-2.381, 3.254),
                    ]
                ],
                red,
                "paint",
            )
        if s == "carers":
            for t in (-1, 1):
                self.box(
                    t * 1.062, -0.071, z + 3.739, 0.088, 0.177, 0.536, IRON, "paint"
                )
            self.box(0, -0.153, z + 3.898, 0.234, 0.234, 0.211, WHITE, "paint")
        if s in ("cafe", "awning") or self.number == "054449":
            x = w / 2 - 0.573 if s == "awning" else -w / 2 + 0.586
            paint = (
                PALETTE["bronze"]
                if s == "awning"
                else WHITE
                if s == "cafe"
                else (102, 43, 79)
            )
            self.box(x, -0.289, z, 0.962, 0.139, 2.444, paint, "paint")
            for h in (0.264, 1.119):
                for dx in (-0.196, 0.196):
                    self.box(
                        x + dx,
                        -0.366,
                        z + h,
                        0.329,
                        0.042,
                        0.723,
                        ASH if s == "cafe" else DARK,
                        "paint",
                    )
            self.box(x + 0.338, -0.402, z + 0.93, 0.058, 0.069, 0.16, GOLD, "paint")
        if s == "shoe":
            self.box(w / 2 - 0.581, -0.292, z, 0.936, 0.16, 2.413, WHITE, "paint")
            for x in (-0.191, 0.191):
                self.box(
                    w / 2 - 0.581 + x,
                    -0.382,
                    z + 0.212,
                    0.271,
                    0.039,
                    1.588,
                    IVORY,
                    "paint",
                )
        if s == "club":
            for side in (-1, 1):
                x = side * (w / 2 - 0.892)
                self.ring(x, -0.333, z + 6.477, 0.074, 0.136, IRON, 16)
                self.box(
                    x, -0.23, z + 3.841, 1.112, 0.212, 0.619, PALETTE["wine"], "paint"
                )
        if self.pitch:
            x = 0.5 * w - 0.122
            self.box(
                x,
                -0.103,
                z + 3.42,
                0.081,
                0.128,
                max(0.21, self.eave - z - 3.451),
                IRON,
                "paint",
            )

    def generate(self):
        self.mass()
        self.trim()
        s = self.style
        if s == "bank":
            self.bank()
        elif s == "club":
            self.club()
        elif s == "inn":
            self.pub()
        elif s in ("apartments", "housing", "nursery", "library", "supermarket"):
            self.quay()
        else:
            self.frontage()
            self.upper()
            if s == "clinic":
                a, b = self.q[4:6]
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
                self.width = np.linalg.norm(b - a)
                self.upper()
                opening(
                    self,
                    0,
                    0.083,
                    self.base + 0.246,
                    self.width - 0.784,
                    2.29,
                    5,
                    1,
                    WHITE,
                )
                logo(
                    self,
                    self.label,
                    0,
                    0.259,
                    self.base + 3.012,
                    self.width - 0.194,
                    0.707,
                    PALETTE["navy"],
                    WHITE,
                )
                self.angles.pop()
                self.width = np.linalg.norm(self.q[4] - self.q[3])


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
