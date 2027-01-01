"""Centenary Quay. OSM plans in ENU metres, roof steps from EA and developer studies."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from precinct_north import logo
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/centenary.json").read_bytes())
KEYS = REPLACE = set(REGISTER)

IRON = (49, 53, 55)
CLOUD = (185, 188, 188)
WHITE = (219, 215, 203)
RUSSET = (159, 86, 62)
ASH = (125, 135, 139)
LIME = (151, 160, 83)
OCHRE = (209, 161, 62)
BRONZE = (166, 135, 100)
SLATE = (76, 79, 81)
GLASS = (67, 82, 91)
CREAM = (209, 199, 178)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


def breaks(n):
    """Cut roof plateaux in order. Vantage uses the EA May 2024 survey."""
    return {
        "477": [
            (
                sh.Polygon([(490, -330), (499.4, -330), (567.7, -210), (490, -210)]),
                0.15,
                0,
            ),
            (sh.box(500, -295, 570, -246), 15.56, 5),
        ],
        "803": [
            (
                sh.Polygon([(460, -124.3), (570, -182.96), (570, -110), (460, -110)]),
                10.84,
                3,
            )
        ],
        "951": [
            (sh.Polygon([(540, -100), (540, -124), (567, -117), (566, -100)]), 8.25, 2),
            (sh.Polygon([(570, -96), (604, -144), (610, -140), (610, -96)]), 22.08, 7),
        ],
        "977": [
            (sh.Polygon([(490, -81), (570, -125), (570, -65), (490, -65)]), 8.46, 2)
        ],
        "1031": [
            (
                sh.Polygon([(490.89, -100), (469.49, -60), (430, -60), (430, -110)]),
                79.23,
                27,
            )
        ],
        "1090": [
            (sh.Polygon([(591, -54), (610, -54), (610, -20), (592, -20)]), 0.31, 0),
            (sh.Polygon([(500, -100), (590, -100), (527.5, 0), (500, 0)]), 38.04, 12),
            (sh.Polygon([(500, -100), (610, -100), (551, 0), (500, 0)]), 28.78, 9),
            (sh.box(520, -100, 610, -39), 22.2, 7),
        ],
        "1206": [
            (sh.box(587, -20, 650, 43), 19.93, 6),
            (sh.box(568, 8, 587, 37), 16.4, 5),
        ],
    }.get(n, [])


# Facade orders follow v2 plan edges viewed from outside. B deck, D deep gallery,
# S steel stair, C light service riser, W window, E lobby and P double-height drive.
FRONTS = {
    "327": {6: "BWWBBWCWBWWBB", 8: "WWBWBWCBWBW"},
    "477": {0: "BWWCBBWWBSBP", 1: "PBBWWSBWBBC"},
    "487": {0: "WBWBWWBBWBBWBB", 2: "WWBBWBWBWBWBB"},
    "609": {1: "BBWWBWWBBWWBWBSWBW", 10: "WBWCBWBBWBBWWBB"},
    "655": {1: "BWBWBD", 2: "WQ", 5: "BWBWCB"},
    "729": {1: "PPBWSBWQDW", 3: "BWWBCWBSBP"},
    "819": {0: "QWBWSBWQP", 2: "PBWSBWWB"},
    "885": {0: "QWCBWBD", 2: "BWCWBB", 3: "WWWD"},
    "803": {1: "BWBBWWLBWWWBBBWWLBWWBBBW", 3: "WWWBBBBWLWWWBWLBWBWWB"},
    "951": {
        1: "WBW",
        2: "BBW",
        3: "WBW",
        4: "BWB",
        5: "WWB",
        6: "DBWB",
        7: "BBD",
        8: "BBW",
        9: "WW",
        10: "WWW",
    },
    "977": {0: "WBBWSBWW", 1: "BWWBBWRBWBBWWWBW", 2: "BBWBSBW", 3: "BWWBWBBWRBWB"},
    "1053": {
        2: "BBWW",
        3: "BW",
        4: "BB",
        5: "WW",
        6: "BW",
        7: "BB",
        8: "WBW",
        9: "WWBLW",
        10: "WWB",
        11: "BLWW",
        12: "WW",
    },
    "1090": {
        0: "BB",
        1: "WWBBB",
        2: "BWYWWB",
        3: "BWWYBWB",
        4: "DWWBBD",
        5: "DB",
        6: "BYB",
        7: "BYB",
        8: "BBW",
        10: "WWBBWB",
    },
    "1134": {0: "BWBDWWBWWDBBW", 1: "WWWBB", 2: "WBWBDWWDBWBDWBW", 3: "BWBW"},
    "974": {0: "BCB", 1: "WWWWW"},
    "998": {0: "BCB"},
    "1025": {0: "B", 1: "BC"},
    "1050": {0: "BCB"},
    "1106": {0: "WWWWCBPPBBWCWBB"},
    "1166": {5: "WWBCWB", 7: "WB", 9: "CW", 11: "BWCWW", 0: "WWD"},
    "1186": {1: "BCWBB", 3: "BCWB", 4: "BWCBW", 5: "DWWBW", 7: "CW", 9: "BW"},
    "1206": {
        0: "BBWWBWWBB",
        4: "BWBCBWB",
        5: "BBWCWBB",
        12: "WBBCBWBBWW",
        13: "BWWBBWBBCBBWWBW",
    },
}


@lru_cache(maxsize=1)
def neighbours():
    return {k: sh.Polygon(v["outline"][0]) for k, v in rows().items()}


class Quay(Site):
    def __init__(self, r, info):
        super().__init__(0, 0, r["ground"])
        self.n = info["unit"]
        self.adjacent = sh.union_all(
            [
                p
                for k, p in neighbours().items()
                if k != r["id"] and sh.distance(p, sh.Polygon(r["outline"][0])) < 2
            ]
        )
        self.h = info["height"]
        self.plan = sh.set_precision(sh.Polygon(r["outline"][0]), 0.001)
        self.edges = list(pairwise(np.array(r["outline"][0])))
        self.parts3 = []
        p = self.plan
        for zone, height, floors in breaks(self.n):
            self.parts3.append((p.intersection(zone), height, floors))
            p = p.difference(zone)
        height, floors = {
            "477": (12.28, 4),
            "1031": (67.79, 23),
            "1090": (14.01, 4),
        }.get(self.n, (self.h, info["levels"]))
        self.parts3.append((p, height, floors))

    def panel(self, x, d, z, w, h, colour, role="paint"):
        l, r = x - w * 0.5, x + w * 0.5
        self.poly(
            [(l, -d, z), (r, -d, z), (r, -d, z + h), (l, -d, z + h)], colour, role
        )

    def deck(self, x, z, w, light=False):
        c = CLOUD if light else IRON
        self.box(x, -0.64, z, w, 1.36, 0.157, SLATE, "paint")
        self.box(x, -1.278, z + 1.123, w, 0.061, 0.055, c, "paint")
        for u, sign in [(x - w / 2, -1), (x + w / 2, 1)]:
            self.box(u, -0.66, z + 1.123, 0.053, 1.31, 0.055, c, "paint")
            self.poly(
                [
                    (u, y, z + q)
                    for y, q in [
                        (-0.04, 0.156),
                        (-1.29, 0.156),
                        (-1.29, 1.093),
                        (-0.04, 1.093),
                    ]
                ][::sign],
                GLASS,
                "glass",
            )
        for u in np.linspace(
            x - w / 2,
            x + w / 2,
            10 if self.n in {"477", "609", "487", "1053", "1134", "1206"} else 5,
        ):
            self.panel(u, 1.31, z + 0.15, 0.052, 0.98, c)
        if self.n not in {"609", "477", "487", "1053", "1134", "1206"}:
            self.panel(x, 1.29, z + 0.155, w, 0.91, (102, 118, 125), "glass")
        if self.n in {"609", "487"}:
            for side in (-1, 1):
                self.box(
                    x + w * 0.49 * side,
                    -1.25,
                    z - 3.029,
                    0.081,
                    0.082,
                    3.06,
                    IRON,
                    "paint",
                )

    def window(self, x, w, z, h, depth=0.055, tall=False, light=False):
        frame = CLOUD if light else IRON
        self.panel(x, depth, z, w, h, frame)
        tint = self.rng.uniform(0.82, 1.21)
        self.panel(
            x,
            depth + 0.017,
            z + 0.072,
            w - 0.13,
            h - 0.144,
            np.array(GLASS) * tint,
            "glass",
        )
        if w > 1.03:
            self.panel(x - 0.084 * w, depth + 0.03, z + 0.02, 0.052, h - 0.04, frame)
        if tall:
            self.panel(x, depth + 0.031, z + h * 0.7, w - 0.04, 0.051, frame)
        if not tall:
            self.box(x, -depth, z - 0.059, w + 0.06, 0.16, 0.074, ASH, "paint")

    def passage(self, x, w, z, h):
        self.box(x, -0.25, z + h, w, 0.54, 0.19, CREAM, "stone")
        for end in (x - w / 2, x + w / 2):
            self.box(end, -0.207, z, 0.312, 0.445, h, RUSSET, "brick")
        for u in (x - w * 0.38, x + w * 0.38):
            self.box(u, -0.48, z, 0.105, 0.105, 0.911, IRON, "paint")
            self.box(u, -0.48, z + 0.77, 0.114, 0.114, 0.071, WHITE, "paint")

    def driveway(self):
        # Preserve mapped through-roads. Joiners Mews (219718797) just
        # grazes the Ardent party line. Upton Close (1187552917) crosses
        # Adonia exactly at the fold in the long frontage.
        if self.n == "477":
            lane = sh.LineString(
                [
                    (527.877, -264.297),
                    (531.937, -266.109),
                    (544.131, -272.601),
                    (587.68, -295.802),
                ]
            )
            return sh.set_precision(lane.buffer(3.167), 0.001), 5.79
        if self.n in ("729", "819"):
            lane = sh.LineString([(584.589, -163.353), (645.924, -196.479)])
            return sh.set_precision(lane.buffer(3.161), 0.001), 5.602
        for j, order in FRONTS.get(self.n, {}).items():
            if "PP" not in order:
                continue
            a, b = self.edges[j]
            step = (b - a) / len(order)
            p = a + step * order.index("PP")
            q = p + 2 * step
            normal = np.array([-step[1], step[0]]) / np.linalg.norm(step)
            cut = sh.Polygon([p - normal, q - normal, q + 34 * normal, p + 34 * normal])
            return sh.set_precision(cut, 0.001), (2.712 if self.n == "1106" else 5.71)
        return sh.Polygon(), 0

    def material(self, h):
        if self.n == "1031":
            return BRONZE if h > 75 else WHITE
        if self.n in ("951", "977", "1090", "1166"):
            return WHITE
        if self.n in ("609", "477", "1134"):
            return (149, 71, 53)
        return RUSSET

    def frontage(self):
        drive, clearance = self.driveway()
        for shape, h, floors in self.parts3:
            c = self.material(h)
            if not floors:
                prism(self, shape, -1.43, h, ASH, "stone", roof=ASH)
                continue
            role = "paint" if c in (WHITE, BRONZE) else "brick"
            if clearance and drive.intersects(shape):
                prism(
                    self, shape.difference(drive), -1.44, clearance, c, role, roof=None
                )
                prism(self, shape, clearance, h, c, role)
                for part in sh.get_parts(
                    sh.constrained_delaunay_triangles(shape.intersection(drive))
                ):
                    self.poly(
                        [
                            (*p, clearance)
                            for p in sh.orient_polygons(
                                part, exterior_cw=True
                            ).exterior.coords[:-1]
                        ],
                        CREAM,
                        "stone",
                    )
            else:
                prism(
                    self,
                    shape,
                    -1.44,
                    h,
                    c,
                    role,
                    roof=(91, 94, 63) if self.n in {"951", "977", "1090"} else SLATE,
                )
        if self.n == "1031":
            self.vantage()
        else:
            self.facades(drive, clearance)

    def faces(self):
        # Split elevations exactly at roof breaks. Reveal steps over low podiums.
        for p, h, floors in self.parts3:
            if not floors:
                continue
            for face in sh.get_parts(p):
                if face.area < 0.001:
                    continue
                for a, b in pairwise(
                    np.array(sh.orient_polygons(face).exterior.coords)
                ):
                    side = b - a
                    w = np.linalg.norm(side)
                    if w < 1.61:
                        continue
                    u = side / w
                    centre = (a + b) / 2
                    outward = np.array([u[1], -u[0]])
                    j = next(
                        (
                            j
                            for j, line in enumerate(self.edges)
                            if sh.distance(sh.LineString(line), sh.Point(centre))
                            < 0.003
                        ),
                        None,
                    )
                    bottom = max(
                        (
                            z
                            for other, z, _ in self.parts3
                            if other.contains(sh.Point(centre + 0.017 * outward))
                        ),
                        default=0,
                    )
                    if bottom >= h - 0.41:
                        continue
                    self.angles.append((math.atan2(u[1], u[0]), *centre))
                    yield j, w, h, floors, bottom, centre, u, outward
                    self.angles.pop()

    def order(self, j, w, centre, u):
        pattern = FRONTS[self.n].get(j)
        if j is None and self.n == "977" and w > 38:
            return "WBWBWBWWBRBWWBB"
        if j is None and self.n == "803" and w > 45:
            return "BWWBBWWBWWBLBWWBBWLWBWWB"
        if pattern is None:
            return "W" * max(1, round(w / 3.72))
        a, b = self.edges[j]
        width = np.linalg.norm(b - a) / len(pattern)
        if len(pattern) * width < w + 0.01:
            return pattern
        # A clipped section may lose bays to a distinct roof zone.
        start = round(((centre - a) @ u - w * 0.5) / width)
        return pattern[start : start + max(1, round(w / width))] or "W"

    def colour(self, typ):
        if typ == "S":
            return RUSSET
        if typ == "C":
            return CREAM if self.n in {"655", "819", "885"} else ASH
        if typ == "R":
            return (163, 59, 49)
        if typ == "L":
            return LIME
        if typ == "Y":
            return OCHRE

    def riser(self, x, w, h, typ, pitch):
        col = self.colour(typ)
        depth = 0.38 if typ in "SLYR" else 0.118
        self.box(
            x,
            -depth * 0.49,
            -0.27,
            w * 0.91,
            depth,
            h + 0.15,
            col,
            "brick" if typ == "S" else "paint",
        )
        for i in range(round(h / pitch)):
            if not i:
                self.window(x, min(1.78, 0.7 * w), 0.065, 2.19, depth + 0.03, True)
                self.box(
                    x, -0.48, 2.31, min(2.21, 0.87 * w), 0.96, 0.09, SLATE, "paint"
                )
                self.panel(x + 0.398 * w, depth + 0.03, 1.31, 0.183, 0.258, WHITE)
            elif typ == "C":
                self.window(
                    x, min(1.24, w * 0.58), i * pitch + 1.07, 0.59, depth + 0.073, True
                )
            elif typ in "LY":
                self.window(
                    x - 0.153 * w,
                    w * 0.43,
                    i * pitch + 0.105,
                    pitch - 0.18,
                    depth + 0.043,
                    True,
                )
            else:
                self.window(x, w * 0.42, i * pitch + 0.735, 1.42, depth + 0.026, True)

    def quay_lobby(self, x, w, h, index):
        # Centenary Plaza and river promenade shop and lobby frontages.
        self.window(x, w - 0.12, 0.085, h - 0.256, 0.162, True)
        self.panel(x, 0.21, h - 0.51, w, 0.41, SLATE)
        self.box(x, -0.27, h - 0.064, w, 0.66, 0.095, ASH, "paint")
        if index % 4 == 1:
            self.panel(x + 0.073, 0.213, 0.119, w * 0.42, h - 0.76, IRON)
            self.window(x + 0.073, w * 0.385, 0.162, h - 0.83, 0.238, True)
        if index % 6 == 2:
            self.box(x, -1, 0.013, w * 0.78, 0.63, 0.59, CREAM, "stone")
            for f in (-0.23, 0, 0.23):
                self.box(
                    x + w * f,
                    -1,
                    0.57,
                    w * 0.23,
                    0.52,
                    self.rng.uniform(0.29, 0.52),
                    (78, 94, 53),
                    "plain",
                )

    def apartment(self, x, width, z, pitch, typ, k, top):
        n = self.n
        deck = typ in "BDP"
        light = n in {"977", "803", "1166", "951"}
        if deck:
            frame = n in {"974", "998", "1025", "1050", "1106", "1206"}
            if frame:
                self.panel(
                    x, 0.017, z, width * 0.922, pitch, CREAM if n != "1206" else ASH
                )
            self.window(x, 0.742 * width, z + 0.114, pitch - 0.62, 0.065, True, light)
            if k:
                self.deck(x, z, width * (0.93 if frame else 0.849), light)
        else:
            opening = min(0.58 * width, 1.78)
            if n in {"655", "729", "819", "885", "609"}:
                opening = min(1.32, width * 0.514)
            self.window(x, opening, z + 0.648, pitch - 1.124, 0.058, top, light)

    def vantage(self):
        # The ends of the two leaves have a solid central spine with two
        # balcony banks. White shoulder and bronze core keep a common datum.
        for j, w, h, floors, bottom, _, _, _ in self.faces():
            finish = BRONZE if h > 75 else WHITE
            self.box(0, -0.054, h - 0.21, w, 0.181, 0.208, finish, "paint")
            pitch = (h - 4.21) / (floors - 1)
            if not bottom:
                count = max(2, round(w / 1.76))
                for i in range(count):
                    x = ((i + 0.5) / count - 0.5) * w
                    self.window(x, w / count - 0.038, 0.145, 3.912, 0.15, True)
                self.box(0, -0.28, 4.051, w, 0.571, 0.16, finish, "paint")
            if j in (0, 4):
                self.panel(0, 0.014, 3.89, w * 0.24, h - 4, finish)
                for side in (-1, 1):
                    self.box(
                        side * w * 0.144,
                        -0.121,
                        4.092,
                        0.125,
                        0.279,
                        h - 4.123,
                        finish,
                        "paint",
                    )
                    self.box(
                        side * w * 0.482,
                        -0.58,
                        4.092,
                        0.119,
                        1.301,
                        h - 4.123,
                        finish,
                        "paint",
                    )
                    x = side * w * 0.335
                    self.panel(x, 0.049, 4.078, w * 0.314, h - 4.18, IRON)
                    for i in range(floors - 1):
                        z = 4.21 + i * pitch
                        self.window(x, w * 0.258, z + 0.128, pitch - 0.462, 0.083, True)
                        self.window(
                            side * w * 0.182,
                            0.681,
                            z + 0.108,
                            pitch - 0.176,
                            0.067,
                            True,
                        )
                        self.deck(x, z, w * 0.293, True)
                        self.panel(x, 1.345, z, w * 0.295, 0.155, finish)
                continue
            if j in (2, 6) and w > 9.4:
                # Tall recessed stack at the junction of the pale rainscreen
                # and the bronze return. Distinct from the two paired ends.
                direction = 1 if j == 2 else -1
                bank = direction * (w * 0.5 - 1.814)
                self.panel(bank, 0.081, 4.13, 3.44, h - 4.28, IRON)
                for i in range(floors - 1):
                    z = 4.21 + i * pitch
                    self.window(bank, 3.144, z + 0.072, pitch - 0.341, 0.116, True)
                    self.box(bank, -0.44, z, 3.319, 0.904, 0.129, CLOUD, "paint")
                    self.panel(
                        bank, 0.904, z + 0.129, 3.241, 0.922, (102, 119, 122), "glass"
                    )
                    self.panel(bank, 0.923, z + 1.038, 3.241, 0.067, IRON)
            # Broad walls: continuous slit groups, split by narrow louvred
            # spandrels and alternating white rainscreen joint positions.
            size = max(1, round(w / 2.34))
            dx = w / size
            for i in range(floors - 1):
                z = 4.21 + i * pitch
                if z < bottom - 0.017:
                    continue
                self.panel(0, 0.011, z, w, 0.031, ASH)
                for k in range(size):
                    width = dx * 0.43
                    x = (k - (size - 1) * 0.5) * dx
                    if h < 75 and (i // 2) % 2:
                        x += dx * 0.088
                    if j in (2, 6) and w > 9.4 and abs(x - bank) < 2.32:
                        continue
                    self.panel(x, 0.043, z, width, pitch - 0.044, SLATE)
                    self.panel(
                        x,
                        0.071,
                        z + 0.663,
                        width - 0.114,
                        pitch - 0.787,
                        (55, 77, 87),
                        "glass",
                    )
                    self.panel(x, 0.078, z + 1.39, width, 0.036, ASH)
                    self.panel(x + dx * 0.37, 0.046, z, 0.025, pitch, ASH)

    def kerb(self, x, w, odd=False):
        if odd:
            self.box(x, -1.737, -0.31, 0.082, 0.083, 1.24, IRON, "paint")
            self.box(x, -1.737, 0.76, 0.09, 0.091, 0.08, CLOUD, "paint")
            return
        self.box(x, -1.44, -0.32, w * 0.89, 0.69, 0.82, (71, 91, 49), "plain")
        dx = w / 4
        for i in range(4):
            self.box(
                x + (i - 1.5) * dx * 0.86,
                -1.45,
                0.49,
                dx * 0.846,
                0.636,
                self.rng.uniform(0.135, 0.259),
                (83, 99, 54),
                "plain",
            )
        self.box(x, -1.91, 0.772, w, 0.046, 0.043, IRON, "paint")
        for end in (-0.488, 0, 0.488):
            self.box(x + w * end, -1.91, -0.195, 0.041, 0.041, 1.022, IRON, "paint")

    def facades(self, drive, clearance):
        n = self.n
        for j, w, h, floors, bottom, centre, u, v in self.faces():
            main = j in FRONTS[n]
            if not self.adjacent.is_empty and self.adjacent.contains(
                sh.Point(centre + v * 0.123)
            ):
                continue
            order = self.order(j, w, centre, u)
            dx = w / len(order)
            pitch = (h - 0.29) / floors
            shop = n in {"951", "977", "1053", "1090", "1134"} and main
            if h - bottom > 1:
                self.box(0, -0.068, h - 0.201, w, 0.233, 0.164, SLATE, "paint")
                if h >= 13 or n == "1106":
                    self.box(0, -0.194, h - 0.257, w, 0.688, 0.071, ASH, "paint")
            if n == "977" and j == 3 and h < 9:
                self.parker_arcade(w, h)
                continue
            picture = n in {"998", "1050"} and j == 0
            corner = (
                n in {"655", "885"} and main and j in ({1, 2} if n == "655" else {0, 3})
            )
            roadside = (n == "1166" and j in {0, 7, 9, 11}) or (
                n == "1186" and j in {5, 7, 9}
            )
            if picture:
                # Deep continuous spandrel and returns like JL21 and JC75.
                self.frame(0, w, h, 0.62)
            if roadside:
                self.panel(0, 0.006, 0, w, h - 0.19, RUSSET, "brick")
                self.panel(0, 0.013, 4 * pitch, w, h - 4 * pitch - 0.19, SLATE)
            if corner:
                self.panel(0, 0.011, -0.26, w, pitch + 0.23, CREAM)
                self.box(0, -0.098, pitch - 0.142, w, 0.239, 0.137, ASH, "paint")
            if n == "1106" and j == 0:
                # Single balcony stack centred over the paired opening.
                centre_bay = -dx * 0.5
                self.panel(
                    centre_bay, 0.014, clearance, 2 * dx, h - clearance - 0.19, WHITE
                )
                for level in range(1, 4):
                    z = clearance + 0.173 + (level - 1) * (h - clearance - 0.33) / 3
                    self.window(centre_bay, 2.06, z + 0.155, 1.93, 0.067, True)
                    self.deck(centre_bay, z, 2.362)
                    for side in (-1, 1):
                        self.window(
                            centre_bay + side * dx * 0.703, 0.922, z + 0.337, 1.62
                        )
                self.box(
                    centre_bay, 0, -0.1, 0.148, 0.31, clearance + 0.114, ASH, "paint"
                )
            for i, typ in enumerate(order):
                x = (i - (len(order) - 1) * 0.5) * dx
                point = centre + x * u
                if not self.adjacent.is_empty and self.adjacent.contains(
                    sh.Point(point + v * 0.38)
                ):
                    continue
                near = self.adjacent.intersects(sh.Point(point + v * 1.42))
                if near:
                    typ = "W"
                gate = clearance and drive.intersects(
                    sh.LineString([point - 0.38 * u * dx, point + 0.38 * u * dx])
                )
                if gate and typ == "P" and n in {"477", "729", "819"}:
                    extents = sh.intersection(
                        sh.LineString([centre - u * w / 2, centre + u * w / 2]), drive
                    )
                    if extents.length > 1:
                        bridge = (np.asarray(extents.centroid.coords[0]) - centre) @ u
                        self.box(
                            bridge,
                            -0.228,
                            clearance,
                            extents.length,
                            0.482,
                            0.191,
                            CREAM,
                            "stone",
                        )
                        end = bridge + math.copysign(extents.length / 2, bridge * -1)
                        self.box(
                            end, -0.073, 0.012, 0.104, 0.221, clearance, ASH, "paint"
                        )
                        self.box(end, -0.401, 0.019, 0.107, 0.107, 0.823, IRON, "paint")
                        self.box(
                            end, -0.401, 0.776, 0.121, 0.121, 0.087, CLOUD, "paint"
                        )
                if typ == "P" and order[i : i + 2] == "PP":
                    self.passage(x + dx * 0.5, dx * 2, 0, clearance)
                if n == "1106" and typ == "P":
                    continue
                if typ == "D" and (corner or roadside):
                    self.frame(x, dx, h, 0.35, base=(pitch if corner else 0))
                if (n, j, i) in {("729", 1, 3), ("819", 0, 4)}:
                    self.panel(x, 0.013, 0, dx * 0.87, h - 0.19, CREAM)
                if bottom > 0 and typ in "CSRLY":
                    self.panel(
                        x, 0.024, bottom, dx * 0.77, h - bottom, self.colour(typ)
                    )
                if n == "977" and h > 20 and j == 0:
                    self.panel(x, 0.043, bottom, dx, h - bottom - 0.25, (158, 52, 49))
                    typ = "B"
                    self.box(
                        x - dx * 0.426, -1.239, 0, 0.078, 0.081, h - 0.24, ASH, "paint"
                    )
                if typ in "CSRLY" and not bottom and not gate:
                    self.riser(x, dx, h, typ, pitch)
                    continue
                cap = n in {"729", "819", "477", "803", "977", "1166"} and h > 13
                if cap:
                    self.panel(x, 0.021, (floors - 1) * pitch, dx, pitch + 0.112, SLATE)
                if n == "1134":
                    self.panel(x, 0.016, h - 0.809, dx * 0.721, 0.617, OCHRE)
                if n in {"977", "1090"} and not main and j is not None:
                    self.panel(x, 0.022, 0, dx, 2 * pitch, RUSSET, "brick")
                for k in range(floors):
                    z = k * pitch
                    if z + 0.061 < max(bottom, clearance if gate else 0):
                        continue
                    if typ == "P" and n in {"477", "729", "819"} and k == floors - 1:
                        self.panel(x, 0.064, z, dx * 0.96, pitch - 0.155, ASH)
                        self.window(x, dx * 0.892, z + 0.23, 1.417, 0.078, True)
                        continue
                    if h < 9 and n == "977":
                        if not k:
                            self.quay_lobby(x, dx, h - 0.43, i)
                    elif not k and shop:
                        self.quay_lobby(x, dx, pitch, i)
                    else:
                        if typ == "Q":
                            self.panel(
                                x,
                                0.029,
                                z + 0.528,
                                dx * 0.825,
                                pitch - 0.98,
                                (178, 164, 132),
                            )
                            for offset in (-0.294, 0.294):
                                self.window(
                                    x + dx * offset,
                                    dx * 0.238,
                                    z + 0.603,
                                    pitch - 1.131,
                                )
                        elif corner and typ == "D" and not k:
                            self.window(x, dx * 0.332, 0.096, pitch - 0.228)
                        else:
                            self.apartment(
                                x,
                                dx * 0.83
                                if typ == "D" and (corner or roadside)
                                else dx,
                                z,
                                pitch,
                                typ,
                                k,
                                k == floors - 1,
                            )
                if corner or roadside:
                    self.kerb(x, dx)
                    if n == "655":
                        for offs in (-0.27, 0.27):
                            self.box(
                                x + dx * offs,
                                -2.623,
                                -0.278,
                                0.094,
                                0.094,
                                1.195,
                                ASH,
                                "paint",
                            )
                    continue
                if (
                    main
                    and not bottom
                    and not gate
                    and not near
                    and n
                    in {
                        "655",
                        "819",
                        "885",
                        "729",
                        "974",
                        "998",
                        "1025",
                        "1050",
                        "1106",
                        "1206",
                        "1166",
                    }
                ):
                    if typ == "B" and i % 2 == 0:
                        self.kerb(x, dx)
                    if n == "655":
                        self.kerb(x, dx, True)

    def frame(self, x, w, h, t, base=-0.19):
        for side in (-1, 1):
            self.box(
                x + side * (w - t) * 0.5,
                -0.67,
                base,
                t,
                1.422,
                h - base - 0.11,
                RUSSET,
                "brick",
            )
        self.box(x, -0.68, h - 0.642, w - 2 * t, 1.401, 0.534, RUSSET, "brick")
        self.box(x, -0.688, h - 0.709, w - 2 * t, 1.369, 0.059, SLATE, "paint")

    def parker_arcade(self, w, h):
        # JQ79, VQ7_0. Retail arcade and off-white planter walls at plaza.
        self.box(0, -0.318, h - 1.526, w, 0.736, 1.301, RUSSET, "brick")
        self.box(0, -0.356, h - 1.63, w, 0.839, 0.106, ASH, "paint")
        # Keep the fine letter facets distinct after the UE half-precision V flip.
        logo(
            self,
            "CENTENARY QUAY",
            0.251 * w,
            0.745,
            h - 0.903,
            11.782,
            0.821,
            WHITE,
            None,
        )
        count = 16
        pitch = w / count
        for i in range(count):
            x = pitch * (i - (count - 1) / 2)
            if i in {0, 15}:
                self.box(x, -0.153, -0.22, pitch, 0.369, h - 1.3, RUSSET, "brick")
            else:
                self.window(x, pitch - 0.093, 0.047, h - 1.709, 0.152, True)
                self.box(
                    x - pitch / 2, -0.223, -0.41, 0.109, 0.31, h - 1.119, ASH, "paint"
                )
                if i % 3 == 1:
                    self.box(
                        x,
                        -0.537,
                        -0.34,
                        0.268,
                        0.268,
                        h - 1.11,
                        (203, 168, 49),
                        "paint",
                    )
        for x in (-13.42, -5.11, 4.87, 17.06):
            self.box(x, -1.623, -0.31, 5.318, 1.12, 1.031, WHITE, "stone")
            self.box(x, -1.623, 0.711, 5.411, 1.171, 0.063, CREAM, "stone")
            for i in range(8):
                self.box(
                    x + (i - 3.5) * 0.636,
                    -1.63,
                    0.77,
                    0.638,
                    1.037,
                    self.rng.uniform(0.16, 0.42),
                    (68, 92, 49),
                    "plain",
                )


def build(m, key):
    b = Quay(rows()[key], REGISTER[key])
    b.frontage()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
