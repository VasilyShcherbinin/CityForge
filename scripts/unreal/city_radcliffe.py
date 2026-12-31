"""Radcliffe Road and the bend visible in Peter Facey's Northam survey.
Ground-floor returns remain tied to OSM. Derive individual elevations and
street-level details from the numbered auction view and the road study.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from city_bryanston import ASH, DARK, HEATH, IVORY, REPORT, SLATE, WHITE
from city_northbrook import Northbrook
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/radcliffe.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    return {
        r["id"]: r
        for r in json.loads(REPORT.read_bytes())["extension"]
        if r["id"] in KEYS
    }


class Plot(Northbrook):
    def __init__(self, row, s):
        super().__init__(row, s)
        # Measure across both halves of the stepped facade, not only the
        # nearest single bay. The wedge at 29 is wider at the rear.
        edge = self.q[self.q[:, 1] < 1.71, 0]
        self.w = np.ptp(edge)
        self.x = np.mean([edge.min(), edge.max()])
        if self.kind == "bend":
            self.high = 7.727
            self.pitch = 0.412
            self.peak = 5.337
        if self.kind == "brickrow":
            self.high = 7.907
            self.pitch = 0.429
            self.peak = 5.501
        if self.kind == "end":
            self.high = 5.048
            self.pitch = 0.324
            self.peak = 0.016
        self.eave = self.high - self.pitch * self.peak

    def generate(self):
        if self.kind != "end":
            self.shell()
        x = self.x
        w = self.w
        h = self.hand
        n = self.number
        z = self.base
        if self.kind == "end":
            prism(
                self,
                self.shape,
                -1.547,
                self.high,
                HEATH,
                "brick",
                0,
                self.peak,
                self.pitch,
                SLATE,
            )
            self.box(x - 0.617, -0.128, z - 0.45, 4.647, 0.126, 3.615, ASH, "paint")
            for rise in np.arange(0.115, 3.044, 0.173):
                self.box(x - 0.617, -0.211, z + rise, 4.599, 0.036, 0.025, ASH, "paint")
            self.portal(x + 2.531, False)
            self.box(x, -0.119, 3.226, w, 0.255, 0.182, DARK, "paint")
            return
        door = x + h * (w / 2 - 0.721)
        bay = x - h * 0.739
        if self.kind in ("brickrow", "bend", "infill"):
            # Slender reveal sides and flush casement heads.
            self.box(
                x,
                0.466,
                z - 0.581,
                w - 0.059,
                1.018,
                self.eave - z + 0.526,
                self.wall,
                self.role,
            )
            self.portal(door)
            self.window_bay(bay)
            self.light(bay, 0.137, z + 3.596, 1.348, 1.389, 2)
            self.box(bay, -0.146, z + 5.058, 1.537, 0.166, 0.097, IVORY, "stone")
            self.box(bay, -0.142, z + 3.525, 1.54, 0.245, 0.068, IVORY, "stone")
            # The shallow canopy spans from the arch to the end of the bay.
            self.poly(
                [
                    (x - w / 2, -1.026, z + 2.719),
                    (x + w / 2, -1.026, z + 2.719),
                    (x + w / 2, 0.069, z + 3.281),
                    (x - w / 2, 0.069, z + 3.281),
                ],
                SLATE,
                "tile",
            )
            for a in (-1, 1):
                p = x + w * 0.5 * a
                self.poly(
                    [
                        (p, -1.026, z + 2.719),
                        (p, 0.069, z + 3.281),
                        (p, 0.069, z + 2.719),
                    ],
                    IVORY,
                    "paint",
                )
            self.box(x, -0.94, z + 2.608, w, 0.081, 0.142, WHITE, "paint")
            self.box(
                door + h * 0.586, -0.121, z + 2.022, 0.097, 0.192, 0.603, WHITE, "paint"
            )
            self.poly(
                [
                    (door + h * 0.586, -0.115, z + 2.064),
                    (door + h * 0.586, -0.808, z + 2.652),
                    (door + h * 0.586, -0.661, z + 2.661),
                    (door + h * 0.586, -0.092, z + 2.198),
                ],
                WHITE,
                "paint",
            )
        else:
            self.portal(door)
            self.window_bay(bay)
            if n == "6":
                # The end house has a gabled face above the bay, unlike
                # the hipped cap on its adjoining neighbour.
                ridge = z + 3.308
                edge = z + 2.618
                self.poly(
                    [
                        (bay - 1.416, -0.953, edge),
                        (bay + 1.416, -0.953, edge),
                        (bay, -0.953, ridge),
                    ],
                    IVORY,
                    "paint",
                )
                self.box(bay, -0.54, z + 2.55, 2.833, 0.892, 0.083, SLATE, "tile")
                for sign in (-1, 1):
                    x1 = bay + sign * 1.458
                    self.poly(
                        [
                            (bay, -1.052, ridge + 0.055),
                            (x1, -1.052, edge),
                            (x1, 0.122, edge),
                            (bay, 0.122, ridge + 0.055),
                        ],
                        SLATE,
                        "tile",
                    )
                    self.poly(
                        [
                            (bay, -1.052, ridge - 0.048),
                            (x1, -1.052, edge - 0.1),
                            (x1, -1.052, edge),
                            (bay, -1.052, ridge + 0.055),
                        ],
                        DARK,
                        "paint",
                    )
            if n == "31":
                self.box(x, -0.021, -0.443, w, 0.081, 3.596, WHITE, "paint")
                for p in (-0.406, 0.406):
                    self.trim(bay + p, 3.584, 0.713, 1.448, 1)
            else:
                self.trim(bay, 3.511, 1.406, 1.442, 1)
        if n == "29":
            self.box(
                door, -0.207, z + 0.741, 0.395, 0.072, 0.097, (174, 141, 76), "paint"
            )
            for p in (bay + 0.57, bay + 1.166):
                self.box(
                    p,
                    -2.321,
                    self.surface(p, -2.321) - 0.384,
                    0.267,
                    0.316,
                    0.988,
                    HEATH,
                    "brick",
                )
        self.box(
            x - h * (w / 2 - 0.072),
            -0.112,
            z - 0.513,
            0.091,
            0.136,
            self.eave - z + 0.532,
            DARK,
            "paint",
        )
        g = self.surface(bay, -2.294)
        self.box(bay, -2.314, g - 0.282, w * 0.572, 0.189, 0.934, HEATH, "brick")
        self.box(bay, -2.314, g + 0.639, w * 0.572 + 0.02, 0.22, 0.062, ASH, "stone")
        if n in ("27", "29", "31", "6", "8", "19", "25"):
            p = bay - h * 0.184
            g = self.surface(p, -1.623)
            self.box(p, -1.623, g - 0.193, 0.55, 0.619, 1.121, (56, 79, 51), "paint")
            self.box(p, -1.623, g + 0.921, 0.609, 0.681, 0.072, DARK, "paint")
        if n in ("6", "8", "31", "35", "North"):
            self.flue(x - h * w * 0.394)


def build(m, key):
    b = Plot(surveyed()[key], REGISTER[key])
    b.generate()
    for role, parts in b.parts.items():
        m.parts[role].extend(parts)
