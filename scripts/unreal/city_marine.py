"""Marine Parade and Melbourne Street industrial ranges and wharf stock.

Individual profile breaks are in studies/city-pass/marine.json. Local X
follows the long side of the OSM footprint. ENU metres above v2 datum.
"""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_queens import Queens
from special_sites import Site
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/marine.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
IRON = (52, 54, 58)
ASH = (123, 128, 125)
WHITE = (220, 221, 212)
BLUE = (61, 81, 103)
TAN = (159, 140, 112)
STEEL = (147, 156, 159)
SKY = (141, 162, 166)
SAND = (176, 155, 123)
RED = (151, 72, 51)
MATERIALS = {
    "brick": (144, 86, 66),
    "tan": TAN,
    "charcoal": (90, 94, 97),
    "silver": STEEL,
    "white": WHITE,
    "sand": SAND,
    "rust": (154, 98, 74),
}
ROOF = (102, 103, 103)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


# ENU hardstanding extents within the fenced yard, clipped short of the roads.
APRON = {
    "3375": [(27.12, 938.641), (42.65, 934.63), (54.24, 973.76), (38.36, 978.523)],
    "3464": [
        (45.24, 1036.55),
        (87.71, 1025.314),
        (94.381, 1050.541),
        (51.39, 1062.344),
        (47.185, 1053.79),
    ],
    "3509": [(55.4, 1068.45), (77.5, 1061.72), (85.35, 1079.82), (62.65, 1086.84)],
    "3628": [
        (84.756, 1146.738),
        (104.861, 1139.513),
        (108.689, 1151.44),
        (88.167, 1158.89),
    ],
}


@lru_cache(maxsize=1)
def terrain():
    return np.asarray(json.loads(REPORT.read_bytes())["terrain"]["cm"]) * 0.01


def datum(east, north):
    u, v = (east + 2240) / 8, (1600 - north) / 8
    i, j = int(u), int(v)
    u -= i
    v -= j
    grid = terrain()
    return (
        grid[j, i] * (1 - max(u, v))
        + grid[j + 1, i + 1] * min(u, v)
        + grid[j, i + 1] * max(0, u - v)
        + grid[j + 1, i] * max(0, v - u)
    )


def paved(model, shape, colour, bias, *, elevation=datum):
    west, south, east, north = shape.bounds
    for x in np.arange(8 * math.floor(west / 8), east, 8):
        for y in np.arange(8 * math.floor(south / 8), north, 8):
            for corner in [(x, y), (x + 8, y + 8)]:
                triangle = sh.Polygon([(x, y + 8), corner, (x + 8, y)])
                for patch in sh.get_parts(shape.intersection(triangle)):
                    if patch.area < 0.0001:
                        continue
                    coords = sh.orient_polygons(patch).exterior.coords[:-1]
                    model.poly(
                        [(a, b, elevation(a, b) + bias) for a, b in coords],
                        colour,
                        "plain",
                    )


