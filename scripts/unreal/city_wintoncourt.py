"""West side of Kingsway. Fit the two roof groups separately from the tree crowns.
Use the December 2017 walk for the hall and oriel. Garage elevations remain provisional.
"""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, DARK, FRAME, IVORY, REPORT, SLATE, House
from city_westplots import roof
from precinct_gallery import sign
from precinct_north import frame, rod
from special_sites import Site
from west_gate import prism
from west_high import win

STUDY = json.loads(Path("studies/city-pass/wintoncourt.json").read_bytes())
KEYS = REPLACE = set(STUDY)
GREY = (145, 143, 136)
SAND = (184, 155, 117)
STOCK = (150, 88, 67)
PAINT = (204, 197, 176)
BLUE = (65, 88, 106)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


def outlines():
    return {k: r["outline"][0] for k, r in rows().items()}


STONE = (184, 168, 141)
ARCH = (130, 73, 56)
BROWN = (71, 51, 40)
LEAD = (57, 63, 66)
SMOKE = (81, 91, 97)
GLINT = (192, 183, 161)
IRON = (46, 50, 54)
RUSSET = (144, 63, 45)
GREEN = (23, 70, 47)


def head(m, x, z, w, h, d, c, depth, pointed=True):
    """Extruded arch moulding with the return face tucked into the brickwork."""
    t = np.linspace(-1, 1, 13)
    scale = (1 - abs(t) ** 1.55) if pointed else np.sqrt(np.maximum(0, 1 - t * t))
    vertices = np.stack([x + t * w / 2, z + h * scale], axis=1)
    for a, b in pairwise(vertices):
        points = [
            (a[0], -d, a[1]),
            (b[0], -d, b[1]),
            (b[0], -d, b[1] + depth),
            (a[0], -d, a[1] + depth),
        ]
        m.poly(points, c, "ashlar")
        for i in (0, 2):
            u, v = points[i], points[i + 1]
            m.poly([u, (u[0], -0.01, u[2]), (v[0], -0.01, v[2]), v], c, "ashlar")


def lancet(m, x, z, w, h, pane=GLINT):
    """Painted upper panels, darker lower leaded glazing, stepped brick hood."""
    r = w * 0.294
    top = z + h - r
    m.box(x, -0.068, z, w + 0.076, 0.155, h - r + 0.028, BROWN)
    m.box(x, -0.156, z + 0.049, w - 0.041, 0.044, (h - r) * 0.471, SMOKE, "glass")
    m.box(
        x, -0.156, z + (h - r) * 0.491, w - 0.041, 0.044, (h - r) * 0.509, pane, "paint"
    )
    m.poly(
        [
            (x - w / 2, -0.183, top),
            (x + w / 2, -0.183, top),
            (x, -0.183, top + r + 0.013),
        ],
        pane,
        "paint",
    )
    head(m, x, top - 0.036, w, r, 0.213, BROWN, 0.087)
    head(m, x, top + 0.074, w + 0.142, r, 0.254, ARCH, 0.131)
    for s in [-1, 1]:
        m.box(x + s * w * 0.499, -0.187, z, 0.058, 0.099, top - z + 0.037, BROWN)
        m.box(
            x + s * (w * 0.5 + 0.103),
            -0.121,
            z - 0.074,
            0.132,
            0.266,
            top - z + 0.157,
            STOCK,
            "brick",
        )
    if h > 2.5:
        m.box(x, -0.193, z + (h - r) * 0.74, w, 0.053, 0.072, BROWN)
    m.box(x, -0.121, z - 0.13, w + 0.28, 0.329, 0.119, STONE, "ashlar")


