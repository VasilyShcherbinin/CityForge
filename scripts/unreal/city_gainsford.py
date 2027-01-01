"""Gainsford Road, Southampton. Independent measured envelopes for each audit ID.

Reuse the Bryanston openings and sampled pitched roof fitter. The stacked flats,
staggered gables with integral garages and stepped outer bays follow this road.
The photographic anchors and evidence limits are in studies/city-pass/gainsford.json.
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
    TAN,
    TILES,
    WHITE,
    House,
    frame_for,
    roof,
)
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/gainsford.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


def long_hip(self, y, t, inset, eave, peak, wall, material, tile, plinth=None):
    """Clip each hip to the measured, stepped plan at this y interval."""
    part = self.shape.intersection(sh.box(-8, y, 8, t))
    x, lo, r, hi = part.bounds
    x -= 0.118
    r += 0.096
    lo -= 0.053
    hi += 0.084
    mid = (x + r) * 0.5
    a, b, c, d = (x, lo), (r, lo), (r, hi), (x, hi)
    u, v = (mid, lo + inset), (mid, hi - inset)

    def hp(p):
        return eave + (peak - eave) * max(
            0,
            min(
                (p[1] - lo) / inset,
                (hi - p[1]) / inset,
                1 - abs(p[0] - mid) / (r - mid),
            ),
        )

    for facet in ((a, b, u), (b, c, v, u), (c, d, v), (d, a, u, v)):
        for face in sh.get_parts(part.intersection(sh.Polygon(facet))):
            if face.area < 0.002:
                continue
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(face)):
                self.poly(
                    [
                        (*p, hp(p))
                        for p in list(sh.orient_polygons(tri).exterior.coords)[:3]
                    ],
                    tile,
                    "tile",
                )
            for p, q in pairwise(sh.orient_polygons(face).exterior.coords):
                if (
                    math.dist(p, q) > 0.002
                    and part.boundary.distance(sh.Point(np.mean([p, q], axis=0)))
                    < 1.0e-6
                ):
                    base = -1.864
                    if plinth is not None:
                        base = 0.706
                        self.poly(
                            [(*p, -1.864), (*q, -1.864), (*q, base), (*p, base)],
                            plinth,
                            "brick",
                        )
                    self.poly(
                        [(*p, base), (*q, base), (*q, hp(q)), (*p, hp(p))],
                        wall,
                        material,
                    )


class Plot(House):
    def __init__(self, r, s):
        self.number = r["address"].split()[0].split(",")[0]
        self.n = n = int(self.number.rstrip("A"))
        self.frontage_no = s.get("frontage_number")
        self.terrace = n in (37, 39, 41, 43, 45)
        self.flat = n in (25, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 38, 40, 42, 44)
        self.single = n in (
            9,
            11,
            12,
            13,
            14,
            15,
            17,
            19,
            21,
            23,
            53,
            54,
            55,
            56,
            70,
            72,
        )
        self.q, self.u, self.v, self.origin = frame_for(r, "52" if n == 24 else "0")
        if n == 24 and (self.origin - r["eye"]) @ self.v < 0:
            self.u = -self.u
            self.v = -self.v
            p = np.asarray(r["outline"][0])
            mat = np.stack([self.u, self.v]).T
            q = p @ mat
            self.origin = (
                np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min()]) @ mat.T
            )
            self.q = (p - self.origin) @ mat
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.rng = np.random.default_rng(int(r["id"][4:]))
        self.shape = sh.Polygon(self.q)
        self.width = np.ptp(self.q[:, 0])
        self.wall, self.panel, self.door = [COLOURS[c] for c in s["finish"]]
        self.frame = (95, 55, 48) if n in (22, 52, 72) else FRAME
        self.tile = TILES if s["tiles"] == "red" else SLATE
        self.role = (
            "brick"
            if s["finish"][0] in ("red", "brown", "buffbrick", "honey")
            else "paint"
        )
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "47" if self.single else "0", self.q, self.v, self.origin
        )
        self.eave = self.high - self.peak * self.pitch
        self.base = max(-0.31, min(0.81, self.surface(0, -0.591) + 0.148))
        if n == 58:
            self.base = 1.02
        if self.single:
            self.eave = max(self.eave, self.base + 2.359)
            if n == 15:
                # Raising the cill and the eave must not lift the ridge.
                self.pitch = (self.high - self.eave) / self.peak
            self.high = self.eave + self.peak * self.pitch
        elif not self.terrace and n != 47:
            self.eave = max(self.eave, self.base + 4.936)
            self.high = self.eave + self.peak * self.pitch
        self.edges = sorted(
            [
                ((float(a[1]) + float(b[1])) / 2, (a[0] + b[0]) / 2, b[0] - a[0])
                for a, b in pairwise(self.q)
                if b[0] - a[0] > 1.325 and a[1] < 5.5
            ]
        )
        y, x, w = self.edges[0]
        if len(self.edges) == 1:
            if self.flat:
                hand = 1 if n in (25, 29, 33, 32, 36, 40, 44) else -1
                x = -hand * 1.437
            elif n in (58, 24, 11, 53):
                x = self.width * 0.222
            elif n == 13:
                x = -self.width * 0.22
            else:
                x = -self.width * 0.23
            w = min(self.width * 0.526, 3.48)
        self.offset = y
        self.centre = x
        self.span = w
        self.side = 1 if x < 0 else -1

    def chimney(self, x):
        z = self.high - 0.917
        self.box(x, self.peak, z, 0.681, 0.792, 1.487, CLAY, "brick")
        self.box(x, self.peak, z + 1.437, 0.799, 0.879, 0.132, ASH)
        for dy in [-0.211, 0.211]:
            self.pole(x, self.peak + dy, 0.122, z + 1.557, z + 1.973, HEATH, 8)

    def townhouse(self):
        # Three floors below a cross-gable. The entrance follows the road grade.
        self.base = self.surface(0, -0.26) + 0.086
        w = self.width
        hand = 1 if self.number.endswith("A") else -1
        self.high = max(self.high, self.base + 11.417)
        self.eave = self.high - 0.923 * w * 0.5
        prism(
            self,
            self.shape,
            -2.18,
            self.high,
            self.wall,
            "brick",
            0,
            0,
            0.923,
            self.tile,
        )
        for s in (-1, 1):
            self.box(
                s * (w / 2 - 0.107),
                -0.051,
                self.base,
                0.172,
                0.174,
                self.eave - self.base,
                IVORY,
                "paint",
            )
            self.poly(
                [
                    (0, -0.179, self.high + 0.03),
                    (s * w / 2, -0.179, self.eave + 0.03),
                    (s * w / 2, -0.179, self.eave - 0.22),
                    (0, -0.179, self.high - 0.22),
                ][::-s],
                WHITE,
                "paint",
            )
            self.light(s * w * 0.222, 0.081, self.base + 5.87, 1.234, 1.303)
        self.light(0, 0.087, self.eave + 0.029, 1.238, 1.091)
        self.entry(hand * 1.609, 0, 1.147, self.base, False)
        self.box(-hand * 0.829, -0.082, self.base - 0.241, 2.547, 0.157, 2.621, DARK)
        for i in range(12):
            self.box(
                -hand * 0.829,
                -0.173,
                self.base + i * 0.194,
                2.404,
                0.078,
                0.184,
                (121, 152, 146),
                "paint",
            )
        self.box(0, -0.192, self.base + 2.547, w, 0.494, 0.172, HEATH, "brick")
        self.light(hand * 1.053, 0.098, self.base + 2.874, 1.519, 2.242)
        self.light(-hand * 1.168, 0.084, self.base + 3.634, 1.027, 1.173)
        for i in np.linspace(-0.846, 0.846, 10):
            self.box(
                hand * 1.053 + i,
                -0.273,
                self.base + 2.851,
                0.038,
                0.047,
                0.978,
                DARK,
                "paint",
            )
        self.box(
            hand * 1.053, -0.276, self.base + 3.835, 1.763, 0.082, 0.063, DARK, "paint"
        )
        a, b = max(
            ((a, b) for a, b in pairwise(self.q) if a[0] - b[0] > 1.0),
            key=lambda ab: ab[0][0] - ab[1][0],
        )
        self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
        for h in (1.129, 4.047, 6.905):
            self.light(0, 0.072, h, 2.371, 1.313, 3)
        self.angles.pop()

    def paired_flats(self):
        # Entries on the free return, two square openings alongside a shallow
        # centre projection on the pavement face. Each OSM plan covers two levels.
        if self.n == 28:
            for h in (self.base + 0.643, self.base + 3.387):
                for x in (-1.738, 1.315):
                    self.light(x, 0.069, h, 1.839 if x < 0 else 1.423, 1.197)
            self.angles.append((math.pi / 2, self.width * 0.5, 3.6))
            self.entry(0, 0.0, 1.308, self.base)
            self.angles.pop()
            return
        sign = self.side
        x = -sign * 1.684
        for j in range(2):
            z = self.base + 0.792 + j * 2.731
            self.light(x, 0.273, z, 2.926, 1.303, 3)
            self.light(sign * 1.651, 0.074, z, 1.728, 1.293)
        self.box(x, -0.092, -0.873, 3.071, 0.297, 1.504 + self.base, HEATH, "brick")
        self.box(x, -0.108, self.base + 2.157, 3.061, 0.328, 1.212, self.panel, "paint")
        self.box(
            x,
            -0.113,
            self.base + 4.921,
            3.082,
            0.359,
            max(0.069, self.eave - self.base - 4.913),
            self.panel,
            "paint",
        )
        for dx in (-1.51, 1.51):
            self.box(x + dx, -0.102, self.base + 0.415, 0.112, 0.338, 4.617, IVORY)
        self.angles.append((sign * math.pi / 2, sign * self.width * 0.5, 4.137))
        self.entry(-1.046, 0, 1.223, self.base, False)
        self.light(1.098, 0.097, self.base + 0.998, 1.047, 1.066)
        for off in (-1.045, 1.11):
            self.light(off, 0.079, self.base + 3.533, 1.069, 1.089)
        self.angles.pop()
        if sign > 0:
            self.chimney(-self.width * 0.5 + 0.419)

    def detached(self):
        w = self.width
        z = self.base
        if self.n == 47:
            self.box(1.668, -0.146, z - 0.511, 2.691, 0.302, 2.831, DARK)
            for j in range(11):
                self.box(
                    1.668,
                    -0.327,
                    z + j * 0.199,
                    2.513,
                    0.1,
                    0.189,
                    (134, 163, 155),
                    "paint",
                )
            self.entry(-0.511, 0, 1.273, z)
            self.light(-2.696, 0.112, z + 0.604, 1.511, 1.305)
            self.light(-2.696, 0.109, z + 3.314, 1.511, 1.305)
            self.light(1.364, 0.14, z + 2.874, 2.091, 2.097)
            self.light(1.364, 0.105, z + 5.986, 1.714, 1.383)
            self.poly(
                [
                    (-1.05, -0.052, 5.371),
                    (w * 0.487, -0.052, 5.371),
                    (1.41, -0.052, self.high + 0.261),
                ],
                CLAY,
                "brick",
            )
            self.box(1.409, -0.282, z + 3.478, 2.282, 0.082, 0.067, DARK)
            for x in np.linspace(0.28, 2.54, 12):
                self.box(x, -0.272, z + 2.73, 0.042, 0.051, 0.751, DARK)
            return
        self.entry(-w * 0.284, 0, 1.228, z)
        self.light(-w * 0.284, 0.129, z + 3.448, 1.582, 1.372)
        self.light(0.872, 0.124, z + 3.431, 2.299, 1.372, 3)
        if self.n == 24:
            self.single = True
            self.bay(0.899, 3.026, z + 2.547)
            self.single = False
        else:
            self.light(0.879, 0.112, z + 0.874, 2.151, 1.303, 3)
        self.chimney(w * 0.5 - 0.391)

    def house(self):
        n = self.n
        x = self.centre
        w = min(self.span - 0.234, 3.373)
        if len(self.edges) > 1:
            y, dx, avail = self.edges[1]
        else:
            dx = self.side * self.width * 0.26
            avail = self.width * 0.393
            y = 0.0
        z = self.base
        if self.single:
            if avail > 3.13:
                dx -= self.side * 0.797
                self.light(dx + self.side * 1.627, 0.058 - y, z + 0.894, 1.228, 1.077)
            if n == 11:
                self.light(x, 0.078, z + 0.827, 1.898, 1.149)
                self.light(dx, 0.078, z + 0.827, 1.412, 1.149)
            else:
                self.bay(x, w, self.eave)
                self.entry(dx, y, 1.293, z, False)
            if n in (11, 17):
                j = -0.97 if n == 11 else -0.436
                width = 2.143 if n == 11 else 3.553
                self.box(
                    j, 2.603, self.eave - 0.194, width, 3.271, 1.771, IVORY, "paint"
                )
                self.light(
                    j,
                    -0.861,
                    self.eave + 0.22,
                    width - 0.363,
                    1.09,
                    2 if n == 11 else 3,
                )
                self.box(
                    j, 2.621, self.eave + 1.52, width + 0.32, 3.552, 0.144, CHARCOAL
                )
            if n == 12:
                for off in (1.89, 2.824):
                    self.poly(
                        [
                            (off + u, v, self.eave + v * self.pitch + 0.045)
                            for u, v in [
                                (-0.375, 2.2),
                                (0.375, 2.2),
                                (0.375, 3.54),
                                (-0.375, 3.54),
                            ]
                        ],
                        (66, 78, 86),
                        "glass",
                    )
            return
        if n == 58:
            dx = -1.409
        if n == 62:
            dx = 0.202
            avail = 2.19
            # Contrast the pair of pale doors with the white painted wall.
            for gx, gw in [(-4.327, 1.126), (-2.053, 2.84)]:
                self.box(gx, y - 0.122, z - 0.265, gw + 0.122, 0.208, 2.485, DARK)
                self.box(
                    gx, y - 0.157, z + 2.148, gw + 0.146, 0.242, 0.219, HEATH, "brick"
                )
                for j in range(11):
                    self.box(
                        gx,
                        y - 0.249,
                        z - 0.085 + 0.201 * j,
                        gw,
                        0.081,
                        0.191,
                        (196, 191, 177),
                        "paint",
                    )
                self.box(gx, y - 0.318, z + 1.018, 0.161, 0.061, 0.051, DARK)
            self.light(-3.194, 0.181 - y, z + 3.32, 2.33, 1.275, 3)
        if n == 46:
            self.light(-1.969, 0.085 - y, z + 0.865, 2.408, 1.348, 3)
            self.light(-1.969, 0.089 - y, z + 3.365, 2.397, 1.345, 3)
            self.bay(x, w, self.eave)
            return
        if n in (8, 10):
            self.box(dx, y - 0.074, -0.761, avail, 0.18, 3.489, CLAY, "brick")
            self.light(dx, 0.19 - y, z + 0.814, 1.362, 1.299)
        elif n != 58:
            self.entry(dx, y, min(1.629, avail - 0.193), z, False)
            if n in (1, 3, 5, 7, 16, 18, 50, 52, 62, 66, 68):
                # Recessed porch with profiled brick arch around the opening.
                rad = 0.835
                for deg in range(16):
                    t = deg * math.pi / 16
                    q = (deg + 1) * math.pi / 16
                    self.poly(
                        [
                            (
                                dx + r * math.cos(a),
                                y - 0.241,
                                z + 1.543 + r * math.sin(a),
                            )
                            for r, a in [
                                (rad, t),
                                (rad + 0.159, t),
                                (rad + 0.159, q),
                                (rad, q),
                            ]
                        ],
                        IVORY if n in (16, 18) else CLAY,
                        "brick",
                    )
                for side in (-1, 1):
                    self.box(
                        dx + side * 0.913,
                        y - 0.146,
                        z - 0.271,
                        0.159,
                        0.217,
                        1.831,
                        IVORY if n in (16, 18) else CLAY,
                        "brick",
                    )
        if n in (58, 66):
            for i in range(24):
                self.box(
                    -self.width / 2 + 0.113 + 0.046 * (i % 2),
                    -0.037 + y,
                    z + i * 0.217,
                    0.266 + 0.088 * (i % 2),
                    0.19,
                    0.208,
                    CLAY,
                    "brick",
                )
        if n == 58:
            self.box(dx, -0.538, -0.91, 1.678, 1.038, z + 0.896, CLAY, "brick")
            self.box(dx, -0.538, z, 1.678, 1.038, 2.17, IVORY, "paint")
            self.entry(dx, -1.048, 1.46, z, False)
            for side in (-1, 1):
                self.box(
                    dx + side * 0.909, -1.608, z + 0.059, 0.039, 1.276, 0.043, FRAME
                )
                for j in range(6):
                    self.box(
                        dx + side * 0.909,
                        -1.138 - j * 0.197,
                        z - 0.812,
                        0.028,
                        0.03,
                        1.68,
                        FRAME,
                    )
                self.box(
                    dx + side * 0.909, -1.608, z + 0.878, 0.054, 1.276, 0.064, FRAME
                )
            self.box(dx, -0.536, z + 2.176, 1.914, 1.273, 0.167, TILES, "tile")
        self.light(dx, 0.104 - y, z + 3.327, min(avail - 0.354, 1.504), 1.338)
        self.bay(x, w, self.eave)
        if self.panel in (HEATH, CLAY, TAN):
            for dz in np.arange(2.21, 3.13, 0.153):
                self.box(x, -0.636, z + dz, w * 0.646, 0.022, 0.015, DARK)
        if x > 0:
            self.chimney(self.width * 0.5 - 0.497)

    def lower_pair(self):
        """C3767-C3829. Detached 1A, clay-panelled 1/3 and the red 5/7 pair."""
        no = self.frontage_no
        self.number = no
        self.single = False
        self.base = {"1A": -0.159, "1": 0.391, "3": 0.032, "5": 0.151, "7": -0.212}[no]
        _, bay, span = self.edges[0]
        back, door, w = self.edges[1]
        z = self.base
        # 7 has a deep single-storey extension. Its party wall shares the roof
        # of 5, not the low eave of the bungalow on the far side of the drive.
        if no == "1A":
            self.eave = 5.621
            long_hip(
                self, -1, 12, 3.608, self.eave, 8.385, self.wall, self.role, self.tile
            )
            self.angles.append((math.pi, 0, 9.978))
            for height in (0.812, 3.554):
                self.light(-0.437, 0.111, height, 2.461, 1.373, 3)
            self.angles.pop()
            # Secondary tiled hip is visible over the detached front bow.
            h = self.eave
            a = (bay - 1.958, -0.873, h)
            b = (bay + 1.958, -0.873, h)
            p = (bay, 0.973, h + 1.189)
            v = (bay, 3.15, h + 1.189)
            self.poly([a, b, p], self.tile, "tile")
            for point, sign in ((a, -1), (b, 1)):
                self.poly(
                    [point, (point[0], 2.189, h), v, p][::sign], self.tile, "tile"
                )
            self.box(bay, -0.838, h - 0.076, 3.944, 0.131, 0.132, IVORY, "paint")
        else:
            self.envelope()
        if no in ("1A", "1", "3"):
            for offset, x, width in self.edges:
                self.box(
                    x,
                    offset - 0.039,
                    -1.189,
                    width - 0.031,
                    0.108,
                    4.128 + z,
                    CLAY,
                    "brick",
                )
        self.bay(bay, min(span - 0.218, 3.36), self.eave, plinth=CLAY)
        if no in ("1", "3"):
            # Horizontal tile hanging between the two tiers of the bay.
            for i in range(7):
                self.box(
                    bay, -0.622, z + 2.178 + i * 0.155, 2.201, 0.027, 0.025, CHARCOAL
                )
        self.entry(door, back, 1.19, z, False)
        self.light(door, 0.142 - back, z + 3.369, 1.283, 1.328, 1 if no == "3" else 2)
        if no in ("5", "7"):
            self.box(
                door, back - 0.398, 2.568 + z, w + 0.061, 1.124, 0.221, IVORY, "paint"
            )
            self.box(
                door, back - 0.399, 2.789 + z, w + 0.079, 1.169, 0.062, SLATE, "tile"
            )
            sx = door + (0.804 if no == "5" else -0.801)
            self.box(sx, back - 0.092, z + 1.151, 0.377, 0.158, 0.806, FRAME, "paint")
            self.box(
                sx, back - 0.171, z + 1.206, 0.297, 0.033, 0.695, (73, 84, 89), "glass"
            )
        else:
            # Brick arch and jambs around the raised entrance.
            rad = 0.707
            for i in range(17):
                self.poly(
                    [
                        (
                            door + math.cos(t) * a,
                            back - 0.224,
                            z + 1.691 + math.sin(t) * a,
                        )
                        for t, a in (
                            (i * math.pi / 17, rad),
                            (i * math.pi / 17, rad + 0.156),
                            ((i + 1) * math.pi / 17, rad + 0.156),
                            ((i + 1) * math.pi / 17, rad),
                        )
                    ],
                    CLAY,
                    "brick",
                )
            for side in (-1, 1):
                self.box(
                    door + side * 0.786,
                    back - 0.129,
                    z - 0.485,
                    0.156,
                    0.213,
                    2.176,
                    CLAY,
                    "brick",
                )
            if no == "1A":
                for i in range(18):
                    self.poly(
                        [
                            (door, back - 0.258, z + 1.958),
                            *[
                                (
                                    door + 0.532 * math.cos(t),
                                    back - 0.258,
                                    z + 1.958 + 0.532 * math.sin(t),
                                )
                                for t in (math.pi * i / 18, math.pi * (i + 1) / 18)
                            ],
                        ],
                        IVORY,
                        "paint",
                    )
                self.box(
                    door,
                    back - 0.239,
                    z + 0.741,
                    0.864,
                    0.057,
                    1.021,
                    (88, 100, 96),
                    "glass",
                )
                for offset in (-0.213, 0, 0.213):
                    self.box(
                        door + offset,
                        back - 0.292,
                        z + 0.743,
                        0.034,
                        0.068,
                        1.028,
                        IVORY,
                        "paint",
                    )
                for height in (0.742, 1.043, 1.382, 1.728):
                    self.box(
                        door,
                        back - 0.286,
                        z + height,
                        0.911,
                        0.069,
                        0.038,
                        IVORY,
                        "paint",
                    )
                # Narrow additional glazing bars on the detached house.
                for dz in (0.76, 3.281):
                    for side in (-1, 1):
                        self.box(
                            bay + side * 0.527,
                            -0.723,
                            z + dz,
                            0.034,
                            0.041,
                            1.263,
                            FRAME,
                            "paint",
                        )
                    self.box(
                        bay, -0.725, z + dz + 0.537, 2.196, 0.042, 0.043, FRAME, "paint"
                    )
        if no in ("1", "5"):
            self.chimney(self.shape.bounds[0] + 0.347)

    def raised_bungalow(self):
        """Two pairs above the sloping drives. Entrances are on the flanks."""
        from city_obelisk import hipped

        no = self.frontage_no
        self.number = no
        self.base = {"9": 1.026, "11": 0.918, "13": 0.781, "15": 0.771}[no]
        x, _, r, t = self.shape.bounds
        # Each intersection stops at the party wall. 11 and 15 have lower returns.
        left = no in ("11", "15")
        stop = {"9": t, "11": 10.96, "13": t, "15": 12.016}[no]
        self.eave = {"9": 3.208, "11": 3.128, "13": 3.124, "15": 3.276}[no]
        self.high = {"9": 5.815, "11": 5.862, "13": 6.454, "15": 6.479}[no]
        self.peak = stop / 2
        main = self.shape.intersection(sh.box(-12, -1, 12, stop))
        bounds = (
            x - 0.13 if left else x - 5.451,
            -0.051,
            r + 5.526 if left else r + 0.13,
            stop + 0.027,
        )
        hipped(self, main, bounds, -1.643, self.eave, self.high, self.wall, self.role)
        if t > stop + 0.1:
            prism(
                self,
                self.shape.intersection(sh.box(-12, stop, 12, 22)),
                -1.556,
                3.215,
                self.wall,
                self.role,
                roof=SLATE,
            )
        for y, centre, span in self.edges:
            self.box(
                centre,
                y - 0.083,
                self.eave - 0.161,
                span + 0.119,
                0.331,
                0.164,
                FRAME,
                "paint",
            )
            self.box(
                centre,
                y - 0.227,
                self.eave - 0.014,
                span + 0.169,
                0.117,
                0.091,
                CHARCOAL,
            )
        if no == "9":
            for xx, width in ((-1.365, 2.281), (1.401, 1.633)):
                self.light(xx, 0.126, 1.458, width, 1.395)
        if no == "11":
            self.light(-0.676, 0.089, 1.439, 1.326, 1.359)
            self.light(1.661, 0.093, 1.433, 2.168, 1.373)
            self.box(0.932, 2.971, 3.697, 2.39, 3.243, 2.092, HEATH, "tile")
            self.box(0.932, 2.957, 5.774, 2.575, 3.364, 0.153, IVORY, "paint")
            self.light(0.932, -1.263, 4.062, 2.136, 1.493, 3)
        if no in ("13", "15"):
            _, cx, _ = self.edges[0]
            self.bay(cx, 2.969, self.eave - 0.023, plinth=self.wall)
            depth, outer, _ = self.edges[1]
            self.light(
                outer, (0.015 if no == "15" else 0.104) - depth, 1.473, 1.333, 1.353
            )
            if no == "15":
                # Dark narrow trellis fixed below the outer window.
                for f in (-1, 1):
                    self.box(
                        outer + f * 0.249,
                        depth - 0.157,
                        -0.627,
                        0.042,
                        0.047,
                        1.933,
                        CHARCOAL,
                    )
                for dz in (0.062, 0.67, 1.244):
                    self.box(outer, depth - 0.165, dz, 0.728, 0.045, 0.045, CHARCOAL)
        if no in ("9", "13"):
            # 9 has a painted slate return. 13 shows exposed red brick.
            colour = CLAY if no == "13" else (78, 85, 91)
            material = "brick" if no == "13" else "paint"
            y = self.edges[-1][0]
            for i in range(17):
                l = 0.291 + (i % 2) * 0.154
                if no == "9" and i < 14:
                    # Flush lower paint at the side drive. Avoid projecting
                    # masonry into the narrow access below vehicle height.
                    self.poly(
                        [
                            (r + 0.002, 0.105, -0.71 + i * 0.225),
                            (r + 0.002, 0.432, -0.71 + i * 0.225),
                            (r + 0.002, 0.432, -0.488 + i * 0.225),
                            (r + 0.002, 0.105, -0.488 + i * 0.225),
                        ],
                        colour,
                        "paint",
                    )
                    self.poly(
                        [
                            (r - 0.312, 0.079, -0.716 + i * 0.225),
                            (r, 0.082, -0.716 + i * 0.225),
                            (r, 0.082, -0.497 + i * 0.225),
                            (r - 0.312, 0.079, -0.497 + i * 0.225),
                        ],
                        colour,
                        "paint",
                    )
                    continue
                self.box(
                    r - l * 0.5,
                    y - 0.066,
                    -0.715 + i * 0.225,
                    l + 0.023,
                    0.184,
                    0.221,
                    colour,
                    material,
                )
                self.box(
                    r + 0.036,
                    y + 0.298,
                    -0.72 + i * 0.225,
                    0.072,
                    0.563,
                    0.223,
                    colour,
                    material,
                )
            self.chimney(x + 0.43)
        # Opening to the garden on the longest rear face.
        a, b = max(pairwise(self.q), key=lambda ab: ab[0][0] - ab[1][0])
        self.angles.append((math.atan2(*(b - a)[::-1]), *((a + b) * 0.5)))
        self.light(0, 0.065, 1.157, min(np.linalg.norm(b - a) - 0.367, 2.237), 1.301, 3)
        self.angles.pop()

    def hillside_fifty_five(self):
        # The separate front cap and higher long hip follow the survey break.
        long_hip(
            self,
            -1,
            2.833,
            1.181,
            2.755,
            3.954,
            IVORY,
            "paint",
            (82, 71, 61),
            (136, 62, 45),
        )
        long_hip(
            self,
            2.833,
            22,
            2.928,
            2.693,
            5.095,
            IVORY,
            "paint",
            (82, 71, 61),
            (136, 62, 45),
        )
        b = self.box
        x = -0.369
        red = (136, 62, 45)
        b(x, -0.057, -1.734, 2.728, 0.131, 2.456, red, "brick")
        b(2.242, 2.754, -1.525, 2.413, 0.177, 2.227, red, "brick")
        b(x, -0.135, 2.649, 4.584, 0.338, 0.139, CHARCOAL)
        b(2.241, 2.687, 2.581, 2.551, 0.377, 0.157, CHARCOAL)
        b(2.271, 2.757, 0.714, 1.498, 0.166, 1.685, WHITE)
        self.light(2.27, -2.619, 0.856, 1.264, 1.472)
        # Shallow bow over the stepped approach. Limit its outer edge to
        # keep the projecting trim clear of the generated service lane.
        for a, p in pairwise(
            [(-1.546, -0.111), (-1.279, -0.419), (0.541, -0.419), (0.821, -0.111)]
        ):
            span = math.dist(p, a)
            self.angles.append(
                (
                    math.atan2(p[1] - a[1], p[0] - a[0]),
                    (a[0] + p[0]) * 0.5,
                    (a[1] + p[1]) * 0.5,
                )
            )
            b(0, 0.16, -1.723, span + 0.038, 0.423, 2.487, red, "brick")
            self.light(0, 0.067, 0.823, span - 0.048, 1.509, 3 if span > 1 else 1)
            b(0, -0.093, 2.355, span + 0.091, 0.218, 0.133, WHITE)
            self.angles.pop()
        b(x, -0.262, 2.407, 2.593, 0.614, 0.081, IVORY)
        b(-0.285, 18.236, -0.786, 3.177, 0.078, 2.992, IVORY)
        self.angles.append((math.pi, 0.372, 18.247))
        self.light(0, 0.111, 0.851, 2.052, 1.327, 3)
        self.angles.pop()

        # The lower approach stays clear of the generated service drive.
        # At the bay the walking line must turn right onto the raised apron.
        stone = (126, 119, 105)
        for a, yy in enumerate(np.linspace(-5.747, -2.166, 10)):
            z = self.surface(-0.312, yy)
            top = -1.991 + 0.144 * a
            b(-0.087, yy, z - 0.279, 0.986, 0.399, top - z + 0.279, stone, "stone")
            b(-0.771, yy, z - 0.366, 0.252, 0.412, top - z + 1.005, WHITE)
        # Broad turn under the bow. Earth retained at the front and side.
        b(0.991, -1.004, -1.831, 3.81, 1.937, 1.244, WHITE)
        b(0.996, -1.003, -0.593, 3.813, 1.929, 0.059, stone, "stone")
        b(-0.77, -1.002, -0.748, 0.246, 1.939, 0.779, WHITE)
        b(1.968, 1.287, -1.61, 1.853, 2.737, 1.024, WHITE)
        b(1.97, 1.287, -0.596, 1.851, 2.739, 0.063, stone, "stone")
        # Two short rises to a sheltered side door. Its position is inferred.
        for j in range(2):
            b(
                1.631 - 0.223 * j,
                1.651,
                -0.584,
                0.232,
                1.243,
                0.229 + 0.19 * j,
                ASH,
                "stone",
            )
        b(1.205, 1.653, -0.54, 0.275, 1.201, 0.571, ASH, "stone")
        b(1.072, 1.64, 0.017, 0.117, 0.988, 2.071, IVORY)
        b(1.14, 1.64, 0.087, 0.063, 0.874, 1.941, (91, 83, 74))
        b(1.179, 1.637, 1.317, 0.032, 0.721, 0.6, (69, 85, 95), "glass")
        # Red retaining wall near the driveway, with low silvery shrubs.
        b(1.693, -3.485, -2.486, 2.382, 2.976, 1.17, red, "brick")
        b(1.695, -3.49, -1.34, 2.414, 2.982, 0.081, ASH, "stone")
        b(1.692, -3.492, -1.267, 2.168, 2.746, 0.081, (76, 61, 44))
        for j in range(3):
            for i in range(4):
                x = 0.985 + j * 0.684 + 0.075 * math.sin(j * 1.3 + i * 2.341)
                y = -4.508 + i * 0.654 + 0.084 * math.cos(i + j * 2.43)
                self.pole(
                    x,
                    y,
                    0.397,
                    -1.217,
                    -0.603 + 0.199 * math.sin(2.091 * i + j),
                    [(94, 104, 68), (88, 96, 61), (111, 114, 82)][(i + j) % 3],
                    7,
                )

    def street_hip(self, end, plate, ridge, depth, back, span, cover, low=None):
        """Half-hip against the measured party line, with any lower rear separately."""
        w = self.width * 0.5
        self.eave = plate
        self.high = ridge
        self.peak = depth
        self.tile = cover
        main = self.shape.intersection(sh.box(-6, -1, 6, back))
        if self.n == 68:
            # Keep the lower landing inside the footprint beside the inherited drive.
            main = main.difference(sh.box(0.909, 0, 2.777, 1.841))
            self.box(
                1.843, 1.218, 3.215, 1.888, 1.276, plate - 3.215, self.wall, self.role
            )
        prism(self, main, -1.826, plate, self.wall, self.role, roof=None)
        if low:
            prism(
                self,
                self.shape.intersection(sh.box(-6, back, 6, 19)),
                -1.782,
                low,
                self.wall,
                self.role,
                roof=SLATE,
            )
        inner = -end * w
        outer = end * (w + 0.135)
        r = inner + end * span
        a, b, c, d = (
            (inner, -0.153, plate),
            (outer, -0.153, plate),
            (outer, back + 0.155, plate),
            (inner, back + 0.155, plate),
        )
        p = (inner, depth, ridge)
        q = (r, depth, ridge)
        for face in ([a, b, q, p], [b, c, q], [c, d, p, q]):
            self.poly(face[::end], cover, "tile")
        self.poly([d, a, p][::end], self.wall, self.role)
        self.box(
            0, 0.497, plate - 0.184, self.width + 0.146, 1.342, 0.183, IVORY, "paint"
        )
        self.box(
            outer - end * 0.085,
            back * 0.5,
            plate - 0.149,
            0.168,
            back + 0.299,
            0.144,
            WHITE,
            "paint",
        )
        self.box(
            0,
            back + 0.031,
            plate - 0.127,
            self.width + 0.217,
            0.247,
            0.128,
            IVORY,
            "paint",
        )

    def round_bow(self, cx, width, z, soffit, cover):
        """Glaze both levels of a curved bay in five separate vertical sections."""
        from port_harbour import opening

        count = 5
        points = [
            (cx + width * 0.5 * t, 0.109 - 0.618 * (1 - t * t))
            for t in np.linspace(-1, 1, count + 1)
        ]
        tip = (cx, 1.314, soffit + 0.973)
        for a, b in pairwise(points):
            length = math.dist(a, b)
            self.angles.append(
                (
                    math.atan2(b[1] - a[1], b[0] - a[0]),
                    (a[0] + b[0]) * 0.5,
                    (a[1] + b[1]) * 0.5,
                )
            )
            self.box(
                0,
                0.057,
                -0.882,
                length + 0.046,
                0.153,
                soffit + 0.873,
                self.wall,
                self.role,
            )
            self.box(
                0, -0.041, z + 2.217, length + 0.024, 0.095, 1.072, self.panel, "paint"
            )
            for i in range(2):
                h = z + 0.756 + i * 2.583
                opening(self, 0, 0.058, h, length - 0.055, 1.366, 1, 1, WHITE)
                self.box(0, -0.15, h + 1.032, length, 0.038, 0.048, WHITE)
                self.box(0, -0.107, h - 0.071, length + 0.064, 0.196, 0.081, IVORY)
            if self.n in (2, 68):
                for j in range(7):
                    self.box(
                        0,
                        -0.094,
                        z + 2.279 + j * 0.154,
                        length + 0.012,
                        0.038,
                        0.017,
                        CHARCOAL,
                    )
            self.box(0, -0.033, soffit - 0.164, length + 0.087, 0.238, 0.168, IVORY)
            self.angles.pop()
            self.poly(
                [(a[0], a[1] - 0.187, soffit), (b[0], b[1] - 0.187, soffit), tip],
                cover,
                "tile",
            )

    def bryanston_bend(self):
        n = self.n
        end = 1 if n in (2, 6, 68) else -1
        tile = (116, 86, 66)
        no2 = n == 2
        if no2:
            plate, ridge, depth, cut, span, low = (
                5.719,
                8.499,
                5.617,
                9.803,
                1.231,
                3.312,
            )
        elif n == 68:
            plate, ridge, depth, cut, span, low = (
                5.852,
                8.469,
                5.185,
                9.173,
                1.137,
                2.719,
            )
        else:
            plate, ridge, depth, cut, span, low = (
                22.398 - self.z,
                25.242 - self.z,
                5.517,
                9.58,
                1.229,
                3.169 if n == 4 else 2.247,
            )
            self.base = 17.402 - self.z
        self.street_hip(end, plate, ridge, depth, cut, span, tile, low)
        if n == 68:
            self.box(0, -0.027, -1.374, 1.692, 0.119, 4.267, CLAY, "brick")
        cx = self.centre
        z = self.base
        self.round_bow(cx, min(self.span - 0.154, 3.18), z, plate, tile)
        y, dx, avail = self.edges[1]
        w = min(avail - 0.187, 2.041)
        self.light(dx, 0.071 - y, z + 3.272, 1.498, 1.308, 2)
        if n == 68:
            self.box(dx, 1.771, z, 1.219, 0.206, 2.214, WHITE, "paint")
            self.box(dx, 1.647, z + 0.049, 0.833, 0.049, 2.099, IVORY, "paint")
            self.box(dx, 1.614, z + 0.958, 0.507, 0.031, 0.921, DARK, "glass")
            self.box(dx, 1.606, z + 0.623, 0.321, 0.069, 0.063, CHARCOAL)
            for i in range(3):
                self.box(
                    dx,
                    1.565 - i * 0.213,
                    -0.743,
                    1.263,
                    0.223,
                    0.743 + z - i * 0.159,
                    ASH,
                    "stone",
                )
        else:
            self.entry(dx, y, min(w, 1.51), z, False, drain=False, label=False)
        c = self.wall if n != 68 else CLAY
        b = self.box
        if no2:
            b(dx, y - 0.202, z + 2.218, avail + 0.078, 0.424, 0.196, IVORY)
            b(dx, y - 0.224, z + 2.416, avail + 0.103, 0.458, 0.074, ASH)
            self.angles.append((math.pi / 2, 2.968, 5.954))
            self.light(0.04, 0.068, z + 3.376, 0.864, 0.912, 1)
            self.light(1.936, 0.078, z + 3.322, 0.774, 1.001, 1)
            self.light(0.125, 0.087, z + 0.619, 1.287, 1.132, 2)
            self.angles.pop()
        else:
            rad = 0.813
            for side in (-1, 1):
                b(
                    dx + side * (rad + 0.097),
                    y + (0.736 if n == 68 else -0.179),
                    z - 0.45,
                    0.209,
                    0.513 if n != 68 else 0.661,
                    2.076,
                    c,
                    "brick" if n != 6 else "paint",
                )
            for t, t1 in pairwise(np.linspace(0, math.pi, 19)):
                self.poly(
                    [
                        (
                            dx + s * math.cos(t0),
                            y - (0.067 if n == 68 else 0.438),
                            z + 1.592 + s * math.sin(t0),
                        )
                        for s, t0 in (
                            (rad, t),
                            (rad + 0.203, t),
                            (rad + 0.203, t1),
                            (rad, t1),
                        )
                    ],
                    c,
                    "brick" if n != 6 else "paint",
                )
                if n == 68:
                    self.poly(
                        [
                            (dx + rad * math.cos(a), yy, z + 1.592 + rad * math.sin(a))
                            for a, yy in (
                                (t, y - 0.052),
                                (t1, y - 0.052),
                                (t1, y + 0.562),
                                (t, y + 0.562),
                            )
                        ],
                        c,
                        "paint",
                    )
        b(
            (self.width / 2 - 0.092) * end,
            y + (0.386 if n == 68 else -0.077),
            -0.583,
            0.083,
            0.142,
            plate + 0.436,
            CHARCOAL,
        )
        if n == 68:
            for j in range(12):
                b(
                    2.791,
                    y + 0.049,
                    z + 2.416 + j * 0.209,
                    0.261 + 0.096 * (j % 2),
                    0.179,
                    0.204,
                    CLAY,
                    "brick",
                )
            self.angles.append((math.pi, 0, 9.136))
            self.light(-1.871, 0.047, z + 3.307, 1.034, 1.256, 2)
            self.light(0.674, 0.072, z + 3.282, 1.735, 1.267, 3)
            self.light(-1.439, 0.041, z + 0.572, 1.081, 1.5, 2)
            self.angles.pop()
        if n == 4:
            self.chimney(self.width * 0.5 - 0.533)

    def pale_flats(self):
        """Pebbledash and white casements, with independent end access to upper flats."""
        s = self.side
        high = self.n in (42, 44)
        self.wall = (212, 208, 188)
        self.panel = (184, 172, 157)
        plate = (21.152 if high else 23.238) - self.z
        ridge = (23.459 if high else 25.763) - self.z
        self.street_hip(s, plate, ridge, 4.136, 8.294, 2.697, (102, 85, 73))
        z = (15.628 if high else 17.658) - self.z
        self.base = z
        if self.n == 42:
            self.side_stair()
        else:
            self.paired_flats()
        self.box(
            3.184 * s,
            -0.059,
            z - 0.581,
            0.085,
            0.143,
            plate - z + 0.511,
            CHARCOAL if high else IVORY,
        )
        for i in range(2):
            self.box(
                1.647 * s, -0.12, z + 0.652 + 2.731 * i, 1.745, 0.166, 0.099, IVORY
            )
        if not high:
            self.box(
                -s * 1.762,
                -0.274,
                z + 2.221,
                2.893,
                0.069,
                1.091,
                (179, 173, 162),
                "paint",
            )

    def side_stair(self):
        """The upper entrance to 42A is on the drive facing 40."""
        b = self.box
        z = self.base
        for i in range(2):
            h = z + 0.776 + 2.722 * i
            self.light(-1.662, 0.071, h, 1.391 if i == 0 else 1.833, 1.325, 2)
            self.light(1.731, 0.315, h, 2.633, 1.332, 3)
        b(1.731, -0.092, -0.929, 2.84, 0.411, 5.911, self.panel, "paint")
        self.angles.append((-math.pi * 0.5, -3.422, 4.621))
        self.entry(0, 0, 1.072, z, False, drain=False, label=False)
        from port_harbour import opening

        opening(self, 0, 0.089, z + 2.764, 1.001, 2.008, 1, 1, IVORY)
        self.light(2.924, 0.078, z + 0.82, 0.982, 1.279, 2)
        self.light(2.924, 0.083, z + 3.549, 0.971, 1.111, 2)
        self.angles.pop()
        top = z + 2.721
        land = self.surface(-3.933, 7.993)
        b(-3.915, 4.578, top - 0.177, 1.046, 1.418, 0.188, IVORY, "paint")
        # Painted rail along the exposed face of the lower approach.
        from old_holyrood import beam

        for t in (5.232, 6.421, 7.562):
            b(-4.449, t, land - 0.279, 0.049, 0.053, 1.203, ASH, "paint")
        beam(
            self,
            (-4.449, 5.232, land + 0.913),
            (-4.449, 7.711, land + 0.913),
            0.025,
            ASH,
        )
        for j in range(16):
            u = j / 15
            t = 5.33 + u * 2.592
            h = top - u * (top - land - 0.171)
            b(-3.906, t, land - 0.633, 1.036, 0.177, h - land + 0.633, ASH, "stone")
            b(-4.365, t, land - 0.592, 0.139, 0.177, h - land + 1.502, IVORY, "brick")
        for j in range(3):
            b(-4.371, 4.112 + j * 0.458, top, 0.151, 0.468, 0.326, IVORY, "brick")
            for i in range(3):
                b(
                    -4.371,
                    4.112 + j * 0.458,
                    top + 0.348 + i * 0.171,
                    0.149,
                    0.113,
                    0.176,
                    IVORY,
                    "brick",
                )
        b(-4.371, 4.578, top + 0.863, 0.168, 1.423, 0.109, IVORY)
        b(-4.368, 3.927, land - 0.721, 0.176, 0.167, top - land + 1.672, IVORY, "brick")

    def banded_end(self):
        """The two stepped units below the path, then detached No.47 across it."""
        from old_holyrood import beam
        from port_harbour import opening

        detached = self.n == 47
        flank = self.number == "45A"
        wall = CLAY if detached else self.wall
        red = (151, 77, 56)
        buff = (192, 154, 99)
        dress = red if flank else buff
        tile = (101, 91, 81)
        w = self.width
        b = self.box
        self.base = z = self.surface(0, -0.271) + 0.104
        self.door = mint = (169, 190, 169)
        if detached:
            crown, pitch, mid, front, rake = 8.658, 0.672, 1.759, 8.164, 0.958
            span = 2.447
        else:
            crown, pitch, mid, front, rake = (
                (11.164 if flank else 11.394),
                0.567,
                (-0.03 if flank else -0.361),
                10.257,
                0.937,
            )
            span = min(w / 2, 2.383)
        prism(self, self.shape, -2.219, crown, wall, "brick", 1, 5.761, pitch, tile)
        self.eave = crown - 5.761 * pitch
        prism(
            self,
            sh.box(mid - span, -0.031, mid + span, 4.263),
            self.eave - 0.083,
            front,
            wall,
            "brick",
            0,
            mid,
            rake,
            tile,
        )
        if detached:
            prism(
                self,
                sh.box(-4.203, 6.23, 1.314, 11.193),
                4.472,
                8.534,
                wall,
                "brick",
                0,
                -1.186,
                0.878,
                tile,
            )
        else:
            prism(
                self,
                sh.box(-span, 7.284, span, 11.531),
                self.eave - 0.219,
                front - 0.037,
                wall,
                "brick",
                0,
                0,
                0.888,
                tile,
            )
        if flank:
            # A red flank below the blank verge is distinct from the buff gable.
            b(
                -w / 2 - 0.03,
                5.691,
                -2.052,
                0.128,
                11.352,
                self.eave + 2.076,
                red,
                "brick",
            )
            x0 = -w / 2 - 0.096
            self.poly(
                [
                    (x0, 0.025, self.eave - 0.023),
                    (x0, 5.761, crown),
                    (x0, 11.359, self.eave + 0.091),
                ],
                red,
                "brick",
            )
            for y0, y1, h0, h1 in (
                (-0.196, 5.761, self.eave, crown),
                (5.761, 11.488, crown, self.eave + 0.128),
            ):
                self.poly(
                    [
                        (x0 - 0.039, y0, h0 - 0.193),
                        (x0 - 0.039, y1, h1 - 0.193),
                        (x0 - 0.039, y1, h1 + 0.087),
                        (x0 - 0.039, y0, h0 + 0.087),
                    ][::-1],
                    IVORY,
                    "paint",
                )
            b(
                -w / 2 - 0.138,
                0.267,
                z - 0.633,
                0.117,
                0.126,
                self.eave - z + 0.554,
                IVORY,
            )
            self.flight(beam)

        gx = 1.72 if detached else (-1.03 if flank else 0.956)
        dx = -0.454 if detached else (1.594 if flank else -1.492)
        self.entry(dx, 0, 1.118, z, False, drain=False, label=detached)
        b(gx, -0.098, z - 0.242, 2.583, 0.287, 2.664, CHARCOAL)
        door = (62, 77, 82) if flank else mint
        b(gx, -0.254, z - 0.011, 2.411, 0.063, 2.283, door)
        for j in range(4):
            for i in range(4):
                b(
                    gx + (i - 1.5) * 0.586,
                    -0.296,
                    z + 0.037 + j * 0.554,
                    0.519,
                    0.031,
                    0.493,
                    tuple(v + 14 for v in door),
                )
        b(gx, -0.327, z + 1.087, 0.187, 0.069, 0.078, CHARCOAL)
        b(0, -0.103, z + 2.471, w - 0.072, 0.246, 0.164, dress, "brick")
        b(dx + 0.594, -0.162, z + 1.984, 0.158, 0.208, 0.307, IVORY)
        for s in (-1, 1):
            x = mid + s * span
            x0 = mid
            h = front - span * rake
            self.poly(
                [
                    (x0, -0.19, front + 0.118),
                    (x, -0.19, h + 0.118),
                    (x, -0.19, h - 0.108),
                    (x0, -0.19, front - 0.108),
                ][::-s],
                WHITE,
                "paint",
            )
            for j in range(int((h - z - 2.658) / 0.23)):
                length = 0.291 + 0.137 * (j % 2)
                b(
                    x - s * length / 2,
                    -0.079,
                    z + 2.656 + j * 0.23,
                    length,
                    0.204,
                    0.224,
                    dress,
                    "brick",
                )
        lightx = 1.589 if detached else (1.202 if flank else -1.122)
        upper = z + 2.868
        windoww = 2.236 if detached else 1.448
        opening(
            self, lightx, 0.104, upper, windoww, 2.105, 4 if detached else 2, 1, WHITE
        )
        b(lightx, -0.208, upper + 2.119, windoww + 0.163, 0.159, 0.187, dress, "brick")
        for x in np.linspace(lightx - 0.829, lightx + 0.829, 12):
            b(x, -0.269, upper - 0.045, 0.035, 0.04, 1.098, CHARCOAL)
        b(lightx, -0.268, upper + 1.011, 1.768, 0.088, 0.053, CHARCOAL)
        b(lightx, -0.268, upper - 0.051, 1.768, 0.091, 0.056, CHARCOAL)
        for xx, zz, ww, hh in (
            [
                (-2.319, z + 0.799, 1.284, 1.397),
                (-2.319, z + 3.326, 1.299, 1.446),
                (mid, z + 5.832, 1.673, 1.468),
            ]
            if detached
            else [
                (-lightx, z + 3.432, 1.142, 1.327),
                (-1.109, z + 5.867, 1.304, 1.433),
                (1.109, z + 5.867, 1.302, 1.436),
                (mid, z + 8.526, 1.106, 1.294),
            ]
        ):
            self.light(xx, 0.099, zz, ww, hh, 3 if ww > 1.5 else 2)
            b(xx, -0.136, zz + hh + 0.062, ww + 0.151, 0.169, 0.173, dress, "brick")
        for s in (-1, 1):
            b(
                (w * 0.5 - 0.102) * s,
                -0.111,
                z - 0.652,
                0.092,
                0.091,
                self.eave - z + 0.628,
                IVORY,
            )
        self.angles.append((math.pi, 0, 11.187 if detached else 11.494))
        for i in range(2):
            self.light(1.088, 0.075, z + 0.844 + 2.693 * i, 1.371, 1.313, 2)
        self.angles.pop()
        if detached:
            self.angles.append((math.pi, -1.198, 11.124))
            self.light(0, 0.068, z + 5.968, 1.391, 1.448, 2)
            self.angles.pop()

    def flight(self, beam):
        """Eight shallow treads. Keep a clear line between the low cheek and rail."""
        b = self.box
        start = -3.278
        left = -5.849
        right = -3.83
        concrete = (162, 155, 138)
        bright = (183, 186, 178)
        for i in range(8):
            y = start + 0.395 * (i + 0.5)
            h = self.surface(-4.852, y + 0.172) + 0.119
            b(-4.849, y, h - 0.516, 2.092, 0.399, 0.513, concrete, "stone")
            b(left, y, h - 0.613, 0.216, 0.397, 1.364, CLAY, "brick")
            b(left, y, h + 0.751, 0.239, 0.39, 0.075, HEATH, "brick")
        pts = []
        for y in (-3.226, -1.565, -0.064):
            h = self.surface(right, y)
            self.pole(right, y, 0.032, h - 0.241, h + 1.117, bright, 8)
            pts.append((right, y, h + 1.115))
        for a, b1 in pairwise(pts):
            beam(self, a, b1, 0.037, bright)
        h = self.surface(-5.435, -3.757)
        self.pole(-5.435, -3.757, 0.091, h - 0.238, h + 0.894, CHARCOAL)
        self.pole(-5.435, -3.757, 0.095, h + 0.85, h + 0.895, IVORY)

    def generate(self):
        if self.n in (45, 47):
            return self.banded_end()
        if self.n in (2, 4, 6, 68):
            return self.bryanston_bend()
        if self.n in (29, 31, 42, 44):
            return self.pale_flats()
        if self.n == 55:
            return self.hillside_fifty_five()
        if self.frontage_no in ("1A", "1", "3", "5", "7"):
            return self.lower_pair()
        if self.frontage_no in ("9", "11", "13", "15"):
            return self.raised_bungalow()
        if self.terrace:
            self.townhouse()
        else:
            self.envelope()
            if self.flat:
                self.paired_flats()
            elif self.n in (22, 24, 47):
                self.detached()
            else:
                self.house()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
