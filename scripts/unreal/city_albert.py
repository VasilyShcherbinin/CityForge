"""Chapel and Anglesea Terrace facade study.

The row numbers are from the original 4,978 building register. The
removed structure candidate in Paget Street is deliberately excluded.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, HEATH, IVORY, REPORT, SLATE, WHITE
from city_polygon import INK
from city_queens import Queens
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/albert.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


class Albert(Queens):
    def deck(self, x, z, w=3.173):
        b = self.box
        b(x, -0.719, z - 0.219, w, 1.546, 0.219, ASH)
        b(x, -1.473, z + 0.088, w - 0.042, 0.033, 0.871, (66, 87, 95), "glass")
        for h in (0.082, 1.038):
            b(x, -1.498, z + h, w, 0.079, 0.071, INK)
        for u in (-w / 2, 0, w / 2):
            b(x + u, -1.507, z, 0.053, 0.069, 1.083, INK)
            if not u:
                continue
            b(x + u, -0.754, z + 0.086, 0.043, 1.435, 0.871, (62, 83, 88), "glass")
            b(x + u, -0.754, z + 1.051, 0.074, 1.512, 0.091, INK)

    def anglesea(self):
        b = self.box
        n = int(self.number)
        odd = n > 2750
        w = np.ptp(self.q[:, 0])
        self.frame = INK
        if n == 2712:
            # R2_6: last bay stands proud of its neighbours by 2.18 m.
            # This is the street plane, not the plane of the recessed middle.
            self.angles.append(self.edge)
            b(0, -0.44, 11.746, 6.644, 1.487, 0.192, INK)
            for level in range(4):
                z = 0.329 + level * 2.835
                self.curtain(0.426, 0.076, z + 0.146, 3.279, 1.952, 3, 1)
                b(0.853, -0.263, z + 0.148, 0.686, 0.121, 1.928, HEATH)
                if level:
                    self.deck(0.426, z, 3.762)
            self.hedge(1.104, -2.034, 4.533)
            self.angles.pop()
            self.angles.append((math.pi / 2, 8.084, 5.332))
            for level in range(4):
                z = 0.584 + level * 2.835
                self.curtain(0.333, 0.063, z, 0.692, 1.412, 1, 1)
                self.curtain(3.279, 0.063, z, 1.081, 1.412, 1, 1)
            self.angles.pop()
        self.angles.append((0, 0, 2.181) if n == 2712 else self.edge)
        count = 1 if w < 9 else 3
        span = w / count
        for i in range(count):
            if n == 2712 and i == 2:
                continue
            x = span * (i - (count - 1) / 2)
            panel = odd or i != 1
            if not panel:
                b(x, -0.103, 0.081, span, 0.273, 11.726, SLATE)
                for j in range(31):
                    b(x, -0.262, 0.256 + j * 0.364, span, 0.064, 0.033, INK)
            b(x, -0.358, 11.746, span - 0.098, 1.067, 0.192, INK)
            for j in range(4):
                z = 0.329 + j * 2.835
                self.curtain(
                    x,
                    -0.01 if panel else 0.265,
                    z + 0.242,
                    2.931,
                    1.873 if j else 1.55,
                    2,
                    1,
                )
                b(x + 0.693, -0.316, z + 0.349, 0.756, 0.126, 1.758, HEATH)
                if j and (odd or i == count - 1 and n != 2697 or j == 2):
                    self.deck(x, z, min(3.421, span - 0.221))
        if n in (2712, 2702, 2812, 2821):
            riser = 0.761 if n == 2712 else w * 0.166
            b(riser, -0.151, 0, 1.086, 0.493, 11.648, SLATE)
            self.curtain(riser, 0.442, 0.14, 1.035, 8.967, 1, 6)
            b(riser, -0.468, 2.293, 1.926, 1.263, 0.143, INK)
        if n == 2712:
            self.angles.pop()
            self.angles.append((0, 0, -0.076))
        for x in np.arange(-w * 0.5 + 0.171, w * 0.5, 0.866):
            b(x, -2.402, -0.582, 0.058, 0.061, 1.619, INK)
        b(0, -2.402, 0.971, w, 0.081, 0.069, INK)
        b(0, -2.402, -0.723, w, 0.235, 1.014, IVORY)
        if n in (2697, 2821):
            self.hedge(-1.089, -2.679, w * 0.434)
        if n in (2697, 2712):
            x = (-1 if n == 2697 else 1) * (w * 0.5 + 0.943)
            for sign in (-1, 1):
                self.pole(x + sign * 0.771, -2.917, 0.051, -0.364, 0.912, INK)
            logo(self, "ANGLESEA TERRACE", x, 2.966, 0.849, 1.971, 0.251, INK, WHITE)
        self.angles.pop()

    def paget(self):
        b = self.box
        # The mapped polygon includes two single-storey garage ranges.
        main = self.shape.intersection(sh.box(-20.586, -1, 20.632, 7.774))
        prism(
            self,
            main,
            -1.37,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        prism(self, self.shape.difference(main), -1.34, 2.976, ASH, "brick", roof=SLATE)
        self.frame = INK
        b(0, -0.061, 6.069, 41.478, 0.215, 2.803, SLATE)
        for i in range(8):
            x = (i - 3.5) * 5.114
            for z in (0.459, 3.228, 6.415):
                self.curtain(x, 0.187, z, 2.787, 1.708, 2, 1)
                b(x + 0.782, -0.352, z, 0.978, 0.157, 1.728, HEATH)
            self.portal(x - 1.837, False)
            b(x - 1.742, -0.439, 2.419, 1.791, 1.115, 0.193, INK)
            b(x + 1.988, -0.356, 4.043, 1.013, 0.868, 5.096, (125, 127, 129))
            for dx in (-0.494, 0.494):
                b(x + 1.988 + dx, -0.821, 4.039, 0.084, 0.156, 5.107, SLATE)
            b(x, -2.183, -1.569, 5.112, 0.33, 1.843, ASH)
            self.rail(x, -2.18, 5.076, 0.213)
        for x in (-23.126, 23.126):
            self.angles.append((0, x, 1.599 if x < 0 else 2.793))
            b(0, -0.131, 0.093, 3.809, 0.393, 2.396, SLATE)
            for j in range(-8, 9):
                b(j * 0.201, -0.353, 0.113, 0.066, 0.081, 2.301, INK)
            if x > 0:
                self.wheelies(0.212, -1.237, 2)
            self.angles.pop()
        self.lamp(8.746, -2.989)

    def chantry(self):
        b = self.box
        self.frame = INK
        self.angles.append((0, -4.097, 2.103))
        for i in range(4):
            z = 0.512 + i * 3.011
            for x in (-10.821, -8.187, -5.394, 4.648, 7.196, 10.323):
                if not i and x in (-10.821, -8.187, 10.323):
                    continue
                self.curtain(x, 0.087, z + 0.147, 0.919, 1.931, 1, 2)
            for x in (-2.491, 1.346):
                self.curtain(x, 0.102, z, 2.021, 2.242, 2, 1)
                if i:
                    self.deck(x, z, 2.741)
        for x in (-9.611, 10.017):
            b(x, -0.136, 0.167, 3.276, 0.376, 2.799, SLATE)
            self.light(x, 0.369, 0.36, 1.913, 2.191, 2)
            b(x, -0.592, 2.786, 3.647, 1.491, 0.119, INK)
            for j in range(4):
                b(x, -0.916 - j * 0.341, -0.862, 3.663, 0.581, 1.189 - 0.097 * j, ASH)
        self.hedge(-1.611, -2.218, 10.451)
        self.angles.pop()
        # West elevation has projecting corner loggias on both ends.
        for x, y in ((-15.722, 2.133), (15.662, 0.018)):
            self.angles.append((0, x, y))
            for j in range(4):
                z = 0.417 + j * 3.041
                b(0, -0.071, z, 6.776, 0.227, 2.279, INK)
                self.curtain(0, 0.238, z + 0.138, 4.164, 1.899, 2, 1)
                self.rail(0, -0.528, 6.535, z + 0.192)
            self.angles.pop()
        # C14 and C1 show the two narrow flank windows to each storey.
        for s in (-1, 1):
            self.angles.append((s * math.pi / 2, s * 19.799, 8.322))
            for j in range(4):
                for i in (-3.037, 0.641, 3.958):
                    self.curtain(i, 0.098, 0.619 + 3.034 * j, 1.018, 1.779, 1, 2)
            self.angles.pop()

    def annexe(self):
        b = self.box
        # The plan covers pavement up to the kerb, beyond the front of
        # the main elevation and the setback stair on the north side.
        main = self.shape.intersection(sh.box(-24, 2.778, 11.922, 14.197))
        end = self.shape.intersection(sh.box(11.89, 9.765, 24, 24))
        # Round split positions to millimetres. The kerb and relief
        # strips otherwise leave near-collinear slivers at the return.
        apron = sh.set_precision(self.shape.difference(main.union(end)), 0.001)
        prism(self, main, 2.731, self.high, self.wall, self.role, roof=SLATE)
        prism(self, end, 2.696, self.high, (88, 109, 145), "paint", roof=SLATE)
        # Under croft remains behind brick piers.
        prism(self, main.buffer(-1.04), -1.237, 2.759, INK, "paint", roof=None)
        prism(self, end.buffer(-0.99), -1.115, 2.728, INK, "paint", roof=None)
        porch = apron.intersection(sh.box(-24, 14.196, 10.413, 18))
        prism(self, porch, -1.033, 4.055, self.wall, self.role, roof=SLATE)
        prism(self, apron.difference(porch), -0.867, 0.071, ASH, "stone", roof=ASH)
        self.angles.append((0, -5.61, 2.778))
        self.frame = IVORY
        for j in range(5):
            for i in range(12):
                x = -15.991 + i * 2.451
                z = 3.291 + j * 2.821
                if (i + j) % 4 == 2:
                    b(x, -0.263, z - 0.238, 1.454, 0.651, 1.843, IVORY)
                    self.sash(x, z, 1.165, 1.312, 0.632, 1)
                else:
                    self.sash(x, z, 1.029, 1.263, 0.105, 1)
        for x in np.arange(-16.376, 16, 3.221):
            b(x, 0.094, -0.429, 0.336, 0.524, 3.229, HEATH, "brick")
        b(14.409, -0.124, 0.062, 1.924, 0.331, 18.754, (157, 66, 42))
        b(14.409, 1.776, 17.03, 1.924, 3.571, 1.783, (124, 52, 33))
        b(-1.852, -0.735, -0.896, 30.748, 0.279, 1.435, HEATH, "brick")
        self.rail(-1.852, -0.732, 30.746, 0.526)
        for x in np.arange(-15.766, 13, 3.221):
            b(x, -0.735, 0.38, 0.364, 0.331, 0.883, HEATH, "brick")
        b(16.544, -0.039, 0.012, 2.837, 0.194, 17.219, (71, 102, 115), "glass")
        self.curtain(16.544, 0.136, 0.098, 2.835, 16.933, 3, 11)
        self.angles.pop()
        self.angles.append((-math.pi / 2, -22.934, 8.475))
        for j in range(5):
            for i in (-3.932, -0.619, 2.978):
                self.sash(i, 3.241 + j * 2.829, 0.989, 1.274, 0.176, 1)
        self.angles.pop()
        # Glazed stair turns from yellow brick into blue render.
        b(11.079, 6.25, 0.043, 2.878, 6.905, 17.06, (71, 102, 115), "glass")
        self.angles.append((math.pi / 2, 12.556, 6.252))
        self.curtain(0, 0.087, 0.129, 6.992, 16.614, 4, 11)
        self.angles.pop()
        self.angles.append((0, 16.561, 9.765))
        for j in range(5):
            self.sash(0, 3.376 + j * 2.794, 1.125, 1.269, 0.103, 1)
        self.angles.pop()
        self.angles.append((math.pi / 2, 22.952, 15.412))
        b(0, -0.213, 2.712, 11.774, 0.471, 14.342, (88, 109, 145))
        for j in range(5):
            for i in range(5):
                x = -4.46 + i * 2.196
                z = 3.328 + j * 2.806
                if j and (i + j) % 2:
                    b(x, -0.624, z - 0.279, 1.532, 0.692, 1.856, WHITE)
                    self.sash(x, z, 1.241, 1.277, 1.036)
                else:
                    self.sash(x, z, 1.141, 1.291, 0.513)
        for x in np.arange(-5, 6, 2.953):
            b(x, -0.286, -0.644, 0.287, 0.316, 3.376, ASH)
        self.angles.pop()

    def pub_roof(self):
        # The LiDAR ridge turns through ninety degrees towards the
        # return, with a valley behind the chamfered entrance.
        eave = 6.032
        prism(self, self.shape, -1.312, eave, self.wall, self.role, roof=None)
        a, b, c, d, e, f, g, h, i = [(*p, eave) for p in self.q[:-1]]
        elbow = (-5.493, 4.332, 9.145)
        end = (2.637, 4.977, 9.121)
        back = (-5.784, 10.347, 9.103)
        valley = (-1.984, 8.399, 6.538)
        for face in (
            (a, b, end),
            (b, valley, end),
            (b, c, valley),
            (c, d, valley),
            (d, e, back),
            (d, back, valley),
            (e, f, back),
            (f, g, back),
            (g, elbow, back),
            (g, h, elbow),
            (h, i, end),
            (h, end, elbow),
            (i, a, end),
            (back, elbow, valley),
            (valley, elbow, end),
        ):
            self.poly(face, self.tile, "tile")

    def pub(self):
        b = self.box
        self.pub_roof()
        self.frame = IVORY
        for a, c in pairwise(self.q):
            if min(a[1], c[1]) > 3 or c[1] - a[1] > 3:
                continue
            w = math.dist(a, c)
            self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
            b(0, -0.068, 5.921, w, 0.189, 0.148, IVORY)
            b(0, -0.112, -0.511, w, 0.279, 3.679, (139, 46, 20), "tile")
            b(0, -0.118, 2.824, w, 0.387, 0.805, INK)
            if w < 5:
                self.angles.append((0, 0, -0.256))
                self.portal(0, False)
                self.angles.pop()
                for s in (-1, 1):
                    self.light(s * 1.037, 0.263, 1.037, 0.726, 1.251, 1)
                for t, u in pairwise(np.linspace(0, math.tau, 29)):

                    def arc(angle, scale):
                        return (
                            0.514 * scale * math.cos(angle),
                            -0.337,
                            5.017 + 0.687 * scale * math.sin(angle),
                        )

                    self.poly(
                        [arc(t, 1), arc(u, 1), (0, -0.337, 5.017)],
                        (161, 171, 165),
                        "glass",
                    )
                    self.poly(
                        [arc(t, 1), arc(t, 1.211), arc(u, 1.211), arc(u, 1)],
                        ASH,
                        "ashlar",
                    )
                b(0, -0.362, 4.352, 0.036, 0.066, 1.312, INK)
                b(0, -0.362, 5.001, 0.99, 0.066, 0.037, INK)
            else:
                for u in (-0.384, -0.181, 0.181, 0.384):
                    self.sash(u * w, 4.022, 1.117, 1.611, 0.128, 2)
                    self.sash(u * w, 0.814, 1.264, 1.63, 0.266, 2)
                self.angles.append((0, 0, -0.256))
                self.portal(0.049, False)
                self.angles.pop()
            logo(
                self,
                "CHAPEL ARMS",
                0,
                0.332,
                3.222,
                min(w * 0.927, 5.763),
                0.471,
                IVORY,
                None,
            )
            self.angles.pop()
        for x, y in ((-5.542, 8.599), (1.326, 4.755)):
            b(x, y, 7.193, 0.811, 0.844, 2.858, HEATH, "brick")
            b(x, y, 9.918, 0.978, 0.971, 0.153, HEATH, "brick")

    def nursery(self):
        # The closest street centreline addresses the play area. N0
        # instead looks across the Andersons Road forecourt from the west.
        b = self.box
        blue = (48, 102, 154)
        steel = (153, 160, 165)
        self.angles.append((math.pi, 0, 18.234))

        def screen(x, d, z, w, h, divisions):
            b(x, -d, z, w, 0.144, h, (55, 91, 106), "glass")
            for u in np.linspace(x - w * 0.5, x + w * 0.5, divisions + 1):
                b(u, -d - 0.09, z, 0.089, 0.129, h, blue)
            for q in (0, 0.255, 0.79, 1):
                b(x, -d - 0.103, z + q * h, w, 0.12, 0.071, blue)

        b(0, -0.224, 5.817, 22.238, 1.197, 0.362, steel)
        b(0, -0.278, 5.643, 22.187, 1.047, 0.178, IVORY)
        b(-7.125, -0.022, 0.774, 7.569, 0.146, 4.101, (180, 186, 198))
        for x in (-7.004, -3.784, -0.579, 5.127, 8.224):
            screen(x, 0.13, 3.794, 0.739, 1.237, 1)
        for x, w in ((-9.277, 2.013), (-6.361, 0.779), (-3.575, 1.271), (7.96, 2.162)):
            screen(x, 0.128, 1.435, w, 0.674, 1)
        screen(1.711, 0.137, 3.254, 2.872, 2.348, 4)
        screen(0.446, 2.307, 0.08, 3.566, 2.939, 4)
        for s in (-1, 1):
            self.angles.append((s * math.pi / 2, 0.446 + s * 1.783, -1.176))
            screen(0, 0.023, 0.073, 2.258, 2.927, 3)
            self.angles.pop()
        b(0.446, -1.192, 2.993, 4.173, 2.989, 0.247, IVORY)
        b(0.446, -1.204, 3.219, 4.239, 3.043, 0.327, steel)
        b(4.036, -0.126, 1.621, 0.675, 0.116, 0.599, IVORY)
        logo(self, "PLAY AWAY", 4.036, 0.192, 1.923, 0.589, 0.163, (34, 109, 64), None)
        b(3.374, -0.199, 0.948, 0.396, 0.468, 0.322, (218, 104, 24))
        for x in (-10.631, -7.725):
            b(x, -0.973, -0.101, 0.044, 0.044, 0.962, ASH)
            b(x + 0.334, -0.973, -0.101, 0.044, 0.044, 0.962, ASH)
            b(x + 0.167, -0.973, 0.807, 0.373, 0.062, 0.064, ASH)
        self.angles.pop()
        self.hedge(3.976, 19.124, 3.377)
        self.angles.append((math.pi / 2, 7.899, 3.606))
        b(0, -0.062, 0.083, 7.052, 0.18, 3.569, (86, 131, 154))
        for j in range(12):
            b(0, -0.153, 0.331 + j * 0.246, 6.974, 0.037, 0.026, (63, 98, 112))
        b(0, -0.173, 3.449, 7.274, 0.842, 0.333, steel)
        b(0, -3.531, -0.581, 7.159, 0.159, 2.681, HEATH)
        for j in range(34):
            b(-3.283 + j * 0.203, -3.385, 0.05, 0.141, 0.077, 0.872, (54, 118, 80))
        self.angles.pop()

    def basepoint(self):
        # Omega's numbered site plan is rotated with north at the left.
        # The glazed units of F/G/H all face the central parking court.
        b = self.box
        silver = (162, 168, 172)
        n = self.number
        if n == "2391":
            self.angles.append((math.pi / 2, 6.468, 31.613))
            units = range(70, 79)
            span = 6.964
        elif n == "2282":
            self.angles.append((math.pi, -0.92, 11.382))
            units = range(79, 83)
            span = 6.141
        else:
            self.angles.append((-math.pi / 2, -5.807, 25.743))
            units = range(65, 70)
            span = 5.812
        length = len(units) * span
        b(0, -0.547, 3.654, length, 1.371, 0.127, IVORY)
        b(0, -1.227, 3.71, length, 0.126, 0.317, silver)
        b(0, -0.055, 2.733, length, 0.259, 0.872, ASH)
        for i, number in enumerate(units):
            x = (i - (len(units) - 1) * 0.5) * span
            self.curtain(x, 0.091, 0.064, 2.836, 2.642, 3, 1)
            for z in (0.092, 2.252):
                b(x, -0.169, z, 2.835, 0.074, 0.387, IVORY)
            for u in (-0.461, 0.471):
                b(x + u, -0.208, 0.053, 0.077, 0.081, 2.633, INK)
            logo(self, str(number), x, 0.209, 3.132, 0.597, 0.332, INK, None)
            b(x - 1.894, -0.225, 3.278, 0.198, 0.125, 0.148, IVORY)
            b(x - span * 0.487, -0.165, -0.609, 0.076, 0.113, 4.329, silver)
        self.angles.pop()
        if n == "2391":
            self.angles.append((-math.pi / 2, -6.463, 25.883))
            for x in np.arange(-22.55, 24, 6.447):
                self.curtain(x, 0.071, 2.573, 2.614, 0.691, 3, 1)
            self.angles.pop()
        if n == "2465":
            self.angles.append((math.pi / 2, 5.819, 24.625))
            for i in range(-3, 4):
                self.curtain(i * 4.606, 0.122, 2.999, 1.544, 0.947, 1, 1)
            b(0, -0.041, 1.21, 31.115, 0.233, 0.437, ASH)
            b(0, -0.184, 4.536, 31.161, 0.694, 0.181, ASH)
            self.angles.pop()
            # Low bicycle canopy and charging posts at the end near Albert Road.
            b(0, -0.217, 2.594, 8.813, 0.912, 0.241, SLATE)
            b(0.552, -0.261, 0.041, 6.668, 0.757, 1.363, HEATH, "brick")
            for x in (-2.573, 3.818):
                b(x, -1.021, -0.662, 0.372, 0.461, 1.643, SLATE)
                b(x, -1.041, 0.973, 0.579, 0.482, 0.584, (49, 94, 148))
                b(x, -1.279, 1.143, 0.257, 0.091, 0.214, IVORY)
            self.pole(1.389, -1.108, 0.046, -0.863, 2.754, SLATE)
            b(1.389, -1.165, 1.857, 0.472, 0.109, 0.819, (44, 91, 152))
            logo(self, "P", 1.389, 1.223, 2.351, 0.237, 0.343, IVORY, None)

    def workshops(self):
        b = self.box
        if self.number in ("2282", "2391", "2465"):
            self.basepoint()
            return
        w = self.w
        self.angles.append(self.edge)
        self.portal(w * 0.377, False)
        b(-0.973, -0.123, -0.182, 3.291, 0.312, 3.213, SLATE)
        for j in range(18):
            b(-0.973, -0.315, 0.171 + j * 0.152, 3.267, 0.061, 0.069, ASH)
        if w > 10:
            self.sash(-w * 0.343, 1.527, 1.971, 1.072, 0.097, 3)
        if self.high > 6:
            for u in (-w * 0.29, 0, w * 0.29):
                self.sash(u, 4.446, 2.025, 1.421, 0.111, 3)
        self.angles.pop()

    def frontage(self):
        if self.kind not in ("pub", "annexe", "paget"):
            self.masonry()
        if self.kind == "nursery":
            self.nursery()
        elif self.kind == "works":
            self.workshops()
        elif self.kind == "anglesea":
            self.anglesea()
        elif self.kind == "paget":
            self.paget()
        elif self.kind == "annexe":
            self.annexe()
        elif self.kind == "chantry":
            self.chantry()
        else:
            self.pub()


def paget_estate(m, key):
    """Late oblique views resolve the stepped roofline west of Albert Road."""
    from city_central import (
        board,
        cap,
        door,
        frame,
        rain,
        rod,
        shrub,
        shutter,
        span,
        trim,
        win,
    )
    from city_swift import locality

    item = REGISTER[key]["design"]
    _, mid, ax = locality(item)
    q = (np.array(rows()[key]["outline"][0]) - mid) @ ax
    p = sh.Polygon(q)
    n = item["number"]
    g = item["ground"]
    frame(m, item["a"], item["b"])
    yellow = (197, 147, 53)
    shade = (172, 129, 48)
    metal = (175, 177, 172)
    blue = (40, 67, 91)
    rib = (121, 144, 148)
    brick = (130, 72, 52)
    ash = (118, 113, 107)
    navy = (36, 47, 54)

    def doors(x, w):
        # Alternating faces of the tall folding leaves. Slight angular change
        # breaks the reflection without requiring a painted shutter texture.
        trim(m, x, 0.066, g - 0.384, w + 0.16, 3.817, navy, 0.122)
        edges = np.linspace(x - w * 0.5, x + w * 0.5, 2 * int(w / 0.397) + 1)
        for i, (a, b) in enumerate(pairwise(edges)):
            u, v = (0.097, 0.178) if i % 2 else (0.178, 0.097)
            m.poly(
                [
                    (a, -u, g - 0.291),
                    (b, -v, g - 0.291),
                    (b, -v, g + 3.26),
                    (a, -u, g + 3.26),
                ],
                rib if i % 2 else blue,
                "paint",
            )
        trim(m, x, 0.198, g + 3.254, w + 0.214, 0.185, navy, 0.209)
        for t in (-1, 1):
            trim(m, x + t * w * 0.499, 0.22, g - 0.312, 0.108, 3.804, metal, 0.226)

    if n == "C2950":
        level = span(m, p, g, 0.339, 7.838, 0.204, brick, metal)
        for x in np.arange(-7.584, 7.691, 0.527):
            cap(m, level, x, 0.074, x, 15.537, (152, 155, 151), 0.052)
        shutter(m, -0.973, g, 3.291, 3.189, ash, navy)
        door(m, 5.771, g, navy)
        win(m, -5.298, g + 1.527, 1.977, 1.078, 3, 1, metal, 0.153, navy)
        for x in [-7.543, 7.533]:
            rain(m, x, g, 6.222, ash)
        for x in [-7.24, -6.671, -6.128]:
            shrub(m, x, 0.558, g - 0.217, 0.581, 0.771)
    else:
        end = n == "C2910"
        ridge = -1.197 if end else 3.409
        level = span(
            m,
            p,
            g,
            ridge,
            10.626 if end else 10.719,
            0.106 if end else 0.115,
            brick,
            (197, 194, 179),
        )
        cap(m, level, ridge, 0.105 if end else 0.101, ridge, 15.932, metal, 0.188)

        def skin(a, b, d):
            e, f = level(a, d), level(b, d)
            x = 0.5 * (a + b)
            trim(m, x, 0.093 - d, 5.942, b - a, min(e, f) - 5.927, yellow, 0.184)
            m.poly(
                [
                    (a, d - 0.104, 5.933),
                    (b, d - 0.104, 5.933),
                    (b, d - 0.104, f),
                    (a, d - 0.104, e),
                ],
                yellow,
                "paint",
            )
            for u in np.arange(a + 0.189, b, 0.364):
                trim(m, u, 0.138 - d, 6.016, 0.023, level(u, d) - 6.104, shade, 0.062)
            rod(m, (a, d - 0.16, e), (b, d - 0.16, f), 0.079, metal, 6)
            trim(m, x, 0.208 - d, 5.922, b - a, 0.148, shade, 0.248)

        if end:
            skin(-6.174, ridge, 0)
            skin(ridge, 6.174, 0)
            doors(-1.105, 5.718)
            door(m, 4.597, g, navy)
            win(m, -0.846, 7.146, 4.605, 0.724, 5, 1, navy, 0.232, navy)
            board(m, -0.718, 8.356, 6.624, 1.231, blue, 0.237)
            trim(m, -0.694, 0.253, 8.826, 4.62, 0.161, metal, 0.056)
            for u in (-5.96, 6.017):
                rain(m, u, g, 9.829, ash)
            for x in (-2.599, -1.428):
                rod(m, (x, 13.381, 10.154), (x, 13.381, 11.369), 0.197, metal, 8)
                rod(m, (x, 13.381, 11.369), (x, 13.867, 11.369), 0.197, metal, 8)
            w = frame(m, q[0], q[1])
            trim(m, 0, 0.15, 5.947, w, 3.88, yellow, 0.185)
            for x in (-4.941, 0.064, 4.988):
                win(m, x, 7.243, 3.837, 0.791, 4, 1, navy, 0.23, navy)
            door(m, -5.316, g, ash)
            m.angles.pop()
        else:
            skin(-5.59, ridge, 0)
            skin(ridge, 5.586, 0)
            skin(5.611, 12.494, 2.425)
            door(m, -3.834, g, ash)
            shutter(m, 1.609, g, 5.731, 3.139, ash, navy)
            win(m, -2.551, 7.424, 2.317, 0.776, 3, 1, navy, 0.218, navy)
            win(m, 1.957, 7.317, 3.989, 0.801, 4, 1, navy, 0.21, navy)
            frame(m, q[1], q[2])
            trim(m, 0, 0.147, 5.938, 2.417, 4.476, yellow, 0.18)
            m.angles.pop()
            frame(m, q[2], q[3])
            doors(-0.063, 6.044)
            win(m, -0.042, 7.376, 5.089, 0.774, 5, 1, navy, 0.219, navy)
            rain(m, 3.247, g, 9.547, ash)
            m.angles.pop()
            for x in (-5.399, 5.431):
                rain(m, x, g, 9.727, ash)
    m.angles.pop()


def blockers():
    from city_swift import locality

    output = []
    for entry in REGISTER.values():
        if entry["unit"] == "2950":
            _, mid, ax = locality(entry["design"])
            for x in (-7.24, -6.671, -6.128):
                output.append((*(mid + ax @ np.array([x, -0.558])), 0.58))
    return output


def build(m, key):
    if "design" in REGISTER[key]:
        return paget_estate(m, key)
    building = Albert(rows()[key], REGISTER[key])
    building.frontage()
    for role, parts in building.parts.items():
        m.parts[role].extend(parts)
