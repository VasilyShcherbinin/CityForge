"""Holland Road, Woolston. Paired hipped houses and Church Road corner.

The original footprints carry the side extensions and outbuildings.
Each pair shares a ridge line, but front windows follow the photographed half.
"""

import json
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_stmary import (
    ASH,
    BLACK,
    CHARCOAL,
    CLAY,
    FRAME,
    IVORY,
    SLATE,
    TILES,
)
from city_stmary import Plot as Terrace
from old_landmarks import tube
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/holland.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
YELLOW = (184, 147, 85)
EARTH = (160, 102, 83)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    def paving(self, shape):
        # Clipping a garden against the detailed boundary can leave collinear
        # retraced segments. Remove negligible triangles before terrain sampling.
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(shape)):
            if tri.area < 0.00001:
                continue
            self.poly(
                [
                    (x, y, self.surface(x, y) + 0.036)
                    for x, y in sh.orient_polygons(tri).exterior.coords[:-1]
                ],
                ASH,
                "stone",
            )

    def joint(self, shape, s):
        # A half hip has two unequal ends. The high edge sits on the party line.
        h = self.peak
        prism(self, shape, -1.848, h, self.wall, self.role, roof=None)

        def span(y):
            pts = sh.get_coordinates(
                shape.intersection(sh.LineString([(-15, y), (15, y)]))
            )
            return min(pts[:, 0]), max(pts[:, 0])

        l, r = span(0.0001)
        L, R = span(self.cut - 0.0001)
        lf, rf, rb, lb = (l, 0, h), (r, 0, h), (R, self.cut, h), (L, self.cut, h)
        a = 0.347 * self.cut
        b = 0.658 * self.cut
        near = (span(a)[int(s > 0)], a, self.high)
        far = (span(b)[int(s > 0)], b, self.high)
        for face in (
            [lf, rf, near],
            [rf, rb, far, near],
            [rb, lb, far],
            [lb, lf, near, far],
        ):
            self.poly(face, SLATE, "tile")
        self.box(0, -0.053, h - 0.123, self.width, 0.212, 0.153, CHARCOAL, "paint")

    def bay(self, x, z, full):
        # Short vertical panes on both angled sides. Tile courses on the two-level bay.
        p = np.array(
            [[-1.37, 0.028], [-0.849, -0.536], [0.849, -0.536], [1.37, 0.028]]
        ) + [x, 0]
        for a, c in pairwise(p):
            span = np.linalg.norm(c - a)
            self.angles.append((np.arctan2(*(c - a)[::-1]), *((a + c) * 0.5)))
            self.box(0, 0.25, -0.642, span, 0.528, z + 1.49, self.wall, "brick")
            for level in range(2 if full else 1):
                dz = z + 0.735 + level * 2.632
                opening(
                    self,
                    0,
                    0.105,
                    dz,
                    span - 0.128,
                    1.442,
                    3 if span > 1 else 1,
                    1,
                    FRAME,
                )
                self.box(0, -0.221, dz + 1.083, span, 0.065, 0.048, FRAME, "paint")
            if full:
                for i in range(8):
                    self.box(
                        0,
                        -0.061,
                        z + 2.243 + i * 0.135,
                        span,
                        0.184,
                        0.142,
                        (118 + 4 * (i % 3), 75, 58),
                        "tile",
                    )
            self.angles.pop()
        z1 = self.peak - 0.047 if full else z + 2.322
        self.box(x, -0.305, z1 - 0.154, 2.532, 0.596, 0.169, CHARCOAL, "paint")
        if not full:
            self.poly(
                [
                    (*p[1], z1),
                    (*p[2], z1),
                    (x + 0.696, 0.017, z1 + 0.462),
                    (x - 0.696, 0.017, z1 + 0.462),
                ],
                TILES,
                "tile",
            )
            self.poly(
                [(*p[0], z1), (*p[1], z1), (x - 0.696, 0.017, z1 + 0.462)],
                TILES,
                "tile",
            )
            self.poly(
                [(*p[2], z1), (*p[3], z1), (x + 0.696, 0.017, z1 + 0.462)],
                TILES,
                "tile",
            )

    def semi(self):
        s = self.hand
        main = self.shape.intersection(sh.box(-13, -1, 13, self.cut))
        self.joint(main, s)
        self.body(self.shape.difference(main), self.back)
        w = self.width
        b = self.base
        x = -s * 0.161
        self.bay(x, b, self.style == "tall")
        if self.style == "short":
            opening(self, x, 0.132, b + 3.332, 1.446, 1.647, 2, 1, FRAME)
            self.box(x, -0.247, b + 4.577, 1.435, 0.084, 0.049, FRAME, "paint")
        # A single common downpipe along each party line.
        if s < 0:
            self.box(
                s * (w / 2 - 0.094),
                -0.153,
                b - 0.265,
                0.099,
                0.174,
                self.peak - b + 0.203,
                FRAME if self.style == "short" else BLACK,
                "paint",
            )
        if self.number in ("06878", "06879"):
            # Vertical buff corner toothed into the red street wall.
            self.box(
                -s * (w * 0.5 - 0.131),
                -0.019,
                -0.589,
                0.278,
                0.093,
                self.peak + 0.568,
                YELLOW,
                "brick",
            )
            for z in np.arange(0.047, self.peak - 0.132, 0.294):
                self.box(
                    -s * (w * 0.5 - 0.173),
                    -0.055,
                    z,
                    0.347,
                    0.062,
                    0.154,
                    YELLOW,
                    "brick",
                )
        if self.number in ("06878", "06876"):
            a = s * (w / 2 - 0.43)
            self.box(
                a,
                self.cut * 0.497,
                self.high - 0.824,
                0.854,
                0.952,
                1.73,
                YELLOW,
                "brick",
            )
            for y in (-0.219, 0.219):
                tube(
                    self,
                    a,
                    self.cut * 0.497 + y,
                    [(self.high + 0.879, 0.114), (self.high + 1.246, 0.152)],
                    CLAY,
                    8,
                )
        # Doors lie down the outside passage, never cut the front bay.
        i = max(
            (i for i, (a, c) in enumerate(pairwise(self.q)) if (a[0] + c[0]) * s < 0),
            key=lambda i: np.linalg.norm(self.q[i] - self.q[i + 1]),
        )
        edge = self.run(i)
        entry = s * (edge / 2 - 3.596)
        self.door_leaf(entry, b, FRAME, True)
        opening(self, entry + s * 1.362, 0.105, b + 3.891, 0.61, 1.023, 1, 1, FRAME)
        self.angles.pop()
        self.paving(sh.box(-1.742, -4.302, 1.742, -0.514))
        if self.number in ("06879", "06876"):
            for j in range(5):
                x = -s * (w / 2 - 0.5)
                y = -1.104 - 0.433 * j
                shrub(
                    self,
                    x,
                    -y,
                    self.surface(x, y) - 0.146,
                    0.714,
                    1.306 + 0.242 * (j % 3),
                )
        if self.number == "06877":
            self.box(1.998, -2.412, -0.412, 0.234, 3.659, 0.783, self.wall, "brick")
            for j in range(5):
                shrub(self, 1.94, 1.323 + j * 0.622, 0.331, 0.465, 0.618 + 0.176 * j)

    def threshold(self, left, right, apron=False):
        """Hard edge against Holland Road, following the 8 m terrain mesh."""

        # The standard 7.1 m carriageway reaches within ~15 cm of these doors.
        # Keep the wall behind the replaced kerb and preserve the service turn.
        def row(a, b, front, back, colour, height, step=False):
            for start in np.arange(a, b, 0.83):
                stop = min(start + 0.83, b)
                corners = [(start, front), (stop, front), (stop, back), (start, back)]
                face = [(x, y, self.surface(x, y) + height) for x, y in corners]
                self.poly(face, colour, "stone")
                if not step:
                    continue
                for i in (0, 1, 3):
                    x, y, z = face[i]
                    u, v, w = face[(i + 1) % 4]
                    if i == 1 and stop < b or i == 3 and start > a:
                        continue
                    self.poly(
                        [(x, y, z - 0.151), (u, v, w - 0.151), (u, v, w), (x, y, z)],
                        colour,
                        "stone",
                    )

        edge = -1.341
        if apron:
            row(left, right, edge, 0.012, (141, 130, 118), 0.097, True)
            row(3.267, right, 0.012, 5.486, (139, 127, 115), 0.097, True)
            row(1.858, 3.267, 0.012, 1.785, (169, 156, 131), 0.103, True)
            return
        row(left, right, edge, edge + 0.148, (179, 171, 159), 0.145, True)
        row(left, right, edge + 0.148, 0.015, (121, 115, 108), 0.127, True)

    def corner(self):
        # A clipped two-storey corner, joined against the previously reconstructed
        # Church Road dormer wing. Keep openings off the shared walls.
        self.threshold(-4.529, 6.139)
        self.wall = (212, 190, 149)
        h = self.peak
        prism(self, self.shape, -1.618, h, self.wall, self.role, roof=None)
        peak = (-0.881, 2.441, self.high)
        rear = (-1.718, 5.981, self.high)
        for i, (a, c) in enumerate(pairwise(self.q)):
            verts = [(*a, h), (*c, h)]
            if i == 0:
                verts.extend([peak, rear])
            elif i == 6:
                verts.extend([rear, peak])
            else:
                verts.append(peak if i <= 5 else rear)
            self.poly(verts, SLATE, "tile")
        b = self.base
        self.door_leaf(-0.362, b, BLACK)
        opening(self, -0.362, 0.114, b + 2.098, 0.769, 0.43, 1, 1, FRAME)
        for x, w in ((-2.638, 0.917), (-0.413, 0.579), (2.785, 1.027)):
            opening(self, x, 0.105, b + 3.676, w, 1.434, 1, 2, FRAME)
            self.box(x, -0.169, b + 3.568, w + 0.31, 0.304, 0.099, CHARCOAL, "paint")
        opening(self, -2.647, 0.121, b + 0.737, 1.023, 1.631, 1, 2, FRAME)
        opening(self, 2.71, 0.128, b + 0.722, 2.211, 1.63, 2, 1, FRAME)
        self.box(2.71, -0.244, b + 1.932, 2.221, 0.072, 0.058, FRAME, "paint")
        self.run(3)
        opening(self, -0.082, 0.117, b + 0.719, 1.628, 1.6, 2, 1, FRAME)
        opening(self, 0.199, 0.121, b + 3.66, 0.875, 1.353, 1, 2, FRAME)
        self.angles.pop()
        self.box(-2.91, -0.693, b - 0.753, 3.009, 0.226, 1.552, CLAY, "brick")
        for x in (-4.37, -1.453, 0.489):
            self.box(x, -0.69, b - 0.537, 0.298, 0.271, 1.535, CLAY, "brick")
        self.box(-0.343, -0.311, b - 0.434, 1.237, 0.612, 0.492, ASH, "stone")
        self.box(0.835, -0.092, b + 0.421, 0.482, 0.228, 0.637, FRAME, "paint")
        self.box(0.835, -0.196, b + 0.483, 0.372, 0.035, 0.512, IVORY, "paint")
        # Copings at the gate, with dark damp course.
        self.box(0, -0.036, b - 0.422, 8.997, 0.131, 0.621, (71, 64, 56), "brick")
        self.box(-2.91, -0.693, b + 0.803, 3.009, 0.248, 0.063, (119, 77, 53), "brick")
        for x in (-4.37, -1.453, 0.489):
            self.box(x, -0.69, b + 0.985, 0.331, 0.309, 0.056, (131, 79, 54), "brick")
        for x in (-2.638, -0.413, 2.785):
            self.box(
                x,
                -0.152,
                b + 4.832,
                1.031 if x != -0.413 else 0.587,
                0.051,
                0.056,
                FRAME,
                "paint",
            )
        # Project the dark hip eaves across all three street edges.
        for i in (1, 2, 3):
            w = self.run(i)
            self.box(0, -0.076, h - 0.142, w + 0.132, 0.245, 0.154, CHARCOAL, "paint")
            self.angles.pop()

    def buff(self):
        s = self.hand
        h = self.peak
        # EA detects a large open garden behind No. 6. Stop high walls at
        # the measured return and retain the surveyed garage at No. 8.
        front = self.shape.intersection(sh.box(-9, -1, 9, self.cut))
        if self.number == "06867":
            self.paving(self.shape.difference(front))
        if self.number == "06868":
            self.body(
                self.shape.intersection(sh.box(-9, self.cut, 9, 13.176)), self.back
            )
        prism(self, front, -1.713, h, self.wall, self.role, roof=None)
        for a, c in pairwise(sh.orient_polygons(front).exterior.coords):
            target = (s * 1.647, 5.816, self.high)
            self.poly([(*a, h), (*c, h), target], SLATE, "tile")

        b = self.base
        w = self.width
        self.threshold(-w / 2, w / 2)
        self.box(0, -0.103, h - 0.118, w, 0.274, 0.135, CHARCOAL, "paint")
        self.box(0, -0.073, b + 2.856, w, 0.192, h - b - 2.801, IVORY, "paint")
        self.box(0, -0.124, b + 2.741, w, 0.269, 0.182, FRAME, "paint")
        # A single common downpipe along each party line.
        if s < 0:
            self.box(
                s * (w / 2 - 0.136),
                -0.228,
                b - 0.385,
                0.076,
                0.144,
                h - b + 0.282,
                BLACK,
                "paint",
            )
        if self.number == "06868":
            opening(self, -0.193, 0.212, b + 3.517, 1.597, 1.502, 2, 2, FRAME)
        else:
            opening(self, 0.291, 0.212, b + 3.517, 1.042, 1.502, 1, 2, FRAME)
        if self.number == "06867":
            self.threshold(w / 2, 6.234, True)
            self.wall = (162, 89, 62)
            self.poly(
                [
                    (-0.315, -0.267, b + 2.181),
                    (0.897, -0.267, b + 2.181),
                    (1.181, -0.267, b + 2.587),
                    (-0.599, -0.267, b + 2.587),
                ],
                IVORY,
                "stone",
            )
            self.box(0.292, -0.163, b + 0.578, 1.331, 0.252, 0.091, FRAME, "stone")
            for x in (-1.722, 1.762):
                self.box(
                    x, -0.748, b + 0.807, 0.351, 0.312, 0.078, (190, 111, 75), "brick"
                )
            self.box(0, -0.744, b + 0.673, 3.633, 0.273, 0.082, (183, 109, 77), "brick")
            self.sash(-s * 0.293, b + 0.658, 1.188, 1.521)
            self.box(0, -0.744, b - 0.617, 3.62, 0.248, 1.302, self.wall, "brick")
            for x in (-1.722, 1.762):
                self.box(x, -0.748, b - 0.428, 0.317, 0.272, 1.231, self.wall, "brick")
            self.box(
                1.925, 2.754, b + 2.847, 0.129, 5.565, h - b - 2.821, IVORY, "paint"
            )
            self.angles.append((0, 4.168, 5.522))
            self.box(0, -0.074, b + 2.869, 4.431, 0.173, h - b - 2.822, IVORY, "paint")
            for z in (b + 0.837, b + 3.476):
                opening(self, 0, 0.183, z, 1.132, 1.408, 1, 2, FRAME)
            self.angles.pop()
            self.box(2.561, 3.658, -0.463, 1.341, 3.976, b + 3.131, self.wall, "brick")
            self.box(2.56, 3.591, b + 2.642, 1.489, 4.069, 0.083, SLATE, "tile")
            opening(self, 2.561, -1.427, b + 0.985, 0.571, 0.983, 1, 1, FRAME)
            self.angles.append((np.pi / 2, 3.232, 3.776))
            self.door_leaf(0, b, FRAME, True)
            self.angles.pop()
            # Timber boundary fence beside the driveway. Its first bay is
            # behind the dropped kerb, rather than across the footway.
            for i in range(3):
                y = 1.051 + i * 1.765
                self.box(6.176, y, -0.218, 0.072, 1.752, 2.422, (144, 103, 81), "plain")
                for z in (0.79, 1.531, 2.158):
                    self.box(6.176, y, z, 0.093, 1.769, 0.059, (116, 81, 63), "plain")
            for y in (0.169, 1.934, 3.699, 5.464):
                self.box(6.176, y, -0.231, 0.129, 0.124, 2.518, (105, 78, 61), "plain")

        else:
            self.bay(-0.198, b, False)
            self.box(-0.197, -0.248, b + 2.448, 2.569, 0.463, 0.116, CHARCOAL, "tile")
            self.box(
                0.282, -0.901, b + 0.536, 3.692, 0.281, 0.063, (145, 127, 101), "stone"
            )
            self.box(1.038, -0.168, b + 2.442, 0.312, 0.271, 0.251, CHARCOAL, "paint")
            self.box(0.283, -0.904, b - 0.449, 3.756, 0.166, 1.014, self.wall, "paint")
            self.box(
                1.657, 4.611, self.high - 0.592, 0.854, 0.823, 1.407, YELLOW, "brick"
            )

    def other(self):
        n = self.number
        b = self.base
        front = self.shape
        x = 0
        w = self.width
        if n == "96712":
            front = front.intersection(sh.box(-5.292, -0.032, 2.04, 8.477))
            self.body(self.shape.intersection(sh.box(2.04, -0.021, 6.2, 8.533)), 2.728)
            self.body(
                self.shape.intersection(sh.box(-5.592, 8.477, -1.831, 12.151)), 5.676
            )
            x = -1.597
            w = 7.24
            self.box(3.742, -0.091, b - 0.264, 3.057, 0.179, 2.563, FRAME, "paint")
            for z in np.arange(0.075, 2.233, 0.198):
                self.box(3.741, -0.216, b + z, 3.06, 0.114, 0.027, CHARCOAL, "paint")
        elif n == "06869":
            front = front.intersection(sh.box(-4.718, -0.021, 5.812, 8.561))
            self.body(
                self.shape.intersection(sh.box(5.812, -0.021, 6.627, 8.561)), 3.42
            )
            x = 0.547
            w = 10.51
        elif n == "06870":
            front = front.intersection(sh.box(-4.048, -0.051, 5.716, 9.564))
            self.body(
                self.shape.intersection(sh.box(-8.77, 6.126, -4.048, 9.619)), 4.503
            )
            x = 0.817
            w = 9.678
        else:
            self.joint(
                self.shape.intersection(sh.box(-8, -0.065, 8, self.cut)), self.hand
            )
            self.body(
                self.shape.intersection(sh.box(-8, self.cut, 8, 12.187)), self.back
            )
            self.bay(0.079, b, False)
            opening(self, 0.082, 0.116, b + 3.546, 1.338, 1.521, 2, 2, FRAME)
            i = 1 if self.number == "96713" else 4
            self.run(i)
            self.door_leaf(0, b, FRAME, True)
            self.angles.pop()
            return
        # EA and listing views separate open hardstanding from the main roof.
        self.paving(self.shape.difference(front))
        axis = 1 if n == "96712" else 0
        prism(
            self,
            front,
            -1.887,
            self.high,
            self.wall,
            self.role,
            axis,
            self.peak,
            self.pitch,
            TILES,
        )
        self.door_leaf(x, b, FRAME, True)
        for i in (-1, 1):
            for z in (0.713, 3.523):
                opening(
                    self, x + i * w * 0.288, 0.127, b + z, 1.532, 1.407, 2, 2, FRAME
                )
        opening(self, x, 0.122, b + 3.637, 0.832, 1.121, 1, 1, FRAME)
        if n == "06870":
            # The service lane approaches the original wall closely.
            self.box(x, -0.051, b + 2.224, 1.647, 0.221, 0.164, CHARCOAL, "paint")
            return
        self.box(x, -0.282, b + 2.224, 1.647, 0.947, 0.164, CHARCOAL, "paint")
        self.paving(sh.box(x - 0.574, -2.166, x + 0.574, -0.156))

    def generate(self):
        if self.style in ("tall", "short"):
            self.semi()
        elif self.style == "corner":
            self.corner()
        elif self.style == "buff":
            self.buff()
        else:
            self.other()


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
