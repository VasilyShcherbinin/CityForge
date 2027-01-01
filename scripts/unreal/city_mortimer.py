"""Lower Mortimer Road and Mortimer Road, Woolston.

Separate the pre-war pairs, panelled terraces and measured exchange wings.
The address register records which properties are only plan reconstructions.
Units are ENU metres at the generated ground datum.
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
    WHITE,
    frame_for,
    roof,
)
from city_church import Plot as Church
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/mortimer.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


def frame(r, n):
    q, u, v, o = frame_for(r, "0")
    if n not in ("L21-31", "L33-43"):
        return q, u, v, o
    # The longer apartment frontage runs along the street.
    v = np.array([-v[1], v[0]])
    p = np.asarray(r["outline"][0])
    if (p.mean(0) - r["eye"]) @ v < 0:
        v = -v
    u = np.array([v[1], -v[0]])
    mat = np.stack([u, v]).T
    q = p @ mat
    o = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min()]) @ mat.T
    return (p - o) @ mat, u, v, o


class Plot(Church):
    def __init__(self, r, s):
        self.plot = n = s["plot"]
        self.number = n.lstrip("L")
        self.q, self.u, self.v, self.origin = frame(r, n)
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.rng = np.random.default_rng(int(r["id"][4:]))
        self.shape = sh.Polygon(self.q)
        self.width = np.ptp(self.q[:, 0])
        self.style = s["style"]
        self.hand = -1 if s["hand"] == "L" else 1
        self.wall, self.panel, self.door = [COLOURS[c] for c in s["finish"]]
        self.frame = CHARCOAL if n in ("L22", "L6") else FRAME
        self.tile = SLATE
        self.single = self.style == "shed"
        self.role = (
            "brick" if s["finish"][0] in ("red", "brown", "buffbrick") else "paint"
        )
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "47" if self.single else "0", self.q, self.v, self.origin
        )
        self.base = self.surface(0, -0.46) + 0.136
        self.eave = self.high - self.peak * self.pitch

    def terrace(self):
        n = self.plot
        z = self.base
        hand = self.hand
        w = self.width
        dx = -hand * (w / 2 - 0.887)
        x = hand * 0.759
        if n in ("104", "106"):
            x = hand * 0.217
        span = min(w - 1.978, 2.845)
        self.single = True
        self.bay(x, span, z + 2.468)
        self.single = False
        self.pent(0, w, z + 2.404, 1.017)
        if n == "104":
            # The sales view shows a plain brick corner beside the bay.
            self.angles.append((math.pi * 0.5, w / 2, 1.939))
            self.entry(0, 0, 1.166, z)
            self.angles.pop()
            self.box(
                0, -0.043, z + 2.921, w, 0.113, self.eave - z - 2.934, ASH, "paint"
            )
        else:
            self.entry(dx, 0, 1.137, z, False)
        for i in [-1, 1]:
            sx = i * 0.672
            self.light(sx, 0.086, z + 3.27, 0.971, 1.439, 1)
            self.box(sx, -0.189, z + 3.989, 0.987, 0.031, 0.051, self.frame, "paint")
            if n == "L24":
                self.box(sx, -0.119, z + 4.707, 1.063, 0.253, 0.149, CLAY, "brick")
        if n in ("L8", "L10", "L12", "L14", "L20", "L22", "L24", "96", "104"):
            self.boundary(x, span + 0.237, HEATH if n not in ("L12", "L24") else IVORY)
        if n in ("L10", "L12"):
            self.box(
                -hand * (w / 2 - 0.206),
                -0.105,
                z + 3.716,
                0.426,
                0.145,
                0.216,
                HEATH,
                "brick",
            )
        if n in ("L8", "L14", "L18", "L24", "96", "100", "104"):
            self.chimney(hand * (w / 2 - 0.361))

    def semis(self):
        n = self.plot
        w = self.width
        hand = self.hand
        z = self.base
        x = hand * 0.98
        d = -hand * 1.788
        trim = COLOURS["blue"] if n == "77" else DARK if n == "93" else FRAME
        self.box(0, -0.042, z + 2.704, w, 0.136, 0.117, trim, "paint")
        for dx in np.arange(-w / 2 + 0.169, w / 2 - 0.091, 0.371):
            self.box(dx, -0.099, z + 2.59, 0.082, 0.178, 0.129, trim, "paint")
        self.light(x, 0.072, z + 3.366, 1.957, 1.174, 2)
        self.light(d, 0.072, z + 3.366, 1.103, 1.174, 1)
        if n == "83":
            self.single = True
            self.bay(x, 2.24, z + 2.459)
            self.single = False
        else:
            self.light(x, 0.071, z + 0.824, 2.108, 1.37, 3)
        if n == "77":
            self.box(d, -0.619, z - 0.544, 1.804, 1.327, 2.831, CLAY, "brick")
            self.box(d, -0.66, z + 2.264, 1.931, 1.473, 0.128, IVORY, "paint")
            self.light(d, 1.326, z + 0.893, 0.977, 1.051, 1)
            self.angles.append((-math.pi * 0.5, d - 0.909, -0.65))
            self.entry(0, 0, 1.076, z, False)
            self.angles.pop()
            for dx in [-2.493, -0.851, 0.791, 2.433]:
                self.box(dx, -2.85, z - 0.557, 0.291, 0.292, 1.371, IVORY, "paint")
                self.box(dx, -2.85, z + 0.798, 0.346, 0.342, 0.067, trim, "paint")
            for h in range(6):
                self.box(
                    0, -2.843, z - 0.36 + 0.145 * h, 5.112, 0.102, 0.131, trim, "paint"
                )
        else:
            self.entry(d, 0, 1.119, z, n == "79")
            col = IVORY if n == "83" else ASH if n == "87" else HEATH
            self.boundary(x, 2.957, col)
        if n in ("77", "81", "85", "89", "93"):
            self.chimney(-hand * (w / 2 - 0.462))

    def panelled(self):
        n = self.plot
        hand = self.hand
        z = self.base
        w = self.width
        dark = self.style == "darkpanel"
        tile = (74, 64, 58) if dark else (175, 181, 183) if n != "L45" else WHITE
        seam = (51, 48, 43) if dark else (148, 155, 157)
        if n in ("L48", "L46"):
            tile = (108, 75, 63)
        apron = IVORY if n not in ("L38", "L45", "L46") else (116, 54, 63)
        self.box(0, -0.048, z + 2.345, w, 0.163, self.eave - z - 2.33, tile, "paint")
        for h in np.arange(z + 2.373, self.eave, 0.18):
            self.box(0, -0.142, h, w, 0.022, 0.021, seam, "paint")
        self.box(0, -0.139, self.eave - 0.139, w, 0.19, 0.144, FRAME, "paint")
        for x in (-w * 0.5 + 0.085, w * 0.5 - 0.085):
            self.box(
                x,
                -0.167,
                z - 0.411,
                0.076,
                0.082,
                self.eave - z + 0.294,
                FRAME,
                "paint",
            )
        x = hand * 1.166
        d = -hand * 1.807
        narrow = n in (
            "L38",
            "L42",
            "L45",
            "L46",
            "L54",
            "L56",
            "L57",
            "L58",
            "L65",
            "L66",
        )
        if narrow:
            self.light(x, 0.189, z + 2.672, 1.337, 2.055, 1)
            self.box(x, -0.311, z + 3.54, 1.306, 0.051, 0.059, WHITE, "paint")
            self.light(-x, 0.183, z + 3.951, 1.271, 0.734, 1)
        else:
            self.light(x, 0.178, z + 3.497, 1.618, 1.156, 2)
            self.box(x, -0.166, z + 2.427, 1.631, 0.087, 1.019, WHITE, "paint")
            self.light(-x, 0.174, z + 3.777, 1.911, 0.876, 2)
        if self.style == "garage":
            self.box(-x, -0.036, z - 0.306, 2.729, 0.123, 2.61, CHARCOAL, "paint")
            for i in range(12):
                self.box(-x, -0.127, z + i * 0.181, 2.582, 0.085, 0.177, IVORY, "paint")
            self.entry(hand * 0.834, 0, 1.069, z, False)
            self.light(hand * 1.964, 0.069, z + 0.838, 0.872, 1.131, 1)
        else:
            self.entry(d, 0, 1.168, z, False)
            self.light(-hand * 0.699, 0.059, z + 1.047, 0.815, 0.913, 1)
            self.box(
                -hand * 0.691, -0.048, z + 0.031, 0.931, 0.128, 0.911, apron, "paint"
            )
            if narrow:
                self.light(x, 0.065, z + 0.151, 1.521, 1.898, 1)
                self.box(x, -0.188, z + 0.903, 1.504, 0.05, 0.054, WHITE, "paint")
            else:
                self.light(x, 0.067, z + 0.879, 1.646, 1.171, 2)
                self.box(x, -0.053, z + 0.073, 1.67, 0.125, 0.723, IVORY, "paint")
        if n in ("L45", "L65"):
            sx = (-1 if n == "L45" else 1) * (w * 0.5 - 0.179)
            self.box(sx, -1.984, z - 0.676, 0.204, 3.723, 1.304, HEATH, "brick")
            self.box(sx, -1.984, z + 0.605, 0.251, 3.761, 0.111, ASH, "stone")

    def other(self):
        w = self.width
        z = self.base
        if self.single:
            # On the steep return the rendered terrain eats into the useful
            # height. Keep the shutter and its surround below the fascia.
            top = min(2.04, self.eave - z - 0.185)
            self.box(
                0,
                -0.056,
                z - 0.214,
                min(w - 0.26, 2.327),
                0.118,
                top + 0.214,
                DARK,
                "paint",
            )
            for a in np.arange(0.04, top - 0.073, 0.174):
                self.box(
                    0,
                    -0.127,
                    z + a,
                    min(w - 0.37, 2.246),
                    0.06,
                    min(0.167, top - a - 0.02),
                    ASH,
                    "paint",
                )
        elif self.style == "shop":
            self.light(-0.629, 0.066, z + 0.433, w - 1.861, 1.832, 3)
            self.entry(w * 0.5 - 0.824, 0, 1.158, z, False)
            self.box(0, -0.126, z + 2.254, w, 0.321, 0.454, COLOURS["blue"], "paint")
            for x in (-1.247, 1.247):
                self.light(x, 0.056, z + 3.429, 1.146, 1.291)
        elif self.style == "court":
            for x in [-3.416, -1.238, 1.374]:
                for h in [0.773, 3.362]:
                    self.light(x, 0.063, z + h, 1.632, 1.311, 2)
            self.entry(4.221, 4.126, 1.13, z)
        else:
            for x in [-7.228, 0, 7.228]:
                self.entry(x, 0, 1.194, z)
                self.light(x, 0.054, z + 3.346, 1.052, 1.266, 1)
                for side in (-1, 1):
                    for h in [0.748, 3.257]:
                        self.light(x + 2.144 * side, 0.074, z + h, 1.765, 1.334, 2)

    def exchange(self):
        # The EA cells resolve a roughly 9 m high T and adjoining low
        # service wing, independent of the two frontages in the photos.
        outline = self.shape
        high = outline.intersection(
            sh.box(-11.449, 11.409, 19, 34).union(sh.box(-2.144, 3.84, 7.833, 12))
        )
        lower = outline.difference(high)
        self.high = 9.143
        self.eave = 9.143
        brick = (126, 72, 57)
        pale = (193, 189, 175)
        slate = (95, 100, 104)
        prism(self, high, -2.153, self.high, brick, "brick", roof=SLATE)
        prism(self, lower, -2.153, 4.992, HEATH, "brick", roof=SLATE)
        # Front elevation and long west elevation with paired floor registers.
        for a, b in pairwise(list(high.exterior.coords)):
            a = np.asarray(a)
            b = np.asarray(b)
            # Shapely may return a clockwise ring. Choose outward explicitly.
            if not high.exterior.is_ccw:
                a, b = b, a
            width = np.linalg.norm(b - a)
            if width < 2.2:
                continue
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            self.box(0, -0.033, 8.579, width, 0.129, 0.694, pale, "paint")
            end = (a[0] + b[0]) * 0.5 > 16.24
            centres = (
                [-5.16, 1.261]
                if end
                else np.linspace(
                    -width * 0.5 + 1.304,
                    width * 0.5 - 1.304,
                    max(1, round(width / 3.975)),
                )
            )
            for j, x in enumerate(centres):
                self.box(x, -0.066, -0.35, 1.638, 0.139, 9.083, pale, "paint")
                for level in [0, 1]:
                    bottom = 1.226 + level * 4.243
                    if end and level == 1 and j == 1:
                        continue
                    self.box(x, -0.155, bottom, 1.562, 0.104, 2.181, slate, "glass")
                    blades = not end and (j + level) % 3 != 1
                    lines = 13 if blades else 4
                    for h in np.linspace(bottom, bottom + 2.173, lines):
                        self.box(
                            x,
                            -0.238,
                            h,
                            1.565,
                            0.069,
                            0.049,
                            ASH if blades else IVORY,
                            "paint",
                        )
                    if not blades:
                        self.box(
                            x,
                            -0.245,
                            bottom + 1.12,
                            0.036,
                            0.066,
                            2.157,
                            FRAME,
                            "paint",
                        )
                if end and j == 0:
                    self.box(x, -0.289, -0.381, 1.556, 0.141, 3.097, slate, "paint")
                    self.box(x, -0.581, 3.853, 2.046, 1.189, 0.164, DARK, "paint")
            for x in np.linspace(
                -width * 0.5 + 0.082, width * 0.5 - 0.082, math.ceil(width / 2.348) + 1
            ):
                self.box(x, 0.141, 9.145, 0.047, 0.046, 0.872, CHARCOAL, "paint")
            for z in (9.546, 9.943):
                self.box(0, 0.13, z, width, 0.052, 0.049, CHARCOAL, "paint")
            self.angles.pop()
        for x, y in ((14.691, 14.374), (14.515, 23.939), (-2.194, 23.366)):
            self.box(x, y, 9.139, 0.171, 0.178, 3.741, DARK, "paint")
            for dx in (-0.465, 0.465):
                self.box(x + dx, y, 10.989, 0.246, 0.336, 1.834, ASH, "paint")
            for h in (10.95, 11.91):
                self.box(x, y, h, 1.234, 0.141, 0.126, CHARCOAL, "paint")
        self.box(-5.086, 30.177, -1.3, 0.957, 0.784, 12.146, HEATH, "brick")

    def lower_end(self):
        # 36 and 45 have very different panel layouts despite near-identical
        # widths. Numbered sale coordinates resolve which bay belongs to 36.
        from city_lakereturns import Plot as Garden

        z = self.base
        w = self.width
        dark = self.plot == "L36"
        boards = (73, 61, 57) if dark else (218, 218, 209)
        seam = (50, 43, 39) if dark else (165, 164, 153)
        self.box(
            0,
            -0.051,
            z + 2.314,
            w - 0.022,
            0.193,
            self.eave - z - 2.321,
            boards,
            "paint",
        )
        for h in np.arange(z + 2.352, self.eave - 0.147, 0.156):
            self.box(0, -0.154, h, w - 0.053, 0.025, 0.019, seam, "paint")
        self.box(0, -0.167, self.eave - 0.248, w + 0.017, 0.181, 0.234, FRAME, "paint")
        self.box(
            -w / 2 + 0.126,
            -0.057,
            z - 0.284,
            0.227,
            0.281,
            self.eave - z + 0.291,
            self.wall,
            "brick",
        )
        if dark:
            # The panel under the small right light is a warmer tile re-patch.
            self.box(
                1.223, -0.157, z + 2.347, 1.704, 0.086, 1.267, (99, 70, 64), "tile"
            )
            for j in range(7):
                self.box(
                    1.223,
                    -0.209,
                    z + 2.413 + 0.164 * j,
                    1.708,
                    0.032,
                    0.019,
                    (72, 50, 43),
                    "paint",
                )
            self.light(-1.617, 0.185, z + 3.614, 1.274, 0.941)
            self.light(1.224, 0.221, z + 3.712, 1.386, 0.912)
            self.entry(-1.693, 0, 1.076, z, False)
            self.light(1.316, 0.078, z + 0.869, 1.422, 1.255, 1)
            self.box(1.316, -0.079, z + 0.034, 1.438, 0.119, 0.711, FRAME, "paint")
            for h in (0.158, 0.338, 0.518, 0.698):
                self.box(
                    1.316, -0.147, z + h, 1.417, 0.024, 0.025, (160, 157, 149), "paint"
                )
            self.pole(
                w / 2 - 0.054, -0.176, 0.049, z - 0.394, self.eave - 0.098, WHITE, 8
            )
            # Two clipped shrubs flank the entrance without blocking its path.
            for x, r, h in ((-2.476, 0.321, 1.396), (-0.637, 0.395, 0.917)):
                self.box(x, -0.826, z - 0.356, 0.703, 0.644, 0.594, HEATH, "brick")
                Garden.bush(self, x, -0.827, r, h)
        else:
            self.light(-1.578, 0.188, z + 3.491, 1.376, 1.217)
            self.box(-1.578, -0.186, z + 2.406, 1.435, 0.093, 0.968, WHITE, "paint")
            self.light(1.273, 0.193, z + 3.647, 0.946, 0.539, 1)
            self.light(-1.574, 0.068, z + 0.998, 1.336, 1.219)
            self.entry(1.298, 0, 1.071, z, False)
            # The dark red panels bracket the cream recess. There is no
            # full-height glazing in the lower left opening.
            for x in (0.304, 2.306):
                self.box(
                    x, -0.156, z - 0.098, 0.815, 0.272, 2.409, (119, 47, 64), "paint"
                )
                for dx in np.arange(-0.343, 0.374, 0.097):
                    self.box(
                        x + dx,
                        -0.303,
                        z + 0.074,
                        0.015,
                        0.024,
                        2.111,
                        (87, 37, 48),
                        "paint",
                    )
            self.box(
                -2.423,
                -0.122,
                z - 0.288,
                0.072,
                0.149,
                self.eave - z + 0.147,
                CHARCOAL,
                "paint",
            )

    def red_bay(self):
        # 102 Mortimer Road. Broad paired openings in render over three
        # separate narrow casements in red brick on the ground floor.
        from city_lakereturns import Plot as Garden

        z = self.base
        self.box(0, -0.041, z - 0.703, self.width - 0.034, 0.123, 3.586, CLAY, "brick")
        self.box(0.814, -0.304, z - 0.821, 3.009, 0.717, 3.336, CLAY, "brick")
        self.pent(0, self.width, z + 2.461, 0.973)
        self.entry(-1.563, -0.063, 1.061, z, False)
        for x in (-0.202, 0.799, 1.787):
            self.light(x, 0.692, z + 0.683, 0.671, 1.616, 1)
        for x in (0.223, 1.113):
            self.light(x, 0.089, z + 3.242, 0.629, 1.439, 1)
            self.box(x, -0.227, z + 3.112, 0.786, 0.226, 0.112, HEATH, "brick")
        for j in range(12):
            length = 0.24 + (j % 2) * 0.14
            self.box(
                -self.width / 2 + length / 2,
                -0.051,
                z + 2.884 + j * 0.191,
                length,
                0.166,
                0.181,
                CLAY,
                "brick",
            )
        self.chimney(0.011)
        for i, x in enumerate(np.linspace(-0.186, 2.006, 6)):
            Garden.bush(self, x, -1.437, 0.39, 1.221 + 0.051 * math.sin(i))

    def generate(self):
        if self.style == "exchange":
            self.exchange()
            return
        self.envelope()
        if self.plot in ("L36", "L45"):
            return self.lower_end()
        if self.plot == "102":
            return self.red_bay()
        if self.style == "bay":
            self.terrace()
        elif self.style == "semi":
            self.semis()
        elif self.style in ("panel", "darkpanel", "garage"):
            self.panelled()
        else:
            self.other()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