class Yard(Site):
    curtain = Queens.curtain

    def __init__(self, row, spec):
        self.spec = spec
        self.n = spec["unit"]
        self.kind = spec["type"]
        self.wall = MATERIALS[spec["finish"]]
        self.role = "brick" if spec["finish"] in ("brick", "tan") else "paint"
        ring = np.array(row["outline"][0])
        sides = np.diff(ring, axis=0)
        u = sides[np.argmax(np.linalg.norm(sides, axis=1))]
        u /= np.linalg.norm(u)
        if u.sum() < 0:
            u = -u
        v = np.array([-u[1], u[0]])
        axes = np.array([u, v]).T
        origin = (ring @ axes).min(axis=0) @ axes.T
        self.q = (ring - origin) @ axes
        self.q = np.round(self.q, 4)
        self.size = self.q.max(0)
        self.shape = sh.set_precision(sh.Polygon(self.q), 0.001)
        self.low = spec["eave"]
        self.top = spec["peak"]
        self.axis = spec["axis"]
        self.ridge = spec["ridge"]
        super().__init__(*origin, row["ground"], math.atan2(u[1], u[0]))

    def rise(self, x, y):
        lo, hi = self.low, self.top
        s = (x, y)[self.axis]
        r = self.ridge
        if self.kind == "hip":
            return max(
                lo, min(hi - 0.79 * abs(y - 9.11), lo + 0.79 * min(x, self.size[0] - x))
            )
        if self.kind == "four":
            return hi - abs(x % 21.90 - r) * 0.108
        if self.kind == "double":
            if x < 6.05:
                return 4.08 + x * 0.135
            return hi - min(abs(x - 9.62), abs(x - 16.74)) * 0.425
        if self.kind == "kiosk":
            return hi if x < 9.82 else 3.482
        if self.kind == "step":
            if x > 31.12:
                return 0.139
            if y > 16.04:
                return 3.964 - (y - 16.04) * 0.24
        if self.kind == "lean" and x > 12.96:
            return 2.615
        return hi - abs(s - r) * (hi - lo) / r

    def slabs(self):
        # Divide only at measured slope discontinuities.
        cuts = {
            "hip": ([4.28, 29.0], [4.78, 9.11, 13.44]),
            "four": (np.arange(10.95, 87.3, 10.95), []),
            "double": ([6.05, 9.62, 13.18, 16.74], []),
            "lean": ([6.61, 12.96], []),
            "kiosk": ([9.82], []),
            "step": ([31.12], [7.81, 16.04]),
            "flat": ([], []),
        }.get(self.kind, ([self.ridge], []) if self.axis == 0 else ([], [self.ridge]))
        for a, b in pairwise([-1, *cuts[0], 128]):
            for c, d in pairwise([-1, *cuts[1], 128]):
                p = self.shape.intersection(sh.box(a, c, b, d))
                for piece in sh.get_parts(p):
                    if piece.area > 0.01:
                        yield sh.orient_polygons(piece)

    def envelope(self):
        tiles = ROOF
        if self.n in (
            "3319",
            "3194",
            "3199",
            "3229",
            "3261",
            "3290",
            "3350",
            "3365",
            "3398",
            "3432",
            "3446",
        ):
            tiles = (197, 196, 182)
        if self.n == "3120":
            tiles = (79, 61, 55)
        for face in self.slabs():
            centre = np.array(face.representative_point().coords[0])

            def h(a, centre=centre):
                return self.rise(*(a + (centre - a) * 1.0e-6))

            colour = tiles
            if self.n == "3348":
                colour = (202, 199, 183) if centre[0] > 43.8 else (142, 135, 120)
            for a, b in pairwise(np.array(face.exterior.coords)):
                if self.shape.boundary.distance(sh.Point((a + b) / 2)) > 0.001:
                    if self.kind not in {
                        "step",
                        "lean",
                        "kiosk",
                        "double",
                        "southeast",
                        "lower",
                    }:
                        continue
                    # Only high side of internal eave should close the profile.
                    current = (a + b) / 2
                    outside = self.rise(*(current + (current - centre) * 0.0001))
                    if h(current) - outside < 0.04:
                        continue
                self.poly(
                    [(*a, -1.239), (*b, -1.239), (*b, h(b)), (*a, h(a))],
                    self.wall,
                    self.role,
                )
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(face)):
                points = np.array(sh.orient_polygons(tri).exterior.coords[:-1])
                self.poly(
                    [(*p, h(p)) for p in points],
                    colour,
                    "tile" if self.n == "3120" else "paint",
                )

    def stockpile(self):
        # Seven May 2024 EA surface. The steep west toe meets the retaining
        # wall of the works. No roof, doors or inferred processing building.
        heights = np.array(self.spec["survey"]["levels"])

        def z(p):
            u, v = np.clip(p * 0.5, [0, 0], [19.99, 11.99])
            i, j = int(u), int(v)
            s, t = u - i, v - j
            return (
                (1 - s) * (1 - t) * heights[j, i]
                + s * (1 - t) * heights[j, i + 1]
                + (1 - s) * t * heights[j + 1, i]
                + s * t * heights[j + 1, i + 1]
            )

        for x in range(0, 40, 2):
            for y in range(0, 24, 2):
                piece = self.shape.intersection(sh.box(x, y, x + 2, y + 2))
                if piece.area < 0.005:
                    continue
                for tri in sh.get_parts(sh.constrained_delaunay_triangles(piece)):
                    pts = np.array(sh.orient_polygons(tri).exterior.coords[:-1])
                    self.poly(
                        [(*p, z(p)) for p in pts],
                        np.array(SAND) * self.rng.uniform(0.96, 1.035),
                        "stone",
                    )
                    for a, b in pairwise([*pts, pts[0]]):
                        if self.shape.boundary.distance(sh.Point((a + b) / 2)) > 0.001:
                            continue
                        self.poly(
                            [(*a, -1.2), (*b, -1.2), (*b, z(b)), (*a, z(a))],
                            TAN,
                            "stone",
                        )
        self.box(4.16, 12.571, -0.867, 0.319, 19.723, 3.854, (146, 139, 122), "stone")
        self.box(
            20.36, 21.797, -0.867, 0.268 + 30.88, 0.361, 3.854, (146, 139, 122), "stone"
        )

    def storage(self):
        # EA shows an 11 x 3.5 m high patch on the east side only.
        prism(self, self.shape, -0.619, 0.041, TAN, "stone", roof=TAN)
        self.box(5.524, 1.805, -0.152, 10.954, 3.514, 3.072, self.wall, "paint")
        self.box(5.524, 1.805, 2.919, 11.011, 3.59, 0.077, (144, 105, 83), "paint")
        for x in np.arange(0.153, 11, 0.238):
            for y in (0.042, 3.578):
                self.box(x, y, 0.106, 0.081, 0.066, 2.632, (132, 93, 65), "paint")
        for y in (0.944, 2.671):
            self.box(11.029, y, 0.169, 0.066, 1.656, 2.512, (138, 91, 68), "paint")
            for s in (-0.421, 0.421):
                self.box(11.083, y + s, 0.241, 0.046, 0.046, 2.363, ASH, "paint")

    def court(self):
        prism(self, self.shape, -0.884, 0.109, TAN, "stone", roof=(137, 130, 116))
        self.box(1.387, 8.121, 0.061, 2.61, 15.882, 2.513, ASH, "paint")
        self.box(1.369, 8.121, 2.567, 2.734, 15.913, 0.097, STEEL, "paint")
        self.box(7.321, 1.089, 0.026, 9.751, 2.093, 3.164, IRON, "paint")
        self.box(7.353, 1.08, 3.18, 9.917, 2.16, 0.212, ASH, "paint")
        for i in range(5):
            self.box(
                15.46, 2.045 + i * 3.14, -0.139, 0.091, 0.091, 2.066, IRON, "paint"
            )
        for j in range(5):
            self.box(15.46, 8.326, 0.362 + j * 0.306, 0.036, 12.57, 0.045, ASH, "paint")

    def skylights(self):
        if self.kind == "four":
            for p in range(4):
                for x in (3.28, 6.81, 15.1, 18.57):
                    for y in np.arange(4.665, 75.33, 6.44):
                        self.lightpatch(x + p * 21.9, y, 1.386, 2.512)
        elif self.n == "3350":
            for x in np.linspace(3.117, 18.449, 4):
                self.lightpatch(x, 7.438, 1.154, 12.321)
        elif self.n == "3446":
            for x in (7.813, 11.493, 14.755, 18.523):
                for y in (2.934, 7.113):
                    self.lightpatch(x, y, 1.853, 1.079)
        elif self.kind == "light":
            axis = self.axis
            length = self.size[1 - axis]
            count = {"3290": 6, "3350": 4, "3432": 8}.get(
                self.n, max(2, round(length / 5))
            )
            for pos in (np.arange(count) + 0.5) * length / count:
                for y in (self.ridge * 0.57, self.ridge * 1.44):
                    args = [pos, y, 0.93, self.ridge * 0.444]
                    self.lightpatch(
                        *(args if axis else [args[1], args[0], args[3], args[2]])
                    )
        if self.n in {"3319", "3269"}:
            for x in np.arange(4.12, self.size[0] - 2.1, 6.21):
                y = 7.06
                z = self.rise(x, y)
                self.box(x, y, z - 0.14, 0.528, 0.529, 0.344, ASH, "paint")
                self.box(x, y, z + 0.183, 0.632, 0.638, 0.075, WHITE, "paint")

    def lightpatch(self, x, y, w, d):
        patch = [
            (x + i * w / 2, y + j * d / 2)
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        if self.shape.contains(sh.Polygon(patch)):
            self.poly(
                [(a, b, self.rise(a, b) + 0.063) for a, b in patch],
                (148, 157, 154) if self.n != "3348" or x > 43.8 else (165, 169, 159),
                "glass",
            )

    def overhead(self, x, w, h, c):
        self.box(x, -0.069, -0.161, w + 0.22, 0.186, h + 0.34, IRON, "paint")
        self.box(x, -0.169, 0.071, w, 0.071, h - 0.076, c, "paint")
        self.box(x, -0.181, h - 0.037, w + 0.28, 0.342, 0.294, ASH, "paint")
        for z in np.arange(0.216, h - 0.073, 0.161):
            self.box(x, -0.211, z, w, 0.017, 0.024, np.array(c) * 0.721, "paint")
        for side in (-1, 1):
            self.box(
                x + side * (w / 2 + 0.019),
                -0.224,
                -0.13,
                0.121,
                0.127,
                1.168,
                IRON,
                "paint",
            )
            self.box(
                x + side * (w / 2 + 0.019),
                -0.225,
                0.875,
                0.138,
                0.141,
                0.071,
                (212, 171, 64),
                "paint",
            )

    def entry(self, x, h=2.21, colour=BLUE):
        self.box(x, -0.092, -0.177, 1.171, 0.208, h + 0.271, IRON, "paint")
        self.box(x, -0.219, 0.033, 0.966, 0.056, h - 0.033, colour, "paint")
        self.box(x, -0.241, 1.335, 0.682, 0.061, 0.697, (59, 72, 75), "glass")
        self.box(x + 0.43, -0.278, 0.934, 0.069, 0.043, 0.114, WHITE, "paint")
        self.box(x, -0.305, h + 0.097, 1.53, 0.664, 0.115, IRON, "paint")

    def trading_bay(self, x, dx, typ, i, north):
        # Repeating paired-door sheds and vertically panelled office bays.
        red = north and i < 9
        accent = (151, 48, 46) if red else (54, 81, 112)
        if typ == "g":
            self.overhead(x, dx * 0.843, 4.127, accent if i % 3 else STEEL)
            return
        for sign in (-1, 1):
            xx = x + sign * dx * 0.253
            self.box(
                xx,
                -0.076,
                0.022,
                1.291,
                0.191,
                5.818,
                accent if north else WHITE,
                "paint",
            )
            self.curtain(xx, 0.241, 3.46, 1.151, 1.453, 1, 1)
            if (typ == "a" and sign < 0) or (typ == "b" and sign > 0):
                self.entry(xx, 2.157, accent)
            else:
                self.curtain(xx, 0.241, 1.058, 1.151, 1.137, 1, 1)
        if typ == "a":
            self.box(
                x + dx * 0.492, -0.243, 5.068, dx * 1.112, 0.271, 0.74, WHITE, "paint"
            )

    def parking(self, width, spacing, distance, length):
        # Follow the same terrain split as the road mesh. Stay clear of
        # carriageways, with a further setback for the north warehouse.
        local, world = self.angles.pop(), self.angles.pop()
        theta, dx, dy = local
        phi, ox, oy = world
        try:
            for x in np.arange(-width * 0.5 + 0.721, width * 0.5 - 0.619, spacing):
                pts = []
                for u, v in [
                    (x - 0.039, -distance),
                    (x + 0.039, -distance),
                    (x + 0.039, -distance - length),
                    (x - 0.039, -distance - length),
                ]:
                    a, b = (
                        dx + math.cos(theta) * u - math.sin(theta) * v,
                        dy + math.sin(theta) * u + math.cos(theta) * v,
                    )
                    pts.append(
                        (
                            ox + math.cos(phi) * a - math.sin(phi) * b,
                            oy + math.sin(phi) * a + math.cos(phi) * b,
                        )
                    )
                # Site.poly applies self.z, use a plain Site to avoid the double offset.
                marks = Site(0, 0, 0)
                paved(marks, sh.Polygon(pts), (204, 194, 164), 0.048)
                self.parts["plain"].extend(marks.parts["plain"])
        finally:
            self.angles.extend([world, local])

    def street(self, j, order):
        a, b = self.q[j : j + 2]
        width = np.linalg.norm(b - a)
        side = (b - a) / width
        dx = width / len(order)
        centre = (a + b) / 2
        self.angles.append((math.atan2(side[1], side[0]), *centre))
        if self.n == "3398" and j == 3:
            # MC1: the west opening is blue and the three small windows
            # are well separated. A short pale panel follows the last light.
            self.overhead(-5.616, 2.856, 1.934, (137, 172, 193))
            for x in (-6.132, -5.09):
                self.box(
                    x, -0.233, 0.086, 0.031, 0.064, 1.826, (177, 196, 203), "paint"
                )
            for x, w in ((-1.907, 1.367), (0.217, 1.324), (2.28, 1.102)):
                self.box(x, -0.053, 1.036, w, 0.162, 1.031, WHITE, "paint")
                self.box(
                    x, -0.127, 1.155, w - 0.223, 0.072, 0.792, (32, 47, 52), "glass"
                )
                self.box(x, -0.134, 1.021, w + 0.072, 0.192, 0.094, ASH, "paint")
            self.box(3.543, -0.071, 0.957, 1.292, 0.158, 1.174, WHITE, "paint")
            self.box(
                5.939, -0.051, 0.901, 1.228, 0.164, 1.099, (173, 161, 147), "paint"
            )
            for x, z in ((-0.014, 3.596), (6.841, 2.393)):
                self.box(x, -0.119, z - 0.062, 0.247, 0.243, 0.116, WHITE, "paint")
                self.box(x, -0.067, 2.082, 0.039, 0.069, z - 2.083, IRON, "paint")
            self.angles.pop()
            return
        for i, typ in enumerate(order):
            x = dx * (i - (len(order) - 1) * 0.5)
            lo = min(
                self.rise(*(centre + side * (x + q * dx))) for q in [-0.483, 0, 0.483]
            )
            if self.n == "3269" and j == 0 and i == len(order) - 1:
                continue
            if lo < 1.851:
                continue
            if self.n == "3348" and j in (0, 2):
                self.trading_bay(x, dx, typ, i, j == 2)
                continue
            ribs = self.spec["finish"] in ("white", "charcoal", "silver")
            if ribs:
                skirt = 0.923 if self.n != "3290" else 1.597
                self.box(x, -0.026, -0.411, dx, 0.11, skirt + 0.411, TAN, "brick")
                for xx in np.arange(x - dx * 0.479, x + dx * 0.48, 0.223):
                    self.box(
                        xx,
                        -0.033,
                        skirt,
                        0.036,
                        0.059,
                        lo - skirt - 0.147,
                        ASH,
                        "paint",
                    )
            if self.n == "3375":
                self.box(x, -0.103, 7.08, dx, 0.215, 0.281, WHITE, "paint")
                self.box(x, -0.117, 6.788, dx, 0.123, 0.257, ASH, "paint")
            if typ == "g":
                colour = {
                    "3261": (45, 57, 83),
                    "3319": (46, 44, 41),
                    "3398": (103, 117, 126),
                    "3350": STEEL,
                    "3269": IRON,
                    "3290": IRON,
                    "3446": IRON,
                }.get(self.n, ASH)
                self.overhead(x, min(dx * 0.801, 5.838), min(lo - 0.552, 4.766), colour)
            elif typ == "d":
                self.entry(x, min(lo - 0.43, 2.204))
                if dx > 2.52:
                    self.box(
                        x - 0.926, -0.163, 1.242, 0.49, 0.09, 0.353, WHITE, "paint"
                    )
                    self.box(
                        x - 0.934, -0.224, 1.481, 0.462, 0.09, 0.082, BLUE, "paint"
                    )
                if lo > 5.813:
                    self.curtain(
                        x, 0.122, lo - 2.217, min(dx * 0.684, 2.771), 1.286, 2, 1
                    )
            elif typ == "w":
                if self.n == "3375":
                    for z in (1.044, 4.282):
                        self.curtain(x, 0.093, z, dx * 0.64, 1.448, 3, 1)
                        self.box(
                            x,
                            -0.127,
                            z - 0.117,
                            dx * 0.692,
                            0.239,
                            0.126,
                            WHITE,
                            "stone",
                        )
                elif self.n in {"3120", "3169"}:
                    self.curtain(x, 0.106, lo - 1.868, dx * 0.881, 1.155, 4, 1)
                    if self.n == "3120":
                        self.curtain(x, 0.106, 1.427, dx * 0.783, 1.141, 3, 1)
                else:
                    self.curtain(
                        x, 0.099, 1.226, dx * 0.784, min(lo - 1.55, 1.221), 3, 1
                    )
            if i and typ != "g":
                self.box(
                    x - dx * 0.5,
                    -0.088,
                    -0.358,
                    0.103,
                    0.117,
                    lo + 0.324,
                    IRON,
                    "paint",
                )
            if self.n in ("3269", "3375", "3319", "3432", "3290", "3350"):
                self.box(x, -0.071, lo - 0.132, dx, 0.201, 0.129, ASH, "paint")
        if self.n == "3375" and j == 2:
            self.box(0, -1.589, 2.897, 7.994, 3.255, 0.296, IRON, "paint")
            for x in (-3.727, 3.727):
                self.box(x, -2.965, -0.472, 0.139, 0.139, 3.412, IRON, "paint")
        if self.n == "3290" and j == 3:
            for end in (-1, 1):
                self.box(
                    end * (width * 0.5 - 0.11),
                    -0.077,
                    -0.36,
                    0.194,
                    0.209,
                    6.482,
                    WHITE,
                    "paint",
                )
        if self.n == "3120" and j == 7:
            self.box(0, -0.817, 2.46, 2.53, 1.67, 0.121, ASH, "paint")
            for end in (-1, 1):
                self.box(end * 1.12, -1.389, -0.319, 0.091, 0.091, 2.789, IRON, "paint")
        if self.n in {"3269", "3398"} and j == 0:
            self.parking(width, 2.644, 0.597, 2.863 if self.n == "3269" else 3.61)
        if self.n == "3432" and j == 1:
            self.parking(width, 2.644, 0.581, 1.261)
        if self.n == "3348" and j == 0:
            self.parking(width, 5.548, 2.123, 3.327)
        self.angles.pop()

    def frontage(self):
        if self.kind == "pile":
            return self.stockpile()
        if self.kind == "cabin":
            return self.storage()
        if self.kind == "yard":
            return self.court()
        self.envelope()
        self.skylights()
        for edge, order in self.spec["facades"].items():
            self.street(int(edge), order)


def build(m, key):
    b = Yard(rows()[key], REGISTER[key])
    b.frontage()
    if b.n in APRON:
        surface = Site(0, 0, 0)
        paved(
            surface,
            sh.Polygon(APRON[b.n]),
            (129, 125, 116) if b.n == "3375" else (151, 143, 125),
            0.043,
        )
        m.parts["plain"].extend(surface.parts["plain"])
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
