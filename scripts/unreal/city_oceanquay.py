"""James Wharf. Shared frame on the west shed. Roof fits use 7 May 2024 ODN."""

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import REPORT
from city_eaststreet import INK, PALE, SLATE, WHITE, Row
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/oceanquay.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


CLAY = (154, 82, 56)
TEAL = (62, 76, 76)

DATUM = 3.27
BLUE = (69, 108, 136)
ROOF = (92, 103, 109)


class Quay(Row):
    def loading(self, x, w, h):
        self.panel(x, 0.048, -2.492, w, h + 2.492, INK)
        self.panel(x, 0.067, -2.483, w - 0.221, h + 2.333, (66, 70, 70))
        for z in np.arange(0.109, h - 0.133, 0.293):
            self.panel(x, 0.091, z, w - 0.311, 0.028, (46, 51, 51))
        for u in (x - w * 0.492, x + w * 0.492):
            self.box(u, -0.152, -2.476, 0.181, 0.305, h + 2.60, INK)
        self.box(x, -0.137, h - 0.033, w + 0.114, 0.341, 0.32, SLATE)

    def shed(self):
        # One source parcel covers the blue inland transverse range.
        # The contiguous revised envelope also restores the river hall
        # and the two distinct heights of lean-to along the wet berth.
        for i, (l, r, top, wall) in enumerate(
            ((1.062, 21.89, 12.768, BLUE), (21.89, 67.252, 17.426, (153, 167, 175)))
        ):
            h = top - DATUM
            prism(
                self,
                sh.box(l, -0.032, r, 19.118),
                -1.617,
                h,
                wall,
                axis=1,
                ridge=9.391,
                rise=0.101,
                roof=BLUE if not i else (196, 195, 181),
            )
            self.box((l + r) / 2, 9.391, h - 0.043, r - l, 0.184, 0.119, SLATE)
            for y in (-0.032, 19.118):
                self.box((l + r) / 2, y, h - 1.086, r - l, 0.194, 0.173, INK)
            for x in (
                np.linspace(l + 1.374, r - 1.374, 12) if i else (4.329, 9.697, 15.21)
            ):
                for side in (-1, 1):
                    coords = []
                    for u, d in (
                        (x - 0.383, 2.551),
                        (x + 0.383, 2.551),
                        (x + 0.383, 6.646),
                        (x - 0.383, 6.646),
                    ):
                        coords.append((u, 9.391 + side * d, h - 0.101 * d + 0.046))
                    self.poly(
                        coords if side == 1 else coords[::-1],
                        (99, 121, 126) if i else (159, 177, 178),
                        "glass",
                    )
            a = max(5.956, l)
            prism(
                self,
                sh.box(a, -11.761, r, -0.032),
                -1.619,
                (12.998 if i else 11.048) - DATUM,
                (112, 127, 134),
                axis=1,
                ridge=0,
                rise=0.129 if i else 0.121,
                roof=ROOF if i else BLUE,
            )
            self.box(
                (a + r) * 0.5, -11.794, 8.068 if i else 6.176, r - a, 0.236, 0.154, INK
            )
            if i:
                self.angles.append((0, 0, -11.761))
                for x in np.linspace(23.1, 66.079, 23):
                    self.box(x, -0.029, -1.065, 0.043, 0.102, 9.176, (79, 98, 106))
                for j in range(12):
                    x = 24.043 + 3.69 * j
                    self.light(x, 4.397, 2.762, 1.872, 0.096, TEAL, 4)
                self.angles.pop()
        # Standing seams continue up the exposed eaves. The two
        # parapet heights differ on each side of the high hall.
        for x in np.linspace(22.017, 67.089, 36):
            self.box(x, 19.142, 8.228, 0.069, 0.086, 4.837, (112, 133, 147))
            self.box(x, -0.054, 9.497, 0.067, 0.103, 3.648, (116, 137, 151))
        for z in (8.823, 11.417, 12.929):
            self.box(44.599, 19.181, z, 45.398, 0.081, 0.089, (123, 145, 160))
        # Marina side. Closed apron doors on this dry dock, clear
        # of the quay edge and original water polygons.
        self.angles.append((math.pi * 0.5, 67.252, 0))
        self.panel(9.451, 0.049, -1.696, 17.719, 12.199, (32, 44, 51))
        for j in range(5):
            x = 2.663 + 3.408 * j
            self.panel(x, 0.067, -1.751, 3.323, 12.226, (49 + 2 * (j % 2), 65, 72))
            for z in (1.331, 3.492, 5.661, 7.83):
                self.panel(x, 0.093, z, 3.219, 0.054, TEAL)
            self.box(x + 1.677, -0.116, -1.606, 0.123, 0.181, 12.124, INK)
        for x in (0.593, 18.425):
            self.box(x, -0.194, -1.814, 0.682, 0.448, 14.875, BLUE)
            self.box(x, -0.431, 2.08, 0.222, 0.171, 0.557, (224, 168, 59))
        self.box(9.484, -0.173, 10.429, 18.425, 0.476, 0.415, INK)
        for x in (3.13, 9.49, 16.117):
            self.box(x, -0.319, 11.661, 0.724, 0.308, 0.265, INK)
            self.box(x, -0.491, 11.694, 0.603, 0.057, 0.153, PALE)
        self.loading(-5.881, 5.53, 5.142)
        self.angles.pop()
        self.angles.append((-math.pi * 0.5, 1.062, 19.118))
        for x in (3.232, 15.671):
            self.loading(x, 4.788, 5.236)
        self.light(9.381, 4.027, 4.566, 1.744, 0.078, TEAL, 5)
        self.angles.pop()

    def aisle(self, left, right, start, end, first=False, last=False, outer=False):
        h = (11.057 if first else 11.684) - DATUM
        rise = 0.151 if first else 0.144
        prism(
            self,
            sh.box(left, start, right, end),
            -2.711,
            h,
            (157, 158, 153),
            axis=1,
            ridge=19.118,
            rise=rise,
            roof=BLUE if first else ROOF,
        )
        if last and not outer:
            # Close the projecting end past the ridge split.
            self.poly(
                [
                    (67.252, start, -2.711),
                    (right, start, -2.711),
                    (right, start, h),
                    (67.252, start, h),
                ],
                (115, 127, 136),
                "paint",
            )
        if not first:
            for x in np.arange(left + 1.182, right - 1, 4.395):
                self.poly(
                    [
                        (x + u, y, h - (y - 19.118) * rise + 0.029)
                        for u, y in (
                            (-0.546, start + 2.042),
                            (0.546, start + 2.042),
                            (0.546, end - 1.843),
                            (-0.546, end - 1.843),
                        )
                    ],
                    (129, 147, 149),
                    "glass",
                )
        if first or outer:
            count = round((right - left) / 1.488)
            for x in np.linspace(left + 0.309, right - 0.309, count):
                self.box(x, end + 0.031, 1.216, 0.031, 0.079, 4.232, (134, 137, 130))
            self.angles.append((math.pi, right, end))
            w = right - left
            self.box(
                w * 0.5,
                -0.098,
                h - (end - 19.118) * rise - 0.183,
                w + 0.177,
                0.244,
                0.225,
                INK,
            )
            for j in range(4 if first else 2):
                x = (j + 0.5) * w / (4 if first else 2)
                self.box(
                    x - w / (8 if first else 4),
                    -0.099,
                    -0.719,
                    0.337,
                    0.278,
                    6.313,
                    CLAY,
                    "brick",
                )
                if j == 1:
                    self.loading(x, 3.759, 3.552)
                else:
                    self.light(x, 0.751, 2.642, 2.722, 0.067, TEAL, 3)
                self.light(x, 3.995, 2.683, 1.314, 0.069, INK, 3)
            self.angles.pop()
        else:
            self.angles.append((math.pi, 43.437, end))
            for x in (1.446, 5.885, 10.321, 14.553):
                self.box(x, -0.104, -0.738, 0.387, 0.271, 7.934, CLAY, "brick")
            self.loading(8.063, 3.823, 4.357)
            for x in (2.963, 4.551, 11.719, 13.173):
                self.light(x, 0.594, 1.178, 4.043, 0.069, INK, 3)
            self.angles.pop()
        if last:
            self.angles.append((math.pi * 0.5, right, start))
            self.loading(4.631, 4.889, 3.852)
            for x in (1.031, 8.059):
                self.box(x, -0.117, -2.411, 0.104, 0.109, 8.097, INK)
                self.box(x, -0.207, 4.364, 0.265, 0.216, 0.173, WHITE)
            self.light(4.511, 4.342, 5.591, 1.443, 0.094, TEAL, 6)
            self.angles.pop()
        if outer and left < 50:
            self.angles.append((-math.pi * 0.5, left, end))
            for x in (1.583, 4.77, 7.76):
                self.light(x, 3.779, 1.682, 1.616, 0.087, TEAL, 3)
                self.light(x, 0.781, 1.796, 1.961, 0.091, TEAL, 3)
            self.angles.pop()


