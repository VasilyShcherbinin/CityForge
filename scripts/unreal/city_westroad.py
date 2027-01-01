"""West Road, Woolston. Preserve the surveyed rings and use measured sections.

The northern bays are individual projections in OSM. The southern ones
are not, so their setbacks and hipped caps are resolved from the photos.
Each record identifies photographed versus inferred frontage work.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    CHARCOAL,
    CLAY,
    COLOURS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    SLATE,
    WHITE,
)
from city_carolyn import Plot as Home
from city_carolyn import frame
from port_harbour import opening
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/westroad.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


SAGE = (153, 157, 105)
INDIGO = (39, 75, 129)


class Plot(Home):
    def __init__(self, r, s):
        self.n = self.number = self.plot = n = s["plot"]
        self.style = s["style"]
        self.hand = 1 if s["hand"] == "R" else -1
        self.wall, self.door = [COLOURS[c] for c in s["finish"]]
        if n in ("3", "7", "27"):
            self.wall = WHITE
        if n == "27":
            self.door = (163, 187, 151)
        if n == "35":
            self.door = (148, 166, 142)
        self.role = "brick" if s["finish"][0] in ("red", "brown") else "paint"
        self.frame = FRAME
        self.tile = SLATE
        self.q, self.u, self.v, self.origin, self.width = frame(r, s["edge"])
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.shape = sh.Polygon(self.q)
        self.high, self.peak, self.pitch, self.cut, self.back, self.low = s["roof"]
        self.base = self.surface(0, -0.251) + 0.14
        self.eave = self.high - self.peak * self.pitch
        self.single = self.style not in ("arch", "timber", "double", "high")
        self.panel = WHITE if n == "11" else self.wall
        self.mapped = self.style in ("pair", "double") and n not in ("25", "27")
        self.span = np.ptp(self.q[self.q[:, 1] < 1, 0])

    def surface(self, x, y):
        # At this eastern edge the street camera can lie outside the DEM.
        # Sample the last valid strip there, without moving any footprint.
        from city_bryanston import survey

        g = survey()[1]
        east, north = self.origin + self.u * x + self.v * y
        u = min((east + 2240) / 8, g.shape[1] - 1.001)
        v = (1600 - north) / 8
        i, j = int(u), int(v)
        u, v = u - i, v - j
        return (
            g[j, i] * (1 - max(u, v))
            + g[j + 1, i + 1] * min(u, v)
            + g[j, i + 1] * max(0, u - v)
            + g[j + 1, i] * max(0, v - u)
            - self.z
        )

    def main(self, shape):
        front = shape.intersection(sh.box(-30, -2, 30, self.cut))
        prism(
            self,
            front,
            -1.23,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        if shape.bounds[3] > self.cut + 0.08:
            end = self.low or 30
            rear = shape.intersection(sh.box(-30, self.cut, 30, end))
            prism(self, rear, -1.44, self.back, self.wall, self.role, roof=SLATE)
            if self.low:
                prism(
                    self,
                    shape.intersection(sh.box(-30, end, 30, 30)),
                    -1.418,
                    3.057,
                    self.wall,
                    self.role,
                    roof=SLATE,
                )
        edges = [(a, b) for a, b in zip(self.q, self.q[1:]) if a[0] - b[0] > 2.276]
        if edges:
            a, b = max(edges, key=lambda pair: pair[0][0] - pair[1][0])
            x, dep = (a + b) / 2
            self.angles.append((math.atan2(*(b - a)[::-1]), x, dep))
            self.light(0, 0.082, 0.858, 1.876, 1.255)
            if (
                (not self.low or dep < self.low) and self.back > 5.04
            ) or dep <= self.cut:
                self.light(0, 0.083, 3.265, 1.682, 1.223)
            self.angles.pop()

    def shed(self):
        w = self.width
        h = self.high - self.pitch * w / 2
        prism(
            self, self.shape, -0.718, self.high, CLAY, "brick", 0, 0, self.pitch, SLATE
        )
        self.garage(0, 0, w * 0.711, INDIGO, h)
        for y in (0, 5.045):
            self.angles.append((math.pi if y else 0, 0, y))
            for i in range(10):
                z = h + (self.high - h) * i / 10
                self.box(
                    0,
                    -0.084,
                    z,
                    (self.high - z) * 2 / self.pitch,
                    0.115,
                    (self.high - h) * 0.099,
                    WHITE,
                    "paint",
                )
            for side in (-1, 1):
                x = side * (w / 2 + 0.134)
                self.poly(
                    [
                        (x, -0.183, h - 0.202),
                        (0, -0.183, self.high - 0.113),
                        (0, -0.183, self.high + 0.078),
                        (x, -0.183, h - 0.011),
                    ][::-side],
                    INDIGO,
                    "paint",
                )
            if y:
                self.light(-0.885, 0.071, 0.923, 1.61, 0.898, 1)
                self.box(0.893, -0.137, 0.029, 0.967, 0.283, 2.111, INDIGO, "paint")
                opening(self, 0.893, 0.295, 1.003, 0.735, 0.983, 1, 1, FRAME)
            self.angles.pop()

    def hanging(self):
        first = self.n == "G9884"
        x = -self.width / 2 + 2.781 if first else -self.width / 2
        if first:
            self.main(self.shape.intersection(sh.box(x, -1, 10, 11)))
            prism(
                self,
                self.shape.intersection(sh.box(-10, -1, x, 11)),
                -0.766,
                2.528,
                CLAY,
                "brick",
                roof=SLATE,
            )
            self.garage(x - 1.398, 0, 2.628, IVORY, 2.524)
            self.box(x - 1.392, -0.131, 2.339, 2.759, 0.182, 0.168, WHITE, "paint")
        else:
            self.main(self.shape)
        span = self.width * 0.5 - x
        centre = x + span / 2
        self.box(centre, -0.051, -0.773, span, 0.119, 3.279, WHITE, "paint")
        for j in range(16):
            self.box(
                centre,
                -0.09,
                2.482 + j * 0.172,
                span,
                0.177,
                0.166,
                SAGE if j != 5 else (121, 131, 85),
                "paint",
            )
        for sign in (-1, 1):
            self.light(centre + span * 0.247 * sign, 0.188, 3.528, 1.771, 1.301)
        self.light(centre - self.hand * 1.03, 0.167, 0.75, 2.733, 1.403, 3)
        self.box(
            centre + self.hand * 1.891,
            -0.135,
            0.023,
            1.372,
            0.13,
            2.143,
            WHITE,
            "paint",
        )
        opening(
            self, centre + self.hand * 1.891, 0.239, 0.112, 1.25, 1.943, 2, 1, WHITE
        )
        if not first:
            # Gate runs along the footpath at the edge of the garden,
            # leaving the door on the right clear from the street.
            x, y = -2.578, -2.174
            self.angles.append((math.pi / 2, x, y))
            for i in range(-5, 6):
                self.box(i * 0.161, 0, -0.083, 0.026, 0.038, 0.951, IVORY)
                self.ring(i * 0.161, 0, 0.864, 0.041, 0.066, IVORY, 12)
            for z in (0.082, 0.763):
                self.box(0, 0, z, 1.857, 0.047, 0.049, IVORY)
            self.box(-1.063, 0, -0.428, 0.29, 0.227, 1.552, CLAY, "brick")
            self.box(-1.063, 0, 1.118, 0.329, 0.321, 0.078, IVORY)
            self.angles.pop()
            for x in np.linspace(-2.05, 0.334, 4):
                self.shrub(x, -1.524, 0.379, 0.587, 29 + int((x + 3) * 3))

    def basic(self):
        self.main(self.shape)
        x = self.hand * (self.width * 0.5 - 0.93)
        self.entry(x, 0, 1.049, self.base, False)
        count = 3 if self.width > 7 else 2
        for i in range(count):
            a = self.width * ((i + 0.5) / count - 0.5)
            self.light(a, 0.043, 3.132, 1.614, 1.366)
            if self.style == "flats":
                self.light(a, 0.044, 5.341, 1.426, 1.184)
                self.box(a, 1.582, 6.676, 1.644, 3.526, 2.771, CHARCOAL, "paint")
                self.light(a, 0.202, 7.742, 1.326, 1.249)
            if abs(a - x) > 1.722:
                self.light(a, 0.068, 0.758, 1.681, 1.421)
        self.box(0, -0.051, self.eave - 0.089, self.width, 0.163, 0.117, DARK)

    def frontage(self):
        self.main(self.shape)
        n = self.n
        sg = self.hand
        z = self.base
        arch = self.style == "arch"
        tall = self.style == "high"
        bay = 0 if self.mapped else -sg * self.span * 0.207
        if arch:
            bay = -sg * 1.029
        if n == "11":
            bay = 1.032
        door = sg * (self.span * 0.5 - 0.944) if not self.mapped else sg * 2.392
        dep = 0.646 if self.mapped else 0
        h = z + 2.626 if self.single else self.eave - 0.133
        if n in ("37", "39"):
            self.box(door - 0.454, dep - 0.106, -0.572, 0.121, 0.147, 2.976, IVORY)
            self.box(door + 0.455, dep - 0.103, -0.572, 0.117, 0.143, 2.973, IVORY)
            if n == "37":
                self.box(
                    door - 0.898,
                    0.46,
                    -0.519,
                    1.702,
                    0.438,
                    2.977,
                    (182, 178, 164),
                    "paint",
                )
                self.wall = (182, 178, 164)
                self.role = "paint"
            self.bay(0, 2.941, h)
            self.wall = CLAY
            self.role = "brick"
            self.box(0, -0.676, h - 0.218, 2.112, 0.265, 0.124, HEATH)
            self.box(
                door - 0.822,
                dep - 0.281,
                -0.572,
                0.065,
                0.081,
                self.eave + 0.474,
                CHARCOAL,
            )
        else:
            self.bay(bay, 2.73 if self.mapped else 2.584 if self.span < 6 else 3.245, h)
        self.entry(door, dep, 1.027, z, False)
        if arch:
            self.arch(door, dep, WHITE)
            self.box(door, -0.211, z + 2.36, 0.266, 0.203, 0.315, IVORY, "ashlar")
        else:
            self.box(
                door,
                dep - 0.135,
                z + 2.204,
                1.105,
                0.211,
                0.296,
                DARK if n == "25" else WHITE,
                "ashlar",
            )
            self.box(
                door, dep - 0.194, z + 2.088, 0.912, 0.152, 0.224, CHARCOAL, "glass"
            )
        if n != "11":
            self.light(
                door, -dep + 0.059, z + 3.419, 0.726 if not tall else 1.092, 1.483, 1
            )
        if n != "11":
            self.box(
                door,
                dep - 0.155,
                z + 4.963,
                0.959,
                0.209,
                0.126,
                CHARCOAL if n == "25" else WHITE,
                "ashlar",
            )
        if self.single:
            if n == "43":
                self.light(bay, 0.071, z + 3.387, 1.846, 1.532)
            else:
                for i in (-1, 1):
                    self.light(bay + i * 0.514, 0.072, z + 3.382, 0.769, 1.553, 1)
            self.box(
                bay,
                -0.121,
                z + 5.026,
                2.078,
                0.197,
                0.132,
                DARK if n == "25" else WHITE,
                "ashlar",
            )
        if arch:
            self.box(
                bay,
                -0.585,
                z + 2.433,
                1.901,
                0.109,
                0.183,
                CHARCOAL if n == "17" else WHITE,
                "paint",
            )
            self.boundary(bay, 2.723, HEATH)
            self.box(bay, -0.576, z + 2.156, 1.891, 0.184, 0.186, IVORY, "ashlar")
            self.box(
                bay,
                -0.57,
                z + 3.075,
                1.881,
                0.172,
                0.105,
                CHARCOAL if n == "17" else WHITE,
                "paint",
            )
            if n == "17":
                self.shrub(-0.281, -1.834, 0.654, 1.261, 73)
        elif n == "11":
            self.pent(door, 1.943, z + 2.341, 0.846)
            self.box(0, -0.088, -0.55, self.span, 0.185, 1.018, CLAY, "brick")
            self.gable(0.483, 4.367, self.eave, 1.321, 0.896, WHITE, DARK)
            for i in range(-3, 4):
                self.box(
                    0.483 + i * 0.498,
                    -0.919,
                    self.eave,
                    0.079,
                    0.094,
                    1.169 - abs(i) * 0.29,
                    CHARCOAL,
                    "paint",
                )
            for i in range(5):
                self.shrub(-0.179 + i * 0.542, -1.317, 0.489, 0.706, 78 + i)
        elif not tall:
            self.gable(
                bay,
                3.287,
                self.eave,
                0.954,
                0.623 if n in ("29", "31") else 0.239,
                WHITE if n in ("29", "31") else self.wall,
                CLAY if n == "29" else WHITE,
            )
            if n in ("25", "27", "35", "41", "43"):
                self.stack(bay - sg * 1.195)
            if n in ("37", "39"):
                # The 37 photo shows a short front wall and open side alley.
                self.boundary(0, 3.153, HEATH)
                if n == "37":
                    for i in range(-7, 8):
                        self.box(i * 0.214, -2.817, 0.444, 0.024, 0.036, 0.325, DARK)
                        self.ring(i * 0.214, -2.814, 0.763, 0.065, 0.081, DARK, 12)
                    self.box(0, -2.818, 0.642, 3.109, 0.038, 0.035, DARK)
                    for i in range(5):
                        self.shrub(-1.276 + 0.618 * i, -2.254, 0.352, 0.384, 81 + i)
                    self.stack(-1.611)
                else:
                    self.shrub(0.885, -1.409, 0.436, 0.781, 51)
                return
            if self.mapped:
                self.boundary(bay, 3.553, HEATH)
                self.shrub(
                    bay - sg * 0.266,
                    -1.623,
                    0.746,
                    1.07 if n != "29" else 2.214,
                    int(n),
                )
                if n == "41":
                    # Narrow iron gate to the path at the left of the last pair.
                    y = -2.786
                    z = self.surface(-2.212, y)
                    for j in range(7):
                        x = -2.856 + 0.154 * j
                        self.box(
                            x,
                            y,
                            z - 0.23,
                            0.033,
                            0.04,
                            1.079 + 0.145 * math.sin(j * math.pi / 6),
                            WHITE,
                            "paint",
                        )
                    for h in (0.241, 0.748):
                        self.box(-2.399, y, z + h, 0.998, 0.051, 0.047, WHITE, "paint")
                if n in ("29", "31"):
                    self.shrub(bay + sg * 0.725, -1.981, 0.662, 1.456, int(n) + 109)
                    self.shrub(bay - sg * 1.352, -1.679, 0.692, 1.778, int(n) + 127)
            elif n == "25":
                self.box(
                    self.span * 0.5, -2.094, -0.426, 0.194, 4.103, 0.867, HEATH, "brick"
                )

    def set_back_pair(self):
        """Nos. 21 and 23 together turn the corner, 23 is set back 7.54 m."""
        from city_gainsford import long_hip
        from city_obelisk import hipped

        pale = (213, 205, 188)
        first = self.n == "21"
        b = self.box
        x = -0.897 if first else -0.182
        if first:
            # The narrow principal block has a hipped roof and a tall rendered
            # return. Its last bay joins 23 at the base of the higher pitch.
            long_hip(self, -1, 8.813, 3.106, 6.732, 9.061, pale, "brick", SLATE)
            tail = self.shape.intersection(sh.box(-10, 8.813, 10, 18.33))
            left = tail.intersection(sh.box(-8, 8.701, -0.589, 18.59))
            prism(self, left, -1.227, 9.021, pale, "brick", 1, 15.085, 0.749, SLATE)
            prism(
                self,
                tail.intersection(sh.box(-0.589, 8.8, 4, 18.44)),
                -1.142,
                9.462,
                pale,
                "brick",
                0,
                2.884,
                0.693,
                SLATE,
            )
            # Side lights in the second photograph, with the original band
            # and a narrow exposed strip of old painted brick.
            self.angles.append((-math.pi / 2, -2.869, 4.51))
            for cx, cw in ((-2.75, 0.926), (1.526, 1.252)):
                self.light(cx, 0.054, 0.824, cw, 1.182)
            self.light(-0.386, 0.056, 4.746, 0.554, 0.895, 1)
            b(0, -0.094, 3.141, 8.801, 0.121, 0.106, IVORY)
            self.angles.pop()
            for a in np.linspace(-2.458, 0.348, 11):
                b(
                    a,
                    -1.828,
                    -0.748,
                    0.3,
                    0.392,
                    1.255 + 0.102 * math.sin(a * 5),
                    (91, 106, 57),
                    "paint",
                )
            for i in range(3):
                b(
                    1.714,
                    -0.687 + 0.221 * i,
                    -0.631,
                    1.475,
                    0.288,
                    0.686 + 0.068 * i,
                    (130, 125, 117),
                    "stone",
                )
        else:
            # The front roof ridge lies across the street elevation.
            # A steep front pitch gives way to exposed brick on the flank.
            front = self.shape.intersection(sh.box(-4, -1, 4, 4.63))
            rear = self.shape.intersection(sh.box(-4, 4.63, 4, 17))
            # Preserve the surveyed corners and roof. Inset the low fittings
            # next to the generated drive whose cell edges overlap the wall.
            recess = sh.box(3.105, 2.637, 5.112, 15.602)
            prism(
                self,
                self.shape.difference(recess),
                -1.103,
                2.862,
                CLAY,
                "brick",
                roof=None,
            )
            self.poly(
                [
                    (*a, 2.856)
                    for a in list(
                        sh.orient_polygons(
                            self.shape.intersection(recess)
                        ).exterior.coords
                    )[-2::-1]
                ],
                IVORY,
                "paint",
            )
            prism(self, front, 2.851, 11.081, CLAY, "brick", 1, 4.566, 0.985, SLATE)
            prism(self, rear, 2.855, 11.196, CLAY, "brick", 0, 0.049, 0.471, SLATE)
            b(0, 0.022, -0.969, self.width, 0.131, 7.484, pale, "paint")
            for t in (1.104, 4.019):
                self.light(-2.834, 0.087, t, 0.912, 1.626, 1)
            for xx in (-2.133, -1.025):
                self.poly(
                    [
                        (xx + dx, y, 6.691 + y * 0.985)
                        for dx, y in (
                            (-0.283, 1.821),
                            (0.283, 1.821),
                            (0.283, 2.666),
                            (-0.283, 2.666),
                        )
                    ],
                    (72, 78, 86),
                    "glass",
                )
            self.angles.append((math.pi / 2, 3.788, 8.112))
            for u in (3.218, 6.422):
                b(0, -0.064, u, 16.203, 0.117, 0.112, (176, 143, 112), "brick")
            b(4.096, -0.054, 6.478, 7.977, 0.141, 2.581, CHARCOAL, "paint")
            for u in (-4.278, 6.162):
                self.light(u, 0.087, 4.148, 1.197, 1.133)
                self.light(u, -0.611, 1.013, 1.197, 1.133)
            for u in (-6.168, -4.113, -1.697, 0.897, 5.813):
                self.light(u, 0.161, 7.178, 0.796 if u < 0 else 0.943, 1.423, 1)
            self.door = CHARCOAL
            self.entry(1.215, 0.683, 1.04, 0.037, False)
            self.angles.pop()
            self.door = WHITE
        width = 3.258 if first else 3.093
        b(x, -0.281, -1.068, width, 0.614, 7.667, pale, "paint")
        b(x, -0.328, 6.444, width + 0.216, 0.783, 0.161, WHITE)
        hipped(
            self,
            sh.box(x - width / 2 - 0.108, -0.831, x + width / 2 + 0.108, 1.439),
            (x - width / 2 - 0.118, -0.854, x + width / 2 + 0.131, 1.474),
            6.59,
            6.627,
            7.721,
            HEATH,
            "brick",
        )
        for level in (1.019, 4.031):
            for xx in (x - 0.721, x + 0.721):
                self.light(xx, 0.614, level, 1.016, 1.889, 1)
        door = 1.728 if first else 2.562
        self.entry(door, 0, 1.265, 0.219 if first else 0.117, False)
        self.light(door, 0.081, 4.103, 0.974, 1.661, 1)
        if first:
            b(door, -0.122, 2.306, 1.091, 0.128, 0.609, (61, 47, 46), "paint")
            b(0.064, -0.029, 6.362, 5.896, 0.28, 0.194, WHITE)
            b(-2.813, -0.139, -0.462, 0.089, 0.122, 6.843, WHITE)
        else:
            self.pent(door, 2.326, 2.739, 1.172)
            b(-0.118, -0.048, 6.428, 7.381, 0.211, 0.174, CHARCOAL)
            b(3.637, -0.127, -0.478, 0.093, 0.133, 6.924, WHITE)
            self.light(door, 0.057, 2.27, 0.743, 0.308, 1)
            self.door = WHITE

    def broad_hip(self):
        from city_obelisk import hipped

        b = self.box
        hipped(
            self,
            self.shape,
            (-4.863, -0.174, 4.861, 6.962),
            -1.226,
            5.117,
            6.909,
            CLAY,
            "brick",
        )
        prism(
            self,
            self.shape.intersection(sh.box(-6, 6.962, 6, 11)),
            -1.252,
            3.514,
            CLAY,
            "brick",
            1,
            6.951,
            0.348,
            SLATE,
        )
        self.entry(0, 0, 1.393, self.base, False)
        self.light(0.095, 0.089, 3.441, 0.866, 1.331, 1)
        self.pent(0, 7.963, 2.371, 0.844)
        for sign in (-1, 1):
            x = sign * 2.742
            self.light(x, 0.113, 3.202, 2.156, 1.539, 3)
            b(x, -0.248, -0.683, 2.409, 0.53, 2.998, CLAY, "brick")
            self.light(x, 0.544, 0.742, 2.199, 1.481, 3)
            b(x, -2.388, -0.608, 3.781, 0.316, 1.249, HEATH, "brick")
            for i in range(-7, 8):
                b(
                    x + 0.228 * i,
                    -2.194,
                    0.579,
                    0.235,
                    0.658,
                    0.622 + 0.127 * math.cos(i * 0.823),
                    (92, 110, 61),
                    "paint",
                )
            b(sign * 4.497, -0.096, -0.308, 0.098, 0.151, 5.471, WHITE)
            b(sign * 1.043, -0.761, -0.321, 0.106, 0.104, 2.727, WHITE)
        b(0, -0.086, 5.032, 9.578, 0.226, 0.164, WHITE)

    def generate(self):
        if self.n == "15":
            return self.broad_hip()
        if self.n in ("21", "23"):
            return self.set_back_pair()
        if self.style == "garage":
            self.shed()
        elif self.style == "green":
            self.hanging()
        elif self.style in ("plain", "flats"):
            self.basic()
        else:
            self.frontage()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
