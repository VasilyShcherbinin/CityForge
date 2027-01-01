"""Northam industrial yards adjoining the Millbank Street warehouse."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import DARK, IVORY, SLATE
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/bakers.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


NAVY = (29, 46, 69)
BLUE = (42, 73, 116)
CLAD = (190, 192, 190)
BRICK = (141, 99, 77)
SEAM = (92, 103, 113)


class Plot(Terrace):
    def workshop(
        self, shape, peak, ridge, grade, front, n, lo, hi, span, trim, sheet, colour
    ):
        # Use the actual tapered plan. Metal roofs follow the surveyed ridges.
        # Glazing and the translucent lighting panels stay above both pitches.
        prism(self, shape, -1.641, peak, colour, "paint", 0, ridge, grade, roof=None)

        def z(x):
            return peak - abs(x - ridge) * grade

        left, right = front
        for sign in (-1, 1):
            clip = sh.box(-50, -2, ridge, 58) if sign < 0 else sh.box(ridge, -2, 50, 58)
            for tri in sh.get_parts(
                sh.constrained_delaunay_triangles(shape.intersection(clip))
            ):
                self.poly(
                    [
                        (x, y, z(x))
                        for x, y in sh.orient_polygons(tri).exterior.coords[:-1]
                    ],
                    sheet,
                    "paint",
                )
            x = left if sign < 0 else right
            a, b = sorted([x, ridge])
            self.poly(
                [
                    (a, -0.05, z(a) - 0.138),
                    (b, -0.05, z(b) - 0.138),
                    (b, -0.05, z(b) + 0.036),
                    (a, -0.05, z(a) + 0.036),
                ],
                trim,
                "paint",
            )
            for y in np.linspace(lo, hi, n):
                c = ridge + sign * span
                for w, d, h, col in (
                    (span * 0.584, 0.562, 0.028, (134, 140, 141)),
                    (span * 0.554, 0.473, 0.042, (116, 133, 135)),
                ):
                    self.poly(
                        [
                            (x, y0, z(x) + h)
                            for x, y0 in (
                                (c - w, y - d),
                                (c + w, y - d),
                                (c + w, y + d),
                                (c - w, y + d),
                            )
                        ],
                        col,
                        "paint" if h < 0.04 else "glass",
                    )
        for x in front:
            if x == left and x == 0.283:
                continue
            self.box(x, -0.034, -0.643, 0.146, 0.14, z(x) + 0.627, trim, "paint")

    def halls(self):
        red = (154, 61, 55)
        for x0, x1, h, r, s in (
            (-18.699, 0.283, 9.197, -8.795, 0.502),
            (0.283, 18.699, 9.173, 9.432, 0.496),
        ):
            clip = sh.box(-30, -1, x1, 56) if x0 < 0 else sh.box(x0, -1, 30, 56)
            self.workshop(
                self.shape.intersection(clip),
                h,
                r,
                s,
                (x0, x1),
                8,
                4.142,
                43.273,
                4.242,
                red,
                (204, 204, 198),
                (189, 190, 185),
            )
            self.box(r, -0.091, 6.613, 0.904, 0.139, 0.331, SEAM, "paint")
            for x in np.linspace(x0 + 0.59, x1 - 0.59, 24):
                top = h - abs(x - r) * s
                self.box(
                    x,
                    -0.023,
                    -0.349,
                    0.021,
                    0.063,
                    top + 0.217,
                    (149, 150, 147),
                    "paint",
                )
            for x in (x0 + 0.253, x1 - 0.293):
                self.box(x, -0.128, -0.603, 0.104, 0.138, 4.626, SEAM, "paint")
        # The two service openings are on the side facing the loading yard.
        for j in (3, 4):
            span = self.run(j)
            self.box(0, -0.053, 3.994, span, 0.163, 0.122, red, "paint")
            for x in [-9.281, 5.83] if j == 3 else []:
                self.box(x, -0.069, -0.688, 4.631, 0.164, 4.611, (64, 66, 67), "paint")
                self.box(x, -0.156, 3.781, 4.754, 0.145, 0.143, red, "paint")
            self.angles.pop()

    def sheds(self):
        long = self.number == "4570"
        tall = self.number == "4715"
        trim = (128, 71, 58) if long else (43, 64, 78)
        sheet = (130, 136, 132) if long else (201, 201, 196)
        self.workshop(
            self.shape,
            self.high,
            self.peak,
            self.pitch,
            (-self.width / 2, self.width / 2),
            9 if long else 3 if tall else 6,
            1.89 if not long else 3.71,
            self.q[:, 1].max() - 1.793,
            3.323 if long else 2.328,
            trim,
            sheet,
            (138, 127, 114) if long else (183, 183, 171),
        )
        if long:
            self.box(0, -0.057, 4.166, 12.897, 0.136, 0.133, trim, "paint")
            self.run(0)
            self.box(0, -0.036, 4.008, 37.018, 0.179, 0.102, SEAM, "paint")
            self.angles.pop()
        elif tall:
            # Keep the sign below the sloping rake and clear of its trim.
            center, span = 0.843, 3.182
            edge = abs(center - self.peak) + span * 0.5
            top = min(6.211, self.high - edge * self.pitch - 0.211)
            self.box(center, -0.067, top - 0.535, span, 0.148, 0.535, NAVY, "paint")
            self.box(
                center + 0.072, -0.133, top - 0.381, 2.663, 0.049, 0.159, IVORY, "paint"
            )
            self.box(0.094, 7.13, self.high - 0.321, 0.641, 0.719, 0.563, SEAM, "paint")
            self.box(
                0.094, 7.13, self.high + 0.173, 0.749, 0.834, 0.162, SLATE, "paint"
            )
        else:
            self.box(0, -0.038, -1.269, 9.396, 0.122, 1.897, (118, 121, 119), "stone")
            for x in (-3.472, 1.336):
                self.box(
                    x,
                    -0.079,
                    2.409,
                    2.293 if x < 0 else 4.28,
                    0.164,
                    0.147,
                    DARK,
                    "paint",
                )
            for x in (-4.254, -0.073, 4.254):
                self.box(
                    x,
                    -0.04,
                    -0.751,
                    0.103,
                    0.122,
                    self.high - abs(x - self.peak) * self.pitch + 0.583,
                    SEAM,
                    "paint",
                )

    def office(self):
        upper = sh.Polygon(
            [(-3.32, -1), (16, -1), (16, 18), (0.34, 18), (0.34, 5.785), (-3.32, 5.785)]
        )
        for piece, h, col in (
            (self.shape.intersection(upper), 6.513, (125, 69, 51)),
            (self.shape.difference(upper), 5.606, (141, 143, 140)),
        ):
            prism(self, piece, -1.416, 3.526, (168, 168, 155), "brick", roof=None)
            prism(self, piece, 3.526, h, col, "brick", roof=SLATE)
        for x in (-9.172, -6.491, -3.358, -0.72, 2.174, 5.712, 9.04):
            self.box(x, -0.053, -0.774, 0.222, 0.159, 4.39, (136, 140, 135), "brick")
        for x, w, n in ((-1.486, 1.318, 3), (2.963, 1.247, 2), (7.481, 1.613, 3)):
            opening(self, x, 0.137, 4.423, w, 1.31, n, 1, IVORY)
        self.box(4.016, -0.096, 6.318, 14.697, 0.216, 0.198, IVORY, "paint")
        self.box(4.016, -0.114, 6.536, 14.731, 0.239, 0.11, DARK, "paint")
        self.box(-7.293, -0.092, 5.531, 8.061, 0.226, 0.158, DARK, "paint")
        self.run(7)
        for x in (-6.433, -2.389, 1.614, 5.714):
            opening(self, x, 0.105, 4.337, 1.827, 1.315, 3, 1, IVORY)
            if x != 1.614:
                opening(self, x, 0.102, 1.232, 1.822, 1.362, 3, 1, IVORY)
        self.door_leaf(1.614, self.base, NAVY)
        self.box(0, -0.084, 6.332, 17.473, 0.21, 0.186, IVORY, "paint")
        self.angles.pop()

    def generate(self):
        if self.number == "4634":
            self.office()
        elif self.number == "4336":
            self.halls()
        else:
            self.sheds()


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
