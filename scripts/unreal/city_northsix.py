"""Millbrook Road East, Hill Lane and Rowlands Buildings. Heights relative to v2 ground."""

import json
from functools import cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from centre_export import glyph
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, DARKGREY, IVORY, SLATE, TILE, WHITE
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/northsix.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RED = (137, 65, 46)
PALE = (166, 157, 133)
GREY = (154, 145, 129)
LIME = (189, 181, 157)
DARK = (52, 48, 43)
PINE = (41, 98, 69)
BLUE = (41, 93, 146)
IRON = (40, 43, 49)
GLASS = (86, 88, 87)
NAVY = (46, 57, 75)
ZINC = (92, 115, 138)


class Plot(Base):
    def autowheels(self):
        # South elevation proportions from Vail Williams sale brochure pp. 1, 4.
        steel = (173, 180, 181)
        green = (97, 188, 54)
        prism(
            self,
            self.shape,
            -1.617,
            self.high,
            RED,
            "brick",
            0,
            self.peak,
            self.pitch,
            (125, 129, 128),
        )

        def top(x):
            return self.high - abs(x - self.peak) * self.pitch

        for a, b in ((-7.738, self.peak), (self.peak, 7.738)):
            self.poly(
                [
                    (a, -0.051, 2.034),
                    (b, -0.051, 2.034),
                    (b, -0.051, top(b)),
                    (a, -0.051, top(a)),
                ],
                steel,
                "paint",
            )
            beam(self, (a, -0.122, top(a)), (b, -0.122, top(b)), 0.079, WHITE, 7)
        for x in np.linspace(-7.723, 7.723, 97):
            self.box(
                x, -0.071, 2.037, 0.042, 0.064, top(x) - 2.081, (202, 205, 196), "paint"
            )
        self.course(2.018, WHITE, 15.474, 0.097)
        self.shutter(-1.651, 3.101, 3.729, (93, 104, 113))
        self.door(-4.618, 0.816, 1.961, (89, 98, 103), depth=0.083)
        self.door(2.881, 0.819, 1.974, DARKGREY, depth=0.066, boards=False)
        opening(self, 2.881, 0.166, 0.265, 0.614, 1.523, 1, 1, WHITE)
        opening(self, 5.571, 0.072, 0.883, 3.051, 1.002, 2, 1, WHITE)
        self.box(5.571, -0.061, -0.797, 3.183, 0.153, 1.593, IVORY, "paint")
        self.box(3.865, -0.119, 2.787, 4.79, 0.198, 0.934, (33, 39, 48), "paint")
        logo(self, "AUTO WHEELS", 3.865, 0.229, 3.429, 4.583, 0.418, green, None)
        self.box(3.865, -0.229, 2.987, 4.778, 0.037, 0.216, green, "paint")
        self.box(-4.704, -0.118, 2.579, 0.437, 0.163, 0.616, IVORY, "paint")
        for x, z in ((-0.571, 5.214), (2.929, 3.933), (-7.212, 3.676)):
            self.box(x, -0.173, z, 0.211, 0.221, 0.179, IRON, "paint")
            self.box(x, -0.291, z + 0.038, 0.156, 0.035, 0.091, WHITE, "paint")
        # Six translucent strips on the west pitch.
        for y in np.linspace(3.22, 27.924, 6):
            self.poly(
                [
                    (x, y + t, top(x) + 0.047)
                    for x, t in (
                        (-6.849, -0.981),
                        (-2.931, -0.981),
                        (-2.931, 0.981),
                        (-6.849, 0.981),
                    )
                ],
                (182, 186, 170),
                "paint",
            )
        self.yard(-7.543, 7.451, -15.834, -0.054, (89, 88, 85), 0.058)

    def balustrade(self, x, y, z, w, d):
        self.box(x, y + d / 2, z - 0.193, w + 0.069, d + 0.058, 0.184, LIME, "paint")
        self.box(x, y + 0.027, z - 0.082, w + 0.091, 0.061, 0.093, IRON, "paint")
        for a in (0, 0.916):
            self.box(x, y, z + a, w, 0.063, 0.056, IRON, "paint")
            for hand in (-1, 1):
                self.box(
                    x + hand * w / 2, y + d / 2, z + a, 0.059, d, 0.054, IRON, "paint"
                )
        for a in np.linspace(x - w / 2, x + w / 2, 2 + int(w / 0.128)):
            self.box(a, y, z, 0.021, 0.029, 0.921, IRON, "paint")
        for hand in (-1, 1):
            for b in np.arange(y + 0.117, y + d - 0.041, 0.127):
                self.box(x + hand * w / 2, b, z, 0.022, 0.023, 0.919, IRON, "paint")

    def hip(self, x0, x1, y0, y1, eave, ridge, low, high, axis=0):
        # Ridge ends, then the opposite eaves. Crossed hips intersect along valleys.
        if axis == 0:
            a, b = [(t, (y0 + y1) / 2, ridge) for t in (low, high)]
        else:
            a, b = [((x0 + x1) / 2, t, ridge) for t in (low, high)]
        corners = [(x0, y0, eave), (x1, y0, eave), (x1, y1, eave), (x0, y1, eave)]
        p, q, r, s = corners[axis:] + corners[:axis]
        for face in ([p, q, b, a], [q, r, b], [r, s, a, b], [s, p, a]):
            self.poly(face, TILE, "tile")
        beam(self, a, b, 0.068, (141, 104, 86), 6)

    def hill(self):
        # Two distinct residential ranges separated by open slots either side of a central spine.
        # The car park sits lower than Hill Lane, exposing one extra storey.
        wall = (152, 79, 56)
        prism(
            self,
            sh.box(-3.699, 9.891, 3.683, 13.348),
            -2.417,
            9.761,
            wall,
            "brick",
            roof=None,
        )
        self.hip(-3.729, 3.722, -0.188, 23.525, 9.751, 12.219, 3.638, 19.711, 1)
        # Recess paving on the original parcel. The old ground raster includes these
        # two exposed strips in the building plan. No vehicle access to the slots.
        self.yard(-10.471, -3.687, 10.024, 13.205, (102, 95, 80), 0.067)
        self.yard(3.675, 10.498, 10.024, 13.205, (102, 95, 80), 0.067)
        for rear in (False, True):
            if rear:
                self.angles.append((pi, -0.107, 23.219))
            for a, b, d in (
                (-10.584, -7.317, 2.791),
                (-7.317, -4.503, 1.248),
                (-4.503, -1.552, 1.204),
                (-1.552, 4.503, 0.059),
                (4.503, 7.317, 1.248),
                (7.317, 10.584, 2.791),
            ):
                self.box(
                    (a + b) / 2,
                    (d + 10.057) / 2,
                    -2.398,
                    b - a,
                    10.057 - d,
                    12.053,
                    wall,
                    "brick",
                )
            self.box(0, 5.517, 9.621, 21.603, 9.389, 0.163, IVORY, "paint")
            self.box(0, 0.461, 9.653, 9.428, 1.516, 0.161, IVORY, "paint")
            self.hip(-10.852, 10.852, 0.793, 10.264, 9.778, 12.192, -7.517, 7.517)
            self.hip(-4.716, 4.716, -0.302, 6.328, 9.794, 11.512, -1.834, 1.834)
            for level in range(1 if rear else 0, 4):
                z = -0.678 + 2.596 * level
                for side in (-1, 1):
                    opening(
                        self, side * 5.863, -1.196, z + 1.013, 1.128, 1.129, 2, 1, DARK
                    )
                    opening(
                        self, side * 8.966, -2.751, z + 0.155, 1.891, 1.977, 2, 1, IVORY
                    )
                    self.balustrade(side * 8.966, 1.073, z + 0.137, 3.111, 1.735)
                opening(self, -2.987, -1.158, z + 0.952, 1.163, 1.185, 2, 1, DARK)
                self.balustrade(-2.987, 0.094, z + 0.172, 2.768, 1.127)
                opening(self, 0.182, -0.023, z + 1.016, 1.738, 1.068, 3, 1, DARK)
                opening(self, 3.286, -0.023, z + 0.964, 0.552, 1.165, 1, 1, DARK)
                for x0, w in ((0.182, 1.927), (3.286, 0.731)):
                    self.box(x0, -0.004, z + 0.817, w, 0.162, 0.132, RED, "brick")
            for side in (-1, 1):
                self.pipe(side * 7.245, 1.119, 9.784, IVORY)
                self.angles.append((side * pi / 2, side * 10.584, 6.482))
                for z in (2.981, 5.577, 8.173):
                    opening(self, 0.013, 0.037, z, 1.317, 1.172, 2, 1, DARK)
                self.angles.pop()
            if rear:
                logo(
                    self,
                    "WEST HILL COURT",
                    1.288,
                    0.039,
                    5.026,
                    4.874,
                    0.371,
                    IVORY,
                    None,
                )
                self.angles.pop()
        self.angles.append((-pi / 2, -3.699, 11.627))
        self.door(
            0, 1.709, 1.632, DARK, depth=0.089, double=True, boards=False, z=-0.691
        )
        self.angles.pop()
        for x in (-6.124, 3.834, 6.230):
            self.bush(x, -0.865, 0.641, 1.175)

    def croxley(self):
        # Rear factory linked to taller front office, not one flat roof.
        prism(
            self,
            self.shape.intersection(sh.box(-14, 12.101, 14, 58)),
            -1.719,
            4.993,
            RED,
            "brick",
            0,
            -1.021,
            0.073,
            (102, 103, 94),
        )
        prism(
            self,
            self.shape.intersection(sh.box(-14, -1, 14, 12.101)),
            -1.718,
            6.419,
            (141, 133, 117),
            "paint",
            roof=None,
        )
        self.hip(-5.442, 5.451, -0.204, 9.522, 6.327, 7.52, 3.701, 5.671, 1)
        self.box(0.291, 10.677, 6.261, 4.567, 2.957, 0.222, SLATE, "paint")
        self.course(6.235, DARK)
        for z in (0.793, 3.928):
            for x in (-3.228, -0.073, 3.123):
                opening(self, x, 0.062, z, 1.864, 1.524, 3, 2, WHITE)
        self.pipe(4.955, -0.107, 6.253)
        # Steel flight glimpsed beside the car park in the adjacent agent photo.
        self.run(5)
        self.door(-2.922, 1.062, 4.981, DARK, boards=False, z=2.931)
        self.door(1.961, 0.912, 1.973, DARK)
        self.box(-2.951, -0.481, 2.776, 1.591, 0.979, 0.179, ZINC, "paint")
        for x in (-3.637, -2.265):
            self.box(x, -0.873, -1.277, 0.074, 0.084, 4.216, ZINC, "paint")
        for i in range(18):
            x = -2.053 + i * 0.241
            z = 2.783 - i * 0.181
            self.box(x, -0.499, z, 0.258, 0.929, 0.063, ZINC, "paint")
            self.box(x, -0.919, z, 0.044, 0.046, 1.016, IVORY, "paint")
        for h in (0.327, 0.712, 1.013):
            beam(
                self,
                (-3.751, -0.919, 2.946 + h),
                (-2.159, -0.919, 2.946 + h),
                0.036,
                IVORY,
                6,
            )
            beam(
                self,
                (-2.159, -0.919, 2.946 + h),
                (2.243, -0.919, -0.359 + h),
                0.036,
                IVORY,
                6,
            )
        self.angles.pop()
        for y in (19, 24, 29, 34, 39, 44):
            self.poly(
                [
                    (x, y + t, 4.993 - abs(x + 1.021) * 0.073 + 0.039)
                    for x, t in (
                        (-5.631, -1.24),
                        (-3.017, -1.24),
                        (-3.017, 1.24),
                        (-5.631, 1.24),
                    )
                ],
                (158, 159, 142),
                "paint",
            )
        self.yard(-5.055, 5.219, -4.351, -0.055, (106, 100, 91))

    def equity(self):
        prism(self, self.shape, -1.937, 9.029, BRICK, "brick", roof=SLATE)
        self.box(-0.813, 14.781, 8.763, 5.811, 6.319, 3.547, (124, 113, 104), "brick")
        self.box(-0.813, 14.781, 12.301, 5.966, 6.452, 0.116, (112, 108, 106), "paint")
        for i in range(4):
            w = self.run(i)
            for z in (0, 3.136, 6.272):
                for x in np.linspace(
                    -w / 2 + 1.884, w / 2 - 1.884, 13 if i % 2 == 0 else 5
                ):
                    if i == 1 and abs(x) < 0.297 and z == 0:
                        continue
                    opening(self, x, 0.039, z + 0.621, 1.878, 1.491, 2, 1, DARKGREY)
                self.course(z + 2.396, LIME, w)
            self.course(9.002, GREY, w)
            for x in (w / 2 - 0.361, -w / 2 + 0.393):
                self.pipe(x, -0.089, 9.025)
            self.angles.pop()
        self.door(0, 1.851, 2.137, DARKGREY, double=True, boards=False)
        opening(self, 0, 0.165, 0.069, 1.649, 1.966, 2, 1, ZINC)
        self.box(0, -0.724, 2.416, 3.671, 1.488, 0.201, SLATE, "paint")
        self.yard(-1.561, 1.561, -5.513, -0.025, GREY)

    def razvia(self):
        # No. 5 faces the passage, not the parking court. Facing west along
        # this wall puts the separate Medina dome across the end of the lane.
        cream = (204, 185, 153)
        clay = (144, 68, 55)
        wood = (118, 50, 36)
        prism(self, self.shape, -1.874, 6.261, cream, "brick", 0, -4.457, 0.046, SLATE)
        for i in (1, 2, 5):
            width = self.run(i)
            for x in np.linspace(
                -width / 2 + 1.461, width / 2 - 1.461, 4 if width > 12 else 2
            ):
                opening(self, x, 0.034, 1.213, 1.186, 1.191, 2, 1, wood)
                opening(self, x, 0.033, 4.014, 1.187, 1.173, 2, 1, wood)
            self.angles.pop()
        # Low and waist-height courses have intermittent buff headers.
        for z in (0.536, 3.007):
            self.box(0, -0.027, z, 13.216, 0.081, 0.219, clay, "brick")
            for x in np.arange(-6.342, 6.511, 0.464):
                self.box(x, -0.066, z + 0.074, 0.221, 0.043, 0.072, cream, "paint")
        self.course(5.682, DARKGREY)
        self.pipe(-6.357, -0.122, 5.712)
        self.pipe(6.277, -0.122, 5.712)
        for x in (-1.439, 1.771, 4.703):
            opening(self, x, 0.051, 3.827, 1.068, 1.341, 2, 1, wood)
            self.box(x, -0.058, 5.251, 1.453, 0.153, 0.222, clay, "brick")
            self.box(x, -0.145, 4.776, 1.121, 0.089, 0.062, wood, "paint")
        for x in (1.885, 3.091):
            opening(self, x, 0.057, 1.494, 0.721, 0.794, 1, 1, wood)
            self.box(x, -0.051, 2.345, 1.003, 0.164, 0.209, clay, "brick")
            self.box(x, -0.067, 1.238, 0.991, 0.147, 0.151, clay, "brick")
            for a in (-0.166, 0.166):
                self.box(x + a, -0.213, 1.444, 0.019, 0.046, 0.861, DARKGREY, "paint")
        for centre, scale, bottom in ((-1.433, 1, 0.339), (5.044, 0.791, 0.481)):
            spring = bottom + 2.02
            self.box(
                centre,
                -0.067,
                bottom - 0.277,
                1.481 * scale,
                0.176,
                2.328,
                wood,
                "paint",
            )
            for sign in (-1, 1):
                for i in range(26):
                    self.box(
                        centre + sign * 0.829 * scale,
                        -0.113,
                        bottom - 0.094 + 0.082 * i,
                        0.227 * scale,
                        0.309,
                        0.079,
                        clay,
                        "brick",
                    )
                self.box(
                    centre + sign * 0.342 * scale,
                    -0.154,
                    bottom + 0.159,
                    0.572 * scale,
                    0.089,
                    1.708,
                    (50, 59, 65),
                    "glass",
                )
                self.box(
                    centre + sign * 0.104 * scale,
                    -0.211,
                    bottom + 0.671,
                    0.069,
                    0.083,
                    0.419,
                    wood,
                    "paint",
                )
                # Concave shoulders lead into a smaller circular crown.
                arch = [
                    (0.717 * cos(t), 0.694 * sin(t)) for t in np.linspace(0, 0.966, 9)
                ]
                arch.extend(
                    [
                        (0.409 * cos(t), 0.579 + 0.389 * sin(t))
                        for t in np.linspace(0, pi / 2, 10)[1:]
                    ]
                )
                rim = [
                    (0.939 * cos(t), 0.921 * sin(t)) for t in np.linspace(0, 0.866, 9)
                ]
                rim.extend(
                    [
                        (0.609 * cos(t), 0.689 + 0.499 * sin(t))
                        for t in np.linspace(0, pi / 2, 10)[1:]
                    ]
                )

                def pt(p, d, centre=centre, sign=sign, scale=scale, spring=spring):
                    return (centre + sign * scale * p[0], d, spring + scale * p[1])

                for j in range(len(arch) - 1):
                    a, b = arch[j : j + 2]
                    c, d = rim[j : j + 2]
                    self.poly(
                        [(centre, -0.184, spring), pt(a, -0.184), pt(b, -0.184)][
                            ::sign
                        ],
                        (45, 50, 56),
                        "glass",
                    )
                    self.poly(
                        [pt(a, -0.279), pt(c, -0.279), pt(d, -0.279), pt(b, -0.279)][
                            ::sign
                        ],
                        clay if j % 3 else RED,
                        "brick",
                    )
                    self.poly(
                        [pt(a, -0.153), pt(a, -0.279), pt(b, -0.279), pt(b, -0.153)][
                            ::sign
                        ],
                        RED,
                        "brick",
                    )
                    self.poly(
                        [pt(c, -0.279), pt(c, 0.006), pt(d, 0.006), pt(d, -0.279)][
                            ::sign
                        ],
                        RED,
                        "brick",
                    )
            self.box(
                centre,
                -0.284,
                spring + 1.136 * scale,
                0.181,
                0.128,
                0.114,
                DARKGREY,
                "paint",
            )
            self.poly(
                [
                    (centre + scale * x, y, z)
                    for x, y, z in (
                        (-0.716, -0.821, self.surface(centre, -0.821) + 0.054),
                        (0.716, -0.821, self.surface(centre, -0.821) + 0.054),
                        (0.716, -0.182, bottom),
                        (-0.716, -0.182, bottom),
                    )
                ],
                GREY,
                "stone",
            )
        self.box(-2.731, -0.108, 1.111, 0.291, 0.247, 0.361, DARK, "paint")
        self.box(-2.731, -0.171, 1.454, 0.329, 0.291, 0.077, DARKGREY, "paint")
        self.box(-1.103, -0.209, 0.981, 0.327, 0.014, 0.428, IVORY, "paint")
        self.box(-1.742, -0.207, 1.054, 0.278, 0.015, 0.387, (214, 165, 49), "paint")
        self.box(-1.742, -0.208, 1.415, 0.334, 0.018, 0.27, WHITE, "paint")
        self.box(-1.431, -0.337, 3.591, 0.182, 0.371, 0.059, DARKGREY, "paint")
        self.box(-1.431, -0.414, 3.586, 0.156, 0.153, 0.032, IVORY, "paint")
        self.yard(-6.615, 6.565, -2.694, -0.084, (118, 112, 100), 0.042)

    def works(self):
        # Front offices, recessed right workshop, lower link and rear glass works.
        # East side of the rear yard fronts the separate Portman House extension.
        def wing(bounds, top, x=None, pitch=0, cap=SLATE):
            prism(
                self,
                self.shape.intersection(sh.box(*bounds)),
                -1.433,
                top,
                BRICK,
                "brick",
                0,
                x,
                pitch,
                cap,
            )

        wing((-14, -2, -4.194, 16.647), 4.681)
        wing((-4.194, -2, 7.821, 10.17), 6.366)
        wing((7.821, -2, 10.212, 10.17), 3.077)
        self.hip(-4.316, 7.932, -0.224, 8.121, 6.211, 7.907, -1.189, 4.742)
        self.hip(-4.306, 1.323, 3.342, 10.335, 6.219, 7.731, 4.991, 7.521, 1)
        self.hip(1.358, 7.893, 3.351, 10.346, 6.219, 7.751, 4.985, 7.545, 1)
        wing((-4.194, 10.17, 0.753, 16.647), 6.521, -1.875, 0.497)
        wing((0.753, 10.17, 8.101, 16.647), 3.569, 0.842, 0.108)
        wing((-12, 16.647, 8.079, 33.822), 5.421, -0.531, 0.294, (189, 186, 173))
        wing((-12, 33.822, 8.079, 51), 2.986, None, 0, (159, 157, 147))
        wing((8.079, 20.916, 29, 50), 6.617, 15.33, 0.134, (119, 115, 106))
        # Foreground office, left flat-roof office annex and narrower side store.
        self.box(1.75, -0.061, -1.014, 12.052, 0.147, 7.242, (208, 196, 166), "paint")
        self.box(-6.646, -0.069, -1.264, 4.883, 0.152, 5.792, RED, "brick")
        for x in (-7.922, -5.459):
            opening(self, x, 0.137, 2.649, 1.763, 1.386, 2, 2, IVORY)
        self.course(4.519, DARKGREY, 18.067, 0.114)
        for z in (0.44, 3.559):
            for x, w in ((-2.597, 1.161), (4.337, 1.581), (6.703, 1.072)):
                opening(self, x, 0.166, z, w, 1.446, 2, 1, IVORY)
        self.door(0.746, 1.565, 2.063, DARK, depth=0.186, double=True)
        opening(self, 0.746, 0.182, 3.075, 1.317, 2.541, 2, 3, IVORY)
        self.pipe(-4.179, -0.203, 6.144)
        self.pipe(7.685, -0.194, 6.144)
        # Three rear rooflight rows, clear of the ridge.
        for x in (10.486, 12.969, 18.013, 20.222):
            for y in (24, 29.224, 34.347):
                self.poly(
                    [
                        (x + dx, y + dy, 6.654 - abs(x + dx - 15.33) * 0.134)
                        for dx, dy in (
                            (-0.672, -0.897),
                            (0.672, -0.897),
                            (0.672, 0.897),
                            (-0.672, 0.897),
                        )
                    ],
                    (169, 167, 153),
                    "paint",
                )
        self.run(9)
        self.shutter(-2.424, 3.945, 4.783, (183, 181, 171))
        for x in np.linspace(-4.321, -0.571, 9):
            self.box(x, -0.184, -0.351, 0.047, 0.069, 5.121, (129, 121, 110), "paint")
        logo(self, "WRIGHTS", -2.424, 0.254, 5.219, 4.584, 0.792, BLUE, WHITE)
        self.door(-5.821, 0.973, 2.021, IRON)
        self.door(1.933, 0.962, 1.926, IVORY, boards=False)
        opening(self, 1.933, 0.176, 1.007, 0.681, 0.751, 1, 1, IVORY)
        for x, z, w in (
            (3.332, 1.038, 1.514),
            (5.914, 1.026, 1.061),
            (2.312, 3.697, 1.742),
        ):
            opening(self, x, 0.062, z, w, 0.895, 2 if x != 3.332 else 1, 1, WHITE)
        self.yard(-7.047, 6.978, -3.549, -0.038, (96, 94, 87))
        for x in (-4.882, 0.993):
            self.yard(x, x + 0.103, -3.545, -0.124, (190, 156, 68), 0.077)

        self.box(0.467, -0.047, 1.023, 1.634, 0.163, 0.217, WHITE, "paint")
        for x in np.linspace(-0.238, 1.091, 8):
            for sign in (-1, 1):
                pts = [
                    (x + dx, -0.143, 1.131 + dy * sign)
                    for dx, dy in (
                        (0, 0.003),
                        (0.068, 0.003),
                        (-0.008, 0.09),
                        (-0.076, 0.09),
                    )
                ]
                self.poly(pts[::sign], BLUE, "plain")
        # White paint runs up the slope towards the shutter. Sample every
        # letter vertex at the same ground position as the apron.
        for line, y in (("LOADING", -1.352), ("BAY", -2.432)):
            letters = []
            width = 0
            for ch in line:
                outline, advance = glyph(ch)
                letters.append(outline + [width, 0])
                width += advance + 0.135
            for tri in np.concatenate(letters):
                plane = (tri - [width / 2, 0.351]) * [0.69, 0.959] + [-1.89, y]
                a, b, c = plane
                area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
                if abs(area) > 0.000041:
                    self.poly(
                        [
                            (x, d, self.surface(x, d) + 0.064)
                            for x, d in (plane if area > 0 else plane[::-1])
                        ],
                        WHITE,
                        "plain",
                    )
        self.angles.pop()

    def generate(self):
        {
            "4858": self.autowheels,
            "4900": self.hill,
            "4811": self.croxley,
            "4837": self.equity,
            "4753": self.razvia,
            "4760": self.works,
        }[self.number]()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
