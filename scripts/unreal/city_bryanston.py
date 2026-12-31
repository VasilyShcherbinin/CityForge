"""Numbered houses on Bryanston Road, regenerated from OSM bays and EA roof cells.

The road turns twice. The local frame follows each long party wall and the
house-specific approach. Dormer and garage forms on the steep return are
separate from the two-storey rows. Dimensions are ENU metres relative to
each original ground datum. The accompanying register records the source
of every finish and distinguishes photographed and measured properties.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from old_landmarks import tube
from port_harbour import opening
from precinct_north import logo
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/bryanston.json")
REPORT = Path("runs/v2/glb/CityForge/report.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)
IVORY = (229, 224, 209)
WHITE = (233, 232, 222)
HEATH = (146, 86, 59)
HONEY = (161, 111, 76)
TAN = (178, 153, 121)
CLAY = (154, 81, 55)
CHARCOAL = (62, 57, 55)
BLUE = (52, 76, 83)
ASH = (166, 153, 137)
SLATE = (78, 73, 67)
TILES = (118, 79, 58)
FRAME = (224, 223, 215)
DARK = (47, 42, 38)
BRASS = (167, 133, 80)
COLOURS = {
    "buff": TAN,
    "cream": IVORY,
    "red": CLAY,
    "brown": HEATH,
    "pale": (200, 192, 175),
    "coral": (175, 93, 70),
    "white": WHITE,
    "grey": (146, 143, 146),
    "blue": BLUE,
    "honey": HONEY,
    "plum": (97, 59, 52),
    "dark": CHARCOAL,
    "green": (58, 90, 71),
    "buffbrick": (168, 126, 87),
}


@lru_cache(maxsize=1)
def survey():
    data = json.loads(REPORT.read_bytes())
    return {r["id"]: r for r in data["extension"] if r["id"] in KEYS}, np.asarray(
        data["terrain"]["cm"]
    ) * 0.01


def frame_for(row, number):
    """Return the local ring, street tangent, inward normal and origin."""
    p = np.asarray(row["outline"][0])
    o = np.array(sh.Polygon(p).centroid.coords[0])
    e = np.diff(p, axis=0)
    # At the cul-de-sac the House 41 and 52 extensions can be longer than a bay.
    v = e[np.argmax(np.linalg.norm(e, axis=1))]
    v = v / np.linalg.norm(v)
    if v @ (o - row["eye"]) < 0:
        v = -v
    if number in {"52", "73A", "73B", "73C"}:
        v = np.array([-v[1], v[0]])
    if number == "63":
        v = np.array([v[1], -v[0]])
    u = np.array([v[1], -v[0]])
    axes = np.array([u, v]).T
    xy = (p - o) @ axes
    o += xy[:, 1].min() * v + (xy[:, 0].min() + xy[:, 0].max()) / 2 * u
    return (p - o) @ axes, u, v, o


@lru_cache(maxsize=1)
def raster():
    base = Path("studies/ocean-village")
    with (
        np.load(base / "osm/profiles.npz") as h,
        np.load(base / "elevation/terrain.npz") as g,
    ):
        return h["heights"].astype(float), g["cm"].astype(float)


def roof(row, number, q, v, o):
    """Fit the main ridge, pitch and rear cutoff on the valid 1 m cells."""
    heights, ground = raster()
    outline = sh.Polygon(row["outline"][0])
    a, b, c, d = outline.bounds
    x, y = np.meshgrid(
        np.arange(np.floor(a), np.ceil(c)) + 0.5,
        np.arange(np.floor(b), np.ceil(d)) + 0.5,
    )
    mask = sh.contains_xy(outline.buffer(-0.65), x, y)
    col = (x[mask] + 2240).astype(int)
    line = (1600 - y[mask]).astype(int)
    h = (heights[line, col] + ground[line, col]) / 100 - row["ground"]
    t = (np.c_[x[mask], y[mask]] - o) @ v
    valid = (t > 0) & (heights[line, col] != -32768)
    h, t = h[valid], t[valid]
    single = number in {
        "47",
        "48",
        "54",
        "55",
        "63",
        "64",
        "65",
        "66",
        "67",
        "68",
        "69",
        "70",
        "71",
        "72",
        "72A",
        "73",
        "73A",
        "73B",
        "73C",
    }
    depth = float(q[:, 1].max())
    options = []
    for end in [depth, *[i for i in (8.9, 9.5, 10.5, 11.5, 13, 15) if i < depth - 1.5]]:
        rear = np.clip(np.median(h[t > end]) if (t > end).any() else 3, 2.15, 5.2)
        for pitch in (0.29, 0.41, 0.53, 0.64):
            for ridge in (end * 0.47, end * 0.54, end * 0.60):
                drop = abs(t - ridge) * pitch
                high = np.median((h + drop)[t <= end])
                high = np.clip(
                    high,
                    (2.25 if single else 5.25) + pitch * ridge,
                    (5.3 if single else 6.51) + pitch * ridge,
                )
                err = abs(np.where(t > end, rear, high - drop) - h)
                score = (
                    np.mean(err.clip(0, 4))
                    + 0.07 * (end < depth)
                    + 0.12 * abs(pitch - 0.48)
                    + 0.06 * abs(ridge - end * 0.51)
                )
                options.append((score, end, ridge, pitch, high, rear))
    _, end, ridge, pitch, high, rear = min(options)
    return end, ridge, pitch, high, rear


class House(Site):
    def __init__(self, row, spec):
        self.number = n = row["address"].split()[0]
        self.index = int(n.rstrip("ABC"))
        q, self.u, self.v, self.origin = frame_for(row, n)
        super().__init__(*self.origin, row["ground"], math.atan2(self.u[1], self.u[0]))
        self.rng = np.random.default_rng(int(row["id"][4:]))
        self.shape = sh.Polygon(q)
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            row, n, q, self.v, self.origin
        )
        self.eave = self.high - self.peak * self.pitch
        self.wall, self.panel, self.door = [COLOURS[c] for c in spec["finish"]]
        self.role = (
            "brick"
            if spec["finish"][0] in ("brown", "red", "honey", "buffbrick", "coral")
            else "paint"
        )
        self.tile = TILES if spec["tiles"] == "red" else SLATE
        self.frame = (111, 56, 40) if n == "95" else FRAME
        self.q = q
        self.single = self.eave < 5.2
        self.offset = 0
        edge = q[q[:, 1] < 0.19, 0]
        self.centre = (edge.min() + edge.max()) * 0.5
        self.span = edge.max() - edge.min()
        self.base = 0

    def surface(self, x, y):
        east, north = self.origin + x * self.u + y * self.v
        u, v = (east + 2240) / 8, (1600 - north) / 8
        i, j = int(u), int(v)
        u, v = u - i, v - j
        g = survey()[1]
        return (
            g[j, i] * (1 - max(u, v))
            + g[j + 1, i + 1] * min(u, v)
            + g[j, i + 1] * max(0, u - v)
            + g[j + 1, i] * max(0, v - u)
            - self.z
        )

    def end_return(self):
        # At 63 the 1 m section is bimodal. The pitched end of the
        # semidetached pair stands above a wide flat one-storey annex.
        tall = sh.box(-12, -1, -1.484, 9.32)
        loft = self.shape.intersection(tall)
        annex = self.shape.difference(tall)
        prism(self, loft, -1.47, 8.392, self.wall, self.role, 1, 4.341, 0.536, self.tile)
        prism(self, annex, -1.59, 2.925, IVORY, "paint", roof=SLATE)
        self.single = False
        self.eave = 6.064
        self.bay(self.centre, 2.879, self.eave)
        self.entry(-2.269, 0.815, 1.274, 0.073)
        self.light(-2.247, -0.757, 3.511, 1.177, 1.385)
        self.light(3.967, -0.736, 0.741, 2.736, 1.484, 3)
        self.box(0.866, 0.692, -0.277, 3.318, 0.185, 2.584, DARK)
        for i in range(10):
            self.box(
                0.866, 0.572, 0.01 + 0.214 * i, 3.167, 0.081, 0.204, IVORY, "paint"
            )
        self.box(2.601, 0.584, 2.685, 8.133, 0.294, 0.221, DARK)
        self.box(-5.474, 4.312, 7.89, 0.785, 0.829, 1.437, CLAY, "brick")

    def envelope(self):
        front = self.shape.intersection(sh.box(-30, -2, 30, self.cut))
        prism(
            self,
            front,
            -1.59,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        if self.cut < self.shape.bounds[3] - 0.1:
            low = self.shape.intersection(sh.box(-30, self.cut, 30, 30))
            prism(self, low, -1.59, self.back, self.wall, self.role, roof=SLATE)
        # Place the garden lights on the longest returning rear edge.
        rear = max(
            ((a, b) for a, b in pairwise(self.q) if (a - b)[0] > 0.6),
            key=lambda ab: ab[0][0] - ab[1][0],
        )
        a, b = rear
        self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
        length = np.linalg.norm(b - a)
        opening(self, 0, 0.043, 0.788, min(length - 0.41, 2.493), 1.24, 3, 1, FRAME)
        if a[1] <= self.cut + 0.11 and not self.single:
            opening(
                self, 0, 0.039, 3.421, min(length - 0.41, 1.913), 1.225, 2, 1, FRAME
            )
        self.angles.pop()
        for a, b in pairwise(self.q):
            if b[0] - a[0] < 1 or max(a[1], b[1]) > 5.75:
                continue
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
            w = np.linalg.norm(b - a)
            self.box(
                0,
                -0.064,
                self.eave + self.pitch * (a[1] + b[1]) * 0.5 - 0.104,
                w,
                0.192,
                0.118,
                DARK,
            )
            self.box(0, -0.013, -0.731, w, 0.057, 1.049, HEATH, "brick")
            self.angles.pop()

    def light(self, x, d, z, w, h, count=2):
        opening(self, x, d, z, w, h, count, 1, self.frame)
        self.box(x, -d - 0.113, z + h * 0.769, w, 0.052, 0.046, self.frame)
        self.box(x, -d - 0.118, z - 0.119, w + 0.197, 0.234, 0.069, IVORY, "ashlar")

    def entry(self, x, y, w, base, canopy=True):
        b = self.box
        b(x, y - 0.064, base - 0.032, w, 0.159, 2.078, self.frame)
        b(x, y - 0.154, base + 0.026, 0.833, 0.048, 1.936, self.door, "paint")
        for s in (-1, 1):
            b(
                x + s * 0.192,
                y - 0.181,
                base + 0.99,
                0.268,
                0.042,
                0.791,
                (73, 84, 89),
                "glass",
            )
            b(x + s * 0.187, y - 0.194, base + 0.127, 0.283, 0.049, 0.496, self.door)
        if w > 1.23:
            for s in (-1, 1):
                b(
                    x + s * (w / 4 + 0.21),
                    y - 0.163,
                    base + 0.317,
                    w / 2 - 0.515,
                    0.061,
                    1.612,
                    (87, 95, 102),
                    "glass",
                )
        b(x, y - 0.212, base + 0.761, 0.279, 0.048, 0.061, BRASS)
        b(x + 0.337, y - 0.217, base + 0.861, 0.059, 0.081, 0.137, BRASS)
        if canopy:
            b(x, y - 0.193, base + 2.048, w + 0.206, 0.554, 0.149, IVORY)
            b(x, y - 0.204, base + 2.192, w + 0.245, 0.604, 0.076, DARK)
        logo(
            self,
            self.number,
            x - 0.256,
            0.237 - y,
            base + 1.891,
            0.263,
            0.099,
            WHITE,
            DARK,
        )
        # Follow the visible ground down the front step, even on the hill.
        land = self.surface(x, y - 0.63)
        for i in range(max(1, min(6, math.ceil((base - land) / 0.156)))):
            b(
                x,
                y - 0.29 - i * 0.262,
                land - 1.054,
                w + 0.106,
                0.596,
                max(0.05, base - land + 1.04 - i * 0.156),
                ASH,
                "stone",
            )
        pipe = x - w * 0.5 - 0.091
        tube(
            self,
            pipe,
            y - 0.089,
            [(-0.76, 0.049), (self.eave - 0.108, 0.049)],
            CHARCOAL,
            8,
        )

    def bay(self, x, width, h, plinth=None):
        # A three-facet bay with glazed returns, cills and a continuous spandrel.
        corner = width * 0.334
        outside = width * 0.504
        points = [
            (-outside, 0.046),
            (-corner, -0.541),
            (corner, -0.541),
            (outside, 0.046),
        ]
        for j, (a, b) in enumerate(pairwise(np.array(points))):
            w = np.linalg.norm(b - a)
            self.angles.append(
                (math.atan2(*(b - a)[::-1]), x + (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            )
            self.box(
                0, 0.093, -0.925, w + 0.084, 0.218, h + 0.868, self.wall, self.role
            )
            self.box(
                0,
                -0.027,
                -0.832,
                w + 0.04,
                0.087,
                1.527,
                plinth or (CLAY if self.number in {"54","56"} else HEATH if self.wall != WHITE else IVORY),
                self.role,
            )
            self.light(
                0,
                0.073,
                min(self.base + 0.76, h - 1.547),
                w - 0.126,
                1.281 if not self.single else 1.119,
                2 if j == 1 else 1,
            )
            if not self.single:
                self.box(
                    0,
                    -0.031,
                    self.base + 2.112,
                    w + 0.039,
                    0.079,
                    1.153,
                    self.panel,
                    "paint",
                )
                self.light(
                    0, 0.064, self.base + 3.281, w - 0.126, 1.373, 2 if j == 1 else 1
                )
                if self.panel in (CHARCOAL, (97, 59, 52)):
                    for t in range(6):
                        self.box(
                            0,
                            -0.088,
                            self.base + 2.195 + t * 0.168,
                            w,
                            0.029,
                            0.021,
                            DARK,
                        )
            self.box(0, -0.051, h - 0.208, w + 0.195, 0.392, 0.183, WHITE)
            self.angles.pop()
        # Shallow lead cap or tiled pyramid above the ground floor bungalow.
        tip = (x, 0.23, h + (0.777 if self.single else 0.43))
        for a, b in pairwise(points):
            self.poly(
                [
                    (x + 1.08 * a[0], a[1] - 0.196, h - 0.031),
                    (x + 1.08 * b[0], b[1] - 0.196, h - 0.031),
                    tip,
                ],
                self.tile,
                "tile",
            )
        self.box(x, -0.215, h - 0.12, width + 0.044, 0.858, 0.114, DARK)

    def frontage(self):
        n = self.number
        x = self.centre
        w = min(self.span - 0.239, 2.97 if not self.single else 3.264)
        if n == "73":
            x, w = -1.16, 2.729
        step = -1 if x > 0 else 1
        if n == "47":
            step = -1
        offsets = [
            (b[0] - a[0], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            for a, b in pairwise(self.q)
            if (b[0] - a[0]) > 1.35
            and a[1] < 5.8
            and (a[0] + b[0] - 2 * x) * step > 2.8
        ]
        if offsets:
            avail, dx, dy = min(offsets, key=lambda ab: abs(ab[1] - x))
        else:
            avail, dx, dy = 1.67, x + step * 2.5, 0
        if n in ["48", "64", "65", "66", "67"]:
            # Side vestibule lies behind the projecting front room.
            dy = max(dy, 5.04)
        if n == "52":
            dx = x + step * 3.194
            # The extension lies behind the bow. Both rows of casements
            # are directly above the red engineering-brick plinth.
            side = dx + 3.235
            self.box(side, dy - 0.052, -1.52, 4.952, 0.148, 2.224, CLAY, "brick")
            self.light(side, 0.149 - dy, 0.797, 2.032, 1.289, 3)
            self.light(side, 0.145 - dy, 3.551, 2.022, 1.382, 3)
            self.box(dx + 1.874, dy - 0.12, self.eave - 0.08, 7.26, 0.312, 0.18, WHITE)
        self.base = min(0.408, max(-0.091, self.surface(dx, min(0, dy - 0.86)) + 0.117))
        split = n in ("68", "69", "70", "71", "72", "72A", "54", "55")
        if split:
            dx += 0.844 if dx < x else -0.844
            avail = 1.687
        if self.single:
            self.base = min(0.701, self.surface(dx, dy - 0.36) + 0.147)
            self.base = max(-0.098, self.base)
        if n == "73":
            dx = 1.395
        self.bay(x, w, self.eave)
        self.entry(dx, dy, min(avail - 0.327, 1.785), self.base)
        if not self.single:
            self.light(
                dx, 0.034 - dy, self.base + 3.278, min(avail - 0.467, 1.423), 1.304
            )
        if n in ("68", "69", "70", "71", "72", "72A", "54", "55"):
            sign = 1 if dx > x else -1
            self.light(dx + sign * 1.597, 0.074 - dy, self.base + 0.736, 1.187, 1.104)
        if self.index in [38, 39]:
            self.box(dx, dy - 0.39, 2.233, 1.974, 0.248, 0.168, (68, 92, 125))
        if n == "89" or n == "72A":
            self.box(
                -0.61, 1.981, self.eave - 0.207, 2.137, 2.488, 1.593, IVORY, "paint"
            )
            self.light(-0.61, -0.702, self.eave + 0.174, 1.612, 0.926)
            self.box(-0.61, 1.901, self.eave + 1.359, 2.341, 2.969, 0.102, SLATE)
        if not self.single and x > 0:
            z = self.high - 0.948
            self.box(x + 1.05, self.peak, z, 0.662, 0.99, 1.721, CLAY, "brick")
            self.box(x + 1.05, self.peak, z + 1.706, 0.761, 1.087, 0.119, ASH)
            for s in (-1, 1):
                tube(
                    self,
                    x + 1.05,
                    self.peak + s * 0.234,
                    [(z + 1.798, 0.138), (z + 2.201, 0.117)],
                    HEATH,
                    8,
                    "brick",
                )

    def split_house(self):
        # EA section at 73 has three plateaux separated near 6 m and 15 m.
        for lo,hi,top in [(-.1,6.18,3.599),(6.18,14.63,5.699),(14.63,21,3.17)]:
            part=self.shape.intersection(sh.box(-4,lo,4,hi))
            prism(self,part,-1.35,top,WHITE,"paint",roof=SLATE)
        self.box(0,-.106,3.482,6.23,.375,.217,WHITE)
        self.box(0,6.03,5.603,6.24,.416,.153,WHITE)
        for x in (-2.906,.691,2.899):
            self.box(x,-.076,.058,.219,.227,3.423,CLAY,"brick")
        self.box(-1.086,-.095,.19,3.331,.188,3.047,SLATE)
        for i in range(16):
            self.box(-1.086,-.194,.291+i*.181,3.238,.047,.174,IVORY)
        self.light(1.81,.091,1.4,1.916,1.642,3)
        self.light(0,-6.071,3.863,5.637,1.487,6)
        for i in range(9):
            self.box(1.823,-.061,.192+i*.117,1.958,.131,.105,WHITE)
        self.box(-.99,5.959,3.607,3.79,.192,.17,CHARCOAL)

    def hillside(self):
        # Split levels front Bryanston Road at the upper part of the slope.
        if self.number == "73A":
            self.entry(-5.72, 0, 1.141, self.surface(-5.72, -0.24) + 0.092)
            for x in [-3.46, -1.541, 0.672]:
                self.light(x, 0.046, 1.039, 0.912, 1.184, 1)
            for x in (-4.25, -2.251, -0.251, 1.747):
                self.poly(
                    [
                        (x + u, v, self.eave + self.pitch * v + 0.038)
                        for u, v in [
                            (-0.612, 1.253),
                            (0.612, 1.253),
                            (0.612, 2.69),
                            (-0.612, 2.69),
                        ]
                    ],
                    (48, 63, 73),
                    "glass",
                )
            x, w, c = 4.97, 4.112, CHARCOAL
        else:
            x, w, c = 2.593, 5.821, (78, 165, 168) if self.number == "73C" else IVORY
            ground = self.surface(-1.35, -0.3)
            self.entry(-1.39, 0, 1.527, max(0.0, ground + 0.134), False)
            self.light(-4.91, -1.857, max(0.0, ground) + 0.867, 2.077, 1.079)
        z = max(0.11, self.surface(x, -0.32) + 0.084)
        self.box(x, -0.149, z - 0.228, w + 0.179, 0.354, 2.551, CHARCOAL)
        for i in range(11):
            self.box(x, -0.345, z + i * 0.207, w, 0.088, 0.198, c, "paint")
        self.box(x, -0.292, z + 2.326, w + 0.612, 0.763, 0.169, WHITE)
        if self.number == "73A":
            self.poly(
                [
                    (x - 2.351, -0.43, z + 2.387),
                    (x + 2.351, -0.43, z + 2.387),
                    (x, -0.43, z + 3.561),
                ],
                DARK,
                "paint",
            )


def build(m, key):
    row = survey()[0][key]
    b = House(row, REGISTER[key])
    if b.number=="73":
        b.split_house()
    elif b.number == "63":
        b.end_return()
    else:
        b.envelope()
    if b.number in ("73A", "73B", "73C"):
        b.hillside()
    elif b.number not in {"63","73"}:
        b.frontage()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
