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
    "olive": (115, 115, 71),
    "primrose": (222, 205, 157),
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
            rear = (
                shape.intersection(sh.box(-90, self.cut, 90, 90))
                if self.number
                in (
                    "054459",
                    "054453",
                    "054452",
                    "454486",
                    "454487",
                    "018164",
                    "018163",
                )
                else shape.difference(shop)
            )
            if self.number == "054457":
                # Only the right-hand strip carries the upper ridge back
                # above the shallow fall to the one-storey bookshop tail.
                patch = rear.intersection(sh.box(0.278, 8.291, 5, 10.45))
                apron = rear.intersection(sh.box(-5, 8.29, 0.278, 10.45))
                prism(self, patch, -1.72, 7.28, CLAY, "brick", 1, 8.254, 0.476, SLATE)
                prism(self, apron, -1.72, 4.937, CLAY, "brick", 1, 8.254, 0.381, SLATE)
                self.body(rear.intersection(sh.box(-5, 10.45, 5, 25)), 4.182)
            elif self.number == "054458":
                self.body(rear.intersection(sh.box(-6, 8.11, 5, 9.533)), 2.657)
                self.body(rear.intersection(sh.box(-2, 9.533, 2.485, 12)), 6.953)
                # The eastern strip reads low in the 2024 survey.
                self.court(rear.intersection(sh.box(2.485, 9.533, 3.51, 12)), 1.423)
            elif self.number == "054460":
                self.body(rear.intersection(sh.box(-2.469, 8.16, 4, 15)), 6.998)
                prism(
                    self,
                    rear.intersection(sh.box(-4, 8.16, -2.469, 15)),
                    -2.141,
                    4.931,
                    CLAY,
                    "brick",
                    1,
                    8.215,
                    0.639,
                    SLATE,
                )
            elif self.number == "018159":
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

    def breacon(self):
        # This OSM polygon includes 2.76 m of pavement and the lower
        # shoulder at the party wall. Preserve the original plot datum.
        outline = self.shape
        apron = outline.intersection(sh.box(-19, -0.2, 19, 2.762))
        self.paving(apron)

        # Along the back, the 4.8 m roof stops at the private service
        # court. At the south shoulder the 10.6 m roof steps up at two
        # smaller enclosures. Keep the lateral wall and its parapet.
        for x0, x1, y0, y1, h in (
            (-19, -10.963, 2.762, 10.621, 10.647),
            (-10.963, 19, 2.762, 10.621, 16.487),
            (-19, -9.477, 10.621, 18.719, 10.647),
            (-9.477, 4.131, 10.621, 19.791, 16.487),
            (4.131, 19, 10.621, 18.483, 16.487),
            (-19, -9.477, 18.719, 26, 4.837),
            (-9.477, 4.131, 19.791, 26, 4.837),
            (11.798, 19, 18.483, 26, 4.827),
        ):
            self.body(outline.intersection(sh.box(x0, y0, x1, y1)), h)
        self.box(-11.721, 5.424, 10.561, 1.481, 2.915, 2.869, IRON, "paint")
        self.box(-10.108, 15.175, 10.579, 1.226, 2.457, 2.791, IRON, "paint")
        court = outline.intersection(sh.box(4.131, 18.483, 11.798, 28))
        self.paving(court)
        self.angles.append((0, 0, 2.762))
        z = self.base
        self.box(0.013, -0.078, z - 0.361, 25.814, 0.214, 4.797, IVORY, "paint")
        self.box(1.128, -0.042, 13.397, 23.421, 0.183, 3.078, IRON, "paint")
        # A recessed pale stair breaks the red elevations and separates
        # the two narrow service lights from the broad glazed shopfront.
        self.box(-4.096, -0.207, z - 0.317, 2.673, 0.439, 16.993, IVORY, "paint")
        for h in np.arange(0.379, 16.323, 0.164):
            self.box(-4.096, -0.425, h, 2.509, 0.035, 0.022, (169, 158, 139), "paint")
        for x in (-10.576, -7.295):
            opening(self, x, 0.208, z + 1.518, 2.486, 0.817, 2, 1, IRON)
        opening(self, 4.15, 0.217, z + 0.182, 13.567, 3.341, 10, 1, IRON)
        self.box(4.165, -0.717, z + 3.706, 13.711, 1.621, 0.163, IRON, "paint")
        for j in range(4):
            floor = 4.17 + j * 3.047
            opening(self, -4.096, 0.493, floor + 1.072, 1.022, 0.672, 1, 1, ASH)
            for i, x in enumerate(
                (-11.725, -9.272, -6.573, -1.367, 1.728, 4.682, 7.684, 10.761)
            ):
                if i == 0 and j >= 2:
                    continue
                if i in (3, 7) and j < 3:
                    opening(self, x, 0.131, floor + 0.166, 1.861, 2.217, 2, 1, IRON)
                    self.balcony(x, floor)
                else:
                    opening(self, x, 0.154, floor + 0.597, 1.159, 1.612, 1, 1, IRON)
        self.box(-3.285, -0.186, 1.811, 0.251, 0.16, 0.686, PALETTE["blue"], "paint")
        self.angles.pop()

    def shop_panel(self, x, w, d, z, h, glass=IRON, door=False):
        opening(self, x, d, z, w, h, 1, 1, glass)
        if door:
            self.box(x + 0.244, -d - 0.17, z + 0.762, 0.047, 0.069, 0.444, ASH, "paint")
            self.box(x, -d - 0.088, z - 0.227, w + 0.177, 0.388, 0.224, ASH, "stone")

    def shop_header(self, ink, band):
        z = self.base
        w = self.width
        self.box(0, -0.041, z - 0.613, w - 0.024, 0.126, 3.914, band, "paint")
        self.box(0, -0.087, z + 3.281, w - 0.036, 0.261, 0.126, IRON, "paint")
        if ink is not None:
            logo(self, self.label, 0, 0.247, z + 2.894, w - 0.091, 0.782, ink, band)

    def kookies(self):
        z = self.base
        # Autumn 2024 newsletter p13. Divided display, dark left door and
        # bright butterfly motifs below the sill. No artwork is copied.
        self.shop_header(IRON, WHITE)
        self.shop_panel(-1.766, 0.706, 0.172, z + 0.105, 2.232, CHARCOAL, True)
        opening(self, 0.456, 0.161, z + 0.611, 3.188, 1.808, 4, 1, WHITE)
        self.box(0.456, -0.298, z + 2.012, 3.217, 0.061, 0.052, IVORY, "paint")
        self.box(0.456, -0.169, z + 0.055, 3.194, 0.114, 0.461, (61, 166, 192), "paint")
        for j, col in enumerate(
            (GOLD, CLAY, PALETTE["purple"], GOLD, PALETTE["scarlet"], (116, 114, 175))
        ):
            x = -0.836 + j * 0.516
            for hand in (-1, 1):
                self.poly(
                    [
                        (x + hand * a, -0.248, z + b)
                        for a, b in (
                            (0.015, 0.244),
                            (0.198, 0.343),
                            (0.174, 0.438),
                            (0.075, 0.452),
                        )
                    ][::hand],
                    col,
                    "paint",
                )
                self.poly(
                    [
                        (x + hand * a, -0.248, z + b)
                        for a, b in (
                            (0.014, 0.267),
                            (0.118, 0.103),
                            (0.183, 0.162),
                            (0.122, 0.241),
                        )
                    ][::hand],
                    col,
                    "paint",
                )
            self.box(x, -0.251, z + 0.133, 0.028, 0.023, 0.211, IRON, "paint")
        for x, col in ((-0.709, CLAY), (0.221, PALETTE["blue"]), (1.15, CLAY)):
            self.ring(x, -0.317, z + 1.82, 0.105, 0.152, col, 13)
            for j in (0, 1):
                self.box(
                    x + j * 0.18,
                    -0.262,
                    z + 0.671,
                    0.129,
                    0.177,
                    0.209 + j * 0.115,
                    col,
                    "paint",
                )
        for x in (-1.028, 0.951):
            opening(self, x, 0.083, z + 4.024, 1.037, 1.642, 2, 1, IVORY)
        self.craft_roof()

    def electronics(self):
        z = self.base
        charcoal = (43, 43, 39)
        self.shop_header(None, charcoal)
        self.box(0, -0.137, z + 2.518, 5.655, 0.251, 0.784, charcoal, "paint")
        logo(
            self,
            "THE ELECTRONICS HUB",
            0,
            0.307,
            z + 2.916,
            3.628,
            0.518,
            (139, 191, 51),
            None,
        )
        for x, w in ((-1.617, 1.889), (1.184, 1.099)):
            self.shop_panel(x, w, 0.171, z + 0.192, 2.028, charcoal)
            self.box(x, -0.304, z + 0.289, w, 0.038, 0.732, IVORY, "paint")
            for rise in (0.478, 0.681, 0.897):
                self.box(x, -0.336, z + rise, w - 0.102, 0.038, 0.028, ASH, "paint")
        self.shop_panel(-0.019, 0.911, 0.165, z + 0.089, 2.154, charcoal, True)
        self.box(-0.418, -0.198, z + 2.242, 4.6, 0.262, 0.218, IRON, "paint")
        # Separate residential access with its own transom.
        self.box(2.296, -0.093, z + 0.024, 0.795, 0.178, 2.01, (28, 27, 27), "paint")
        self.box(2.296, -0.192, z + 0.884, 0.302, 0.076, 0.038, GOLD, "paint")
        opening(self, 2.296, 0.132, z + 2.022, 0.663, 0.365, 1, 1, IRON)
        for x in (-1.531, 1.009):
            opening(self, x, 0.097, z + 4.097, 1.093, 1.511, 1, 2, IVORY)
            self.box(x, -0.144, z + 3.932, 1.373, 0.242, 0.138, ASH, "ashlar")
            for side in (-0.615, 0.615):
                self.box(
                    x + side, -0.129, z + 4.024, 0.083, 0.174, 1.701, IVORY, "ashlar"
                )
                self.box(
                    x + side, -0.189, z + 4.243, 0.162, 0.209, 0.211, ASH, "ashlar"
                )

    def wearabouts(self):
        z = self.base
        self.shop_header(PALETTE["blue"], WHITE)
        for x, w in ((-2.998, 0.681), (2.811, 1.016)):
            self.shop_panel(x, w, 0.172, z + 0.085, 2.216, IVORY, True)
        opening(self, -0.161, 0.168, z + 0.426, 4.482, 1.895, 3, 1, IVORY)
        self.box(
            -0.161, -0.249, z + 0.053, 4.49, 0.148, 0.287, PALETTE["blue"], "paint"
        )
        for x in (-2.349, 2.213):
            self.box(
                x, -0.256, z - 0.055, 0.121, 0.133, 2.632, PALETTE["blue"], "paint"
            )
        # The projecting upper window has two angled cheeks beneath a
        # thin flat lid. The taller square in the roof is a separate dormer.
        self.box(0.089, -0.109, z + 3.594, 1.671, 0.269, 2.627, WHITE, "paint")
        for a, b, count in (
            ((-1.466, 0.016), (-0.826, -0.761), 1),
            ((-0.826, -0.761), (1.019, -0.761), 3),
            ((1.019, -0.761), (1.663, 0.016), 1),
        ):
            dx, dy = b[0] - a[0], b[1] - a[1]
            w = math.hypot(dx, dy)
            self.angles.append(
                (math.atan2(dy, dx), (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            )
            self.box(0, 0.051, z + 3.393, w, 0.142, 2.864, WHITE, "paint")
            self.light(0, 0.087, z + 3.722, w - 0.216, 2.186, count)
            self.angles.pop()
        for top, col in ((3.392, ASH), (6.263, SLATE)):
            self.poly(
                [
                    (x, y, z + top)
                    for x, y in (
                        (-1.686, 0.033),
                        (-0.942, -0.993),
                        (1.13, -0.993),
                        (1.884, 0.033),
                    )
                ],
                col,
                "tile",
            )
        opening(self, -2.74, 0.087, z + 3.839, 0.757, 1.619, 1, 1, WHITE)
        self.dormer(0.312, 1.407, 1.494, 0.611, False)

    def shutter_front(self):
        z = self.base
        self.shop_header(None, WHITE)
        self.box(-1.416, -0.119, z + 0.048, 0.833, 0.129, 2.243, (101, 58, 38), "paint")
        for y in (0.392, 1.096):
            self.box(-1.416, -0.204, z + y, 0.583, 0.047, 0.482, (119, 71, 41), "paint")
        self.box(-1.416, -0.189, z + 2.127, 0.309, 0.034, 0.089, DARK, "paint")
        for j in range(31):
            self.box(
                0.724,
                -0.148,
                z + j * 0.089,
                3.223,
                0.117,
                0.084,
                (104, 107, 111),
                "paint",
            )
        self.box(0.724, -0.186, z + 2.823, 3.26, 0.193, 0.211, IRON, "paint")
        self.box(0, -0.164, z + 3.112, 4.907, 0.226, 0.14, IVORY, "paint")
        opening(self, -0.019, 0.09, z + 3.731, 1.962, 1.715, 2, 1, WHITE)
        for x in np.linspace(-1.104, 1.066, 21):
            self.box(x, -0.421, z + 3.493, 0.057, 0.061, 0.879, (132, 109, 84), "paint")
        for h in (3.511, 4.351):
            self.box(-0.019, -0.421, z + h, 2.241, 0.065, 0.059, DARK, "paint")

    def beauty(self):
        z = self.base
        self.shop_header(None, IVORY)
        self.box(0, -0.091, z - 0.261, 5.585, 0.116, 2.688, CHARCOAL, "paint")
        self.box(0, -0.147, z + 2.571, 5.798, 0.17, 0.881, IVORY, "paint")
        logo(self, "LIMITLESS", -0.195, 0.276, z + 3.022, 2.316, 0.437, DARK, None)
        logo(self, "BEAUTY", 0.51, 0.274, z + 2.788, 1.002, 0.183, CHARCOAL, None)
        for dx in (-1.917, -1.529):
            self.ring(dx, -0.281, z + 2.991, 0.146, 0.232, DARK, 16)
        for x in (-1.651, 1.651):
            self.shop_panel(x, 1.889, 0.212, z + 0.164, 2.014, CHARCOAL)
            self.box(
                x, -0.351, z + 0.111, 1.871, 0.078, 0.839, (180, 177, 156), "paint"
            )
        self.shop_panel(0, 1.032, 0.212, z + 0.082, 2.098, CHARCOAL, True)
        self.box(0, -0.344, z + 2.324, 5.611, 0.127, 0.298, CHARCOAL, "paint")
        for x in (-1.406, 1.406):
            self.frame = CHARCOAL
            self.light(x, 0.093, z + 3.981, 1.211, 1.487, 2)

    def pharmacy(self):
        z = self.base
        self.shop_header(None, IVORY)
        self.box(0, -0.157, z + 2.541, 10.686, 0.252, 0.855, DARK, "paint")
        logo(self, "SUPERDRUG", -3.326, 0.34, z + 2.99, 3.243, 0.483, WHITE, None)
        self.shop_panel(-3.901, 1.261, 0.153, z + 0.071, 2.238, IVORY, True)
        for x, w in ((-4.92, 0.421), (-0.325, 5.441), (3.825, 2.291)):
            opening(
                self, x, 0.158, z + 0.297, w, 2.021, max(1, int(w / 1.222)), 1, IVORY
            )
        # The left bay beside No 13 is an actual light, unlike the blind
        # surrounds by No 19. Both ends are documented from the pavement.
        opening(self, -3.926, 0.112, z + 4.267, 1.044, 1.731, 1, 2, IVORY)
        for x in (-1.236, 1.347, 3.947):
            self.box(x, -0.065, z + 4.242, 1.234, 0.158, 1.763, ASH, "paint")
            self.box(x, -0.121, z + 4.27, 1.123, 0.095, 1.677, IVORY, "paint")

    def repairs(self):
        # The 2020 photograph records furniture signage. Only use its
        # upper facade and the shutter line. The occupier has changed.
        self.shop_header(IVORY, CHARCOAL)
        z = self.base
        opening(self, -0.627, 0.192, z + 0.341, 2.975, 1.943, 3, 1, CHARCOAL)
        self.shop_panel(1.607, 0.998, 0.181, z + 0.097, 2.197, CHARCOAL, True)
        self.box(0, -0.216, z + 2.397, 4.88, 0.337, 0.143, CHARCOAL, "paint")
        self.box(0, -0.164, z + 3.361, 5.009, 0.387, 0.187, IRON, "paint")
        self.angles.append((0, 0, 2.014))
        self.box(0, -0.018, 7.776, 4.981, 0.128, 0.204, IVORY, "paint")
        for x in (-1.32, 1.365):
            opening(self, x, 0.116, z + 4.199, 1.091, 1.613, 1, 2, WHITE)
        self.angles.pop()

    def pink_shop(self):
        self.shop_header(None, IVORY)
        z = self.base
        self.box(0, -0.159, z + 2.625, self.width - 0.048, 0.179, 0.674, WHITE, "paint")
        self.box(0, -0.133, z - 0.311, 0.274, 0.18, 3.012, IVORY, "paint")
        for x in (-2.441, 2.441):
            self.shop_panel(x - 1.543, 1.011, 0.175, z + 0.099, 2.323, ASH, True)
            opening(self, x + 0.626, 0.19, z + 0.218, 2.901, 2.199, 2, 1, IRON)
            opening(self, x, 0.101, z + 4.123, 1.432, 1.674, 2, 1, IVORY)
        self.box(-0.305, -0.116, z + 3.381, 0.068, 0.199, 3.749, DARK, "paint")

    def laundrette(self):
        z = self.base
        self.shop_header(IRON, IVORY)
        opening(self, -1.326, 0.189, z + 0.328, 2.328, 1.954, 2, 1, WHITE)
        self.shop_panel(0.596, 0.936, 0.161, z + 0.085, 2.223, IVORY, True)
        opening(self, 1.959, 0.189, z + 0.328, 1.163, 1.954, 1, 1, WHITE)
        for x in (-1.326, 1.959):
            self.box(
                x,
                -0.261,
                z + 1.961,
                2.331 if x < 0 else 1.161,
                0.077,
                0.039,
                FRAME,
                "paint",
            )
        for x in (-1.437, 1.152):
            opening(self, x, 0.099, z + 3.867, 1.182, 1.712, 1, 2, IVORY)
        self.box(0, -0.038, self.eave - 0.074, self.width, 0.189, 0.131, IRON, "paint")

    def corner_bank(self):
        # The Lloyds photograph sees five windows on Victoria Road and
        # four on the Portsmouth return. Both meet the canted entrance.
        stone = (209, 184, 144)
        cap = (226, 209, 175)
        self.body(self.shape, self.high)
        for edge, count in ((7, 5), (6, 1), (5, 4)):
            a, b = self.q[edge : edge + 2]
            span = np.linalg.norm(b - a)
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            # Continuous base, fascia, dentils, parapet and pierced rail.
            for h, ht, d, col in (
                (-0.74, 1.05, 0.183, stone),
                (0.31, 0.118, 0.221, cap),
                (3.59, 0.535, 0.178, stone),
                (3.53, 0.10, 0.21, cap),
                (4.06, 0.116, 0.208, cap),
                (7.44, 0.186, 0.241, stone),
                (7.615, 0.135, 0.353, cap),
                (7.74, 0.112, 0.219, stone),
                (8.29, 0.121, 0.207, cap),
            ):
                offset = 0.635 if edge == 5 and h < 0.5 else 0.0
                self.box(
                    offset,
                    -d * 0.5,
                    h,
                    span + 0.044 - 2 * offset,
                    d + 0.023,
                    ht,
                    col,
                    "ashlar",
                )
            for x in np.linspace(
                -span / 2 + 0.207, span / 2 - 0.207, round(span / 0.325)
            ):
                self.box(x, -0.119, 7.313, 0.128, 0.173, 0.148, cap, "ashlar")
            for side in (-1, 1):
                x = side * (span / 2 - 0.313)
                self.box(x, -0.048, 7.776, 0.65, 0.257, 0.533, stone, "ashlar")
                low = 2.469 if edge == 5 and side == -1 else 0.302
                self.box(
                    x, -0.036, low, 0.632, 0.221, 7.452 - low, (150, 131, 102), "ashlar"
                )
                for lo, hi, n in ((0.396, 3.53, 9), (4.146, 7.387, 9)):
                    for z in np.linspace(lo, hi, n, endpoint=False):
                        if z < low:
                            continue
                        self.box(
                            x,
                            -0.116,
                            z,
                            0.673,
                            0.151,
                            (hi - lo) / n - 0.019,
                            stone,
                            "ashlar",
                        )
            if edge == 5:
                self.box(0, -0.133, 0.329, 0.705, 0.155, 7.112, stone, "ashlar")
            if edge == 7:
                self.box(0, -0.142, 0.278, 1.764, 0.106, 7.174, stone, "ashlar")
                self.box(0, -0.088, 7.766, 1.819, 0.279, 0.54, stone, "ashlar")
                self.box(0, -0.231, 7.864, 1.317, 0.052, 0.331, cap, "ashlar")
            for x in np.linspace(
                -span / 2 + 0.765,
                span / 2 - 0.765,
                max(5, round((span - 1.53) / 0.259)),
            ):
                if edge == 7 and abs(x) < 0.974:
                    continue
                self.box(x, -0.091, 7.826, 0.102, 0.119, 0.498, stone, "ashlar")
                self.box(x, -0.091, 7.913, 0.142, 0.149, 0.137, cap, "ashlar")
            for j in range(count):
                x = ((j + 0.5) / count - 0.5) * (span - 1.372)
                if edge == 5:
                    x = (-3.139, -1.48, 1.085, 3.243)[j]
                for upper in (True, False):
                    if edge == 6 and not upper:
                        continue
                    # Former cash bays are only documented historically.
                    low = 4.805 if upper else (2.047 if edge == 7 and j == 3 else 1.166)
                    h = 1.86 if upper else 3.188 - low
                    self.box(
                        x, -0.145, low - 0.139, 1.427, 0.154, h + 0.274, stone, "ashlar"
                    )
                    opening(
                        self, x, 0.239, low, 1.159, h, 3, 4 if h > 1.34 else 2, IVORY
                    )
                    self.box(
                        x, -0.189, low + h + 0.089, 1.528, 0.333, 0.095, cap, "ashlar"
                    )
                    self.box(x, -0.192, low - 0.165, 1.497, 0.348, 0.101, cap, "ashlar")
                    if upper or h < 1.34:
                        continue
                    for s in (-1, 1):
                        self.box(
                            x + s * 0.553,
                            -0.196,
                            low - 0.395,
                            0.15,
                            0.255,
                            0.237,
                            stone,
                            "ashlar",
                        )
            if edge == 6:
                # Portal with recessed timber leaf, fanlight and bowed hood.
                self.box(0, -0.219, -0.208, 1.785, 0.139, 3.378, stone, "ashlar")
                self.box(0, -0.302, 0.034, 1.325, 0.121, 2.324, (64, 48, 37), "paint")
                opening(self, 0, 0.322, 2.475, 1.377, 0.505, 3, 1, (114, 86, 61))
                for s in (-1, 1):
                    self.box(
                        s * 1.012, -0.294, -0.296, 0.334, 0.553, 3.612, stone, "ashlar"
                    )
                    self.box(
                        s * 1.012, -0.326, 3.042, 0.456, 0.616, 0.259, cap, "ashlar"
                    )
                    self.box(
                        s * 0.312,
                        -0.385,
                        0.302,
                        0.46,
                        0.056,
                        1.805,
                        (84, 60, 40),
                        "paint",
                    )
                    self.box(
                        s * 0.096, -0.427, 0.917, 0.043, 0.065, 0.341, GOLD, "paint"
                    )
                self.box(0, -0.491, -0.446, 1.857, 0.678, 0.466, ASH, "stone")
                self.box(0, -0.856, -0.402, 2.044, 0.349, 0.311, ASH, "stone")
                self.box(0, -0.403, 3.207, 2.506, 0.74, 0.161, cap, "ashlar")
                for x in np.linspace(-1.2, 1.2, 17):
                    z = 3.693 - 0.374 * (x / 1.2) ** 2
                    self.box(x, -0.279, 3.31, 0.151, 0.493, z - 3.184, stone, "ashlar")
                    self.box(x, -0.413, z, 0.153, 0.787, 0.119, cap, "ashlar")
            self.angles.pop()
        # Two raised plant enclosures in the May 2024 last returns.
        for x, y, w, d in ((-10.49, 9.93, 1.85, 2.088), (3.041, 15.363, 0.871, 2.29)):
            self.box(x, y, 7.711, w, d, 1.346, self.wall, "brick")
            self.box(x, y, 9.043, w + 0.149, d + 0.127, 0.145, ASH, "stone")

    def lidl(self):
        """Surveyed 2024 mono-pitch. The entrance is cut back on a diagonal."""
        from precinct_gallery import sign

        spec = REGISTER["way/23230406"]
        yaw = spec["axis_rotation_rad"]
        cs, sn = math.cos(yaw), math.sin(yaw)
        axes = np.array([[cs, -sn], [sn, cs]])
        p = np.asarray(spec["solid_rings"][0])
        q = (p - self.origin) @ np.stack([self.u, self.v], axis=1)
        # The original outline includes a strip now paved beside the store.
        self.paving(
            self.shape.buffer(-0.459, join_style="mitre").difference(sh.Polygon(q))
        )
        self.angles.append((yaw, 0, 0))
        outline = sh.Polygon(q @ axes)
        shade = (199, 198, 186)
        metal = (63, 69, 73)
        dark = (34, 42, 48)
        b = self.box

        def top(x):
            return 6.905 - 0.0623 * x

        prism(
            self,
            outline,
            -1.411,
            top(-18.343),
            shade,
            "paint",
            0,
            -18.343,
            0.0623,
            (134, 139, 140),
        )

        # Flush tinted glazing with a continuous dark transom. The fall
        # in the head follows the same 1:16 roof as the point cloud.
        def screen(left, right, y):
            self.poly(
                [
                    (left, y, 0.491),
                    (right, y, 0.491),
                    (right, y, top(right) - 0.174),
                    (left, y, top(left) - 0.174),
                ],
                (87, 103, 119),
                "glass",
            )
            self.poly(
                [
                    (left, y - 0.063, top(left) - 0.546),
                    (right, y - 0.063, top(right) - 0.546),
                    (right, y - 0.063, top(right) + 0.079),
                    (left, y - 0.063, top(left) + 0.079),
                ],
                (193, 194, 194),
                "paint",
            )
            for x in np.linspace(left, right, 23):
                b(x, y - 0.077, -0.306, 0.103, 0.174, top(x) - 0.202, dark, "paint")
            b(
                (left + right) / 2,
                y - 0.094,
                3.571,
                right - left,
                0.217,
                0.193,
                dark,
                "paint",
            )
            b(
                (left + right) / 2,
                y - 0.036,
                -0.984,
                right - left,
                0.107,
                1.539,
                metal,
                "paint",
            )

        screen(-13.785, 19.462, 1.194)
        # Short return, white paneled side and thin strip of clerestory.
        self.angles.append((-math.pi / 2, -18.156, 6.593))
        for i in range(8):
            b(-28.821, -0.038, 0.672 + i * 0.911, 58.422, 0.121, 0.872, shade)
            b(-28.824, -0.074, 0.654 + i * 0.911, 58.425, 0.063, 0.017, (136, 139, 138))
        for i in range(15):
            b(-1.585 - i * 3.866, -0.063, 0.439, 0.034, 0.019, 7.201, (129, 132, 128))
        b(-22.452, -0.114, 4.625, 26.971, 0.077, 1.126, metal)
        for x in np.arange(-35.394, -9.111, 1.691):
            b(x, -0.143, 4.731, 1.602, 0.074, 0.919, (81, 90, 94), "glass")
        b(-0.158, -0.173, 0.119, 2.271, 0.243, 7.387, dark, "paint")
        self.angles.pop()
        # Recessed entrance across the clipped corner, with a glazed
        # return and a pair of free-standing guards at the door.
        self.angles.append((-math.pi / 4, -15.97, 3.439))
        b(0, -0.046, 0.189, 6.191, 0.137, 7.571, dark, "paint")
        opening(self, 0, 0.146, 0.505, 5.961, 6.913, 5, 2, metal)
        b(0, -0.194, 3.538, 6.316, 0.373, 0.208, dark)
        opening(self, 0.503, 0.246, 0.462, 3.08, 2.719, 2, 1, dark)
        for xx in (-2.113, 2.447):
            b(xx, -0.375, -0.087, 0.121, 0.122, 1.424, metal)
        self.angles.pop()

        def board(x, y, z, w):
            b(x, y, z - w * 0.5, w, 0.233, w, (28, 64, 123), "paint")
            pts = np.arange(36) * math.tau / 36
            self.poly(
                [
                    (
                        x + 0.436 * w * math.cos(t),
                        y - 0.131,
                        z + 0.436 * w * math.sin(t),
                    )
                    for t in pts
                ],
                GOLD,
                "paint",
            )
            sign(self, "LIDL", x, -y + 0.147, z, w * 0.738, w * 0.183, (27, 47, 87))

        board(-10.776, 1.046, 5.654, 3.049)
        self.angles.append((-math.pi / 2, -18.154, 7.388))
        board(0.212, -0.235, 5.619, 2.728)
        self.angles.pop()
        b(19.417, 32.919, 5.609, 0.22, 63.041, 0.217, metal)
        self.angles.pop()

    def north_deck(self, x, z):
        b = self.box
        width = 4.108 if x < 0 else 5.844
        if x > 0:
            x += 0.797
            # The four outer decks project beyond the end wall.
            b(8.844, 1.201, z - 0.151, 1.731, 2.402, 0.179, IRON)
            for t in (0, 0.614, 1.215, 1.811, 2.39):
                b(9.677, t, z, 0.047, 0.047, 1.097, CHARCOAL)
            b(9.678, 1.194, z + 1.072, 0.062, 2.453, 0.057, CHARCOAL)
        b(x, -0.778, z - 0.151, width, 1.739, 0.179, IRON)
        b(x, -1.573, z + 0.026, width, 0.072, 1.044, (77, 96, 107), "glass")
        for t in np.linspace(x - width * 0.5, x + width * 0.5, 7):
            b(t, -1.627, z, 0.041, 0.082, 1.11, CHARCOAL)
        for h in (0.146, 1.08):
            b(x, -1.63, z + h, width, 0.073, 0.064, CHARCOAL)
            for side in (-1, 1):
                b(x + side * width * 0.5, -0.846, z + h, 0.051, 1.649, 0.058, CHARCOAL)

    def library_corner(self):
        """The north face is the main entrance, below five upper floors."""
        from precinct_gallery import sign

        b = self.box
        brick = (158, 82, 53)
        pale = (170, 164, 134)
        trim = (62, 68, 74)
        # The apron between existing road and library widens to the east.
        # Keep the adjacent Breacon polygon and shared party edge.
        angle = -0.071
        self.angles.append((angle, 0, 2.484))
        cs, sn = math.cos(angle), math.sin(angle)
        a = (self.q - [0, 2.484]) @ np.array([[cs, -sn], [sn, cs]])
        p = sh.Polygon(a)
        body = p.intersection(sh.box(-8.285, 0, 8.098, 13))
        prism(self, body, -1.076, 19.317, brick, "brick", roof=SLATE)
        # Full-height render link and the library's deep white horizontal band.
        b(2.197, -0.033, 4.233, 3.841, 0.143, 14.967, pale, "paint")
        b(0.002, -0.769, 3.19, 16.702, 1.708, 1.227, IVORY, "paint")
        opening(self, -0.747, 0.151, 0.161, 12.198, 2.949, 12, 1, trim, (77, 99, 105))
        opening(self, 1.034, 0.228, 0.155, 2.981, 2.583, 2, 1, trim)
        for dx in (0.848, 1.22):
            b(dx, -0.453, 0.904, 0.036, 0.046, 0.692, IVORY)
        for dx, word in ((-0.713, "WOOLSTON"), (2.842, "LIBRARY")):
            b(dx, -0.307, 0.13, 0.347, 0.135, 2.899, trim)
            for j, c in enumerate(word):
                sign(self, c, dx, 0.397, 2.615 - j * 0.31, 0.223, 0.219, WHITE)
        # Small contrasting cabinet and plaques on the brick pier.
        b(-7.349, -0.107, 1.16, 0.481, 0.219, 0.511, (171, 167, 51), "paint")
        b(-7.349, -0.228, 1.233, 0.329, 0.066, 0.322, (72, 109, 68), "paint")
        b(-7.351, -0.093, 1.952, 0.342, 0.196, 0.257, WHITE)
        b(-7.891, -0.087, 1.575, 0.229, 0.189, 0.342, WHITE)
        for i in range(5):
            z = 4.331 + i * 2.934
            for x in (-4.791, 5.928):
                opening(self, x, 0.132, z + 0.163, 2.279, 2.283, 2, 1, IRON)
                if i >= 1:
                    self.north_deck(x, z)
            for x, d in ((-1.728, 0.131), (1.911, 0.174)):
                opening(self, x, d, z + 0.913, 1.013, 0.879, 1, 1, IRON)
        self.angles.append((-math.pi / 2, -8.277, 1.755))
        opening(self, 0, 0.059, 0.282, 3.007, 2.715, 3, 1, trim)
        b(0.056, -0.286, 3.176, 3.513, 0.719, 1.249, IVORY)
        for i in range(5):
            for x in (-0.876, 0.758):
                opening(self, x, 0.065, 4.962 + i * 2.934, 0.756, 1.384, 1, 1, trim)
        self.angles.pop()
        self.angles.pop()
        self.paving(
            self.shape.difference(
                sh.Polygon(
                    np.asarray(body.exterior.coords) @ np.array([[cs, sn], [-sn, cs]])
                    + [0, 2.484]
                )
            )
        )

    def victoria35(self):
        """Four shops, one continuous residential facade and seven upper decks."""
        from precinct_gallery import sign

        i = 259848 - int(self.number)
        b = self.box
        width = self.width
        x0 = (3.207, 9.718, 16.283, 22.921)[i]
        low = 12.296 - self.z
        floor = 18.721 - self.z
        high = 22.109 - self.z
        brick = (78, 57, 49)
        white = (209, 202, 183)
        blue = (26, 80, 128)
        barrier = (66, 62, 54)
        gun = (52, 49, 49)
        cut = self.cut if i >= 2 else 32.826
        self.body(self.shape.intersection(sh.box(-12, 0, 12, cut)), floor)
        if i >= 2:
            self.body(
                self.shape.intersection(sh.box(-12, cut, 12, 40)), 15.834 - self.z
            )
        body = self.shape.intersection(sh.box(-12, 1.521, 12, cut))
        prism(self, body, floor - 0.138, high, white, "paint", roof=SLATE)
        b(0, -0.024, low + 3.394, width, 0.135, 3.777, white)
        b(0, 1.493, high - 0.393, width - 0.132, 0.167, 0.342, white)
        b(0, 1.493, high - 0.072, width - 0.111, 0.174, 0.078, gun)
        left = 0.753 if i == 0 else 0
        right = 0.793 if i == 3 else 0
        mid = (left - right) * 0.5
        span = width - left - right
        for h in (3.11, 5.969):
            b(mid, -0.191, low + h, span, 0.406, 0.351, blue)
        # Upper windows cross the retail division above Unit 3.
        for h in (4.058, 4.696, 5.334):
            b(mid, -0.097, low + h, span, 0.032, 0.032, (154, 148, 139))
        for x in (2.156, 5.174, 9.084, 12.986, 16.905, 20.806, 23.643):
            if abs(x - x0) < width * 0.5:
                x -= x0
                opening(self, x, 0.162, low + 3.594, 1.282, 2.262, 2, 1, IVORY)
                b(x, -0.292, low + 4.078, 1.322, 0.053, 0.072, IVORY)
        b(0, 0.061, floor + 0.725, width, 0.345, 0.056, barrier)
        for h in (0.852, 1.03, 1.212):
            b(0, 0.057, floor + h, width, 0.042, 0.031, barrier)
        for x in np.arange(7) * 3.69 + 2.086:
            if abs(x - x0) < width * 0.5:
                x -= x0
                opening(self, x, -1.45, floor + 0.194, 3.188, 2.537, 4, 1, IVORY)
                b(x, 1.327, floor + 2.192, 3.241, 0.076, 0.068, IVORY)
                b(x, 0.052, floor + 0.725, 0.043, 0.048, 0.541, barrier)
        for x in np.arange(6) * 3.69 + 3.916:
            if abs(x - x0) < width * 0.5:
                b(x - x0, 0.859, floor - 0.045, 0.172, 1.446, 3.061, white)
                b(x - x0, 0.841, floor + 3.006, 0.222, 1.502, 0.078, barrier)
        if left or right:
            x = -(width - left) * 0.5 if left else (width - right) * 0.5
            b(x, -0.142, -0.609, left + right, 0.324, low + 3.942, brick, "brick")
        pink = (156, 91, 135)
        black = (51, 43, 46)
        trim = (gun, gun, pink, gun)[i]
        yellow = (240, 185, 52)
        fascia = (black, white, (235, 190, 58), (172, 39, 29))[i]
        b(mid, -0.146, low + 2.341, span, 0.304, 0.784, fascia)
        b(mid, -0.154, low + 2.215, span, 0.327, 0.119, trim)
        # Left entrance and display remain separate lights.
        l = mid - span * 0.5
        door = l + 1.119
        bottom = self.surface(door, -0.3) + 0.133
        b(l + 0.063, -0.101, -0.271, 0.127, 0.261, low + 3.391, ASH)
        opening(self, door, 0.119, bottom, 1.639, low + 2.169 - bottom, 2, 1, trim)
        opening(
            self,
            l + span * 0.5 + 1.004,
            0.116,
            bottom + 0.111,
            span - 2.343,
            low + 2.053 - bottom,
            2,
            1,
            trim,
        )
        for x in (door - 0.084, door + 0.084):
            b(x, -0.293, bottom + 0.82, 0.035, 0.043, 0.398, IVORY)
        z = low + 2.726
        if i == 0:
            sign(self, "BEAUTY ENHANCED", mid, 0.312, z, 4.135, 0.246, IVORY)
        elif i == 1:
            b(mid, -0.335, z - 0.259, 3.159, 0.134, 0.509, (45, 72, 52))
            sign(self, "SUB", mid - 0.752, 0.412, z, 1.361, 0.34, WHITE)
            sign(self, "WAY", mid + 0.715, 0.412, z, 1.413, 0.34, yellow)
            b(mid + 2.156, -0.588, z - 0.236, 0.178, 1.038, 0.456, IVORY)
            for s in (-1, 1):
                b(
                    mid + 2.156 + s * 0.093,
                    -0.594,
                    z - 0.123,
                    0.015,
                    0.496,
                    0.192,
                    yellow,
                )
        elif i == 2:
            sign(
                self,
                "FARPLACE ANIMAL RESCUE",
                mid - 0.29,
                0.316,
                z,
                4.584,
                0.293,
                black,
            )
            sign(self, "CHARITY SHOP", mid + 2.542, 0.316, z, 0.953, 0.124, black)
            for j in range(4):
                b(
                    l + 2.728 + j * 0.938,
                    -0.271,
                    low + 1.667,
                    0.812,
                    0.034,
                    0.413,
                    yellow,
                )
            for x in (door - 0.422, door + 0.422):
                b(x, -0.226, bottom, 0.755, 0.052, 0.496, pink)
            b(l + 0.27, -0.237, low + 1.857, 0.199, 0.138, 0.151, IVORY)
        else:
            b(mid - 1.24, -0.319, z - 0.224, 2.334, 0.065, 0.437, (35, 76, 110))
            sign(self, "GREGGS", mid - 0.989, 0.36, z, 1.602, 0.293, WHITE)
            for x in (-2.241, -2.071):
                for h in (-0.153, 0.022):
                    b(mid + x, -0.363, z + h, 0.139, 0.028, 0.135, yellow)
            sign(self, "OUTLET", mid + 1.114, 0.313, z, 2.035, 0.33, WHITE)
            b(door, -0.261, low + 1.911, 1.953, 0.064, 0.218, gun)

    def strands_pair(self):
        """The salon and fish bar share one ridge, with different roof additions."""
        from precinct_gallery import sign

        b = self.box
        salon = self.number == "259859"
        width = self.width
        wall = (208, 197, 171) if salon else (219, 217, 212)
        slate = (69, 68, 68)
        lip = (47, 44, 43)
        tile = (112, 62, 47)
        top = 20.369 - self.z
        cut = 8.041 if salon else 8.64
        ridge = 3.812
        slope = 0.712
        first = self.shape.intersection(sh.box(-9, 0, 9, cut))
        rear = self.shape.intersection(sh.box(-9, cut, 9, 15.62 if not salon else 27))
        prism(
            self, first, -1.119, top, wall, axis=1, ridge=ridge, rise=slope, roof=slate
        )
        # Measured eave projects over the historic map line. Keep ground aligned.
        for side in (-1, 1):
            b(
                side * (width * 0.5 - 0.033),
                -0.147,
                17.253 - self.z,
                0.052,
                0.293,
                0.089,
                IVORY,
            )
        self.poly(
            [
                (x, y, top - (ridge - y) * slope + 0.009)
                for x, y in (
                    (-width * 0.5, -0.741),
                    (width * 0.5, -0.741),
                    (width * 0.5, 0.017),
                    (-width * 0.5, 0.017),
                )
            ],
            slate,
            "tile",
        )
        b(0, -0.723, 17.063 - self.z, width, 0.111, 0.114, lip)
        b(0, -0.136, 17.188 - self.z, width, 0.293, 0.315, wall)
        b(-width * 0.5 + 0.061, -0.084, -0.435, 0.084, 0.118, 17.88 - self.z, lip)
        if salon:
            prism(
                self, rear, -1.119, 17.364 - self.z, (154, 85, 61), "brick", roof=slate
            )
            # Red cheeks to the smaller front dormer and a wide rear loft box.
            b(0.358, 1.957, 18.209 - self.z, 1.529, 1.971, 1.391, tile)
            b(0.359, 1.918, 19.571 - self.z, 1.702, 2.127, 0.103, IVORY)
            b(0.359, 1.915, 19.659 - self.z, 1.731, 2.138, 0.048, lip)
            opening(self, 0.357, -0.93, 18.491 - self.z, 1.229, 0.925, 2, 1, IVORY)
            b(0.312, 5.873, 17.874 - self.z, 4.216, 2.311, 1.887, tile)
            b(0.309, 5.883, 19.749 - self.z, 4.318, 2.403, 0.103, IVORY)
            opening(self, -0.316, 0.068, 15.091 - self.z, 1.173, 1.297, 2, 1, IVORY)
            b(1.178, -0.09, 16.249 - self.z, 0.091, 0.149, 0.218, (167, 146, 107))
            b(0, -0.083, -0.289, width, 0.164, 14.473 - self.z, IVORY)
            b(0, -0.146, 13.982 - self.z, width, 0.31, 0.826, (185, 182, 182))
            b(0, -0.178, 14.778 - self.z, width, 0.389, 0.093, IVORY)
            for x in (-2.308, 2.294):
                b(x, -0.117, -0.17, 0.266, 0.289, 14.927 - self.z, IVORY)
                b(x, -0.199, 13.934 - self.z, 0.448, 0.328, 0.127, IVORY)
            # The blue oval and white grid, right-hand single entrance and step.
            navy = (27, 40, 94)
            z = 14.377 - self.z
            for j in range(24):
                a, c = math.pi * j / 12, math.pi * (j + 1) / 12
                self.poly(
                    [
                        (0, -0.319, z),
                        (0.943 * math.cos(a), -0.319, z + 0.318 * math.sin(a)),
                        (0.943 * math.cos(c), -0.319, z + 0.318 * math.sin(c)),
                    ],
                    navy,
                    "paint",
                )
            sign(self, "STRANDS", 0, 0.333, z, 1.341, 0.173, WHITE)
            opening(self, -0.842, 0.152, 11.655 - self.z, 2.298, 2.176, 5, 4, IVORY)
            opening(self, 1.388, 0.165, 11.284 - self.z, 0.984, 2.539, 2, 4, IVORY)
            for x in (0.587, 2.048):
                opening(self, x, 0.143, 11.657 - self.z, 0.369, 2.174, 1, 4, IVORY)
            b(1.384, -0.206, 11.258 - self.z, 1.028, 0.26, 0.352, IVORY)
            b(
                1.396,
                -0.249,
                self.surface(1.396, -0.39) - 0.13,
                1.286,
                0.487,
                11.32 - self.z - self.surface(1.396, -0.39),
                ASH,
            )
            b(0.982, -0.323, 12.123 - self.z, 0.041, 0.044, 0.447, lip)
        else:
            prism(
                self, rear, -1.226, 16.572 - self.z, (146, 74, 56), "brick", roof=slate
            )
            prism(
                self,
                self.shape.intersection(sh.box(-9, 15.62, 9, 33)),
                -1.191,
                14.991 - self.z,
                (153, 88, 73),
                "brick",
                roof=slate,
            )
            # The opposite roof has a flush rooflight and a chimney at the join.
            for delta, size, c in ((0.06, 1, lip), (0.091, 0.813, (89, 105, 115))):
                self.poly(
                    [
                        (
                            0.425 + x * size,
                            1.397 + y * size,
                            top - (ridge - 1.397 - y * size) * slope + delta,
                        )
                        for x, y in (
                            (-0.47, -0.462),
                            (0.47, -0.462),
                            (0.47, 0.462),
                            (-0.47, 0.462),
                        )
                    ],
                    c,
                    "paint",
                )
            b(-2.079, 3.08, 18.763 - self.z, 0.527, 1.202, 2.353, wall)
            b(-2.078, 3.08, 21.028 - self.z, 0.616, 1.367, 0.227, lip)
            for y in (2.67, 3.084, 3.497):
                b(
                    -2.078,
                    y,
                    21.172 - self.z,
                    0.216,
                    0.225,
                    0.438,
                    (154, 101, 69),
                    "brick",
                )
            opening(self, 0.694, 0.062, 14.817 - self.z, 1.064, 1.962, 1, 1, IVORY)
            b(0.694, -0.179, 16.284 - self.z, 1.127, 0.055, 0.078, IVORY)
            b(0, -0.098, -0.363, width - 0.132, 0.232, 14.317 - self.z, lip)
            b(0, -0.169, 13.822 - self.z, width - 0.063, 0.381, 0.911, (34, 39, 42))
            sign(
                self,
                "GOLDEN FISH BAR",
                0,
                0.379,
                14.296 - self.z,
                width - 0.422,
                0.358,
                (206, 229, 240),
            )
            high = 13.713 - self.z
            bottom = self.surface(0, -0.27) + 0.028
            b(0, -0.269, bottom, width - 0.683, 0.154, high - bottom, (56, 124, 173))
            for t in np.arange(bottom + 0.064, high, 0.118):
                b(0.001, -0.351, t, width - 0.707, 0.024, 0.027, (40, 97, 137))
            for x in (-1.947, 1.947):
                b(x, -0.259, -0.169, 0.124, 0.196, 14.086 - self.z, ASH)

    def craft_roof(self, florist=False):
        lip = (74, 71, 68)
        for i, x in enumerate((-1.401, 1.179) if florist else (-1.104, 1.466)):
            c = (123, 64, 49) if florist else (61, 71, 79)
            front = 0.938 if florist else 0.76
            width = (1.143 if i == 0 else 0.923) if not florist else 1.161
            base = 18.238 - self.z
            length = 3.647 - front
            self.box(x, front + 0.5 * length, base, width, length, 1.998, c)
            opening(
                self,
                x,
                0.046 - front,
                base + 0.493,
                width - 0.25,
                1.38,
                2 if florist else 1,
                1,
                IVORY,
            )
            rim = sh.box(
                x - width * 0.5 - 0.081, front - 0.131, x + width * 0.5 + 0.081, 3.796
            )
            prism(
                self,
                rim,
                base + 1.937,
                base + 2.674,
                lip if florist else WHITE,
                "paint",
                axis=0,
                ridge=x,
                rise=0.823,
                roof=lip,
            )

    def florist(self):
        from precinct_gallery import sign

        self.craft_roof(True)
        b = self.box
        cream = (222, 216, 198)
        iron = (44, 43, 46)
        opening(self, 0, 0.084, 15.771 - self.z, 3.027, 1.826, 4, 1, iron)
        b(0, -0.198, 16.957 - self.z, 3.067, 0.053, 0.046, iron)
        z = self.base
        b(-2.057, -0.176, z - 0.602, 0.847, 0.146, 3.284, iron)
        b(-2.057, -0.265, z + 1.104, 0.437, 0.035, 0.179, IVORY)
        b(0.423, -0.083, z - 0.694, 4.116, 0.363, 3.488, (125, 125, 122))
        for t in np.arange(z + 0.045, 14.477 - self.z, 0.106):
            b(0.421, -0.273, t, 4.095, 0.026, 0.024, (105, 105, 105))
        for x in (-1.633, 2.443):
            b(x, -0.161, z - 0.596, 0.134, 0.328, 3.514, IVORY)
        b(0, -0.135, 14.361 - self.z, self.width - 0.12, 0.356, 0.956, iron)
        for t in (-1, 1):
            for j, c in enumerate(((116, 57, 69), (180, 105, 95), (151, 80, 118))):
                b(
                    t * (2.114 + j * 0.08),
                    -0.32,
                    14.447 - self.z + j * 0.075,
                    0.508 - j * 0.113,
                    0.018 + j * 0.024,
                    0.51 - j * 0.142,
                    c,
                )
        sign(self, "SOMETHING SPECIAL", 0, 0.339, 14.894 - self.z, 3.567, 0.255, IVORY)
        cap = sh.box(-2.03, -0.133, 2.024, 0.215).buffer(0.461, quad_segs=5)
        prism(self, cap, 15.263 - self.z, 15.398 - self.z, cream, "paint", roof=cream)

    def victoria_pair(self):
        """Nos 25 and 27. Two Locaji business views show the same party line,
        blue tile reveals and the black and frosted units on the yellow side."""
        b = self.box
        z = self.base
        blue = self.number == "054457"
        band = (24, 64, 135) if blue else (34, 37, 39)
        dark = (29, 43, 81) if blue else (38, 39, 41)
        h = self.eave
        b(0, -0.049, h - 0.136, self.width, 0.204, 0.155, DARK)
        b(0, -0.033, h - 0.213, self.width, 0.149, 0.087, IVORY)
        for x in (-1.891, 1.672) if blue else (-1.681, 1.673):
            opening(self, x, 0.062, z + 4.133, 1.123, 1.558, 1, 2, WHITE)
            if blue:
                b(x, -0.166, z + 4.135, 0.041, 0.056, 1.542, WHITE)
            b(x, -0.143, z + 4.017, 1.288, 0.218, 0.137, IVORY, "ashlar")
            b(x, -0.095, z + 5.686, 1.253, 0.187, 0.089, ASH, "ashlar")
        b(self.width * 0.5 - 0.092, -0.119, z + 3.367, 0.129, 0.131, h - z - 3.379, ASH)
        b(0, -0.019, z - 0.394, self.width - 0.027, 0.203, 3.771, dark, "paint")
        b(0, -0.126, z + 3.221, self.width - 0.042, 0.304, 0.111, IRON)
        b(0, -0.169, z + 2.527, self.width - 0.058, 0.286, 0.712, band, "paint")
        if blue:
            # Left recess with dark blue tiles, narrow folded projecting sign,
            # two upper divided sashes and three separate yellow poster cases.
            b(-0.979, -0.319, z + 2.619, 1.257, 0.055, 0.533, (166, 49, 52), "paint")
            logo(self, "BETFRED", -0.171, 0.361, z + 2.893, 3.154, 0.596, WHITE, None)
            b(2.616, -0.674, z + 2.685, 0.168, 1.135, 0.536, band, "paint")
            self.angles.append((-math.pi * 0.5, 2.521, -0.689))
            logo(self, "BETFRED", 0, 0.024, z + 2.945, 1.062, 0.318, WHITE, None)
            self.angles.pop()
            b(-0.155, -0.109, z + 3.58, 0.103, 0.189, 1.358, band)
            b(-0.153, -0.21, z + 4.824, 0.45, 0.096, 0.146, dark)
            self.shop_panel(-1.914, 1.156, 0.121, z + 0.068, 2.376, band, True)
            for x in (-2.526, -1.303):
                b(x, -0.192, z + 0.049, 0.073, 0.213, 2.438, band)
            b(-1.915, -0.189, z + 2.381, 1.203, 0.21, 0.114, band)
            for j in range(10):
                b(-2.849, -0.125, z - 0.117 + j * 0.261, 0.613, 0.071, 0.012, band)
            b(-2.847, -0.136, z + 1.213, 0.016, 0.052, 2.519, band)
            for j in range(3):
                x = -0.289 + j * 1.274
                self.shop_panel(x, 1.201, 0.143, z + 0.431, 2.022, band)
                b(x, -0.296, z + 0.533, 1.084, 0.053, 1.575, (38, 74, 118), "paint")
                # Abstract poster panels. Omit promotions, dated prices and copy.
                for dz in (0.567, 2.027):
                    b(x, -0.335, z + dz, 1.082, 0.031, 0.058, GOLD)
                b(x, -0.331, z + 1.257, 0.733, 0.042, 0.299, (203, 175, 78), "paint")
                for dz in (0.865, 0.97, 1.108, 1.681):
                    b(x, -0.335, z + dz, 0.757, 0.036, 0.034, ASH)
            for j in range(17):
                b(-1.073 + j * 0.252, -0.146, z + 0.178, 0.018, 0.056, 0.402, band)
            b(0.993, -0.154, z + 0.189, 4.193, 0.044, 0.017, band)
        else:
            # Match the right half and newer twin yellow boards to the
            # November 2023 Council portrait. Retain the photo's left door.
            self.shop_panel(-2.365, 0.91, 0.139, z + 0.026, 2.318, dark, True)
            for i in range(4):
                x = -1.157 + i * 1.193
                self.shop_panel(x, 1.041, 0.136, z + 0.049, 2.384, dark)
                b(x, -0.292, z + 0.139, 0.942, 0.047, 1.558, (164, 170, 166), "paint")
                for j in range(5):
                    b(
                        x + 0.244 * math.sin(i + j),
                        -0.326,
                        z + 0.344 + j * 0.261,
                        0.31,
                        0.029,
                        0.078,
                        (184, 187, 179),
                    )
            b(-1.319, -0.305, z + 1.969, 0.716, 0.061, 0.441, IRON)
            for x in (-2.259, 2.259):
                b(x, -0.339, z + 2.59, 1.791, 0.072, 0.592, (220, 183, 49), "paint")
                for dz in (2.786, 2.927):
                    b(x, -0.397, z + dz, 0.995, 0.052, 0.038, IRON)
            logo(
                self,
                "THE PET PAD",
                0,
                0.347,
                z + 2.887,
                2.604,
                0.397,
                (234, 201, 74),
                None,
            )

    def village(self):
        # The plate and shutter are white in the LWIP street pair. Two
        # narrow upper openings retain their white reveals on the olive wall.
        b = self.box
        z = self.base
        w = self.width
        b(0, -0.047, z - 0.383, w - 0.076, 0.186, 3.72, (118, 101, 88), "paint")
        b(0, -0.117, z - 0.084, w - 0.621, 0.159, 2.384, IRON)
        for i in range(17):
            b(
                0,
                -0.211,
                z + 0.053 + i * 0.126,
                w - 0.735,
                0.113,
                0.112,
                (202, 199, 186),
            )
        b(0, -0.227, z + 2.174, w - 0.171, 0.532, 0.422, IVORY, "paint")
        b(0, -0.527, z + 2.38, w - 0.154, 0.089, 0.122, CHARCOAL)
        b(0, -0.114, z + 2.588, w - 0.326, 0.229, 0.743, IVORY, "paint")
        logo(
            self,
            "MASTER VILLAGE CHEF",
            0,
            0.255,
            z + 2.929,
            w - 0.696,
            0.348,
            IRON,
            None,
        )
        for x in (-1.493, 1.418):
            opening(self, x, 0.051, z + 4.096, 1.057, 1.564, 1, 2, IVORY)
            b(x, -0.189, z + 4.738, 1.047, 0.071, 0.053, WHITE)
            b(x, -0.141, z + 4.026, 1.238, 0.148, 0.115, IVORY)
        b(0, -0.083, self.eave - 0.162, w - 0.033, 0.279, 0.158, DARK)
        b(w * 0.475, -0.075, z + 0.11, 0.092, 0.221, self.eave - z - 0.194, DARK)

    def institute(self):
        # St Mark's. The depth is over three times the frontage. The first
        # six metres are low lobby and offices. The pitched hall starts behind.
        shape = self.shape
        panel = self.box
        z = self.base
        w = self.width
        brick = (130, 62, 47)
        stone = (195, 184, 157)
        self.body(shape.intersection(sh.box(-9, -0.32, 9, 6.722)), 4.429)
        prism(
            self,
            shape.intersection(sh.box(-9, 6.722, 9, 31)),
            -2.497,
            8.67,
            brick,
            "brick",
            0,
            0.318,
            0.409,
            SLATE,
        )
        prism(
            self,
            sh.box(-1.14, 2.567, 2.615, 6.723),
            4.392,
            5.698,
            IRON,
            "paint",
            1,
            4.649,
            0.385,
            SLATE,
        )
        # Street-facing gable sits above the flat return and the grey door.
        panel(0, 0.028, z - 0.44, w - 0.049, 0.194, 5.086, brick, "brick")
        cap = w * 0.5 - 0.036
        for x, colour in ((0, brick), (0.057, SLATE)):
            tri = [
                (-cap, -0.055 + x, z + 4.634),
                (cap, -0.055 + x, z + 4.634),
                (0, -0.055 + x, z + 5.987),
            ]
            self.poly(tri, colour, "brick" if not x else "tile")
            if x:
                self.poly(tri[::-1], colour, "tile")
        for side in (-1, 1):
            a = (cap * side, -0.212, z + 4.592)
            b = (0, -0.212, z + 5.962)
            e = (0, 0.161, z + 5.962)
            f = (cap * side, 0.161, z + 4.592)
            for pts in (
                (a, b, e, f),
                (a, b, (0, -0.212, z + 6.109), (cap * side, -0.212, z + 4.739)),
            ):
                self.poly(pts, IRON, "stone")
                self.poly(pts[::-1], IRON, "stone")
            # Two outer panels, paper notices with no copied artwork.
            x = 2.757 * side
            panel(x, -0.098, z - 0.121, 2.166, 0.165, 3.384, (78, 50, 42), "paint")
            panel(x, -0.183, z + 0.126, 1.921, 0.097, 0.488, IVORY)
            opening(self, x, 0.152, z + 1.049, 1.532, 1.718, 2, 1, stone)
            panel(x, -0.286, z + 0.717, 1.875, 0.156, 1.111, (112, 119, 110), "paint")
            for col in (-1, 1):
                panel(x + col * 0.429, -0.378, z + 0.824, 0.791, 0.051, 0.897, IVORY)
                panel(
                    x + col * 0.429,
                    -0.41,
                    z + 1.574,
                    0.686,
                    0.029,
                    0.076,
                    (143, 135, 94),
                )
            panel(x, -0.19, z + 2.949, 1.94, 0.154, 0.269, stone)
            panel(x, -0.077, z + 3.489, 0.875, 0.081, 0.351, stone)
        panel(0, -0.114, z - 0.157, 2.372, 0.286, 2.849, DARK)
        panel(0, -0.239, z - 0.146, 1.934, 0.111, 2.602, (102, 119, 123), "paint")
        for i in range(21):
            panel(0, -0.305, z + 0.042 + 0.11 * i, 1.946, 0.041, 0.015, IRON)
        panel(-0.647, -0.351, z + 1.091, 0.161, 0.085, 0.104, DARK)
        for d in (-1, 1):
            panel(1.181 * d, -0.227, z - 0.338, 0.308, 0.174, 2.746, brick, "brick")
        panel(0, -0.246, z + 2.434, 2.816, 0.263, 0.33, stone, "stone")
        panel(0, -0.211, z + 3.512, 1.834, 0.188, 0.464, IVORY)
        logo(self, "ST MARKS", 0, 0.324, z + 3.738, 1.53, 0.223, IRON, None)
        # Flat segmental head and individual voussoirs.
        for j in range(15):
            arc = []
            for i, u in [
                (j + 0.038, 0),
                (j + 0.962, 0),
                (j + 0.962, 1),
                (j + 0.038, 1),
            ]:
                theta = math.pi * (0.224 + 0.552 * i / 15)
                arc.append(
                    (
                        (1.851 + 0.257 * u) * math.cos(theta),
                        -0.324,
                        z + 1.731 + (1.464 + 0.195 * u) * math.sin(theta),
                    )
                )
            self.poly(arc, (99, 51, 45) if j != 7 else stone, "brick")
        for u in (-0.37, 0.37):
            panel(u, -0.143, z + 4.241, 0.134, 0.102, 0.146, IRON)

    def beside_institute(self):
        # The cream shop immediately north of the terminal gable. Narrow
        # right upper light, paired casement at left. The archived fascia is
        # pale and unreadable, so no later tenant's artwork is applied.
        self.body(self.shape.intersection(sh.box(-6, 8.693, 6, 12.756)), 4.132)
        prism(
            self,
            self.shape.intersection(sh.box(-6, -1, 6, 8.693)),
            -1.861,
            9.197,
            IVORY,
            "paint",
            1,
            4.317,
            0.588,
            SLATE,
        )
        b = self.box
        w = self.width
        z = self.base
        b(0, -0.113, self.eave - 0.137, w + 0.04, 0.276, 0.139, DARK)
        for x, width, n in ((-1.211, 2.246, 2), (2.082, 0.887, 1)):
            opening(self, x, 0.097, z + 3.873, width, 1.474, n, 1, WHITE)
            b(x, -0.223, z + 4.986, width, 0.06, 0.048, WHITE)
            b(x, -0.156, z + 3.752, width + 0.272, 0.289, 0.098, IVORY)
        b(w * 0.48, -0.139, z - 0.217, 0.091, 0.139, 6.26, IRON)
        b(-0.326, -0.028, z - 0.454, 5.857, 0.122, 3.792, (74, 66, 57), "paint")
        self.shop_panel(-2.498, 1.016, 0.123, z + 0.029, 2.277, IRON, True)
        for j in range(3):
            x = -1.064 + j * 1.315
            self.shop_panel(x, 1.179, 0.117, z + 0.375, 2.014, IRON)
            b(x, -0.237, z + 1.997, 1.192, 0.11, 0.046, IVORY)
        b(-0.455, -0.169, z + 2.457, 5.971, 0.306, 0.771, (210, 199, 167), "paint")
        b(-0.415, -0.306, z + 3.128, 6.114, 0.252, 0.109, ASH)
        b(2.038, -0.656, z + 2.736, 0.136, 1.06, 0.484, (218, 198, 138))

    def generate(self):
        if self.number in ("259859", "259858"):
            return self.strands_pair()
        if self.style == "deck":
            return self.victoria35()
        if self.style == "library":
            return self.library_corner()
        if self.style == "supermarket":
            return self.lidl()
        if self.number == "926725":
            self.corner_bank()
            return
        if self.number == "692981":
            self.breacon()
            return
        if self.number == "054456":
            shop = self.shape.intersection(sh.box(-20, -2, 20, 14.43))
            self.body(shop.intersection(sh.box(-20, -2, 20, 2.014)), 4.883)
            self.body(shop.intersection(sh.box(-20, 2.014, 20, 19)), 7.972)
            self.body(self.shape.difference(shop), 5.232)
            self.repairs()
            return
        if self.number == "259850":
            return self.institute()
        if self.number == "259849":
            return self.beside_institute()
        self.mass()
        special = {
            "454486": self.kookies,
            "454487": self.florist,
            "054459": self.electronics,
            "054457": self.victoria_pair,
            "054458": self.victoria_pair,
            "054460": self.village,
            "054453": self.wearabouts,
            "054452": self.laundrette,
            "018164": self.pharmacy,
            "018159": self.beauty,
            "018156": self.shutter_front,
            "018163": self.pink_shop,
        }
        if self.number in special:
            special[self.number]()
            return
        self.trim()
        s = self.style
        if s == "bank":
            self.bank()
        elif s == "club":
            self.club()
        elif s == "inn":
            self.pub()
        elif s in ("apartments", "housing", "nursery"):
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
