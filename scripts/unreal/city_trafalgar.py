"""Trafalgar basin. Two surveyed service sheds and the caisson, not a six metre house."""

import json
import math
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/trafalgar.json").read_bytes())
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


class DryDock(Row):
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

    def tram(self):
        # Measured half elliptic barrel. Grade +5.36m at v=6.84.
        # Translucent ridge strips sit in the shell instead of a second roof.
        surface = (187, 190, 183)
        edge = (158, 160, 154)

        def point(t, x, dr=0):
            return (
                x,
                6.834 - (6.26 + dr) * math.cos(t),
                2.018 + (3.356 + dr) * math.sin(t),
            )

        xs = np.linspace(0.164, self.w - 0.064, 25)
        arcs = np.linspace(0, math.pi, 33)
        for j, (a, b) in enumerate(pairwise(xs)):
            for i, (s, t) in enumerate(pairwise(arcs)):
                lit = j % 4 == 1 and 12 <= i < 20
                self.poly(
                    [point(s, a), point(s, b), point(t, b), point(t, a)],
                    (207, 205, 178) if lit else surface,
                    "glass" if lit else "paint",
                )
            for side, y in enumerate((0.575, 13.084)):
                self.box((a + b) / 2, y, -0.763, b - a, 0.079, 2.796, edge, "paint")
        for x in xs[::2]:
            for s, t in pairwise(arcs):
                self.poly(
                    [
                        point(s, x - 0.027, 0.025),
                        point(s, x + 0.027, 0.025),
                        point(t, x + 0.027, 0.025),
                        point(t, x - 0.027, 0.025),
                    ],
                    edge,
                    "paint",
                )
        for x1, sgn in ((xs[0], -1), (xs[-1], 1)):
            for s, t in pairwise(arcs):
                self.poly(
                    [(x1, 6.834, 2.018), point(t, x1), point(s, x1)][::sgn],
                    (180, 181, 172),
                    "paint",
                )
            self.box(x1, 6.834, -0.897, 0.127, 12.549, 2.937, edge, "paint")
            self.angles.append((sgn * math.pi / 2, x1, 6.834))
            self.box(0, -0.082, -0.551, 7.857, 0.149, 3.763, CHAR, "paint")
            for q in (-1, 1):
                self.box(
                    q * 1.931,
                    -0.126,
                    -0.221,
                    3.796,
                    0.121,
                    3.211,
                    (136, 145, 145),
                    "paint",
                )
                for k in range(18):
                    self.panel(q * 1.948, 0.219, k * 0.152, 3.804, 0.021, PALE)
            self.light(0, 3.461, 3.295, 0.694, 0.069, CHAR, 5)
            self.box(4.951, -0.086, -0.132, 1.114, 0.108, 2.382, SLATE, "paint")
            self.light(4.954, 1.281, 0.755, 0.743, 0.161, PALE, 1)
            for d in (-4.01, 4.01):
                self.box(d, -0.144, -0.721, 0.128, 0.198, 4.079, CHAR, "paint")
            self.angles.pop()
        for y in (0.51, 13.116):
            self.box(self.w / 2, y, 0.039, self.w, 0.139, 0.221, (90, 91, 85), "paint")
            self.box(self.w / 2, y, 1.924, self.w, 0.116, 0.099, PALE, "paint")
            for x in xs[::2]:
                self.box(x, y, -0.314, 0.063, 0.107, 2.255, edge, "paint")

    def pump(self):
        # The lower long wing slopes up to the west. The upper south head
        # slopes gently in the other axis. All dimensions relative to ODN +3.65.
        base = (167, 143, 108)
        head = (92, 104, 115)
        panel = (145, 146, 132)
        p = self.plan
        cut = 8.789
        prism(
            self, p.intersection(sh.box(-1, -1, cut, 14)), -1.284, 2.785, base, "brick"
        )
        prism(
            self,
            p.intersection(sh.box(-1, -1, cut, 14)),
            2.782,
            5.90,
            head,
            "paint",
            axis=0,
            ridge=-0.04,
            rise=0.058,
            roof=(94, 102, 107),
        )
        prism(
            self,
            p.intersection(sh.box(cut, -1, 31, 14)),
            -1.216,
            4.754,
            base,
            "brick",
            axis=1,
            ridge=12.52,
            rise=0.1,
            roof=panel,
        )
        for i, x in enumerate(np.linspace(0.39, 8.418, 34)):
            self.box(
                x,
                -0.058,
                2.79,
                0.039,
                0.143,
                3.064 - x * 0.058,
                (105, 115, 126),
                "paint",
            )
        for i, x in enumerate(np.linspace(0.314, 28.849, 12)):
            self.box(x, -0.097, -0.241, 0.173, 0.249, 3.184, (122, 109, 87), "brick")
            self.box(x, -0.072, 0.028, 0.266, 0.251, 0.47, SLATE, "paint")
        self.box(4.373, -0.113, 2.623, 8.773, 0.266, 0.205, CHAR, "paint")
        self.box(19.063, -0.105, 3.314, 20.472, 0.273, 0.141, INK, "paint")
        self.box(19.072, -0.104, 0.133, 20.384, 0.219, 0.336, BROWN, "brick")
        for i in range(8):
            x = 9.951 + i * 2.505
            self.box(x, -0.069, 0.563, 1.937, 0.148, 2.134, (130, 111, 79), "paint")
            self.panel(x, 0.167, 0.657, 1.757, 1.951, (174, 150, 114), "brick")
            if i in (1, 5):
                self.box(x, -0.105, 0.021, 1.641, 0.201, 2.429, SLATE, "paint")
                for j in range(16):
                    self.panel(
                        x, 0.219, 0.205 + j * 0.133, 1.554, 0.033, (92, 101, 100)
                    )
        for x in (2.683, 5.211):
            self.box(x, -0.102, -0.401, 2.093, 0.196, 2.842, (75, 75, 68), "paint")
            for j in range(15):
                self.panel(x, 0.224, 0.121 + j * 0.146, 1.999, 0.059, (99, 100, 95))
        # Flush roof lights follow the measured slope with a raised edge.
        for i in range(5):
            for d, c, off in ((1.503, SLATE, 0.022), (1.364, (189, 194, 180), 0.041)):
                mid = 11.018 + 2.029 * i
                self.poly(
                    [
                        (mid + x, y, 3.502 + y * 0.1 + off)
                        for x, y in (
                            (-0.427, 6 - d),
                            (0.427, 6 - d),
                            (0.427, 6 + d),
                            (-0.427, 6 + d),
                        )
                    ],
                    c,
                    "paint",
                )
        w = self.face(0)
        self.box(w / 2, -0.085, 2.645, w, 0.311, 0.154, CHAR, "paint")
        for i in range(42):
            self.box(
                (i + 0.5) * w / 42, -0.049, 2.769, 0.037, 0.101, 3.097, SLATE, "paint"
            )
        for x in (2.71, 9.856):
            self.box(x, -0.081, 0.793, 1.571, 0.172, 1.279, (141, 120, 89), "brick")
        self.angles.pop()
        w = self.face(3)
        self.box(w / 2, -0.045, 1.682, 1.19, 0.118, 1.484, SLATE, "paint")
        self.box(w / 2, -0.111, -0.224, 1.224, 0.134, 2.671, GLASS, "paint")
        self.angles.pop()

    def caisson(self):
        from precinct_north import rod

        rust = (119, 68, 45)
        weather = (111, 82, 62)
        rail = (110, 103, 85)
        # Match the drive terrain at both stone landings. The open water
        # span has a measured steel deck at 2.76 m ODN (base 2.64 m ODN).
        sections = [
            (0.123, 0.708),
            (4.884, 0.12),
            (23.807, 0.12),
            (30.487, 0.839),
            (35.284, 0.908),
        ]
        for (a, z), (b, t) in pairwise(sections):

            def h(x, z=z, t=t, a=a, b=b):
                return z + (t - z) * (x - a) / (b - a)

            xx = np.linspace(a, b, max(5, round((b - a) / 1.421)) + 1)
            for j, (p, q) in enumerate(pairwise(xx)):
                c = np.array(weather) * self.rng.uniform(0.83, 1.08)
                self.poly(
                    [
                        (p, 0.157, h(p)),
                        (q, 0.157, h(q)),
                        (q, 5.876, h(q)),
                        (p, 5.876, h(p)),
                    ],
                    c,
                    "paint",
                )
                for y, sgn in ((0.157, 1), (5.876, -1)):
                    self.poly(
                        [(p, y, -4.54), (q, y, -4.54), (q, y, h(q)), (p, y, h(p))][
                            ::sgn
                        ],
                        np.array(rust) * self.rng.uniform(0.729, 1.2),
                        "paint",
                    )
                    self.box(p, y, -3.677, 0.062, 0.119, 3.706 + h(p), rust, "paint")
                    # Riveted edging strips along the caisson.
                    u = y + 0.35 * sgn
                    self.poly(
                        [
                            (p, u - 0.349, h(p) + 0.033),
                            (q, u - 0.349, h(q) + 0.033),
                            (q, u + 0.349, h(q) + 0.033),
                            (p, u + 0.349, h(p) + 0.033),
                        ],
                        rust,
                        "paint",
                    )
                    if not (a == 0.123 and j == 0):
                        self.box(p, u, h(p), 0.064, 0.064, 0.987, rail, "paint")
                    for rise in (0.494, 0.947):
                        rod(
                            self,
                            (p, u, h(p) + rise),
                            (q, u, h(q) + rise),
                            0.032,
                            rail,
                            5,
                        )
                if j % 3 == 1:
                    mid = (p + q) / 2
                    self.box(
                        mid, 1.621, h(mid) - 0.099, 0.472, 0.431, 0.159, INK, "paint"
                    )
            for y in (1.068, 4.971):
                rod(self, (a, y, z + 0.049), (b, y, t + 0.049), 0.038, rust, 5)
        for x, sgn, z in ((0.123, -1, 0.708), (35.284, 1, 0.908)):
            self.box(x, 3.01, -4.04, 0.158, 5.708, z + 4.075, (90, 69, 49), "paint")
            u = x + sgn * -0.476
            for y in (0.49, 5.493):
                self.box(u, y, z - 0.16, 0.421, 0.499, 0.424, CHAR, "paint")
                self.box(u, y, z + 0.242, 0.551, 0.515, 0.101, rust, "paint")
            for y in np.linspace(0.72, 5.23, 16):
                self.box(u, y, z - 0.147, 0.117, 0.065, 0.923, rail, "paint")
            self.box(u, 2.976, z + 0.752, 0.136, 4.636, 0.071, rail, "paint")


def build(m, key):
    site = DryDock(rows()[key], REGISTER[key])
    {"366": site.tram, "416": site.caisson, "516": site.pump}[site.n]()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
