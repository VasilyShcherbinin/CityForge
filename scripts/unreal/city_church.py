"""Woolston's Church Road houses, indexed by mapped parcel rather than number.

The register separates sales photographs, joint views and measured plans.
The court opposite Holland Road and two duplicate numbers remain uncertain.
Geometry uses the unmodified local ENU datum and the EA height rasters.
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
    HEATH,
    IVORY,
    SLATE,
    TILES,
    WHITE,
    House,
    frame_for,
    roof,
)
from city_inkerman import Plot as Inkerman
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/church.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


def frame(r, n):
    q, u, v, o = frame_for(r, "0")
    if n not in {"69", "75", "77", "126", "2A", "71B"}:
        return q, u, v, o
    v = np.array([v[1], -v[0]]) * np.sign(v[1]) * (1 if n in {"126", "2A"} else -1)
    p = np.asarray(r["outline"][0])
    u = np.array([v[1], -v[0]])
    mat = np.stack([u, v]).T
    q = p @ mat
    o = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min()]) @ mat.T
    return (p - o) @ mat, u, v, o


class Plot(House):
    chimney = Inkerman.chimney
    gable = Inkerman.gable

    def __init__(self, r, s):
        self.plot = n = s["plot"]
        self.number = n.rstrip("N")
        self.q, self.u, self.v, self.origin = frame(r, n)
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.rng = np.random.default_rng(int(r["id"][4:]))
        self.shape = sh.Polygon(self.q)
        if n == "38":
            revised = sh.orient_polygons(
                sh.Polygon(
                    (np.array(s["solid_ring"]) - self.origin)
                    @ np.column_stack([self.u, self.v])
                )
            )
            # Keep ground triangles distinct from roof evidence in reviews.
            for face in sh.get_parts(
                sh.constrained_delaunay_triangles(self.shape.difference(revised))
            ):
                if face.area > 0.001:
                    self.poly(
                        [
                            (x, y, self.surface(x, y) + 0.039)
                            for x, y in sh.orient_polygons(face).exterior.coords[:-1]
                        ],
                        ASH,
                        "stone",
                    )
            self.shape = revised
            self.q = np.array(revised.exterior.coords)
        self.width = np.ptp(self.q[:, 0])
        self.wall, self.panel, self.door = [COLOURS[c] for c in s["finish"]]
        self.frame = DARK if n in ("11", "13", "42") else FRAME
        self.tile = SLATE
        self.single = False
        self.role = "brick" if s["finish"][0] in ("red", "brown") else "paint"
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "47" if n == "71B" else "0", self.q, self.v, self.origin
        )
        self.base = self.surface(0, -0.457) + 0.142
        self.style = s["style"]
        self.hand = -1 if s["hand"] == "L" else 1
        self.edges = sorted(
            (0.5 * (a[1] + b[1]), 0.5 * (a[0] + b[0]), b[0] - a[0])
            for a, b in pairwise(self.q)
            if b[0] - a[0] > 1.272 and a[1] < 3.251
        )
        self.eave = self.high - self.peak * self.pitch
        if n == "71B":
            self.single = True
            self.eave = 3.911
            self.high = 5.394
            self.pitch = (self.high - self.eave) / self.peak
        if n == "130":
            self.eave = 6.143
        if n in ("53", "55"):
            self.high = 7.783
            self.peak = 5.662
            self.pitch = 0.343
            self.back = 2.436
            self.cut = 17.918
            self.pitch = 0.202
            self.peak = 7.437
            self.eave = self.high - self.peak * self.pitch

    def surface(self, x, y):
        # Door steps also occur on rotated returns and angled entrance walls.
        for phi, dx, dy in reversed(self.angles[2:]):
            c, s = math.cos(phi), math.sin(phi)
            x, y = dx + c * x - s * y, dy + s * x + c * y
        return super().surface(x, y)

    def arch(self, x, y, colour):
        z = self.base + 1.939
        for a, b in pairwise(np.linspace(0, math.pi, 17)):
            self.poly(
                [
                    (x + r * math.cos(t), y - 0.228, z + r * math.sin(t))
                    for t, r in ((a, 0.533), (a, 0.697), (b, 0.697), (b, 0.533))
                ],
                colour,
                "paint",
            )
            # Fan from one exact centre. A 1 mm inner arc produced slivers
            # whose UVs collapsed when packed into the editor's half floats.
            self.poly(
                [
                    (x + r * math.cos(t), y - 0.062, z + r * math.sin(t))
                    for t, r in ((a, 0), (a, 0.534), (b, 0.534))
                ],
                CHARCOAL,
                "paint",
            )
        for dx in (-0.621, 0.621):
            self.box(x + dx, y - 0.09, z - 1.994, 0.134, 0.206, 2.017, colour, "paint")

    def boundary(self, x, length, colour, kind="wall"):
        # Short forecourt section facing the entrance. Leave the path clear.
        y = -2.812
        z = self.surface(x, y)
        if kind == "picket":
            for t in np.arange(x - length * 0.5, x + length * 0.5, 0.169):
                self.box(t, y, z - 0.184, 0.092, 0.056, 1.037, WHITE, "paint")
            for h in (0.222, 0.693):
                self.box(x, y + 0.054, z + h, length, 0.064, 0.068, WHITE, "paint")
            return
        self.box(x, y, z - 0.724, length, 0.196, 1.215, colour, "brick")
        self.box(x, y, z + 0.486, length + 0.045, 0.242, 0.077, ASH, "stone")
        for side in (-1, 1):
            self.box(
                x + side * (length - 0.3) / 2,
                y,
                z - 0.634,
                0.314,
                0.318,
                1.436,
                colour,
                "brick",
            )
        if kind == "patterned":
            # Open patterned blocks above the brick plinth of the bay.
            from old_holyrood import beam

            for a, b in pairwise(
                np.linspace(x - length / 2 + 0.312, x + length / 2 - 0.312, 7)
            ):
                for s in (0, 1):
                    beam(
                        self,
                        (a, y, z + 0.575 + 0.236 * s),
                        (b, y, z + 0.811 - 0.236 * s),
                        0.031,
                        ASH,
                        5,
                    )
            self.box(x, y, z + 0.791, length - 0.522, 0.153, 0.068, IVORY, "stone")
        elif kind == "rail":
            self.box(x, y, z + 0.867, length, 0.036, 0.043, CHARCOAL, "paint")
            for a in np.arange(-length * 0.5 + 0.278, length * 0.5 - 0.262, 0.18):
                self.box(a + x, y, z + 0.523, 0.028, 0.024, 0.356, CHARCOAL, "paint")

    def frontage(self):
        n = self.plot
        kind = self.style
        z = self.base
        hand = self.hand
        w = self.width
        span = min(2.747, w - 2.036)
        dx = -hand * (w * 0.5 - 0.846)
        x = hand * (w * 0.5 - 0.401 - span * 0.5)
        if w > 5.85:
            x = hand * 1.157
        if n in ("53", "55"):
            x = hand * 0.564
            dx = -hand * 2.553
            span = 2.751
        if n == "5":
            # Preserve the pale corner return and glazing bars in the side panel.
            x, span = 0.632, 2.502
            self.box(
                2.326,
                -0.042,
                z - 0.526,
                0.656,
                0.118,
                self.eave - z + 0.495,
                (179, 161, 143),
                "ashlar",
            )
            self.box(
                0.628, -0.199, z - 0.263, 2.769, 0.193, 0.749, (191, 175, 156), "ashlar"
            )
            for y0 in (0.853, 1.333):
                self.box(dx - 0.482, -0.341, z + y0, 0.356, 0.034, 0.04, WHITE)
            for p in (-0.193, 0.257):
                self.box(dx + p, -0.322, z + 1.972, 0.045, 0.038, 0.374, WHITE)
            self.box(dx - 0.483, -0.338, z + 0.371, 0.037, 0.039, 1.52, WHITE)
        if n == "130":
            x = -0.639
            dx = -2.786
            span = 2.902
        if kind in ("bay", "gable", "quoins", "high"):
            high = n in ("104", "130")
            self.single = not high
            if n == "104":
                self.panel = COLOURS["blue"]
            if n == "5":
                self.box(
                    x, -0.115, z - 0.845, span + 0.212, 0.317, 3.659, self.wall, "brick"
                )
                for t in (-0.518, 0.518):
                    self.light(x + t, 0.301, z + 0.702, 0.794, 1.497, 1)
                self.box(x, -0.275, z + 2.223, 2.192, 0.13, 0.122, IVORY, "ashlar")
                self.box(
                    x,
                    -0.226,
                    z + 2.377,
                    span + 0.221,
                    0.164,
                    0.764,
                    (201, 173, 139),
                    "ashlar",
                )
                self.box(
                    x, -0.31, z + 3.143, span + 0.179, 0.115, 0.093, IVORY, "ashlar"
                )
            else:
                self.bay(x, span, self.eave if high else z + 2.489)
            self.single = False
            if not high:
                if n in ("3", "5"):
                    self.box(
                        x,
                        -0.094,
                        z + 2.757,
                        span + 0.208,
                        0.212,
                        self.eave - z - 2.734,
                        self.wall,
                        "brick",
                    )
                    for t in [-0.514, 0.514]:
                        self.light(x + t, 0.227, z + 3.344, 0.789, 1.459, 1)
                    self.box(x, -0.243, z + 4.811, 2.109, 0.185, 0.129, IVORY, "ashlar")
                else:
                    self.light(
                        x,
                        0.055,
                        z + 3.346,
                        2.126 if n == "55" else 1.211,
                        1.418,
                        3 if n == "55" else 1,
                    )
            if kind == "gable":
                self.gable(
                    x,
                    span + 0.336,
                    self.eave,
                    1.337 if n == "5" else 1.156,
                    0.276,
                    self.wall if n != "104" else COLOURS["blue"],
                )
            if n in ("3", "5", "104", "130"):
                self.light(dx, 0.063, z + 3.401, 0.748, 1.331, 1)
            if n == "130":
                self.box(2.594, -0.055, z - 0.43, 2.456, 0.183, 2.775, WHITE, "paint")
                for h in np.arange(0.15, 2.26, 0.227):
                    self.box(2.594, -0.147, z + h, 2.284, 0.052, 0.041, ASH)
        elif kind in ("square", "porch"):
            self.box(x, -0.358, z - 0.662, span, 0.782, 3.04, self.wall, self.role)
            self.light(x, 0.806, z + 0.813, span - 0.254, 1.337, 3)
            if n == "60":
                # The extension sits under one continuous lean-to and has
                # painted masonry below the full-width window.
                self.box(
                    x, -0.776, z - 0.521, span + 0.024, 0.111, 1.242, IVORY, "paint"
                )
                self.pent(0, w - 0.059, z + 2.298, 0.946)
                for j in range(4):
                    self.box(
                        0,
                        -0.875 + j * 0.213,
                        z + 2.319 + j * 0.101,
                        w - 0.052,
                        0.077,
                        0.043,
                        (100, 70, 51),
                        "tile",
                    )
                self.door = (58, 48, 44)
            else:
                self.pent(x, span + 0.137, z + 2.313, 0.893)
            upper_w = 1.278 if n in ("26", "48") else min(span - 0.352, 1.95)
            if n == "60":
                upper_w = 1.374
            self.light(x, 0.064, z + 3.359, upper_w, 1.313)
            if kind == "porch":
                self.gable(dx, 1.341, z + 2.169, 0.612, 0.653, WHITE)
        else:
            broad = kind in ("bandwide", "broad", "twin")
            width = span - 0.123 if broad else 1.234
            self.light(x, 0.049, z + 0.789, width, 1.37, 3 if broad else 1)
            if kind == "twin":
                for t in [-0.563, 0.563]:
                    self.light(x + t, 0.053, z + 3.284, 0.769, 1.354, 1)
            else:
                wide = broad and n not in ("41", "54")
                self.light(
                    x,
                    0.055,
                    z + 3.322,
                    width if wide else 1.18,
                    1.309,
                    3 if wide else 1,
                )
            if n in ("35", "57"):
                self.box(x, -0.157, z + 1.468, width, 0.048, 0.043, WHITE, "paint")
                self.box(x, -0.157, z + 3.98, width, 0.048, 0.043, WHITE, "paint")
        self.entry(
            dx,
            4.044 if n in ("53", "55") else 0,
            1.108,
            z,
            n in ("11", "13", "53", "55", "104", "130"),
        )
        if n == "5":
            self.box(dx, -0.183, z - 0.016, 1.56, 0.176, 2.463, WHITE, "paint")
            self.box(dx, -0.28, z + 1.994, 1.343, 0.072, 0.334, (68, 71, 72), "glass")
            self.box(
                dx - 0.483,
                -0.289,
                z + 0.361,
                0.331,
                0.083,
                1.503,
                (68, 71, 72),
                "glass",
            )
            self.box(
                dx + 0.181,
                -0.337,
                z + 0.911,
                0.769,
                0.069,
                0.852,
                (68, 71, 72),
                "glass",
            )
            self.box(dx + 0.18, -0.381, z + 1.308, 0.802, 0.037, 0.04, WHITE)
            self.box(dx + 0.183, -0.382, z + 0.926, 0.042, 0.037, 0.835, WHITE)
        if n not in ("3", "5", "11", "13", "33", "40", "53", "55", "60", "104", "130"):
            self.arch(dx, 0, WHITE if self.role == "brick" else self.wall)
        if kind in ("band", "bandwide"):
            for j in range(2):
                for x0 in np.arange(-w / 2 + 0.142 + j * 0.187, w / 2 - 0.131, 0.387):
                    self.box(
                        x0,
                        -0.04,
                        z + 2.703 + j * 0.127,
                        0.194,
                        0.087,
                        0.124,
                        IVORY,
                        "ashlar",
                    )
        if n == "60":
            for j in range(29):
                px = w * (0.5 - (j + 0.5) / 29)
                h = self.surface(px, -1.957)
                self.box(
                    px,
                    -1.957,
                    h - 0.176,
                    w / 29 - 0.013,
                    0.086,
                    1.135 + (j % 3) * 0.016,
                    (84 + j % 4 * 4, 57, 44),
                )
            for px in (-w * 0.48, -w * 0.213, w * 0.48):
                self.box(
                    px,
                    -1.918,
                    self.surface(px, -1.918) - 0.159,
                    0.12,
                    0.133,
                    1.217,
                    (71, 49, 39),
                )
        if n in ("45", "53", "60"):
            for j in range(25):
                width = 0.252 if j % 2 else 0.409
                self.box(
                    1.0
                    * (
                        w * 0.5 - width * 0.5
                        if n == "60"
                        else (-1.922 if n == "53" else -w * 0.5) + width * 0.5
                    ),
                    -0.053,
                    z + j * 0.209,
                    width,
                    0.127,
                    0.182,
                    IVORY,
                    "ashlar",
                )
        if n in (
            "3",
            "5",
            "26",
            "29",
            "30",
            "35",
            "37",
            "39",
            "45",
            "46",
            "47",
            "57",
            "66",
        ):
            self.boundary(
                x,
                span + 0.218,
                IVORY if n == "29" else CLAY,
                "picket"
                if n in ("57", "66")
                else "patterned"
                if n == "5"
                else "rail"
                if n == "35"
                else "wall",
            )
        if n in (
            "3",
            "11",
            "17",
            "21",
            "26",
            "29",
            "35",
            "39",
            "43",
            "47",
            "53",
            "59",
            "64",
            "72",
            "130",
        ):
            self.chimney(hand * (w * 0.5 - 0.411))

    def pent(self, x, w, z, d):
        self.poly(
            [
                (x - w * 0.5, -d, z),
                (x + w * 0.5, -d, z),
                (x + w * 0.5, 0.082, z + 0.487),
                (x - w * 0.5, 0.082, z + 0.487),
            ],
            SLATE,
            "tile",
        )
        self.box(x, -d, z - 0.101, w, 0.122, 0.125, DARK, "paint")
        for side in (-1, 1):
            a = x + side * w * 0.5
            self.poly(
                [(a, -d, z), (a, 0.073, z), (a, 0.073, z + 0.487)][::side],
                self.wall,
                self.role,
            )

    def end_pair(self):
        # Two sashes per level, roughcast and a long canopy. Entry turned
        # into the side passage, with a low circular planter in the gravel.
        z = self.base
        for x in (-0.984, 1.041):
            for h in (0.779, 3.338):
                self.light(x, 0.072, z + h, 1.053, 1.411, 1)
                self.box(
                    x, -0.18, z + h + 0.705, 1.053, 0.041, 0.059, CHARCOAL, "paint"
                )
            self.box(x, -0.191, z + 0.491, 1.088, 0.379, 0.183, HEATH)
        self.pent(0.022, self.width, z + 2.498, 0.584)
        self.angles.append((-math.pi * 0.5, -self.width * 0.5, 2.833))
        self.entry(0, 0, 1.131, z)
        self.angles.pop()
        land = self.surface(0.071, -2.884)
        self.pole(0.071, -2.884, 0.536, land - 0.426, land + 0.26, HEATH, 16)
        self.pole(0.071, -2.884, 0.478, land + 0.244, land + 0.263, DARK, 16)

    def corner(self):
        # Fit windows on all three street faces, including the chamfer.
        for i, (a, b) in enumerate(pairwise(self.q[2:])):
            width = np.linalg.norm(b - a)
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            for j in range(2):
                z = self.base + 0.868 + 3.179 * j
                if width < 2.43:
                    self.light(0, 0.064, z, 0.828, 1.311, 1)
                else:
                    count = 2 if width > 5.002 else 1
                    for x in np.linspace(-width * 0.5, width * 0.5, count + 1)[:-1]:
                        self.light(x + width * 0.5 / count, 0.055, z, 1.316, 1.293, 2)
            self.box(0, -0.074, -0.412, width, 0.148, 0.751, DARK, "paint")
            self.angles.pop()
        self.boundary(-2.4, 2.945, HEATH)

    def stepped(self):
        z = self.base
        y0, x, w = self.edges[0]
        y1, d, l = self.edges[-1]
        self.entry(d, y1, 1.177, z, self.style != "bow")
        if self.style == "bow":
            # The mapped front already includes the full-depth projection.
            # Use shallow facets for the curved outer glazing and stacked tiles.
            for layer in range(2):
                for j in range(-2, 3):
                    phi = 0.187 * j
                    xx = x + 3.318 * math.sin(phi)
                    yy = 0.017 + 3.318 * (1 - math.cos(phi)) - 0.356
                    self.angles.append((phi, xx, yy))
                    self.box(
                        0,
                        0.201,
                        z - 0.356 + layer * 2.628,
                        0.665,
                        0.494,
                        2.979 if layer == 0 else 3.082,
                        CLAY,
                        "brick",
                    )
                    self.light(0, 0.072, z + 0.757 + layer * 2.622, 0.58, 1.372, 1)
                    if layer == 1:
                        self.box(
                            0, -0.071, z + 2.116, 0.68, 0.122, 1.209, TILES, "tile"
                        )
                        for h in range(7):
                            self.box(
                                0,
                                -0.134,
                                z + 2.12 + 0.16 * h,
                                0.671,
                                0.027,
                                0.026,
                                HEATH,
                            )
                    self.angles.pop()
            self.arch(d, y1, IVORY)
            self.box(d, y1 - 0.217, z + 3.208, 1.37, 0.498, 1.516, WHITE, "paint")
            self.light(d, 0.482 - y1, z + 3.319, 1.198, 1.309, 3)
            self.box(d, y1 - 0.183, z + 3.013, 0.934, 0.403, 0.235, IVORY, "ashlar")
            self.box(d, y1 - 0.13, z + 2.845, 0.47, 0.318, 0.203, IVORY, "ashlar")
            if self.plot in ("122", "124"):
                self.boundary(x, 2.953, HEATH)
        else:
            for h in (0.825, 3.369):
                self.light(x, 0.085 - y0, z + h, min(2.511, w - 0.519), 1.249, 3)
            self.light(d, 0.073 - y1, z + 3.373, min(l - 0.587, 1.457), 1.208)

    def canted(self):
        z = self.base
        for a, b in pairwise(self.q):
            if max(a[1], b[1]) > 0.921 or b[0] - a[0] < 0.385:
                continue
            w = np.linalg.norm(b - a)
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            if 1.367 < w < 1.896:
                self.entry(0, 0, 1.087, z)
            elif w < 1.177 and abs(a[1] - b[1]) < 0.18:
                pass
            else:
                for h in (0.784, 3.333):
                    self.light(0, 0.048, z + h, w - 0.246, 1.463, 2 if w > 2 else 1)
                    self.box(
                        0,
                        -0.082,
                        z + h + 1.456,
                        w + 0.049,
                        0.171,
                        0.217,
                        IVORY,
                        "ashlar",
                    )
                self.box(0, -0.053, z + 2.719, w + 0.055, 0.141, 0.182, WHITE, "paint")
            self.angles.pop()
        x = 0.53 * self.hand
        self.gable(x, 3.927, self.eave + 0.127, 0.941, 0.149, HEATH, ASH)
        if self.plot == "134":
            self.boundary(x, 3.121, WHITE)

    def flats(self):
        n = self.plot
        z = self.base
        side = self.hand
        if self.style == "clad":
            w = self.width
            self.box(
                0, -0.052, z + 2.092, w, 0.179, self.eave - z - 2.091, TILES, "tile"
            )
            for h in np.arange(z + 2.133, self.eave - 0.033, 0.177):
                self.box(0, -0.158, h, w, 0.049, 0.026, (113, 64, 45), "paint")
            self.light(side * 0.353, 0.186, z + 3.364, 1.856, 1.221, 2)
            self.light(side * 0.419, 0.058, z + 0.989, 1.034, 0.957, 1)
            if n == "79":
                self.light(-1.551, 0.061, z + 0.944, 1.118, 1.032)
            else:
                self.box(-0.626, -0.091, z + 0.341, 0.552, 0.156, 0.616, ASH, "paint")
            self.angles.append((-math.pi * 0.5 * side, -side * w * 0.5, 3.879))
            self.entry(0, 0, 1.154, z)
            self.angles.pop()
            return
        # The two mapped halves meet under one panelled elevation.
        x = side * 0.341
        for h in (0.755, 3.281):
            self.light(x, 0.081, z + h, 3.102, 1.318, 4)
        self.box(x, -0.029, z + 2.195, 3.227, 0.117, 0.954, (194, 161, 117), "paint")
        self.angles.append((-math.pi * 0.5 * side, -side * self.width * 0.5, 4.136))
        self.entry(0, 0, 1.176, z)
        self.angles.pop()

    def detached(self):
        n = self.plot
        z = self.base
        w = self.width
        centre = 0
        if n in ("69", "75", "77"):
            # Vertically separate the surveyed low garage from the full-height block.
            split = {"69": -2.942, "75": 3.796, "77": -3.096}[n]
            main = (
                sh.box(-20, -1, split, 22) if n == "75" else sh.box(split, -1, 20, 22)
            )
            garage = self.shape.difference(main)
            main = self.shape.intersection(main)
            edge, _, end, _ = main.bounds
            w = end - edge
            centre = (edge + end) * 0.5
            self.peak = 3.924 if n != "69" else 4.733
            self.pitch = 0.327
            self.high = 6.998 if n != "69" else 7.158
            self.eave = self.high - self.pitch * self.peak
            core = main.intersection(sh.box(-20, -2, 20, 8.723))
            prism(
                self,
                core,
                -1.715,
                self.high,
                self.wall,
                self.role,
                1,
                self.peak,
                self.pitch,
                self.tile,
            )
            wing = main.difference(core)
            if wing.area > 0.01:
                prism(
                    self,
                    wing,
                    -1.607,
                    5.443 if n == "69" else 2.714,
                    self.wall,
                    self.role,
                    roof=SLATE,
                )
            prism(self, garage, -1.57, 2.89, self.wall, self.role, roof=SLATE)
            x1, y1, x2, _ = garage.bounds
            self.box(
                (x1 + x2) * 0.5,
                y1 - 0.054,
                z - 0.294,
                x2 - x1 - 0.26,
                0.163,
                2.548,
                CHARCOAL,
                "paint",
            )
            for y in np.arange(x1 + 0.21, x2 - 0.174, 0.203):
                self.box(y, y1 - 0.155, z, 0.028, 0.052, 2.144, DARK, "paint")
            self.box(
                (x1 + x2) * 0.5,
                y1 - 0.077,
                z + 2.294,
                x2 - x1,
                0.221,
                0.297,
                IVORY,
                "paint",
            )
        self.entry(centre, 0, 1.139, z, n != "75")
        if n == "75":
            self.arch(centre, 0, IVORY)
        elif n == "69":
            self.box(centre, -0.436, z - 0.135, 2.043, 0.898, 2.407, self.wall, "brick")
            self.pent(centre, 2.377, z + 2.289, 1.122)
            self.light(centre, -0.014 + 1.038, z + 0.335, 1.756, 1.728, 2)
            self.boundary(centre, 4.496, HEATH, "rail")
        if n != "75":
            self.light(centre, 0.067, z + 3.312, 1.207, 1.264, 1)
        for s in (-1, 1):
            x = centre + s * w * 0.31
            for h in (0.773, 3.291):
                self.light(
                    x,
                    0.064,
                    z + h,
                    1.913 if n == "75" else 1.448,
                    1.413,
                    2 if n == "75" else 1,
                )
                if n in ("69", "77"):
                    self.box(
                        x, -0.126, z + h + 1.422, 1.646, 0.212, 0.132, IVORY, "ashlar"
                    )
        if n == "75":
            self.boundary(centre - 2.683, 3.994, HEATH)

    def dormer(self):
        z = self.base
        self.light(-2.523, 0.047, z + 0.744, 1.646, 1.305, 2)
        self.light(3.638, 0.047, z + 0.943, 1.556, 0.997, 2)
        self.entry(2.133, 0, 1.031, z, False)
        for x in (-2.361, -0.043):
            self.box(
                x, 0.884, self.eave - 0.137, 2.446, 1.972, 1.519, CHARCOAL, "paint"
            )
            self.box(x, 0.844, self.eave + 1.341, 2.647, 2.142, 0.117, SLATE, "tile")
            self.light(x, 0.141, self.eave + 0.044, 1.977, 1.113, 2)

    def split_return(self):
        # Both the garage at 130 and the service wing beside the corner
        # building at 71B sit well below their adjacent roof ridges.
        if self.plot == "130":
            main = sh.box(-10, -1, 1.316, 5.294).union(sh.box(-10, 5.294, 10, 14.867))
            prism(
                self,
                self.shape.intersection(main),
                -1.618,
                self.high,
                self.wall,
                self.role,
                0,
                -0.489,
                0.552,
                self.tile,
            )
            prism(
                self,
                self.shape.difference(main),
                -1.618,
                2.472,
                WHITE,
                "paint",
                roof=SLATE,
            )
        else:
            main = sh.box(-9, -1, 1.447, 9)
            prism(
                self,
                self.shape.intersection(main),
                -1.618,
                self.high,
                self.wall,
                self.role,
                1,
                self.peak,
                self.pitch,
                self.tile,
            )
            prism(
                self,
                self.shape.difference(main),
                -1.618,
                3.087,
                self.wall,
                self.role,
                0,
                1.447,
                0.213,
                self.tile,
            )

    def canted_sashes(self, points, top, high=True, base=CLAY):
        # A polygonal stack carried right up into a shallow tiled hip.
        z = self.base
        for a, b in pairwise(points):
            span = np.linalg.norm(b - a)
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            # A road cell already clips the outer return on 134.
            # Keep the lower sash inset in plan on this one facet.
            tight = self.plot == "134" and a[0] < -2.8
            if not tight:
                self.box(
                    0,
                    -0.024,
                    z - 1.028,
                    span + 0.037,
                    0.142,
                    top - z + 1.032,
                    base,
                    "brick" if base == CLAY else "paint",
                )
            levels = [(z + 0.733, 1.697)]
            if high:
                levels.append((top - 2.199, 1.742))
                self.box(
                    0, -0.085, z + 2.486, span + 0.071, 0.183, 0.563, IVORY, "ashlar"
                )
                if self.plot != "132":
                    self.box(
                        0, -0.182, z + 2.632, span + 0.041, 0.057, 0.177, CLAY, "brick"
                    )
            for h, w in levels:
                light = span * 0.631 if span > 1.35 else span - 0.314
                if tight and h < 2:
                    self.box(
                        0,
                        -0.023,
                        h - 0.078,
                        light + 0.11,
                        0.065,
                        w + 0.128,
                        WHITE,
                        "paint",
                    )
                    self.poly(
                        [
                            (-light * 0.5, -0.064, h),
                            (light * 0.5, -0.064, h),
                            (light * 0.5, -0.064, h + w),
                            (-light * 0.5, -0.064, h + w),
                        ],
                        (82, 97, 103),
                        "glass",
                    )
                    self.box(
                        0, -0.076, h + w * 0.765, light, 0.034, 0.041, WHITE, "paint"
                    )
                    self.box(
                        0,
                        -0.051,
                        h - 0.128,
                        light + 0.186,
                        0.132,
                        0.106,
                        IVORY,
                        "ashlar",
                    )
                    self.box(
                        0,
                        -0.087,
                        h + w + 0.112,
                        span + 0.038,
                        0.151,
                        0.242,
                        IVORY,
                        "ashlar",
                    )
                    continue
                self.light(0, 0.131, h, light, w, 1)
                self.box(
                    0,
                    -0.109,
                    h + w + 0.117,
                    span + 0.021,
                    0.196,
                    0.245,
                    IVORY,
                    "ashlar",
                )
                self.box(
                    0, -0.107, h - 0.159, span + 0.061, 0.237, 0.103, WHITE, "ashlar"
                )
            self.box(0, -0.116, top - 0.105, span + 0.109, 0.244, 0.125, IVORY, "paint")
            self.angles.pop()
        mid = (points[0, 0] + points[-1, 0]) * 0.5
        crest = (mid, 1.22 if high else 0.227, top + (0.998 if high else 0.426))
        cap_col = TILES if self.plot in ("132", "134") else SLATE
        rim = points.copy()
        rim[:, 1] -= 0.231
        for a, b in pairwise(rim):
            self.poly([(*a, top), (*b, top), crest], cap_col, "tile")

    def southern_pair(self):
        # The paired houses at 132 and 134 share one hip with short
        # forward-facing bay roofs. The ridge turns over the rear wings.
        from city_obelisk import hipped

        is_left = self.plot == "134"
        top = 24.583 - self.z
        bounds = (
            (-2.947, -0.061, 15.0, 9.349) if is_left else (-15.0, -0.061, 2.95, 9.349)
        )
        hipped(
            self, self.shape, bounds, -1.558, top, 26.968 - self.z, self.wall, self.role
        )
        rear = self.shape.intersection(sh.box(-7, 9.349, 7, 18))
        prism(
            self,
            rear,
            -1.624,
            25.869 - self.z,
            self.wall,
            self.role,
            0,
            2.736 if is_left else -2.752,
            0.39,
            self.tile,
        )
        faces = self.q[4:8] if is_left else self.q[2:6]
        self.canted_sashes(faces, top)
        x = 2.118 if is_left else -2.112
        self.entry(x, 0.785, 1.113, self.base, False)
        self.box(x, 0.584, self.base + 2.111, 1.496, 0.522, 0.266, IVORY, "ashlar")
        self.box(x, 0.534, self.base + 2.342, 1.561, 0.692, 0.102, ASH, "stone")
        if is_left:
            self.boundary(-0.53, 3.121, WHITE)
        else:
            self.box(1.666, 4.172, 6.794, 0.459, 0.663, 1.779, CLAY, "brick")
            self.box(1.666, 4.172, 8.522, 0.558, 0.746, 0.126, ASH, "stone")

    def south_detached(self):
        from city_obelisk import hipped
        from shapely.affinity import rotate

        main = self.shape.intersection(sh.box(-4.051, -1, 1.793, 15.099))
        self.angles.append((math.pi * 0.5, 0, 0))
        hipped(
            self,
            rotate(main, -90, origin=(0.0, 0.0)),
            (-0.04, -1.826, 15.137, 3.974),
            -1.641,
            6.04,
            7.938,
            self.wall,
            self.role,
        )
        self.angles.pop()
        garage = self.shape.intersection(sh.box(1.793, -1, 4.12, 5.327))
        prism(self, garage, -1.631, 2.174, WHITE, "paint", roof=SLATE)
        self.box(2.854, -0.052, -0.361, 1.967, 0.156, 2.353, IVORY, "paint")
        for j in range(10):
            self.box(
                2.854, -0.141, 0.043 + 0.188 * j, 1.942, 0.032, 0.024, ASH, "paint"
            )
        # Side return between the door and the garage and low rear addition.
        tail = self.shape.difference(main).difference(garage)
        prism(self, tail, -1.589, 2.568, self.wall, self.role, roof=SLATE)
        self.canted_sashes(
            np.array(
                [[-2.154, 0.041], [-1.437, -0.694], [0.235, -0.694], [0.954, 0.041]]
            ),
            5.975,
        )
        self.entry(-2.992, 0.018, 1.113, self.base, False)
        self.box(
            -2.992, -0.263, self.base + 2.137, 1.366, 0.571, 0.327, WHITE, "ashlar"
        )
        self.box(-3.51, -0.318, self.base - 0.3, 0.258, 0.398, 2.464, CLAY, "brick")

    def other_fronts(self):
        n = self.plot
        z = self.base
        self.envelope()
        if n == "48":
            self.entry(1.361, -0.032, 1.158, z, False)
            self.light(-0.651, 0.086, z + 0.672, 2.349, 1.696, 3)
            self.light(-0.146, 0.068, z + 3.338, 1.129, 1.696, 2)
            self.box(-0.146, -0.147, z + 4.986, 1.283, 0.145, 0.148, CLAY, "brick")
            self.box(
                0,
                -0.232,
                z + 2.505,
                self.width - 0.059,
                0.532,
                0.362,
                CHARCOAL,
                "paint",
            )
        elif n == "33":
            self.entry(-1.571, -0.349, 1.082, z, False)
            self.gable(-1.571, 1.607, z + 2.204, 0.603, 0.686, WHITE, SLATE)
            self.light(0.763, 0.109, z + 0.726, 2.875, 1.553, 4)
            self.pent(0.801, 3.526, z + 2.434, 0.614)
            self.box(0.801, -0.451, z + 2.336, 3.577, 0.28, 0.152, WHITE, "paint")
            self.box(0.827, -0.033, z + 2.986, 2.866, 0.361, 2.024, IVORY, "paint")
            for a, b in pairwise(
                np.array(
                    [
                        [-0.604, -0.117],
                        [-0.108, -0.451],
                        [1.765, -0.451],
                        [2.256, -0.117],
                    ]
                )
            ):
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
                width = np.linalg.norm(a - b)
                self.box(
                    0, -0.01, z + 3.042, width + 0.028, 0.128, 1.906, WHITE, "paint"
                )
                self.light(
                    0, 0.118, z + 3.206, width - 0.151, 1.543, 2 if width > 1 else 1
                )
                self.angles.pop()
        elif n in ("24", "40"):
            dx = -1.317 if n == "24" else 1.581
            x = 0.661 if n == "24" else -0.691
            self.entry(dx, 0.013, 1.011, z, False)
            if n == "24":
                self.arch(dx, 0, IVORY)
            self.box(
                x,
                -0.238,
                z - 0.536,
                2.398,
                0.635,
                2.876,
                CLAY if n == "24" else IVORY,
                "brick" if n == "24" else "paint",
            )
            self.light(x, 0.615, z + 0.685, 2.182, 1.486, 3)
            self.box(x, -0.381, z + 2.3, 2.673, 0.984, 0.122, IVORY, "paint")
            self.light(
                x,
                0.077,
                z + 3.301,
                1.142 if n == "24" else 1.617,
                1.505,
                1 if n == "24" else 2,
            )
        elif n == "55":
            self.box(-0.534, -0.215, z - 0.619, 3.05, 0.612, 3.074, IVORY, "paint")
            self.light(-0.534, 0.596, z + 0.596, 2.805, 1.589, 4)
            self.pent(-0.534, 3.244, z + 2.489, 0.879)
            self.light(-0.534, 0.087, z + 3.792, 2.297, 1.633, 3)
            self.angles.append((math.pi * 0.5, 1.903, 2.516))
            self.entry(0, 0, 1.116, z, False)
            self.angles.pop()
        else:
            self.canted_sashes(
                np.array(
                    [[-1.926, 0.023], [-1.486, -0.535], [0.195, -0.53], [0.781, 0.019]]
                ),
                z + 2.636,
                False,
                IVORY,
            )
            self.light(-0.563, 0.107, z + 3.396, 1.346, 1.414, 1)
            self.entry(1.431, 0, 1.014, z, False)
            if n == "62":
                self.frame = COLOURS["blue"]
                self.box(
                    1.431, -0.226, z + 0.071, 0.834, 0.111, 1.892, self.frame, "paint"
                )
                self.pent(1.435, 1.334, z + 2.148, 0.643)

    def paired_hip(self):
        """Two pairs of linked halves facing across Church Road.

        74 is the right half in the street image, bounded by the driveway.
        The other half extends further rearwards. Use an absolute roof
        elevation on each side of the recorded division, even on the slope.
        """
        from city_swift import crossing

        n = self.plot
        right = n in {"74", "78"}
        first = n in {"74", "76"}
        side = 1 if right else -1
        apex, soffit, depth = (
            (23.437, 20.362, 9.653) if first else (23.528, 20.641, 9.229)
        )
        high = apex - self.z
        eave = soffit - self.z
        pitch = (high - eave) / (depth * 0.5)
        edge = self.width * 0.5
        planes = np.array(
            [
                (0, 0, high),
                (0, pitch, eave),
                (0, -pitch, high * 2 - eave),
                (-side * pitch, 0, eave + pitch * edge),
            ]
        )
        body = self.shape.intersection(sh.box(-20, -1, 20, depth))
        crossing(
            self,
            body,
            0,
            eave,
            planes,
            np.array([(0, 0, 3.172)]),
            self.wall,
            (100, 76, 63),
            self.role,
        )
        wing = self.shape.intersection(sh.box(-20, depth, 20, 20))
        # The 2024 return over 74 includes a box dormer and a two-storey rear
        # enlargement. The neighbouring garden and the second pair stay low.
        low = {"74": 20.613, "76": 17.574, "78": 17.676, "80": 18.061}[n] - self.z
        prism(self, wing, -1.56, low, self.wall, self.role, roof=SLATE)
        if n == "74":
            self.box(
                0.141,
                6.951,
                eave - 0.122,
                4.339,
                4.239,
                23.328 - soffit,
                (83, 77, 75),
                "tile",
            )
            self.box(0.141, 6.951, 23.194 - self.z, 4.426, 4.298, 0.088, SLATE, "tile")
        if right:
            self.box(
                -edge + 0.39,
                depth * 0.5,
                high - 0.603,
                0.704,
                0.617,
                1.719,
                (149, 116, 88),
                "brick",
            )
            self.box(
                -edge + 0.39, depth * 0.5, high + 1.091, 0.78, 0.69, 0.077, ASH, "stone"
            )
            self.pole(
                -edge + 0.39, depth * 0.5, 0.128, high + 1.142, high + 1.403, CLAY, 9
            )
        self.eave = eave
        self.box(0, -0.044, eave - 0.167, self.width, 0.192, 0.16, FRAME)
        self.box(0, -0.148, eave - 0.101, self.width, 0.094, 0.078, CHARCOAL)
        self.box(
            side * (edge + 0.036), depth / 2, eave - 0.106, 0.142, depth, 0.112, FRAME
        )
        # Butter-coloured inset panels, not the same across the central pier.
        x = -side * 0.286
        wide = 3.188 if first else 3.076
        self.box(x, -0.046, 2.281, wide, 0.125, 1.009, (194, 169, 134), "brick")
        self.box(
            x, -0.119, 2.249, wide + 0.075, 0.163, 0.064, (141, 124, 102), "ashlar"
        )
        for h in (0.754, 3.335):
            if right:
                from port_harbour import opening

                opening(self, x, 0.045, h, wide, 1.509, 1, 1, FRAME)
                for s in [-1, 1]:
                    self.box(
                        x + s * (wide * 0.5 - 0.633),
                        -0.179,
                        h,
                        0.069,
                        0.058,
                        1.50,
                        FRAME,
                    )
                    self.box(
                        x + s * (wide * 0.5 - 0.313),
                        -0.178,
                        h + 1.132,
                        0.623,
                        0.059,
                        0.056,
                        FRAME,
                    )
                self.box(
                    x, -0.157, h - 0.083, wide + 0.138, 0.174, 0.071, IVORY, "ashlar"
                )
            else:
                self.light(x, 0.065, h, wide, 1.507, 4)
        self.angles.append((side * math.pi * 0.5, side * edge, 4.132))
        self.entry(0, 0, 1.112, self.base, False)
        self.light(side * 1.867, 0.052, 3.423, 0.724, 1.019, 1)
        self.angles.pop()
        self.angles.append((math.pi, 0, self.shape.bounds[3] - 0.012))
        if n == "80":
            self.light(0.913, 0.057, 1.087, 1.219, 1.078, 2)
            self.entry(-1.417, 0, 1.109, 0.152, False, drain=False, label=False)
            self.box(0, -0.095, low - 0.145, self.width, 0.208, 0.138, WHITE)
        else:
            self.light(-0.671, 0.058, 0.827, 1.947, 1.171, 3)
        if n == "74":
            self.light(0.063, 0.049, 3.548, 1.714, 1.069, 2)
            self.entry(1.325, 0, 1.106, 0.088, False, drain=False, label=False)
        self.angles.pop()

    def corner_wing(self):
        # No. 71B is the wing with a dormer on each slope, *between*
        # the clipped corner return on Holland Road and a tiled house.
        self.split_return()
        z = self.base
        self.light(-3.711, 0.067, z + 0.807, 1.612, 1.277, 2)
        self.box(-4.981, -0.065, -0.461, 0.081, 0.131, self.eave + 0.454, CHARCOAL)
        self.box(-1.851, -0.038, self.eave - 0.083, 6.533, 0.182, 0.124, CHARCOAL)
        self.box(-1.851, -0.053, -0.419, 6.446, 0.172, 0.579, (97, 91, 88), "paint")
        self.entry(2.19, 0, 1.039, z, False, drain=False, label=False)
        self.light(3.698, 0.054, z + 0.921, 0.704, 1.074, 1)
        for rot, y in ((0, 0), (math.pi, 4.466)):
            self.angles.append((rot, -1.831, y))
            self.box(
                0, 1.052, self.eave - 0.168, 2.748, 1.672, 1.548, CHARCOAL, "paint"
            )
            self.box(0, 1.062, self.eave + 1.359, 3.01, 1.934, 0.118, SLATE, "tile")
            self.box(0, 0.1, self.eave + 1.342, 2.994, 0.096, 0.092, FRAME)
            for s in [-1, 1]:
                self.light(s * 0.832, -0.173, self.eave + 0.229, 0.991, 0.943, 1)
            self.angles.pop()
        self.angles.append((math.pi, 0, 4.467))
        self.entry(-2.288, 0, 1.062, z, False, drain=False, label=False)
        self.light(-3.721, 0.044, z + 1.036, 0.859, 0.934, 1)
        self.light(0.552, 0.04, z + 0.876, 1.668, 1.256, 2)
        self.angles.pop()

    def terrace(self):
        """Church Road terrace profiles in the original plot frames."""
        n = self.plot
        # Absolute ridge and rear heights follow EA SU4210 last returns.
        top, peak, rise, cut, tail, low = {
            "19": (18.667, 4.169, 0.401, 7.925, 17.227, 0),
            "21": (18.657, 4.169, 0.401, 7.933, 17.336, 0),
            "27": (20.394, 4.028, 0.423, 7.948, 19.279, 0),
            "34": (21.81, 3.708, 0.661, 7.962, 19.184, 11.775),
            "38": (21.81, 3.708, 0.661, 7.367, 19.184, 11.953),
            "59": (22.184, 4.197, 0.331, 8.051, 20.882, 13.091),
            "68": (22.48, 4.238, 0.506, 8.382, 20.236, 12.414),
            "70": (22.48, 4.238, 0.506, 8.418, 20.236, 12.414),
        }[n]
        self.high = top - self.z
        self.eave = self.high - peak * rise
        self.peak, self.pitch = peak, rise
        front = self.shape.intersection(sh.box(-12, -1, 12, cut))
        prism(
            self,
            front,
            -1.597,
            self.high,
            self.wall,
            self.role,
            1,
            peak,
            rise,
            self.tile,
        )
        back = self.shape.intersection(sh.box(-12, cut, 12, low or 23))
        prism(self, back, -1.596, tail - self.z, self.wall, self.role, roof=self.tile)
        if low:
            service = self.shape.intersection(sh.box(-12, low, 12, 23))
            prism(self, service, -1.594, 2.711, self.wall, self.role, roof=self.tile)
        a, b = max(
            pairwise(self.q),
            key=lambda pair: (pair[0][0] - pair[1][0]) * (pair[0][1] > cut + 0.33),
        )
        self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
        self.light(0, 0.04, 0.763, min(2.091, np.linalg.norm(a - b) - 0.241), 1.176, 2)
        if not low:
            self.light(0, 0.04, 3.317, 1.262, 1.165, 2)
        self.angles.pop()
        self.box(0, -0.067, self.eave - 0.116, self.width, 0.174, 0.117, DARK)
        self.box(0, -0.053, -0.593, self.width, 0.146, 0.846, HEATH, "brick")
        z = self.base
        if n in {"19", "21", "34", "59"}:
            self.frontage()
            if n in {"19", "21"}:
                side = 1 if n == "19" else -1
                self.box(
                    side * (self.width * 0.5 - 0.771),
                    -0.132,
                    z + 2.372,
                    1.488,
                    0.294,
                    0.288,
                    IVORY,
                )
                if n == "19":
                    self.box(-0.739, -0.173, z + 4.782, 1.182, 0.152, 0.044, WHITE)
                    self.box(
                        -2.167,
                        -0.131,
                        z - 0.488,
                        0.066,
                        0.074,
                        self.eave - 0.049,
                        WHITE,
                    )
            if n == "59":
                self.box(
                    2.672, -0.071, -0.262, 0.091, 0.143, self.eave + 0.227, CHARCOAL
                )
                self.box(1.011, -0.114, z + 4.666, 1.281, 0.212, 0.077, IVORY, "ashlar")
                for i in range(23):
                    self.box(
                        2.677,
                        -0.049,
                        z + 0.212 + i * 0.222,
                        0.204 if i % 2 else 0.307,
                        0.138,
                        0.127,
                        IVORY,
                        "ashlar",
                    )
            if n == "34":
                self.box(
                    2.083, -0.095, z - 0.378, 0.071, 0.093, self.eave - 0.072, CLAY
                )
                self.box(
                    -0.784, -0.173, z + 4.828, 1.297, 0.206, 0.047, IVORY, "ashlar"
                )
            return
        if n == "38":
            self.light(-0.749, 0.067, z + 0.838, 1.941, 1.281, 2)
            self.light(-0.749, 0.063, z + 3.389, 1.243, 1.414, 1)
            self.entry(1.409, 0, 1.102, z, False, drain=False)
            self.arch(1.409, 0, self.wall)
            self.box(0.602, -0.139, z + 1.454, 0.137, 0.227, 0.237, CHARCOAL)
            return
        if n == "27":
            self.entry(1.621, 0, 1.121, z, False, drain=False)
            self.box(1.621, -0.151, z + 2.14, 1.513, 0.321, 0.175, IVORY, "ashlar")
            self.single = True
            self.bay(-0.727, 2.611, z + 2.417)
            self.light(-0.727, 0.075, z + 3.416, 1.211, 1.505, 1)
            for j in range(2):
                for x in np.arange(-2.261 + 0.185 * j, 2.367, 0.382):
                    self.box(
                        x,
                        -0.046,
                        z + 2.936 + j * 0.127,
                        0.188,
                        0.125,
                        0.116,
                        IVORY,
                        "ashlar",
                    )
            return
        # Opposite views of 68 and 70 agree on a shared tiled pent.
        if n == "68":
            x = 0.654
            self.box(x, -0.295, z - 0.39, 2.733, 0.636, 2.676, IVORY, "paint")
            self.light(x, 0.663, z + 0.807, 2.568, 1.328, 3)
            self.light(x, 0.042, z + 3.387, 2.298, 1.128, 3)
            self.entry(-1.396, 0, 1.076, z, False, drain=False)
            self.box(2.008, -0.093, z - 0.218, 0.09, 0.109, self.eave - 0.045, WHITE)
        else:
            pts = np.array(
                [[-2.017, 0.037], [-1.644, -0.573], [-0.043, -0.573], [0.391, 0.037]]
            )
            for a, b in pairwise(pts):
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                w = np.linalg.norm(a - b)
                self.box(0, 0.082, z - 0.585, w + 0.062, 0.209, 2.968, IVORY, "paint")
                self.light(0, 0.073, z + 0.729, w - 0.134, 1.405, 1 if w < 1 else 2)
                self.angles.pop()
            self.light(-0.738, 0.063, z + 3.321, 1.063, 1.543, 1)
            self.entry(1.422, 0, 1.062, z, False, drain=False)
            self.box(-2.08, -0.081, z - 0.27, 0.064, 0.103, self.eave - 0.098, CHARCOAL)
        self.pent(0, self.width - 0.035, z + 2.291, 0.857)

    def tiled_pair(self):
        """Adjacent to the 71B wing. Distinct hipped houses on the falling road."""
        from city_swift import crossing

        near = self.plot == "71A"
        side = -1 if near else 1
        self.frame = (150, 94, 54)
        self.door = (89, 56, 39)
        self.tile = (112, 94, 83)
        apex, soffit, low = (
            (23.141, 20.247, 21.144) if near else (22.766, 19.871, 20.741)
        )
        top = apex - self.z
        e = soffit - self.z
        self.eave = e
        planes = np.array(
            [
                (0, 0, top),
                (0, 0.728, e),
                (0, -0.728, e + 5.615),
                (side * 0.829, 0, e + 4.154),
                (-side * 0.829, 0, e + 1.564),
            ]
        )
        divider = 1.861
        main = self.shape.intersection(
            sh.box(-5.45 if not near else -divider, -1, 5.45 if near else divider, 12)
        )
        crossing(
            self,
            main,
            0,
            e,
            planes,
            np.array([(0, 0, 3.001)]),
            self.wall,
            self.tile,
            "brick",
        )
        wing = self.shape.difference(main)
        tail = wing.intersection(sh.box(-6, 7.728, 6, 12))
        prism(
            self,
            tail,
            -1.423,
            3.042,
            self.wall,
            "brick",
            0,
            side * 3.43,
            0.448,
            self.tile,
        )
        front = wing.intersection(sh.box(-6, -1, 6, 7.728))
        outer = low - self.z
        end = np.array(
            [
                (0, 0, outer),
                (0, 0.672, outer - 2.486),
                (0, -0.672, outer + 2.486),
                (-side * 0.632, 0, outer + 2.56),
            ]
        )
        crossing(
            self,
            front,
            0,
            outer - 2.716,
            end,
            np.array([(0, 0, 2.764)]),
            self.wall,
            self.tile,
            "brick",
        )
        # Left dormer in the adjoining garden and in front of the eaves
        # in the street photograph. The other is its surveyed counterpart.
        x = side * 3.176
        self.box(x, 1.979, outer - 1.786, 1.781, 2.274, 1.291, self.frame, "paint")
        self.light(x, -0.793, outer - 1.675, 1.591, 1.046, 3)
        cap = outer - 0.534
        corners = [
            (x - 1.026, 0.669, cap),
            (x + 1.026, 0.669, cap),
            (x + 1.026, 2.689, cap),
            (x - 1.026, 2.689, cap),
        ]
        for a, b in pairwise(corners + [corners[0]]):
            self.poly([a, b, (x, 1.712, outer - 0.029)], self.tile, "tile")
        self.box(x, 1.697, cap - 0.053, 2.058, 2.06, 0.055, CHARCOAL)
        self.box(-side * 1.55, -0.06, e - 0.113, 6.922, 0.232, 0.183, CHARCOAL)
        self.box(-side * 4.874, -0.06, -0.184, 0.087, 0.148, e + 0.14, CHARCOAL)
        self.entry(side * 0.807, 0, 1.149, self.base, False, drain=False, label=False)
        self.box(
            side * 3.173,
            -0.047,
            self.base - 0.317,
            2.457,
            0.131,
            2.543,
            (100, 65, 47),
            "paint",
        )
        for i in range(12):
            self.box(
                side * 3.173,
                -0.121,
                self.base + 0.039 + i * 0.182,
                2.397,
                0.039,
                0.036,
                (139, 89, 51),
                "paint",
            )
        self.pent(side * 2.199, 5.576, self.base + 2.294, 0.811)
        for x in [side * 0.112, -side * 2.929]:
            self.light(x, 0.06, self.base + 3.153, 1.121, 1.159, 2)
        self.light(-side * 2.916, 0.055, self.base + 0.671, 1.632, 1.416, 2)
        self.angles.append((math.pi, 0, 7.686))
        self.light(side * 1.73, 0.078, 0.831, 2.102, 1.226, 3)
        self.light(side * 2.878, 0.078, 3.349, 1.353, 1.114, 2)
        self.entry(-side * 0.297, 0, 1.113, self.base, False, drain=False, label=False)
        self.angles.pop()

    def longmore_pair(self):
        """The paired hip across from the mouth of Longmore Avenue."""
        from city_swift import crossing

        north = self.plot == "67"
        edge = 4.67 if north else 4.55
        side = -1 if north else 1
        e = 22.324 - self.z
        high = 24.516 - self.z
        xlimit = 0.064 if north else 0.231
        core = (
            sh.box(-edge - 0.04, -1, xlimit, 8.983)
            if north
            else sh.box(xlimit, -1, edge + 0.04, 8.983)
        )
        footprint = self.shape.intersection(core)
        pitch = (high - e) / 4.291
        planes = np.array(
            [
                (0, 0, high),
                (0, pitch, e),
                (0, -pitch, e + 8.983 * pitch),
                (side * pitch, 0, e - side * pitch * xlimit),
            ]
        )
        crossing(
            self,
            footprint,
            0,
            e,
            planes,
            np.array([(0, 0, 2.7)]),
            self.wall,
            (92, 76, 66),
            self.role,
        )
        back = self.shape.intersection(sh.box(-9, 8.983, 9, 12.057))
        if north:
            lean = back.intersection(sh.box(-0.842, 8.98, 9, 12.1))
            prism(self, lean, -1.366, 19.624 - self.z, self.wall, self.role, roof=SLATE)
            back = back.intersection(sh.box(-9, 8.98, -0.842, 12.1))
        prism(self, back, -1.387, 22.276 - self.z, self.wall, self.role, roof=SLATE)
        end = self.shape.intersection(sh.box(-9, 12.057, 9, 16))
        prism(self, end, -1.419, 19.613 - self.z, self.wall, self.role, roof=SLATE)
        sidewing = self.shape.intersection(
            sh.box(xlimit, -1, 8, 8.983) if north else sh.box(-8, -1, xlimit, 8.983)
        )
        upper = sidewing.intersection(
            sh.box(0.05 if north else -1.902, 2.286, 1.998 if north else 0.266, 6.014)
        )
        prism(self, upper, -1.416, 22.414 - self.z, self.wall, self.role, roof=SLATE)
        prism(
            self,
            sidewing.difference(upper),
            -1.318,
            19.931 - self.z if north else 19.629 - self.z,
            self.wall,
            self.role,
            roof=SLATE,
        )
        if north:
            self.box(-4.191, 4.569, high - 0.811, 0.733, 0.699, 1.604, CLAY, "brick")
            self.box(-4.191, 4.569, high + 0.777, 0.786, 0.75, 0.077, ASH)
            self.pole(-4.191, 4.569, 0.121, high + 0.788, high + 1.032, CLAY, 8)
        self.eave = e
        self.frame = WHITE if north else (128, 123, 104)
        z = self.base
        x = side * 2.473
        self.box(x, -0.082, e - 0.123, 4.357, 0.215, 0.131, IVORY)
        self.box(
            side * (edge - 0.058),
            -0.073,
            z - 0.338,
            0.118,
            0.15,
            e - z + 0.185,
            (164, 150, 108),
            "ashlar",
        )
        self.light(x, 0.079, e - 1.841, 2.398, 1.348, 3)
        self.box(x, -0.362, z - 0.862, 3.184, 0.797, 3.146, CLAY, "brick")
        self.box(x, -0.381, z + 2.196, 3.501, 0.961, 0.246, IVORY)
        self.light(x, 0.783, z + 0.662, 2.821, 1.462, 3)
        self.box(x, -0.844, z + 0.661, 0.114, 0.153, 1.461, self.frame)
        self.box(-side * 0.887, 2.224, e - 0.146, 1.664, 0.129, 0.178, FRAME)
        self.light(-side * 0.899, -2.207, e - 1.789, 1.221, 1.206, 2)
        if north:
            # The white canopy and the separate garage both face the road.
            self.box(2.286, 0.941, z + 2.143, 4.47, 0.218, 0.174, WHITE)
            self.entry(0.962, 0.979, 1.166, z, False, drain=False)
            self.box(3.096, 0.941, z - 0.17, 2.391, 0.151, 2.316, IVORY)
            for j in range(10):
                self.box(3.096, 0.847, z + 0.113 + j * 0.197, 2.32, 0.064, 0.021, ASH)
        else:
            self.entry(-1.174, 1.877, 1.042, z, False)
            self.box(-2.461, 1.785, z + 2.166, 4.234, 0.195, 0.156, WHITE)
            self.box(-3.006, 1.772, z - 0.098, 2.449, 0.186, 2.222, DARK)
        self.angles.append((math.pi, 0, 13.479))
        self.light(-side * 2.447, 0.062, 0.776, 1.751, 1.143, 2)
        self.angles.pop()

    def longmore_end(self):
        """110/110A. The sold image faces the exposed south end."""
        from city_swift import crossing

        z = self.base
        e = 23.946 - self.z
        high = 25.376 - self.z
        self.eave = e
        body = self.shape.intersection(
            sh.union_all([sh.box(-6, -1, 6, 5.019), sh.box(-6, 5.019, 0.082, 9.091)])
        )
        street = np.array(
            [
                (0, 0, high),
                (0, 0.579, e),
                (0, -0.579, e + 0.579 * 5.019),
                (0.552, 0, e + 0.552 * 4.927),
                (-0.552, 0, e + 0.552 * 4.927),
            ]
        )
        flank = np.array(
            [
                (0, 0, high),
                (0.57, 0, e + 0.57 * 4.927),
                (-0.57, 0, e + 0.57 * 0.082),
                (0, 0.573, e),
                (0, -0.573, e + 0.573 * 9.091),
            ]
        )
        crossing(self, body, 0, e, street, flank, self.wall, (84, 76, 68), "paint")
        prism(
            self,
            self.shape.difference(body),
            -1.327,
            21.103 - self.z,
            self.wall,
            "paint",
            roof=SLATE,
        )
        self.box(0, -0.071, e - 0.094, 9.886, 0.228, 0.117, DARK)
        for x in (-3.201, -0.433, 2.452):
            self.light(x, 0.059, e - 1.978, 1.069, 1.486, 1)
        self.box(2.036, -0.41, z - 0.629, 1.921, 0.888, 2.781, self.wall, "paint")
        self.entry(2.036, -0.858, 1.169, z, False, drain=False, label=False)
        self.box(2.036, -0.459, z + 2.129, 2.137, 1.061, 0.161, IVORY)
        self.light(-2.544, 0.065, z + 0.832, 1.722, 1.206, 2)
        self.angles.append((math.pi / 2, 4.93, 2.511))
        self.light(-0.316, 0.061, e - 1.881, 1.121, 1.439, 1)
        self.box(0, -0.096, e - 0.102, 5.057, 0.192, 0.109, CHARCOAL)
        self.box(-2.349, -0.094, z - 0.472, 0.107, 0.141, e - z + 0.389, FRAME)
        self.box(-1.929, -0.175, e - 1.492, 0.172, 0.363, 0.217, CHARCOAL)
        self.angles.pop()
        self.angles.append((math.pi, 0, 12.945))
        self.light(2.419, 0.046, z + 0.781, 1.5, 1.204, 2)
        self.angles.pop()
        # Inside the plot, a clipped hedge above a brick wall follows
        # Longmore. The sign sits clear of the carriageway.
        self.box(5.686, 2.335, z - 0.531, 0.215, 4.65, 1.257, CLAY, "brick")
        self.box(5.307, 2.335, z + 0.504, 0.633, 4.654, 1.174, (53, 77, 39), "plain")
        self.box(5.813, 1.391, z + 0.289, 0.106, 1.583, 0.325, WHITE)
        self.angles.append((math.pi / 2, 5.865, 1.391))
        from precinct_north import logo

        logo(self, "LONGMORE", -0.003, 0.013, z + 0.447, 1.298, 0.151, DARK, None)
        logo(self, "AVENUE", -0.003, 0.013, z + 0.32, 0.947, 0.099, DARK, None)
        self.angles.pop()

    def church_ends(self):
        n = self.plot
        z = self.base
        if n == "2A":
            self.high = 17.791 - self.z
            self.peak = 3.436
            self.pitch = 0.527
            self.eave = self.high - self.peak * self.pitch
            self.cut = 7.442
            self.envelope()
            self.light(-2.737, 0.067, z + 0.467, 1.016, 1.569, 1)
            self.light(-2.737, 0.067, self.eave - 1.941, 0.543, 1.431, 1)
            self.light(-0.477, 0.061, self.eave - 1.965, 1.386, 1.411, 2)
            self.entry(-0.516, 0, 1.08, z, False, label=False)
            self.entry(2.138, 0.839, 1.073, z, False, label=False)
            self.light(2.269, -0.776, self.eave - 1.97, 1.193, 1.412, 2)
            for x in (-2.349, -1.691):
                self.box(x, -0.135, z + 0.368, 0.494, 0.21, 0.683, FRAME)
            self.box(
                -3.389, -0.084, z - 0.273, 0.077, 0.173, self.eave - z + 0.188, WHITE
            )
            return
        if n == "51N":
            from city_swift import crossing

            self.eave = 24.195 - self.z
            high = 26.935 - self.z
            h = self.eave
            body = self.shape.intersection(sh.box(-5, -1, 5, 10.71))
            planes = np.array(
                [
                    (0, 0, high),
                    (0.762, 0, h + 2.791),
                    (-0.762, 0, h + 2.791),
                    (0, 0.674, h),
                    (0, -0.789, h + 8.451),
                ]
            )
            rooflet = np.array(
                [(0.801, 0, h + 0.611), (-0.801, 0, h + 2.934), (0, -0.723, h + 4.186)]
            )
            crossing(self, body, 0, h, planes, rooflet, self.wall, SLATE, "brick")
            prism(
                self,
                self.shape.intersection(sh.box(-5, 10.71, 5, 16)),
                -1.192,
                21.993 - self.z,
                self.wall,
                self.role,
                roof=SLATE,
            )
            self.box(1.469, -0.057, h - 0.106, 4.427, 0.148, 0.131, FRAME)
            self.light(1.468, 0.083, h - 1.954, 2.219, 1.361, 3)
            self.light(1.467, 0.081, z + 0.766, 2.448, 1.434, 3)
            self.entry(-1.994, 0.918, 1.18, z)
            self.light(-1.853, -0.863, h - 1.883, 1.273, 1.259, 2)
            return
        if n == "100":
            self.high = 25.695 - self.z
            self.peak = 4.933
            self.pitch = 0.527
            self.cut = 9.641
            self.eave = self.high - self.peak * self.pitch
            self.envelope()
            self.light(-1.09, 0.041, self.eave - 1.801, 1.433, 1.224, 2)
            self.light(-1.13, 0.053, z + 0.754, 1.795, 1.211, 2)
            self.light(2.656, -1.081, self.eave - 1.892, 1.111, 1.187, 2)
            self.entry(2.699, 1.158, 1.123, z, False, label=False)
            self.box(-1.051, -0.066, z - 0.443, 5.372, 0.127, 2.984, IVORY, "paint")
            self.box(-1.015, -0.133, z + 2.518, 5.414, 0.198, 0.134, WHITE)
            return
        if n == "112":
            self.cut = 9.921
            self.peak = 4.946
            self.high = 26.183 - self.z
            self.pitch = 0.457
            self.back = 20.851 - self.z
            self.eave = self.high - self.peak * self.pitch
            self.envelope()
            self.box(
                -1.144,
                -0.095,
                self.eave - 3.242,
                4.221,
                0.226,
                3.149,
                (142, 64, 46),
                "tile",
            )
            self.light(-1.134, 0.22, self.eave - 2.23, 2.637, 1.639, 4)
            self.light(-1.134, 0.094, z + 0.787, 2.776, 1.471, 4)
            self.gable(-1.121, 4.328, self.eave - 0.166, 1.749, 0.259, IVORY, CHARCOAL)
            for j in range(-2, 3):
                self.box(
                    -1.121 + j * 0.651,
                    -0.271,
                    self.eave - 0.147,
                    0.112,
                    0.068,
                    1.653 - 0.54 * abs(j),
                    CHARCOAL,
                )
            self.entry(2.165, 1.168, 1.082, z)
            self.light(2.164, -1.086, self.eave - 1.981, 1.121, 1.433, 2)
            return

    def address_group(self):
        n = self.plot
        z = self.base
        if n == "126":
            from city_swift import crossing

            # SCC 06/00324/FUL, existing 2005.11.01/01. Both ridges seen in EA.
            e = 22.217 - self.z
            high = 23.351 - self.z
            body = self.shape.intersection(sh.box(-6, -1, 6, 7.59))
            hip = np.array(
                [
                    (0, 0, high),
                    (0.489, 0, e + 0.489 * 5.14),
                    (-0.489, 0, e + 0.489 * 5.14),
                ]
            )
            front = np.vstack([hip, [(0, 0.487, e), (0, -0.487, e + 0.487 * 4.428)]])
            rear = np.vstack(
                [hip, [(0, 0.539, e - 0.539 * 3.701), (0, -0.539, e + 0.539 * 7.59)]]
            )
            crossing(self, body, 0, e, front, rear, self.wall, self.tile, self.role)
            tail = self.shape.intersection(sh.box(-6, 7.59, 6, 12))
            prism(
                self,
                tail,
                -1.138,
                20.301 - self.z,
                self.wall,
                self.role,
                1,
                7.59,
                0.197,
                SLATE,
            )
            self.frame = WHITE
            self.box(0, -0.061, e - 0.112, 10.427, 0.223, 0.168, IVORY)
            for x in (-2.846, -0.329, 2.516):
                self.light(x, 0.084, z + 3.12, 1.124, 1.347, 2)
                if abs(x) > 1:
                    self.light(x, 0.083, z + 0.712, 1.169, 1.313, 2)
                self.box(x, -0.1, z + 4.511, 1.335, 0.193, 0.094, IVORY, "ashlar")
            self.entry(-0.329, 0, 1.196, z, False, drain=False)
            self.arch(-0.329, 0, IVORY)
            self.angles.append((math.pi, -0.664, 11.302))
            self.light(0.014, 0.058, z + 0.331, 4.817, 1.624, 7)
            self.angles.pop()
            self.angles.append((math.pi, 0, 7.591))
            for x in (-2.061, 0.567, 3.109):
                self.light(x, 0.061, z + 3.232, 1.116, 1.182, 2)
            self.angles.pop()
            return
        if n == "44":
            self.cut = 8.416
            self.peak = 4.174
            self.high = 21.965 - self.z
            self.pitch = 0.543
            self.eave = self.high - self.peak * self.pitch
            self.back = 19.362 - self.z
            front = self.shape.intersection(sh.box(-9, -2, 9, self.cut))
            link = self.shape.intersection(sh.box(-9, self.cut, 9, 10.961))
            tail = self.shape.intersection(sh.box(-9, 10.961, 9, 16))
            prism(
                self,
                front,
                -1.526,
                self.high,
                self.wall,
                self.role,
                1,
                self.peak,
                self.pitch,
                self.tile,
            )
            prism(self, link, -1.422, self.back, self.wall, self.role, roof=SLATE)
            prism(self, tail, -1.412, 17.305 - self.z, self.wall, self.role, roof=SLATE)
            self.angles.append((math.pi, -0.702, 13.08))
            self.light(0, 0.066, z + 0.881, 1.542, 1.163, 2)
            self.angles.pop()
            self.box(0, -0.087, self.eave - 0.112, self.width, 0.182, 0.139, DARK)
            self.box(
                2.18,
                4.214,
                z - 0.636,
                0.086,
                8.388,
                self.eave - z + 0.576,
                (198, 187, 167),
                "paint",
            )
            self.single = True
            self.bay(-0.716, 2.421, z + 2.505, IVORY)
            self.light(-0.716, 0.064, z + 3.284, 1.247, 1.445, 1)
            self.box(-0.72, -0.148, z + 4.869, 1.345, 0.202, 0.123, IVORY, "ashlar")
            self.entry(1.402, 0, 1.048, z, False, drain=False)
            self.arch(1.402, 0, self.wall)
            self.box(
                1.904, 4.254, self.high - 0.724, 0.489, 0.811, 1.703, CLAY, "brick"
            )
            self.box(1.903, 4.254, self.high + 0.937, 0.541, 0.869, 0.133, ASH)
            return
        if n == "23":
            self.cut = 7.929
            self.peak = 4.12
            self.high = 18.928 - self.z
            self.pitch = 0.381
            self.back = 17.77 - self.z
            self.eave = self.high - self.peak * self.pitch
            self.envelope()
            self.box(0, -0.336, z - 0.966, 4.793, 0.685, 3.297, CLAY, "brick")
            self.light(-0.786, 0.71, z + 0.719, 2.642, 1.263, 3)
            self.entry(1.639, -0.67, 1.073, z, False, drain=False)
            self.box(0, -0.373, z + 2.278, 4.853, 0.906, 0.114, FRAME)
            self.pent(0, 4.827, z + 2.347, 0.883)
            self.light(-0.766, 0.051, z + 3.221, 1.861, 1.355, 2)
            return
        if n in ("49", "51"):
            side = 1 if n == "49" else -1
            self.cut = 7.906
            self.peak = 3.719
            self.pitch = 0.564
            self.high = (22.78 if n == "49" else 22.485) - self.z
            self.back = (20.87 if n == "49" else 20.298) - self.z
            self.eave = self.high - self.peak * self.pitch
            self.envelope()
            self.frontage()
            for y in (z + 2.238, z + 4.709):
                self.box(-side * 0.735, -0.129, y, 1.441, 0.184, 0.148, IVORY, "ashlar")
            self.box(-side * 0.735, -0.164, z + 0.791, 0.061, 0.042, 1.369, WHITE)
            self.box(-side * 0.735, -0.164, z + 3.326, 0.061, 0.042, 1.301, WHITE)
            return
        if n == "13":
            self.cut = 8.067
            self.peak = 4.193
            self.high = 18.623 - self.z
            self.pitch = 0.537
            # SCC 24/00489/FUL as existing, no assumptions about completion.
            from city_swift import crossing

            self.eave = self.high - self.peak * self.pitch
            body = self.shape.intersection(sh.box(-4, -1, 4, self.cut))
            hip = np.array(
                [
                    (0, 0, self.high),
                    (0, 0.492, 16.618 - self.z),
                    (0, -0.492, 16.618 - self.z + 8.067 * 0.492),
                    (-0.461, 0, 16.618 - self.z + 2.698 * 0.461),
                ]
            )
            crossing(
                self,
                body,
                0,
                self.eave,
                hip,
                np.array([(0, 0, 2.711)]),
                self.wall,
                self.tile,
                self.role,
            )
            tail = self.shape.intersection(sh.box(-4, self.cut, 4, 16))
            prism(
                self,
                tail,
                -1.476,
                16.891 - self.z,
                self.wall,
                self.role,
                1,
                self.cut,
                0.609,
                SLATE,
            )
            self.frame = WHITE
            self.single = True
            self.bay(0.706, 2.531, z + 2.478, CLAY)
            self.entry(-1.746, 0, 1.123, z, False)
            self.light(0.653, 0.072, z + 3.114, 1.918, 1.296, 3)
            self.box(0, -0.061, self.eave - 0.083, self.width, 0.206, 0.142, DARK)
            self.angles.append((math.pi / 2, 0.39, 8.068))
            self.entry(0.551, 0, 0.933, z, False, drain=False, label=False)
            for x in (1.882, 3.349):
                self.light(x, 0.047, z + 1.116, 0.793, 0.767, 1)
            self.angles.pop()
            self.angles.append((math.pi, 0, 8.068))
            self.light(-1.718, 0.045, z + 0.774, 1.086, 1.223, 1)
            self.light(-1.718, 0.045, z + 3.152, 1.086, 1.223, 1)
            self.angles.pop()
            return
        if n == "15":
            self.cut = 7.923
            self.peak = 4.114
            self.high = 18.214 - self.z
            self.pitch = 0.389
            self.back = 17.491 - self.z
            self.eave = self.high - self.peak * self.pitch
            self.envelope()
            self.box(0, -0.338, z - 0.941, 5.111, 0.763, 3.264, IVORY, "paint")
            self.light(-0.842, 0.781, z + 0.66, 2.454, 1.466, 3)
            self.entry(1.598, -0.715, 1.117, z, False)
            self.light(-0.617, 0.078, z + 3.322, 1.815, 1.298, 2)
            self.pent(0, 5.113, z + 2.328, 0.874)
            self.box(2.333, -0.778, z + 1.644, 0.171, 0.133, 0.231, DARK)
            return
        if n == "22":
            self.cut = 7.811
            self.peak = 3.717
            self.high = 20.231 - self.z
            self.pitch = 0.521
            self.eave = self.high - self.peak * self.pitch
            self.back = 18.192 - self.z
            self.envelope()
            self.wall = WHITE
            self.role = "paint"
            self.single = True
            self.bay(0.629, 2.367, z + 2.584, IVORY)
            self.light(0.629, 0.077, z + 3.582, 1.519, 1.377, 2)
            self.entry(-1.412, 0, 1.058, z, False)
            self.box(
                2.364, 3.91, z - 0.741, 0.098, 7.773, 3.257, (184, 123, 95), "brick"
            )
            return
        # The rear exposure beyond 5 identifies only the left flank of 7.
        self.cut = 8.118
        self.high = 18.131 - self.z
        self.peak = 4.053
        self.pitch = 0.526
        self.eave = self.high - self.peak * self.pitch
        self.back = 16.598 - self.z
        self.envelope()
        self.frontage()
        self.angles.append((-math.pi / 2, -2.68, 9.917))
        self.light(-0.193, 0.083, 3.377, 1.212, 1.044, 2)
        self.angles.pop()

    def generate(self):
        n = self.plot
        if n in ("65", "67"):
            return self.longmore_pair()
        if n == "110":
            return self.longmore_end()
        if n in ("51N", "2A", "100", "112"):
            return self.church_ends()
        if n in ("126", "7", "13", "15", "22", "23", "44", "49", "51"):
            return self.address_group()
        if n in ("74", "76", "78", "80"):
            self.paired_hip()
            return
        if n in {"19", "21", "27", "34", "38", "59", "68", "70"}:
            self.terrace()
            return
        if n in ("71A", "73"):
            self.tiled_pair()
            return
        if n == "71B":
            self.corner_wing()
            return
        if n in ("132", "134"):
            self.southern_pair()
            return
        if n == "130":
            self.south_detached()
            return
        if n in ("24", "33", "40", "48", "52", "55", "62"):
            self.other_fronts()
            return
        if n in ("130", "71B"):
            self.split_return()
        elif n not in ("69", "75", "77"):
            self.envelope()
        if self.style == "detached":
            self.detached()
        elif self.style in ("clad", "panel"):
            self.flats()
        elif self.style in ("bow", "stepped") or n in ("51N", "2A"):
            self.stepped()
        elif self.style == "corner":
            self.corner()
        elif self.style == "projecting":
            self.canted()
        elif self.style == "dormer":
            self.dormer()
        elif self.style == "double":
            self.end_pair()
        else:
            self.frontage()


def blockers():
    key = next(key for key, s in REGISTER.items() if s["plot"] == "110")
    _, u, v, mid = frame(surveyed()[key], "110")
    return [
        [*(mid + 5.474 * u + y * v), 0.443] for y in np.arange(0.263, 4.6, 0.37)
    ] + [
        [*(mid + x * u - y * v), 0.248]
        for x in np.arange(1.246, 2.796, 0.282)
        for y in (0.219, 0.649)
    ]


def build(m, key):
    if key == "way/810306428":
        # The sale pin resolves 1a Church Road as the west-facing corner
        # of Longmore Crescent. Preserve its original Church Road ID.
        from city_crescent import house

        home = house(surveyed()[key], REGISTER[key])
    else:
        home = Plot(surveyed()[key], REGISTER[key])
        home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
