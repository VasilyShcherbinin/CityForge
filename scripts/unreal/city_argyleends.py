"""Recover the Northbrook and Brintons ends hidden in the Argyle nearest-road group.

Street numbers are evidence anchors only. Use exact recorded edges as the
working fronts, including the splayed west wall of the north-west corner.
"""

import json
import math
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, CLAY, DARK, FRAME, HEATH, IVORY, REPORT, SLATE, WHITE
from city_northbrook import Northbrook
from precinct_gallery import sign
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/argyleends.json").read_bytes())
KEYS = REPLACE = set(STUDY)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


def outlines():
    return {k: r["outline"][0] for k, r in rows().items()}


class End(Northbrook):
    def __init__(self, r, d):
        p = np.asarray(r["outline"][0])
        edge = d["edge"]
        a, b = p[edge : edge + 2]
        self.w = np.linalg.norm(b - a)
        self.origin = (a + b) / 2
        self.u = (b - a) / self.w
        self.v = np.array([-self.u[1], self.u[0]])
        Site.__init__(self, *self.origin, r["ground"], math.atan2(*self.u[::-1]))
        self.q = (p - self.origin) @ np.stack([self.u, self.v]).T
        self.shape = sh.Polygon(self.q)
        self.number = n = d["unit"]
        self.kind = d["style"]
        self.hand = d["sign"]
        self.wall = CLAY if n not in ("75", "stepped corner") else HEATH
        self.role = "brick"
        self.panel = self.frame = FRAME
        self.door = WHITE if n != "75" else DARK
        self.tile = SLATE
        self.single = False
        self.depth = self.shape.bounds[3]
        self.x = 0
        self.base = max(0.079, self.surface(0, -0.471) + 0.154)
        if self.kind in ["shutters", "bay", "pair"]:
            self.profile(r)

    def boundary(self, x):
        b = self.box
        s = self.hand
        y = -2.618
        g = self.surface(x, y)
        w = self.w - 1.611
        center = -0.793 * s
        b(center, y, g - 0.378, w, 0.183, 0.948, HEATH, "brick")
        b(center, y, g + 0.56, w, 0.231, 0.073, CLAY)
        for j in range(10):
            b(
                center + (j - 4.5) * w / 10,
                y,
                g + 0.635,
                0.183,
                0.177,
                0.13,
                CLAY,
                "brick",
            )
        for u in (center - w / 2 + 0.072, center + w / 2 - 0.072):
            b(u, y, g - 0.348, 0.236, 0.291, 1.247, CLAY, "brick")
        if self.number in ("70", "72"):
            for j, c in enumerate([(65, 83, 59), (53, 73, 95)]):
                u = center - 0.41 + 0.646 * j
                b(u, -1.933, g - 0.149, 0.508, 0.536, 1.023, c)
                b(u, -1.933, g + 0.873, 0.534, 0.592, 0.068, c)
        if self.number == "72":
            # Gate and low brick return leading along Argyle Road.
            dx = -self.w / 2 + 0.787
            for i in range(9):
                b(dx + 0.132 * (i - 4), y, g + 0.017, 0.026, 0.049, 0.747, DARK)
            for h in [0.074, 0.739]:
                b(dx, y, g + h, 1.229, 0.036, 0.054, DARK)
            for j in range(4):
                b(
                    self.w * 0.5 - 0.084,
                    -2.267 + 0.641 * j,
                    g - 0.38,
                    0.193,
                    0.647,
                    1.239 + 0.229 * j,
                    CLAY,
                    "brick",
                )
            b(self.w * 0.5 - 0.102, 2.863, g - 0.475, 0.271, 5.781, 2.281, ASH, "paint")

    def endhouse(self):
        self.shell()
        if self.kind == "bay":
            self.front()
            if self.number == "120":
                g = self.surface(-0.983, -1.842)
                self.box(-0.983, -1.842, g - 0.116, 0.514, 0.537, 1.056, (57, 88, 67))
                self.box(-0.983, -1.842, g + 0.925, 0.537, 0.559, 0.079, DARK)
                for x, z in ((-2.124, 3.615), (1.672, 3.183)):
                    self.box(x, -0.169, z - 0.126, 0.081, 0.372, 0.068, DARK)
                    for a, b in pairwise(np.linspace(0, math.tau, 17)):
                        self.poly(
                            [
                                (x, -0.256, z),
                                (
                                    x + 0.219 * math.cos(a),
                                    -0.371,
                                    z + 0.214 * math.sin(a),
                                ),
                                (
                                    x + 0.219 * math.cos(b),
                                    -0.371,
                                    z + 0.214 * math.sin(b),
                                ),
                            ],
                            ASH,
                            "paint",
                        )
            if self.number == "70":
                # Two circular dishes at eaves height near the end wall.
                for x in (1.531, 2.088):
                    self.pole(
                        x, -0.188, 0.028, self.eave - 0.329, self.eave + 0.536, ASH, 7
                    )
                    for a, b in pairwise(np.linspace(0, math.tau, 15)):
                        self.poly(
                            [(x, -0.199, self.eave + 0.438)]
                            + [
                                (
                                    x + 0.177 * math.cos(t),
                                    -0.289,
                                    self.eave + 0.436 + 0.243 * math.sin(t),
                                )
                                for t in (a, b)
                            ],
                            (94, 91, 89),
                            "paint",
                        )
                self.box(0.652, -2.759, 0.381, 2.033, 0.068, 0.306, IVORY)
                sign(self, "NORTHBROOK ROAD", 0.652, 2.813, 0.522, 1.922, 0.172, DARK)
            return
        b = self.box
        x = 0.757
        self.portal(-1.489, True)
        for z, w, h in [(0.858, 2.036, 1.291), (3.626, 1.132, 1.387)]:
            self.light(x, 0.056, z, w, h, 3 if z < 2 else 1)
            for j in range(1, 9):
                b(x + (j / 9 - 0.5) * w, -0.197, z, 0.014, 0.026, h, FRAME)
            for j in range(1, 6):
                b(x, -0.201, z + h * j / 6, w, 0.021, 0.014, FRAME)
            b(x, -0.119, z + h + 0.055, w + 0.327, 0.23, 0.182, IVORY)
        for side in (-1, 1):
            xx = x + 0.754 * side
            b(xx, -0.064, 3.579, 0.31, 0.169, 1.477, WHITE)
            for j in range(12):
                b(xx, -0.158, 3.679 + 0.108 * j, 0.269, 0.048, 0.028, (199, 200, 192))
        self.pole(-0.753, -0.091, 0.049, -0.235, self.eave, IVORY, 9)
        self.boundary(x)

    def paired(self):
        self.shell()
        for side in [-1, 1]:
            self.portal(0.848 * side, False)
            for z in (0.855, 3.503):
                self.light(side * 2.63, 0.053, z, 1.692, 1.271)
        self.pole(0.03, -0.074, 0.058, -0.478, self.eave, DARK, 8)
        if self.hand > 0:
            self.flue(-3.449)

    def pharmacy(self):
        # Looking down Brintons Road the low roof abuts the right-hand wall.
        start = self.q[0]
        edge = start - self.q[3]
        u = edge / np.linalg.norm(edge)
        frame = np.array([u, [-u[1], u[0]]])
        key = "way/187160763"
        ring = np.asarray(STUDY[key]["additional_solid_rings"][0])
        local = (ring - self.origin) @ np.stack([self.u, self.v]).T
        outline = sh.Polygon((local - start) @ frame.T)
        self.angles.append((math.atan2(u[1], u[0]), *start))
        prism(
            self,
            outline,
            -1.022,
            12.427 - self.z,
            CLAY,
            "brick",
            1,
            4.226,
            0.278,
            SLATE,
        )
        self.box(1.067, -0.346, -0.54, 2.139, 0.084, 1.739, (192, 165, 130), "paint")
        self.light(1.034, 0.433, 1.069, 0.529, 1.104, 1)
        self.box(1.033, -0.591, 1.957, 0.543, 0.053, 0.049, FRAME, "paint")
        self.box(1.036, -0.39, 10.994 - self.z, 2.243, 0.177, 0.126, DARK)
        self.angles.pop()
        # Small high board with a green cross, no invented advertising copy.
        a, b = self.q[0], self.q[1]
        self.angles.append((math.atan2(*(b - a)[::-1]), *a))
        self.box(0.914, -0.075, 4.265, 1.293, 0.167, 1.832, IVORY, "paint")
        green = (48, 125, 63)
        self.box(0.914, -0.177, 5.657, 0.544, 0.067, 0.164, green, "paint")
        self.box(0.914, -0.186, 5.472, 0.165, 0.078, 0.532, green, "paint")
        self.angles.pop()

    def corner(self):
        # EA last returns show a near triangular hipped peak at the western plot
        # and a short, flat-sided annex at the eastern end of the road.
        stepped = self.kind == "stepped"
        q = self.shape
        if stepped:
            prism(
                self,
                q.intersection(sh.box(6.717, -2, 15, 8)),
                -1.281,
                10.184 - self.z,
                HEATH,
                "brick",
                roof=SLATE,
            )
            q = q.intersection(sh.box(-10, -2, 6.717, 9))
            rim, high, cx, cy = 10.81, 12.87, 0.1, 4.162
        else:
            self.pharmacy()
            rim, high, cx, cy = 14.564, 16.985, -0.306, 3.603
        rim -= self.z
        high -= self.z
        prism(self, q, -1.28, rim, self.wall, self.role, roof=None)
        # The chamfered lot has a single hip point. The other ridge runs
        # parallel to the long sheet of the frontage.
        for a, b in pairwise(sh.orient_polygons(q).exterior.coords):

            def ridge(pt):
                x = np.clip(pt[0], -4.351, 3.65) if stepped else cx
                return x, cy, high

            pa, pb = ridge(a), ridge(b)
            self.poly([(*a, rim), (*b, rim), pb], SLATE, "tile")
            if abs(pb[0] - pa[0]) > 0.062:
                self.poly([(*a, rim), pb, pa], SLATE, "tile")
        self.box(0, -0.071, rim - 0.168, self.w, 0.204, 0.157, IVORY)
        for j in range(5):
            x = (j - 2) * self.w * 0.195
            self.trim(x, 3.746, 1.683, 1.43, 2)
            if j == 2:
                self.portal(x, False)
            else:
                self.light(x, 0.056, 0.842, 1.867, 1.391, 3)
        if stepped:
            self.angles.append((0.014, 9.182, -0.728))
            for x in [-1.12, 1.12]:
                for z in [0.721, 3.238]:
                    self.light(x, 0.105, z, 1.45, 1.33)
            self.angles.pop()
        else:
            a, b = self.q[3], self.q[0]
            self.angles.append((math.atan2(*(b - a)[::-1]), *(a + b) / 2))
            for x in (-3.046, 0, 3.046):
                self.light(x, 0.046, 0.876, 1.737, 1.35)
                self.light(x, 0.046, 3.763, 1.688, 1.393)
            self.angles.pop()


def blockers():
    out = []
    for key, item in STUDY.items():
        d = item["design"]
        if d["style"] not in ("shutters", "bay"):
            continue
        p = End(rows()[key], d)
        for x in np.arange(-p.w * 0.5 + 0.169, p.w * 0.5, 0.319):
            if d["sign"] * x > p.w * 0.5 - 1.598:
                continue
            out.append([*(p.origin + p.u * x - p.v * 2.624), 0.211])
        if p.number == "72":
            for y in np.arange(-2.358, 5.639, 0.349):
                out.append([*(p.origin + p.u * (p.w * 0.5 - 0.113) + p.v * y), 0.188])
    return out


def build(m, key):
    p = End(rows()[key], STUDY[key]["design"])
    if p.kind in ("shutters", "bay"):
        p.endhouse()
    elif p.kind == "pair":
        p.paired()
    else:
        p.corner()
    for role, parts in p.parts.items():
        m.parts[role].extend(parts)