def railing(m, a, b):
    n = max(1, round((b - a) / 4.5))
    post = np.linspace(a, b, n + 1)
    for x in post:
        m.box(x, -0.818, -0.607, 0.357, 0.353, 1.549, STOCK, "brick")
        m.box(x, -0.818, 0.915, 0.395, 0.397, 0.091, LEAD)
    for l, r in pairwise(post):
        mid = (l + r) * 0.5
        m.box(mid, -0.842, -0.628, r - l - 0.21, 0.226, 0.749, ARCH, "brick")
        m.box(mid, -0.842, 0.117, r - l - 0.255, 0.246, 0.06, LEAD)
        for z in (0.219, 0.726):
            m.box(mid, -0.857, z, r - l - 0.228, 0.057, 0.045, IRON)
        for x in np.linspace(l + 0.247, r - 0.247, round((r - l) / 0.167)):
            m.box(x, -0.851, 0.146, 0.024, 0.036, 0.695, IRON)


def title(m, x, d, z, w):
    m.box(x, -d, z - 0.218, w, 0.081, 0.441, IVORY)
    sign(m, "Kingsland", x, d + 0.046, z + 0.076, w - 0.116, 0.157, BLUE)
    sign(m, "Community Centre", x, d + 0.046, z - 0.103, w - 0.095, 0.098, LEAD)


