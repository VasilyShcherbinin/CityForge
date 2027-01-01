"""Tankerville Road court and adjacent outbuildings, Woolston."""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_manor import shrub
from city_swiftplots import (
    BRICK,
    DARKGREY,
    FELT,
    FRAME,
    IVORY,
    PALE,
    WHITE,
    WOOD,
)
from city_swiftplots import Plot as Terrace
from old_holyrood import beam
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/tankerville.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


OCHRE = (199, 148, 92)
CREAM = (233, 218, 182)
GATE = (29, 67, 60)
LOBBY = (32, 105, 165)
RAIL = (193, 188, 173)


class Plot(Terrace):
    def slab(self):
        # Local x points south across the lawn. Local y follows the long north
        # wing from the street to the boiler rooms at the inside bend.
        # Split at surveyed corners to avoid near-collinear cap triangles.
        tower = sh.Polygon(self.q[[0, 1, 2, 14, 15]])
        gallery = sh.Polygon(self.q[4:13])
        wing = sh.Polygon(self.q[[2, 3, 4, 12, 13, 14]])
        prism(self, tower, -2.417, 10.913, OCHRE, "brick", roof=FELT)
        prism(self, wing, -2.411, 3.016, (173, 115, 79), "brick", roof=FELT)
        prism(self, wing, 3.016, 8.454, CREAM, "paint", roof=FELT)
        prism(self, gallery, -2.456, 9.917, (177, 112, 77), "brick", roof=FELT)
        for x, y, w, d, z, h in (
            (-1.324, 31.505, 1.11, 45.46, 8.445, 9.42),
            (2.191, 52.478, 5.692, 4.901, 8.444, 10.465),
            (5.077, 61.921, 4.299, 5.413, 9.901, 11.979),
            (46.619, 63.378, 8.53, 8.813, 9.89, 11.449),
        ):
            self.box(x, y, z, w, d, h - z, OCHRE, "brick")
            self.box(x, y, h, w + 0.147, d + 0.154, 0.075, FELT, "paint")
        for i, h in (
            (0, 10.907),
            (1, 10.907),
            (15, 10.907),
            (3, 8.451),
            (4, 9.906),
            (10, 9.906),
            (13, 8.451),
        ):
            w = self.run(i)
            self.box(0, -0.033, h - 0.046, w + 0.038, 0.144, 0.086, DARKGREY, "paint")
            self.angles.pop()

    def casement(self, x, z, w):
        opening(self, x, 0.047, z, w, 1.102, 3, 1, WHITE)
        self.box(x, -0.156, z + 0.882, w * 0.33, 0.068, 0.043, WHITE, "paint")

    def tower(self):
        # Three narrow projecting Juliet guards, each with a separate top
        # rail and closed returns. The glazed doors are taller than the lights.
        for i in range(3):
            z = 3.561 + 2.379 * i
            self.casement(-2.096, z + 0.657, 1.642)
            x = 2.392
            opening(self, x, 0.063, z, 3.064, 2.124, 5, 1, WHITE)
            self.box(x, -0.184, z + 1.845, 3.05, 0.046, 0.063, WHITE, "paint")
            self.box(x, -0.207, z - 0.108, 3.29, 0.483, 0.101, PALE, "stone")
            for level in (z + 0.071, z + 0.706, z + 0.995):
                self.box(x, -0.443, level, 3.216, 0.039, 0.031, RAIL, "paint")
                for s in (-1, 1):
                    self.box(
                        x + s * 1.608, -0.221, level, 0.036, 0.441, 0.032, RAIL, "paint"
                    )
            for t in np.linspace(x - 1.608, x + 1.608, 24):
                self.box(t, -0.441, z, 0.023, 0.026, 1.01, WHITE, "paint")
        self.box(2.479, -0.027, 0.853, 1.465, 0.149, 2.545, (28, 33, 31), "paint")
        for x in np.linspace(1.811, 3.148, 10):
            self.box(x, -0.136, 0.914, 0.042, 0.058, 2.461, GATE, "paint")
        for z in (1.386, 2.264, 3.13):
            self.box(2.476, -0.159, z, 1.417, 0.026, 0.055, GATE, "paint")
        opening(self, -2.129, 0.039, 1.696, 1.107, 1.006, 2, 1, FRAME)
        self.box(-0.568, -0.101, 1.093, 0.11, 0.116, 2.729, WHITE, "paint")
        for x in (-3.716, 4.227):
            self.box(x, -0.079, 0.847, 0.065, 0.072, 9.742, DARKGREY, "paint")
        for x, w in ((3.904, 0.487), (3.416, 0.389)):
            self.box(x, -0.066, 3.461, w, 0.091, 0.164, IVORY, "paint")
        self.run(1)
        for i in range(3):
            self.casement(2.038, 4.122 + 2.374 * i, 1.859)
        self.box(2.019, -0.038, 0.693, 2.64, 0.116, 2.536, LOBBY, "paint")
        opening(self, 2.022, 0.136, 1.627, 2.419, 1.452, 4, 1, LOBBY)
        for x in (1.142, 1.733, 2.331, 2.929):
            self.box(x, -0.143, 0.892, 0.542, 0.048, 0.573, IVORY, "paint")
        self.box(2.339, -0.284, 1.761, 0.061, 0.038, 0.306, WHITE, "paint")
        for z in (3.244, 5.568):
            self.box(-0.051, -0.129, z, 6.96, 0.041, 0.034, DARKGREY, "paint")
        self.box(-3.465, -0.052, 0.916, 0.091, 0.103, 9.632, DARKGREY, "paint")
        self.box(-3.065, -0.081, 3.826, 0.326, 0.127, 0.441, WHITE, "paint")
        self.angles.pop()
        self.yard(4.465, 8.501, 4.398, 6.957, (122, 121, 120))
        for x, y, r, h in (
            (5.081, 1.571, 0.492, 0.762),
            (5.532, 3.259, 0.756, 1.582),
            (4.828, 2.334, 0.351, 0.493),
            (5.78, 0.797, 0.448, 0.685),
        ):
            shrub(self, x, -y, self.surface(x, y) - 0.109, r, h)
        self.fence()

    def fence(self):
        # Keep this short garden rail off the public footway and door path.
        for x in np.arange(-0.413, 6.12, 0.313):
            a = self.surface(x, -0.834)
            loop = [(x - 0.106, -0.834, a - 0.175)]
            loop.extend(
                (x + 0.106 * np.cos(t), -0.834, a + 1.012 + 0.111 * np.sin(t))
                for t in np.linspace(np.pi, 0, 6)
            )
            loop.append((x + 0.106, -0.834, a - 0.175))
            for p, q in pairwise(loop):
                beam(self, p, q, 0.016, GATE, 5)
        for h in (0.176, 0.883):
            pts = [
                (x, -0.81, self.surface(x, -0.81) + h)
                for x in np.linspace(-0.544, 6.02, 14)
            ]
            for p, q in pairwise(pts):
                beam(self, p, q, 0.022, GATE, 6)

    def lawn(self):
        w = self.run(3)
        self.box(0, -0.601, 2.912, w, 1.336, 0.132, FRAME, "paint")
        self.box(0, -1.243, 2.907, w, 0.082, 0.097, WHITE, "paint")
        for i, x in enumerate(np.linspace(-w / 2 + 1.938, w / 2 - 2.218, 13)):
            for z in (4.064, 6.462):
                self.casement(x, z, 2.003 if i % 4 in (0, 1) else 1.672)
            sill = self.surface(6.931, 32.196 + x)
            self.door(x - 1.146, 0.863, 2.808, WHITE, boards=False, z=sill - 0.149)
            opening(self, x + 0.56, 0.077, 1.356, 2.096, 1.28, 3, 1, WHITE)
            self.box(
                x - 1.723,
                -0.51,
                sill - 0.226,
                0.107,
                1.133,
                3.15 - sill,
                BRICK,
                "brick",
            )
            if i % 3 != 1:
                shrub(self, x + 0.559, 1.474, sill - 0.137, 0.566, 0.782 + i % 2 * 0.37)
        self.angles.pop()
        for y in np.linspace(7.93, 54.163, 13):
            self.yard(6.761, 10.17, y - 0.573, y + 0.594)
        w = self.run(4)
        for i, x in enumerate(np.linspace(-w / 2 + 2.593, w / 2 - 2.221, 10)):
            for z in (3.038, 7.69):
                self.casement(x, z, 2.327)
            opening(self, x, 0.073, 5.435, 2.713, 1.524, 3, 1, WHITE)
            sill = self.surface(x + 26.65, 57.128)
            self.door(x - 1.187, 0.909, 2.036, IVORY, boards=False, z=sill - 0.159)
            opening(self, x + 0.516, 0.06, 0.649, 2.016, 1.227, 3, 1, IVORY)
            self.box(x, -1.019, 5.091, 3.54, 0.113, 0.668, LOBBY, "paint")
            self.box(
                x - 1.865,
                -0.504,
                sill - 0.133,
                0.164,
                1.121,
                9.728 - sill,
                OCHRE,
                "brick",
            )
        for z in (4.906, 7.088):
            self.box(0, -0.539, z, w, 1.175, 0.202, WHITE, "paint")
        self.angles.pop()
        for i, n, levels in (
            (7, 2, 4),
            (8, 2, 4),
            (10, 11, 4),
            (11, 2, 4),
            (13, 13, 3),
            (15, 2, 4),
        ):
            w = self.run(i)
            bottom = 1.533 if i == 13 else 1.91 if i == 15 else 0.157
            for x in np.linspace(-w / 2 + w / (2 * n), w / 2 - w / (2 * n), n):
                for j in range(levels):
                    self.casement(x, bottom + 2.413 * j, 1.728)
            self.angles.pop()

    def generate(self):
        if self.style == "court":
            self.slab()
            self.tower()
            self.lawn()
            return
        w = self.width
        h = self.small_mass() - 0.152
        if self.style == "range":
            n = 4 if self.number == "2811" else 2
            for x in np.linspace(-w / 2 + w / (2 * n), w / 2 - w / (2 * n), n):
                self.door(x, w / n - 0.262, h, (109, 119, 122), boards=False)
                for z in np.arange(0.268, h - 0.051, 0.198):
                    self.box(x, -0.161, z, w / n - 0.31, 0.037, 0.019, FRAME, "paint")
            self.yard(-w / 2 + 0.088, w / 2 - 0.114, -1.292, -0.063)
        elif self.style == "timber":
            for x in np.arange(-w / 2 + 0.03, w / 2 - 0.028, 0.131):
                self.box(x, -0.031, -0.287, 0.018, 0.062, h + 0.369, FRAME, "paint")
            self.door(0.94, 1.481, 2.242, WOOD, double=True)
            self.box(0, -0.027, h + 0.041, w + 0.128, 0.183, 0.084, DARKGREY, "paint")
        else:
            self.door(-0.043, 2.592, h, (98, 93, 80), double=True)
            self.box(0, -0.054, h + 0.046, w + 0.182, 0.146, 0.073, DARKGREY, "paint")


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
