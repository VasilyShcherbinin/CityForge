"""Former Northam Public Elementary School, 1889. Peel Street front."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import FRAME, IVORY, WHITE
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/northam_school.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


from old_holyrood import beam
from precinct_north import logo

BRICK = (142, 68, 50)
BLUE = (64, 58, 63)
REVEAL = (28, 57, 55)
STONE = (192, 179, 149)
SLATE = (62, 64, 71)
ACCENT = (196, 110, 76)
IRON = (39, 43, 45)


class Plot(Terrace):
    def mass(self):
        # The two smaller wings meet over a recessed classroom range. Section
        # boundaries and ridge positions are in metres along Peel Street.
        def wing(x0, x1, y0, y1, h, p=0, s=0, axis=0):
            face = sh.box(x0, y0, x1, y1).intersection(self.shape)
            prism(
                self, face, -1.237, h, BRICK, "brick", axis, p if s else None, s, SLATE
            )

        # Cross-gable to Kent Street. The taller of the two slopes wins at the valley.
        wing(-35, -22.313, -1, 25, 9.41, -26.075, 1.289)
        wing(-35, -26.175, 6.719, 14.294, 9.226, 10.506, 1.251, 1)
        wing(-22.313, -3.994, 1.466, self.cut, self.high, self.peak, self.pitch, 1)
        wing(-3.994, 3.522, -1, self.cut, 9.472, -0.201, 1.332)
        wing(3.522, 6.223, -1, 9.65, 2.665)
        wing(3.522, 6.223, 9.65, 35, 4.082, 5.121, 0.471)
        wing(6.223, 17, -1, 35, 8.922, 10.372, 1.219)
        wing(-22.313, 3.522, self.cut, 15.55, self.back, 12.52, 0.41, 1)
        wing(-22.313, -13.929, 15.55, 30, 9.777, -18.213, 1.298)
        wing(-13.929, 3.522, 15.55, 25, 3.784)
        for x in (-20.411, -14.631, -11.424, -5.72):
            # The first gable sits beyond the pair seen in the oblique photo.
            prism(
                self,
                sh.box(x - 1.461, 1.132, x + 1.461, 3.615),
                -0.817,
                6.628,
                BRICK,
                "brick",
                0,
                x,
                1.283,
                SLATE,
            )
            opening(self, x, -1.053, 1.261, 1.369, 3.672, 4, 9, FRAME)
            self.box(x, 1.019, 5.076, 1.606, 0.142, 0.144, STONE, "stone")
            for side in (-1, 1):
                self.box(
                    x + side * 1.292, 0.953, -0.856, 0.283, 0.485, 3.582, BRICK, "brick"
                )
                self.box(
                    x + side * 1.292, 0.953, 2.711, 0.336, 0.551, 0.124, STONE, "stone"
                )
                beam(
                    self,
                    (x + side * 1.468, 1.022, 4.748),
                    (x, 1.022, 6.65),
                    0.061,
                    STONE,
                    4,
                )
                beam(
                    self,
                    (x + side * 0.849, 1.045, 5.286),
                    (x, 1.045, 5.627),
                    0.064,
                    ACCENT,
                    4,
                )
        for x in (-17.443, -8.554):
            opening(self, x, -1.365, 1.166, 1.709, 2.37, 4, 6, FRAME)
            self.box(x, 1.374, 3.595, 2.134, 0.209, 0.178, STONE, "stone")
        self.box(-3.434, 5.308, 6.441, 0.639, 0.818, 4.797, BRICK, "brick")
        self.box(-3.434, 5.308, 10.865, 0.819, 0.997, 0.274, ACCENT, "brick")
        self.box(-3.434, 5.308, 11.241, 0.313, 0.321, 0.392, BLUE, "paint")
        self.box(-13.041, 0.459, -0.636, 18.525, 0.438, 1.355, BRICK, "brick")
        self.box(-13.041, 0.459, 0.71, 18.541, 0.472, 0.082, BLUE, "stone")
        for x in np.linspace(-22.201, -4.106, 119):
            self.box(x, 0.371, 0.749, 0.034, 0.041, 1.467, IRON, "paint")
        for z in (0.894, 2.064):
            self.box(-13.045, 0.365, z, 18.276, 0.067, 0.043, IRON, "paint")

    def lancet(self, x, w, h, white):
        bottom = 1.849
        cap = bottom + h
        edge = WHITE if white else REVEAL
        self.box(x, -0.086, bottom - 0.105, w + 0.213, 0.174, h + 0.169, edge, "paint")
        opening(self, x, 0.161, bottom, w, h, 4 if w > 1 else 2, 9, FRAME)
        for rise in (h * 0.333, h * 0.666):
            self.box(x, -0.305, bottom + rise, w + 0.15, 0.081, 0.062, edge, "paint")
        self.box(x, -0.209, bottom - 0.162, w + 0.269, 0.371, 0.104, STONE, "stone")
        self.poly(
            [
                (x - w / 2, -0.218, cap),
                (x + w / 2, -0.218, cap),
                (x, -0.218, cap + 0.471),
            ],
            (77, 95, 101),
            "glass",
        )
        self.box(x, -0.244, cap, 0.047, 0.084, 0.469, FRAME, "paint")
        for side in (-1, 1):
            for offset, r, c in (
                (0, 0.076, edge),
                (0.164, 0.084, ACCENT),
                (0.255, 0.034, STONE),
            ):
                beam(
                    self,
                    (
                        x + side * (w / 2 + 0.062 + offset * 0.455),
                        -0.224,
                        cap + offset - 0.074,
                    ),
                    (x, -0.224, cap + 0.49 + offset),
                    r,
                    c,
                    4,
                )

    def gable(self, x, h, w, slope, white=False):
        # Each lintel course must finish within the actual pitched face.
        # Measure its clear width at the top of the course. The gables
        # have different pitches, including the cross-wing on Kent Street.
        def reach(z):
            return min(w * 0.5, (h - z) / slope) - 0.062

        span = reach(5.829)

        self.box(x, -0.054, 0.378, w, 0.129, 0.131, STONE, "stone")
        self.box(x, -0.049, 1.625, w, 0.109, 0.147, BLUE, "brick")
        self.box(x, -0.05, 5.702, 2 * span, 0.112, 0.127, STONE, "brick")
        self.box(
            x, -0.056, h - 2.632, 2 * reach(h - 2.517), 0.114, 0.115, STONE, "brick"
        )
        self.box(
            x, -0.056, h - 1.602, 2 * reach(h - 1.449), 0.112, 0.153, STONE, "brick"
        )
        for j in range(-1, 2):
            self.lancet(
                x + 1.617 * j,
                0.793 if j else 1.682,
                h - 5.634 - int(bool(j)) * 0.133,
                white,
            )
            self.box(
                x + 0.347 * j, -0.074, h - 2.622, 0.155, 0.159, 0.957, BLUE, "paint"
            )
            for z in np.arange(h - 2.532, h - 1.625, 0.118):
                self.box(x + 0.347 * j, -0.173, z, 0.198, 0.074, 0.041, IRON, "paint")
        for side in (-1, 1):
            beam(
                self,
                (x + side * w * 0.501, -0.038, h - w * 0.501 * slope),
                (x, -0.038, h + 0.021),
                0.087,
                STONE,
                4,
            )
            self.box(
                x + side * (reach(4.568) - 0.196),
                -0.08,
                4.362,
                0.376,
                0.197,
                0.206,
                STONE,
                "stone",
            )
            self.box(
                x + side * (span - 0.117),
                -0.083,
                5.711,
                0.219,
                0.091,
                0.107,
                ACCENT,
                "brick",
            )

    def details(self):
        self.box(-23.427, -0.086, 1.428, 1.245, 0.151, 2.612, IVORY, "paint")
        for j, line in enumerate(("NORTHAM", "COMMUNITY", "CENTRE")):
            logo(self, line, -23.427, 0.19, 3.834 - 0.193 * j, 1.214, 0.204, IRON, None)
        for j in range(7):
            self.box(
                -23.427,
                -0.174,
                1.612 + 0.208 * j,
                0.627 if j % 2 else 0.909,
                0.043,
                0.034,
                BLUE,
                "paint",
            )
        x = 4.854
        self.box(x, -0.088, -0.752, 2.107, 0.188, 3.286, STONE, "stone")
        self.box(x, -0.189, -0.289, 1.821, 0.077, 2.352, (134, 41, 44), "paint")
        self.box(x, -0.241, -0.16, 0.07, 0.09, 2.292, IVORY, "paint")
        opening(self, x, 0.229, 2.14, 1.673, 0.31, 5, 1, FRAME)
        # Side entrance beneath the pointed Kent Street gable.
        self.run(12)
        self.gable(-0.356, 9.226, 7.393, 1.251)
        self.box(-0.356, -0.231, -0.355, 1.821, 0.351, 2.916, REVEAL, "paint")
        self.box(-0.356, -0.431, 2.423, 1.994, 0.124, 0.154, REVEAL, "paint")
        self.angles.pop()

    def generate(self):
        self.mass()
        self.gable(-26.075, 9.41, 7.441, 1.289)
        self.gable(-0.201, 9.472, 7.28, 1.332)
        self.gable(10.372, 8.922, 6.787, 1.219, True)
        self.details()


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[key], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