class Lot(House):
    def __init__(self, row, d):
        Site.__init__(self, 0, 0, row["ground"])
        self.frame = FRAME
        ring = np.asarray(row["outline"][0])
        a, b = ring[d["edge"] : d["edge"] + 2]
        self.w = w = frame(self, a, b)
        self.u = (b - a) / w
        self.v = np.array([-self.u[1], self.u[0]])
        self.origin = (a + b) * 0.5
        self.q = (ring - self.origin) @ np.stack([self.u, self.v]).T
        self.shape = sh.Polygon(self.q)
        self.high = d["ridge"] - self.z
        self.pitch = d["pitch"]
        self.light_doors = d.get("panelled", False)

    def garage(self, count):
        w = self.w
        h = self.high
        pitch = self.pitch
        b = self.box
        roof(self, self.shape, -1.156, lambda x, y: h + y * pitch, SAND, GREY, "brick")
        b(0, -0.041, h - 0.116, w + 0.136, 0.18, 0.159, SLATE)
        b(0, -0.086, h - 0.077, w + 0.149, 0.21, 0.058, ASH)
        if self.light_doors:
            b(0, -0.165, h - 0.205, w + 0.061, 0.101, 0.197, STONE, "ashlar")
        if count == 0:
            b(-1.082, -0.068, -0.62, 1.256, 0.19, 2.939, BLUE, "paint")
            b(1.236, -0.046, 1.168, 1.607, 0.129, 0.582, DARK)
            for i in range(6):
                b(1.236, -0.133, 1.21 + i * 0.088, 1.568, 0.094, 0.039, GREY)
            return
        step = w / count
        for j in range(count):
            x = (j + 0.5 - count * 0.5) * step
            ground = min(self.surface(x, -0.284), h - 2.026)
            colour = [(102, 105, 99), (98, 104, 105), (119, 125, 120), (76, 94, 99)][
                (j + int(w * 3)) % 4
            ]
            if self.light_doors:
                colour = [(202, 203, 195), (190, 193, 192), (198, 198, 195)][j % 3]
            b(x, -0.044, ground - 0.208, step - 0.154, 0.149, h - ground + 0.08, DARK)
            b(
                x,
                -0.124,
                ground - 0.07,
                step - 0.25,
                0.075,
                h - ground - 0.142,
                colour,
                "paint",
            )
            if self.light_doors:
                for i in range(1, 8):
                    b(
                        x,
                        -0.165,
                        ground + i * (h - ground - 0.223) / 8,
                        step - 0.285,
                        0.042,
                        0.024,
                        (150, 154, 154),
                    )
                b(x, -0.194, ground + (h - ground) * 0.548, 0.061, 0.071, 0.115, DARK)
                b(x, -0.19, ground - 0.06, step - 0.249, 0.047, 0.112, SLATE)
                continue
            for i in range(8):
                b(
                    x + (i - 3.5) * (step - 0.26) / 8,
                    -0.165,
                    ground + 0.022,
                    0.043,
                    0.042,
                    h - ground - 0.242,
                    tuple(c + 16 for c in colour),
                )
            b(x, -0.198, ground + 0.783, 0.184, 0.063, 0.048, DARK)
            b(x, -0.185, ground - 0.06, step - 0.249, 0.047, 0.112, SLATE)
        for x in np.linspace(-w / 2, w / 2, count + 1):
            b(
                x,
                -0.066,
                -0.46,
                0.235 if self.light_doors else 0.149,
                0.227,
                h + 0.346,
                PAINT,
                "paint",
            )
        for direction in (-1, 1):
            self.pole(
                direction * (w * 0.5 - 0.014),
                -0.183,
                0.047,
                -0.466,
                h - 0.153,
                SLATE,
                7,
            )

    def steep(self):
        # The broad elevation is the north gable, facing Winton Street.
        prism(
            self,
            self.shape,
            -1.206,
            self.high,
            STOCK,
            "brick",
            0,
            -0.416,
            self.pitch,
            (91, 90, 89),
        )
        b = self.box
        for i, (a, bp) in enumerate(pairwise(self.q)):
            w = frame(self, a, bp)
            if i == 2:
                self.gable()
                self.porch()
            elif i == 0:
                for x in (-3.03, 0.029, 2.98):
                    self.light(x, 0.07, 1.259, 1.284, 1.906)
            elif i == 1:
                for x in np.linspace(-7.48, 7.48, 6):
                    for u in [-0.628, 0, 0.628]:
                        lancet(self, x + u, 1.356, 0.502, 1.88, SMOKE)
                    head(self, x, 3.312, 2.012, 0.324, 0.152, ARCH, 0.144)
                for x in np.linspace(-8.976, 8.976, 7):
                    b(x, -0.115, -0.67, 0.469, 0.403, 5.08, STOCK, "brick")
                    b(x, -0.118, 1.071, 0.478, 0.457, 0.062, LEAD)
                    b(x, -0.091, 4.389, 0.421, 0.295, 0.767, ARCH, "brick")
                for x in (4.43, 7.53):
                    sign(self, "PRIVATE", x, 0.058, 0.871, 1.137, 0.218, IVORY)
                z = self.high - abs(a[0] + 0.416) * self.pitch
                b(0, -0.06, z - 0.076, w, 0.254, 0.099, LEAD)
                self.pole(w * 0.5 - 0.328, -0.17, 0.067, -0.503, z, IRON, 7)
            self.angles.pop()

    def gable(self):
        b = self.box
        x = 0.394
        for u in (-0.691, 0, 0.691):
            lancet(self, x + u, 2.874, 0.601, 4.109 if not u else 3.944)
        for s in (-1, 1):
            lancet(self, x + s * 1.772, 2.874, 0.689, 3.087)
            for u, z in ((1.216, 3.716), (2.367, 3.019)):
                b(x + s * u, -0.121, 2.661, 0.308, 0.371, z, ARCH, "brick")
                b(x + s * u, -0.191, 2.644, 0.326, 0.308, 0.173, STONE, "ashlar")
            b(x + s * 2.386, -0.101, -0.511, 0.379, 0.316, 3.137, STOCK, "brick")
            b(x + s * 2.386, -0.1, 5.665, 0.425, 0.291, 0.115, STONE)
        head(self, x, 5.703, 4.717, 1.446, 0.312, ARCH, 0.201)
        head(self, x, 5.921, 4.75, 1.422, 0.236, STONE, 0.064)
        for u in [0.439, 2.577]:
            b(0, -0.055, u, 10.408, 0.164, 0.073, LEAD if u < 1 else STONE)
        # Red brick parapet over a narrow pale kneeler at either end.
        for side in (-1, 1):
            edge = 5.22 * side
            h = self.high - abs(edge - x) * self.pitch
            rod(self, (edge, -0.039, h), (x, -0.039, self.high + 0.041), 0.086, ARCH)
            b(edge * 0.972, -0.043, h - 0.192, 0.369, 0.349, 0.181, STONE, "ashlar")
        b(x, -0.152, 0.534, 1.291, 0.221, 0.613, STONE, "ashlar")
        b(x, -0.152, 1.145, 1.392, 0.237, 0.077, BROWN)
        title(self, x, 0.098, 1.672, 1.176)
        b(3.713, -0.083, 1.013, 1.431, 0.191, 1.102, IVORY)
        for u in (-0.334, 0.334):
            b(3.714 + u, -0.179, 1.045, 0.633, 0.072, 1.021, IRON)
        b(3.717, -0.115, 3.502, 0.376, 0.245, 0.495, IRON)
        b(3.717, -0.225, 3.527, 0.276, 0.059, 0.394, GREEN)
        for j in range(6):
            b(x, -0.099, 8.47 + j * 0.086, 0.281, 0.179, 0.048, LEAD)
        b(5.004, -0.162, -0.592, 0.616, 0.624, 6.697, STOCK, "brick")
        b(5.004, -0.167, 6.09, 0.649, 0.656, 0.101, LEAD)
        railing(self, -4.896, 4.488)

    def porch(self):
        # Matching the 2.19 m surveyed gap, raised central roof falls to a 6.91 m ODN passage.
        p = STUDY["way/189141397"]["additional_solid_rings"][0]
        site = (np.array(p) - self.origin) @ np.stack([self.u, self.v]).T
        site = (site - self.q[2:4].mean(0)) @ np.array([[-1, 0], [0, -1]])
        poly = sh.Polygon(site)
        for lo, hi, h in [(-1, 4.611, 4.239), (4.611, 12, 2.517)]:
            shape = poly.intersection(sh.box(4, lo, 9, hi))
            prism(
                self,
                shape,
                -0.624,
                h,
                STOCK,
                "brick",
                0,
                6.323 if lo < 0 else None,
                0.763,
                LEAD,
            )
        x = 6.339
        b = self.box
        b(x, -0.082, -0.417, 1.734, 0.167, 2.615, BROWN)
        for s in (-1, 1):
            b(x + s * 0.416, -0.15, -0.378, 0.82, 0.093, 2.399, RUSSET, "paint")
            b(x + s * 0.946, -0.201, -0.57, 0.321, 0.542, 2.652, STOCK, "brick")
            b(x + s * 0.952, -0.287, 0.113, 0.34, 0.396, 0.114, LEAD)
            b(x + s * 0.983, -0.455, 1.281, 0.293, 0.099, 0.202, (31, 81, 145))
        b(x + 0.084, -0.194, 0.492, 0.081, 0.06, 0.196, IVORY)
        b(x, -0.056, 2.05, 1.557, 0.146, 0.293, IVORY)
        self.poly(
            [
                (x - 0.813, -0.112, 2.334),
                (x + 0.813, -0.112, 2.334),
                (x, -0.112, 2.588),
            ],
            IVORY,
            "ashlar",
        )
        sign(self, "KINGSLAND", x, 0.153, 2.286, 0.849, 0.081, IRON)
        sign(self, "COMMUNITY CENTRE", x, 0.153, 2.157, 1.247, 0.079, IRON)
        head(self, x, 2.128, 2.109, 0.46, 0.487, ARCH, 0.227)
        head(self, x, 2.376, 2.11, 0.452, 0.426, STONE, 0.072)
        b(x, -0.153, 2.897, 0.713, 0.344, 0.924, STONE, "ashlar")
        b(x, -0.342, 3.051, 0.518, 0.062, 0.65, BROWN)
        for j, t in enumerate(["HOLY", "TRINITY", "MISSION"]):
            sign(self, t, x, 0.382, 3.548 - 0.178 * j, 0.479, 0.101, IVORY)
        for s in (-1, 1):
            rod(self, (x, -0.116, 4.251), (x + 1.098 * s, -0.116, 3.423), 0.066, LEAD)

    def corner(self):
        # A short hip on the north and west returns, not a square slab.
        rim = 10.872 - self.z
        prism(self, self.shape, -1.361, rim, STOCK, "brick", roof=None)
        for a, b in pairwise(self.q):

            def ridge(t):
                return np.clip(t[0], -4.081, 4.527), 3.831, self.high

            aa, bb = ridge(a), ridge(b)
            self.poly([(*a, rim), (*b, rim), bb], SLATE, "tile")
            if abs(aa[0] - bb[0]) > 0.02:
                self.poly([(*a, rim), bb, aa], SLATE, "tile")

        for i in [0, 2, 8]:
            a, end = self.q[i : i + 2]
            w = frame(self, a, end)
            put = self.box
            if i == 0:
                for x in np.linspace(-6.614, 6.614, 5):
                    self.light(x, 0.057, 0.976, 1.658, 1.339)
                    self.light(x, 0.058, 3.671, 1.409, 1.355)
            else:
                put(0, -0.052, -0.48, w, 0.182, 0.536, ARCH, "brick")
                for z in (2.837, 4.64):
                    put(0, -0.031, z, w, 0.148, 0.062, STONE, "ashlar")
                if i == 2:
                    for u in [-6.36, -2.223, 2.281, 6.45]:
                        put(u, -0.077, -0.651, 0.427, 0.317, 6.64, STOCK, "brick")
                        put(u, -0.099, 2.812, 0.454, 0.346, 0.096, STONE)
                    for x in [-4.335, 0.064, 4.307]:
                        self.casement(x, 0.619, 2.56, 2.036, 3)
                        self.casement(
                            x,
                            4.092 if x != 0.064 else 3.985,
                            2.324 if x != 0.064 else 1.64,
                            1.738,
                            3 if x != 0.064 else 2,
                        )
                        if x == 0.064:
                            for a1, a2 in pairwise(np.linspace(0, np.pi, 13)):
                                self.poly(
                                    [
                                        (x, -0.323, 2.786),
                                        (
                                            x + 1.488 * np.cos(a1),
                                            -0.323,
                                            2.779 + 0.801 * np.sin(a1),
                                        ),
                                        (
                                            x + 1.488 * np.cos(a2),
                                            -0.323,
                                            2.779 + 0.801 * np.sin(a2),
                                        ),
                                    ],
                                    STONE,
                                    "ashlar",
                                )
                            head(
                                self, x, 2.773, 2.963, 0.801, 0.392, IVORY, 0.196, False
                            )
                            put(x, -0.121, 3.383, 0.359, 0.512, 0.486, STONE, "ashlar")
                        else:
                            put(x, -0.224, 5.884, 2.857, 0.702, 0.158, LEAD)
                    railing(self, -6.345, 6.237)
                    self.pole(2.619, -0.196, 0.073, -0.35, 6.074, IRON, 7)
                else:
                    self.casement(-0.335, 0.917, 2.09, 1.418, 2)
                    put(1.18, -0.054, 4.452, 1.834, 0.379, 2.417, STOCK, "brick")
                    self.casement(1.18, 4.496, 1.209, 1.958, 2, 0.373)
                    put(1.18, -0.181, 6.667, 2.172, 0.831, 0.146, LEAD)
                    put(1.18, -0.181, 6.804, 2.033, 0.769, 0.103, SLATE)
                    self.pole(-2.747, -0.156, 0.052, -0.35, 5.949, IRON, 7)
                for x in np.arange(-w * 0.47, w * 0.47, 0.237):
                    put(x, -0.099, rim - 0.322, 0.076, 0.316, 0.198, ARCH, "brick")
            put(0, -0.054, rim - 0.137, w, 0.348, 0.148, SLATE)
            self.angles.pop()
        self.box(-1.93, 3.33, 6.918, 1.076, 0.643, 2.413, STOCK, "brick")
        self.box(-1.93, 3.33, 9.265, 1.167, 0.723, 0.184, LEAD)
        frame(self, self.q[4], self.q[7])
        self.oriel()
        self.angles.pop()

    def casement(self, x, z, w, h, n, d=0.156):
        self.box(x, -d + 0.114, z - 0.067, w + 0.347, 0.337, h + 0.346, STONE, "ashlar")
        win(self, x, z, w, h, n, 2, IVORY, d + 0.119, SMOKE)
        for j in range(1, n):
            self.box(
                x + (j / n - 0.5) * w,
                -d - 0.092,
                z - 0.015,
                0.128,
                0.201,
                h + 0.123,
                STONE,
                "ashlar",
            )
        self.box(x, -d - 0.037, z + h + 0.091, w + 0.441, 0.211, 0.186, STONE, "ashlar")

    def oriel(self):
        b = self.box
        b(0, -0.157, -0.516, 2.159, 1.198, 6.513, STOCK, "brick")
        b(0, -0.747, -0.361, 1.351, 0.171, 2.367, GREEN)
        arc = np.linspace(0, np.pi, 15)
        for a, c in pairwise(arc):
            self.poly(
                [
                    (0, -0.83, 1.99),
                    (0.692 * np.cos(a), -0.83, 1.99 + 0.515 * np.sin(a)),
                    (0.692 * np.cos(c), -0.83, 1.99 + 0.515 * np.sin(c)),
                ],
                GREEN,
                "paint",
            )
        b(0, -0.845, -0.14, 0.036, 0.049, 2.603, (15, 46, 32))
        for s in [-1, 1]:
            x = s * 0.817
            b(x, -0.765, -0.513, 0.307, 0.288, 2.492, IVORY, "ashlar")
            b(x, -0.775, -0.414, 0.376, 0.317, 0.752, STONE, "ashlar")
            b(x, -0.831, 1.784, 0.389, 0.318, 0.247, STONE, "ashlar")
            b(x, -0.846, 1.978, 0.415, 0.323, 0.127, IVORY, "ashlar")
            for u in (-0.093, 0, 0.093):
                b(x + u, -0.986, 1.861, 0.055, 0.073, 0.128, IVORY)
        head(self, 0, 1.934, 1.673, 0.546, 0.931, IVORY, 0.294, False)
        title(self, 0, 0.824, 3.019, 1.649)
        # Faceted projecting stone apron with three painted shields.
        ring = np.array(
            [
                [-0.971, -0.494],
                [-0.847, -1.031],
                [-0.364, -1.443],
                [0.358, -1.443],
                [0.852, -1.019],
                [0.978, -0.501],
            ]
        )
        for i, (a, c) in enumerate(pairwise(ring)):
            w = frame(self, a, c)
            b(0, 0.281, 3.586, w + 0.024, 0.791, 2.85, STONE, "ashlar")
            b(0, -0.032, 3.516, w + 0.061, 0.276, 0.112, IVORY)
            b(0, -0.041, 4.276, w + 0.062, 0.289, 0.069, IVORY)
            if 1 <= i <= 3:
                col = ((186, 120, 120), IVORY, (62, 88, 129))[i - 1]
                self.poly(
                    [
                        (-0.243, -0.148, 4.173),
                        (-0.249, -0.148, 3.819),
                        (0, -0.148, 3.679),
                        (0.249, -0.148, 3.819),
                        (0.243, -0.148, 4.173),
                    ],
                    col,
                    "paint",
                )
            win(self, 0, 4.503, w - 0.137, 1.759, 1, 2, IVORY, 0.244, SMOKE)
            b(0, 0.063, 6.327, w + 0.074, 0.474, 0.296, STONE, "ashlar")
            b(0, 0.039, 6.613, w + 0.143, 0.582, 0.109, SLATE)
            self.angles.pop()
        for a, c in pairwise(ring):
            self.poly([(*a, 6.728), (*c, 6.728), (0, -0.528, 6.826)], SLATE, "tile")
            self.poly([(*c, 3.536), (*a, 3.536), (0, -0.509, 3.154)], STONE, "ashlar")


def build(m, key):
    d = STUDY[key]["design"]
    p = Lot(rows()[key], d)
    if d["bays"] >= 0:
        p.garage(d["bays"])
    elif d["bays"] == -1:
        p.steep()
    else:
        p.corner()
    for role, parts in p.parts.items():
        m.parts[role].extend(parts)


def blockers():
    return []
