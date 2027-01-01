"""College Road, Woolston. Local profiles in metres east, north and ODN.

Keep the v2 outlines and ground datums. Side garages and one-storey
extensions sit under their own EA sections. The entrance side follows
the street photographs, including the change of direction at the bend.
See college.json for the source and uncertainty at each address.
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
    CLAY,
    COLOURS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
    raster,
)
from city_glen import STONE, Glen
from old_landmarks import tube
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/college.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


def frame(row, number):
    p = np.array(row["outline"][0])
    c = p[:-1].mean(axis=0)
    edges = np.diff(p, axis=0)
    # At the corner the old camera for 54 looks into the end wall.
    approach = {
        "54": (-0.27, 0.96),
        "69": (0.98, 0.22),
        "73": (1, 0),
        "G1": (0.98, 0.20),
        "G2": (0.25, -0.97),
        "G5": (0.98, -0.22),
    }.get(number, row["eye"] - c)
    outward = np.array(approach) / np.linalg.norm(approach)
    directions = edges / np.linalg.norm(edges, axis=1)[:, None]
    v = directions[
        np.argmax(abs(directions @ outward) ** 4 * np.linalg.norm(edges, axis=1))
    ]
    if number == "9":
        v = np.array([-edges[2, 1], edges[2, 0]]) / np.linalg.norm(edges[2])
    if v @ outward > 0:
        v = -v
    u = np.array([v[1], -v[0]])
    xy = (p - c) @ np.array([u, v]).T
    origin = c + u * (xy[:, 0].min() + xy[:, 0].max()) / 2 + v * xy[:, 1].min()
    return origin, u, v, (p - origin) @ np.array([u, v]).T


class College(Glen):
    def __init__(self, row, spec):
        self.number = n = spec["unit"]
        self.kind = spec["type"]
        self.hand = 1 if spec["door"] == "right" else -1
        self.origin, self.u, self.v, self.q = frame(row, n)
        Site.__init__(
            self, *self.origin, row["ground"], math.atan2(self.u[1], self.u[0])
        )
        self.shape = sh.Polygon(self.q)
        self.depth = self.shape.bounds[3]
        edge = self.q[self.q[:, 1] < 0.185, 0]
        self.x = (edge.min() + edge.max()) / 2
        self.w = np.ptp(edge)
        self.wall, self.panel, self.door = (COLOURS[k] for k in spec["finish"])
        self.role = (
            "brick"
            if spec["finish"][0] in ("red", "brown", "coral", "honey", "buffbrick")
            else "paint"
        )
        self.tile = TILES if spec["tiles"] == "red" else SLATE
        self.frame = DARK if n == "19" else FRAME
        self.single = self.kind in ("cottage", "outbuilding", "hall")
        self.base = max(0.075, self.surface(self.x, -0.556) + 0.159)
        self.roofs(row)

    def roofs(self, row):
        # Fit independent returns. A shared gable above the drive pair
        # at 8-22 has its ridge on the party wall, not in the unit centre.
        k = self.kind
        n = self.number
        hh, gg = raster()
        poly = sh.Polygon(row["outline"][0])
        a, b, c, d = poly.bounds
        x, y = np.meshgrid(
            np.arange(np.floor(a), np.ceil(c)) + 0.5,
            np.arange(np.floor(b), np.ceil(d)) + 0.5,
        )
        mask = sh.contains_xy(poly.buffer(-0.51), x, y)
        i, j = (1600 - y[mask]).astype(int), (2240 + x[mask]).astype(int)
        valid = hh[i, j] != -32768
        samples = (np.c_[x[mask], y[mask]][valid] - self.origin) @ np.array(
            [self.u, self.v]
        ).T
        h = (hh[i, j][valid] + gg[i, j][valid]) / 100 - self.z
        xx, yy = samples.T
        self.axis = int(
            k in ("rough", "tile", "canted", "centre", "outbuilding", "wide")
        )
        self.cut = min(
            self.depth,
            {
                "rough": 9.045,
                "villa": 14.60,
                "spine": 11.33,
                "tile": 8.5,
                "canted": 11.3,
                "centre": 9.74,
                "wide": 13.53,
                "cottage": 12.57,
            }.get(k, self.depth),
        )
        if n in ("7", "9"):
            self.cut = min(self.depth, 14.1)
        self.main = self.shape.intersection(sh.box(-35, -1, 35, self.cut))
        ridge = self.cut / 2 if self.axis else self.x
        if k == "spine":
            ridge = self.shape.bounds[0] if self.hand > 0 else self.shape.bounds[2]
            left, right = (
                (ridge, ridge + 4.72) if self.hand > 0 else (ridge - 4.72, ridge)
            )
            self.main = self.main.intersection(sh.box(left, -0.1, right, self.cut))
            self.x = (left + right) / 2
            self.w = right - left
        if n == "73":
            ridge = self.x
        self.annex = self.shape.difference(self.main)
        primary = sh.contains_xy(self.main.buffer(0.01), xx, yy)
        self.back = np.clip(
            np.median(h[~primary]) if any(~primary) else 2.63, 1.96, 5.6
        )
        pitch = {
            "spine": 0.52,
            "villa": 0.47,
            "outbuilding": 0.045,
            "cottage": 0.47,
            "hall": 0.50,
            "tile": 0.385,
            "rough": 0.58,
        }.get(k, 0.41)

        def fit(p):
            t = abs(samples[primary, self.axis] - ridge)
            heights = h[primary] + p * t
            high = np.median(heights)
            if not self.single:
                high = max(5.36 + (ridge if self.axis else self.w / 2) * p, high)
            return (
                np.mean(abs(heights - high).clip(0, 3)) + 0.31 * abs(p - pitch),
                high,
                p,
            )

        _, self.high, self.pitch = min(
            fit(p) for p in (pitch * 0.8, pitch, pitch * 1.17)
        )
        self.peak = ridge
        self.eave = self.high - self.pitch * (ridge if self.axis else self.w / 2)

    def shell(self):
        prism(
            self,
            self.main,
            -1.424,
            self.high,
            self.wall,
            self.role,
            self.axis,
            self.peak,
            self.pitch,
            self.tile,
        )
        if self.number == "25":
            # The return is two storeys for only its first three metres.
            # The 1 m raster falls to 22-23 m ODN at the garden end.
            split = 14.138
            upper = self.annex.intersection(sh.box(-4, 11.28, 4, split))
            prism(
                self,
                upper,
                -1.438,
                5.926,
                self.wall,
                self.role,
                1,
                11.34,
                0.178,
                self.tile,
            )
            lower = self.annex.intersection(sh.box(-4, split, 4, 17.27))
            prism(
                self,
                lower,
                -1.435,
                3.628,
                self.wall,
                self.role,
                1,
                split,
                0.316,
                (133, 84, 59),
            )
            self.box(1.135, 17.219, 2.561, 3.076, 0.152, 0.17, WHITE)
        elif self.annex.area > 0.014:
            prism(self, self.annex, -1.439, self.back, self.wall, self.role, roof=SLATE)
        if self.axis:
            self.box(self.x, -0.066, self.eave - 0.114, self.w, 0.207, 0.139, WHITE)
            self.box(self.x, -0.115, self.eave + 0.014, self.w, 0.211, 0.077, DARK)
        else:
            for a, b in pairwise(
                sorted({self.x - self.w / 2, self.x + self.w / 2, self.peak})
            ):

                def point(x, d):
                    return x, -0.104, self.high - self.pitch * abs(x - self.peak) + d

                self.poly(
                    [
                        point(a, -0.125),
                        point(b, -0.125),
                        point(b, 0.042),
                        point(a, 0.042),
                    ],
                    WHITE,
                    "paint",
                )
        if self.kind in ("outbuilding", "hall"):
            return
        # Follow the recorded back edge of the return rather than projecting
        # windows over a narrower utility wing.
        edges = [
            (a, b)
            for a, b in pairwise(self.q)
            if a[0] - b[0] > 1.37 and min(a[1], b[1]) > self.depth * 0.58
        ]
        if edges:
            a, b = max(edges, key=lambda pair: pair[0][1] + pair[1][1])
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
            w = np.linalg.norm(a - b)
            self.light(0, 0.032, 0.773, min(1.94, w - 0.399), 1.141)
            if a[1] <= self.cut + 0.06 and not self.single:
                self.light(0, 0.034, 3.348, min(w - 0.504, 1.574), 1.236)
            if self.number == "42":
                self.box(0, -0.923, 2.398, w, 2.053, 0.141, DARK)
                for s in (-1, 1):
                    self.box(s * w * 0.433, -1.836, -0.687, 0.135, 0.135, 3.149, WHITE)
            self.angles.pop()

    def gable(self, x, w, bottom, top, colour, trim, stud):
        # Facing, two bargeboards and the two sloping roof surfaces.
        b = self.box
        y = -0.869
        self.poly(
            [(x - w / 2, y, bottom), (x + w / 2, y, bottom), (x, y, top)],
            colour,
            "paint",
        )
        for s in (-1, 1):
            a = (x + s * w * 0.533, y - 0.084, bottom - 0.059)
            c = (x, y - 0.084, top + 0.063)
            self.poly(
                [a, c, (x, 1.914, c[2]), (a[0], 1.914, a[2])][::-s], self.tile, "tile"
            )
            self.poly(
                [a, c, (x, c[1], top - 0.094), (a[0], a[1], a[2] - 0.151)][::s],
                trim,
                "paint",
            )
        b(x, y, bottom - 0.131, w, 0.198, 0.135, trim, "paint")
        for j in range(-stud, stud + 1):
            dx = j * w * 0.168
            b(
                x + dx,
                y - 0.036,
                bottom,
                0.095,
                0.094,
                (top - bottom) * (1 - abs(dx) * 2 / w),
                trim,
                "paint",
            )

    def side(self, at, dist):
        self.angles.append((self.hand * math.pi / 2, at, dist))
        self.entry(0, 0, 1.168, self.base)
        self.light(0, 0.036, 3.569, 0.932, 1.112, 1)
        self.angles.pop()

    def spine(self):
        x = self.x
        s = self.hand
        w = self.w
        mid = x + s * 0.239
        self.side(x + s * w * 0.5, 4.116)
        self.box(
            mid,
            -0.036,
            0.02,
            3.284,
            0.111,
            5.184,
            self.panel,
            "paint" if self.panel == IVORY else "brick",
        )
        for z in (0.744, 3.517):
            self.light(mid, 0.103, z, 2.919, 1.328, 3)
        dx = x + s * (w * 0.5 + 0.832)
        self.box(dx, 7.46, -0.47, 1.663, 0.211, 2.692, self.wall, self.role)
        self.entry(dx, 7.289, 1.428, 0.122)
        self.box(dx, 7.195, 2.277, 1.752, 0.889, 0.136, DARK)
        if self.number in ("16", "18"):
            self.garden(mid, 2.935, 3.006)

    def tile_row(self):
        w = self.w
        s = self.hand
        x = self.x - s * 0.179 * w
        dx = self.x + s * w * 0.296
        b = self.box
        b(self.x, -0.047, 2.642, w, 0.151, self.eave - 2.682, self.panel, "tile")
        for j in range(10):
            b(
                self.x,
                -0.131,
                2.656 + j * (self.eave - 2.684) / 10,
                w,
                0.048,
                0.029,
                HEATH,
                "tile",
            )
        self.light(x, 0.151, 3.296, 1.992, 1.293, 3)
        self.light(dx, 0.151, 3.369, 0.892, 1.207, 1)
        if self.number == "5B":
            for i in range(11):
                b(x, -0.081, 0.014 + 0.196 * i, 2.831, 0.22, 0.181, WHITE)
        else:
            b(x, -0.171, -0.392, 2.966, 0.465, 2.864, WHITE, "paint")
            self.light(x, 0.422, 0.777, 2.697, 1.456, 3)
            b(x, -0.277, 2.412, 3.314, 0.728, 0.143, DARK)
        self.entry(dx, 0, 1.547, self.base)
        if self.number == "5":
            b(x, -0.431, 0.118, 2.878, 0.124, 0.559, (133, 79, 65), "paint")
            b(dx, -0.238, 2.164, 1.564, 0.572, 0.141, WHITE, "paint")
        if self.number == "1":
            for t in np.linspace(-2.83, 0.087, 16):
                b(
                    t,
                    -3.168,
                    self.surface(t, -3.168) - 0.112,
                    0.086,
                    0.093,
                    0.943,
                    IVORY,
                )
            b(-1.365, -3.169, 0.254, 2.981, 0.072, 0.089, WHITE)

    def arch_trim(self, x, trim, outer):
        z = self.base
        for a, b in pairwise(np.linspace(0, math.pi, 19)):

            def arc(t, r, d):
                return x + r * math.cos(t), -d, z + 1.984 + r * math.sin(t)

            self.poly(
                [
                    (x, -0.087, z + 1.984),
                    arc(a, outer - 0.183, 0.087),
                    arc(b, outer - 0.183, 0.087),
                ],
                (72, 79, 78),
                "glass",
            )
            self.poly(
                [
                    arc(a, outer - 0.191, 0.127),
                    arc(a, outer, 0.127),
                    arc(b, outer, 0.127),
                    arc(b, outer - 0.191, 0.127),
                ],
                trim,
                "brick" if trim == CLAY else "ashlar",
            )
        for t in (-1, 1):
            self.box(
                x + t * (outer - 0.095), -0.054, z - 0.084, 0.188, 0.159, 2.071, trim
            )

    def roughcast(self):
        n = self.number
        s = self.hand
        x = self.x - s * 1.171
        dx = self.x + s * 1.819
        self.bay(x, 3.237, self.eave)
        self.gable(
            x,
            3.369,
            self.eave,
            self.eave + 1.373,
            self.panel,
            WHITE,
            2 if n in ("28", "30", "38", "44") else 0,
        )
        self.light(dx, 0.048, 3.636, 1.018, 1.156)
        if n in ("38", "44", "46"):
            self.box(dx, -0.478, -0.373, 2.362, 1.061, 2.713, IVORY, "paint")
            self.entry(dx, -1.008, 1.884, self.base, False)
            self.box(dx, -0.578, 2.265, 2.637, 1.373, 0.109, WHITE)
            self.poly(
                [
                    (dx - 1.369, -1.309, 2.365),
                    (dx + 1.369, -1.309, 2.365),
                    (dx + 1.369, 0.048, 2.913),
                    (dx - 1.369, 0.048, 2.913),
                ],
                TILES,
                "tile",
            )
        else:
            self.entry(dx, 0, 1.294, self.base, False)
            self.arch_trim(dx, CLAY, 0.933)
        if n in ("24", "26", "28", "44", "46", "52", "54"):
            self.garden(x, 3.31, 3.185)
        if self.hand < 0:
            self.flue(self.x + self.w * 0.406)

    def period(self):
        n = self.number
        s = self.hand
        x = self.x - s * self.w * 0.192
        dx = self.x + s * self.w * 0.267
        if n == "7":
            dx = -2.36
            x = self.x
        self.single = True
        self.bay(x, 2.631, 2.864)
        self.entry(dx, 1.791 if n == "7" else 0, 1.146, self.base, False)
        if n != "7":
            self.arch_trim(dx, STONE, 0.805)
            self.trim(dx, 3.716, 0.804, 1.356, 1)
        self.trim(x, 3.611, 1.397, 1.536)
        if n in ("15", "19", "21", "23"):
            trim = DARK if n in ("21", "23") else IVORY
            for j in range(18):
                self.box(
                    self.x - s * (self.w / 2 - 0.156),
                    -0.056,
                    0.091 + 0.301 * j,
                    0.294 if j % 2 else 0.446,
                    0.156,
                    0.277,
                    trim,
                    "ashlar",
                )
            self.box(x, -0.087, 3.407, 1.699, 0.221, 0.142, trim)
        self.garden(x, 2.776, 2.521)
        if self.hand > 0 or n == "17":
            self.flue(0)

    def villa(self):
        n = self.number
        x = self.x
        b = self.box
        side = x + self.hand * self.w / 2
        self.side(side, 3.398)
        trim = {"45": DARK, "47": COLOURS["green"], "49": COLOURS["blue"]}.get(n, WHITE)
        b(x, -0.309, -0.693, 3.41, 0.73, 6.37, self.wall, self.role)
        if n == "45":
            b(x, -0.666, -0.183, 3.439, 0.081, 3.053, WHITE, "paint")
        for z in (0.842, 3.612):
            for s in (-1, 1):
                self.light(x + s * 0.739, 0.725, z, 1.107, 1.518, 1)
            b(x, -0.754, z + 1.603, 3.475, 0.249, 0.139, IVORY, "ashlar")
        b(x, -0.707, 2.789, 3.452, 0.114, 0.151, STONE, "ashlar")
        self.gable(x, 3.621, 5.672, max(6.682, self.high + 0.158), self.panel, trim, 0)
        self.garden(x, 3.446, 1.833)
        if n == "47":
            for j in range(11):
                u = x + (j - 5) * 0.285
                z = self.surface(u, -1.687)
                tube(
                    self,
                    u,
                    -1.644,
                    [
                        (z, 0.217),
                        (z + 1.574 + 0.132 * math.sin(j), 0.307),
                        (z + 1.799, 0.118),
                    ],
                    (71 + j, 93 + j, 54),
                    8,
                    "paint",
                )

    def cottage(self):
        x = self.x
        if self.number == "71":
            self.light(x - 1.516, 0.047, 1.005, 2.227, 1.055, 3)
            self.entry(x + 0.569, 0, 1.139, self.base, False)
            self.light(x + 2.507, 0.047, 0.921, 1.469, 1.233)
            self.poly(
                [
                    (x - 4.21, -0.05, 2.849),
                    (x + 4.21, -0.05, 2.849),
                    (x, -0.05, self.high - 0.071),
                ],
                DARK,
                "paint",
            )
            self.garden(x - 1.501, 3.631, 2.583)
            for j in range(7):
                u = x + (j - 3) * 0.426 - 0.643
                z = self.surface(u, -1.686)
                h = 0.737 + 0.831 * math.exp(-0.6 * (j - 5) ** 2)
                tube(
                    self,
                    u,
                    -1.686,
                    [(z - 0.17, 0.321), (z + h * 0.719, 0.413), (z + h, 0.153)],
                    (76 + j, 104 + j, 53),
                    8,
                    "paint",
                )
        else:
            self.light(x, 0.037, 0.815, 2.327, 1.22, 3)
            self.entry(-0.685, 1.812, 1.275, 0.147)
            self.light(-3.331, -1.775, 0.765, 2.015, 1.137, 3)

    def rear(self):
        # Only garden views have been identified at 25 and 42.
        # Keep the side fence within this site's width and follow the slope.
        if self.number == "25":
            self.angles.append((math.pi, -1.415, 10.873))
            self.light(0, 0.039, 3.574, 1.432, 1.139)
            self.entry(0, 0, 1.367, 0.146, False)
            self.angles.pop()
            self.angles.append((math.pi, 1.15, 14.146))
            self.light(0, 0.044, 3.751, 1.316, 1.125)
            self.angles.pop()
        else:
            self.flue(2.672)
        for side in (-1, 1):
            x = side * (self.w / 2 - 0.117)
            for j in range(6):
                y = self.depth + 0.647 + 1.178 * j
                z = self.surface(x, y)
                self.box(x, y, z - 0.238, 0.071, 1.169, 1.727, (140, 104, 72), "paint")
                self.box(x, y + 0.584, z - 0.239, 0.118, 0.124, 1.884, ASH)

    def shutters(self):
        count = max(1, round(self.w / 2.756))
        height = min(2.242, self.eave - 0.134)
        pitch = self.w / count
        for j in range(count):
            x = self.x + (j + 0.5 - count / 2) * pitch
            self.box(x, -0.039, -0.127, pitch - 0.178, 0.149, height + 0.168, WHITE)
            for i in range(12):
                self.box(
                    x,
                    -0.126,
                    height * i / 12,
                    pitch - 0.332,
                    0.096,
                    height / 12 - 0.016,
                    self.door,
                    "paint",
                )

    def large_site(self):
        if self.kind == "hall":
            # Address confirmed. Keep the doors and the pale trim provisional.
            self.entry(0, 0, 2.021, 0.148)
            self.box(0, -0.571, 2.402, 3.768, 1.331, 0.136, IVORY)
            for side in (-1, 1):
                self.box(
                    1.654 * side, -1.054, -0.34, 0.199, 0.197, 2.787, HEATH, "brick"
                )
                self.box(
                    5.589 * side, -0.107, -0.554, 0.423, 0.342, 3.584, HEATH, "brick"
                )
        else:
            self.entry(0, 0, 1.23, 0.136)
            for x in (-3.554, -1.582, 1.582, 3.554):
                self.light(x, 0.041, 0.871, 1.313, 1.319)
                self.light(x, 0.047, 3.575, 1.307, 1.237)


def build(m, key):
    b = College(rows()[key], REGISTER[key])
    b.shell()
    actions = {
        "rough": b.roughcast,
        "spine": b.spine,
        "tile": b.tile_row,
        "canted": b.period,
        "centre": b.period,
        "villa": b.villa,
        "cottage": b.cottage,
        "wide": b.large_site,
        "hall": b.large_site,
        "outbuilding": b.shutters,
    }
    actions[b.kind]()
    if b.number in ("25", "42"):
        b.rear()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
