"""Cement Terrace and two separate road spans over Maddison Street and its west court."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, WHITE, Row
from precinct_north import logo
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/cement.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STOCK = (147, 106, 77)
SAND = (170, 130, 95)
TEAK = (84, 52, 44)
BROWN = (60, 46, 40)
PITCH = (72, 65, 59)
GLASS = (103, 125, 132)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (158, 81, 61)
BUFF = (190, 147, 109)
WARM = (224, 204, 170)
FACING = (228, 216, 192)
CHAR = (51, 48, 47)
TURQUOISE = (43, 99, 93)
NIGHT = (57, 68, 72)


class Bridge(Row):
    def __init__(self, r, spec):
        super().__init__(r, spec)
        a, b = self.edges[spec["front"]]
        u = (b - a) / np.linalg.norm(b - a)
        self.outline = (np.array(r["outline"][0]) - a) @ np.array([u, [-u[1], u[0]]]).T

    def face(self, i):
        a, b = self.outline[i : i + 2]
        dx, dy = b - a
        self.angles.append((math.atan2(dy, dx), *a))
        return math.hypot(dx, dy)

    def panel_bay(self, x, z, w, project=0, render=False):
        facing = (163, 99, 72)
        if project:
            self.box(x, -project * 0.5, z, w, project + 0.043, 2.708, TEAK, "paint")
        if render:
            for j in range(7):
                self.box(
                    x,
                    -project - 0.041,
                    z + 0.068 + j * 0.144,
                    w + 0.013,
                    0.114,
                    0.121,
                    (159 + j % 4 * 5, 93 + j % 5 * 4, 68),
                    "tile",
                )
        self.light(x, z + 1.112, w - 0.141, 1.432, 0.109 + project, TEAK, 2)
        self.panel(x, 0.151 + project, z + 1.536, w - 0.173, 0.064, TEAK)
        if project:
            for s in (-1, 1):
                self.angles.append((s * math.pi * 0.5, x + s * w / 2, -project * 0.5))
                self.light(0, z + 1.14, project * 0.918, 1.397, 0.035, TEAK, 1)
                if render:
                    for j in range(7):
                        self.panel(
                            0,
                            0.018,
                            z + 0.046 + j * 0.148,
                            project,
                            0.126,
                            facing,
                            "tile",
                        )
                self.angles.pop()

    def dead_end(self, x):
        self.box(x, -0.096, 2.116, 0.483, 0.161, 0.572, WHITE, "paint")
        self.panel(x, 0.188, 2.14, 0.437, 0.524, (52, 77, 135))
        self.panel(x, 0.203, 2.165, 0.066, 0.358, WHITE)
        self.panel(x, 0.213, 2.501, 0.319, 0.077, (162, 41, 33))

    def gateway(self):
        # Distinct, disjoint solid rings carry the road mask at grade.
        main = sh.box(8.236, -1, 15.198, 9.16)
        yard = sh.box(-1, 8.65, 7.643, 15.334)
        for lo, hi, y1, y2, ridge, rise, top in [
            (-2, 8.236, -1, 8.325, 4.01, 0.454, 10.287),
            (8.236, 15.198, -1, 10, 5.765, 0.465, 10.528),
            (15.198, 27, -1, 10, 5.459, 0.471, 10.147),
            (-2, 8.236, 8.325, 17, 4.115, 0.698, 8.066),
        ]:
            shape = self.plan.intersection(sh.box(lo, y1, hi, y2))
            axis = 0 if y1 > 8 else 1
            for mask, z in [
                (main, 4.94),
                (yard, 3.14),
                (self.plan.difference(main.union(yard)), -1.42),
            ]:
                p = shape.intersection(mask)
                if p.area < 0.002:
                    continue
                prism(
                    self,
                    p,
                    z,
                    top,
                    (129, 82, 57),
                    "brick",
                    axis=axis,
                    ridge=ridge,
                    rise=rise,
                    roof=(112, 78, 64),
                )
                if z > 0:
                    for tri in sh.get_parts(sh.constrained_delaunay_triangles(p)):
                        self.poly(
                            [
                                (*a, z)
                                for a in list(sh.orient_polygons(tri).exterior.coords)[
                                    :3
                                ][::-1]
                            ],
                            (118, 113, 108),
                            "paint",
                        )
        # Tile-hung entrance, one projecting casement and one smaller opening.
        for i in range(21):
            self.box(
                11.715,
                -0.047,
                4.944 + i * 0.136,
                6.966,
                0.206,
                0.119,
                (166 + i % 3 * 4, 100 + i % 4 * 4, 73),
                "tile",
            )
        self.box(11.715, -0.109, 7.812, 6.985, 0.369, 0.146, TEAK, "paint")
        self.light(9.582, 5.946, 1.125, 1.258, 0.196, TEAK, 1)
        self.box(13.106, -0.264, 5.752, 2.677, 0.694, 2.047, TEAK, "paint")
        self.light(13.106, 5.948, 2.492, 1.545, 0.623, TEAK, 2)
        self.box(13.106, -0.331, 5.638, 2.799, 0.784, 0.136, (148, 86, 65), "tile")
        for x in (7.926, 15.517):
            self.dead_end(x)
        self.angles.append((math.pi * 0.5, 8.236, 0))
        logo(self, "MADDISON STREET", 2.042, 0.094, 1.741, 2.342, 0.247, INK, WHITE)
        self.box(0.813, -0.093, -0.148, 0.141, 0.163, 5.019, CHAR, "paint")
        self.angles.pop()
        for z in (-0.174, 2.49, 5.169):
            self.panel_bay(6.082, z, 2.291, 0.476 if z > 1 else 0, z > 1)
            self.light(3.769, z + 1.102, 1.018, 1.462, 0.098, TEAK, 1)
            self.panel_bay(1.323, z, 1.863, 0, z > 1)
        self.box(7.785, -0.112, -0.273, 0.122, 0.139, 8.629, INK, "paint")
        self.box(0.392, -0.102, -0.182, 0.157, 0.206, 8.554, INK, "paint")
        self.box(4.103, -0.137, 8.279, 8.189, 0.337, 0.168, INK, "paint")
        w = self.face(13)
        self.box(
            w * 0.767, -0.047, 2.563, w * 0.461, 0.119, 5.497, (202, 193, 168), "paint"
        )
        for z in (-0.203, 2.454, 5.079):
            self.panel_bay(1.923, z, 2.386, 0.436 if z > 1 else 0, z > 1)
            self.light(4.29, z + 1.248, 0.657, 1.254, 0.117, TEAK, 1)
            self.panel_bay(7.369, z, 2.366)
        self.box(w / 2, -0.107, 8.011, w + 0.031, 0.273, 0.187, INK, "paint")
        logo(self, "CASTLE LANE", 0.89, 0.179, 0.661, 1.587, 0.314, INK, WHITE)
        self.angles.pop()
        for i in (0, 1, 2):
            w = self.face(i)
            for z in (0.794, 3.736, 6.329):
                self.light(w * 0.5, z, 1.912, 1.335, 0.114, TEAK, 2)
            self.angles.pop()
        self.face(4)
        for j in range(16):
            self.box(
                3.762,
                -0.044,
                3.165 + j * 0.166,
                7.141,
                0.137,
                0.148,
                (54, 62, 76),
                "paint",
            )
        self.box(3.762, -0.115, 3.136, 7.165, 0.129, 0.141, (149, 26, 34), "paint")
        self.light(1.638, 4.132, 1.287, 1.249, 0.156, TEAK, 1)
        self.light(5.364, 4.151, 2.151, 1.213, 0.156, TEAK, 2)
        self.angles.pop()
        self.face(7)
        for j in range(16):
            self.box(
                3.631, -0.049, 3.14 + j * 0.181, 7.147, 0.137, 0.162, CHAR, "paint"
            )
        self.light(2.205, 4.193, 1.214, 1.099, 0.16, TEAK, 1)
        self.light(5.115, 4.152, 2.117, 1.195, 0.16, TEAK, 2)
        self.angles.pop()

    def west(self):
        prism(
            self,
            self.plan,
            -1.151,
            10.286,
            (124, 77, 52),
            "brick",
            axis=1,
            ridge=3.744,
            rise=0.479,
            roof=(107, 79, 61),
        )
        self.box(
            self.w * 0.5, -0.046, 2.767, self.w, 0.141, 5.453, (213, 207, 195), "paint"
        )
        self.box(
            self.w * 0.5, -0.081, 8.213, self.w + 0.026, 0.278, 0.214, CHAR, "paint"
        )
        for z in (2.649, 5.316):
            self.panel_bay(1.417, z, 2.793, 0.588, True)
            self.light(5.458, z + 0.916, 1.617, 1.669, 0.161, TEAK, 1)
        for j in range(14):
            for i in range(24):
                if (i + j) % 6 != 0 and (i - j) % 6 != 0:
                    continue
                self.panel(
                    i * 0.302 + 0.225,
                    0.074,
                    0.084 + j * 0.173,
                    0.263,
                    0.122,
                    (85, 56, 46),
                    "brick",
                )
        self.box(self.w - 0.304, -0.17, -0.237, 0.135, 0.196, 8.421, CHAR, "paint")
        logo(self, "CEMENT TERRACE", 6.053, 0.164, 1.236, 2.288, 0.239, INK, WHITE)
        self.face(2)
        for z in (2.649, 5.316):
            self.box(5.058, -0.055, z, 2.626, 0.166, 2.664, PALE, "paint")
            self.panel_bay(5.079, z, 2.146, 0.406, True)
        self.angles.pop()
        w = self.face(1)
        self.box(w / 2, -0.045, 2.821, w, 0.145, 5.371, WHITE, "paint")
        for i, x in enumerate((1.986, 5.416)):
            self.box(x, -0.086, -0.141, 2.817, 0.194, 2.792, CHAR, "paint")
            for j in range(18):
                self.panel(x, 0.197, -0.118 + 0.139 * j, 2.559, 0.104, (67, 44, 39))
            for z in (3.401, 6.221):
                self.light(
                    x,
                    z,
                    1.116 if not i else 2.273,
                    1.229,
                    0.139,
                    TEAK,
                    1 if not i else 2,
                )
        self.angles.pop()


def build(m, key):
    site = Bridge(rows()[key], REGISTER[key])
    if site.n == "2822":
        site.gateway()
    else:
        site.west()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
