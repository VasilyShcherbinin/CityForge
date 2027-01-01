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
                2.736,
                self.wall,
                self.role,
                0,
                1.447,
                0.154,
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

    def generate(self):
        n = self.plot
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
