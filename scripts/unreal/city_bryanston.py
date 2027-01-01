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
        prism(
            self, loft, -1.47, 8.392, self.wall, self.role, 1, 4.341, 0.536, self.tile
        )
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

    def end_hip(self, front):
        from city_swift import crossing

        # Outer slope is constrained by the transverse EA profile. The
        # completed short ridge sits close to the interior party wall.
        top, peak, pitch, outer, datum = {
            "16": (8.024, 5.389, 0.567, -0.614, 7.387),
            "29": (8.267, 5.622, 0.519, 0.589, 7.634),
            "60": (8.985, 5.173, 0.623, 0.589, 7.976),
            "61": (8.791, 4.857, 0.561, -0.594, 8.131),
            "80": (8.153, 4.99, 0.514, 0.625, 6.976),
            "83": (8.217, 4.97, 0.537, -0.592, 7.815),
        }[self.number]
        if self.number == "80":
            # The low eave along the recess must meet the hip at the
            # outside corner. The unconstrained plane missed by 0.77 m.
            edge = self.q[4]
            corner = top - pitch * (peak - edge[1])
            outer = (corner - datum) / edge[0]
        planes = np.array(
            [
                (0, 0, top),
                (0, pitch, top - peak * pitch),
                (0, -pitch, top + peak * pitch),
                (outer, 0, datum),
            ]
        )
        crossing(
            self,
            front,
            0,
            min(top - peak * pitch, datum - abs(outer) * 2.97),
            planes,
            np.array([(0, 0, 3.087)]),
            self.wall,
            self.tile,
            self.role,
        )
        self.high = top
        self.peak = peak
        self.pitch = pitch
        self.eave = top - peak * pitch

    def envelope(self):
        front = self.shape.intersection(sh.box(-30, -2, 30, self.cut))
        # Other streets inherit this envelope and reuse the same numbers.
        # Only the Bryanston builder owns these six survey plane fits.
        if type(self) is House and self.number in {"16", "29", "60", "61", "80", "83"}:
            self.end_hip(front)
        else:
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

    def entry(self, x, y, w, base, canopy=True, *, drain=True, label=True):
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
        if label:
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
        # A low vestibule or garage needs a separately placed outlet.
        if not drain:
            return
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
                plinth
                or (
                    CLAY
                    if self.number in {"54", "56"}
                    else HEATH
                    if self.wall != WHITE
                    else IVORY
                ),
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
                if (
                    type(self) is House and self.number in {"60", "61", "85"}
                ) or self.panel in (
                    CHARCOAL,
                    (97, 59, 52),
                ):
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

        # Evidence from adjoining frontal views. The original entrance
        # position follows the mapped setback at each house.
        if type(self) is House and n in {
            "16",
            "29",
            "30",
            "60",
            "61",
            "80",
            "82",
            "83",
            "85",
        }:
            finish = {
                "16": (186, 103, 78),
                "29": (132, 92, 71),
                "30": (142, 101, 78),
                "60": (181, 170, 149),
                "61": (76, 90, 99),
                "80": (153, 92, 63),
                "82": (149, 89, 57),
                "83": (150, 95, 72),
                "85": (122, 79, 65),
            }[n]
            if n in {"60", "61"}:
                # At 61 the driveway falls to the left. The blue-grey
                # plinth returns along the exposed flank beside No 62.
                self.panel = (166, 74, 57) if n == "60" else (74, 93, 112)
                self.base = 0.364 if n == "61" else 0.22
                if n == "61":
                    self.box(
                        dx, dy - 0.058, -1.413, avail, 0.196, 2.108, finish, "paint"
                    )
                    self.box(2.774, 5.183, -1.414, 0.114, 8.832, 2.108, finish, "paint")
                    self.angles.append((math.pi / 2, 2.783, 4.421))
                    self.light(0, 0.041, 1.338, 1.11, 0.764)
                    self.angles.pop()
            if n in {"16", "29", "30", "80", "82", "83", "85"}:
                if n == "16":
                    self.box(
                        dx, dy - 0.067, -1.034, avail, 0.158, 3.361, finish, "brick"
                    )
                else:
                    self.box(
                        dx, dy - 0.067, 2.245, avail, 0.178, 0.222, IVORY, "ashlar"
                    )
                if n in {"80", "82", "83", "85"}:
                    self.box(
                        dx,
                        dy - 0.06,
                        0.064,
                        avail - 0.213,
                        0.161,
                        2.126,
                        finish,
                        "brick",
                    )
                if n in {"80", "83"}:
                    for s in (-1, 1):
                        self.box(
                            dx + s * 0.632, dy - 0.18, 0.617, 0.328, 0.138, 1.382, FRAME
                        )
                        self.box(
                            dx + s * 0.632,
                            dy - 0.232,
                            0.703,
                            0.239,
                            0.076,
                            1.186,
                            (77, 93, 104),
                            "glass",
                        )
            self.bay(x, w, self.eave, finish)
            self.entry(
                dx, dy, min(1.798, avail - 0.253), self.base, False, drain=n != "80"
            )
            if n == "80":
                # The outlet follows the return and terminates at the gutter.
                pipe_x = dx - min(1.798, avail - 0.253) * 0.5 - 0.091
                tube(
                    self,
                    pipe_x,
                    dy - 0.089,
                    [(-0.76, 0.049), (self.eave + dy * self.pitch - 0.071, 0.049)],
                    CHARCOAL,
                    8,
                )
            self.light(
                dx, 0.038 - dy, self.base + 3.281, min(1.373, avail - 0.516), 1.227
            )
            self.box(
                dx,
                dy - 0.215,
                self.base + 2.174,
                min(avail - 0.168, 1.925),
                0.34,
                0.135,
                WHITE,
            )
            if n in {"29", "60", "80", "82"}:
                self.box(
                    2.198,
                    self.peak,
                    self.high - 0.793,
                    0.586,
                    0.852,
                    1.701,
                    HEATH,
                    "brick",
                )
                self.box(2.198, self.peak, self.high + 0.898, 0.669, 0.974, 0.091, ASH)
            return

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
        for lo, hi, top in [
            (-0.1, 6.18, 3.599),
            (6.18, 14.63, 5.699),
            (14.63, 21, 3.17),
        ]:
            part = self.shape.intersection(sh.box(-4, lo, 4, hi))
            prism(self, part, -1.35, top, WHITE, "paint", roof=SLATE)
        self.box(0, -0.106, 3.482, 6.23, 0.375, 0.217, WHITE)
        self.box(0, 6.03, 5.603, 6.24, 0.416, 0.153, WHITE)
        for x in (-2.906, 0.691, 2.899):
            self.box(x, -0.076, 0.058, 0.219, 0.227, 3.423, CLAY, "brick")
        self.box(-1.086, -0.095, 0.19, 3.331, 0.188, 3.047, SLATE)
        for i in range(16):
            self.box(-1.086, -0.194, 0.291 + i * 0.181, 3.238, 0.047, 0.174, IVORY)
        self.light(1.81, 0.091, 1.4, 1.916, 1.642, 3)
        self.light(0, -6.071, 3.863, 5.637, 1.487, 6)
        for i in range(9):
            self.box(1.823, -0.061, 0.192 + i * 0.117, 1.958, 0.131, 0.105, WHITE)
        self.box(-0.99, 5.959, 3.607, 3.79, 0.192, 0.17, CHARCOAL)

    def river_house(self):
        """73B. One level onto the drive, three down towards the Itchen."""
        b = self.box
        # The rear bank falls further than the usual terrace foundation.
        # Retain the plan notch at the left of the front door.
        prism(
            self,
            self.shape,
            -4.021,
            6.963,
            WHITE,
            "paint",
            1,
            6.552,
            0.351,
            (73, 65, 54),
        )
        buff = (172, 153, 124)
        b(2.012, -0.017, 1.151, 8.948, 0.133, 3.454, buff, "brick")
        b(-4.467, 1.934, 0.576, 3.996, 0.134, 3.573, buff, "brick")
        b(2.006, -0.173, 4.521, 9.384, 0.577, 0.115, WHITE, "paint")
        b(2.006, -0.418, 4.598, 9.413, 0.13, 0.072, DARK)
        self.entry(-1.381, -0.107, 1.309, 2.256, False)
        b(-0.475, -0.143, 3.662, 0.197, 0.148, 0.287, CHARCOAL)
        b(-0.475, -0.226, 3.693, 0.128, 0.052, 0.218, IVORY)
        for x, w, num in [(1.123, 2.391, 3), (4.597, 2.958, 4)]:
            opening(self, x, 0.152, 2.788, w, 1.556, num, 1, FRAME)
        for x in (-2.35, 6.342):
            tube(self, x, -0.166, [(0.528, 0.051), (4.559, 0.051)], WHITE, 9)
        self.angles.append((math.pi / 2, 6.472, 0))
        opening(self, 3.154, 0.06, 3.273, 0.81, 1.038, 1, 1, FRAME)
        self.angles.pop()
        # The listing shows a narrow horizontal low light and a full-width
        # masonry band below the first row of casements.
        self.angles.append((math.pi, 0, 11.698))
        b(0, -0.006, -0.389, 12.929, 0.146, 1.326, buff, "brick")
        for x, w in [(-5.226, 1.695), (-2.951, 1.738), (0.013, 1.94), (3.951, 3.233)]:
            opening(self, x, 0.061, 1.121, w, 1.427, 2, 1, FRAME)
        for x in (-4.964, -2.423, 3.459):
            opening(self, x, 0.131, -2.381, 1.451, 1.867, 2, 1, FRAME)
        opening(self, 0.385, 0.127, -0.865, 1.591, 0.345, 1, 1, FRAME)
        opening(self, -2.271, 0.061, 2.991, 6.745, 1.506, 5, 1, FRAME)
        b(-2.257, -0.699, 2.718, 7.534, 1.487, 0.174, WHITE)
        b(-2.257, -1.392, 3.891, 7.571, 0.067, 0.054, CHARCOAL)
        for j in range(7):
            x = -6.012 + j * 1.247
            b(x, -1.395, 2.893, 0.047, 0.058, 1.007, CHARCOAL)
            if j < 6:
                b(x + 0.624, -1.389, 2.959, 1.195, 0.032, 0.841, (76, 99, 112), "glass")
        for x in (-6.006, 1.46):
            for j in range(12):
                b(x, -0.074 - 0.114 * j, 2.867, 0.062, 0.049, 1.074, CHARCOAL)
            b(x, -0.711, 3.882, 0.07, 1.453, 0.064, CHARCOAL)
        self.angles.pop()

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
    if b.number == "73B":
        b.river_house()
    elif b.number == "73":
        b.split_house()
    elif b.number == "63":
        b.end_return()
    else:
        b.envelope()
    if b.number in ("73A", "73C"):
        b.hillside()
    elif b.number not in {"63", "73", "73B"}:
        b.frontage()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
