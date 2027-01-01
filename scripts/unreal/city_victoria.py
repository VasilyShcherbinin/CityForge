"""Victoria Road south, Woolston, from No. 55 at the north to No. 221.

The measured garage row, pitched pairs and flat terraced ranges show different
roof profiles. Segments are placed on the original ENU footprint, including
the changes of tangent on the curve opposite Lake Road. See the address
register for the photographic and inferred extent of each property.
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
    frame_for,
    roof,
)
from city_church import Plot as Church
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/victoria.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


STEEL = (68, 77, 81)
ZINC = (83, 89, 90)
WOOD = (139, 91, 57)


def frame(r, n):
    q, u, v, o = frame_for(r, "0")
    if n not in (107, 215):
        return q, u, v, o
    # The former inn and broad residential block turn their long sides to the road.
    v = np.array([v[1], -v[0]]) * np.sign(v[1])
    p = np.asarray(r["outline"][0])
    u = np.array([v[1], -v[0]])
    mat = np.stack([u, v]).T
    q = p @ mat
    o = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min()]) @ mat.T
    return (p - o) @ mat, u, v, o


class Plot(Church):
    def __init__(self, r, s):
        self.plot = s["plot"]
        self.number = self.plot
        self.n = n = int(self.plot.rstrip("C"))
        self.q, self.u, self.v, self.origin = frame(r, n)
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.rng = np.random.default_rng(int(r["id"][4:]))
        self.shape = sh.Polygon(self.q)
        self.width = np.ptp(self.q[:, 0])
        self.style = s["style"]
        self.hand = -1 if s["hand"] == "L" else 1
        self.wall, self.panel, self.door = [COLOURS[c] for c in s["finish"]]
        if n == 197:
            self.wall = (157, 182, 191)
        self.frame = FRAME
        self.tile = SLATE
        self.single = False
        self.role = (
            "brick"
            if s["finish"][0] in ("red", "brown", "buffbrick", "honey")
            else "paint"
        )
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "0", self.q, self.v, self.origin
        )
        self.base = self.surface(0, -0.41) + 0.146
        self.eave = self.high - self.peak * self.pitch
        if self.style in ("flatrow", "mansard"):
            # Near-constant 8.4 m surface across the roof interior.
            self.high = r.get("height", 8.431)
            self.high = float(np.clip(self.high, 8.312, 8.605))
            self.eave = self.high - 2.112 if self.style == "mansard" else self.high
        if self.style == "pitched":
            self.peak = 4.363
            self.pitch = 0.584
            self.cut = self.shape.bounds[3]
            self.high = 8.105
            self.eave = self.high - self.peak * self.pitch
        if self.style == "oriel":
            self.cut = self.shape.bounds[3]
            self.peak = self.cut * 0.495
            self.pitch = 0.485 if n < 89 else 0.318
            self.high = max(8.495, min(9.454, self.high))
            self.eave = self.high - self.peak * self.pitch

        if n in (121, 123):
            self.tile = (122, 72, 53)
        if n in (69, 75):
            self.peak, self.pitch, self.high = (
                (4.855, 0.526, 18.102 - self.z)
                if n == 69
                else (5.131, 0.491, 17.612 - self.z)
            )
            self.eave = self.high - self.peak * self.pitch
            self.tile = (103, 75, 59)
        if n in (71, 73):
            self.peak, self.pitch, self.high = 4.974, 0.484, 17.731 - self.z
            self.eave = self.high - self.peak * self.pitch
            self.tile = (101, 69, 49)
        if self.style == "shop":
            self.peak, self.pitch, self.high = (
                (4.863, 0.537, 8.716) if n == 55 else (4.941, 0.557, 9.358)
            )
            self.eave = self.high - self.peak * self.pitch
            self.tile = (95, 76, 61)

    def face_axis(self):
        # Align the actual street segment even when the party walls flare.
        a, b = max(
            (
                (a, b)
                for a, b in pairwise(self.q)
                if b[0] - a[0] > 1 and max(a[1], b[1]) < 1.115
            ),
            key=lambda ab: ab[1][0] - ab[0][0],
        )
        self.span = np.linalg.norm(b - a)
        self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))

    def guard(self, x, d, z, w):
        self.box(x, -d, z - 0.085, w + 0.104, 0.427, 0.126, STEEL, "paint")
        self.box(x, -d - 0.173, z + 0.968, w, 0.055, 0.064, DARK, "paint")
        for xx in np.linspace(x - w * 0.5, x + w * 0.5, int(w / 0.116) + 1):
            self.box(xx, -d - 0.173, z, 0.026, 0.03, 0.998, STEEL, "paint")
        for side in (-1, 1):
            self.box(
                x + w * 0.5 * side,
                -d + 0.027,
                z + 0.969,
                0.046,
                0.443,
                0.062,
                DARK,
                "paint",
            )

    def screen(self, x):
        # Bonded brick front with open ventilation slots at the bin enclosure.
        z = self.surface(x, -1.527)
        self.box(x, -1.036, z - 0.654, 1.575, 1.073, 0.759, ASH, "stone")
        for h in range(4):
            self.box(
                x, -1.526, z + 0.044 + h * 0.331, 1.571, 0.166, 0.183, HEATH, "brick"
            )
            for dx in (-0.682, -0.23, 0.23, 0.682):
                self.box(
                    x + dx,
                    -1.526,
                    z + 0.215 + h * 0.331,
                    0.206,
                    0.169,
                    0.16,
                    HEATH,
                    "brick",
                )
        for side in (-1, 1):
            self.box(
                x + 0.731 * side, -1.027, z + 0.036, 0.14, 1.069, 1.333, HEATH, "brick"
            )
        self.box(x, -1.069, z + 1.344, 1.633, 1.151, 0.087, STEEL, "paint")

    def modern_window(self, x, d, z, w, h):
        self.box(x, -d, z, w, 0.13, h, STEEL, "paint")
        self.box(
            x,
            -d - 0.071,
            z + 0.059,
            w - 0.103,
            0.055,
            h - 0.116,
            (75, 93, 104),
            "glass",
        )
        self.box(x, -d - 0.112, z + h * 0.674, w, 0.041, 0.034, STEEL, "paint")
        self.box(x, -d - 0.063, z - 0.034, w + 0.123, 0.173, 0.045, ZINC, "paint")

    def quayside(self):
        n = self.n
        z = self.base
        w = self.span
        s = self.hand
        self.frame = STEEL
        if self.style == "pitched":
            x = s * (w * 0.5 - 1.062)
            side = -s * 0.867
            if n == 86:
                self.box(
                    -w * 0.302,
                    -0.035,
                    z - 0.651,
                    w * 0.396,
                    0.105,
                    self.eave - z + 0.664,
                    CLAY,
                    "brick",
                )
            self.entry(x, 0, 1.143, z, False)
            self.modern_window(side, 0.084, z + 0.52, 0.691, 1.762)
            self.modern_window(side, 0.078, z + 3.024, 0.712, 1.892)
            self.box(x, -0.181, z + 2.381, 1.875, 0.644, 0.36, STEEL, "paint")
            self.box(
                x,
                -0.073,
                z + 2.704,
                1.821,
                0.206,
                self.eave - z - 2.635,
                STEEL,
                "paint",
            )
            self.modern_window(x, 0.245, z + 2.789, 1.33, 2.229)
            self.guard(x, 0.483, z + 2.761, 1.673)
            self.box(x, -0.134, self.eave - 0.11, 1.888, 0.432, 0.291, STEEL, "paint")
            self.screen(-s * (w * 0.5 - 0.868))
            if n == 84:
                self.box(-0.45, -2.334, z - 0.467, 0.077, 0.074, 1.733, STEEL, "paint")
                logo(
                    self,
                    "VICTORIA ROAD",
                    -0.45,
                    2.406,
                    z + 1.145,
                    1.624,
                    0.255,
                    DARK,
                    WHITE,
                )
            return
        if self.style == "mansard":
            # Street-facing standing seam roof with an inset glazed door.
            x = s * (w * 0.5 - 1.105)
            garage = -s * 0.937
            self.box(garage, -0.047, z - 0.291, 2.668, 0.152, 2.704, CHARCOAL, "paint")
            for j in range(14):
                self.box(
                    garage + (j - 6.5) * 0.177,
                    -0.139,
                    z - 0.133,
                    0.169,
                    0.076,
                    2.39,
                    WOOD,
                    "paint",
                )
            self.entry(x, 0, 1.186, z, False)
            self.box(0, -0.069, z + 2.374, w, 0.185, 0.235, STEEL, "paint")
            self.modern_window(x, 0.099, z + 2.881, 1.066, 2.251)
            self.guard(x, 0.378, z + 2.877, 1.347)
            self.modern_window(garage, 0.112, z + 3.074, 1.423, 1.718)
            h = self.eave
            self.box(
                0, -0.051, h - 0.138, w, 0.156, self.high - h + 0.148, ZINC, "paint"
            )
            for a in np.arange(-w / 2 + 0.185, w / 2 - 0.071, 0.425):
                self.box(a, -0.153, h, 0.027, 0.068, self.high - h, STEEL, "paint")
            for dx in (x, garage):
                self.modern_window(dx, 0.198, h + 0.304, 1.091, 1.384)
                self.box(dx, -0.277, h + 1.664, 1.309, 0.472, 0.1, STEEL, "paint")
        else:
            x = s * w * 0.237
            self.entry(x, 0, 1.125, z)
            self.modern_window(-x, 0.072, z + 0.726, 0.92, 1.187)
            for j in (0, 1):
                h = z + 2.796 + j * 2.622
                self.modern_window(x, 0.08, h, 1.052, 2.13)
                self.modern_window(-x, 0.081, h + 0.246, 1.139, 1.863)
                self.guard(x, 0.318, h, 1.332)
            self.box(0, -0.086, self.high - 0.187, w, 0.23, 0.206, STEEL, "paint")
            self.screen(-x)

    def oriel(self):
        # The upper window overhangs a flush lower opening, alternating with
        # paired round-headed entrances on the opposite side of the road.
        n = self.n
        z = self.base
        w = self.span
        s = self.hand
        x = s * (w * 0.5 - min(w * 0.323, 1.651))
        d = -s * (w * 0.5 - 0.833)
        aw = min(2.509, w - 1.837)
        trim = CHARCOAL if n == 77 else FRAME
        if n == 87:
            self.box(0, -0.047, z - 0.49, w, 0.129, 3.676, WHITE, "paint")
        self.entry(d, 0, 1.119, z, False)
        if n < 87:
            self.arch(d, 0, IVORY)
        self.light(
            x,
            0.153 if n == 87 else 0.051,
            z + 0.854,
            aw * 0.804,
            1.151 if n in (81, 83, 87) else 1.519,
        )
        self.box(x, -0.321, z + 2.764, aw, 0.713, self.eave - z - 2.711, trim, "paint")
        self.gable(
            x, aw + 0.209, self.eave, 1.004, 0.747, TILES if n not in (75, 83) else ASH
        )
        self.light(x, 0.731, z + 3.373, aw - 0.143, 1.893)
        self.box(x, -0.861, z + 4.373, aw - 0.138, 0.049, 0.067, WHITE, "paint")
        for h in np.arange(z + 2.816, z + 3.376, 0.127):
            self.box(
                x,
                -0.702,
                h,
                aw - 0.012,
                0.061,
                0.025,
                ASH if n != 77 else DARK,
                "paint",
            )
        for a in np.arange(0.062, 0.909, 0.123):
            self.box(
                x,
                -0.772,
                self.eave + a,
                (aw + 0.189) * (1 - a),
                0.036,
                0.023,
                HEATH if n != 75 else ASH,
                "paint",
            )
        if n in (67, 75, 81, 89):
            self.chimney(w * 0.5 - 0.422)

    def conventional(self):
        s = self.hand
        n = self.n
        z = self.base
        w = self.span
        d = -s * (w * 0.5 - 0.896)
        x = s * min(0.879, w * 0.184)
        if self.style == "cottage":
            self.entry(d, 0, 1.063, z, False)
            for h in (0.791, 3.536):
                self.light(x, 0.076, z + h, 1.143, 1.483, 1)
                self.box(x, -0.208, z + h + 0.72, 1.131, 0.062, 0.052, FRAME, "paint")
                self.box(x, -0.106, z + h + 1.481, 1.453, 0.214, 0.234, WHITE, "ashlar")
            self.box(d, -0.072, z + 2.112, 1.471, 0.166, 0.251, IVORY, "ashlar")
            if n in (125, 135, 139):
                self.chimney(-s * (w * 0.5 - 0.39))
            if n in (125, 131, 135, 137):
                self.boundary(x, 2.113, WHITE if n == 125 else HEATH)
        elif self.style == "twin":
            self.single = True
            self.bay(x, 2.48, z + 2.615)
            self.single = False
            self.light(x, 0.066, z + 3.264, 1.774 if n == 221 else 1.081, 1.451)
            self.entry(d, 0, 1.046, z)
            self.boundary(x, 2.708, HEATH)
            self.chimney(s * (w / 2 - 0.464))
        elif self.style == "modern":
            self.entry(d, 0, 1.135, z)
            self.gable(d, 1.621, z + 2.208, 0.605, 0.71, CLAY)
            for h in (0.8, 3.264):
                self.light(x, 0.051, z + h, 1.951, 1.34, 2)
            if n == 215:
                for dx in (-3.879, 3.49):
                    for h in (0.811, 3.339):
                        self.light(dx, 0.054, z + h, 1.766, 1.279)
        else:
            if n == 103:
                self.box(0, -0.051, z - 0.622, w, 0.118, 3.462, IVORY, "paint")
                self.panel = IVORY
            self.entry(d, 0, 1.142, z, False)
            self.light(x, 0.135, z + 0.842, 2.051, 1.398, 3)
            if n in (99, 103):
                for u in (-0.539, 0.539):
                    self.light(x + u, 0.061, z + 3.597, 0.879, 1.423, 1)
            else:
                self.light(x, 0.071, z + 3.595, 2.092, 1.159, 3)

    def estate(self):
        s = self.hand
        z = self.base
        n = self.n
        w = self.span
        x = s * 0.746
        d = -s * (w * 0.5 - 0.937)
        self.box(0, -0.047, z + 2.791, w, 0.124, 0.11, DARK, "paint")
        self.light(x, 0.072, z + 3.427, 2.222, 1.201, 3)
        if n in (143, 149, 163, 169, 187, 195, 199, 201, 207, 209, 211, 213):
            self.box(x, -0.236, z - 0.465, 2.553, 0.564, 2.826, IVORY, "paint")
            self.light(x, 0.559, z + 0.842, 2.266, 1.285, 3)
            self.pent(0, w, z + 2.327, 0.711)
        else:
            self.light(x, 0.065, z + 0.784, 2.11, 1.338, 3)
        if n in (163, 169, 187, 201, 211):
            colour = (
                (157, 178, 181) if n == 201 else HEATH if n in (163, 169) else WHITE
            )
            self.box(d, -0.346, z - 0.589, 1.49, 0.778, 2.896, colour, "paint")
            self.entry(d, -0.747, 1.144, z, False)
            self.box(d, -0.441, z + 2.204, 1.61, 1.018, 0.105, SLATE, "tile")
        else:
            self.entry(d, 0, 1.149, z, False)
        if n % 4 == 1:
            self.chimney(s * (w * 0.5 - 0.364))
        if n in (141, 143, 149, 163, 165, 169, 171, 187, 207, 211, 221):
            self.boundary(
                x,
                min(2.65, w - 1.733),
                HEATH,
                "rail" if n in (141, 143, 165, 171) else "wall",
            )
        if n in (195, 197, 201, 207, 209, 211):
            dx = -s * (w / 2 - 0.157)
            self.box(dx, -1.645, z - 0.773, 0.199, 3.154, 1.291, CLAY, "brick")
            self.box(dx, -1.645, z + 0.494, 0.253, 3.217, 0.099, ASH, "stone")

    def corner_shop(self):
        # Fit doors to the diagonals. No. 91 is identified by the photographed
        # plate and the mapped chamfer next to Lake Road.
        n = self.n
        z = self.base
        ink = (44, 45, 48)
        for a, b in pairwise(self.q):
            if max(a[1], b[1]) > 1.938 or b[0] - a[0] < 1:
                continue
            w = np.linalg.norm(b - a)
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            bg = ink if n == 91 else self.wall
            self.box(0, -0.044, z - 0.501, w + 0.036, 0.129, 3.561, bg, "paint")
            if w < 2.78:
                self.entry(0, -0.092, 1.086, z, False)
                if n == 91:
                    logo(
                        self, "NICKS", 0, 0.204, z + 2.561, w - 0.13, 0.354, WHITE, ink
                    )
            else:
                self.light(0, 0.14, z + 0.469, w - 0.611, 1.796, 3)
                if n == 91:
                    logo(
                        self,
                        "NICKS BARBERSHOP",
                        0,
                        0.184,
                        z + 2.586,
                        w - 0.198,
                        0.531,
                        WHITE,
                        ink,
                    )
                for t in [-0.536, 0.536]:
                    self.light(t, 0.066, z + 3.765, 0.876, 1.449, 1)
            self.angles.pop()
        if n == 91:
            self.angles.append((-math.pi / 2, -self.width * 0.5, 5.006))
            self.box(
                0,
                -0.047,
                z - 0.586,
                7.227,
                0.142,
                self.eave - z + 0.624,
                IVORY,
                "paint",
            )
            self.light(0, 0.129, z + 0.705, 2.39, 1.619, 3)
            logo(self, "NICKS", 0, 0.182, z + 2.592, 2.911, 0.427, WHITE, ink)
            self.angles.pop()

    def hip(self, x, y, w, d, eave, top):
        corners = [
            (x + u * w * 0.5, y + v * d * 0.5, eave)
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))
        ]
        for a, b in pairwise(corners):
            self.poly([a, b, (x, y, top)], SLATE, "tile")
        self.box(x, y, eave - 0.136, w, d, 0.143, DARK, "paint")

    def former_inn(self):
        # Partial one-storey corner, lean-to at the taller frontage and
        # rear service roof resolved independently against the height cells.
        self.high = 7.833
        self.eave = 5.998
        x0, _, x1, y1 = self.shape.bounds
        low = self.shape.intersection(sh.box(-11, -1, 0.24, 5.557))
        upper = self.shape.intersection(sh.box(0.24, 2.438, 9, 13))
        canopy = self.shape.intersection(sh.box(0.24, -1, 9, 2.438))
        rear = self.shape.difference(low.union(upper).union(canopy))
        prism(self, low, -1.993, 3.756, HEATH, "brick", roof=None)
        prism(self, upper, -1.993, self.eave, HEATH, "brick", roof=None)
        prism(self, canopy, -1.993, 3.267, HEATH, "brick", roof=SLATE)
        prism(self, rear, -1.865, 2.773, HEATH, "brick", roof=SLATE)
        self.hip((x0 + 0.24) * 0.5, 2.737, 0.24 - x0 + 0.285, 5.846, 3.767, 5.641)
        self.hip(
            (x1 + 0.24) * 0.5,
            (y1 + 2.438) * 0.5,
            x1 - 0.24 + 0.291,
            y1 - 2.185,
            self.eave,
            7.833,
        )
        self.box(-5.295, 2.367, 4.347, 0.816, 0.837, 2.941, CLAY, "brick")
        self.box(-5.295, 2.367, 7.207, 0.905, 0.92, 0.146, ASH)
        for x in [-5.883, -2.066]:
            self.light(x, 0.068, 0.734, 1.647, 1.826, 2)
        for x in [2.19, 5.766]:
            self.light(x, -2.379, 3.946, 1.26, 1.504, 2)
            self.light(x, 0.072, 0.548, 2.109, 1.804, 2)
        self.entry(3.987, 0, 1.576, 0.184, False)
        logo(
            self,
            "PREMIER",
            3.941,
            0.242,
            2.878,
            7.443,
            0.589,
            (231, 183, 62),
            (80, 49, 103),
        )

    def news_and_flats(self):
        # The projecting gable pairs survive on both properties in the 2024
        # returns. Their spacing changes between the two plots. The cafe at
        # 53 lay further north and is outside both of these outlines.
        shop = self.n == 55
        z = self.base
        pairs = ((-1.75, 7.02), (2.03, 7.06)) if shop else ((-2.27, 7.74), (2.87, 7.74))
        paint = (166, 154, 133)
        for x, ridge in pairs:
            depth = 0.567 if shop else 0.509
            eave = self.eave + (0.004 if shop else (0.075 + 0.016 * x)) * self.pitch
            width = 2.389 if shop else 2.411
            bottom = z + 3.103
            self.box(
                x, -depth * 0.46, bottom, width, depth, eave - bottom, IVORY, "paint"
            )
            self.gable(
                x,
                width + 0.273,
                eave,
                ridge - eave,
                depth + 0.079,
                (122, 75, 58) if shop else paint,
            )
            # Pale vertical and diagonals divide the infill over the windows.
            for side in (-1, 1):
                w = 0.527 * side
                self.poly(
                    [
                        (x + 0.074 * side, -depth - 0.129, eave + 0.015),
                        (x + w, -depth - 0.129, eave + 0.435),
                        (x + w - 0.101 * side, -depth - 0.129, eave + 0.431),
                        (x - 0.021 * side, -depth - 0.129, eave + 0.019),
                    ][::side],
                    WHITE,
                    "paint",
                )
            self.box(
                x,
                -depth - 0.128,
                eave,
                0.087,
                0.059,
                ridge - eave - 0.118,
                WHITE,
                "paint",
            )
            self.light(x, depth, bottom + 0.154, width - 0.201, eave - bottom - 0.429)
            for side in (-1, 1):
                self.box(
                    x + side * (width * 0.5 - 0.065),
                    -depth - 0.096,
                    bottom,
                    0.084,
                    0.114,
                    eave - bottom - 0.037,
                    DARK if shop else WHITE,
                    "paint",
                )
            self.box(
                x,
                -depth + 0.157,
                bottom - 0.067,
                width + 0.112,
                depth * 0.891,
                0.103,
                DARK if shop else IVORY,
                "paint",
            )
        self.pole(
            0.081 if shop else 0.125, -0.078, 0.049, -0.211, self.eave - 0.036, DARK, 8
        )
        self.chimney(0.037)
        if shop:
            self.box(
                0, -0.067, z - 0.572, self.span - 0.036, 0.172, 3.418, IVORY, "paint"
            )
            for x in (-2.208, 2.513):
                self.light(x, 0.239, z + 0.491, 2.882, 1.712, 2)
                self.box(
                    x, -0.213, z - 0.454, 2.929, 0.296, 0.786, (65, 75, 68), "paint"
                )
            self.entry(0.211, -0.156, 1.363, z, False)
            for x in (-4.176, -0.546, 0.947, 4.193):
                self.box(
                    x, -0.208, z - 0.567, 0.149, 0.304, 3.113, (61, 60, 55), "paint"
                )
            # Dated warm-coloured fascia and projecting newsagent panel.
            self.box(
                0,
                -0.293,
                z + 2.331,
                self.span - 0.071,
                0.664,
                0.652,
                (185, 66, 37),
                "paint",
            )
            for h in (2.321, 2.94):
                self.box(
                    0,
                    -0.634,
                    z + h,
                    self.span - 0.052,
                    0.074,
                    0.062,
                    (228, 184, 85),
                    "paint",
                )
            logo(self, "VICTORIA NEWS", 0, 0.641, z + 2.671, 7.616, 0.537, IVORY, None)
            self.box(-3.896, -0.782, z + 2.806, 0.089, 1.503, 0.728, IVORY, "paint")
            self.box(-3.896, -0.823, z + 3.518, 0.121, 1.643, 0.061, DARK, "paint")
            for side in (-1, 1):
                self.angles.append((side * math.pi / 2, -3.896, -0.948))
                logo(
                    self, "NEWS", 0, 0.053, z + 3.067, 1.028, 0.413, (161, 46, 41), None
                )
                self.angles.pop()
            for i, col in enumerate(((43, 84, 168), (218, 173, 77), (157, 62, 48))):
                self.box(
                    -1.239,
                    -0.374,
                    z + 0.689 + 0.397 * i,
                    0.633,
                    0.037,
                    0.381,
                    col,
                    "paint",
                )
                self.box(
                    -1.239,
                    -0.405,
                    z + 0.917 + 0.397 * i,
                    0.517,
                    0.017,
                    0.074,
                    IVORY,
                    "paint",
                )
        else:
            # The 2010 view predates residential conversion. Keep the
            # shop proportions and header without reinstating a trading sign.
            self.box(
                0,
                -0.046,
                z - 0.489,
                self.span - 0.061,
                0.166,
                3.447,
                (206, 199, 183),
                "paint",
            )
            for side in (-1, 1):
                self.entry(0.736 * side, -0.173, 1.109, z, False)
                self.light(2.726 * side, 0.209, z + 0.668, 2.315, 1.629)
                self.box(
                    2.728 * side, -0.183, z - 0.229, 2.462, 0.203, 0.686, HEATH, "brick"
                )
            self.box(
                0, -0.257, z + 2.476, self.span - 0.052, 0.549, 0.442, IVORY, "paint"
            )
            self.box(
                0, -0.562, z + 2.886, self.span - 0.029, 0.131, 0.076, STEEL, "paint"
            )
            self.box(
                0, -0.301, z + 2.394, self.span - 0.029, 0.549, 0.071, paint, "paint"
            )

    def battery_shop(self):
        # Pearsons December 2025 lot 8 photographs the whole pair. There is
        # one entrance on the left property. To the right of the downpipe
        # a short shutter rises from a plinth under a former arch.
        north = self.n == 71
        x = -0.351 if north else 0.621
        z = 9.706 - self.z
        span = self.span
        ink = (50, 48, 48)
        wine = (161, 39, 66)
        ivory = (221, 219, 208)
        screen = (116, 126, 125)
        cap = (197, 194, 182)
        self.box(
            0,
            -0.041,
            z - 0.734,
            span - 0.007,
            0.109,
            self.eave - z + 0.628,
            ivory,
            "paint",
        )
        self.box(0, -0.092, z - 0.323, span - 0.013, 0.135, 0.441, cap, "paint")
        h = self.eave
        self.shop_oriel(x, h, 16.633 - self.z, z)

        def shutter(c, w, low, top, paint=wine):
            self.box(
                c,
                -0.186,
                z + low - 0.087,
                w + 0.172,
                0.218,
                top - low + 0.191,
                paint,
                "paint",
            )
            self.box(c, -0.302, z + low, w, 0.056, top - low, screen, "paint")
            for a in np.arange(low + 0.051, top - 0.022, 0.081):
                self.box(c, -0.336, z + a, w, 0.03, 0.018, (91, 103, 103), "paint")

        shutter(x, 2.035, 0.572, 2.338)
        self.box(x, -0.429, z + 2.296, 2.13, 0.412, 0.132, wine, "paint")
        self.box(x, -0.364, z + 2.428, 2.171, 0.52, 0.324, (193, 192, 176), "paint")
        logo(self, "BATTERIES & SPARES", x, 0.631, z + 2.593, 2.153, 0.283, ink, None)
        if north:
            c = 1.516
            self.base = z + 0.301
            self.arch(c, -0.104, ivory)
            shutter(c, 0.762, -0.105, 2.17, ivory)
            self.box(c, -0.374, z + 2.411, 0.189, 0.113, 0.292, cap, "paint")
            self.pole(2.178, -0.189, 0.054, z - 0.419, h - 0.093, ink, 8)
            self.chimney(-1.888)
        else:
            c = -1.562
            self.base = z + 0.283
            self.arch(c, -0.114, ivory)
            shutter(c, 0.937, 0.579, 2.299)
            self.box(c, -0.291, z + 2.272, 1.061, 0.432, 0.251, wine, "paint")
            self.pole(-0.809, -0.153, 0.055, z - 0.409, h - 0.073, ink, 8)
        self.pole(
            (-0.5 if north else 0.5) * (span - 0.252),
            -0.131,
            0.051,
            z - 0.276,
            h - 0.064,
            ink,
            8,
        )

    def shop_oriel(self, x, h, top, z):
        ivory = (221, 219, 208)
        cap = (197, 194, 182)
        # Ribbed board aprons and broad four-pane white surrounds.
        self.box(x, -0.299, z + 2.787, 2.177, 0.684, h - z - 2.769, ivory, "paint")
        self.gable(x, 2.424, h, top - h, 0.691, ivory)
        for y in np.arange(z + 2.824, z + 3.52, 0.107):
            self.box(x, -0.646, y, 2.144, 0.027, 0.017, cap, "paint")
        for y in np.arange(0.099, 1.15, 0.121):
            self.box(
                x,
                -0.703,
                h + y,
                2.261 * (1 - y / (top - h)),
                0.038,
                0.021,
                cap,
                "paint",
            )
        self.box(x, -0.613, z + 3.577, 2.283, 0.214, 0.08, WHITE, "paint")
        from port_harbour import opening

        opening(self, x, 0.671, z + 3.771, 1.938, h - z - 4.011, 2, 1, WHITE)
        self.box(
            x,
            -0.821,
            z + 3.764 + (h - z - 4.011) * 0.5,
            1.977,
            0.055,
            0.111,
            WHITE,
            "paint",
        )
        for side in (-1, 1):
            self.box(
                x + side * 1.029,
                -0.76,
                z + 3.636,
                0.092,
                0.08,
                h - z - 3.692,
                WHITE,
                "paint",
            )

    def shop_neighbour(self):
        # Each adjoining brick plot is independently pinned by the
        # photograph of the shared white shop.
        left = self.n == 69
        x = 0.728 if left else -0.205
        door = -1.431 if left else 1.213
        h = self.eave + (0.001 if left else 0.317) * self.pitch
        z = self.base
        self.entry(door, 0, 1.067, z, False)
        self.arch(door, 0, IVORY)
        if not left:
            self.box(door, -0.222, z + 2.475, 0.173, 0.121, 0.231, STEEL, "paint")
        self.light(
            x if left else -0.492, 0.074, z + 0.765, 1.639 if left else 1.559, 1.558
        )
        if not left:
            self.box(-0.492, -0.056, z - 0.463, 1.812, 0.175, 1.079, IVORY, "paint")
            self.box(-0.492, -0.124, z + 0.511, 1.849, 0.167, 0.104, ASH, "stone")
        self.shop_oriel(
            x, h, 16.748 - self.z if left else 16.533 - self.z, 9.706 - self.z
        )
        self.pole(
            (0.5 if left else -0.5) * (self.span - 0.186),
            -0.137,
            0.054,
            z - 0.468,
            h - 0.047,
            DARK,
            8,
        )
        if not left:
            self.chimney(self.span * 0.5 - 0.457)

    def rear_flat(self):
        # The drop behind 69 opens up a lower white-painted entrance with
        # two glazed doors and narrower sash windows in brickwork above.
        from port_harbour import opening

        prism(
            self,
            self.shape,
            -1.979,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        self.box(0, -0.054, self.eave - 0.131, self.width, 0.156, 0.147, DARK, "paint")
        a, b = self.q[1:3]
        self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
        self.box(
            0,
            -0.034,
            -1.885,
            np.linalg.norm(b - a) - 0.022,
            0.123,
            3.121,
            IVORY,
            "paint",
        )
        opening(self, -1.076, 0.146, -0.411, 0.758, 1.022, 1, 2, WHITE)
        for x in (0.239, 1.142):
            self.box(x, -0.131, -1.363, 0.859, 0.118, 2.179, WHITE, "paint")
            opening(self, x, 0.2, -0.161, 0.526, 0.868, 1, 1, FRAME)
        for y in (1.764, 4.225):
            opening(self, -1.077, 0.074, y, 0.816, 1.586, 1, 2, IVORY)
        self.pole(-2.151, -0.101, 0.057, -1.69, self.eave - 0.121, DARK, 7)
        self.angles.pop()

    def garden_strip(self, x, y, w, height):
        # Clipped hedge above the masonry strip. Vary the top and colour
        # between shrubs while leaving the approach to the door clear.
        count = max(2, int(w / 0.353))
        for i in range(count):
            a = x - w * 0.5 + (i + 0.5) * w / count
            ground = self.surface(a, y)
            h = height + 0.056 * math.sin(i + 1.83)
            colour = [(69, 91, 37), (83, 104, 48), (71, 89, 41)][i % 3]
            self.box(
                a,
                y,
                ground - 0.136,
                w / count + 0.012,
                0.474,
                h + 0.054,
                colour,
                "paint",
            )
            self.box(
                a,
                y,
                ground + h - 0.084,
                w / count - 0.018,
                0.369,
                0.126,
                colour,
                "paint",
            )

    def tiled_pair(self):
        # Nos. 121 and 123 share the smaller gable at the party line.
        # Build each half against its own surveyed edge and shared ODN.
        right = self.n == 123
        s = 1 if right else -1
        corner = -s * self.span * 0.5
        x = corner + s * 1.412
        eave = 9.766 - self.z
        door = corner + s * 1.756
        self.entry(door, 0, 1.021, self.base, False)
        half = corner + s * 0.547
        self.box(
            half,
            -1.364,
            self.base - 0.395,
            0.302,
            0.326,
            eave - self.base + 0.427,
            HEATH,
            "brick",
        )
        self.box(
            corner + s * 2.632,
            -0.615,
            self.base - 0.423,
            0.193,
            1.223,
            eave - self.base + 0.436,
            HEATH,
            "brick",
        )
        # Eaves course, tiled shed and paired barge boards.
        cap = (126, 74, 48)
        self.poly(
            [
                (corner, -1.48, eave),
                (corner + s * 2.81, -1.48, eave),
                (corner + s * 2.81, 0.03, eave + 0.895),
                (corner, 0.03, eave + 0.895),
            ][::s],
            cap,
            "tile",
        )
        for row in range(1, 8):
            self.box(
                x,
                -1.48 + 0.185 * row,
                eave + 0.111 * row,
                2.771,
                0.078,
                0.041,
                (86, 49, 39),
                "tile",
            )
        self.box(x, -1.474, eave - 0.096, 2.801, 0.143, 0.126, DARK, "paint")
        self.poly(
            [
                (corner, -1.669, eave + 0.069),
                (corner + s * 1.139, -1.669, eave + 0.069),
                (corner, -1.669, eave + 0.659),
            ][::s],
            HEATH,
            "brick",
        )
        self.poly(
            [
                (corner, -1.71, eave + 0.703),
                (corner + s * 1.178, -1.71, eave + 0.069),
                (corner + s * 1.178, -1.71, eave - 0.072),
                (corner, -1.71, eave + 0.563),
            ][::s],
            WHITE,
            "paint",
        )
        self.poly(
            [
                (corner, -1.694, eave + 0.732),
                (corner + s * 1.204, -1.694, eave + 0.113),
                (corner + s * 1.204, -0.115, eave + 0.113),
                (corner, -0.115, eave + 0.732),
            ][::s],
            cap,
            "tile",
        )
        self.light(corner + s * 3.486, 0.106, self.base + 0.885, 1.279, 1.026, 2)
        top = 12.766 - self.z
        centre = corner + s * 2.641
        self.box(centre, -0.102, top - 1.516, 2.026, 0.244, 1.523, self.wall, "brick")
        self.gable(centre, 2.293, top, 0.811, 0.497, self.wall, WHITE)
        self.light(centre, 0.266, top - 1.368, 1.811, 1.203, 3)
        self.box(
            0,
            -0.031,
            10.854 - self.z,
            self.span - 0.067,
            0.111,
            0.091,
            (171, 136, 94),
            "brick",
        )
        if right:
            self.box(
                0.385, -0.195, self.base + 0.372, 0.361, 0.285, 0.572, IVORY, "paint"
            )
            self.box(
                -1.872,
                -1.928,
                self.base - 0.123,
                0.529,
                0.531,
                0.956,
                (40, 84, 50),
                "paint",
            )
            self.box(
                -1.872,
                -1.928,
                self.base + 0.784,
                0.567,
                0.596,
                0.104,
                (35, 65, 75),
                "paint",
            )
            self.pole(
                2.328, -0.081, 0.043, self.base - 0.265, self.eave + 0.063, DARK, 8
            )

    def estate_return(self):
        z, n, w = self.base, self.n, self.span
        if n == 219:
            # The left house in the pair has two separate sashes,
            # substantial masonry between them, and a central stack.
            self.box(0.587, -0.482, z - 0.693, 2.613, 1.048, 3.024, HEATH, "brick")
            for x in (-0.053, 1.224):
                opening(self, x, 1.066, z + 0.284, 0.769, 1.731, 1, 2, FRAME)
                self.box(x, -1.078, z + 2.065, 1.018, 0.177, 0.181, WHITE, "paint")
            self.angles.append((math.pi * 0.5, 1.898, -0.489))
            opening(self, 0, 0.068, z + 0.314, 0.66, 1.707, 1, 2, FRAME)
            self.angles.pop()
            self.hip(0.572, -0.556, 2.929, 1.383, z + 2.298, z + 2.814)
            opening(self, 0.614, 0.086, z + 3.182, 0.844, 1.519, 1, 2, FRAME)
            self.box(0.614, -0.162, z + 4.407, 0.926, 0.138, 0.081, FRAME, "paint")
            self.chimney(w / 2 - 0.34)
            self.boundary(0.606, 3.373, (128, 98, 81))
            # The photograph only shows the outer passage. Keep the
            # service entry on the side and clear of the public frontage.
            self.angles.append((-math.pi * 0.5, -2.366, 2.199))
            self.entry(0, 0, 1.06, z, False)
            self.angles.pop()
            return
        if n == 99:
            self.entry(-1.787, 0, 1.047, z, False)
            for x in (0.143, 1.674):
                for rise in (0.708, 3.418):
                    opening(self, x, 0.081, z + rise, 0.941, 1.462, 1, 2, FRAME)
                    self.box(
                        x, -0.11, z + rise + 1.571, 1.167, 0.172, 0.135, HEATH, "brick"
                    )
            return
        # Former council terrace. Door, window and porch positions are
        # specific to the photographed plot. Several adjoining caps run
        # across party lines, but each model stops at its own edge.
        self.box(0, -0.049, z + 2.725, w - 0.025, 0.125, 0.105, DARK, "paint")
        if n == 205:
            self.frame = (102, 47, 53)
            self.door = self.frame
            for x in (-0.119, 0.764, 1.646):
                self.light(x, 0.097, z + 3.397, 0.616, 1.168, 1)
            self.box(0.749, -0.241, z - 0.543, 2.773, 0.559, 2.714, IVORY, "paint")
            self.light(0.749, 0.557, z + 0.806, 2.373, 1.173, 3)
            self.entry(-1.385, 0, 1.109, z, False)
            self.box(0, -0.463, z + 2.167, w - 0.022, 0.996, 0.141, IVORY, "paint")
            self.box(0, -0.907, z + 2.179, w - 0.022, 0.102, 0.068, self.frame, "paint")
            self.boundary(0.829, 2.94, HEATH)
        elif n == 201:
            pale = (158, 186, 196)
            self.light(-0.703, 0.097, z + 3.357, 2.307, 1.172, 4)
            self.box(0.201, -0.264, z - 0.471, 4.595, 0.632, 2.814, WHITE, "paint")
            self.box(
                -0.735, -0.337, z - 0.473, 2.765, 0.667, 1.171, (149, 134, 107), "brick"
            )
            self.light(-0.735, 0.667, z + 0.765, 2.49, 1.321, 4)
            self.box(1.567, -0.427, z - 0.077, 1.786, 0.906, 2.312, pale, "paint")
            self.door = pale
            self.entry(1.567, -0.883, 1.567, z, False)
            self.pent(0.188, 4.708, z + 2.182, 1.093)
            self.box(0.188, -1.088, z + 2.107, 4.723, 0.132, 0.13, pale, "paint")
            for i, x in enumerate((-1.692, -1.131, -0.51, 0.084)):
                self.box(x, -1.098, z - 0.113, 0.32, 0.342, 0.393, CLAY, "brick")
                self.box(
                    x,
                    -1.098,
                    z + 0.247,
                    0.399,
                    0.373,
                    0.206,
                    (81, 104, 58) if i != 1 else (143, 65, 71),
                    "paint",
                )
        elif n == 197:
            self.light(-0.579, 0.082, z + 3.524, 2.129, 1.024, 2)
            self.box(-0.564, -0.292, z - 0.483, 2.653, 0.687, 2.784, self.wall, "paint")
            self.light(-0.564, 0.668, z + 0.745, 2.344, 1.274, 2)
            self.box(0.195, -0.427, z + 2.193, w - 0.415, 1.028, 0.147, WHITE, "paint")
            self.box(0.195, -0.427, z + 2.325, w - 0.395, 1.049, 0.056, SLATE, "tile")
            self.entry(1.584, -0.063, 1.077, z, False)
            self.chimney(-w * 0.5 + 0.361)
        elif n == 185:
            self.light(-0.839, 0.083, z + 3.337, 1.817, 1.236, 3)
            self.box(-0.86, -0.287, z - 0.436, 2.285, 0.731, 2.73, WHITE, "paint")
            self.light(-0.86, 0.683, z + 0.795, 1.993, 1.257, 3)
            self.entry(1.29, 0, 1.024, z, False)
            self.box(0.093, -0.406, z + 2.178, w - 0.205, 0.987, 0.184, WHITE, "paint")
            self.pent(0.105, w - 0.216, z + 2.305, 1.014)
            for dx in (-0.813, 0.813):
                self.box(
                    1.283 + dx, -0.648, z + 1.924, 0.084, 0.091, 0.369, IVORY, "paint"
                )
        elif n in (163, 171):
            x = 0.757
            d = -1.411
            self.light(x, 0.075, z + 3.309, 1.685, 1.191, 3)
            self.light(x, 0.085, z + 0.836, 1.922, 1.312, 3)
            self.box(x, -0.189, z + 1.262, 1.935, 0.051, 0.036, FRAME, "paint")
            self.box(x, -0.117, z + 2.198, 2.197, 0.182, 0.191, WHITE, "paint")
            self.box(d, -0.413, z - 0.471, 1.516, 0.917, 2.866, HEATH, "brick")
            self.door = WHITE if n == 163 else (99, 60, 41)
            self.entry(d, -0.879, 1.113, z, False)
            self.pent(d, 1.589, z + 2.214, 1.159)
            if n == 163:
                self.box(
                    d, -1.108, z + 1.383, 0.62, 0.053, 0.821, (78, 88, 88), "glass"
                )
                for u in (-0.162, 0.162):
                    self.box(
                        d + u, -1.148, z + 1.386, 0.034, 0.057, 0.821, WHITE, "paint"
                    )
                self.box(d, -1.148, z + 1.763, 0.622, 0.057, 0.032, WHITE, "paint")
                for i, x in enumerate((-0.232, 0.514)):
                    y = -2.123 + 0.126 * i
                    self.box(
                        x, y, z - 0.173, 0.589, 0.554, 1.068, (54, 103, 56), "paint"
                    )
                    self.box(
                        x,
                        y,
                        z + 0.843,
                        0.651,
                        0.633,
                        0.118,
                        (63, 87, 101) if i else (27, 40, 39),
                        "paint",
                    )
                self.box(
                    0.94,
                    -2.988,
                    z - 0.638,
                    0.281,
                    0.294,
                    1.675,
                    (145, 131, 116),
                    "stone",
                )
                self.box(0.94, -2.988, z + 1.026, 0.373, 0.37, 0.112, IVORY, "stone")
            else:
                self.boundary(0.791, 2.626, HEATH)
                self.garden_strip(0.779, -2.553, 2.633, 1.393)
        elif n in (141, 165):
            x, d = (0.701, -1.329) if n == 165 else (-0.818, 1.458)
            self.light(x, 0.083, z + 3.295, 1.797, 1.212, 3)
            self.box(x, -0.217, z - 0.49, 2.438, 0.501, 2.719, WHITE, "paint")
            self.light(x, 0.502, z + 0.811, 2.11, 1.269, 3)
            self.box(0.016, -0.311, z + 2.16, w - 0.064, 0.731, 0.187, WHITE, "paint")
            self.entry(d, 0, 1.028, z, False)
            self.boundary(x, 2.611, HEATH, "rail")
            if n == 141:
                self.garden_strip(-1.711, -2.436, 0.922, 1.633)
                self.box(-0.578, -3.079, z + 0.647, 1.669, 0.089, 0.596, IVORY, "paint")
                logo(
                    self,
                    "VICTORIA ROAD",
                    -0.578,
                    3.151,
                    z + 1.017,
                    1.642,
                    0.313,
                    CHARCOAL,
                    None,
                )
                logo(
                    self,
                    "CITY OF SOUTHAMPTON",
                    -0.578,
                    3.15,
                    z + 0.787,
                    1.551,
                    0.114,
                    CLAY,
                    None,
                )
                for dx in (-0.637, 0.637):
                    self.box(
                        -0.578 + dx,
                        -3.032,
                        z - 0.534,
                        0.074,
                        0.082,
                        1.573,
                        ASH,
                        "paint",
                    )
            else:
                self.garden_strip(1.477, -2.349, 1.223, 1.516)
                self.chimney(-w / 2 + 0.377)
        if n in (201, 205):
            x = w / 2 - 0.145
            self.box(x, -1.755, z - 0.743, 0.189, 3.158, 1.223, HEATH, "brick")
            self.box(x, -1.755, z + 0.469, 0.226, 3.221, 0.088, ASH, "stone")

    def kitchen_return(self):
        # The second garden shot at No 99 looks over the grass towards
        # the kitchen on the left. The 2024 strip drops ~1.3 m along it.
        front = self.shape.intersection(sh.box(-4, -2, 4, 8.597))
        back = self.shape.intersection(sh.box(0.135, 8.597, 4, 14.1))
        prism(
            self,
            front,
            -1.93,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        prism(self, back, -1.908, 4.015, (134, 88, 62), "brick", 1, 8.597, 0.278, SLATE)
        self.box(-0.081, 8.662, 5.702, 5.409, 0.173, 0.124, CHARCOAL, "paint")
        self.box(2.38, 8.228, 3.119, 0.492, 0.692, 4.122, (142, 84, 52), "brick")
        self.box(2.38, 8.228, 7.166, 0.571, 0.728, 0.144, HEATH, "brick")
        self.angles.append((math.pi, 0, 8.607))
        for dx in (-0.083, 1.676):
            opening(self, dx, 0.064, 3.621, 0.836, 1.194, 1, 2, WHITE)
        opening(self, 0.126, 0.074, 0.962, 0.839, 1.124, 1, 2, WHITE)
        self.entry(1.693, 0, 1.00, 0.09, False)
        self.angles.pop()
        self.angles.append((-math.pi * 0.5, 0.141, 11.464))
        opening(self, -0.195, 0.077, 0.996, 1.119, 1.129, 1, 2, IVORY)
        self.angles.pop()
        for x, y, h in ((2.157, 13.997, 2.646), (0.035, 11.142, 3.009)):
            self.box(x, y, -0.687, 0.088, 0.092, h + 0.695, CHARCOAL, "paint")
        for a, b in pairwise(np.linspace(9.619, 18.026, 24)):
            self.poly(
                [
                    (x, y, self.surface(x, y) + 0.074)
                    for x, y in ((-1.192, a), (-0.551, a), (-0.551, b), (-1.192, b))
                ],
                (166, 122, 93),
                "stone",
            )

    def generate(self):
        if self.style == "ship":
            self.former_inn()
            return
        if self.style in ("mansard", "flatrow"):
            prism(self, self.shape, -1.726, self.high, CLAY, "brick", roof=SLATE)
            a, b = max(pairwise(self.q), key=lambda ab: ab[0][0] - ab[1][0])
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            for j in range(3):
                for side in (-1, 1):
                    self.modern_window(
                        side * 0.916, 0.086, 0.736 + j * 2.592, 1.167, 1.46
                    )
            self.angles.pop()
        elif self.n == 99:
            self.kitchen_return()
        elif self.n == 69:
            self.rear_flat()
        else:
            self.envelope()
        if self.style in ("endshop", "barber"):
            self.corner_shop()
            return
        self.face_axis()
        if self.style in ("mansard", "flatrow", "pitched"):
            self.quayside()
        elif self.n in (121, 123):
            self.tiled_pair()
        elif self.n in (219, 205, 201, 197, 185, 171, 165, 163, 141, 99):
            self.estate_return()
        elif self.n in (69, 75):
            self.shop_neighbour()
        elif self.n in (71, 73):
            self.battery_shop()
        elif self.style == "oriel":
            self.oriel()
        elif self.style == "estate":
            self.estate()
        elif self.style == "shop":
            self.news_and_flats()
        else:
            self.conventional()
        self.angles.pop()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
