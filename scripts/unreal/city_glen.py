"""Glen Road, Southampton. Measured stepped terraces, tenements and the through drive.

See glen.json for the historic sale images, location of each observation
and remaining inferences. All dimensions are metres. The survey datum and
horizontal outline stay those of each original release ID.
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
    CLAY,
    COLOURS,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    REPORT,
    SLATE,
    TILES,
    WHITE,
    House,
    raster,
)
from old_landmarks import tube
from port_harbour import opening
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/glen.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STONE = (187, 168, 139)
METAL = (70, 71, 64)
LEAF = (92, 113, 57)


@lru_cache(maxsize=1)
def rows():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


def orient(row, number):
    p = np.array(row["outline"][0])
    centre = np.array(sh.Polygon(p).centroid.coords[0])
    edges = np.diff(p, axis=0)
    v = edges[np.argmax(np.linalg.norm(edges, axis=1))]
    v = v / np.linalg.norm(v)
    if v @ (centre - row["eye"]) < 0:
        v = -v
    if number == "20":
        v = np.array([v[1], -v[0]])
    if number == "G1":
        v = np.array([-v[1], v[0]])
    u = np.array([v[1], -v[0]])
    axes = np.array([u, v]).T
    xy = (p - centre) @ axes
    o = centre + (xy[:, 0].min() + xy[:, 0].max()) / 2 * u + xy[:, 1].min() * v
    q = (p - o) @ axes
    return q, o, u, v


def section(row, number, q, o, v):
    """EA cell fit at each site. Retain contiguous main roofs and lower additions."""
    heights, ground = raster()
    outline = sh.Polygon(row["outline"][0])
    a, b, c, d = outline.bounds
    x, y = np.meshgrid(
        np.arange(np.floor(a), np.ceil(c)) + 0.5,
        np.arange(np.floor(b), np.ceil(d)) + 0.5,
    )
    mask = sh.contains_xy(outline.buffer(-0.61), x, y)
    col = (x[mask] + 2240).astype(int)
    line = (1600 - y[mask]).astype(int)
    h = (heights[line, col] + ground[line, col]) / 100 - row["ground"]
    t = (np.c_[x[mask], y[mask]] - o) @ v
    valid = (t > 0) & (heights[line, col] != -32768)
    h, t = h[valid], t[valid]
    depth = float(q[:, 1].max())
    if number == "89":
        return 10.11, 4.883, 0.047, 9.607, 1.46
    if number.startswith("G"):
        return depth, depth * 0.5, 0.031, np.median(h) + 0.048, 0
    options = []
    for end in [
        depth,
        *[i for i in (6.7, 7.5, 8.3, 9.1, 9.9, 11.3, 12.9) if i < depth - 1.06],
    ]:
        back = np.clip(np.median(h[t > end]) if (t > end).any() else 3, 1.78, 5.9)
        for pitch in (0.145, 0.25, 0.34, 0.43, 0.55, 0.64, 0.71):
            for ridge in (end * 0.41, end * 0.49, end * 0.53):
                drop = abs(t - ridge) * pitch
                high = np.median((h + drop)[t <= end])
                high = np.clip(high, 5.03 + pitch * ridge, 7.16 + pitch * ridge)
                err = abs(np.where(t > end, back, high - drop) - h)
                cost = (
                    np.mean(err.clip(0, 4))
                    + 0.07 * (end < depth)
                    + 0.06 * abs(pitch - 0.44)
                    + 0.04 * abs(ridge - end * 0.49)
                )
                options.append((cost, end, ridge, pitch, high, back))
    return min(options)[1:]


class Glen(House):
    def __init__(self, r, spec):
        self.number = n = spec["unit"]
        self.index = int(n.rstrip("a")) if n[0].isdigit() else 0
        q, o, u, v = orient(r, n)
        Site.__init__(self, *o, r["ground"], math.atan2(u[1], u[0]))
        self.q, self.origin, self.u, self.v = q, o, u, v
        self.shape = sh.Polygon(q)
        self.cut, self.peak, self.pitch, self.high, self.back = section(r, n, q, o, v)
        self.eave = self.high - self.peak * self.pitch
        self.wall, self.panel, self.door = [COLOURS[c] for c in spec["finish"]]
        if self.number == "87":
            self.wall = (224, 178, 91)
        self.role = (
            "brick"
            if spec["finish"][0] in ("brown", "red", "honey", "buffbrick", "coral")
            else "paint"
        )
        self.tile = TILES if spec["tiles"] == "red" else SLATE
        self.frame = FRAME
        edge = q[q[:, 1] < 0.18, 0]
        self.x = (edge.min() + edge.max()) * 0.5
        self.w = edge.max() - edge.min()
        self.base = min(
            self.eave - 4.995, max(-0.033, self.surface(self.x, -0.389) + 0.139)
        )
        self.hand = 1 if spec["door"] == "right" else -1
        self.kind = spec["type"]
        self.single = False

    def mass(self):
        q = self.shape
        if self.kind.startswith("garage"):
            prism(
                self,
                q,
                -0.88,
                self.high,
                self.wall,
                self.role,
                1,
                self.peak,
                self.pitch,
                self.tile,
            )
            return
        main = q.intersection(sh.box(-30, -1, 30, self.cut))
        if self.number == "20":
            # The aerial view and front drive show a void through the brick block.
            piers = main.difference(sh.box(0.638, -1, 4.085, 20))
            prism(self, piers, -1.61, 2.674, self.wall, self.role, roof=None)
            self.box(2.36, 4.131, 2.579, 3.46, 8.29, 0.135, IVORY)
            bottom = 2.66
        else:
            bottom = -1.654
        prism(
            self,
            main,
            bottom,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        if self.cut < q.bounds[3] - 0.08:
            low = q.intersection(sh.box(-30, self.cut, 30, 30))
            if self.number == "89":
                # Upper terrace on supports, open below the back span.
                prism(self, low, 1.217, self.back, HEATH, "brick", roof=SLATE)
                for x in (-0.698, 4.33):
                    self.box(x, 13.829, -1.68, 0.333, 0.343, 3.016, HEATH, "brick")
            else:
                prism(self, low, -1.61, self.back, self.wall, self.role, roof=SLATE)
        self.box(self.x, -0.044, self.eave - 0.118, self.w, 0.218, 0.142, WHITE)
        self.box(self.x, -0.103, self.eave + 0.006, self.w, 0.197, 0.096, DARK)
        edges = [(a, b) for a, b in pairwise(self.q) if (a - b)[0] > 1.19]
        if edges:
            a, b = max(edges, key=lambda ab: ab[0][0] - ab[1][0])
            if self.number != "20":
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                length = np.linalg.norm(b - a)
                if self.number != "89":
                    self.light(0, 0.044, 0.709, min(length - 0.341, 1.879), 1.263)
                if a[1] <= self.cut + 0.12:
                    self.light(0, 0.041, 3.45, min(length - 0.358, 1.737), 1.219)
                self.angles.pop()

    def trim(self, x, z, w, h, member=2):
        self.light(x, 0.041, z, w, h, member)
        self.box(x, -0.087, z + h + 0.075, w + 0.269, 0.189, 0.118, STONE, "ashlar")

    def flue(self, x):
        self.box(x, self.peak, self.high - 0.856, 0.679, 0.764, 1.508, HEATH, "brick")
        self.box(x, self.peak, self.high + 0.616, 0.794, 0.882, 0.163, STONE)
        for s in (-1, 1):
            tube(
                self,
                x,
                self.peak + s * 0.19,
                [(self.high + 0.749, 0.133), (self.high + 1.144, 0.107)],
                CLAY,
                8,
                "brick",
            )

    def garden(self, x, span, reach=2.01):
        """Low garden wall with a coping. Keep entirely within the frontage."""
        y = -reach
        left = self.surface(x - span / 2, y)
        right = self.surface(x + span / 2, y)
        h = max(left, right) + 0.352
        z = min(left, right) - 0.246
        self.box(
            x,
            y,
            z,
            span,
            0.211,
            h - z,
            self.wall if self.role == "brick" else HEATH,
            "brick",
        )
        self.box(x, y, h - 0.019, span + 0.068, 0.26, 0.092, ASH)
        for t in (x - span * 0.49, x + span * 0.49):
            self.box(t, y, z, 0.276, 0.286, h - z + 0.212, HEATH, "brick")
            self.box(t, y, h + 0.178, 0.334, 0.352, 0.078, STONE)
        if self.number in ("91", "93", "95", "97", "99", "101", "89"):
            for u in np.linspace(x - span * 0.46, x + span * 0.46, 12):
                self.box(u, y, h + 0.031, 0.023, 0.024, 0.49, DARK)
            self.box(x, y, h + 0.427, span, 0.032, 0.032, DARK)

    def pointed(self, x, y, z, w, d):
        self.poly(
            [(x - w / 2, y - d, z), (x + w / 2, y - d, z), (x, y - d, z + 0.582)],
            self.wall,
            self.role,
        )
        for s in (-1, 1):
            side = x + s * w * 0.535
            points = [
                (side, y - d - 0.086, z),
                (x, y - d - 0.086, z + 0.651),
                (x, y, z + 0.651),
                (side, y, z),
            ]
            self.poly(points if s < 0 else points[::-1], self.tile, "tile")
            p, t = points[:2]
            self.poly(
                [p, t, (t[0], t[1], t[2] - 0.109), (p[0], p[1], p[2] - 0.109)][::s],
                WHITE,
                "paint",
            )

    def ribbon(self):
        # Stepped modern terraces have a vertical casement strip, with doors
        # changing side at the service court between 39 and 41.
        b = self.box
        e = self.eave
        z = self.base
        x = self.x - self.hand * self.w * 0.178
        dx = self.x + self.hand * self.w * 0.279
        w = self.w * 0.603
        b(x, -0.036, z + 0.395, w, 0.122, e - z - 0.491, self.panel, "paint")
        self.light(x, 0.133, z + 0.659, w - 0.202, 1.39, 3)
        self.light(x, 0.129, e - 1.561, w - 0.22, 1.155, 3)
        b(x, -0.251, e - 1.655, w + 0.027, 0.234, 0.079, IVORY)
        b(self.x, -0.249, e - 0.171, self.w, 0.559, 0.111, WHITE)
        b(self.x, -0.249, e - 0.029, self.w, 0.602, 0.081, SLATE)
        porch = self.number in (
            "17",
            "19",
            "21",
            "23",
            "25",
            "27",
            "29",
            "31",
            "33",
            "35",
            "37",
            "41",
            "47",
            "49",
            "55",
        )
        if porch:
            b(dx, -0.41, z - 0.437, 1.347, 0.891, 2.67, IVORY, "paint")
            for s in (-1, 1):
                self.angles.append((s * math.pi / 2, dx + s * 0.662, -0.469))
                opening(self, 0, 0.039, z + 0.785, 0.531, 1.27, 1, 1, WHITE)
                self.angles.pop()
        self.entry(dx, -0.866 if porch else 0, 1.249, z, not porch)
        if porch:
            b(dx, -0.44, z + 2.178, 1.536, 1.097, 0.108, WHITE)
            b(dx, -0.44, z + 2.281, 1.588, 1.134, 0.079, SLATE)
        if self.number in ("29", "31"):
            # The shared view of 29 and 31 shows two little lean-to hoods.
            for i in range(8):
                self.box(
                    dx,
                    -1.089 + i * 0.144,
                    z + 2.364 + i * 0.079,
                    1.804,
                    0.188,
                    0.097,
                    TILES,
                    "tile",
                )
            self.box(dx, -1.154, z + 2.31, 1.838, 0.116, 0.109, WHITE)
        if self.number == "35":
            for u in np.linspace(x - w * 0.426, x + w * 0.426, 12):
                h = self.surface(u, -2.11)
                b(u, -2.11, h - 0.144, 0.107, 0.051, 0.688, (137, 61, 48), "paint")
            b(x, -2.11, self.surface(x, -2.11) + 0.282, w * 0.884, 0.064, 0.074, HEATH)
        if self.number in ("35", "29", "45", "53"):
            for i in range(5):
                u = x + (i - 2) * 0.394
                y = -1.238 + math.sin(i) * 0.193
                z = self.surface(u, y)
                tube(
                    self,
                    u,
                    y,
                    [(z - 0.209, 0.232), (z + 0.369, 0.373), (z + 0.644, 0.111)],
                    (73 + i * 5, 98 + i * 3, 53),
                    7,
                    "paint",
                )

    def block(self):
        z = self.base
        if self.number == "20":
            for x in [-4.317, -2.055]:
                self.trim(x, z + 0.827, 1.127, 1.274)
            for x in [-4.304, -2.057, 0.259, 2.548, 4.574]:
                self.light(x, 0.053, 3.354, 1.312, 1.476)
            self.entry(-0.257, 0, 0.985, z, False)
            for a, b in pairwise(np.linspace(0.526, 4.194, 17)):

                def curve(x):
                    return 2.622 + 0.274 * (1 - ((x - 2.36) / 1.834) ** 2)

                self.poly(
                    [
                        (a, -0.145, curve(a)),
                        (b, -0.145, curve(b)),
                        (b, -0.145, curve(b) + 0.207),
                        (a, -0.145, curve(a) + 0.207),
                    ],
                    STONE,
                    "ashlar",
                )
            for x in [0.423, 4.326]:
                self.box(x, -0.134, -0.566, 0.408, 0.33, 3.418, self.wall, "brick")
            return
        x = self.x - self.hand * self.w * 0.183
        dx = self.x + self.hand * self.w * 0.294
        self.entry(dx, 0, 1.118, z)
        self.light(x, 0.04, z + 0.865, 1.403, 1.18)
        self.light(x, 0.037, z + 3.363, 1.342, 1.365)
        self.light(dx, 0.037, z + 3.496, 0.759, 1.223, 1)
        self.garden(x, 2.214, 2.69)

    def plain_pair(self):
        # The end walls on the downhill pair present just two windows to
        # the road. Access is along the side paths, clear of the railings.
        x = self.x
        z = self.surface(x, 0) + 0.42
        self.light(x, 0.041, z + 0.261, 1.793, 1.308, 3)
        self.light(x, 0.044, z + 2.861, 1.154, 1.186)
        sign = 1 if self.number == "87" else -1
        self.angles.append((sign * math.pi / 2, x + sign * self.w * 0.5, 1.269))
        opening(self, 0, 0.072, 0.431, 0.722, 0.915, 1, 1, WHITE)
        self.angles.pop()
        if self.number == "87":
            for xx in (x - 1.747, x, x + 1.747):
                self.box(xx, -1.829, z - 0.46, 0.117, 0.132, 1.42, METAL)
            for dz in (0.17, 0.794):
                self.box(x, -1.838, z + dz, 3.627, 0.104, 0.116, METAL)
        else:
            self.garden(x, 2.969, 1.724)

    def twin(self):
        # Paired polygonal bays in the survey. Attach a light to each
        # measured face, leaving the return and central door recessed.
        for a, b in pairwise(self.q):
            if a[1] > 1 or b[1] > 1 or b[0] <= a[0] or abs(a[0] + b[0]) < 2:
                continue
            width = np.linalg.norm(b - a)
            if width < 0.792:
                continue
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
            for z in (0.876, 3.66):
                self.light(0, 0.041, z, width - 0.242, 1.568, 2 if width > 1.453 else 1)
            self.box(0, -0.074, 2.716, width, 0.249, 0.113, IVORY)
            self.angles.pop()
        self.entry(-0.23, 0.693, 1.661, 0.037)
        self.light(-0.184, -0.648, 3.824, 1.164, 1.211)
        for x in (-3.073, 2.845):
            self.garden(x, 2.739, 1.749)

    def sash(self):
        z = self.base
        w = self.w
        x = self.x - self.hand * w * 0.167
        dx = self.x + self.hand * w * 0.291
        self.entry(dx, 0, 1.055, z, False)
        light = min(w * 0.267, 1.334)
        self.trim(x, z + 3.418, light, 1.382)
        self.trim(dx, z + 3.429, 0.831, 1.344, 1)
        if self.kind == "canted":
            # Clip the projection below the first floor. Three lights
            # beneath a dark hipped cap replace stock ground glazing.
            for a, b in pairwise(
                [(-1.229, 0.012), (-0.716, -0.694), (0.716, -0.694), (1.229, 0.012)]
            ):
                u, v = np.subtract(b, a)
                width = math.hypot(u, v)
                self.angles.append(
                    (math.atan2(v, u), x + (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                )
                self.box(
                    0,
                    0.078,
                    -0.577,
                    width + 0.087,
                    0.216,
                    3.32 + z,
                    self.wall,
                    self.role,
                )
                self.light(0, 0.064, z + 0.786, width - 0.204, 1.672, 1)
                self.box(0, -0.063, z + 2.616, width + 0.161, 0.301, 0.167, STONE)
                self.angles.pop()
                self.poly(
                    [
                        (x + a[0] * 1.12, a[1] - 0.181, z + 2.782),
                        (x + b[0] * 1.12, b[1] - 0.181, z + 2.782),
                        (x, 0.041, z + 3.111),
                    ],
                    SLATE,
                    "tile",
                )
        else:
            self.trim(x, z + 0.829, light, 1.476)
        if self.kind in ("canted", "arch"):
            for a, b in pairwise(np.linspace(0, math.pi, 19)):

                def point(t, r, d):
                    return dx + math.cos(t) * r, -d, z + 2.042 + math.sin(t) * r

                self.poly(
                    [
                        (dx, -0.091, z + 2.042),
                        point(a, 0.573, 0.091),
                        point(b, 0.573, 0.091),
                    ],
                    (65, 73, 74),
                    "glass",
                )
                self.poly(
                    [
                        point(a, 0.548, 0.128),
                        point(a, 0.751, 0.128),
                        point(b, 0.751, 0.128),
                        point(b, 0.548, 0.128),
                    ],
                    STONE,
                    "ashlar",
                )
            for s in (-1, 1):
                self.box(
                    dx + s * 0.64,
                    -0.068,
                    z - 0.172,
                    0.165,
                    0.152,
                    2.244,
                    STONE,
                    "ashlar",
                )
        if self.w > 4.55:
            if self.number in ("72", "74"):
                low = self.surface(x, -2.92) - 0.197
                self.box(x, -2.92, low, w * 0.496, 0.21, 0.31 - low, IVORY, "paint")
                for side in (-1, 1):
                    self.box(
                        x + side * w * 0.232,
                        -2.921,
                        low,
                        0.324,
                        0.351,
                        0.849 - low,
                        IVORY,
                        "paint",
                    )
                for j in range(4):
                    self.box(
                        x, -2.923, 0.296 + 0.122 * j, w * 0.462, 0.084, 0.093, HEATH
                    )
            else:
                self.garden(x, min(2.63, w * 0.46))
        if self.hand > 0:
            self.flue(self.x - 0.33 * w)

    def late(self):
        x = self.x - self.hand * self.w * 0.227
        dx = self.x + self.hand * self.w * 0.233
        z = self.base
        self.light(x, 0.038, z + 1.01, 1.207, 1.023)
        self.light(x, 0.04, z + 3.495, 1.25, 1.182)
        self.box(self.x, -0.046, 2.788, self.w, 0.126, 0.155, STONE, "brick")
        self.entry(dx, 0, 1.062, z, False)
        self.box(
            dx + self.hand * 0.695,
            -0.609,
            -0.635,
            0.235,
            1.264,
            2.893 + z,
            HEATH,
            "brick",
        )
        self.pointed(dx, 0, z + 2.156, 2.14, 1.383)
        if self.number in ("91", "101"):
            self.pointed(x, 0, z + 4.908, 1.931, 0.415)
        self.garden(x, 1.594, 2.688)

    def flats(self):
        # No. 89. Rendered recessed bands, off-centre stair spine and
        # timber deck above the rear undercroft, visible below street grade.
        self.box(0, -0.056, -0.851, self.w, 0.147, 1.038, HEATH, "brick")
        self.box(-3.046, -0.124, -0.336, 3.272, 0.38, 9.82, CLAY, "brick")
        for i in range(3):
            z = 2.191 + i * 2.623
            for x in [-0.049, 2.948]:
                self.light(x, 0.126, z, 2.239, 1.392, 3)
            if i:
                self.light(-3.043, 0.397, z, 1.582, 1.398)
            self.box(1.622, -0.131, z - 0.339, 6.131, 0.168, 0.109, IVORY)
        self.entry(-3.114, -0.311, 1.724, 1.536)
        self.box(-3.081, -0.471, 3.786, 2.269, 1.107, 0.135, IVORY)
        self.box(0.033, -0.106, 9.424, 9.706, 0.672, 0.162, DARK)
        self.garden(1.332, 4.918, 2.644)
        self.box(1.871, 14.184, 1.392, 5.548, 0.149, 0.241, HEATH)
        for x in np.linspace(-0.8, 4.44, 19):
            self.box(x, 14.122, 1.473, 0.062, 0.067, 1.087, DARK)
        self.box(1.819, 14.121, 2.524, 5.379, 0.083, 0.101, DARK)

    def garages(self):
        count = max(1, round(self.w / 2.718))
        pitch = self.w / count
        for i in range(count):
            x = self.x + (i + 0.5 - count / 2) * pitch
            self.box(x, -0.04, -0.182, pitch - 0.174, 0.125, 2.307, DARK)
            for j in range(12):
                self.box(
                    x, -0.143, j * 0.173, pitch - 0.329, 0.113, 0.166, IVORY, "paint"
                )


# Slopes fitted to the May 2024 sections, in the local axes of the
# mapped footprint. Each row is the outer side, main depth, eaves,
# ridge, length of ridge from party wall and rear-return fall.
HIPS = {
    "4": (1, 9.697, 5.541, 7.368, 0.561, 0.0),
    "6": (-1, 9.697, 5.462, 7.288, 0.544, 0.0),
    "40": (1, 8.491, 5.242, 6.918, 0.775, 0.0),
    "44": (1, 9.721, 5.436, 7.112, 0.651, 0.0),
    "46": (-1, 9.721, 5.416, 7.092, 0.657, 0.0),
    "60": (1, 8.299, 5.783, 7.824, 1.075, 0.0),
    "68": (1, 8.688, 5.352, 7.911, 1.81, 0.603),
    "70": (-1, 8.688, 5.352, 7.911, 1.81, 0.603),
    "75": (1, 8.358, 6.912, 8.875, 0.597, 0.0),
    "73": (-1, 8.404, 6.972, 8.935, 0.664, 0.0),
    "83": (1, 8.021, 6.898, 8.894, 0.586, 0.0),
}


class ArchiveGlen(Glen):
    """Individual additions from the 9EH and 9EJ address galleries."""

    def hip(self):
        n = self.number
        side, d, e, h, run, fall = HIPS[n]
        self.eave, self.peak, self.high = e, d * 0.5, h
        if abs(self.shape.bounds[3] - d) < 0.021:
            d = self.shape.bounds[3] + 0.001
        main = self.shape.intersection(sh.box(-12, -2, 12, d))
        prism(self, main, -2.136, e, self.wall, self.role, roof=None)
        # Keep the L-shaped return at 83 inside its surveyed footprint.
        x = self.x
        a = x - side * self.w / 2
        b = x + side * (self.w / 2 + 0.134)
        if n in ("83", "68"):
            low = main.intersection(
                sh.box(b - 0.042, 4.971 if n == "83" else 8.074, 9, 15)
            )
            prism(self, low, e - 0.011, e + 0.021, self.wall, roof=SLATE)
        head = -0.159
        tail = d + 0.088
        p = (a, head, e)
        q = (b, head, e)
        t = (b, tail, e)
        u = (a, tail, e)
        r = (a + side * run, d * 0.5, h)
        ridge = (a, d * 0.5, h)
        for pts in ([p, q, r, ridge], [q, t, r], [t, u, ridge, r]):
            self.poly(pts[::side], self.tile, "tile")
        self.poly([(a, d, e), (a, 0, e), ridge][::side], self.wall, self.role)
        self.box((a + b) * 0.5, -0.101, e - 0.119, abs(b - a), 0.186, 0.127, WHITE)
        self.box((a + b) * 0.5, -0.137, e + 0.003, abs(b - a), 0.137, 0.071, DARK)
        self.box(b, d * 0.5, e - 0.123, 0.111, d + 0.311, 0.145, WHITE)
        self.box(
            a + side * run * 0.5,
            d * 0.5,
            h - 0.061,
            run + 0.031,
            0.149,
            0.113,
            self.tile,
            "tile",
        )
        rear = self.shape.intersection(sh.box(-12, d, 12, 28))
        if rear.area > 0.028:
            if n == "75":
                prism(self, rear, 1.526, 1.708, (126, 92, 71), roof=(158, 125, 86))
                for i in range(10):
                    self.box(
                        -2.194, 8.591 + i * 0.338, -0.531, 0.081, 0.092, 2.986, HEATH
                    )
                self.box(-2.194, 10.113, 2.454, 0.101, 3.247, 0.093, HEATH)
                for j in [-1.881, 0.364]:
                    self.box(j, 11.543, -1.172, 0.194, 0.231, 2.781, HEATH)
                self.angles.append((math.pi, -0.643, 8.415))
                opening(self, 0, 0.082, 1.749, 1.619, 1.849, 2, 2, WHITE)
                self.angles.pop()
                return
            if fall:
                prism(
                    self,
                    rear,
                    -1.263,
                    e,
                    self.wall,
                    self.role,
                    axis=1,
                    ridge=d - 0.006,
                    rise=fall,
                    roof=self.tile,
                )
            else:
                top = {
                    "4": 5.747,
                    "6": 5.641,
                    "40": 3.162,
                    "44": 5.517,
                    "46": 5.502,
                    "83": 6.946,
                }[n]
                low = rear.intersection(sh.box(-11, d, 11, 12.361))
                prism(self, low, -1.461, top, self.wall, self.role, roof=SLATE)
                last = rear.intersection(sh.box(-11, 12.361, 11, 27))
                if last.area > 0.021:
                    prism(
                        self,
                        last,
                        -1.462,
                        2.746 if n in ("44", "46") else top - 0.288,
                        self.wall,
                        self.role,
                        roof=SLATE,
                    )
        # Rear openings face out of the longest exposed facade edge.
        a, b = max(pairwise(self.q), key=lambda l: l[0][0] - l[1][0])
        span = np.linalg.norm(a - b)
        if span > 1.043:
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            opening(self, 0, 0.05, 0.646, min(1.861, span - 0.32), 0.878, 2, 1)
            if n in ("4", "6", "73", "83"):
                self.light(
                    0,
                    0.059,
                    3.731 + (0.865 if n in ("73", "83") else 0),
                    min(1.629, span - 0.372),
                    1.143,
                )
            self.angles.pop()

    def sash_window(self, x, z, w=1.087, h=1.409, panes=1):
        opening(self, x, 0.051, z, w, h, panes, 2, WHITE)
        self.box(x, -0.163, z - 0.135, w + 0.216, 0.191, 0.076, (97, 94, 85))
        self.box(x, -0.064, z + h + 0.124, w + 0.243, 0.168, 0.137, IVORY, "paint")

    def pair(self):
        n = self.number
        x = self.x
        e = self.eave
        s = self.hand
        b = self.box
        if n == "4":
            self.light(x, 0.045, 0.798, 1.726, 1.45, 3)
            self.light(x, 0.045, e - 1.786, 1.261, 1.317, 2)
            for j in range(21):
                b(
                    x + (j - 10) * 0.097,
                    -0.069,
                    2.435,
                    0.083,
                    0.128,
                    0.174,
                    HEATH,
                    "brick",
                )
            self.flue(-1.518)
        elif n in ("44", "40"):
            lower = 1.841 if n == "44" else 1.721
            if n == "40":
                b(x, -0.088, 0.706, 1.977, 0.235, 1.694, WHITE)
            self.light(x, 0.209 if n == "40" else 0.057, 0.781, lower, 1.403, 3)
            if n == "44":
                self.light(x, 0.065, e - 1.765, 1.838, 1.403, 3)
            else:
                self.sash_window(x, e - 1.872, 1.138, 1.386, 2)
                for z, w, d, c in [
                    (0.763, 1.963, 0.104, (74, 99, 67)),
                    (e - 1.867, 1.301, 0.089, (151, 166, 91)),
                ]:
                    for side in [-1, 1]:
                        for j in range(14):
                            b(
                                x + side * (w * 0.5 + 0.197),
                                -d,
                                z + j * 0.1,
                                0.387,
                                0.079,
                                0.091,
                                c,
                                "paint",
                            )
                self.flue(x - 1.649)
        else:
            self.sash_window(x, 0.769, 1.061, 1.529)
            self.sash_window(x, e - 1.843, 1.104, 1.401)
            if n == "46":
                b(x, -0.044, 2.861, self.w, 0.122, 0.151, HEATH, "brick")
        # The entry opens along the path and is not on the narrow front.
        edge = x + s * self.w * 0.5
        self.angles.append((s * math.pi * 0.5, edge, 2.873))
        self.entry(0, 0, 1.045, 0.039, False)
        if n in ("4", "44"):
            opening(self, s * 2.23, 0.037, 0.963, 0.899, 1.049, 1, 1, WHITE)
            opening(self, s * 2.319, 0.038, 3.532, 0.627, 1.134, 1, 1, WHITE)
        self.angles.pop()
        b(x - s * (self.w * 0.5 - 0.09), -0.079, -0.776, 0.076, 0.119, e + 0.644, DARK)

    def terrace(self):
        n = self.number
        e, z = self.eave, self.base
        x = self.x - self.hand * 0.179 * self.w
        dx = self.x + self.hand * 0.294 * self.w
        if n == "17":
            self.box(
                x, -0.043, z + 1.711, 2.202, 0.151, e - z - 1.835, self.panel, "paint"
            )
            self.light(x, 0.137, e - 1.57, 1.976, 1.284, 3)
            self.box(-0.256, -0.297, z - 0.414, 3.448, 0.691, 2.867, CLAY, "brick")
            self.entry(-0.253, -0.658, 1.127, z + 0.129, False)
            for xx in (-1.339, 0.841):
                self.light(xx, 0.714, z + 0.897, 0.873, 1.402, 1)
            self.box(-0.237, -0.356, z + 2.436, 3.628, 0.847, 0.104, WHITE)
            self.box(-0.243, -0.298, z + 2.537, 3.654, 0.811, 0.079, SLATE)
            self.box(-1.943, -0.681, z - 0.423, 0.081, 0.119, e - z + 0.316, WHITE)
            return
        w = self.w * 0.551
        self.box(
            x, -0.042, z + 0.511, w + 0.167, 0.147, e - z - 0.573, self.panel, "paint"
        )
        for h0, h in [
            (z + (0.228 if n == "3" else 0.811), 1.882 if n == "3" else 1.273),
            (e - 1.44, 1.193),
        ]:
            self.light(x, 0.152, h0, w, h, 3)
            if n == "3" and h0 < z + 0.719:
                self.box(x, -0.279, h0 + 0.664, w, 0.055, 0.061, WHITE)
        if n == "49":
            for j in range(6):
                self.box(x, -0.133, j * 0.139 - 0.073, w + 0.135, 0.091, 0.13, WHITE)
        self.box(self.x, -0.263, e - 0.179, self.w, 0.591, 0.132, WHITE)
        self.box(self.x, -0.239, e - 0.059, self.w, 0.603, 0.07, SLATE)
        # Glazed projecting porch, sloped path to the white threshold.
        d = 0.417 if n in ("5", "7", "11") else 0.737 if n == "39" else 0.508
        self.box(dx, -d * 0.5, z - 0.345, 1.323, d + 0.019, 2.566, WHITE)
        for side in (-1, 1):
            self.angles.append((side * math.pi / 2, dx + side * 0.658, -d * 0.5))
            opening(self, 0, 0.042, z + 0.776, d - 0.134, 1.233, 1, 1, WHITE)
            self.angles.pop()
        self.entry(dx, -d, 1.249, z + 0.103, False)
        self.box(dx, -d * 0.54, z + 2.216, 1.477, d + 0.175, 0.096, WHITE)
        self.box(dx, -d * 0.58, z + 2.306, 1.501, d + 0.176, 0.074, SLATE)
        self.box(
            x + self.w * 0.308, -0.196, z - 0.317, 0.062, 0.098, e - z + 0.131, WHITE
        )

    def end_group(self):
        n = self.number
        x = self.x
        e = self.eave
        b = self.box
        if n in ("68", "70"):
            s = self.hand
            u = x - s * 1.016
            dx = x + s * (self.w * 0.5 - 0.718)
            # Sill heights follow a raised street. Do not float the
            # entrance above the driving surface of the old terrain.
            z = max(-0.497, self.surface(dx, -0.216) + 0.347)
            self.entry(dx, 0, 1.062, z, False)
            if n == "70":
                opening(self, dx, 0.257, z + 0.227, 0.652, 1.567, 1, 2, WHITE)
            else:
                b(dx, -0.099, z + 2.237, 1.338, 0.232, 0.192, CLAY, "brick")
                opening(self, dx, 0.167, z + 2.021, 0.906, 0.153, 1, 1, WHITE)
            for t in (z + 0.842, e - 1.591):
                self.light(u, 0.068, t, 1.582 if n == "68" else 1.669, 1.212)
                if n == "68":
                    for j in range(1, 5):
                        b(
                            u + (j - 2.5) * 0.313,
                            -0.226,
                            t + 0.024,
                            0.025,
                            0.033,
                            1.16,
                            IVORY,
                        )
                    b(u, -0.222, t + 0.437, 1.52, 0.037, 0.025, IVORY)
                    b(u, -0.129, t + 1.352, 1.851, 0.221, 0.153, HEATH, "brick")
            left = x - s * (self.w * 0.5 - 0.091)
            b(left, -0.068, -1.65, 0.081, 0.107, e + 1.551, DARK)
            # Retain the existing low front boundary location and open drive.
            self.garden(x - s * self.w * 0.167, min(2.63, self.w * 0.46))
        elif n == "73":
            dx = x - 1.283
            z = 1.487
            self.entry(dx, 0, 0.951, z, False)
            b(dx, -0.104, z + 2.155, 1.268, 0.225, 0.173, IVORY)
            opening(self, x + 0.673, 0.061, 0.723, 1.039, 0.419, 3, 1, WHITE)
            opening(self, x + 0.673, 0.061, z + 0.616, 1.249, 1.387, 3, 3, WHITE)
            opening(self, x + 0.673, 0.061, e - 1.692, 1.196, 1.327, 3, 4, WHITE)
            b(x - 2.113, -0.067, 0.175, 0.091, 0.133, e - 0.319, WHITE)
            b(x + 0.671, -0.109, z + 2.182, 1.452, 0.223, 0.184, WHITE)
        elif n == "75":
            dx = x + 1.346
            z = 1.497
            self.entry(dx, 0, 0.951, z, False)
            for j in range(8):
                b(
                    dx,
                    -0.907 + j * 0.123,
                    z + 2.276 + j * 0.092,
                    1.727,
                    0.171,
                    0.097,
                    TILES,
                    "tile",
                )
            b(dx, -0.946, z + 2.184, 1.757, 0.149, 0.136, IVORY)
            for t in (z + 0.466, e - 1.983):
                opening(self, x - 0.717, 0.074, t, 1.021, 1.633, 5, 4, WHITE)
                self.poly(
                    [
                        (x - 1.312, -0.198, t + 1.683),
                        (x - 0.122, -0.198, t + 1.683),
                        (x + 0.026, -0.198, t + 1.946),
                        (x - 1.46, -0.198, t + 1.946),
                    ],
                    IVORY,
                    "paint",
                )
        elif n == "83":
            dx = x - 1.217
            z = self.base
            self.entry(dx, 0, 0.957, z, False)
            for u in (dx - 0.539, dx + 0.539):
                b(u, -0.112, z - 0.112, 0.122, 0.198, 2.389, IVORY)
            b(dx, -0.123, z + 2.263, 1.196, 0.22, 0.151, IVORY)
            for h in (z + 0.681, e - 1.861):
                opening(self, x + 0.81, 0.069, h, 1.161, 1.302, 1, 2, WHITE)
            # Glazing in the short wing behind the drive.
            opening(self, 2.063, -4.982, e - 1.693, 0.636, 1.043, 1, 1, WHITE)
            b(1.432, -0.092, z - 0.466, 0.081, 0.126, e - z + 0.37, DARK)
            self.flue(-2.103)

    def infill(self):
        n = self.number
        z, e = self.base, self.eave
        x = self.x
        b = self.box
        if n == "25a":
            # Brick vestibule, offset white entry, short tiled lean-to.
            b(x - 1.09, -0.301, z - 0.441, 2.513, 0.633, 2.899, CLAY, "brick")
            door = x - 0.745
            b(door, -0.655, z - 0.021, 1.049, 0.146, 2.157, WHITE)
            b(door, -0.733, z + 0.045, 0.893, 0.085, 1.973, IVORY)
            b(door, -0.879, z - 1.194, 1.037, 0.63, 1.173, ASH, "stone")

            # A single oval pane under a raised bead, not two transom lights.
            def oval(t, r):
                return (
                    door + r * 0.239 * math.cos(t),
                    -0.788,
                    z + 1.341 + r * 0.38 * math.sin(t),
                )

            for a, beta in pairwise(np.linspace(0, math.tau, 25)):
                self.poly(
                    [oval(a, 0), oval(a, 1), oval(beta, 1)], (63, 75, 77), "glass"
                )
                self.poly(
                    [oval(a, 1), oval(a, 1.119), oval(beta, 1.119), oval(beta, 1)],
                    WHITE,
                    "paint",
                )
            b(door, -0.81, z + 0.725, 0.267, 0.079, 0.061, DARK)
            b(door + 0.362, -0.813, z + 0.857, 0.042, 0.09, 0.125, WHITE)
            for dx in [-0.183, 0.183]:
                b(door + dx, -0.79, z + 0.168, 0.286, 0.057, 0.419, WHITE)
            tube(self, x + 0.1, -0.7, [(-0.451, 0.043), (z + 2.34, 0.043)], DARK, 8)
            tube(
                self,
                x + self.w * 0.5 - 0.113,
                -0.093,
                [(-0.543, 0.047), (e - 0.032, 0.047)],
                DARK,
                8,
            )
            b(x + 0.423, -0.072, z + 0.802, 0.293, 0.174, 0.516, WHITE)
            opening(self, x - 1.676, 0.657, z + 1.241, 0.526, 0.771, 1, 1, WHITE)
            for j in range(6):
                b(
                    x - 1.124,
                    -0.76 + j * 0.131,
                    z + 2.394 + j * 0.069,
                    2.806,
                    0.201,
                    0.084,
                    SLATE,
                    "tile",
                )
            b(x - 1.124, -0.791, z + 2.304, 2.866, 0.159, 0.124, WHITE)
            self.light(x + 1.229, 0.056, z + 0.974, 1.192, 1.073, 2)
            self.light(x + 1.229, 0.056, e - 1.711, 1.231, 1.202, 2)
            self.light(x - 1.497, 0.056, e - 1.718, 0.801, 1.243, 1)
        elif n == "34":
            self.entry(x + 1.827, 0, 1.512, z + 0.041, False)
            self.light(x - 0.087, 0.06, 0.911, 1.632, 1.209, 3)
            for u in (x - 0.057, x + 1.925):
                self.light(u, 0.049, e - 1.569, 1.476, 1.241, 2)
            b(x + 0.869, -0.086, -0.813, 0.086, 0.137, e + 0.796, DARK)
            self.angles.append((math.pi * 0.5, x + self.w / 2, 3.42))
            self.light(0, 0.074, 1.126, 0.918, 0.925, 2)
            self.angles.pop()
        elif n == "38":
            self.entry(x - 1.986, 0, 1.104, z, False)
            opening(self, x - 1.986, 0.067, z + 2.064, 1.021, 0.242, 1, 1, WHITE)
            self.sash_window(x - 1.986, e - 1.882, 0.788, 1.406)
            for h in (0.881, e - 1.839):
                self.sash_window(x + 0.849, h, 1.284, 1.421, 2)
        elif n == "48":
            b(x, -0.262, 2.892, 4.832, 0.558, 3.044, (106, 74, 56), "paint")
            for j in range(8):
                b(
                    x,
                    -0.583,
                    2.899 + j * 0.126,
                    4.843,
                    0.124,
                    0.117,
                    (99, 69, 56),
                    "paint",
                )
            for u in (x - 1.177, x + 1.177):
                self.light(u, 0.595, e - 1.982, 1.711, 1.413, 3)
            self.light(x - 0.698, 0.044, 0.915, 2.466, 1.331, 3)
            self.entry(x + 1.844, 0, 1.033, z, False)
            b(x, -0.433, e - 0.246, 5.116, 0.711, 0.136, IVORY)
            self.poly(
                [
                    (x - 2.463, -0.573, e - 0.162),
                    (x + 2.463, -0.573, e - 0.162),
                    (x, -0.573, e + 0.736),
                ],
                HEATH,
                "brick",
            )
            for sign in [-1, 1]:
                pts = [
                    (x, -0.771, e + 0.821),
                    (x + sign * 2.715, -0.771, e - 0.117),
                    (x + sign * 2.715, 2.629, e - 0.117),
                    (x, 2.629, e + 0.821),
                ]
                self.poly(pts[::sign], SLATE, "tile")
        elif n == "60a":
            self.entry(x + 1.169, 0, 0.981, z, False)
            for h in (0.954, e - 1.372):
                self.light(x - 0.667, 0.071, 1.015 if h < 2 else h, 1.764, 1.078, 3)
            b(x - 2.317, -0.112, -0.621, 0.086, 0.104, e + 0.568, WHITE)
        elif n == "60":
            # The driveway to 60a sees the end return. The other sale
            # photograph shows the left edge of this white entrance.
            self.entry(-1.983, 0, 1.032, z, False, drain=False)
            self.light(-1.988, 0.061, e - 1.639, 0.914, 1.098, 1)
            for y in (0.891, e - 1.671):
                self.light(0.667, 0.073, y, 2.126, 1.149, 3)
                b(0.667, -0.065, y + 1.149, 2.241, 0.157, 0.167, HEATH, "brick")
                b(0.667, -0.097, y - 0.058, 2.19, 0.158, 0.074, WHITE)
            tube(
                self,
                self.w * 0.5 - 0.183,
                -0.111,
                [(-0.553, 0.051), (e - 0.037, 0.051)],
                DARK,
                8,
            )
            b(1.921, -0.209, e - 0.823, 0.326, 0.372, 0.086, DARK)
            disc = 1.96
            for t, u in pairwise(np.linspace(0, math.tau, 13)):
                self.poly(
                    [
                        (disc, -0.39, e - 0.702),
                        (
                            disc + 0.258 * math.cos(t),
                            -0.384,
                            e - 0.702 + 0.209 * math.sin(t),
                        ),
                        (
                            disc + 0.258 * math.cos(u),
                            -0.384,
                            e - 0.702 + 0.209 * math.sin(u),
                        ),
                    ],
                    ASH,
                    "paint",
                )
        elif n == "62":
            # Three photographed vertical stacks straddle the mapped
            # title boundary. Preserve the white entry on this mesh.
            self.entry(-2.276, 0, 1.044, z, False, drain=False, label=False)
            b(-2.231, -0.158, 2.059, 1.303, 0.319, 0.332, IVORY, "ashlar")
            for dx in (-2.236, 2.126):
                self.sash_window(dx, e - 2.167, 0.603, 1.721)
                b(dx, -0.101, e - 2.283, 0.754, 0.221, 0.117, IVORY, "ashlar")
                b(dx, -0.083, e - 0.438, 0.899, 0.204, 0.233, IVORY, "ashlar")
            self.sash_window(-0.054, e - 2.097, 1.226, 1.684)
            b(-0.054, -0.093, e - 0.431, 1.473, 0.232, 0.224, IVORY, "ashlar")
            # Worn blue fanlight door with overpanel and pale lintel.
            self.door = (80, 108, 144)
            self.entry(2.156, 0, 1.111, z, False, drain=False)
            b(2.156, -0.159, z + 1.998, 1.107, 0.139, 0.394, (104, 126, 157))
            b(2.156, -0.098, z + 2.392, 1.266, 0.219, 0.288, IVORY, "ashlar")
            for j in range(4):
                a0 = math.pi * j / 4 + 0.04
                a1 = math.pi * (j + 1) / 4 - 0.04
                self.poly(
                    [
                        (2.156, -0.228, z + 1.56),
                        (
                            2.156 + 0.393 * math.cos(a0),
                            -0.228,
                            z + 1.56 + 0.354 * math.sin(a0),
                        ),
                        (
                            2.156 + 0.393 * math.cos(a1),
                            -0.228,
                            z + 1.56 + 0.354 * math.sin(a1),
                        ),
                    ],
                    DARK,
                    "glass",
                )
            pts = [(-1.436, 0), (-0.875, -0.613), (0.76, -0.613), (1.335, 0)]
            for a, d in pairwise(pts):
                w = np.linalg.norm(np.subtract(d, a))
                self.angles.append(
                    (math.atan2(*(np.subtract(d, a))[::-1]), *np.mean([a, d], axis=0))
                )
                b(0, 0.046, z - 0.931, w + 0.041, 0.133, 3.415, CLAY, "brick")
                opening(self, 0, 0.065, z + 0.601, w - 0.089, 1.65, 1, 1, WHITE)
                b(0, -0.119, z + 1.966, w + 0.067, 0.096, 0.077, WHITE)
                b(0, -0.059, z + 0.502, w + 0.063, 0.218, 0.089, STONE, "ashlar")
                b(0, -0.089, z + 2.281, w + 0.12, 0.237, 0.226, WHITE)
                b(0, -0.122, z + 2.511, w + 0.167, 0.263, 0.073, DARK)
                self.angles.pop()
            for a, d in pairwise(pts):
                self.poly(
                    [(*a, z + 2.558), (*d, z + 2.558), (-0.064, 0.052, z + 2.94)],
                    (105, 69, 54),
                    "tile",
                )
            self.flue(-1.114)
        else:
            for h in (0.796, e - 1.758):
                self.light(x, 0.042, h, 1.958, 1.267, 3 if n == "64" else 2)
            if n == "64":
                for side in (-1, 1):
                    b(x + side * 1.276, -0.074, 1.825, 0.082, 0.166, 0.263, DARK)
                b(x, -0.066, 0.535, 2.164, 0.183, 0.113, WHITE)
            else:
                self.angles.append((-math.pi / 2, x - self.w / 2, 3.697))
                self.entry(0, 0, 1.031, z, False)
                self.angles.pop()

    def addressed(self):
        n = self.number
        if n in HIPS:
            self.hip()
        else:
            if n == "7":
                self.cut, self.peak, self.pitch, self.high = 8.693, 4.217, 0.385, 7.043
                self.eave = self.high - self.pitch * self.peak
            self.mass()
        if n in ("4", "6", "8", "36", "40", "44", "46"):
            self.pair()
        elif n in ("3", "5", "7", "9", "11", "17", "39", "49"):
            self.terrace()
        elif n in ("68", "70", "73", "75", "83"):
            self.end_group()
        elif n == "52":
            self.twin()
            for p, q in pairwise(self.q):
                if max(p[1], q[1]) > 1.05 or q[0] <= p[0]:
                    continue
                w = np.linalg.norm(p - q)
                self.angles.append((math.atan2(*(q - p)[::-1]), *(p + q) * 0.5))
                self.box(0, -0.166, 5.939, w + 0.081, 0.318, 0.161, IVORY)
                self.box(0, -0.174, 6.089, w + 0.121, 0.347, 0.114, WHITE)
                self.angles.pop()
            opening(self, -0.217, -0.619, 2.147, 1.509, 0.347, 2, 1, WHITE)
        else:
            self.infill()


def build(m, key):
    if REGISTER[key].get("revised"):
        b = ArchiveGlen(rows()[key], REGISTER[key])
        b.addressed()
    else:
        b = Glen(rows()[key], REGISTER[key])
        previous_appearance(b)
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)


def previous_appearance(b):
    b.mass()
    if b.number in ("85", "87"):
        b.plain_pair()
    elif b.number == "52":
        b.twin()
    elif b.kind == "ribbon":
        b.ribbon()
    elif b.kind == "brick row":
        b.block()
    elif b.kind == "walk-up":
        b.flats()
    elif b.kind == "porch pair":
        b.late()
    elif b.kind.startswith("garage"):
        b.garages()
    else:
        b.sash()
