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
        else:
            self.envelope()
        if self.style in ("endshop", "barber"):
            self.corner_shop()
            return
        self.face_axis()
        if self.style in ("mansard", "flatrow", "pitched"):
            self.quayside()
        elif self.style == "oriel":
            self.oriel()
        elif self.style == "estate":
            self.estate()
        elif self.style == "shop":
            z = self.base
            if self.n == 55:
                for x in (-2.719, 2.719):
                    self.light(x, 0.061, z + 0.426, 2.619, 1.655, 3)
                logo(
                    self,
                    "VICTORIA NEWS",
                    0,
                    0.152,
                    z + 2.557,
                    self.span,
                    0.559,
                    IVORY,
                    COLOURS["blue"],
                )
                self.entry(0.212, 0, 1.291, z, False)
            else:
                for side in (-1, 1):
                    self.light(side * 2.554, 0.054, z + 0.774, 1.886, 1.343)
                    self.entry(side * 0.754, 0, 1.116, z, False)
            for x in (-3.133, -1.073, 1.073, 3.133):
                self.light(x, 0.053, z + 3.663, 1.202, 1.591)
        else:
            self.conventional()
        self.angles.pop()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
