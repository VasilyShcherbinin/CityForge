"""Lower Mortimer Road and Mortimer Road, Woolston.

Separate the pre-war pairs, panelled terraces and measured exchange wings.
The address register records which properties are only plan reconstructions.
Units are ENU metres at the generated ground datum.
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
    WHITE,
    frame_for,
    roof,
)
from city_church import Plot as Church
from special_sites import Site
from west_gate import prism

STUDY = Path("studies/city-pass/mortimer.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


def frame(r, n):
    q, u, v, o = frame_for(r, "0")
    if n not in ("L21-31", "L33-43"):
        return q, u, v, o
    # The longer apartment frontage runs along the street.
    v = np.array([-v[1], v[0]])
    p = np.asarray(r["outline"][0])
    if (p.mean(0) - r["eye"]) @ v < 0:
        v = -v
    u = np.array([v[1], -v[0]])
    mat = np.stack([u, v]).T
    q = p @ mat
    o = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min()]) @ mat.T
    return (p - o) @ mat, u, v, o


class Plot(Church):
    def __init__(self, r, s):
        self.plot = n = s["plot"]
        self.number = n.lstrip("L")
        self.q, self.u, self.v, self.origin = frame(r, n)
        Site.__init__(self, *self.origin, r["ground"], math.atan2(self.u[1], self.u[0]))
        self.rng = np.random.default_rng(int(r["id"][4:]))
        self.shape = sh.Polygon(self.q)
        self.width = np.ptp(self.q[:, 0])
        self.style = s["style"]
        self.hand = -1 if s["hand"] == "L" else 1
        self.wall, self.panel, self.door = [COLOURS[c] for c in s["finish"]]
        self.frame = CHARCOAL if n in ("L22", "L6") else FRAME
        self.tile = SLATE
        self.single = self.style == "shed"
        self.role = (
            "brick" if s["finish"][0] in ("red", "brown", "buffbrick") else "paint"
        )
        self.cut, self.peak, self.pitch, self.high, self.back = roof(
            r, "47" if self.single else "0", self.q, self.v, self.origin
        )
        self.measured = s.get("measured")
        self.site_fit = s.get("site_fit")
        self.panel_survey = s.get("panel_survey")
        if self.measured or self.panel_survey:
            m = self.measured or self.panel_survey
            self.high = m["ridge_odn"] - self.z
            self.peak, self.pitch = m["peak_y"], m["pitch"]
            self.cut = m.get("cut", 8.073 if n == "85" else self.shape.bounds[3])
            if "flat_odn" in m:
                self.back = m["flat_odn"] - self.z
        self.base = self.surface(0, -0.46) + 0.136
        self.eave = self.high - self.peak * self.pitch

    def measured_shell(self):
        """Intersect measured roofs on the retained parcel outline.

        The first two planes describe opposite sides of the main pitch.
        On the semi-detached pairs a third plane clips the outer end.
        On the deeper terraces it rises across the garden wing instead.
        """
        from port_harbour import opening

        v = self.measured
        ridge = self.high
        pitch = self.pitch
        front = (0, pitch, ridge - pitch * self.peak)
        rear = (0, -pitch, ridge + pitch * self.peak)
        planes = [front, rear]
        cuts = [(0, 1)]
        semi = "pair" in v
        if semi:
            t = -pitch * v["side_sign"]
            planes.append((t, 0, ridge - t * v["side_x"]))
            cuts.extend([(0, 2), (1, 2)])
        else:
            planes.append((v["cross_pitch"], 0, v["cross_z"] - self.z))
            cuts.append((1, 2))
            if "hip_z" in v:
                planes.append((-pitch, 0, v["hip_z"] - self.z))
                cuts.extend([(0, 3), (1, 3), (2, 3)])

        def height(q):
            a = [l * q[0] + m * q[1] + h for l, m, h in planes]
            if semi:
                return min(a)
            h = a[0] if q[1] < self.peak else max(a[1], a[2])
            return min(h, a[3]) if len(a) == 4 else h

        upper = self.shape.intersection(sh.box(-20, -3, 20, self.cut))
        self.facet_shell(upper, planes, cuts, height)
        if self.cut < self.shape.bounds[3] - 0.03:
            low = self.shape.intersection(sh.box(-20, self.cut, 20, 20))
            prism(self, low, -1.59, self.back, self.wall, self.role, roof=SLATE)
        a, b = max(
            ((a, b) for a, b in pairwise(self.q) if a[0] - b[0] > 0.6),
            key=lambda p: p[0][0] - p[1][0],
        )
        self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
        span = np.linalg.norm(b - a)
        opening(self, 0, 0.043, 0.788, min(span - 0.41, 2.493), 1.24, 3, 1, FRAME)
        if max(a[1], b[1]) <= self.cut + 0.04:
            opening(self, 0, 0.039, 3.344, min(span - 0.41, 1.913), 1.225, 2, 1, FRAME)
        self.angles.pop()
        self.box(0, -0.054, self.eave - 0.088, self.width, 0.194, 0.127, DARK, "paint")
        self.box(0, -0.013, -0.731, self.width, 0.057, 1.049, HEATH, "brick")

    def facet_shell(self, upper, planes, cuts, height):
        faces = [upper]
        for i, j in cuts:
            # Clip the footprint at each valley and ridge. Draw perimeter
            # walls only on the original exterior, avoiding internal faces.
            dx, dy, constant = np.subtract(planes[i], planes[j])
            normal = np.array([dx, dy])
            origin = -normal * constant / np.dot(normal, normal)
            normal *= 100 / np.linalg.norm(normal)
            tangent = np.array([-normal[1], normal[0]])
            half = sh.Polygon(
                [
                    origin - tangent,
                    origin + tangent,
                    origin + tangent + normal,
                    origin - tangent + normal,
                ]
            )
            faces = [
                f
                for poly in faces
                for side in (poly.intersection(half), poly.difference(half))
                for f in sh.get_parts(side)
                if f.area > 0.00001
            ]
        for face in faces:
            face = sh.orient_polygons(sh.remove_repeated_points(face, tolerance=0.0002))
            for a, b in pairwise(face.exterior.coords):
                if upper.boundary.distance(sh.Point((np.array(a) + b) * 0.5)) < 0.00001:
                    self.poly(
                        [(*a, -1.59), (*b, -1.59), (*b, height(b)), (*a, height(a))],
                        self.wall,
                        self.role,
                    )
            for triangle in sh.get_parts(sh.constrained_delaunay_triangles(face)):
                pts = sh.orient_polygons(triangle).exterior.coords[:-1]
                self.poly([(*p, height(p)) for p in pts], self.tile, "tile")

    def register_light(self, x, d, z, width, h, frames, cols=1, rows=1, sill=IVORY):
        from port_harbour import opening

        opening(self, x, d, z, width, h, frames, 1, self.frame)
        for i in range(1, rows):
            self.box(
                x,
                -d - 0.121,
                z + h * i / rows,
                width,
                0.037,
                0.023,
                self.frame,
                "paint",
            )
        for i in range(1, cols):
            self.box(
                x + width * (i / cols - 0.5),
                -d - 0.122,
                z,
                0.024,
                0.032,
                h,
                self.frame,
                "paint",
            )
        self.box(x, -d - 0.11, z - 0.109, width + 0.157, 0.236, 0.088, sill, "stone")

    def crossed_bays(self):
        from city_lakereturns import Plot as Garden

        z = self.base
        w = self.width
        n = self.number
        if n == "104":
            # View across the access passage of 102. Keep this face
            # brick below the pebble-dash with a plain pier on the right.
            self.box(
                -0.151,
                -0.049,
                z + 2.774,
                w - 0.315,
                0.142,
                self.eave - z - 2.8,
                (172, 148, 124),
                "paint",
            )
            for i in range(10):
                self.box(
                    2.125,
                    -0.067,
                    z + 2.82 + i * 0.214,
                    0.311 + (i % 2) * 0.26,
                    0.151,
                    0.204,
                    CLAY,
                    "brick",
                )
            for dx in (-1.295, -0.451):
                self.register_light(dx, 0.131, z + 3.18, 0.612, 1.407, 1, 1, 2, CLAY)
            self.angles.append((math.pi * 0.5, w / 2, 1.939))
            self.entry(0, 0, 1.166, z)
            self.angles.pop()
            self.box(1.185, -0.072, z + 0.245, 0.391, 0.181, 0.541, IVORY, "paint")
            self.box(
                0.844,
                -0.112,
                z - 0.49,
                0.073,
                0.108,
                self.eave - z + 0.446,
                IVORY,
                "paint",
            )
            points = np.array(
                [(-2.372, 0.011), (-1.927, -0.602), (0.042, -0.602), (0.644, 0.011)]
            )
            for index, (a, b) in enumerate(pairwise(points)):
                self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
                width = np.linalg.norm(b - a)
                self.box(0, 0.126, z - 0.69, width + 0.055, 0.321, 3.234, CLAY, "brick")
                for dx in [-0.454, 0.454] if index == 1 else [0]:
                    self.register_light(
                        dx,
                        0.083,
                        z + 0.731,
                        0.684 if index == 1 else width - 0.16,
                        1.636,
                        1,
                        1,
                        2,
                    )
                    for j in range(18):
                        self.box(
                            dx,
                            -0.207,
                            z + 0.781 + j * 0.086,
                            0.544 if index == 1 else width - 0.263,
                            0.033,
                            0.017,
                            IVORY,
                            "paint",
                        )
                self.box(
                    0, -0.056, z + 2.395, width + 0.103, 0.216, 0.127, WHITE, "paint"
                )
                self.angles.pop()
                self.poly(
                    [(*a, z + 2.527), (*b, z + 2.527), (-0.979, 0.042, z + 2.963)],
                    (91, 59, 47),
                    "tile",
                )
            self.chimney(-w / 2 + 0.257)
            base = self.surface(0, -2.809)
            self.box(-0.411, -2.819, base - 0.8, 3.905, 0.225, 1.449, HEATH, "brick")
            for j in range(11):
                self.box(
                    -2.238 + j * 0.365,
                    -2.819,
                    base + 0.624,
                    0.183,
                    0.226,
                    0.163,
                    HEATH,
                    "brick",
                )
            for x, r, h in (
                (-1.965, 0.669, 3.632),
                (-0.405, 0.193, 0.893),
                (0.514, 0.187, 0.896),
            ):
                Garden.bush(self, x, -1.921, r, h)
            return

        hand = self.hand
        self.single = True
        self.bay(self.hand * 0.787, min(w - 1.981, 2.836), z + 2.461)
        self.single = False
        self.pent(0, w, z + 2.418, 1.017)
        self.entry(-hand * (w / 2 - 0.874), 0, 1.126, z, False)
        x = hand * 0.878
        self.register_light(
            x,
            0.073,
            z + 3.206,
            1.576,
            1.407,
            2,
            5 if n == "100" else 1,
            5 if n == "100" else 1,
            CLAY if n != "106" else IVORY,
        )
        if n == "98":
            self.box(x, -0.211, z + 4.268, 1.576, 0.044, 0.042, IVORY, "paint")
            Garden.bush(self, 1.361, -1.834, 0.615, 1.213)
        if n == "106":
            self.box(x + 0.421, -0.211, z + 4.312, 0.734, 0.044, 0.042, IVORY, "paint")
        if n == "100":
            self.chimney(-w / 2 + 0.278)
            self.boundary(x, 3.042, HEATH)

    def indexed_pair(self):
        from city_lakereturns import Plot as Garden

        n = self.number
        z = self.base
        w = self.width
        hand = self.hand
        x = hand * 1.053
        d = -hand * 1.724
        trim = {
            "75": DARK,
            "85": (143, 73, 46),
            "89": (129, 58, 43),
            "91": (118, 110, 103),
        }[n]
        sill = {"75": WHITE, "85": (159, 101, 75), "89": DARK, "91": WHITE}[n]
        for dx in np.arange(-w / 2 + 0.163, w / 2 - 0.086, 0.368):
            self.box(dx, -0.103, z + 2.581, 0.092, 0.194, 0.143, trim, "paint")
        self.box(0, -0.043, z + 2.701, w, 0.135, 0.109, trim, "paint")
        self.entry(d, 0, 1.088, z, False)
        self.register_light(d, 0.077, z + 3.302, 0.877, 1.136, 1, sill=sill)
        gridded = n == "91"
        for j, h in enumerate((0.817, 3.304)):
            self.register_light(
                x,
                0.073,
                z + h,
                1.883 if j else 1.976,
                1.129 if j else 1.296,
                3 if n in ("89", "91") else 2,
                6 if gridded else 1,
                5 if gridded else 1,
                sill,
            )
            if n == "89":
                self.box(
                    x,
                    -0.218,
                    z + h + (0.853 if j else 1.008),
                    0.605,
                    0.038,
                    0.048,
                    WHITE,
                    "paint",
                )
        self.boundary(x, 3.293, (149, 139, 120) if n in ("85", "89") else HEATH)
        if n in ("85", "89"):
            self.shared_stack()
            for i in range(6):
                Garden.bush(
                    self,
                    -2.34 + i * 0.453,
                    -1.752,
                    0.584 if n == "85" else 0.343,
                    (2.617 if n == "85" else 0.936) + 0.172 * math.sin(i),
                )
        if n == "91":
            self.box(
                w / 2 - 0.091, -1.452, z - 0.581, 0.147, 2.873, 1.199, HEATH, "brick"
            )
            self.box(
                w / 2 - 0.094, -1.452, z + 0.582, 0.179, 2.885, 0.071, ASH, "stone"
            )

    def shared_stack(self):
        # One stack per pair. Retain a single owner at the party line.
        x = -self.width / 2
        y = self.measured["stack_y"]
        z = self.measured["cap_odn"] - self.z
        self.box(
            x, y, self.high - 1.18, 0.628, 1.325, z - self.high + 1.023, HEATH, "brick"
        )
        self.box(x, y, z - 0.168, 0.731, 1.411, 0.168, ASH, "stone")
        for dy in (-0.323, 0.323):
            self.pole(x, y + dy, 0.125, z - 0.021, z + 0.248, CLAY, 8)

    def split_panel(self):
        from city_lakereturns import Plot as Garden
        from port_harbour import opening

        n = self.plot
        z = self.base
        if n == "L47":
            # Older marketing images show the adjacent owner repainting
            # the leftmost board. Use the later view square onto the block.
            opening(self, -1.58, 0.191, z + 4.06, 1.039, 0.419, 1, 1, FRAME)
            opening(self, 1.196, 0.19, z + 3.61, 1.241, 1.041, 2, 1, FRAME)
            self.box(1.196, -0.164, z + 2.431, 1.341, 0.102, 1.111, WHITE, "paint")
            self.box(-1.317, -0.059, z - 0.111, 2.745, 0.148, 2.383, IVORY, "paint")
            for j in range(2):
                x = -1.981 + j * 1.332
                self.box(x, -0.136, z, 1.281, 0.068, 2.149, FRAME, "paint")
                self.box(
                    x + (-1 if j else 1) * 0.542,
                    -0.183,
                    z + 0.976,
                    0.053,
                    0.062,
                    0.124,
                    DARK,
                    "paint",
                )
            opening(self, 1.214, 0.067, z + 1.051, 1.621, 1.038, 2, 1, FRAME)
            return
        self.entry(-1.812 if n != "L61" else 1.792, 0, 1.131, z, False)
        sign = -1 if n == "L61" else 1
        x = sign * 1.183
        trim = CHARCOAL if n == "L68" else WHITE
        opening(self, -x, 0.193, z + 3.917, 1.277, 0.735, 2, 1, trim)
        if n in ("L61", "L72"):
            opening(self, x, 0.185, z + 3.591, 1.289, 1.117, 2, 1, WHITE)
            self.box(x, -0.152, z + 2.396, 1.412, 0.127, 1.13, WHITE, "paint")
        else:
            opening(self, x, 0.181, z + 2.666, 1.312, 2.041, 1, 1, trim)
            self.box(x, -0.301, z + 3.519, 1.306, 0.052, 0.058, trim, "paint")
            self.box(x, -0.301, z + 3.526, 0.043, 0.046, 1.209, trim, "paint")
        if n == "L68":
            self.box(
                -1.806, -0.157, z + 0.358, 0.811, 0.069, 1.575, (46, 50, 47), "paint"
            )
            for i in range(3):
                px = 0.034 + i * 0.467
                self.box(px, -0.617, z - 0.245, 0.338, 0.357, 0.513, CLAY, "brick")
                Garden.bush(self, px, -0.613, 0.251, 0.673 + 0.11 * i)
        if n == "L63":
            opening(self, -0.735, 0.067, z + 1.017, 0.731, 0.974, 1, 1, WHITE)
            self.box(
                -0.739, -0.054, z + 0.031, 0.819, 0.128, 0.865, (151, 73, 62), "paint"
            )
        else:
            opening(self, -0.721 * sign, 0.064, z + 1.024, 0.843, 0.947, 1, 1, WHITE)
            self.box(
                -0.721 * sign, -0.048, z + 0.026, 0.924, 0.124, 0.934, IVORY, "paint"
            )
        if n in ("L61", "L63", "L72"):
            opening(self, x, 0.069, z + 0.872, 1.513, 1.144, 2, 1, WHITE)
            self.box(x, -0.193, z + 1.656, 1.527, 0.039, 0.057, WHITE, "paint")
            if n == "L72":
                self.box(x, -0.055, z + 0.042, 1.649, 0.131, 0.734, WHITE, "paint")
        else:
            opening(self, x, 0.067, z + 0.141, 1.383, 1.898, 1, 1, trim)
            self.box(x, -0.186, z + 0.902, 1.369, 0.059, 0.054, trim, "paint")
            self.box(x, -0.186, z + 0.916, 0.044, 0.051, 1.145, trim, "paint")

    def appliance(self):
        """Euronics showed the former No.4 showroom, before the move.
        Keep the archive fit here. Do not repeat its sign in Bridge Road."""
        from port_harbour import opening
        from precinct_north import logo

        b = self.box
        z = self.base
        white = (229, 225, 214)
        grey = (110, 121, 133)
        navy = (34, 53, 98)
        red = (174, 52, 61)
        a, c = self.q[2:4]
        self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
        w = np.linalg.norm(c - a)
        top = self.site_fit["front_odn"] - self.z
        b(0, -0.071, top - 0.099, w + 0.079, 0.365, 0.118, DARK)
        b(0, -0.151, z + 2.731, w - 0.022, 0.284, 0.602, white, "paint")
        logo(
            self,
            "ON POINT APPLIANCES",
            -0.084,
            0.314,
            z + 3.02,
            2.946,
            0.369,
            navy,
            None,
        )
        for x in (-2.459, -2.085, -1.712):
            b(x, -0.307, z + 2.895, 0.294, 0.067, 0.249, red, "paint")
            b(x, -0.345, z + 2.957, 0.126, 0.037, 0.093, IVORY)
        for i in range(2):
            b(2.179, -0.313, z + 2.916 + i * 0.15, 0.84 - i * 0.15, 0.061, 0.053, navy)
        b(0.447, -0.104, z + 2.185, 4.781, 0.124, 0.522, grey, "paint")
        b(0.447, -0.176, z + 2.213, 4.712, 0.071, 0.461, white, "paint")
        logo(
            self,
            "SALES  REPAIRS  SERVICE",
            1.459,
            0.219,
            z + 2.508,
            2.177,
            0.196,
            navy,
            None,
        )
        for i in range(4):
            for j in range(3):
                b(
                    -1.662 + i * 0.539,
                    -0.223,
                    z + 2.256 + j * 0.139,
                    0.353,
                    0.029,
                    0.055,
                    grey if i != 1 else red,
                )
        opening(self, -0.13, 0.102, z + 0.296, 3.518, 1.853, 4, 3, grey)
        opening(self, 2.216, 0.099, z + 0.073, 1.034, 2.079, 2, 4, grey)
        b(2.21, -0.224, z + 0.141, 0.346, 0.033, 0.071, DARK)
        b(2.219, -0.224, z + 1.924, 0.947, 0.039, 0.362, white, "paint")
        b(2.212, -0.263, z + 1.965, 0.649, 0.045, 0.077, red)
        b(1.791, -0.243, z + 0.792, 0.053, 0.078, 0.257, (194, 162, 105))
        # Left-hand security panel, camera below the projecting sign
        # and four display items on the raised brick sill.
        b(-2.556, -0.079, z + 2.474, 0.272, 0.132, 0.148, white)
        b(-2.14, -0.177, z + 2.538, 0.112, 0.291, 0.111, ASH)
        for x, clr, hh in (
            (-1.422, (125, 48, 52), 0.333),
            (-0.586, white, 0.482),
            (0.31, (51, 55, 57), 0.497),
            (1.146, white, 0.394),
        ):
            b(x, -0.197, z + 0.321, 0.543, 0.058, hh, clr, "paint")
            b(x, -0.237, z + 0.348, 0.371, 0.033, 0.231, DARK, "glass")
            b(x, -0.246, z + hh + 0.22, 0.323, 0.048, 0.048, ASH)
        b(-0.136, -0.112, z + 0.203, 3.734, 0.212, 0.067, grey)
        self.angles.pop()

    def shops(self):
        from itertools import combinations

        from port_harbour import opening

        v = self.site_fit
        w = self.width
        x0 = -2.179 if self.plot == "L4" else -20
        upper = self.shape.intersection(
            sh.box(x0, v["recess"], 20, 16.735 if self.plot == "L4" else 16.825)
        )
        if self.plot == "L4":
            upper = upper.difference(sh.box(-20, 9.573, -0.714, 20))
        lower = self.shape.intersection(sh.box(-20, -2, 20, v["recess"]))
        prism(
            self,
            lower,
            -1.59,
            v["front_odn"] - self.z,
            self.wall,
            self.role,
            roof=SLATE,
        )
        if self.plot == "L4":
            wing = self.shape.intersection(sh.box(-20, v["recess"], 20, 22)).difference(
                upper
            )
            prism(
                self,
                wing.simplify(0.00001),
                -1.59,
                v["back_odn"] - self.z,
                self.wall,
                self.role,
                roof=SLATE,
            )
        hi, peak, slope = v["ridge_odn"] - self.z, v["peak_y"], v["pitch"]
        planes = [
            (0, slope, hi - slope * peak),
            (0, -slope, hi + slope * peak),
            (v["cross_pitch"], 0, v["cross_z"] - self.z),
            (0, -v["tail_pitch"], v["tail_z"] - self.z + 14 * v["tail_pitch"]),
        ]
        if self.plot == "L4":
            planes.append((slope, 0, v["end_z"] - self.z))

        def height(q):
            z = [l * q[0] + m * q[1] + h for l, m, h in planes]
            main = z[0] if q[1] <= peak else max(z[1], min(z[2], z[3]))
            return min(main, z[4]) if len(z) > 4 else main

        self.facet_shell(
            upper, planes, list(combinations(range(len(planes)), 2)), height
        )
        if self.plot == "L4":
            self.appliance()
        else:
            z = self.base
            self.box(0, 0.063, z - 0.631, w - 0.209, 0.141, 3.669, self.wall, self.role)
            self.light(-0.629, 0.066, z + 0.433, w - 1.861, 1.832, 3)
            self.eave = v["front_odn"] - self.z
            self.entry(w * 0.5 - 0.824, 0, 1.158, z, False)
            self.box(0, -0.126, z + 2.294, w, 0.321, 0.497, COLOURS["blue"], "paint")
            self.box(
                0,
                -0.091,
                v["front_odn"] - self.z - 0.086,
                w,
                0.238,
                0.103,
                IVORY,
                "paint",
            )
        self.angles.append((0, 0.282 if self.plot == "L4" else 0, v["recess"]))
        for x in (-1.179, 1.179):
            opening(self, x, 0.053, 4.203, 1.169, 1.417, 2, 1, WHITE)
        self.angles.pop()

    def court(self):
        from itertools import combinations

        v = self.site_fit
        p = v["pitch"]
        z = v["ridge_odn"] - self.z
        planes = [
            (p, 0, z - v["axis_x"] * p),
            (-p, 0, z + v["axis_x"] * p),
            (0, p, z - v["crest_start"] * p),
            (0, -p, z + v["crest_end"] * p),
        ]

        def height(q):
            return min(l * q[0] + m * q[1] + h for l, m, h in planes)

        self.facet_shell(self.shape, planes, list(combinations(range(4), 2)), height)
        for x in (-3.416, -1.238, 1.374):
            for h in (0.773, 3.211):
                self.light(x, 0.063, h, 1.632, 1.249, 2)
        # Inset door aligned to the return, with a short pipe below the hip.
        self.angles.append((0, 4.251, 4.137))
        self.eave = 4.683
        self.entry(0, 0, 1.112, self.base, False)
        self.angles.pop()
        self.angles.append((math.pi / 2, 5.117, 9.368))
        for dx in (-3.352, 0.031, 3.452):
            for sill in (0.748, 3.125):
                self.light(dx, 0.056, sill, 1.378, 1.259, 2)
        self.angles.pop()
        self.angles.append((math.pi, 0, 15.247))
        for dx in (-3.052, 0.048, 2.942):
            for sill in (0.788, 3.321):
                self.light(dx, 0.056, sill, 1.491, 1.175, 2)
        self.angles.pop()

    def flats(self):
        v = self.site_fit
        self.peak, self.pitch = v["peak_y"], v["pitch"]
        self.high = v["ridge_odn"] - self.z
        self.eave = self.high - self.peak * self.pitch
        prism(
            self,
            self.shape,
            -1.59,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak,
            self.pitch,
            self.tile,
        )
        z = self.base
        for dx in (-7.279, 0, 7.279):
            self.entry(dx + 2.043, 0, 1.154, z, False)
            self.light(dx + 2.031, 0.054, 3.346, 1.052, 1.266, 1)
            for sx in (-2.286, -0.128):
                for h in (0.736, 3.127):
                    self.light(dx + sx, 0.067, h, 1.541, 1.311, 2)
            top = v["front_odn"] - self.z
            self.box(
                dx + 2.03, -0.309, top - 0.121, 2.594, 0.729, 0.121, IVORY, "paint"
            )
            self.box(dx + 2.03, -0.667, top - 0.078, 2.636, 0.061, 0.085, DARK, "paint")
        self.angles.append((math.pi, 0, 9.079))
        top = v["back_odn"] - self.z
        self.box(
            0, -0.191, top - 0.157, self.width - 0.36, 0.513, 0.153, IVORY, "paint"
        )
        self.box(0, -0.457, top - 0.055, self.width - 0.32, 0.051, 0.059, DARK, "paint")
        for dx in (-7.279, 0, 7.279):
            for sx in (-2.274, 0.056, 2.266):
                for h in (0.774, 3.208):
                    self.light(dx + sx, 0.058, h, 1.611, 1.266, 2)
        self.angles.pop()

    def terrace(self):
        n = self.plot
        z = self.base
        hand = self.hand
        w = self.width
        dx = -hand * (w / 2 - 0.887)
        x = hand * 0.759
        if n in ("104", "106"):
            x = hand * 0.217
        span = min(w - 1.978, 2.845)
        self.single = True
        self.bay(x, span, z + 2.468)
        self.single = False
        self.pent(0, w, z + 2.404, 1.017)
        if n == "104":
            # The sales view shows a plain brick corner beside the bay.
            self.angles.append((math.pi * 0.5, w / 2, 1.939))
            self.entry(0, 0, 1.166, z)
            self.angles.pop()
            self.box(
                0, -0.043, z + 2.921, w, 0.113, self.eave - z - 2.934, ASH, "paint"
            )
        else:
            self.entry(dx, 0, 1.137, z, False)
        for i in [-1, 1]:
            sx = i * 0.672
            self.light(sx, 0.086, z + 3.27, 0.971, 1.439, 1)
            self.box(sx, -0.189, z + 3.989, 0.987, 0.031, 0.051, self.frame, "paint")
            if n == "L24":
                self.box(sx, -0.119, z + 4.707, 1.063, 0.253, 0.149, CLAY, "brick")
        if n in ("L8", "L10", "L12", "L14", "L20", "L22", "L24", "96", "104"):
            self.boundary(x, span + 0.237, HEATH if n not in ("L12", "L24") else IVORY)
        if n in ("L10", "L12"):
            self.box(
                -hand * (w / 2 - 0.206),
                -0.105,
                z + 3.716,
                0.426,
                0.145,
                0.216,
                HEATH,
                "brick",
            )
        if n in ("L8", "L14", "L18", "L24", "96", "100", "104"):
            self.chimney(hand * (w / 2 - 0.361))

    def semis(self):
        n = self.plot
        w = self.width
        hand = self.hand
        z = self.base
        x = hand * 0.98
        d = -hand * 1.788
        trim = COLOURS["blue"] if n == "77" else DARK if n == "93" else FRAME
        self.box(0, -0.042, z + 2.704, w, 0.136, 0.117, trim, "paint")
        for dx in np.arange(-w / 2 + 0.169, w / 2 - 0.091, 0.371):
            self.box(dx, -0.099, z + 2.59, 0.082, 0.178, 0.129, trim, "paint")
        self.light(x, 0.072, z + 3.366, 1.957, 1.174, 2)
        self.light(d, 0.072, z + 3.366, 1.103, 1.174, 1)
        if n == "83":
            self.single = True
            self.bay(x, 2.24, z + 2.459)
            self.single = False
        else:
            self.light(x, 0.071, z + 0.824, 2.108, 1.37, 3)
        if n == "77":
            self.box(d, -0.619, z - 0.544, 1.804, 1.327, 2.831, CLAY, "brick")
            self.box(d, -0.66, z + 2.264, 1.931, 1.473, 0.128, IVORY, "paint")
            self.light(d, 1.326, z + 0.893, 0.977, 1.051, 1)
            self.angles.append((-math.pi * 0.5, d - 0.909, -0.65))
            self.entry(0, 0, 1.076, z, False)
            self.angles.pop()
            for dx in [-2.493, -0.851, 0.791, 2.433]:
                self.box(dx, -2.85, z - 0.557, 0.291, 0.292, 1.371, IVORY, "paint")
                self.box(dx, -2.85, z + 0.798, 0.346, 0.342, 0.067, trim, "paint")
            for h in range(6):
                self.box(
                    0, -2.843, z - 0.36 + 0.145 * h, 5.112, 0.102, 0.131, trim, "paint"
                )
        else:
            self.entry(d, 0, 1.119, z, n == "79")
            col = IVORY if n == "83" else ASH if n == "87" else HEATH
            self.boundary(x, 2.957, col)
        if n in ("77", "81", "85", "89", "93"):
            self.shared_stack()

    def panelled(self):
        n = self.plot
        hand = self.hand
        z = self.base
        w = self.width
        dark = self.style == "darkpanel"
        tile = (74, 64, 58) if dark else (175, 181, 183) if n != "L45" else WHITE
        seam = (51, 48, 43) if dark else (148, 155, 157)
        if n in ("L48", "L46"):
            tile = (108, 75, 63)
        apron = IVORY if n not in ("L38", "L45", "L46") else (116, 54, 63)
        self.box(0, -0.048, z + 2.345, w, 0.163, self.eave - z - 2.33, tile, "paint")
        for h in np.arange(z + 2.373, self.eave, 0.18):
            self.box(0, -0.142, h, w, 0.022, 0.021, seam, "paint")
        self.box(0, -0.139, self.eave - 0.139, w, 0.19, 0.144, FRAME, "paint")
        for x in (-w * 0.5 + 0.085, w * 0.5 - 0.085):
            self.box(
                x,
                -0.167,
                z - 0.411,
                0.076,
                0.082,
                self.eave - z + 0.294,
                FRAME,
                "paint",
            )
        x = hand * 1.166
        d = -hand * 1.807
        if n in ("L44", "L47", "L55", "L61", "L63", "L68", "L72", "L76"):
            return self.split_panel()
        narrow = n in (
            "L38",
            "L42",
            "L45",
            "L46",
            "L54",
            "L56",
            "L57",
            "L58",
            "L65",
            "L66",
        )
        if narrow:
            self.light(x, 0.189, z + 2.672, 1.337, 2.055, 1)
            self.box(x, -0.311, z + 3.54, 1.306, 0.051, 0.059, WHITE, "paint")
            self.light(-x, 0.183, z + 3.951, 1.271, 0.734, 1)
        else:
            self.light(x, 0.178, z + 3.497, 1.618, 1.156, 2)
            self.box(x, -0.166, z + 2.427, 1.631, 0.087, 1.019, WHITE, "paint")
            if n == "L51":
                self.light(-x, 0.174, z + 4.146, 1.066, 0.481, 1)
            elif n == "L64":
                self.light(-x, 0.174, z + 3.91, 1.193, 0.727, 2)
            else:
                self.light(-x, 0.174, z + 3.777, 1.911, 0.876, 2)
        if self.style == "garage":
            self.box(-x, -0.036, z - 0.306, 2.729, 0.123, 2.61, CHARCOAL, "paint")
            for i in range(12):
                self.box(-x, -0.127, z + i * 0.181, 2.582, 0.085, 0.177, IVORY, "paint")
            self.entry(hand * 0.834, 0, 1.069, z, False)
            self.light(hand * 1.964, 0.069, z + 0.838, 0.872, 1.131, 1)
        else:
            self.entry(d, 0, 1.168, z, False)
            self.light(-hand * 0.699, 0.059, z + 1.047, 0.815, 0.913, 1)
            self.box(
                -hand * 0.691, -0.048, z + 0.031, 0.931, 0.128, 0.911, apron, "paint"
            )
            if narrow:
                self.light(x, 0.065, z + 0.151, 1.521, 1.898, 1)
                self.box(x, -0.188, z + 0.903, 1.504, 0.05, 0.054, WHITE, "paint")
            else:
                self.light(x, 0.067, z + 0.879, 1.646, 1.171, 2)
                self.box(x, -0.053, z + 0.073, 1.67, 0.125, 0.723, IVORY, "paint")
        if n in ("L45", "L65"):
            sx = (-1 if n == "L45" else 1) * (w * 0.5 - 0.179)
            self.box(sx, -1.984, z - 0.676, 0.204, 3.723, 1.304, HEATH, "brick")
            self.box(sx, -1.984, z + 0.605, 0.251, 3.761, 0.111, ASH, "stone")

    def other(self):
        w = self.width
        z = self.base
        if self.single:
            # On the steep return the rendered terrain eats into the useful
            # height. Keep the shutter and its surround below the fascia.
            top = min(2.04, self.eave - z - 0.185)
            self.box(
                0,
                -0.056,
                z - 0.214,
                min(w - 0.26, 2.327),
                0.118,
                top + 0.214,
                DARK,
                "paint",
            )
            for a in np.arange(0.04, top - 0.073, 0.174):
                self.box(
                    0,
                    -0.127,
                    z + a,
                    min(w - 0.37, 2.246),
                    0.06,
                    min(0.167, top - a - 0.02),
                    ASH,
                    "paint",
                )

    def exchange(self):
        # The EA cells resolve a roughly 9 m high T and adjoining low
        # service wing, independent of the two frontages in the photos.
        outline = self.shape
        high = outline.intersection(
            sh.box(-11.449, 11.409, 19, 34).union(sh.box(-2.144, 3.84, 7.833, 12))
        )
        lower = outline.difference(high)
        self.high = 9.143
        self.eave = 9.143
        brick = (126, 72, 57)
        pale = (193, 189, 175)
        slate = (95, 100, 104)
        prism(self, high, -2.153, self.high, brick, "brick", roof=SLATE)
        prism(self, lower, -2.153, 4.992, HEATH, "brick", roof=SLATE)
        # Front elevation and long west elevation with paired floor registers.
        for a, b in pairwise(list(high.exterior.coords)):
            a = np.asarray(a)
            b = np.asarray(b)
            # Shapely may return a clockwise ring. Choose outward explicitly.
            if not high.exterior.is_ccw:
                a, b = b, a
            width = np.linalg.norm(b - a)
            if width < 2.2:
                continue
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) * 0.5))
            self.box(0, -0.033, 8.579, width, 0.129, 0.694, pale, "paint")
            end = (a[0] + b[0]) * 0.5 > 16.24
            centres = (
                [-5.16, 1.261]
                if end
                else np.linspace(
                    -width * 0.5 + 1.304,
                    width * 0.5 - 1.304,
                    max(1, round(width / 3.975)),
                )
            )
            for j, x in enumerate(centres):
                self.box(x, -0.066, -0.35, 1.638, 0.139, 9.083, pale, "paint")
                for level in [0, 1]:
                    bottom = 1.226 + level * 4.243
                    if end and level == 1 and j == 1:
                        continue
                    self.box(x, -0.155, bottom, 1.562, 0.104, 2.181, slate, "glass")
                    blades = not end and (j + level) % 3 != 1
                    lines = 13 if blades else 4
                    for h in np.linspace(bottom, bottom + 2.173, lines):
                        self.box(
                            x,
                            -0.238,
                            h,
                            1.565,
                            0.069,
                            0.049,
                            ASH if blades else IVORY,
                            "paint",
                        )
                    if not blades:
                        self.box(
                            x,
                            -0.245,
                            bottom + 1.12,
                            0.036,
                            0.066,
                            2.157,
                            FRAME,
                            "paint",
                        )
                if end and j == 0:
                    self.box(x, -0.289, -0.381, 1.556, 0.141, 3.097, slate, "paint")
                    self.box(x, -0.581, 3.853, 2.046, 1.189, 0.164, DARK, "paint")
            for x in np.linspace(
                -width * 0.5 + 0.082, width * 0.5 - 0.082, math.ceil(width / 2.348) + 1
            ):
                self.box(x, 0.141, 9.145, 0.047, 0.046, 0.872, CHARCOAL, "paint")
            for z in (9.546, 9.943):
                self.box(0, 0.13, z, width, 0.052, 0.049, CHARCOAL, "paint")
            self.angles.pop()
        for x, y in ((14.691, 14.374), (14.515, 23.939), (-2.194, 23.366)):
            self.box(x, y, 9.139, 0.171, 0.178, 3.741, DARK, "paint")
            for dx in (-0.465, 0.465):
                self.box(x + dx, y, 10.989, 0.246, 0.336, 1.834, ASH, "paint")
            for h in (10.95, 11.91):
                self.box(x, y, h, 1.234, 0.141, 0.126, CHARCOAL, "paint")
        self.box(-5.086, 30.177, -1.3, 0.957, 0.784, 12.146, HEATH, "brick")

    def lower_end(self):
        # 36 and 45 have very different panel layouts despite near-identical
        # widths. Numbered sale coordinates resolve which bay belongs to 36.
        from city_lakereturns import Plot as Garden

        z = self.base
        w = self.width
        dark = self.plot == "L36"
        boards = (73, 61, 57) if dark else (218, 218, 209)
        seam = (50, 43, 39) if dark else (165, 164, 153)
        self.box(
            0,
            -0.051,
            z + 2.314,
            w - 0.022,
            0.193,
            self.eave - z - 2.321,
            boards,
            "paint",
        )
        for h in np.arange(z + 2.352, self.eave - 0.147, 0.156):
            self.box(0, -0.154, h, w - 0.053, 0.025, 0.019, seam, "paint")
        self.box(0, -0.167, self.eave - 0.248, w + 0.017, 0.181, 0.234, FRAME, "paint")
        self.box(
            -w / 2 + 0.126,
            -0.057,
            z - 0.284,
            0.227,
            0.281,
            self.eave - z + 0.291,
            self.wall,
            "brick",
        )
        if dark:
            # The panel under the small right light is a warmer tile re-patch.
            self.box(
                1.223, -0.157, z + 2.347, 1.704, 0.086, 1.267, (99, 70, 64), "tile"
            )
            for j in range(7):
                self.box(
                    1.223,
                    -0.209,
                    z + 2.413 + 0.164 * j,
                    1.708,
                    0.032,
                    0.019,
                    (72, 50, 43),
                    "paint",
                )
            self.light(-1.617, 0.185, z + 3.614, 1.274, 0.941)
            self.light(1.224, 0.221, z + 3.712, 1.386, 0.912)
            self.entry(-1.693, 0, 1.076, z, False)
            self.light(1.316, 0.078, z + 0.869, 1.422, 1.255, 1)
            self.box(1.316, -0.079, z + 0.034, 1.438, 0.119, 0.711, FRAME, "paint")
            for h in (0.158, 0.338, 0.518, 0.698):
                self.box(
                    1.316, -0.147, z + h, 1.417, 0.024, 0.025, (160, 157, 149), "paint"
                )
            self.pole(
                w / 2 - 0.054, -0.176, 0.049, z - 0.394, self.eave - 0.098, WHITE, 8
            )
            # Two clipped shrubs flank the entrance without blocking its path.
            for x, r, h in ((-2.476, 0.321, 1.396), (-0.637, 0.395, 0.917)):
                self.box(x, -0.826, z - 0.356, 0.703, 0.644, 0.594, HEATH, "brick")
                Garden.bush(self, x, -0.827, r, h)
        else:
            self.light(-1.578, 0.188, z + 3.491, 1.376, 1.217)
            self.box(-1.578, -0.186, z + 2.406, 1.435, 0.093, 0.968, WHITE, "paint")
            self.light(1.273, 0.193, z + 3.647, 0.946, 0.539, 1)
            self.light(-1.574, 0.068, z + 0.998, 1.336, 1.219)
            self.entry(1.298, 0, 1.071, z, False)
            # The dark red panels bracket the cream recess. There is no
            # full-height glazing in the lower left opening.
            for x in (0.304, 2.306):
                self.box(
                    x, -0.156, z - 0.098, 0.815, 0.272, 2.409, (119, 47, 64), "paint"
                )
                for dx in np.arange(-0.343, 0.374, 0.097):
                    self.box(
                        x + dx,
                        -0.303,
                        z + 0.074,
                        0.015,
                        0.024,
                        2.111,
                        (87, 37, 48),
                        "paint",
                    )
            self.box(
                -2.423,
                -0.122,
                z - 0.288,
                0.072,
                0.149,
                self.eave - z + 0.147,
                CHARCOAL,
                "paint",
            )

    def red_bay(self):
        # 102 Mortimer Road. Broad paired openings in render over three
        # separate narrow casements in red brick on the ground floor.
        from city_lakereturns import Plot as Garden

        z = self.base
        self.box(0, -0.041, z - 0.703, self.width - 0.034, 0.123, 3.586, CLAY, "brick")
        self.box(0.814, -0.304, z - 0.821, 3.009, 0.717, 3.336, CLAY, "brick")
        self.pent(0, self.width, z + 2.461, 0.973)
        self.entry(-1.563, -0.063, 1.061, z, False)
        for x in (-0.202, 0.799, 1.787):
            self.light(x, 0.692, z + 0.683, 0.671, 1.616, 1)
        for x in (0.223, 1.113):
            self.light(x, 0.089, z + 3.242, 0.629, 1.439, 1)
            self.box(x, -0.227, z + 3.112, 0.786, 0.226, 0.112, HEATH, "brick")
        for j in range(12):
            length = 0.24 + (j % 2) * 0.14
            self.box(
                -self.width / 2 + length / 2,
                -0.051,
                z + 2.884 + j * 0.191,
                length,
                0.166,
                0.181,
                CLAY,
                "brick",
            )
        self.chimney(0.011)
        for i, x in enumerate(np.linspace(-0.186, 2.006, 6)):
            Garden.bush(self, x, -1.437, 0.39, 1.221 + 0.051 * math.sin(i))

    def generate(self):
        if self.style == "exchange":
            self.exchange()
            return
        if self.site_fit:
            if self.style == "court":
                return self.court()
            if self.style == "flats":
                return self.flats()
            return self.shops()
        if self.measured:
            self.measured_shell()
            if self.style == "bay":
                return self.crossed_bays()
            if self.plot in ("75", "85", "89", "91"):
                return self.indexed_pair()
        else:
            self.envelope()
        if self.panel_survey:
            self.box(
                0,
                0.098,
                -0.781,
                self.width - 0.094,
                0.207,
                self.eave + 0.697,
                self.wall,
                self.role,
            )
        if self.plot in ("L36", "L45"):
            return self.lower_end()
        if self.plot == "102":
            return self.red_bay()
        if self.style == "bay":
            self.terrace()
        elif self.style == "semi":
            self.semis()
        elif self.style in ("panel", "darkpanel", "garage"):
            self.panelled()
        else:
            self.other()


def build(m, key):
    home = Plot(surveyed()[key], REGISTER[key])
    home.generate()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
