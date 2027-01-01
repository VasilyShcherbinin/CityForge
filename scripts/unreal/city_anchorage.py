"""Woolston flats by the Itchen Bridge. Northern Anchorage and Mitchell Close. Heights relative to v2 ground."""

import json
from functools import cache
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_lakereturns import Plot as Base
from city_swiftplots import BRICK, IVORY, SLATE, TILE, WHITE
from old_holyrood import beam
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/anchorage.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


RED = (137, 65, 46)
PALE = (166, 157, 133)
GREY = (154, 145, 129)
LIME = (189, 181, 157)
DARK = (52, 48, 43)
PINE = (41, 98, 69)
BLUE = (41, 93, 146)
IRON = (40, 43, 49)
GLASS = (86, 88, 87)
NAVY = (46, 57, 75)
ZINC = (92, 115, 138)


GOLD = (171, 130, 86)
SAND = (182, 146, 100)
RUST = (148, 75, 52)
GREEN = (36, 72, 62)
WARM = (153, 114, 76)
LIGHT = (218, 204, 176)
SMOKE = (55, 51, 51)
BROWN = (94, 66, 51)


class Plot(Base):
    def roof_range(self, bounds, high, axis, peak, pitch, col=GOLD, offset=8.343):
        # Separate original wings by their valleys. Roof slopes use May 2024 EA returns.
        part = self.shape.intersection(sh.box(*bounds))
        prism(self, part, offset, high, col, "brick", axis, peak, pitch, TILE)

    def stack(self, layers):
        base = -1.773
        for h, col in layers:
            prism(self, self.shape, base, h, col, "brick", roof=None)
            base = h

    def arch(self, x, w, h, d=0.063, blind=False):
        # Segmental arches over the parking bays and iron gates.
        self.box(
            x,
            -d,
            -0.931,
            w,
            0.153,
            h + 0.972,
            WARM if blind else (29, 27, 25),
            "brick" if blind else "paint",
        )
        if not blind:
            for dx in np.linspace(-w / 2 + 0.063, w / 2 - 0.063, 1 + int(w / 0.163)):
                self.box(
                    x + dx, -d - 0.097, -0.41, 0.037, 0.052, h + 0.424, IRON, "paint"
                )

        def pt(t, dh):
            return (x + t * w * 0.501, -d - 0.127, h + 0.276 * (1 - t * t) + dh)

        for a, b in pairwise(np.linspace(-1, 1, 12)):
            self.poly(
                [pt(a, -0.021), pt(b, -0.021), pt(b, 0.198), pt(a, 0.198)], RED, "brick"
            )
            self.poly(
                [(x, -d - 0.089, h - 0.101), pt(b, -0.022), pt(a, -0.022)],
                WARM if blind else (30, 29, 29),
                "paint",
            )
        for dx in (-w / 2, w / 2):
            self.box(x + dx, -d - 0.091, -0.682, 0.131, 0.098, h + 0.847, RED, "brick")

    def gable(self, x, y, z, w, h, col, clad=False):
        if clad:
            self.box(x, y - 0.049, -0.929, w, 0.136, z + 0.963, col, "brick")
        for hand in (-1, 1):
            self.poly(
                [
                    (x, y - 0.119, z + h),
                    (x + hand * w / 2, y - 0.119, z),
                    (x, y - 0.119, z),
                ][::-hand],
                col,
                "brick",
            )
            beam(
                self,
                (x, y - 0.231, z + h + 0.039),
                (x + hand * w / 2, y - 0.231, z - 0.06),
                0.081,
                SMOKE,
                6,
            )
            self.poly(
                [
                    (x, y - 0.254, z + h + 0.021),
                    (x + hand * w / 2, y - 0.254, z + 0.021),
                    (x + hand * w / 2, y + 1.285, z + 0.021),
                    (x, y + 1.285, z + h + 0.021),
                ][::hand],
                TILE,
                "tile",
            )

    def metal_balcony(self, x, z, w=2.282, depth=0.896):
        self.box(x, -depth * 0.5, z - 0.168, w, depth, 0.182, GREEN, "paint")
        self.box(x, -depth, z + 0.959, w, 0.067, 0.071, GREEN, "paint")
        for dx in (-w * 0.481, 0, w * 0.481):
            self.box(x + dx, -depth, z, 0.057, 0.053, 0.979, GREEN, "paint")
        for hand in (-1, 1):
            dx = hand * (w * 0.486)
            self.box(x + dx, -depth / 2, z + 0.94, 0.077, depth, 0.073, GREEN, "paint")
            beam(
                self,
                (x + dx, -0.071, z - 0.927),
                (x + dx, -depth, z - 0.143),
                0.037,
                GREEN,
                6,
            )
            for a, b in pairwise(np.linspace(0, 2 * pi, 10)):
                beam(
                    self,
                    (x + dx * 0.5 + 0.383 * cos(a), -depth, z + 0.491 + 0.39 * sin(a)),
                    (x + dx * 0.5 + 0.383 * cos(b), -depth, z + 0.491 + 0.39 * sin(b)),
                    0.019,
                    GREEN,
                    4,
                )
        for dx in np.arange(-w * 0.44, w * 0.45, 0.208):
            self.box(x + dx, -depth, z, 0.019, 0.027, 0.963, GREEN, "paint")

    def barnlight(self, x, z, w=1.292, height=1.334, frame=IVORY, bars=1, d=0.087):
        opening(self, x, d, z, w, height, bars, 1, frame)
        self.box(
            x, -d - 0.023, z + height + 0.082, w + 0.199, 0.139, 0.119, RED, "brick"
        )

    def seafire(self):
        self.stack([(2.969, SAND), (8.694, RUST), (10.468, GOLD)])
        self.roof_range((-16, -1, 16, 10.718), 14.982, 1, 5.303, 0.716, GOLD, 10.432)
        self.roof_range(
            (-16, 10.718, 16, 21.826), 15.014, 0, 0.021, 0.683, GOLD, 10.376
        )
        self.roof_range((-16, 21.826, 16, 34), 14.633, 1, 26.273, 0.624, GOLD, 10.329)
        # Facade addressing the slip road. West end has a single projecting centre.
        self.gable(0.051, 0, 10.837, 6.51, 2.469, SAND, True)
        self.arch(0.274, 3.694, 2.228, 0.152)
        for z in (3.627, 6.328, 9.189):
            for x in (-7.972, -4.932, 4.991, 7.653):
                self.barnlight(x, z)
            for x in (-1.652, 0.737, 1.824):
                self.barnlight(x, z, 0.797, 1.533, d=0.153)
        for i in (1, 5, 7, 13):
            width = self.run(i)
            self.arch(-2.754, 3.72, 2.01)
            self.arch(1.732, 3.797, 2.018, blind=i == 7)
            for level, z in enumerate((3.614, 6.286, 9.031)):
                for x in (-2.366, -1.242):
                    self.barnlight(x, z, 0.759, 1.489)
                if i != 13 or level == 2:
                    self.barnlight(2.701, z, 1.263)
            self.pipe(width / 2 - 0.261, -0.144, 10.933, IVORY)
            self.angles.pop()
        for i in (3, 6, 11):
            width = self.run(i)
            if i == 11:
                # Main stair. High transom, stacked vertical lights, canopy.
                self.gable(0, 0, 10.982, width, 2.687, GOLD)
                self.box(
                    0, -0.093, 2.115, 1.961, 0.231, 9.371, (125, 149, 163), "glass"
                )
                for x in (-0.971, 0, 0.971):
                    self.box(x, -0.213, 2.647, 0.063, 0.079, 8.851, IVORY, "paint")
                for z in (3.142, 5.306, 6.002, 7.767, 8.469, 10.301, 10.761, 11.419):
                    self.box(0, -0.224, z, 1.989, 0.088, 0.065, IVORY, "paint")
                self.door(
                    0, 1.924, 2.289, SMOKE, depth=0.175, double=True, boards=False
                )
                for hand in (-1, 1):
                    x = 2.048 * hand
                    self.box(x, -1.694, -0.597, 0.103, 0.118, 2.978, IVORY, "paint")
                    self.poly(
                        [
                            (0, -1.931, 3.622),
                            (x, -1.931, 2.349),
                            (x, 0.011, 2.349),
                            (0, 0.011, 3.622),
                        ][::hand],
                        SLATE,
                        "tile",
                    )
                    for y in np.linspace(-1.932, -0.076, 6):
                        beam(self, (0, y, 3.661), (x, y, 2.394), 0.049, IVORY, 6)
            else:
                for x in np.linspace(
                    -width / 2 + 1.552, width / 2 - 1.552, 3 if i == 3 else 6
                ):
                    for z in (3.607, 6.312, 9.027):
                        self.barnlight(x, z)
                self.arch(0, 3.981, 2.053)
            self.angles.pop()
        self.run(7)
        logo(self, "SEAFIRE COURT", -2.964, 0.079, 2.804, 3.712, 0.379, SMOKE, None)
        self.angles.pop()

    def merlin(self):
        self.stack([(3.251, WARM)])
        # One-storey west corridor, then three orthogonal ridges.
        self.roof_range((-19, 26.884, 3.541, 38), 3.616, 1, 29.056, 0.234, WARM, 2.34)
        for bounds, axis, peak, h, pitch in (
            ((-19, -4, -7.214, 26.884), 0, -10.936, 11.917, 0.881),
            ((-7.214, -4, 7.672, 8.842), 1, 4.56, 12.386, 0.861),
            ((-7.214, 8.842, 7.672, 26.884), 0, 3.788, 11.186, 0.917),
            ((3.541, 26.884, 17.972, 38), 1, 30.672, 11.966, 0.749),
            ((7.672, 2.815, 17.972, 26.884), 0, 12.049, 11.824, 0.871),
            ((17.972, 5.72, 26, 16), 1, 9.874, 11.421, 0.891),
        ):
            self.roof_range(bounds, h, axis, peak, pitch, (154, 99, 76), 3.232)
        self.gable(-11.702, -2.731, 8.334, 8.883, 3.671, (148, 102, 75))
        self.angles.append((0, -11.701, -2.733))
        self.box(0.174, -0.117, 0.108, 2.005, 0.244, 8.906, IVORY, "paint")
        for z in (1.019, 3.889, 6.636):
            self.barnlight(-2.462, z, 1.173, 1.291, WHITE)
            self.barnlight(2.558, z, 1.197, 1.323, WHITE)
            self.barnlight(0.162, z - 0.147, 1.649, 1.526, WHITE, d=0.263)
        self.angles.pop()
        for x in (-5.357, -1.874, 1.611, 5.452):
            self.box(x, -0.074, 0.362, 2.357, 0.192, 7.18, (183, 156, 129), "paint")
            for z in (1.041, 3.82, 6.611):
                self.barnlight(x, z, 1.614, 1.244, WHITE, 2, 0.209)
        self.door(-0.124, 2.166, 2.179, DARK, double=True, boards=False)
        self.box(-0.124, -0.671, 2.374, 3.776, 1.373, 0.208, BROWN, "paint")
        for x in (-1.792, 1.522):
            self.box(x, -1.186, -0.533, 0.118, 0.131, 2.921, DARK, "paint")
        for i in (0, 1, 16, 18, 19, 20, 21, 22, 26):
            width = self.run(i)
            for x in np.linspace(
                -width / 2 + 1.542, width / 2 - 1.542, max(1, round(width / 3.165))
            ):
                for z in (1.051,) if i in (0, 1, 26) else (1.052, 3.828, 6.634):
                    self.barnlight(x, z, 1.606, 1.21, WHITE, 2)
            self.angles.pop()
        self.yard(-4.303, 3.911, -3.671, -0.079, (145, 135, 115))

    def spitfire(self):
        self.stack([(2.918, GOLD), (8.03, WARM)])
        # Hip ends on the tall block facing the plaza. Four supporting planes
        # are clipped at their actual slope intersections.
        footprint = self.shape.intersection(sh.box(-13, -2, 18, 15.519))
        planes = [
            (0, 0.553, 11.337),
            (0, -0.535, 18.082),
            (0.794, 0, 20.678),
            (-0.714, 0, 19.674),
        ]
        for i, (a, b, c) in enumerate(planes):
            part = footprint
            for j, (d, e, f) in enumerate(planes):
                if i == j:
                    continue
                n = np.array([a - d, b - e])
                mid = n * (f - c) / (n @ n)
                n /= np.linalg.norm(n)
                t = 80 * np.array([n[1], -n[0]])
                part = part.intersection(
                    sh.Polygon([mid + t, mid - t, mid - t - 80 * n, mid + t - 80 * n])
                )
            for piece in sh.get_parts(part):
                if piece.area < 0.01:
                    continue
                for tri in sh.get_parts(sh.constrained_delaunay_triangles(piece)):
                    self.poly(
                        [
                            (x, y, a * x + b * y + c)
                            for x, y in sh.orient_polygons(tri).exterior.coords[:-1]
                        ],
                        TILE,
                        "tile",
                    )
                for p, q in pairwise(sh.orient_polygons(piece).exterior.coords):
                    if (
                        sh.Point(np.mean([p, q], axis=0)).distance(footprint.boundary)
                        > 0.001
                    ):
                        continue
                    self.poly(
                        [
                            (*p, 8.021),
                            (*q, 8.021),
                            (*q, a * q[0] + b * q[1] + c),
                            (*p, a * p[0] + b * p[1] + c),
                        ],
                        GOLD,
                        "brick",
                    )
        # Lower centre and the riverside spurs reduce in height along the north arm.
        for bounds, axis, peak, h, pitch in (
            ((-4, 15.519, 16, 20.681), 0, 4.355, 13.162, 0.56),
            ((0, 20.681, 18, 48.115), 0, 5.517, 10.906, 0.57),
            ((-12, 20.681, 0, 46.461), 1, 41.058, 10.836, 0.57),
            ((-30, 32.671, -12, 44.141), 1, 38.389, 13.916, 0.565),
            ((-30, 44.141, -12, 49.711), 0, -21.602, 11.567, 0.586),
            ((-30, 49.711, -12, 61.7), 0, -21.513, 8.974, 0.563),
        ):
            self.roof_range(
                bounds, h, axis, peak, pitch, GOLD, 5.462 if h < 10 else 7.044
            )
        # The public square looks north towards the main stair gable. The
        # balcony at the left is on the return, not on the broad front.
        self.box(0.011, -0.061, 2.926, 24.68, 0.147, 5.952, RUST, "brick")
        for z in (2.898, 8.891):
            self.box(0.011, -0.092, z, 24.737, 0.163, 0.111, RED, "brick")
        self.gable(1.651, -0.177, 10.934, 3.301, 1.554, WARM)
        self.box(1.651, -0.103, 2.134, 3.204, 0.222, 8.838, WARM, "brick")
        self.box(1.651, -0.216, 2.433, 1.174, 0.144, 8.684, LIGHT, "paint")

        # Light circular inset above the stair panel.
        def pt(t, r):
            return (1.651 + r * cos(t), -0.339, 11.119 + r * sin(t))

        for a, b in pairwise(np.linspace(0, 2 * pi, 25)):
            self.poly(
                [pt(a, 0.526), pt(a, 0.719), pt(b, 0.719), pt(b, 0.526)], DARK, "paint"
            )
            self.poly(
                [(1.651, -0.339, 11.119), pt(a, 0.526), pt(b, 0.526)], LIGHT, "paint"
            )
        for x in (-10.663, -7.191, -5.411, -2.172, 0.402, 2.913, 5.551, 7.036, 10.134):
            for z in (0.921, 3.751, 6.644, 9.289):
                bal = x == 10.134 and z > 0.99
                w = 1.708 if bal else 0.684 if 0 < x < 4 else 0.978
                self.barnlight(
                    x,
                    z - 0.616 if bal else z,
                    w,
                    1.961 if bal else 1.339,
                    BROWN,
                    2 if bal else 1,
                    0.269 if 0 < x < 4 else 0.177,
                )
                if bal:
                    self.metal_balcony(x, z - 0.727)
        self.angles.append((-pi / 2, -12.377, 4.742))
        for z in (3.751, 6.644, 9.289):
            self.barnlight(1.683, z - 0.652, 1.693, 1.941, BROWN, 2)
            self.metal_balcony(1.683, z - 0.74)
        self.angles.pop()
        self.door(1.651, 1.361, 2.203, SMOKE, depth=0.298, boards=False)
        self.poly(
            [
                (-0.117, -1.365, 2.386),
                (3.419, -1.365, 2.386),
                (3.419, -0.127, 3.171),
                (-0.117, -0.127, 3.171),
            ],
            TILE,
            "tile",
        )
        self.box(1.651, -1.355, 2.291, 3.547, 0.102, 0.152, BROWN, "paint")
        for x0, x1 in ((-11.537, -0.217), (3.679, 8.819)):
            self.box(
                (x0 + x1) / 2,
                -3.417,
                -0.721,
                x1 - x0,
                0.269,
                1.032,
                (126, 116, 99),
                "stone",
            )
            for j, x in enumerate(
                np.linspace(x0 + 0.284, x1 - 0.216, round((x1 - x0) / 0.694))
            ):
                self.bush(x, -2.765, 0.539 + 0.04 * (j % 3), 1.366 + 0.239 * (j % 4))
            for x in np.arange(x0, x1, 0.63):
                self.box(x, -3.528, 0.249, 0.057, 0.062, 0.669, GREEN, "paint")
            self.box(
                (x0 + x1) / 2, -3.522, 0.895, x1 - x0, 0.057, 0.074, GREEN, "paint"
            )

        for i in (1, 4, 8, 10, 15, 17, 20, 21, 22, 25):
            width = self.run(i)
            if width < 4:
                self.angles.pop()
                continue
            count = max(2, round(width / 3.128))
            storeys = 2 if i == 1 else 4 if i in (4, 10, 15, 17) else 3
            for j, x in enumerate(
                np.linspace(-width / 2 + 1.642, width / 2 - 1.642, count)
            ):
                for level in range(storeys):
                    if level == 0 and i in (4, 20, 21, 22, 25):
                        self.arch(x, min(2.62, width / count - 0.336), 1.811)
                        continue
                    balcony = (
                        j in (0, count - 1) and i not in (17, 20, 21) and level > 0
                    )
                    self.barnlight(
                        x,
                        0.963 + level * 2.796 - (0.658 if balcony else 0),
                        1.766 if balcony else 1.082,
                        1.986 if balcony else 1.349,
                        BROWN,
                        2 if balcony else 1,
                    )
                    if balcony:
                        self.metal_balcony(x, 0.222 + level * 2.796)
            self.pipe(width / 2 - 0.139, -0.121, storeys * 2.654)
            self.angles.pop()
        self.run(21)
        logo(self, "SPITFIRE COURT", 3.687, 0.086, 2.778, 4.472, 0.419, SMOKE, None)
        self.angles.pop()

    def north(self):
        # The single OSM record contains St Mathews Court at the east end
        # and thirteen town houses around the inside of the curve.
        # May returns at the mapped north corner are mostly ground.
        # This is the enclosed apron, with the first gable set back in line
        # with the entrance and a separate hip against the street wall.
        self.q[11:14, 1] = 0.106
        self.shape = sh.Polygon(self.q)
        link = self.shape.intersection(sh.box(19.731, 6.728, 27.918, 16))
        prism(
            self,
            self.shape.difference(link),
            -1.721,
            5.816,
            (145, 90, 65),
            "brick",
            roof=None,
        )
        prism(self, link, -1.711, 5.113, BRICK, "brick", 1, 10.657, 0.738, TILE)
        for bounds, axis, peak, h, pitch, col, bottom in (
            ((-42, -5, -31.362, 18), 0, -36.34, 11.427, 0.616, IVORY, 5.799),
            ((-31.362, -5, -19.764, 3.861), 1, 1.989, 10.915, 0.802, BRICK, 5.781),
            ((-31.362, 3.861, -19.764, 18), 1, 8.168, 10.634, 0.557, IVORY, 5.783),
            ((-19.764, -2, 19.731, 13), 1, 4.942, 11.168, 0.665, BRICK, 5.777),
            ((27.918, -16, 41, 14), 0, 32.512, 10.879, 0.597, BRICK, 5.752),
        ):
            self.roof_range(bounds, h, axis, peak, pitch, col, bottom)
        # Arched upper openings, tiled hoods and the two wall colours are
        # distinctive features of the row looking towards the college.
        for i in (19, 22):
            span = self.run(i)
            count = 8 if i == 19 else 4
            for j in range(count):
                w = span / count
                x = (j + 0.5 - count / 2) * w
                hand = 1 if j % 2 == 0 else -1
                door = x + hand * 1.356
                garage = x - hand * 0.826
                self.door(door, 1.132, 2.253, BROWN)
                self.shutter(garage, 2.434, 2.192, (202, 189, 175))
                self.poly(
                    [
                        (garage + x0, y, z)
                        for x0, y, z in (
                            (-1.421, -0.669, 2.426),
                            (1.421, -0.669, 2.426),
                            (1.421, 0.041, 2.987),
                            (-1.421, 0.041, 2.987),
                        )
                    ],
                    TILE,
                    "tile",
                )
                if j in (0, 1, 4, 5):
                    self.box(door, -0.027, 2.421, 2.155, 0.122, 3.242, LIGHT, "paint")
                if j % 3 == 1:
                    self.box(x, -0.026, 5.816, w, 0.121, 1.932, IVORY, "paint")
                self.barnlight(garage, 3.429, 1.151, 1.266, BROWN)
                opening(self, door, 0.112, 3.448, 1.083, 1.217, 1, 1, BROWN)
                for a, b in pairwise(np.linspace(0, pi, 12)):

                    def corner(theta, radius, origin=door):
                        return (
                            origin + radius * cos(theta),
                            -0.257,
                            4.678 + radius * sin(theta),
                        )

                    self.poly(
                        [
                            corner(a, 0.542),
                            corner(a, 0.723),
                            corner(b, 0.723),
                            corner(b, 0.542),
                        ],
                        RED,
                        "brick",
                    )
                    self.poly(
                        [(door, -0.257, 4.673), corner(a, 0.542), corner(b, 0.542)],
                        (87, 95, 107),
                        "glass",
                    )
                self.barnlight(x + 0.231, 6.017, 1.18, 1.351, BROWN)
                self.yard(
                    x - w / 2 + 0.008, x + w / 2 - 0.008, -3.059, -0.049, (137, 112, 95)
                )
                self.yard(
                    x - w / 2 + 0.017, x - w / 2 + 0.128, -3.054, -0.096, RED, 0.069
                )
            self.angles.pop()
        self.run(5)
        for x in np.linspace(-17, 17, 8):
            for z in (0.876, 3.51, 6.353):
                self.barnlight(x, z, 1.286, 1.269, BROWN)
            self.poly(
                [
                    (x + dx, y, z)
                    for dx, y, z in (
                        (-1.637, -0.808, 5.147),
                        (1.637, -0.808, 5.147),
                        (1.637, 0.034, 5.776),
                        (-1.637, 0.034, 5.776),
                    )
                ],
                TILE,
                "tile",
            )
        self.angles.pop()
        for i in (0, 10):
            width = self.run(i)
            for j, x in enumerate(
                np.linspace(
                    -width / 2 + 1.814, width / 2 - 1.814, max(1, int(width / 3.296))
                )
            ):
                for z in (0.959, 3.686, 6.446):
                    d = 0.084
                    if j % 2 == 0 and z > 2:
                        self.box(
                            x,
                            -0.182,
                            z - 0.698,
                            1.865,
                            0.447,
                            2.416,
                            (69, 57, 50),
                            "paint",
                        )
                        d = 0.437
                    self.barnlight(x, z, 1.316, 1.359, DARK, 2, d)
            self.pipe(width / 2 - 0.139, -0.117, 7.772)
            self.angles.pop()
        # Two apartment returns ahead of the main terrace. They have
        # different gable directions and different types of projecting bay.
        self.run(11)
        for x, w in ((-1.732, 1.693), (2.143, 0.862)):
            for z in (0.839, 3.561, 6.384):
                if x < 0 and z == 3.561:
                    self.box(x, -0.229, 2.748, w + 0.434, 0.591, 2.884, DARK, "paint")
                    self.barnlight(x, 3.215, w, 1.974, DARK, 2, 0.531)
                    self.poly(
                        [
                            (x - 1.197, -0.841, 5.571),
                            (x + 1.197, -0.841, 5.571),
                            (x + 1.197, 0.025, 6.112),
                            (x - 1.197, 0.025, 6.112),
                        ],
                        TILE,
                        "tile",
                    )
                else:
                    self.barnlight(x, z, w, 1.296, BROWN, 2 if x < 0 else 1)
        self.pipe(-3.823, -0.134, 8.148)
        self.angles.pop()
        self.run(15)
        x = 1.185
        self.box(x, -0.229, 2.806, 1.869, 0.53, 5.399, DARK, "paint")
        self.gable(x, -0.388, 8.104, 2.021, 1.337, DARK)
        for z in (0.681, 3.474, 6.489):
            self.barnlight(x, z, 1.448, 1.561, DARK, 2, 0.518 if z > 2 else 0.083)
        self.pipe(-3.387, -0.147, 6.612)
        self.angles.pop()
        self.run(14)
        for z in (0.914, 3.715):
            opening(self, 0.229, 0.087, z, 0.998, 1.264, 1, 1, BROWN)
        self.angles.pop()
        self.run(13)
        self.gable(-1.156, -0.015, 6.913, 1.786, 1.147, DARK)
        self.box(-1.156, -0.221, 5.086, 1.513, 0.569, 1.894, DARK, "paint")
        opening(self, -1.156, 0.51, 5.68, 1.213, 1.241, 2, 1, DARK)
        self.door(0, 1.291, 2.341, DARK)
        self.box(0, -0.588, 2.361, 3.234, 1.276, 0.164, TILE, "tile")
        self.angles.pop()
        # Low hipped enclosure, red boundary and a two-line street plate.
        self.box(-34.795, -1.709, -0.834, 3.11, 3.742, 3.263, WARM, "brick")
        self.hip(-36.581, -3.775, -33.014, 0.224, 2.401, 3.771)
        self.box(-34.795, -3.608, 1.186, 0.648, 0.068, 0.286, IVORY, "paint")
        for a, b, c, d in REGISTER["way/460205755"]["walls"]:
            self.box(
                (a + c) / 2, (b + d) / 2, -0.821, c - a, d - b, 1.613, WARM, "brick"
            )
            self.box(
                (a + c) / 2,
                (b + d) / 2,
                0.762,
                c - a + 0.039,
                d - b + 0.04,
                0.151,
                RED,
                "brick",
            )
        self.box(-37.327, -3.887, 0.169, 1.721, 0.129, 0.504, IVORY, "paint")
        for dx in (-0.864, 0.864):
            self.box(-37.327 + dx, -3.884, -0.566, 0.061, 0.067, 1.299, DARK, "paint")
        for word, z in (("NORTHERN", 0.523), ("ANCHORAGE", 0.31)):
            logo(self, word, -37.327, 3.972, z, 1.697, 0.232, IRON, None)
        self.box(-34.717, -3.825, -0.672, 0.459, 0.377, 1.611, GREEN, "paint")
        self.yard(-33.097, -29.533, -5.511, -0.106, (152, 133, 102))

    def generate(self):
        {
            "1938": self.merlin,
            "2000": self.spitfire,
            "2104": self.seafire,
            "2227": self.north,
        }[self.number]()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
