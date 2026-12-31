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
                self.box(dx, -1.089 + i*0.144, z + 2.364 + i*0.079, 1.804,
                         0.188, 0.097, TILES, "tile")
            self.box(dx, -1.154, z+2.31, 1.838, 0.116, 0.109, WHITE)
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
            for xx in (x-1.747,x,x+1.747):
                self.box(xx,-1.829,z-0.46,0.117,0.132,1.42,METAL)
            for dz in (0.17,0.794):
                self.box(x,-1.838,z+dz,3.627,0.104,0.116,METAL)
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


def build(m, key):
    b = Glen(rows()[key], REGISTER[key])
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
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
