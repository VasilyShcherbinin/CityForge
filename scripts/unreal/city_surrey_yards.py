"""Open courts along Surrey Road. All gate and fence coordinates are ENU metres."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from city_stmary import DARK
from city_stmary import Plot as Terrace

REGISTER = json.loads(Path("studies/city-pass/surrey_yards.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


GATE = ((818.445, -193.167), (820.465, -188.942))
FENCE = ((790.385, -175.045), (793.484, -176.389))
TIMBER = (134, 109, 77)
GREY = (121, 123, 121)
GREEN = (125, 145, 102)


class Plot(Terrace):
    def patch(self, x0, x1, y0, y1, col, role="stone", lift=0.052):
        def slices(a, b):
            return pairwise(np.linspace(a, b, 2 + int((b - a) / 0.647)))

        for a, b in slices(x0, x1):
            for p, q in slices(y0, y1):
                self.poly(
                    [
                        (i, j, self.surface(i, j) + lift)
                        for i, j in ((a, p), (b, p), (b, q), (a, q))
                    ],
                    col,
                    role,
                )

    def segment(self, pts):
        # Project the same segment used by the game collision mesh.
        f = np.asarray(pts) - self.origin
        left, right = f @ self.u
        return left, right, float((f @ self.v).mean())

    def gates(self):
        left, right, y = self.segment(GATE)
        mid = (left + right) * 0.5
        self.patch(left - 0.072, right + 0.065, 0.062, 4.56, (137, 133, 124))
        for x in (left, mid, right):
            self.box(x, y, -0.355, 0.157, 0.165, 2.495, GREY, "stone")
        for x in ((left + mid) * 0.5, (mid + right) * 0.5):
            span = (right - left) * 0.5 - 0.158
            self.box(x, y, 0.031, span, 0.074, 2.003, (205, 205, 201), "paint")
            for z in np.arange(0.097, 2.026, 0.091):
                self.box(x, y - 0.044, z, span, 0.022, 0.016, (168, 167, 163), "paint")
            self.box(x, y - 0.093, 0.61, 0.086, 0.083, 0.046, DARK, "paint")
        self.box(
            (mid + right) / 2,
            y - 0.075,
            1.287,
            0.196,
            0.028,
            0.115,
            (168, 53, 47),
            "paint",
        )

    def patio(self):
        left, right, y = self.segment(FENCE)
        self.patch(-1.715, 1.714, 0.004, 2.213, (151, 144, 126))
        for x in np.linspace(-1.629, -0.654, 8):
            self.patch(x - 0.066, x + 0.066, 0.01, 2.031, TIMBER, "paint", 0.086)
        self.box(0, y, -0.372, right - left, 0.116, 1.823, GREEN, "paint")
        for x in np.linspace(left, right, 4):
            self.box(x, y - 0.039, -0.452, 0.081, 0.121, 2.033, TIMBER, "paint")
        for z in (0.089, 1.284):
            self.box(0, y - 0.074, z, right - left, 0.077, 0.075, TIMBER, "paint")
        self.box(-0.424, y - 0.232, 0.053, 0.871, 0.305, 0.252, (124, 72, 52), "brick")
        self.box(-0.424, y - 0.231, 0.291, 0.804, 0.267, 0.104, (57, 87, 48), "plain")

    def deck(self):
        self.patch(-2.255, 2.259, 0.008, 2.706, (93, 103, 66))
        for j, x in enumerate(np.linspace(-2.188, 2.182, 30)):
            self.patch(
                x - 0.071,
                x + 0.071,
                0.009,
                1.897,
                (130 + j % 3 * 4, 108 + j % 4, 79),
                "paint",
                0.081,
            )
        self.patch(-2.26, 2.254, 1.893, 1.972, TIMBER, "paint", 0.083)

    def generate(self):
        if self.style == "gate":
            self.gates()
        elif self.style == "patio":
            self.patio()
        else:
            self.deck()


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
