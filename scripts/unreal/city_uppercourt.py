"""Northern and southern courts of Upper Bugle Street. Retain earlier covered faces."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from precinct_north import logo

REGISTER = json.loads(Path("studies/city-pass/uppercourt.json").read_bytes())
KEYS = set(REGISTER)
REPLACE = {"way/184120206"}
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


class UpperCourt(Row):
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

    def casement(self, x, z, w=0.856, h=1.344, d=0.14):
        col = (203, 186, 139)
        self.panel(x, d, z - 0.047, w + 0.083, h + 0.091, TEAK, "brick")
        self.panel(x, d + 0.02, z, w, h, col)
        self.panel(
            x,
            d + 0.044,
            z + 0.068,
            w - 0.124,
            h - 0.141,
            self.rng.choice([(84, 93, 97), (102, 111, 109), (133, 127, 109)]),
            "glass",
        )
        self.box(x, -d - 0.043, z - 0.083, w + 0.139, 0.145, 0.076, SAND, "brick")

    def twin(self, x, z, d=0.14):
        for u in (-0.583, 0.583):
            self.casement(x + u, z, d=d)

    def canopy(self, x, w, z, top=False):
        roof = (119, 68, 51)
        if top:
            self.box(x, -0.412, z + 2.557, 3.861, 0.992, 2.632, CLAY, "brick")
            self.twin(x, z + 3.287, 0.931)
            self.roof(x, 3.884, z + 5.175, 1.817, 1.011, 1.372)
        d = 1.31
        self.box(x, -0.101, z - 0.51, w, 0.531, 3.07, (45, 42, 41), "paint")
        for u in (x - w * 0.5 + 0.73, x + w * 0.5 - 0.73):
            self.box(u, -0.337, z, 0.116, 0.238, 2.47, TEAK, "paint")
            for v in (-0.302, 0.302):
                self.panel(u + v, 0.415, z + 0.144, 0.511, 1.091, PALE)
                self.panel(
                    u + v, 0.422, z + 1.317, 0.515, 0.875, (151, 163, 161), "glass"
                )
                self.panel(u + v, 0.446, z + 1.367, 0.021, 0.783, SLATE)
            self.box(u, -0.474, z - 0.117, 1.442, 0.657, 0.18, PALE, "stone")
        for side in (1, -1):
            h = x + side * (w / 2 + 0.098)
            self.box(h, -0.42, z - 0.538, 0.142, 0.873, 3.031, TEAK, "paint")
            self.poly(
                [(h, -d, z + 2.444), (h, 0.018, z + 2.444), (h, 0.018, z + 3.389)][
                    ::side
                ],
                CLAY,
                "brick",
            )
        a, b = x - w * 0.5 - 0.146, x + w * 0.5 + 0.146
        self.poly(
            [
                (a, -d, z + 2.446),
                (b, -d, z + 2.446),
                (b, -0.024, z + 3.402),
                (a, -0.024, z + 3.402),
            ],
            roof,
            "tile",
        )
        for v in np.linspace(0, 1, 8):
            self.box(
                x,
                -d + 1.277 * v,
                z + 2.45 + 0.959 * v,
                w + 0.287,
                0.052,
                0.042,
                (89, 51, 42),
                "tile",
            )
        self.box(x, -d, z + 2.339, w + 0.386, 0.155, 0.133, INK, "paint")

    def roof(self, x, w, z, h, d, reach):
        self.poly(
            [(x - w * 0.5, -d, z), (x + w * 0.5, -d, z), (x, -d, z + h)], CLAY, "brick"
        )
        for side in (-1, 1):
            u = x + side * (w * 0.5 + 0.088)
            self.poly(
                [
                    (u, -d - 0.084, z),
                    (u, reach, z),
                    (x, reach, z + h + 0.084),
                    (x, -d - 0.084, z + h + 0.084),
                ][::side],
                (137, 79, 56),
                "tile",
            )
            self.beam(u, x, z, z + h + 0.049, 0.103, d + 0.127)
        self.box(
            x, 0.5 * (reach - d), z + h, 0.124, reach + d + 0.308, 0.128, TEAK, "tile"
        )

    def cap(self, x, z, w):
        self.box(x, -0.464, z + 5.479, w, 0.976, 2.846, CLAY, "brick")
        self.box(x, -0.452, z + 5.432, w + 0.13, 1.044, 0.133, BROWN, "paint")
        self.twin(x, z + 6.213, 1.006)
        self.roof(x, w, z + 8.294, 1.483, 0.964, 3.095)

    def courses(self, w, z):
        for dz in (2.84, 5.562):
            self.box(w * 0.5, -0.047, z + dz, w, 0.203, 0.077, (104, 55, 41), "brick")
        self.box(w * 0.5, -0.079, z + 8.191, w, 0.281, 0.12, TEAK, "paint")
        for x in (0.11, w - 0.123):
            self.pole(x, -0.13, 0.048, z - 0.454, z + 8.242, BROWN, 8)

    def verge(self, x, z, w, rail=False):
        self.box(x, -0.553, z - 0.856, w, 0.85, 1.035, (165, 95, 69), "brick")
        self.box(x, -0.567, z + 0.169, w - 0.125, 0.764, 0.067, (79, 67, 50), "plain")
        for u in np.linspace(x - w * 0.457, x + w * 0.457, round(w * 3.657)):
            self.box(
                u,
                self.rng.uniform(-0.799, -0.346),
                z + 0.212,
                0.258,
                0.262,
                self.rng.uniform(0.185, 0.611),
                self.rng.choice([(77, 102, 49), (56, 84, 55), (103, 112, 65)]),
                "plain",
            )
        if rail:
            for v in np.linspace(x - w / 2, x + w / 2, 1 + math.ceil(w / 1.659)):
                self.pole(v, -1.095, 0.049, z - 0.272, z + 1.02, INK, 8)
            for zz in (0.367, 0.923):
                self.box(x, -1.093, z + zz, w, 0.036, 0.044, INK, "paint")

    def square(self):
        # The southwest corner of the square forms a two-sided lantern.
        w = self.face(29)
        self.courses(w, 9.13)
        for z in (9.927, 12.641):
            self.twin(2.056, z)
        self.cap(2.072, 9.127, 4.198)
        self.pole(4.156, -0.361, 0.051, 8.936, 17.588, INK, 9)
        self.panel(1.461, 0.198, 11.991, 1.471, 0.234, WHITE)
        logo(self, "UPPER BUGLE ST", 1.461, 0.2, 12.108, 1.412, 0.161, INK, None)
        self.angles.pop()
        w = self.face(28)
        self.courses(w, 9.13)
        self.cap(1.846, 9.13, 3.73)
        for z in (9.927, 12.641):
            self.twin(1.98, z)
        self.angles.pop()
        w = self.face(31)
        z = 9.121
        self.courses(w, z)
        self.canopy(3.678, 6.981, z)
        for x in (1.784, 5.25, 9.722, 13.864):
            self.twin(x, z + 6.263)
        for x in (2.851, 13.816):
            self.twin(x, z + 3.418)
        self.casement(5.825, z + 3.656, 0.675, 0.897)
        self.box(9.51, -0.386, z + 2.501, 3.667, 1.014, 2.861, CLAY, "brick")
        self.roof(9.51, 3.678, z + 5.339, 1.739, 0.932, 1.717)
        self.twin(9.51, z + 3.378, 0.961)
        self.twin(9.51, z + 0.973)
        self.canopy(13.819, 3.069, z)
        self.verge(9.459, z, 3.59)
        self.angles.pop()
        w = self.face(33)
        self.courses(w, 9.082)
        self.cap(1.896, 9.088, 3.971)
        self.twin(1.946, 12.49)
        self.twin(1.946, 9.898)
        self.angles.pop()
        w = self.face(35)
        z = 8.836
        self.courses(w, z)
        for x in (2.079, 5.824, 10.211, 14.724, 18.103):
            self.twin(x, z + 6.202)
            if x != 10.211:
                self.twin(x, z + 3.482)
            if x in (2.079, 14.724, 18.103):
                self.twin(x, z + 0.888)
        self.canopy(7.79, 7.382, z, False)
        self.box(10.211, -0.385, z + 2.807, 3.481, 0.913, 2.508, CLAY, "brick")
        self.roof(10.211, 3.491, z + 5.295, 1.67, 0.859, 1.66)
        self.twin(10.211, z + 3.38, 0.881)
        self.verge(15.807, z, 5.2, True)
        self.angles.pop()

    def ridge(self, a, b, y):
        # Keep the V2 court and its roof at 16.4 ODN. Pitch the street
        # range over it to the long ridge measured at 18.6 m.
        for side in (-1, 1):
            v = y + 3.285 * side
            self.poly(
                [(a, y, 18.653), (b, y, 18.653), (b, v, 16.369), (a, v, 16.369)][
                    ::side
                ],
                (121, 68, 51),
                "tile",
            )
        for x, side in ((a, -1), (b, 1)):
            self.poly(
                [(x, y - 3.285, 16.364), (x, y + 3.285, 16.364), (x, y, 18.653)][
                    ::side
                ],
                CLAY,
                "brick",
            )
        self.box((a + b) / 2, y, 18.611, b - a, 0.159, 0.098, TEAK, "tile")

    def projecting(self, x, z, width, d, full=False):
        top = 16.418 if full else z + 5.127
        self.box(
            x,
            -d * 0.5 + 0.046,
            z - 0.761,
            width,
            d + 0.092,
            top - z + 0.772,
            CLAY,
            "brick",
        )
        self.roof(x, width, top, 1.398 if full else 1.291, d + 0.026, 2.19)
        for dz in (0.823, 3.429, 6.09):
            if dz > 6 and not full:
                continue
            self.twin(x, z + dz, d + 0.031)
        for dz in (2.805, 5.476):
            if dz > 5 and not full:
                continue
            self.box(
                x,
                -d * 0.5,
                z + dz,
                width + 0.032,
                d + 0.073,
                0.086,
                (104, 55, 41),
                "brick",
            )
        for edge in (-1, 1):
            self.pole(
                x + edge * (width / 2 + 0.051),
                -d + 0.028,
                0.044,
                z - 0.178,
                top,
                BROWN,
                8,
            )

    def north(self):
        # The step in the long east face is also the change of ridge.
        self.ridge(-16.691, 0.13, 6.184)
        self.ridge(-0.018, 25.936, 4.701)
        z = 7.746
        for i in (15, 16):
            w = self.face(i)
            self.box(w * 0.5, -0.034, 6.28, w, 0.175, 10.167, CLAY, "brick")
            self.courses(w, z)
            for x in (w * 0.257, w * 0.737):
                self.twin(x, z + 6.15)
            if i == 15:
                self.twin(w * 0.273, z + 3.419)
                self.twin(w * 0.702, z + 3.419)
                self.canopy(w * 0.485, 6.88, z)
            else:
                # Enclose the old pair of offset V2 balconies including
                # the exposed glass at 1.03 m from the wall.
                self.projecting(5.337, z, 4.108, 1.129)
                for x in (1.697, 8.947):
                    self.twin(x, z + 0.845)
                    self.twin(x, z + 3.518)
                self.verge(1.659, z, 3.07, True)
                self.verge(8.921, z, 3.02, True)
            self.angles.pop()
        w = self.face(17)
        self.panel(w * 0.565, 0.119, 10.581, 1.201, 0.264, WHITE)
        self.panel(w * 0.594, 0.12, 10.201, 1.01, 0.211, WHITE)
        self.angles.pop()

        w = self.face(18)
        self.box(w / 2, -0.015, 6.597, w, 0.177, 9.873, CLAY, "brick")
        self.courses(w, z)
        self.projecting(1.765, z, 3.562, 0.621, True)
        self.verge(1.804, z, 3.513, True)
        self.panel(0.557, 0.675, 10.41, 1.045, 0.227, WHITE)
        self.panel(0.504, 0.681, 10.106, 0.935, 0.181, WHITE)
        for x in (5.406, 8.926, 12.654, 16.416, 20.062, 23.845, 27.888):
            if x not in (8.926, 16.416):
                self.twin(x, z + 6.141)
            else:
                for u in (-0.745, 0.745):
                    self.casement(x + u, z + 6.398, 0.713, 1.14)
            if x in (8.926, 16.416):
                self.projecting(x, z, 3.571, 0.733)
                self.verge(x, z, 3.472)
            else:
                self.twin(x, z + 3.429)
                if x in (5.406, 12.654, 20.062):
                    self.canopy(x, 3.059, z)
                else:
                    self.twin(x, z + 0.897)
                    self.verge(x, z, 3.325, True)
        self.angles.pop()


def retain(m, key):
    """Retire only the five superseded core_square street details."""
    import core_square as sq
    from union_castle import Geometry

    old = Geometry()
    sq.build(old, key)
    details = Geometry()
    p = sq.footprints()[key]
    for i, z, n, gable in [
        (28, 9.13, 3, True),
        (31, 9.134, 5, True),
        (35, 9.013, 6, True),
        (29, 9.204, 2, False),
        (33, 9.213, 2, False),
    ]:
        sq.terrace(details, p[i], p[i + 1], z, n, gable)
    from collections import Counter

    for role, faces in old.parts.items():
        drop = Counter(face.tobytes() for face, _ in details.parts[role])
        for tri, col in faces:
            sig = tri.tobytes()
            if drop[sig]:
                drop[sig] -= 1
            else:
                m.parts[role].append((tri, col))
        if sum(drop.values()):
            raise ValueError("Review the Upper Bugle Street source terrace alignment")


def build(m, key):
    site = UpperCourt(rows()[key], REGISTER[key])
    site.z = 0
    if key in REPLACE:
        retain(m, key)
        site.square()
    else:
        site.north()
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
