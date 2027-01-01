"""Broad Green east terrace, the three Bryanston ends and the detached sheds.

The terrace backs fall in two stages. Elevations in the register are ODN
metres. House numbers refer to the street photo sources, never to the
order of the OpenStreetMap ways.
"""

import json
import math
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, DARK, FRAME, IVORY, REPORT, SLATE, House
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/greenyard.json").read_bytes())
KEYS = REPLACE = set(STUDY)
BLUE = (139, 186, 210)
CLAY = (148, 112, 81)
OXIDE = (118, 65, 51)
STEEL = (88, 87, 80)
FLAX = (206, 198, 179)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


def outlines():
    return {k: r["outline"][0] for k, r in rows().items()}


class Plot(House):
    def __init__(self, row, detail):
        p = np.asarray(row["outline"][0])
        edge = detail["edge"]
        a, b = p[edge : edge + 2]
        self.origin = (a + b) / 2
        self.width = np.linalg.norm(b - a)
        self.u = (b - a) / self.width
        self.v = np.array([-self.u[1], self.u[0]])
        self.shape = sh.Polygon((p - self.origin) @ np.stack([self.u, self.v]).T)
        Site.__init__(self, *self.origin, row["ground"], math.atan2(*self.u[::-1]))
        self.high = detail["ridge"] - self.z
        self.frame = FRAME
        self.n = detail["number"]

    def porch(self, x, sign, z, panel):
        b = self.box
        b(x, -0.07, z - 0.02, 1.16, 0.19, 2.3, FRAME)
        b(x, -0.17, z, 0.909, 0.072, 1.99, panel, "paint")
        b(x, -0.21, z + 2.055, 0.916, 0.036, 0.171, (75, 96, 110), "glass")
        b(x, -0.218, z + 0.888, 0.308, 0.041, 0.058, STEEL)
        b(x + 0.328 * sign, -0.235, z + 1.08, 0.057, 0.049, 0.095, ASH)
        b(x, -0.663, z + 2.327, 1.546, 1.444, 0.117, IVORY)
        b(x, -0.673, z + 2.43, 1.586, 1.466, 0.081, DARK)
        b(x, -0.239, -0.827, 1.463, 0.539, 0.827 + z, ASH, "stone")
        for i in range(3 if self.n in ("C3613", "C3634") else 2):
            top = z - (i + 1) * 0.164
            b(x, -0.591 - i * 0.211, -0.857, 1.453, 0.214, 0.857 + top, ASH, "stone")

    def home(self, sign):
        b = self.box
        colour = BLUE if sign > 0 else (228, 212, 188)
        left = -0.992 if sign > 0 else -self.width * 0.5
        right = self.width * 0.5
        span = right - left
        mid = (left + right) / 2
        # The north edge of the mapped plot includes part of a low brick screen.
        main = (
            self.shape if sign < 0 else self.shape.intersection(sh.box(left, -1, 7, 16))
        )
        if sign > 0:
            low = self.shape.intersection(sh.box(-8, -1, left, 16))
            prism(self, low, -1.14, 8.022 - self.z, OXIDE, "brick", roof=STEEL)
            b(left - 0.596, -0.078, -0.314, 0.892, 0.156, 2.289, (88, 59, 41), "paint")
            for i in range(6):
                b(
                    left - 0.581,
                    0.042,
                    8.1 + i * 0.127 - self.z,
                    1.171,
                    0.071,
                    0.063,
                    (112, 96, 78),
                    "paint",
                )
        for y0, y1, top in [
            (-1, 7.22, self.high),
            (7.22, 9.15, 11.31 - self.z),
            (9.15, 15, 8.64 - self.z),
        ]:
            prism(
                self,
                main.intersection(sh.box(-8, y0, 8, y1)),
                -1.221,
                top,
                colour,
                "paint",
                roof=SLATE,
            )
        b(mid, -0.048, self.high - 0.056, span, 0.167, 0.087, SLATE)
        z = 5.884 - self.z
        w = min(1.766, 0.43 * span)
        self.light(mid - sign * 0.536, 0.047, z + 0.778, w, 1.201, 3)
        self.light(mid - sign * 0.466, 0.042, z + 3.324, w + 0.204, 1.261, 3)
        for s in (-1, 1):
            self.light(mid + s * span * 0.249, 0.049, z + 5.922, 0.981, 1.106)
        x = right - 0.786 if sign > 0 else left + 0.786
        self.porch(x, sign, z, (63, 54, 49) if sign > 0 else (54, 64, 55))
        width = span - 1.571
        base = x - sign * (0.786 + width / 2)
        material = OXIDE if sign > 0 else FLAX
        b(
            base,
            -1.103,
            -1.012,
            width,
            0.194,
            1.16,
            material,
            "brick" if sign > 0 else "paint",
        )
        b(base, -1.103, 0.144, width + 0.022, 0.237, 0.058, ASH)
        if sign < 0:
            for i in range(19):
                a = i * 2.4
                p = np.array(
                    [base + 0.142 * math.cos(a), -0.596 + 0.124 * math.sin(a), 0.164]
                )
                v = np.array([math.sin(a), -math.cos(a), 0]) * 0.103
                tip = p + (
                    0.526 * math.cos(a),
                    0.282 * math.sin(a),
                    0.991 + 0.33 * math.cos(2 * a),
                )
                self.poly([p - v, p + v, tip], (68, 93 + i % 4 * 5, 53), "paint")
                self.poly([p + v, p - v, tip], (69, 88, 57), "paint")
        # Upper rear windows sit on two different setbacks above the low kitchen.
        for y, h in [(7.22, 5.933), (9.15, 3.33), (13.31, 0.84)]:
            self.angles.append((math.pi, mid + (0.423 if h < 1 else 0), y))
            self.light(0, 0.063, z + h, 1.632, 1.125)
            self.angles.pop()

    def block(self):
        b = self.box
        prism(self, self.shape, -1.314, self.high, CLAY, "brick", roof=SLATE)
        w = self.width
        b(0, -0.057, self.high - 0.07, w, 0.201, 0.084, DARK)
        b(0, -0.056, -1.011, w, 0.139, 1.157, OXIDE, "brick")
        z = 5.956 - self.z
        for side in [-1, 1]:
            self.porch(0.786 * side, side, z, (68, 73, 66))
            xx = side * (w * 0.25 + 0.68)
            self.light(xx, 0.062, z + 0.732, 1.758, 1.22, 3)
            self.light(xx, 0.06, z + 3.268, 2.073, 1.362, 3)
            self.light(xx, 0.056, z + 5.988, 1.565, 1.17, 2)
            for h in [3.44, 5.977]:
                self.light(side * 0.891, 0.043, z + h, 0.797, 1.102, 1)
            if w > 10:
                for h in [0.77, 3.29, 5.98]:
                    self.light(side * 5.475, 0.057, z + h, 1.178, 1.201)
            self.pole(
                side * (w * 0.5 - 0.164),
                -0.097,
                0.046,
                -0.281,
                self.high - 0.07,
                DARK,
                8,
            )
        self.angles.append((math.pi, 0, 8.998))
        for x in np.linspace(-w * 0.38, w * 0.38, 6 if w > 10 else 4):
            for h in [0.766, 3.291, 5.964]:
                self.light(x, 0.112, z + h, 1.413, 1.19)
        self.angles.pop()
        if w < 10:
            self.angles.append((math.pi * 0.5, w * 0.5, 4.49))
            for h in [3.328, 5.941]:
                self.light(0, 0.062, z + h, 1.297, 1.193)
            self.angles.pop()

    def garage(self):
        n = self.n
        b = self.box
        w = self.width
        slope = {"C3951": 0.207, "C3918": 0.178, "C3777": 0.094}.get(n, 0)
        colour = {"C3951": OXIDE, "C3777": FLAX, "C3918": IVORY, "C3723": STEEL}.get(
            n, ASH
        )
        door = {
            "C3951": (44, 102, 55),
            "C3777": (39, 39, 42),
            "C3954": (119, 113, 98),
            "C3918": (117, 105, 94),
        }.get(n, STEEL)
        prism(
            self,
            self.shape,
            -1.735,
            self.high,
            colour,
            "brick" if n == "C3951" else "paint",
            0,
            0 if slope else None,
            slope,
            (106, 77, 57) if n == "C3951" else SLATE,
        )
        eave = self.high - slope * w * 0.5
        count = 3 if n == "C3806" else 1
        width = min(w / count - 0.37, 3.235)
        z = max(-0.376, min(self.surface(0, -0.305) + 0.056, eave - 1.934))
        if n == "C3918":
            z = 0.866
        h = min(self.high - 0.254 - z, 2.179)
        for i in range(count):
            x = w * ((i + 0.5) / count - 0.5)
            b(x, -0.059, z - 0.156, width + 0.191, 0.143, h + 0.239, DARK)
            for j in range(9):
                b(x, -0.139, z + h * j / 9, width, 0.089, h / 9 - 0.012, door, "paint")
            b(x, -0.202, z + 0.716, 0.212, 0.063, 0.047, ASH)
        if slope:
            for s in (-1, 1):
                self.poly(
                    [
                        (0, -0.125, self.high),
                        (s * w * 0.5, -0.125, eave),
                        (s * w * 0.5, -0.125, eave - 0.102),
                        (0, -0.125, self.high - 0.102),
                    ],
                    SLATE,
                    "paint",
                )
        else:
            b(0, -0.056, self.high - 0.113, w + 0.097, 0.213, 0.137, SLATE)
        self.pole(w * 0.5 - 0.06, -0.111, 0.037, -0.412, eave - 0.072, DARK, 7)


def _walls():
    # Only low frontage walls extend past the footprint onto the forecourt.
    for key, spec in STUDY.items():
        d = spec["design"]
        if d["style"] == "home":
            p = Plot(rows()[key], d)
            sign = d["side"]
            for x in np.arange(
                -0.752 if sign > 0 else -0.635, 0.694 if sign > 0 else 2.402, 0.287
            ):
                yield [*(p.origin - p.v * 1.09 + x * p.u), 0.196]


def blockers():
    return list(_walls())


def build(m, key):
    spec = STUDY[key]["design"]
    row = rows()[key]
    if spec["style"] == "house":
        # The old approach points at the nearest footpath, which is behind no. 40.
        p = House({**row, "eye": STUDY[key]["eye"][:2]}, spec)
        p.envelope()
        p.frontage()
    else:
        p = Plot(row, spec)
        if spec["style"] == "home":
            p.home(spec["side"])
        elif spec["style"] == "garage":
            p.garage()
        else:
            p.block()
    for role, parts in p.parts.items():
        m.parts[role].extend(parts)
