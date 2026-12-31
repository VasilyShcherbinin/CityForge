"""Weston Grove Road, Woolston. Each release ID keeps its own EA datum.

Side entrances sit behind the projecting brick bays on the uphill pairs.
The road turns at the upper end, so a shared street bearing would misalign
the last six houses. See weston.json for the face examined on each terrace.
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
from city_college import College, frame
from city_glen import STONE
from city_northbrook import Northbrook
from old_landmarks import tube
from precinct_north import logo
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/weston.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Weston(Northbrook):
    def __init__(self, r, spec):
        self.number = n = spec["unit"]
        self.hand = 1 if spec["door"] == "right" else -1
        self.kind = k = spec["type"]
        self.origin, self.u, self.v, self.q = frame(r, "Weston")
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.shape = sh.Polygon(self.q)
        self.wall, self.panel, self.door = [COLOURS[c] for c in spec["finish"]]
        self.role = (
            "brick" if spec["finish"][0] in ("brown", "red", "coral") else "paint"
        )
        self.tile = TILES if spec["tiles"] == "red" else SLATE
        self.single = k == "store"
        self.frame = FRAME
        edge = self.q[self.q[:, 1] < 0.39, 0]
        self.x = (edge.min() + edge.max()) / 2
        self.w = np.ptp(edge)
        self.depth = self.shape.bounds[3]
        self.base = max(0.056, self.surface(self.x, -0.462) + 0.163)
        if n == "39":
            self.base = max(0.418, self.base)
        self.profile(r)

    def profile(self, row):
        hh, gg = raster()
        poly = sh.Polygon(row["outline"][0])
        a, b, c, d = poly.bounds
        x, y = np.meshgrid(
            np.arange(np.floor(a), np.ceil(c)) + 0.5,
            np.arange(np.floor(b), np.ceil(d)) + 0.5,
        )
        mask = sh.contains_xy(poly.buffer(-0.556), x, y)
        i, j = (1600 - y[mask]).astype(int), (2240 + x[mask]).astype(int)
        valid = hh[i, j] != -32768
        samples = (np.c_[x[mask], y[mask]][valid] - self.origin) @ np.array(
            [self.u, self.v]
        ).T
        h = (hh[i, j][valid] + gg[i, j][valid]) / 100 - self.z
        n = self.number
        k = self.kind
        x, y = samples.T
        self.axis = int(k not in ("villa", "peak", "grove", "modern"))
        self.peak = self.x
        self.cut = self.depth
        if k in ("villa", "peak"):
            self.cut = min(self.depth, 10.34)
        if k in ("arch", "cottage", "hood", "detached", "wide", "modern"):
            self.cut = min(self.depth, 10.375)
        if n in ("3", "5"):
            self.cut = 8.802
        if n == "Grove":
            self.peak = 0
        if n == "Poulten":
            self.x = 2.164
            self.w = 15.634
        left, right = (
            (-5.643, 11.4)
            if n == "Poulten"
            else (-4.866, 5.13)
            if n == "53"
            else (-38, 38)
        )
        self.main = self.shape.intersection(sh.box(left, -1, right, self.cut))
        valid = (x > left) & (x < right) & (y <= self.cut)
        self.attach = []
        if n in ("Poulten", "53"):
            side = self.shape.intersection(sh.box(-34, -1, 34, self.cut)).difference(
                self.main
            )
            self.attach.append((side, 2.583 if n == "Poulten" else 3.192))
        tail = min(self.depth, self.cut + 3.578)
        for start, end in ((self.cut, tail), (tail, self.depth)):
            if end - start < 0.024:
                continue
            zone = self.shape.intersection(sh.box(-38, start, 38, end))
            z = h[(y > start) & (y <= end)]
            self.attach.append(
                (zone, np.clip(np.median(z) if len(z) else 2.71, 1.95, 6.295))
            )
        if self.axis:
            self.peak = self.cut * 0.497
        pitch = (
            0.046
            if k == "store"
            else 0.404
            if k in ("villa", "peak", "modern")
            else 0.479
        )
        if k in ("block", "court", "wide", "grove"):
            pitch = 0.259
        ridge = samples[valid, self.axis]

        def candidate(s):
            offset = abs(ridge - self.peak) * s
            top = np.median(h[valid] + offset)
            width = self.peak if self.axis else self.w / 2
            if not self.single:
                top = max(top, 5.233 + width * s)
            return (
                np.mean(abs(top - offset - h[valid]).clip(0, 3))
                + 0.193 * abs(s - pitch),
                top,
                s,
            )

        _, self.high, self.pitch = min(
            candidate(z * pitch) for z in (0.681, 0.874, 1, 1.153, 1.294)
        )
        self.eave = self.high - self.pitch * (self.peak if self.axis else self.w / 2)

    def shell(self):
        prism(
            self,
            self.main,
            -1.339,
            self.high,
            self.wall,
            self.role,
            self.axis,
            self.peak,
            self.pitch,
            self.tile,
        )
        for zone, z in self.attach:
            prism(self, zone, -1.331, z, self.wall, self.role, roof=SLATE)
        if self.axis:
            self.box(self.x, -0.071, self.eave - 0.113, self.w, 0.211, 0.149, WHITE)
            self.box(self.x, -0.095, self.eave + 0.024, self.w, 0.251, 0.091, DARK)
        if self.single:
            return
        edges = [
            (a, b)
            for a, b in pairwise(self.q)
            if a[0] - b[0] > 1.361 and a[1] > 0.63 * self.depth
        ]
        if edges:
            a, b = max(edges, key=lambda p: p[0][1] + p[1][1])
            w = np.linalg.norm(a - b)
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
            self.light(0, 0.039, 0.713, min(1.903, w - 0.308), 1.236)
            if a[1] <= self.cut + 0.14 or (self.attach and self.attach[-1][1] > 4.72):
                self.light(0, 0.039, 3.315, min(1.649, w - 0.308), 1.166)
            self.angles.pop()

    def side(self, at):
        x = self.x + self.hand * self.w / 2
        self.angles.append((self.hand * math.pi / 2, x, at))
        self.portal(0, False)
        self.light(0, 0.041, 3.556, 0.841, 1.123, 1)
        self.box(0, -0.243, 2.316, 1.684, 0.656, 0.117, SLATE)
        self.angles.pop()

    def hedge(self, x, y, span, h):
        count = max(4, round(span / 0.324))
        for i in range(count):
            u = x + span * ((i + 0.5) / count - 0.5)
            z = self.surface(u, y)
            tube(
                self,
                u,
                y,
                [
                    (z - 0.12, 0.21),
                    (z + 0.75 * h, 0.286),
                    (z + h + math.sin(i) * 0.077, 0.158),
                ],
                (63 + i % 5 * 5, 94 + i % 4 * 4, 44),
                7,
                "paint",
            )

    def villa(self):
        n = self.number
        x = self.x
        w = self.w
        k = self.kind
        z = self.base
        self.side(3.117)
        if k == "villa":
            # Two tiers of canted glazing, individual brick piers and
            # contrasting courses returning along the splayed lights.
            for i, (a, b) in enumerate(
                pairwise(
                    [(-1.615, 0.023), (-1.012, -0.697), (1.012, -0.697), (1.615, 0.023)]
                )
            ):
                dx, dy = np.subtract(b, a)
                width = math.hypot(dx, dy)
                self.angles.append(
                    (math.atan2(dy, dx), x + (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                )
                self.box(
                    0, 0.078, -0.692, width + 0.084, 0.205, 6.355, self.wall, self.role
                )
                for c in (0.731, 3.49):
                    self.light(
                        0, 0.055, z + c, width - 0.217, 1.556, 2 if i == 1 else 1
                    )
                    self.box(
                        0,
                        -0.071,
                        z + c + 1.642,
                        width + 0.091,
                        0.211,
                        0.177,
                        IVORY,
                        "ashlar",
                    )
                    self.box(
                        0,
                        -0.088,
                        z + c - 0.164,
                        width + 0.124,
                        0.22,
                        0.121,
                        self.panel,
                        "paint",
                    )
                for c in (2.604, 2.963):
                    self.box(
                        0,
                        -0.058,
                        z + c,
                        width + 0.057,
                        0.165,
                        0.078,
                        self.panel,
                        "brick",
                    )
                if n == "11":
                    for j in range(5):
                        self.box(
                            0,
                            -0.091,
                            z + 2.514 + j * 0.147,
                            width,
                            0.128,
                            0.157,
                            self.panel,
                            "tile",
                        )
                self.angles.pop()
            for side in (-1, 1):
                if n in (
                    "11",
                    "13",
                    "15",
                    "17",
                    "19",
                    "21",
                    "23",
                    "25",
                    "31",
                    "33",
                    "37",
                ):
                    for i in range(12):
                        self.box(
                            x + side * (w * 0.5 - 0.119),
                            -0.04,
                            0.193 + i * 0.431,
                            0.286 if i % 2 else 0.179,
                            0.122,
                            0.21,
                            self.panel,
                            "ashlar",
                        )
            field = self.wall if n in ("52", "56") else IVORY
            College.gable(
                self, x, 3.636, 5.631, max(6.855, self.high + 0.043), field, WHITE, 0
            )
            if self.hand < 0:
                self.flue(x + w * 0.411)
        else:
            # The low red pair have a narrow feature above the window.
            # At 44/46 the projecting gable runs nearly the whole width.
            front = w - 0.101 if k == "peak" else 2.507
            self.box(x, -0.364, 2.891, front, 0.823, 2.46, self.wall, self.role)
            self.box(x, -0.345, 2.786, front + 0.046, 0.921, 0.112, DARK)
            self.light(x, 0.039, 0.941, 2.455, 1.183, 3)
            self.light(x, 0.814, 3.5, 2.101, 1.361, 3)
            College.gable(
                self, x, front, 5.349, max(6.72, self.high), self.wall, WHITE, 0
            )
            if n in ("44", "46"):
                s = self.hand
                self.box(
                    x + s * 2.247,
                    -0.287,
                    -0.314,
                    0.866,
                    0.607,
                    2.702,
                    self.wall,
                    self.role,
                )
                self.angles.append((0, x + s * 2.176, -0.618))
                self.portal(0, False)
                self.angles.pop()
            if n in ("3", "5"):
                u = x + self.hand * w * 0.442
                for j in range(14):
                    self.box(
                        u,
                        -0.104 - j * 0.225,
                        -0.251,
                        0.084,
                        0.215,
                        1.156,
                        (138, 61, 45),
                        "paint",
                    )
                if n == "5":
                    for j in range(9):
                        self.box(
                            u - 0.98 + j * 0.115,
                            -3.148,
                            -0.228,
                            0.035,
                            0.044,
                            1.196,
                            DARK,
                        )
                    self.box(u - 0.508, -3.148, 0.849, 1.011, 0.065, 0.069, DARK)
        if n in (
            "15",
            "17",
            "19",
            "21",
            "23",
            "25",
            "31",
            "33",
            "35",
            "52",
            "56",
            "58",
        ):
            self.garden(x, w * 0.773, 2.65)
        if n in ("19", "21", "23", "25", "31", "33", "58"):
            self.hedge(x, -2.135, w * 0.786, 1.56 if n == "58" else 0.993)
        if n == "58":
            self.box(x - 1.778, 4.575, 6.144, 1.659, 4.872, 2.037, SLATE, "tile")
            self.box(x - 1.779, 4.575, 8.134, 1.905, 5.054, 0.114, DARK)
            self.angles.append((-math.pi / 2, x - 2.625, 4.575))
            self.light(0, 0.045, 6.743, 2.962, 1.129, 3)
            self.angles.pop()
        if n == "48":
            # Two palms visible on the left beyond the drive.
            for i in range(2):
                u = x - 1.313 - i * 0.714
                ground = self.surface(u, -2.646)
                high = ground + 3.433 - i * 0.497
                tube(
                    self,
                    u,
                    -2.646,
                    [(ground - 0.216, 0.166), (high, 0.121)],
                    HEATH,
                    8,
                    "paint",
                )
                for a in np.linspace(0, math.tau, 13)[:-1]:
                    c, s = math.cos(a), math.sin(a)
                    p = (u, -2.646, high)
                    t = (
                        u + c * 1.374,
                        -2.646 + s * 1.374,
                        high + 0.551 * math.sin(3 * a),
                    )
                    self.poly(
                        [
                            p,
                            (
                                u + 0.72 * c - 0.21 * s,
                                -2.646 + 0.72 * s + 0.21 * c,
                                high + 0.547,
                            ),
                            t,
                            (
                                u + 0.72 * c + 0.21 * s,
                                -2.646 + 0.72 * s - 0.21 * c,
                                high + 0.547,
                            ),
                        ],
                        (94, 124, 51),
                        "paint",
                    )

    def home(self):
        n = self.number
        x = self.x
        w = self.w
        k = self.kind
        s = self.hand
        if k == "cottage":
            self.side(3.06)
            self.window_bay(x)
            self.light(x, 0.044, 3.477, 1.531, 1.33, 2)
            if s < 0:
                self.flue(x + w * 0.391)
            if n == "4":
                for i in range(7):
                    self.box(
                        x + 1.802, -0.089, 0.858 + i * 0.14, 0.664, 0.047, 0.053, DARK
                    )
            if n in ("10", "22", "29"):
                self.garden(x, 2.134, 2.172)
            return
        dx = x + s * w * 0.309
        cx = x - s * w * 0.157
        self.portal(dx, k in ("arch", "detached"))
        if k in ("arch", "detached") and n != "16":
            self.window_bay(cx)
            self.light(dx, 0.051, 3.567, 0.796, 1.245, 1)
        else:
            span = min(2.605, w * 0.528)
            self.box(
                cx, -0.196, -0.513, span + 0.218, 0.453, 2.948, self.wall, self.role
            )
            self.light(cx, 0.455, 0.882, span, 1.274, 3)
            self.box(cx, -0.241, 2.385, span + 0.368, 0.751, 0.14, DARK)
            self.poly(
                [
                    (cx - span * 0.559, -0.693, 2.506),
                    (cx + span * 0.559, -0.693, 2.506),
                    (cx + span * 0.559, 0.037, 2.954),
                    (cx - span * 0.559, 0.037, 2.954),
                ],
                self.tile,
                "tile",
            )
        self.light(cx, 0.049, 3.452, 1.445, 1.396)
        if n in ("28", "32", "36", "38", "24"):
            self.light(dx, 0.054, 3.534, 1.018, 1.252)
        if n in ("14", "16", "18", "34,34a", "39"):
            self.garden(cx, 2.35, 2.627)
        if n == "39":
            for j in range(13):
                self.box(
                    x + 2.574,
                    -0.07,
                    0.195 + j * 0.39,
                    0.265,
                    0.18,
                    0.282,
                    STONE,
                    "ashlar",
                )
            for j in range(3):
                self.box(
                    cx, -3.04, -0.49 + 0.295 * j, 3.511, 0.38, 0.276, STONE, "ashlar"
                )

    def court(self):
        n = self.number
        # Solent Court has a second entrance and a line of high narrow
        # windows returning along the College Road approach.
        if n == "51":
            for x in (-4.67, -1.62, 1.536, 4.669):
                self.light(x, 0.061, 3.692, 1.164, 1.469, 1)
                if x != -1.62:
                    self.light(x, 0.061, 0.777, 1.248, 1.445, 2)
            self.portal(-1.62, True)
            self.box(0, -0.114, 3.073, 12.65, 0.239, 0.116, ASH, "ashlar")
            self.box(0, -0.117, 5.695, 12.672, 0.252, 0.119, IVORY)
            for s in (-1, 1):
                self.angles.append((s * math.pi / 2, s * 6.301, 5.311))
                for x in (-3.595, -0.19, 3.652):
                    self.light(x, 0.037, 3.611, 1.149, 1.36, 1)
                    if x != -0.19:
                        self.light(x, 0.039, 0.881, 1.392, 1.295)
                self.portal(-0.19, True)
                self.box(0, -0.114, 3.071, 10.55, 0.237, 0.121, ASH, "ashlar")
                self.angles.pop()
            self.garden(2.726, 5.746, 2.838)
        elif n == "Grove":
            x = 3.355
            for h in (0.883, 3.44):
                self.light(x, 0.074, h, 2.25, 1.321, 3)
                self.light(-3.368, -0.812, h, 2.17, 1.388, 3)
            self.box(-0.167, 0.012, 2.664, 3.684, 2.077, 0.224, WHITE)
            self.box(-0.087, 0.719, -0.416, 3.247, 0.412, 3.082, self.wall, "brick")
            for u in (-1.806, 1.308):
                self.box(u, -0.731, -0.429, 0.223, 0.24, 3.097, self.wall, "brick")
            self.box(-0.143, 0.78, 2.84, 1.031, 0.187, 2.071, COLOURS["red"], "paint")
            for j in range(16):
                self.box(-1.864 + j * 0.224, -1.012, 2.8, 0.038, 0.037, 0.956, DARK)
            self.box(-0.143, -1.013, 3.711, 3.566, 0.062, 0.059, DARK)
            for i in range(7):
                for j in range(7):
                    self.box(
                        -0.352 + j * 0.244,
                        0.491,
                        0.094 + i * 0.328,
                        0.226,
                        0.086,
                        0.314,
                        (120, 141, 133),
                        "glass",
                    )
            self.angles.append((0, -1.288, 0.484))
            self.portal(0, False)
            self.angles.pop()
        else:
            reach = min(self.w * 0.39, 4.378)
            for x in np.linspace(-reach, reach, 5):
                q = self.x + x
                self.light(q, 0.059, 3.515, 1.325, 1.266)
                if abs(x) > 0.1:
                    self.light(q, 0.064, 0.802, 1.374, 1.364)
            self.portal(self.x, False)
            if n == "West1":
                a, b = self.q[1:3]
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                for x in (-4.638, -2.143, 2.143, 4.638):
                    for z in (0.921, 3.397):
                        self.light(x, 0.05, z, 1.261, 1.326)
                self.portal(0, False)
                self.angles.pop()

    def workshop(self):
        # No legible sign photo. Use only the confirmed trading name,
        # without a speculative logo, slogans or services.
        self.angles.append((math.atan2(0.298, 20), 0, 0.148))
        self.box(1.825, -0.133, 3.888, 14.822, 0.275, 0.776, DARK, "paint")
        logo(self, "POULTEN", 1.825, 0.359, 4.588, 5.214, 0.499, IVORY, DARK)
        for x in (-3.374, 0.686, 4.756):
            self.box(x, -0.092, -0.286, 3.772, 0.213, 3.876, DARK)
            for j in range(17):
                self.box(x, -0.216, 0.034 + j * 0.198, 3.476, 0.086, 0.176, ASH)
            for y in (x - 0.971, x, x + 0.971):
                self.box(y, -0.277, 1.464, 0.819, 0.08, 0.46, (58, 66, 72), "glass")
        self.portal(8.018, False)
        self.light(8.007, 0.063, 2.535, 1.376, 0.815)
        self.light(-7.75, 0.047, 0.821, 2.664, 1.145, 3)
        self.angles.pop()


def build(m, key):
    b = Weston(rows()[key], REGISTER[key])
    b.shell()
    if b.kind in ("villa", "modern", "peak"):
        b.villa()
    elif b.kind in ("block", "court", "wide", "grove") and b.number != "24":
        b.court()
    elif b.kind == "store":
        College.shutters(b)
    elif b.kind == "workshop":
        b.workshop()
    else:
        b.home()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