def hardstanding(model, site):
    # Dock-local metres. The first two sheets end short of the v2 waterline.
    # The remaining convex cuts follow the inside edge of the access road.
    # Divide again along the terrain grid diagonals so the finish neither
    # bridges nor sinks into the drive surface at changes of slope.
    from city_marine import paved

    angle, e, n = site.angles[1]
    c, s = math.cos(angle), math.sin(angle)

    def finish(path, tint):
        ring = sh.Polygon(np.array(path) @ np.array([[c, s], [-s, c]]) + [e, n])
        paved(model, ring, tint, 0.042)

    def edge(y):
        return 75.316 - 0.0445 * y

    # The wet dock is shown closed. The apron over the legacy v2 land
    # is a temporary representation, not evidence of a filled wet dock.
    finish(
        [(67.23, -6.877), (edge(-6.877), -6.877), (edge(19.10), 19.10), (67.23, 19.10)],
        (119, 120, 116),
    )
    finish(
        [
            (71.779, 19.10),
            (edge(19.10), 19.10),
            (edge(28.317), 28.317),
            (71.779, 28.317),
        ],
        (141, 139, 133),
    )
    finish(
        [
            (67.011, 28.317),
            (edge(28.317), 28.317),
            (edge(42.142), 42.142),
            (67.011, 42.142),
        ],
        (142, 140, 133),
    )
    finish(
        [(1.05, 28.317), (25.388, 28.317), (25.388, 35.536), (1.05, 33.318)],
        (141, 139, 133),
    )
    finish(
        [(25.388, 28.317), (42.212, 28.317), (42.212, 39.817), (25.388, 35.536)],
        (140, 138, 132),
    )
    finish(
        [(42.212, 28.317), (43.42, 28.317), (43.42, 39.959), (42.212, 39.817)],
        (140, 138, 132),
    )
    finish(
        [(43.42, 37.676), (62.027, 37.676), (62.027, 42.142), (43.42, 39.959)],
        (142, 140, 133),
    )
    finish(
        [(62.027, 37.676), (67.011, 37.676), (67.011, 42.142), (62.027, 42.142)],
        (142, 140, 133),
    )


def build(m, key):
    master = "way/289405997"
    site = Quay(rows()[master], REGISTER[master])
    unit = REGISTER[key]["unit"]
    if unit == "4220":
        site.shed()
        hardstanding(m, site)
    elif unit == "4249":
        site.aisle(1.062, 26.989, 19.118, 28.331, first=True)
    elif unit == "4194":
        site.aisle(26.989, 71.796, 19.118, 28.331, last=True)
    elif unit == "4210":
        site.aisle(43.438, 54.353, 28.331, 37.694, outer=True)
    else:
        site.aisle(54.353, 67.028, 28.331, 37.694, outer=True, last=True)
    for role, parts in site.parts.items():
        m.parts[role].extend(parts)
