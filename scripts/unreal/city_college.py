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
        if n in ("17", "49"):
            self.annex = self.shape.intersection(sh.box(-35, self.cut, 35, 30))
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

        if n == "16":
            # The garage roof starts at the far end of an open drive.
            self.annex = self.annex.difference(
                sh.box(self.x + self.w * 0.5, -1, 5, 7.186)
            )
        elif n == "17":
            # P_13093 on 7 May 2024. Rear well open to ground, between
            # the narrower descending service roof and the No 19 party wall.
            self.high, self.peak, self.pitch = 8.549, 5.449, 0.566
            self.eave = self.high - self.peak * self.pitch
            self.cut = 10.884
            plan = self.shape.difference(
                sh.box(-0.231, 8.584, 2.174, 11.538)
            ).difference(sh.box(-0.231, 10.86, 0.834, 18.0))
            self.main = plan.intersection(sh.box(-12, -1, 12, self.cut))
            self.annex = plan.intersection(sh.box(-12, self.cut, 12, 20))
        if n == "19":
            # The return edge has a redundant collinear point at its join.
            self.annex = self.shape.intersection(sh.box(-35, self.cut, 35, 30))
        if n in ("14", "16"):
            self.eave = self.high - self.pitch * self.w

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
        elif self.number == "17":
            for lo, hi, height, fall in [
                (self.cut, 11.948, 5.397, 0.18),
                (11.948, 14.062, 4.302, 0.73),
                (14.062, 17.36, 2.192, 0.012),
            ]:
                p = self.annex.intersection(sh.box(-12, lo, 12, hi))
                prism(
                    self,
                    p,
                    -1.432,
                    height,
                    self.wall,
                    self.role,
                    1,
                    lo - 0.004,
                    fall,
                    SLATE,
                )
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
        if self.number == "16":
            edge = x + w * 0.5
            tube(
                self,
                edge + 0.076,
                0.339,
                [(-0.579, 0.044), (self.eave - 0.063, 0.044)],
                DARK,
                8,
            )
            self.box(edge - 0.043, 5.619, self.eave - 0.133, 0.329, 11.52, 0.145, WHITE)
            self.box(edge + 0.099, 5.62, self.eave - 0.033, 0.101, 11.576, 0.074, DARK)
            self.box(edge + 0.066, 2.916, 1.284, 0.167, 0.383, 0.612, IVORY)
        else:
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
        if self.number == "16":
            # Glazed white porch recessed behind the main brickwork.
            self.entry(x + w * 0.5 + 0.713, 7.146, 1.393, self.base, False, drain=False)
            self.box(x + w * 0.5 + 0.704, 7.094, 2.291, 1.491, 0.336, 0.181, WHITE)
            self.garden(mid, 2.935, 3.006)
            return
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
        if self.number == "5":
            # Hamble sale, first house past the narrow gap beside 3A.
            # The entry returns around the brick cheek of the lower window.
            b(
                0,
                -0.092,
                2.647,
                w - 0.158,
                0.204,
                self.eave - 2.761,
                (167, 75, 47),
                "tile",
            )
            for j in range(15):
                b(0, -0.192, 2.663 + 0.169 * j, w - 0.173, 0.057, 0.029, HEATH, "tile")
            for xx, yy, zz, ww in [
                (-1.94, 0.061, 1.136, 1.035),
                (-1.831, 0.246, 3.582, 1.183),
                (1.352, 0.246, 3.552, 1.533),
            ]:
                self.light(xx, yy, zz, ww, 1.201 if zz > 2 else 0.998, 2)
            b(1.241, -0.318, -0.446, 3.18, 0.819, 2.963, self.wall, "brick")
            b(1.422, -0.744, -0.374, 2.514, 0.121, 1.295, WHITE, "paint")
            for j in range(5):
                b(1.422, -0.809, 0.049 + 0.147 * j, 2.543, 0.05, 0.029, IVORY)
            self.light(1.421, 0.823, 0.961, 2.327, 1.291, 3)
            b(1.421, -0.869, 1.843, 2.279, 0.104, 0.051, WHITE)
            self.entry(-0.911, 0, 0.996, self.base, False, drain=False)
            b(0.752, -0.47, 2.482, 4.393, 1.128, 0.159, WHITE)
            b(0.752, -0.487, 2.626, 4.421, 1.161, 0.066, DARK)
            b(-1.382, -0.789, -0.234, 0.086, 0.089, 2.788, WHITE)
            b(-2.873, -0.104, -0.794, 0.071, 0.184, 6.068, DARK)
            return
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

    def link_pair(self):
        # The roof below the open driveway leads to different returns.
        # 20 extends its own pitch before the hip, 22 turns across the back.
        from city_swift import crossing

        n = self.number
        e = 4.932
        s = self.hand
        peak = 27.113 - self.z
        side = self.peak
        f = np.array(
            [[s * -0.565, 0, peak + s * 0.565 * side], [0, -0.59, peak + 0.59 * 11.044]]
        )
        if n == "22":
            main = self.shape
            g = np.array(
                [[0, 0.603, peak - 0.603 * 11.044], [0, -0.59, peak + 0.59 * 11.044]]
            )
        else:
            main = self.shape.intersection(sh.box(-5, -1, 1.433, 17))
            extension = self.shape.difference(main)
            prism(self, extension, -1.119, 2.443, HEATH, "brick", roof=SLATE)
            g = np.array([[0, 0, 4.651]])
        crossing(self, main, 0, e, f, g, self.wall, SLATE, "brick")
        x = self.x + 0.136 * s
        z = self.base
        b = self.box
        b(x, -0.059, z - 0.158, 2.858, 0.219, 4.894, self.panel, "paint")
        for h in [0.697, 3.26]:
            self.light(x, 0.198, h, 2.786, 1.251, 3)
            b(x, -0.248, h + 1.001, 2.77, 0.046, 0.046, WHITE)
        for a, d in pairwise(sorted([self.peak, self.x + s * self.w * 0.5])):

            def point(u, r):
                return (u, -0.137, peak - 0.565 * abs(u - side) + r)

            self.poly(
                [point(a, -0.131), point(d, -0.131), point(d, 0.044), point(a, 0.044)],
                WHITE,
                "paint",
            )
        edge = self.x + s * self.w * 0.5
        end = 7.979 if n == "22" else 13.984
        b(edge, end * 0.5, e - 0.119, 0.189, end + 0.148, 0.131, WHITE)
        tube(
            self, edge + s * 0.082, 0.231, [(-0.47, 0.048), (e - 0.061, 0.048)], DARK, 8
        )
        door = edge + s * 0.933
        self.entry(door, 7.454, 1.497, z, False, drain=False)
        b(door, 7.419, z + 2.172, 1.893, 0.44, 0.133, WHITE)
        self.angles.append((s * math.pi * 0.5, edge, 4.026))
        for y, w in [(0, 1.05), (1.479, 0.649), (-1.559, 1.194)]:
            self.light(y, 0.048, 3.316, w, 1.105, 1 if w < 1 else 2)
        self.angles.pop()

    def forty(self):
        # Match the paired gables in the final frontage view at No 42.
        n = self.number
        s = self.hand
        wall = (166, 154, 134)
        pair32 = n in ("32", "34")
        if pair32:
            e, h = 25.304 - self.z, 27.902 - self.z
            wall = (185, 170, 147)
        else:
            e, h = 25.81 - self.z, 28.242 - self.z
        b = self.box
        z = self.base
        x = -s * 1.293
        door = s * 1.776
        prism(self, self.main, -1.125, e, wall, "paint", roof=SLATE)
        if self.annex.area > 0.22:
            prism(self, self.annex, -1.125, 2.73, HEATH, "brick", roof=SLATE)
        a = s * (self.w * 0.5 + 0.153)
        c = -s * (self.w * 0.5 + 0.007)
        f, g, u, v = (a, -0.225, e), (a, 9.206, e), (c, 9.206, e), (c, -0.225, e)
        p, q = (s * 0.163, 5.045, h), (c, 5.045, h)
        for face in ([f, g, p], [g, u, q, p], [v, f, p, q]):
            self.poly(face if s > 0 else face[::-1], (107, 79, 62), "tile")
        b(0, -0.087, e - 0.136, self.w + 0.186, 0.272, 0.14, WHITE)
        b(0, -0.224, e - 0.023, self.w + 0.204, 0.102, 0.084, DARK)
        b(a, 4.488, e - 0.112, 0.118, 9.427, 0.144, WHITE)
        b(
            0,
            0.064 if pair32 else -0.059,
            z - 0.531,
            self.w - 0.028,
            0.156,
            3.031,
            (163, 83, 54),
            "brick",
        )
        self.angles.append((s * math.pi / 2, s * self.w * 0.5, 4.528))
        b(0, -0.042, z - 0.524, 9.083, 0.137, 3.02, (166, 83, 55), "brick")
        self.light(-s * 1.111, 0.052, 3.541, 0.661, 1.218, 1)
        b(-s * 3.41, -0.121, z - 0.627, 0.074, 0.117, e - z + 0.612, DARK)
        self.angles.pop()
        if pair32:
            # No 30's wide view includes the porch and roughcast side
            # of 32. No 34 retains inferred lights beneath its measured hip.
            b(x, -0.292, -0.822, 3.278, 0.603, e + 0.762, wall, "paint")
            b(x, -0.343, -0.824, 3.283, 0.593, 3.447, HEATH, "brick")
            for y in [z + 0.693, e - 1.641]:
                self.light(x, 0.699, y, 2.852, 1.235, 4)
                b(x, -0.734, y + 0.973, 2.86, 0.104, 0.058, WHITE)
                b(x, -0.731, y - 0.061, 3.089, 0.147, 0.099, WHITE)
            self.gable(x, 3.433, e, e + 1.304, IVORY, WHITE, 0)
            for j in range(8):
                b(
                    x,
                    -0.903,
                    e + 0.067 + j * 0.148,
                    3.174 - j * 0.39,
                    0.089,
                    0.033,
                    WHITE,
                )
            self.light(door, 0.066, 3.594, 0.752, 1.008, 1)
            b(door, -0.112, 3.479, 0.941, 0.208, 0.154, CLAY, "brick")
            if n == "32":
                self.entry(door, 0, 1.467, z, False, drain=False)
                b(door, -0.373, z + 2.123, 2.544, 1.131, 0.118, WHITE)
                for t in (-1, 1):
                    b(door + 0.908 * t, -0.159, z + 1.783, 0.079, 0.237, 0.392, WHITE)
                for j in range(6):
                    b(
                        door,
                        j * 0.158 - 0.883,
                        z + 2.224 + j * 0.082,
                        2.536,
                        0.214,
                        0.113,
                        TILES,
                        "tile",
                    )
            else:
                self.entry(door, 0, 1.251, z, False, drain=False)
                self.arch_trim(door, CLAY, 0.887)
                self.flue(self.w * 0.47)
            return
        # Three canted faces, white casement heads and alternating hung courses.
        for j, (a1, b1) in enumerate(
            pairwise(
                [(-1.562, -0.089), (-1.025, -0.734), (1.025, -0.734), (1.562, -0.089)]
            )
        ):
            du, dv = np.subtract(b1, a1)
            width = math.hypot(du, dv)
            self.angles.append(
                (math.atan2(dv, du), x + (a1[0] + b1[0]) * 0.5, (a1[1] + b1[1]) * 0.5)
            )
            b(
                0,
                0.071,
                z - 0.641,
                width + 0.046,
                0.214,
                e - z + 0.562,
                (156, 73, 47),
                "brick",
            )
            for y in (z + 0.723, e - 1.662):
                self.light(0, 0.064, y, width - 0.153, 1.327, 2 if j == 1 else 1)
                b(0, -0.103, y + 1.042, width, 0.078, 0.049, WHITE)
                b(0, -0.094, y - 0.091, width + 0.061, 0.219, 0.087, WHITE)
            for k in range(12):
                base = z + 2.191
                step = (e - 1.751 - base) / 12
                b(
                    0,
                    -0.078,
                    base + k * step,
                    width + 0.014,
                    0.099,
                    step - 0.008,
                    [(152, 64, 43), (121, 61, 51), (170, 74, 47)][(j + k) % 3],
                    "tile",
                )
            self.angles.pop()
        self.gable(x, 3.661, e - 0.114, e + 1.377, WHITE, WHITE, 0)
        for k in range(9):
            b(
                x,
                -0.925,
                e + 0.062 + k * 0.126,
                3.017 - 0.338 * k,
                0.079,
                0.109,
                (222, 222, 212),
            )
        b(door, -0.379, z - 0.509, 2.275, 0.84, 2.902, HEATH, "brick")
        b(door, -0.846, z - 0.087, 1.803, 0.113, 2.286, WHITE)
        self.light(door - s * 0.562, 0.924, z + 0.262, 0.471, 1.769, 1)
        dx = door + s * 0.243
        b(
            dx,
            -0.931,
            z,
            0.96,
            0.162,
            2.131,
            (47, 55, 60) if n == "42" else (208, 210, 202),
        )
        for j in (-1, 1):
            b(
                dx + j * 0.191,
                -1.019,
                z + 1.087,
                0.146,
                0.054,
                0.871,
                (106, 129, 131),
                "glass",
            )
            b(door + j * 1.008, -0.902, z + 1.532, 0.116, 0.19, 0.287, DARK)
        b(dx, -1.039, z + 0.963, 0.243, 0.062, 0.037, ASH)
        b(door, -0.472, z + 2.222, 2.502, 1.188, 0.159, WHITE)
        self.poly(
            [
                (door - 1.233, -1.065, z + 2.344),
                (door + 1.233, -1.065, z + 2.344),
                (door + 1.233, 0.013, z + 2.922),
                (door - 1.233, 0.013, z + 2.922),
            ],
            (104, 77, 62),
            "tile",
        )
        self.light(door, 0.067, e - 1.638, 0.871, 1.136, 1)
        if n == "42":
            self.flue(2.829)
        self.angles.append((math.pi, 0, 9.077))
        for ux in (-1.454, 1.298):
            self.light(ux, 0.134, 3.567, 1.522, 1.214, 2)
        if n == "42":
            b(0, -1.181, 2.632, 5.041, 2.567, 0.166, SLATE)
            for j in range(4):
                self.light((j - 1.5) * 1.108, 0.152, 0.183, 1.039, 2.188, 1)
            for j in (-1, 1):
                b(j * 2.397, -2.337, -0.26, 0.118, 0.141, 2.912, (82, 80, 79))
        self.angles.pop()
        if n == "40":
            self.angles.append((math.pi, 0, 11.334))
            self.light(-0.354, 0.103, 0.822, 1.796, 1.188, 2)
            self.angles.pop()

    def adjoining(self):
        n = self.number
        b = self.box
        if n == "14":
            edge = self.x - self.w * 0.5
            b(edge + 0.032, 5.62, self.eave - 0.105, 0.183, 11.53, 0.116, WHITE)
            b(edge - 0.077, 5.62, self.eave - 0.029, 0.099, 11.555, 0.083, DARK)
            for y in (0.754, 3.54):
                self.light(0.645, 0.118, y, 2.823, 1.362, 3)
                b(0.645, -0.164, y + 1.045, 2.841, 0.068, 0.062, WHITE)
            b(-1.295, -0.114, -0.337, 0.087, 0.162, self.eave + 0.302, DARK)
            b(-2.345, 7.479, -0.299, 1.843, 0.249, 2.778, HEATH, "brick")
            self.entry(-2.435, 7.273, 1.316, self.base, drain=False)
            b(-2.394, 7.382, 2.412, 1.966, 0.53, 0.178, WHITE)
        elif n == "17":
            # The shared stone entrance and narrow sash already belong to
            # the adjoining model. Never stamp another on this frontage.
            x = 0.209
            self.single = True
            self.capped_bay(x, 2.326, 2.712)
            self.trim(x, 3.523, 1.431, 1.581, 1)
            b(x, -0.129, 3.398, 1.681, 0.231, 0.167, STONE, "ashlar")
            b(x, -0.096, 5.123, 1.769, 0.164, 0.212, STONE, "ashlar")
            for t in (-1, 1):
                b(x + t * 0.832, -0.091, 3.492, 0.147, 0.137, 1.727, STONE, "ashlar")
            for t in range(14):
                b(x + (t - 6.5) * 0.154, -0.824, 2.467, 0.102, 0.087, 0.149, IVORY)
            self.garden(x, 2.566, 2.418)
            self.flue(1.715)
        elif n == "25":
            # Sale frame 2 shows the actual entrance on the side.
            for y in (0.761, 3.605):
                self.light(-0.426, 0.083, y, 2.714, 1.332, 3)
                b(-0.426, -0.112, y - 0.088, 2.837, 0.183, 0.089, WHITE)
            b(-2.431, -0.106, -0.241, 0.393, 0.184, 6.042, (132, 119, 99), "stone")
            self.side(-2.612, 3.314)
            self.flue(2.138)
            self.angles.append((-math.pi / 2, -0.364, 13.974))
            self.entry(-1.258, 0, 1.014, 0.098, False)
            self.light(0.591, 0.11, 1.016, 1.649, 1.122, 3)
            self.angles.pop()
        elif n == "27":
            self.single = True
            self.bay(-0.161, 2.549, 2.675)
            self.light(-0.138, 0.142, 3.598, 1.556, 1.42, 2)
            self.side(2.61, 3.682)
        else:
            self.villa()
            grey = (108, 140, 149)
            for z in (0.63, 3.372):
                b(0, -0.824, z, 3.463, 0.143, 0.12, grey)
                for x in (-0.762, 0.762):
                    b(x, -0.837, z + 1.516, 1.167, 0.16, 0.063, grey)
            b(0, -0.835, 2.789, 3.463, 0.152, 0.132, grey)
            b(0, -0.833, 5.669, 3.587, 0.169, 0.133, grey)
            self.angles.append((-math.pi / 2, -2.338, 1.662))
            b(0, -0.293, 2.33, 0.049, 0.552, 0.089, DARK)
            b(0, -0.563, 2.297, 0.473, 0.131, 0.386, (111, 111, 105))
            self.angles.pop()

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

    def capped_bay(self, x, width, h):
        # Three narrow raised bays below the dentil trim. All have pale
        # masonry aprons. The dark joinery at 19 runs down to a grey foot.
        dark = self.number == "19"
        outside = width * 0.51
        corner = width * 0.298
        poly = np.array(
            [(-outside, 0.045), (-corner, -0.583), (corner, -0.583), (outside, 0.045)]
        )
        for a, b in pairwise(poly):
            length = np.linalg.norm(b - a)
            self.angles.append(
                (
                    math.atan2(*(b - a)[::-1]),
                    x + (a[0] + b[0]) * 0.5,
                    (a[1] + b[1]) * 0.5,
                )
            )
            self.box(
                0, 0.083, -0.816, length + 0.061, 0.222, h + 0.714, IVORY, "ashlar"
            )
            self.box(
                0, -0.04, -0.635, length + 0.077, 0.103, 0.836, DARK if dark else WHITE
            )
            self.light(0, 0.106, 0.677, length - 0.115, h - 1.122, 1)
            self.box(0, -0.048, h - 0.207, length + 0.121, 0.395, 0.156, IVORY)
            self.angles.pop()
            self.poly(
                [
                    (x + a[0] * 1.079, a[1] - 0.207, h - 0.071),
                    (x + b[0] * 1.079, b[1] - 0.207, h - 0.071),
                    (x, 0.168, h + 0.473),
                ],
                self.tile,
                "tile",
            )
        self.box(x, -0.241, h - 0.178, width + 0.073, 0.893, 0.117, DARK)

    def period(self):
        n = self.number
        s = self.hand
        x = self.x - s * self.w * 0.192
        dx = self.x + s * self.w * 0.267
        if n == "7":
            dx = -2.36
            x = self.x
        self.single = True
        if n in ("15", "19"):
            self.capped_bay(x, 2.391, 2.864)
        else:
            self.bay(x, 2.631, 2.864)
        if n != "19":
            self.entry(
                dx, 1.791 if n == "7" else 0, 1.146, self.base, False, drain=n != "15"
            )
        if n not in ("7", "19"):
            self.arch_trim(dx, STONE, 0.805)
            self.trim(dx, 3.716, 0.804, 1.356, 1)
        self.trim(x, 3.611, 1.397, 1.536)
        if n in ("15", "19"):
            b = self.box
            px = 0.402 if n == "15" else -1.982
            tube(
                self, px, -0.094, [(-0.46, 0.044), (self.eave - 0.069, 0.044)], DARK, 8
            )
            for i in range(15):
                b(x + (i - 7) * 0.151, -0.831, 2.604, 0.081, 0.103, 0.125, WHITE)
            for side in [-1, 1]:
                b(x + side * 0.776, -0.093, 3.529, 0.147, 0.226, 1.694, WHITE, "ashlar")
            b(x, -0.111, 5.184, 1.758, 0.206, 0.134, WHITE, "ashlar")
            b(x, -0.088, 3.474, 1.718, 0.288, 0.117, WHITE, "ashlar")
            if n == "15":
                b(dx, -0.139, 2.857, 1.874, 0.289, 0.141, IVORY, "ashlar")
                b(dx, -0.159, 2.987, 2.101, 0.325, 0.077, WHITE, "ashlar")
                for side in [-1, 1]:
                    b(
                        dx + side * 0.727,
                        -0.143,
                        2.487,
                        0.203,
                        0.307,
                        0.341,
                        IVORY,
                        "ashlar",
                    )
                for a in np.linspace(0.167, math.pi - 0.167, 7):

                    def ray(r, s, a=a):
                        return (
                            dx + r * math.cos(a) + s * math.sin(a),
                            -0.165,
                            self.base + 1.989 + r * math.sin(a) - s * math.cos(a),
                        )

                    self.poly(
                        [
                            ray(0.086, -0.018),
                            ray(0.625, -0.018),
                            ray(0.625, 0.018),
                            ray(0.086, 0.018),
                        ],
                        IVORY,
                        "paint",
                    )
                for a, beta in pairwise(np.linspace(0, math.pi, 19)):

                    def cap(t, r):
                        return (
                            dx + r * math.cos(t),
                            -0.16,
                            5.083 + r * 0.461 * math.sin(t),
                        )

                    self.poly(
                        [
                            cap(a, 0.429),
                            cap(a, 0.597),
                            cap(beta, 0.597),
                            cap(beta, 0.429),
                        ],
                        IVORY,
                        "ashlar",
                    )
                b(dx, -0.117, 3.664, 1.087, 0.279, 0.138, IVORY, "ashlar")
            else:
                b(x, -0.097, 0.097, 1.777, 0.196, 0.486, DARK)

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

    def corner_pair(self):
        """37 and the attached 39, looking along College Road from the corner."""
        from city_swift import BRICK, crossing

        pale = self.number == "37"
        b = self.box
        side = self.hand
        wall = WHITE if pale else BRICK
        navy = (37, 51, 74)
        head = navy if pale else IVORY
        edge = navy if pale else (98, 60, 54)
        # Fit the common hip and each front gable independently. The narrow
        # rear pair rises towards a shared longitudinal ridge.
        q = self.q
        split = q[2 if pale else 4, 1]
        cutpoint = q[5 if pale else 1]
        p = cutpoint + (q[0] - cutpoint) * (
            (split - cutpoint[1]) / (q[0, 1] - cutpoint[1])
        )
        main = sh.Polygon([p, *q[2:6]] if pale else [p, *q[1:5]])
        rear = sh.Polygon([p, *q[:3]] if pale else [p, *q[4:]])
        z = 20.05 - self.z
        top = 7.924 + z
        a = 2.314
        peak = 6.817 + z
        first = np.array(
            [
                (0, 0, top),
                (-0.459 * side, 0, 5.789 + z + 0.459 * a),
                (0, 0.408, 5.827 + z),
                (0, -0.455, 10.483 + z),
            ]
        )
        second = np.array(
            [(0.529, 0, peak), (-0.529, 0, peak), (0, -1.356, peak + 3.585)]
        )
        crossing(self, main, 0, 5.731 + z, first, second, wall, SLATE)
        prism(
            self, rear, -1.228, 7.082 + z, wall, self.role, 0, -side * a, 0.519, SLATE
        )
        # The blue trim stops at the party line. The red neighbour retains
        # pale paired heads and a thin band on either side of the spandrel.
        x = self.x
        b(x, -0.293, -0.474, 3.501, 0.862, 6.198, wall, self.role)
        for y in (0.817, 3.631):
            for i in (-1, 1):
                px = x + i * 0.754
                self.light(px, 0.767, y, 0.979, 1.47, 1)
                b(px, -0.903, y - 0.112, 1.199, 0.206, 0.096, head)
            b(x, -0.807, y + 1.547, 3.517, 0.257, 0.2, head)
        b(x, -0.821, 5.422, 3.548, 0.226, 0.099, head)
        if pale:
            b(x, -0.736, -0.327, 3.533, 0.157, 0.513, DARK)
            b(-1.739, -0.393, -0.267, 0.144, 0.81, 0.451, DARK)
            b(-2.29, 5.193, -0.322, 0.151, 10.443, 0.512, DARK)
            b(-2.291, 5.201, 2.79, 0.075, 10.422, 0.068, IVORY)
        else:
            for y in (2.674, 2.974):
                b(x, -0.781, y, 3.528, 0.135, 0.142, IVORY, "ashlar")
        self.gable(x, 3.567, 5.696, peak, WHITE if pale else IVORY, edge, -1)
        if not pale:
            for s in (-1, 1):
                self.poly(
                    [
                        (x + s * 0.117, -0.937, 5.675),
                        (x + s * 0.352, -0.937, 5.675),
                        (x + s * 0.749, -0.937, 6.225),
                        (x + s * 0.594, -0.937, 6.317),
                    ],
                    edge,
                    "paint",
                )
        for s in (-1, 1):
            b(x + s * 1.644, -0.731, 0.183, 0.105, 0.158, 5.247, wall, self.role)
        self.angles.append((side * math.pi / 2, side * 2.287, 4.135))
        b(0, -0.046, -0.113, 1.271, 0.157, 2.329, IVORY)
        b(0, -0.125, 0.087, 0.967, 0.087, 1.982, WHITE)
        b(0.314, -0.174, 0.957, 0.081, 0.119, 0.146, DARK)
        b(0, -0.214, -0.46, 1.273, 0.444, 0.54, ASH, "stone")
        for u in (-0.198, 0.198):
            b(u, -0.178, 0.964, 0.307, 0.058, 0.972, (77, 95, 104), "glass")
        self.light(0.096, 0.057, 3.608, 0.931, 1.343, 1)
        self.angles.pop()
        if not pale:
            self.garden(x, 3.732, 1.921)
        self.angles.append((math.pi, -side * 0.644, 14.608))
        self.light(0.29 * side, 0.051, 3.581, 1.12, 1.217, 1)
        self.light(0.239 * side, 0.044, 0.931, 1.282, 1.252, 2)
        self.angles.pop()
        self.angles.append((math.pi, side * 1.611, 10.411))
        self.light(0.0, 0.035, 3.754, 0.691, 1.02, 1)
        b(0, -0.119, -0.175, 0.949, 0.193, 2.415, WHITE)
        b(0, -0.239, 0.991, 0.681, 0.081, 1.017, (77, 95, 104), "glass")
        self.angles.pop()
        if pale:
            b(1.887, 2.892, 6.501, 0.623, 0.819, 1.668, BRICK, "brick")
            b(1.887, 2.892, 8.098, 0.749, 0.935, 0.123, IVORY)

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
    if b.number in ("37", "39"):
        b.corner_pair()
    elif b.number in ("20", "22"):
        b.link_pair()
    elif b.number in ("32", "34", "40", "42"):
        b.forty()
    else:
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
    if b.number in ("14", "17", "25", "27", "49"):
        b.adjoining()
    elif b.number not in ("20", "22", "32", "34", "37", "39", "40", "42"):
        actions[b.kind]()
    if b.number == "25":
        b.rear()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
