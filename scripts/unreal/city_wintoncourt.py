"""West side of Kingsway. Fit the two roof groups separately from the tree crowns.
The Broad Green photograph provides context only. These studies remain provisional.
"""

import json
from functools import cache
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, DARK, FRAME, HEATH, IVORY, REPORT, SLATE, House
from city_westplots import roof
from precinct_north import frame
from special_sites import Site
from west_gate import prism

STUDY = json.loads(Path("studies/city-pass/wintoncourt.json").read_bytes())
KEYS = REPLACE = set(STUDY)
GREY = (145, 143, 136)
SAND = (184, 155, 117)
STOCK = (150, 88, 67)
PAINT = (204, 197, 176)
BLUE = (65, 88, 106)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["extension"] + data["buildings"] if r["id"] in KEYS
    }


def outlines():
    return {k: r["outline"][0] for k, r in rows().items()}


class Lot(House):
    def __init__(self, row, d):
        Site.__init__(self, 0, 0, row["ground"])
        self.frame = FRAME
        ring = np.asarray(row["outline"][0])
        a, b = ring[d["edge"] : d["edge"] + 2]
        self.w = w = frame(self, a, b)
        self.u = (b - a) / w
        self.v = np.array([-self.u[1], self.u[0]])
        self.origin = (a + b) * 0.5
        self.q = (ring - self.origin) @ np.stack([self.u, self.v]).T
        self.shape = sh.Polygon(self.q)
        self.high = d["ridge"] - self.z
        self.pitch = d["pitch"]

    def garage(self, count):
        w = self.w
        h = self.high
        pitch = self.pitch
        b = self.box
        roof(self, self.shape, -1.156, lambda x, y: h + y * pitch, SAND, GREY, "brick")
        b(0, -0.041, h - 0.116, w + 0.136, 0.18, 0.159, SLATE)
        b(0, -0.086, h - 0.077, w + 0.149, 0.21, 0.058, ASH)
        if count == 0:
            b(-1.082, -0.068, -0.62, 1.256, 0.19, 2.939, BLUE, "paint")
            b(1.236, -0.046, 1.168, 1.607, 0.129, 0.582, DARK)
            for i in range(6):
                b(1.236, -0.133, 1.21 + i * 0.088, 1.568, 0.094, 0.039, GREY)
            return
        step = w / count
        for j in range(count):
            x = (j + 0.5 - count * 0.5) * step
            ground = min(self.surface(x, -0.284), h - 2.026)
            colour = [(102, 105, 99), (98, 104, 105), (119, 125, 120), (76, 94, 99)][
                (j + int(w * 3)) % 4
            ]
            b(x, -0.044, ground - 0.208, step - 0.154, 0.149, h - ground + 0.08, DARK)
            b(
                x,
                -0.124,
                ground - 0.07,
                step - 0.25,
                0.075,
                h - ground - 0.142,
                colour,
                "paint",
            )
            for i in range(8):
                b(
                    x + (i - 3.5) * (step - 0.26) / 8,
                    -0.165,
                    ground + 0.022,
                    0.043,
                    0.042,
                    h - ground - 0.242,
                    tuple(c + 16 for c in colour),
                )
            b(x, -0.198, ground + 0.783, 0.184, 0.063, 0.048, DARK)
            b(x, -0.185, ground - 0.06, step - 0.249, 0.047, 0.112, SLATE)
        for x in np.linspace(-w / 2, w / 2, count + 1):
            b(x, -0.066, -0.46, 0.149, 0.227, h + 0.346, PAINT, "paint")
        for sign in (-1, 1):
            self.pole(
                sign * (w * 0.5 - 0.014), -0.183, 0.047, -0.466, h - 0.153, SLATE, 7
            )

    def steep(self):
        prism(
            self,
            self.shape,
            -1.206,
            self.high,
            STOCK,
            "brick",
            0,
            -0.416,
            self.pitch,
            (104, 91, 83),
        )
        for i, (a, b) in enumerate(pairwise(self.q)):
            w = frame(self, a, b)
            if i in [0, 2]:
                if i == 2:
                    self.box(0.117, -0.088, -0.422, 2.423, 0.219, 2.988, BLUE, "paint")
                    self.box(0.117, -0.144, 0.104, 0.093, 0.104, 2.454, IVORY)
                    self.box(0.117, -0.431, 2.569, 2.826, 0.987, 0.155, ASH)
                else:
                    self.light(0.029, 0.088, 1.254, 2.045, 1.97, 3)
                for x in (-3.03, 2.98):
                    self.light(x, 0.07, 1.259, 1.284, 1.906)
                for j in range(7):
                    self.box(0, -0.132, 5.721 + j * 0.088, 1.261, 0.12, 0.059, DARK)
            else:
                for x in np.linspace(-7.581, 7.581, 6):
                    self.light(x, 0.054, 1.377, 1.36, 2.267, 2)
                    self.box(x, -0.145, 3.712, 1.63, 0.218, 0.156, PAINT)
                for x in np.linspace(-9.011, 9.011, 7):
                    self.box(x, -0.055, -0.642, 0.418, 0.278, 5.162, HEATH, "brick")
                z = self.high - abs(a[0] + 0.416) * self.pitch
                self.box(0, -0.073, z - 0.09, w, 0.238, 0.126, SLATE)
            self.angles.pop()

    def corner(self):
        # A short hip on the north and west returns, not a square slab.
        rim = 10.872 - self.z
        prism(self, self.shape, -1.361, rim, HEATH, "brick", roof=None)
        for a, b in pairwise(self.q):

            def ridge(t):
                return np.clip(t[0], -4.081, 4.527), 3.831, self.high

            aa, bb = ridge(a), ridge(b)
            self.poly([(*a, rim), (*b, rim), bb], SLATE, "tile")
            if abs(aa[0] - bb[0]) > 0.02:
                self.poly([(*a, rim), bb, aa], SLATE, "tile")
        for i in [0, 1, 2, 8]:
            a, b = self.q[i : i + 2]
            w = frame(self, a, b)
            count = [5, 3, 4, 0, 0, 0, 0, 0, 2][i]
            for j in range(count):
                x = (j + 0.5 - count * 0.5) * w / count
                if j == 2 and i == 2:
                    self.box(x, -0.047, -0.42, 1.446, 0.154, 2.792, BLUE, "paint")
                    self.box(x, -0.487, 2.375, 2.136, 1.061, 0.183, IVORY)
                    self.light(x, 0.133, 1.076, 0.852, 0.945)
                else:
                    self.light(x, 0.057, 0.976, 1.658, 1.339)
                self.light(x, 0.058, 3.671, 1.409, 1.355)
            self.box(0, -0.084, rim - 0.066, w, 0.221, 0.127, IVORY)
            self.pole(w * 0.5 - 0.161, -0.095, 0.059, -0.369, rim - 0.071, SLATE, 7)
            self.angles.pop()


def build(m, key):
    d = STUDY[key]["design"]
    p = Lot(rows()[key], d)
    if d["bays"] >= 0:
        p.garage(d["bays"])
    elif d["bays"] == -1:
        p.steep()
    else:
        p.corner()
    for role, parts in p.parts.items():
        m.parts[role].extend(parts)


def blockers():
    return []
