"""Old Northam Road from the restored brick gallery row to Hidden Wardrobe.

Use each original OSM edge and ground datum. Rear cuts and ridge sections
describe the observed EA profiles. Front fittings follow dated photographs
where attributable. The register distinguishes the inferred continuations.
"""

import json
from functools import lru_cache
from itertools import pairwise
from math import atan2, cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import ASH, CHARCOAL, CLAY, DARK, FRAME, HEATH, IVORY, SLATE, WHITE
from city_victoria_shops import GOLD, IRON, PALETTE
from city_victoria_shops import Plot as Shop
from old_landmarks import tube
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

STUDY = Path("studies/city-pass/northam.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)
BUFF = (189, 153, 102)
BLACK = PALETTE["black"]
NAVY = PALETTE["navy"]
RED = PALETTE["scarlet"]


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Shop):
    def mass(self):
        front = self.shape
        if self.style == "endpair":
            # Discontinuous roof. A low wing occupies the western side.
            west = sh.box(-8, -1, -0.323, 10)
            self.body(front.intersection(west), 3.488)
            front = front.difference(west)
        if self.cut:
            forecourt = sh.box(-32, -2, 32, self.cut)
            front = self.shape.intersection(forecourt)
            self.body(self.shape.difference(forecourt), self.back)
        prism(
            self,
            front,
            -2.117,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak if self.pitch else None,
            self.pitch,
            SLATE,
        )
        if self.number in (
            "17831",
            "17832",
            "17844",
            "17851",
            "17837",
            "17841",
            "17857",
            "17868",
            "18672",
            "18676",
            "18698",
            "18700",
            "18673",
        ):
            x = self.width * 0.402
            self.box(
                x, self.peak, self.high - 0.391, 0.63, 0.944, 1.295, HEATH, "brick"
            )
            self.box(x, self.peak, self.high + 0.797, 0.724, 1.037, 0.176, ASH, "stone")
            for d in (-0.325, 0, 0.325):
                tube(
                    self,
                    x,
                    self.peak + d,
                    [
                        (self.high + 0.948, 0.124),
                        (self.high + 1.384, 0.094),
                        (self.high + 1.458, 0.126),
                    ],
                    CLAY,
                    8,
                )

    def rail(self, x, d, z, w, h):
        for p in np.linspace(x - w / 2, x + w / 2, round(w / 0.157) + 1):
            self.box(p, -d, z, 0.032, 0.031, h + 0.095, BLACK, "paint")
        for rise in (0.147, h):
            self.box(x, -d, z + rise, w + 0.048, 0.063, 0.044, BLACK, "paint")

    def sash(self, x, z, w, h, c=FRAME, panes=1, rows=2):
        opening(self, x, 0.094, z, w, h, panes, rows, c)
        self.box(
            x,
            -0.142,
            z + h + 0.058,
            w + 0.341,
            0.271,
            0.112,
            IVORY if c == FRAME else BUFF,
            "ashlar",
        )

    def door_leaf(self, x, z, c, glass=False):
        self.box(x, -0.073, z - 0.062, 1.032, 0.168, 2.016, c, "paint")
        if glass:
            opening(self, x, 0.176, z + 0.426, 0.726, 1.306, 1, 1, c)
        else:
            for dx in (-0.217, 0.217):
                for rise in (0.163, 1.003):
                    self.box(x + dx, -0.167, z + rise, 0.313, 0.044, 0.728, c, "paint")
        self.box(x + 0.328, -0.239, z + 0.907, 0.071, 0.115, 0.142, GOLD, "paint")

    def victorian(self):
        w = self.width
        n = self.number
        z = self.base
        s = self.style
        h = self.eave
        house = s in ("house", "bayhouse")
        entry = self.hand * (w * 0.5 - 0.81)
        centre = -self.hand * 0.664
        pale = BUFF if self.role == "brick" else IVORY
        self.base = z + (0.597 if house else 0.827)
        self.arch(entry, 0, pale)
        self.door_leaf(
            entry,
            self.base,
            self.sign if s == "end" else WHITE if n == "17835" else BLACK,
        )
        for i in range(4):
            y = -0.304 - i * 0.234
            foot = self.surface(entry, y) - 0.116
            self.box(
                entry, y, foot, 1.319, 0.267, self.base - i * 0.198 - foot, ASH, "stone"
            )
        if s in ("bow", "bayhouse"):
            self.box(0, -0.042, -0.79, w, 0.119, self.base + 0.706, IVORY, "paint")
            wid = w - 2.037
            self.box(
                centre, -0.297, self.base + 0.104, wid, 0.627, 2.439, self.sign, "paint"
            )
            opening(
                self,
                centre,
                0.629,
                self.base + 0.287,
                wid - 0.215,
                2.034,
                2,
                1,
                self.sign,
            )
            self.box(
                centre,
                -0.328,
                self.base + 2.389,
                wid + 0.24,
                0.783,
                0.269,
                self.sign,
                "paint",
            )
            self.box(
                centre,
                -0.367,
                self.base + 0.147,
                wid + 0.205,
                0.827,
                0.096,
                BLACK,
                "paint",
            )
            if self.label != "-":
                logo(
                    self,
                    self.label,
                    centre,
                    0.739,
                    self.base + 2.526,
                    wid * 0.611,
                    0.184,
                    WHITE,
                    None,
                )
            if n == "17831":
                self.box(
                    entry,
                    -0.566,
                    self.base + 2.912,
                    0.065,
                    1.158,
                    0.064,
                    BLACK,
                    "paint",
                )
                self.box(
                    entry,
                    -0.817,
                    self.base + 2.432,
                    0.102,
                    0.684,
                    0.519,
                    BLACK,
                    "paint",
                )
                for direction in (-1, 1):
                    self.angles.append((direction * pi / 2, entry, -0.817))
                    logo(
                        self,
                        "HA HA",
                        0,
                        0.056,
                        self.base + 2.689,
                        0.633,
                        0.163,
                        IVORY,
                        None,
                    )
                    self.angles.pop()
            self.box(centre, -0.173, z - 0.165, 1.279, 0.135, 0.793, CHARCOAL)
        else:
            self.sash(
                centre,
                self.base + 0.445,
                1.419,
                1.776,
                DARK if s == "end" else FRAME,
                3,
                4,
            )
            self.box(centre, -0.039, z - 0.158, 1.174, 0.13, 0.716, SLATE)
        self.sash(
            centre,
            h - 2.491,
            1.357,
            1.733,
            DARK if s == "end" else FRAME,
            3 if s == "end" else 1,
            4 if s == "end" else 2,
        )
        if not house:
            self.rail(centre, 1.206, z - 0.297, w - 1.734, 1.037)
            if n == "17847":
                self.angles.append((-pi / 2, -w / 2, 8.559))
                self.sash(2.31, h - 2.495, 1.451, 1.725, DARK, 3, 4)
                self.sash(2.31, self.base + 0.445, 1.424, 1.764, DARK, 3, 4)
                self.angles.pop()
        self.base = z

    def trim(self):
        w = self.width
        h = self.eave
        self.box(0, -0.085, h - 0.038, w, 0.238, 0.108, DARK, "paint")
        self.box(0, -0.039, h - 0.213, w, 0.171, 0.142, self.wall, self.role)
        if self.role == "brick":
            for x in np.arange(-w * 0.5 + 0.127, w * 0.5 - 0.083, 0.195):
                self.box(x, -0.129, h - 0.29, 0.109, 0.115, 0.127, BUFF, "brick")
            x = w * 0.5 - 0.095
            self.box(
                x,
                -0.073,
                self.base - 0.387,
                0.148,
                0.144,
                h - self.base + 0.157,
                BUFF,
                "brick",
            )
        self.box(
            0.5 * w - 0.235,
            -0.156,
            self.base - 0.5,
            0.082,
            0.105,
            h - self.base + 0.449,
            CHARCOAL,
            "paint",
        )

    def mall(self):
        n, s, w = self.number, self.style, self.width
        b = self.base
        c = self.sign
        cap = b + (
            4.335
            if s in ("desk", "cobwebs")
            else 3.832
            if s in ("hidden", "late")
            else 3.431
        )
        if s == "arch":
            self.arch(0, 0, DARK)
            self.door_leaf(0, b, BLACK)
            for a in (-1, 1):
                self.door_leaf(a * 1.307, b, BLACK, True)
                opening(self, a * 2.791, 0.121, b + 0.623, 1.953, 2.074, 1, 1, BLACK)
        else:
            if s == "cobwebs":
                bg = IVORY
                fg = NAVY
            else:
                bg = c
                fg = (
                    GOLD
                    if s in ("hidden", "desk")
                    else CHARCOAL
                    if c in (WHITE, IVORY)
                    else WHITE
                )
            self.box(0, -0.241, cap - 0.626, w - 0.094, 0.562, 0.625, bg, "paint")
            self.box(0, -0.284, cap - 0.067, w, 0.654, 0.092, c, "paint")
            if self.label != "-":
                logo(
                    self,
                    self.label,
                    0,
                    0.542,
                    cap - 0.311,
                    w * (0.839 if n == "17873" else 0.669),
                    0.401,
                    fg,
                    None,
                )
            for a in (-1, 1):
                x = a * (w * 0.5 - 0.159)
                self.box(
                    x, -0.188, b - 0.503, 0.263, 0.468, cap - b + 0.535, c, "paint"
                )
                self.box(x, -0.258, cap - 0.786, 0.342, 0.751, 0.661, c, "paint")
                self.box(x, -0.284, cap - 0.18, 0.418, 0.842, 0.164, c, "paint")
            entry = self.hand * (w / 2 - 0.946)
            if n == "18693":
                for x in (-0.236, 0.236):
                    self.box(x, -0.134, b - 0.263, 0.491, 0.295, 2.316, c, "paint")
                    opening(self, x, 0.304, b + 0.908, 0.291, 0.958, 1, 1, c)
            else:
                self.door_leaf(entry, b, c, True)
            self.box(
                entry, -0.051, b + 1.938, 1.19, 0.135, cap - b - 2.544, DARK, "glass"
            )
            if s == "cobwebs":
                self.rail(entry, 0.487, b, 1.016, 2.393)
                logo(self, "78", entry, 0.539, b + 1.419, 0.449, 0.183, IVORY, BLACK)
            if s == "hidden":
                self.box(0, -0.692, b - 0.162, 1.408, 1.444, 0.184, CLAY, "tile")
            windows = (
                [(0, w - 0.783)]
                if s == "blind"
                else [(-self.hand * 0.646, w - 2.048)]
                if self.hand
                else [(a * (w * 0.25 + 0.227), w * 0.5 - 1.049) for a in (-1, 1)]
            )
            for x, span in windows:
                sill = b + (0.706 if s in ("desk", "cobwebs") else 0.461)
                depth = 0.557 if s == "hidden" else 0.326
                self.box(
                    x,
                    -depth * 0.5,
                    b - 0.643,
                    span + 0.169,
                    depth,
                    cap - b + 0.049,
                    c,
                    "paint",
                )
                if s in ("cobwebs", "desk"):
                    self.box(
                        x, -0.218, b - 0.391, span + 0.196, 0.344, 1.059, HEATH, "brick"
                    )
                if s == "hidden":
                    for a in (-1, 1):
                        self.box(
                            x + a * (span * 0.5 - 0.138),
                            -0.641,
                            sill,
                            0.174,
                            0.249,
                            cap - sill - 0.764,
                            IVORY,
                            "paint",
                        )
                    self.box(
                        x, -0.633, sill - 0.042, span, 0.318, 0.191, IVORY, "paint"
                    )
                if s != "blind":
                    opening(
                        self,
                        x,
                        depth + 0.061,
                        sill,
                        span,
                        cap - sill - 0.748,
                        3
                        if s in ("cobwebs", "wide")
                        else 6
                        if s == "desk"
                        else 2
                        if span > 2.132 and s != "hidden"
                        else 1,
                        2 if s == "cobwebs" else 1,
                        HEATH if s == "cobwebs" else FRAME if s == "desk" else c,
                    )
                    if s != "hidden":
                        self.box(
                            x,
                            -depth - 0.205,
                            cap - 1.154,
                            span,
                            0.063,
                            0.077,
                            c,
                            "paint",
                        )
                    else:
                        for a in (-1, 1):
                            self.box(
                                x + a * (span * 0.5 - 0.116),
                                -0.819,
                                sill,
                                0.213,
                                0.084,
                                cap - sill - 0.756,
                                IVORY,
                                "paint",
                            )
                        self.box(x, -0.802, sill, span, 0.137, 0.186, IVORY, "paint")
                    if n in ("17870", "17872", "17873", "18673"):
                        for u in np.linspace(x - span * 0.5, x + span * 0.5, 10):
                            self.box(
                                u,
                                -depth - 0.207,
                                cap - 1.143,
                                0.031,
                                0.036,
                                0.442,
                                FRAME,
                                "paint",
                            )
        self.upper_windows(cap)

    def upper_windows(self, cap):
        w = self.width
        s = self.style
        n = self.number
        levels = 2 if s in ("late", "hidden") else 1
        rise = (self.eave - cap - 0.172) / levels
        for level in range(levels):
            for i in range(self.count):
                x = (i + 0.5 - self.count / 2) * w / self.count
                wide = s == "wide"
                span = w * 0.606 if wide else 1.409 if self.count == 1 else 1.231
                height = 1.326 if wide else min(rise - 0.8, 1.846)
                z = cap + rise * level + (rise - height) * 0.5
                if s == "cobwebs":
                    z = cap + 0.16
                    self.sash(x, z, 1.489, 2.334, NAVY, 2)
                    self.box(x, -0.372, z - 0.122, 2.317, 0.85, 0.153, CHARCOAL)
                    self.rail(x, 0.794, z, 2.176, 0.798)
                    self.box(x, -0.195, z + 2.494, 2.252, 0.411, 0.26, NAVY, "paint")
                else:
                    self.sash(
                        x,
                        z,
                        span,
                        height,
                        DARK if n in ("18693", "18672", "17860") else FRAME,
                        3 if wide else 2 if n in ("17869", "18675") else 1,
                        1 if wide else 2,
                    )

    def arcade(self):
        b = self.base
        for x in (-2.86, 2.86):
            opening(self, x, 0.058, b + 0.49, 2.268, 1.824, 3, 2, BLACK)
            self.box(x, -0.115, b + 2.393, 2.576, 0.218, 0.197, BUFF, "brick")
        opening(self, 0, 0.086, b + 0.021, 1.623, 2.316, 2, 1, BLACK)
        self.box(0, -0.115, b + 2.403, 2.014, 0.218, 0.194, BUFF, "brick")
        for x in (-4.312, -1.294, 1.294, 4.312):
            self.box(x, -0.122, b - 0.657, 0.123, 0.228, 3.411, BLACK, "paint")
        self.box(
            0, -0.137, self.high - 0.355, self.width, 0.336, 0.467, CHARCOAL, "paint"
        )
        logo(self, self.label, 0, 0.316, self.high - 0.126, 5.159, 0.329, IVORY, None)

        # Open timber sculpture on a circular base above the gallery roof.
        def bar(a, b):
            t = np.asarray(b) - a
            u = np.cross(t, [0, 0, 1])
            v = np.cross(t, u)
            u *= 0.046 / np.linalg.norm(u)
            v *= 0.046 / np.linalg.norm(v)
            p = [u + v, v - u, -u - v, u - v]
            for i in range(4):
                self.poly(
                    [a + p[i - 1], a + p[i], b + p[i], b + p[i - 1]], BUFF, "paint"
                )

        prev = []
        for j in range(4):
            r = 2.149 * cos(j * 0.421)
            ring = [
                np.array(
                    [
                        r * cos(a + j * pi / 10),
                        2.825 + r * sin(a + j * pi / 10),
                        self.high + 2.149 * sin(j * 0.421) - 0.044,
                    ]
                )
                for a in np.arange(10) * pi / 5
            ]
            for i, p in enumerate(ring):
                bar(p, ring[i - 1])
                if prev:
                    bar(prev[i], p)
                    bar(prev[(i + 1) % 10], p)
            prev = ring
        for p in prev:
            bar(p, np.array([0.0, 2.825, self.high + 2.145]))
        # Seats to the side of the gallery doors.
        g = self.surface(2.763, -1.513)
        for i in range(4):
            self.box(
                2.763,
                -1.325 - i * 0.132,
                g + 0.438,
                1.761,
                0.113,
                0.092,
                HEATH,
                "paint",
            )
        for x in (2.05, 3.474):
            self.box(x, -1.52, g - 0.214, 0.119, 0.526, 0.674, IRON, "paint")

    def waypoint(self):
        # Measured shop group, side doors and centre steps. SCC 25/00754/FUL.
        b = self.base
        w = self.width
        c = (30, 80, 66)
        z = b + 0.278
        h = self.eave
        for side in (-1, 1):
            x = side * w / 3
            self.box(x, -0.048, b - 0.527, w / 3, 0.136, h - b + 0.516, IVORY, "paint")
            self.door_leaf(x + side * 1.473, z, c)
            self.box(
                x + side * 1.473, -0.183, z + 1.465, 0.591, 0.026, 0.057, FRAME, "paint"
            )
            for d in (-1.458, 0, 1.458):
                self.sash(x + d, b + 3.556, 0.968, 1.509, FRAME)
                if d * side < 1:
                    self.sash(x + d, z + 0.441, 0.952, 1.507, FRAME)
            for j in range(2):
                self.box(
                    x + side * 1.473,
                    -0.453 + 0.146 * j,
                    b - 0.281,
                    1.234,
                    0.888 - 0.292 * j,
                    0.379 + 0.173 * j,
                    ASH,
                    "stone",
                )
            self.rail(x - side * 0.614, 1.195, b - 0.12, 3.043, 1.032)
            self.box(
                side * 1.869, -0.995, b - 0.462, 0.827, 1.964, 1.497, HEATH, "brick"
            )
            self.box(side * 1.869, -0.995, b + 1.025, 0.903, 2.029, 0.116, ASH, "stone")
            self.box(
                side * 2.048,
                -0.304,
                z + 0.115,
                0.393,
                0.651,
                h - z + 0.121,
                HEATH,
                "brick",
            )
        self.box(0, -0.097, b - 0.723, 4.628, 0.203, h - b + 0.793, HEATH, "brick")
        for d in (-1, 1):
            self.door_leaf(d * 0.554, z, c, True)
            self.paneled_sidelight(d * 1.361, z)
            self.sash(d * 1.305, b + 3.617, 0.568, 1.638, FRAME)
        self.sash(0, b + 3.628, 1.021, 1.634, FRAME)
        for i in range(15):
            a = i * pi / 15
            self.poly(
                [
                    (r * cos(t), -0.336, b + 5.234 + r * sin(t))
                    for t, r in [
                        (a, 0.59),
                        (a, 0.756),
                        (a + pi / 15, 0.756),
                        (a + pi / 15, 0.59),
                    ]
                ],
                BUFF,
                "brick",
            )
        for a in (-1, 1):
            self.poly(
                [(0, -0.205, h + 1.247), (a * 2.291, -0.205, h), (0, -0.205, h - 0.41)],
                HEATH,
                "brick",
            )
            self.poly(
                [
                    (0, -0.251, h + 1.27),
                    (a * 2.388, -0.251, h + 0.015),
                    (a * 2.388, -0.251, h - 0.094),
                    (0, -0.251, h + 1.16),
                ],
                ASH,
                "stone",
            )
        for j in range(3):
            self.box(
                0,
                -0.854 + j * 0.136,
                b - 0.378,
                2.894,
                1.713 - j * 0.272,
                0.373 + j * 0.143,
                ASH,
                "stone",
            )
        self.box(-2.077, -0.367, b + 2.667, 8.903, 0.756, 0.656, c, "paint")
        logo(self, "THE WAYPOINT", -4.837, 0.776, b + 2.969, 2.867, 0.274, IVORY, None)
        for x in (-0.828, 2.737):
            self.box(x, -2.195, b - 0.291, 0.585, 0.632, 1.114, c, "paint")
            self.box(x, -2.195, b + 0.812, 0.653, 0.709, 0.087, BLACK, "paint")

    def paneled_sidelight(self, x, z):
        opening(self, x, 0.211, z + 0.111, 0.414, 2.096, 1, 1, (30, 80, 66))

    def corner(self):
        a, b = self.q[5:7]
        delta = b - a
        self.angles.append((atan2(delta[1], delta[0]), *((a + b) / 2)))
        self.box(
            0,
            -0.104,
            self.base - 0.476,
            np.linalg.norm(delta),
            0.253,
            3.62,
            BLACK,
            "paint",
        )
        self.box(
            0,
            -0.201,
            self.base + 2.874,
            np.linalg.norm(delta) + 0.362,
            0.528,
            0.579,
            BLACK,
            "paint",
        )
        logo(self, "SIX DIALS", 0, 0.474, self.base + 3.136, 1.623, 0.275, IVORY, None)
        z = self.base
        self.base = self.eave - 3.386
        self.arch(0, 0, BUFF)
        self.box(0, -0.095, self.eave - 2.836, 0.951, 0.179, 1.391, CHARCOAL, "glass")
        self.base = z
        self.angles.pop()

    def street(self):
        n = self.number
        if n in ("17847", "17860", "17844", "18674"):
            x = -1.78 if n in ("17847", "17860") else 1.739
            y = -1.627
            g = self.surface(x, y)
            tube(
                self,
                x,
                y,
                [
                    (g - 0.213, 0.138),
                    (g + 0.061, 0.132),
                    (g + 0.174, 0.093),
                    (g + 0.723, 0.057),
                    (g + 0.761, 0.111),
                    (g + 0.844, 0.087),
                    (g + 0.905, 0.024),
                ],
                BLACK,
            )
        if n in ("17857", "18693", "17832", "17841"):
            x = self.width * 0.487
            y = -1.762
            g = self.surface(x, y)
            tube(
                self,
                x,
                y,
                [
                    (g - 0.23, 0.126),
                    (g + 0.312, 0.152),
                    (g + 0.842, 0.092),
                    (g + 3.471, 0.054),
                    (g + 3.54, 0.142),
                ],
                BLACK,
            )
            tube(self, x, y, [(g + 3.54, 0.135), (g + 3.923, 0.246)], IVORY, 6)
            tube(
                self,
                x,
                y,
                [(g + 3.91, 0.322), (g + 4.11, 0.051), (g + 4.213, 0.031)],
                BLACK,
                6,
            )
        if n == "18689":
            # Use mapped position of post box node 11100241282.
            delta = np.array([-417.1, 1316.0]) - self.origin
            x, y = delta @ self.u, delta @ self.v
            g = self.surface(x, y)
            for dx in (1.215, 1.982):
                self.box(x + dx, y, g - 0.178, 0.052, 0.059, 0.961, BLACK, "paint")
            self.box(x + 1.599, y, g + 0.762, 0.823, 0.067, 0.051, BLACK, "paint")
            tube(self, x, y, [(g - 0.346, 0.267), (g + 0.319, 0.267)], BLACK, 20)
            tube(
                self,
                x,
                y,
                [
                    (g + 0.303, 0.264),
                    (g + 1.322, 0.263),
                    (g + 1.359, 0.318),
                    (g + 1.447, 0.311),
                    (g + 1.502, 0.119),
                ],
                RED,
                20,
            )
            self.box(x, y - 0.256, g + 1.117, 0.337, 0.036, 0.073, BLACK)
            self.box(x, y - 0.254, g + 0.688, 0.182, 0.041, 0.239, IVORY)

    def auction_row(self):
        n = self.number
        b = self.base
        w = self.width
        cap = self.eave
        if n in ("18680", "18683"):
            left = n == "18680"
            blue = (51, 100, 158)
            # The terrain rises towards the corner. Set the shared sign
            # in absolute levels so neither the fascia nor text steps.
            z = 9.318 - self.z
            opening(self, 0, 0.141, cap - 2.09, 1.139, 1.71, 1, 2, WHITE)
            self.box(0, -0.295, z, w + 0.015, 0.621, 0.706, blue, "paint")
            logo(
                self,
                "A.R." if left else "COACHES",
                0.98 if left else -0.754,
                0.618,
                z + 0.361,
                1.826 if left else 3.141,
                0.412,
                WHITE,
                None,
            )
            a = -w / 2 + 0.071
            end = w / 2 - (0.079 if left else 1.147)
            x = (a + end) / 2
            self.box(x, -0.148, -0.42, end - a, 0.329, b + 1.182, IVORY, "paint")
            opening(
                self,
                x,
                0.35,
                b + 0.803,
                end - a - 0.083,
                z - b - 0.926,
                5 if left else 4,
                1,
                blue,
            )
            if not left:
                for j, u in enumerate((0.023, 0.911)):
                    y = -1.966 - j * 0.174
                    ground = self.surface(u, y)
                    self.box(
                        u, y, ground - 0.129, 0.67, 0.753, 1.218, (61, 86, 55), "paint"
                    )
                    self.box(
                        u, y, ground + 1.084, 0.703, 0.793, 0.086, (58, 91, 57), "paint"
                    )
                self.door_leaf(w / 2 - 0.604, b, BLACK, True)
                opening(
                    self,
                    w / 2 - 0.604,
                    0.115,
                    b + 2.1,
                    0.882,
                    z - b - 2.227,
                    1,
                    1,
                    BLACK,
                )
            else:
                for u in (-1.352, -0.36):
                    ground = self.surface(u, -1.183)
                    self.box(
                        u,
                        -1.183,
                        ground - 0.169,
                        0.662,
                        0.723,
                        1.214,
                        (51, 87, 65),
                        "paint",
                    )
                    self.box(
                        u,
                        -1.183,
                        ground + 1.034,
                        0.706,
                        0.761,
                        0.103,
                        (52, 79, 58),
                        "paint",
                    )
                self.box(-2.129, -0.698, b - 0.354, 0.119, 0.119, 3.736, SLATE, "paint")
                self.box(-2.129, -0.723, b + 2.681, 0.378, 0.126, 0.468, IVORY, "paint")
                self.box(-2.129, -0.796, b + 2.692, 0.315, 0.039, 0.138, NAVY, "paint")
            return
        if n == "18677":
            x = -0.579
            opening(self, x, 0.09, cap - 2.274, 1.305, 1.846, 1, 2, BLACK)
            self.box(x, -0.27, b - 0.473, 3.211, 0.679, 1.418, WHITE, "paint")
            opening(self, x, 0.656, b + 0.871, 3.012, 1.816, 3, 1, BLACK)
            self.box(x, -0.319, b + 2.831, 3.264, 0.769, 0.587, BLACK, "paint")
            for i in range(27):
                self.box(
                    x - 1.544 + i * 0.119,
                    -0.713,
                    b + 2.841,
                    0.016,
                    0.034,
                    0.563,
                    (56, 56, 57),
                    "paint",
                )
            self.door_leaf(1.619, b, BLACK, True)
            self.box(1.62, -0.311, b + 0.473, 0.052, 0.08, 1.22, BLACK, "paint")
            opening(self, 1.62, 0.114, b + 2.123, 0.978, 0.694, 1, 1, BLACK)
            self.box(0.01, -0.864, b - 0.442, 4.474, 1.789, 0.466, WHITE, "stone")
            for i in range(21):
                u = -2.132 + i * 0.158
                tube(
                    self,
                    u,
                    -1.705,
                    [
                        (b, 0.013),
                        (b + 0.966, 0.013),
                        (b + 1.036, 0.043),
                        (b + 1.137, 0.008),
                    ],
                    BLACK,
                    5,
                )
            for v in (0.126, 0.883, 0.986):
                self.box(-0.541, -1.705, b + v, 3.203, 0.036, 0.038, BLACK, "paint")
            for i in (-1, 1):
                for sign in (-1, 1):
                    for a, c in pairwise(np.linspace(0, 2 * pi, 10)):
                        self.poly(
                            [
                                (
                                    -0.54 + i * 0.765 + sign * 0.092 + r * cos(t),
                                    -1.722,
                                    b + 0.682 + r * 1.644 * sin(t),
                                )
                                for t, r in (
                                    (a, 0.079),
                                    (a, 0.097),
                                    (c, 0.097),
                                    (c, 0.079),
                                )
                            ],
                            BLACK,
                            "paint",
                        )
            u = -1.938
            tube(
                self,
                u,
                -1.915,
                [
                    (b - 0.781, 0.117),
                    (b + 1.004, 0.112),
                    (b + 1.306, 0.071),
                    (b + 4.41, 0.061),
                    (b + 4.531, 0.178),
                ],
                BLACK,
                10,
            )
            tube(self, u, -1.915, [(b + 4.532, 0.161), (b + 4.877, 0.273)], IVORY, 6)
            tube(self, u, -1.915, [(b + 4.867, 0.311), (b + 5.13, 0.027)], BLACK, 6)
            return
        for i in (-1, 1):
            x = i * w * 0.25
            self.sash(x, cap - 2.18, 1.158, 1.673, WHITE)
            self.arch(x + 1.389, 0, HEATH)
            self.door_leaf(x + 1.389, b, WHITE if i < 0 else (42, 78, 54), i < 0)
            opening(self, x - 0.663, 0.23, b + 0.894, 2.684, 1.902, 3, 1, IVORY)
            self.box(x - 0.663, -0.199, b + 2.786, 2.999, 0.436, 0.432, WHITE, "paint")
            if i < 0:
                for text, z in (("HIJAMA & CUPPING", 3.096), ("THERAPY", 2.904)):
                    logo(
                        self,
                        text,
                        x - 0.663,
                        0.424,
                        b + z,
                        2.51 if z > 3 else 1.29,
                        0.159,
                        (139, 27, 31),
                        None,
                    )
                self.box(
                    x - 0.01,
                    -0.344,
                    b + 0.193,
                    3.938,
                    0.74,
                    0.624,
                    (48, 53, 60),
                    "paint",
                )
                for u in np.linspace(x - 2.17, x + 0.798, 18):
                    self.box(u, -1.099, b - 0.314, 0.023, 0.031, 1.283, BLACK, "paint")
                for z in (0.08, 0.821):
                    self.box(
                        x - 0.685, -1.099, b + z, 3.008, 0.035, 0.038, BLACK, "paint"
                    )
                for u in np.linspace(x - 1.898, x + 0.565, 14):
                    self.box(u, -0.421, b + 0.921, 0.023, 0.031, 1.831, ASH, "paint")
                tube(
                    self,
                    x - 0.959,
                    -0.16,
                    [(cap - 1.332, 0.122), (cap - 1.036, 0.122)],
                    DARK,
                    8,
                )

    def pub_window(self):
        """The green joinery beside Midship is a display. The pub door is next door."""
        z, w, b = self.base, self.width, self.box
        rail = (48, 82, 75)
        cream = (218, 204, 175)
        b(0, -0.145, z - 0.731, w - 0.011, 0.33, 1.482, cream)
        b(0, -0.297, z - 0.144, w - 0.022, 0.094, 0.235, rail)
        opening(self, 0, 0.266, z + 0.832, w - 0.319, 2.111, 5, 1, rail)
        for h, t in ((0.759, 0.089), (2.193, 0.122), (2.971, 0.112)):
            b(0, -0.321, z + h, w - 0.108, 0.173, t, rail)
        for i in range(6):
            b((i - 2.5) * (w - 0.303) / 5, -0.291, z + 0.761, 0.081, 0.104, 2.198, rail)
        b(0, -0.199, z + 3.034, w, 0.395, 0.431, cream)
        b(0, -0.232, z + 3.444, w, 0.509, 0.099, ASH)
        self.sash(0.451, self.eave - 2.329, 1.487, 1.692, FRAME, 3, 4)
        b(-0.552, -0.192, z + 3.748, 0.069, 0.345, 0.423, DARK)
        for i in range(18):
            self.poly(
                [(-0.595, -0.38, z + 3.917)]
                + [
                    (-0.595 + 0.33 * cos(a), -0.442, z + 3.917 + 0.247 * sin(a))
                    for a in (pi * i / 9, pi * (i + 1) / 9)
                ],
                ASH,
                "paint",
            )

    def salon_row(self):
        # 34, 36, 38 and 40, looking south from the cobbled street.
        w, h, z = self.width, self.eave, self.base
        n = self.number
        c = BLACK
        pale = (151, 202, 168)
        x = w * 0.5
        if n == "18676":
            self.sash(0.04, h - 2.223, 1.41, 1.846, WHITE)
            for side in (-1, 1):
                self.box(
                    side * 0.76 + 0.04,
                    -0.051,
                    h - 2.223,
                    0.131,
                    0.136,
                    1.849,
                    BUFF,
                    "brick",
                )
            # Uninterrupted three-pane light, exposed brick stall and high right door.
            opening(self, -0.41, 0.097, z + 0.758, w - 1.976, 2.163, 3, 1, BLACK)
            self.door_leaf(x - 0.79, z + 0.317, BLACK)
            for a in (-0.187, 0.187):
                opening(self, x - 0.79 + a, 0.228, z + 1.287, 0.331, 0.91, 1, 1, BLACK)
            self.box(x - 0.79, -0.273, z + 1.222, 0.273, 0.064, 0.054, ASH, "paint")
            logo(self, "34A", x - 1.088, 0.259, z + 1.222, 0.218, 0.088, IVORY, None)
            self.box(x - 0.79, -0.155, z + 2.27, 1.119, 0.31, 0.661, c, "paint")
            for j in range(3):
                self.box(
                    x - 0.79,
                    -0.535 + j * 0.138,
                    z - 0.338,
                    1.135,
                    1.065 - j * 0.276,
                    0.692 + 0.135 * (j - 2),
                    ASH,
                    "stone",
                )
            self.rail(-0.411, 1.065, z - 0.07, w - 1.605, 0.914)
            for off in (x - 1.31, -x + 0.484):
                for d in np.linspace(0.185, 1.064, 7):
                    self.box(off, -d, z - 0.181, 0.036, 0.034, 1.09, c, "paint")
                self.box(off, -0.621, z + 0.853, 0.045, 1.015, 0.047, c, "paint")
            self.box(-x + 0.291, -0.173, z + 2.554, 0.251, 0.125, 0.242, GOLD, "paint")
            for j in np.arange(-x + 0.235, x - 0.154, 0.103):
                self.box(j, -0.519, z + 3.321, 0.088, 0.066, 0.084, c, "paint")
        elif n == "18694":
            self.sash(-0.138, h - 2.241, 1.479, 1.84, WHITE, 2, 2)
            opening(self, -0.94, 0.112, z + 0.614, w - 2.744, 2.308, 1, 1, WHITE)
            self.rail(-0.981, 1.011, z - 0.082, w - 2.588, 0.941)
            for j in (-1, 1):
                a = x - 1.193 + j * 0.525
                self.door_leaf(a, z + 0.077, WHITE, True)
                opening(self, a, 0.132, z + 2.06, 0.983, 0.85, 1, 1, WHITE)
                logo(
                    self,
                    "36" if j < 0 else "36A",
                    a,
                    0.224,
                    z + 2.509,
                    0.444,
                    0.221,
                    RED,
                    None,
                )
                self.box(a, -0.357, z - 0.271, 1.044, 0.689, 0.364, ASH, "stone")
            self.box(
                x - 1.19,
                -0.27,
                z - 0.208,
                0.085,
                0.094,
                h - z + 0.157,
                CHARCOAL,
                "paint",
            )
        else:
            # Opposite aerial and oblique views into the pair past the salon.
            if n == "18679":
                c = pale
                self.sash(-0.83, h - 2.218, 1.205, 1.824, WHITE)
            else:
                self.sash(0.092, h - 2.218, 1.244, 1.824, WHITE)
            self.box(0, -0.123, z - 0.4, w - 0.144, 0.27, 3.416, BLACK, "paint")
            self.door_leaf(-x + 0.72, z + 0.085, BLACK, True)
            opening(
                self,
                0.508,
                0.31,
                z + 0.666,
                w - 1.727,
                2.235,
                3 if c == pale else 2,
                2,
                c,
            )
            self.rail(0.504, 0.943, z - 0.117, w - 1.872, 0.896)
        self.box(0, -0.213, z + 2.904, w - 0.043, 0.449, 0.521, BLACK, "paint")
        self.box(0, -0.278, z + 3.432, w - 0.023, 0.529, 0.115, c, "paint")
        for a in (-x + 0.13, x - 0.13):
            self.box(a, -0.225, z + 2.821, 0.207, 0.594, 0.671, c, "paint")
        if self.label != "-":
            logo(self, self.label, 0, 0.454, z + 3.155, w * 0.678, 0.245, WHITE, None)

    def white_row(self):
        # East of the single black bay. The flights go up on the right,
        # including the three previously modelled as a mirror pair.
        w, z, h = self.width, self.base, self.eave
        n = self.number
        centre = -0.644
        door = w * 0.5 - 0.878
        step = 0.984 if n in ("18695", "18698") else 0.868
        ground_width, panes, rows, top_panes, top_rows = {
            "18695": (1.428, 3, 3, 3, 4),
            "18698": (1.604, 4, 4, 4, 4),
            "18699": (1.143, 2, 2, 2, 3),
            "18700": (1.446, 3, 4, 3, 4),
            "18697": (1.626, 2, 1, 2, 2),
        }[n]
        self.box(
            0,
            -0.038,
            z - 0.491,
            w - 0.025,
            0.104,
            0.828,
            HEATH if n == "18697" else IVORY,
            self.role,
        )
        self.sash(centre, z + step + 0.445, ground_width, 1.531, FRAME, panes, rows)
        self.sash(
            centre, h - 2.269, ground_width - 0.107, 1.689, FRAME, top_panes, top_rows
        )
        opening(
            self,
            centre,
            0.151,
            z - 0.016,
            1.271,
            0.719,
            2 if n == "18697" else 3,
            2,
            WHITE,
        )
        self.box(centre, -0.139, z - 0.302, 1.455, 0.311, 0.295, ASH, "stone")
        if n == "18700":
            self.base = z + step
            self.arch(door, 0, IVORY)
            self.base = z
        else:
            self.box(
                door, -0.066, z + step + 1.889, 1.056, 0.158, 0.557, CHARCOAL, "paint"
            )
        self.door_leaf(door, z + step, BLACK)
        for j in range(5):
            y = -0.195 - j * 0.224
            foot = self.surface(door, y) - 0.164
            self.box(
                door,
                y,
                foot,
                1.238,
                0.238,
                z + step * (5 - j) / 5 - foot,
                HEATH if n == "18697" else CHARCOAL,
                "stone",
            )
        for side in (-1, 1):
            dx = door + side * 0.582
            for j in range(5):
                rise = z + step * (5 - j) / 5
                self.box(
                    dx,
                    -0.216 - 0.224 * j,
                    rise - 0.041,
                    0.031,
                    0.038,
                    0.872,
                    BLACK,
                    "paint",
                )
            self.poly(
                [
                    (dx, -0.211 - 0.895 * j, z + step * (5 - j * 4) / 5 + dz)
                    for j, dz in ((0, 0.842), (1, 0.842), (1, 0.79), (0, 0.79))
                ],
                BLACK,
                "paint",
            )

    def boarded(self):
        # South face of the boarded house beside The Waypoint, October 2025.
        b, h, w = self.base, self.eave, self.width
        pale = (176, 168, 147)
        grey = (125, 122, 112)
        patch = (143, 138, 128)
        self.box(0, -0.055, b - 0.524, w - 0.061, 0.119, h - b + 0.36, pale, "paint")
        # Broken edge of the removed render, keeping the right pier pale.
        self.poly(
            [
                (0.016, -0.129, b + 2.936),
                (w * 0.41, -0.129, b + 2.977),
                (w * 0.41, -0.129, h - 0.445),
                (0.016, -0.129, h - 0.317),
            ],
            grey,
            "paint",
        )
        for x, height in [
            (-1.749, 4.451),
            (-1.572, 4.084),
            (-0.317, 3.972),
            (-0.112, 5.005),
        ]:
            self.box(x, -0.121, b + 0.135, 0.218, 0.044, height, patch, "paint")
        for j in range(12):
            x = j * 0.153
            self.poly(
                [
                    (x, -0.145, h - 0.729),
                    (x + 0.073, -0.145, h - 0.126 - 0.051 * (j % 4)),
                    (x + 0.151, -0.145, h - 0.672),
                ],
                grey,
                "paint",
            )
        opening(self, -0.815, 0.185, h - 1.967, 1.074, 1.657, 1, 1, pale)
        self.box(-0.815, -0.278, h - 0.806, 1.077, 0.067, 0.069, ASH, "paint")
        self.box(-0.815, -0.201, h - 2.034, 1.199, 0.283, 0.091, grey, "stone")
        for x, width, sill, height in [
            (-0.767, 1.141, 1.056, 1.635),
            (1.397, 1.171, -0.051, 2.935),
        ]:
            self.box(
                x,
                -0.132,
                b + sill - 0.076,
                width + 0.125,
                0.202,
                height + 0.131,
                CHARCOAL,
                "paint",
            )
            self.box(
                x, -0.234, b + sill, width, 0.042, height, (146, 123, 105), "paint"
            )
            for s in (-1, 1):
                for j in (0.143, height - 0.135):
                    self.box(
                        x + width * 0.4 * s,
                        -0.263,
                        b + sill + j,
                        0.039,
                        0.022,
                        0.04,
                        IRON,
                        "paint",
                    )
        self.box(-0.767, -0.179, b + 0.906, 1.428, 0.346, 0.127, grey, "stone")
        self.box(0.423, -0.126, b - 0.114, 0.799, 0.138, 2.833, grey, "paint")
        self.box(1.424, -0.246, b + 2.849, 1.029, 0.111, 0.557, IVORY, "paint")
        self.box(1.397, -0.291, b + 3.064, 0.639, 0.079, 0.431, WHITE, "paint")
        self.box(0, -0.482, b - 0.416, w - 0.078, 0.898, 0.388, grey, "stone")
        self.box(1.039, -0.654, b - 0.15, 0.659, 0.658, 1.061, (41, 76, 55), "paint")
        self.box(1.039, -0.652, b + 0.896, 0.701, 0.729, 0.091, (60, 91, 66), "paint")
        self.box(
            -0.568, self.peak, self.high - 0.306, 0.752, 1.196, 1.594, HEATH, "brick"
        )
        for d in (-0.376, 0, 0.376):
            tube(
                self,
                -0.568,
                self.peak + d,
                [(self.high + 1.27, 0.143), (self.high + 1.769, 0.104)],
                BUFF,
                10,
            )

    def spaghetti(self):
        # 2014 existing elevation. Two lights, one door, three lights.
        w, b = self.width, self.base
        c = (40, 71, 53)
        pale = (195, 158, 85)
        width = (w - 1.773) / 5
        left = -w / 2 + 0.37
        self.box(0, -0.115, b - 0.491, w - 0.089, 0.244, 3.354, c, "paint")
        for i in range(5):
            x = left + (i + 0.5) * width + (1.033 if i >= 2 else 0)
            opening(self, x, 0.256, b + 0.664, width, 1.562, 1, 1, c)
            opening(self, x, 0.256, b + 2.214, width, 0.533, 1, 1, c)
            for j in range(4):
                x0 = x + (j - 1.5) * width / 4
                for offset, paint in ((0.113, pale), (0.068, HEATH)):
                    self.poly(
                        [
                            (x0 + dx, -0.366 + offset * 0.245, b + 2.471 + dz)
                            for dx, dz in [
                                (offset, 0),
                                (0, -1.63 * offset),
                                (-offset, 0),
                                (0, 1.63 * offset),
                            ]
                        ],
                        paint,
                        "paint",
                    )
        door = left + width * 2 + 0.516
        self.door_leaf(door, b, c)
        for x in (door - 0.196, door + 0.196):
            opening(self, x, 0.265, b + 0.876, 0.293, 1.172, 1, 1, c)
        logo(self, "4", door, 0.269, b + 2.465, 0.886, 0.405, BLACK, ASH)
        for x in (-w / 2 + 0.16, w / 2 - 0.16):
            self.box(x, -0.221, b - 0.38, 0.282, 0.51, 3.92, c, "paint")
            self.box(x, -0.378, b + 2.576, 0.328, 0.639, 0.971, c, "paint")
        logo(
            self,
            "T Bone and Spaghetti House",
            0,
            0.496,
            b + 3.037,
            w - 0.523,
            0.589,
            pale,
            c,
        )
        for x in (-1.727, 1.557):
            self.sash(x, self.eave - 1.704, 1.314, 1.58, c, 2, 2)
        for x in (-1.476, -0.51, 0.51, 1.476):
            self.box(x, -0.356, b + 3.539, 0.048, 0.772, 0.054, IRON, "paint")
            tube(
                self,
                x,
                -0.71,
                [(b + 3.326, 0.163), (b + 3.474, 0.087), (b + 3.59, 0.044)],
                c,
                10,
            )
        self.box(w / 2 - 0.78, -0.69, b + 3.676, 0.078, 1.33, 0.685, c, "paint")
        for x in (-1.295, 0.159):
            tube(self, x, -0.886, [(b - 0.16, 0.247), (b + 0.237, 0.323)], CLAY, 12)
            tube(
                self,
                x,
                -0.886,
                [(b + 0.222, 0.253), (b + 0.577, 0.291), (b + 0.794, 0.092)],
                (47, 83, 38),
                9,
            )

    def alfred_arms(self):
        b, w = self.base, self.width
        green = (26, 72, 60)
        cream = (221, 213, 187)
        for x in (-1.244, 1.021):
            self.sash(x, b + 4.126, 1.227, 1.801, FRAME, 3, 2)
        for x in (-w / 2 + 0.204, w / 2 - 0.204):
            self.box(x, -0.228, b - 0.347, 0.347, 0.531, 4.225, cream, "paint")
            for j in range(4):
                self.box(
                    x,
                    -0.279 - j * 0.047,
                    b + 2.931 + j * 0.211,
                    0.399,
                    0.691 + j * 0.106,
                    0.222,
                    cream,
                    "paint",
                )
            for dx in (-0.121, 0, 0.121):
                self.box(x + dx, -1.001, b + 3.502, 0.056, 0.076, 0.319, IVORY, "paint")
        self.box(0, -0.278, b + 2.947, w - 0.548, 0.61, 0.561, green, "paint")
        self.box(0, -0.371, b + 3.501, w - 0.475, 0.782, 0.226, CHARCOAL, "paint")
        logo(
            self,
            self.label,
            0.142,
            0.609,
            b + 3.221,
            3.224,
            0.322,
            (217, 201, 141),
            None,
        )
        self.box(-0.638, -0.107, b - 0.49, w - 2.003, 0.279, 0.773, CHARCOAL, "paint")
        self.door_leaf(w / 2 - 0.981, b + 0.05, green, True)
        opening(self, w / 2 - 0.981, 0.139, b + 2.045, 1.049, 0.872, 1, 1, green)
        for side in (-1, 1):
            p = 0.024 + side * 0.498
            opening(self, p, 0.136, b + 1.045, 0.991, 1.845, 1, 1, green)
            for i in range(9):
                a = i * pi / 9
                self.poly(
                    [
                        (p + r * cos(t), -0.275, b + 2.392 + r * sin(t))
                        for r, t in (
                            (0.463, a),
                            (0.463, a + pi / 9),
                            (0.519, a + pi / 9),
                            (0.519, a),
                        )
                    ],
                    green,
                    "paint",
                )
        self.box(0.024, -0.296, b + 0.914, 2.291, 0.537, 0.121, IVORY, "paint")
        self.box(-1.889, -0.093, b + 2.427, 0.417, 0.19, 0.434, ASH, "paint")
        self.box(-0.887, 3.469, self.high - 0.456, 0.729, 0.924, 1.149, cream, "paint")
        for d in (-0.306, 0, 0.306):
            tube(
                self,
                -0.887,
                3.469 + d,
                [(self.high + 0.688, 0.102), (self.high + 1.124, 0.125)],
                CLAY,
                8,
            )

    def desk_front(self):
        # At 74 and 76 the letters span both plots. The name continues over
        # the separate shop at 80, on the far side of the blue entrance.
        n, b, w = self.number, self.base, self.width
        c = (81, 87, 59)
        self.sign = c
        self.mall()
        if n in ("18688", "18675", "18681"):
            for x in (-w * 0.5 + 0.133, w * 0.5 - 0.133):
                for dx in (-0.092, 0.0, 0.092):
                    self.box(
                        x + dx, -0.684, b + 3.682, 0.036, 0.074, 0.408, BUFF, "paint"
                    )
            centre = -self.hand * 0.646
            span = w - 2.048
            self.box(
                centre,
                -0.43,
                b - 0.197,
                span,
                0.227,
                0.879,
                BLACK if n != "18681" else CLAY,
                "paint" if n != "18681" else "brick",
            )
            for u in np.arange(-span * 0.5 + 0.08, span * 0.5 - 0.06, 0.126):
                self.box(
                    centre + u, -0.536, b + 3.192, 0.015, 0.038, 0.398, ASH, "paint"
                )
            logo(
                self,
                "A E WORLEY AND SON",
                0,
                0.543,
                b + 3.794,
                2.327,
                0.109,
                BUFF,
                None,
            )

    def generate(self):
        self.mass()
        s = self.style
        if s == "arcade":
            self.arcade()
            return
        if s != "endpair":
            self.trim()
        if self.number in ("18676", "18694", "18670", "18679"):
            self.salon_row()
        elif self.number == "18687":
            self.boarded()
        elif self.number in ("18695", "18698", "18699", "18700", "18697"):
            self.white_row()
        elif self.number == "18686":
            self.alfred_arms()
        elif self.number in ("18675", "18688", "18681"):
            self.desk_front()
        elif self.number == "18669":
            self.spaghetti()
        elif self.number == "18689":
            for x in (-2.023, 1.823):
                self.sash(x, self.eave - 2.281, 1.379, 1.664, WHITE, 2, 2)
            self.door_leaf(-2.936, self.base, BLACK, True)
            self.door_leaf(-0.427, self.base, BLACK, True)
            opening(self, -1.921, 0.219, self.base + 0.44, 0.887, 2.012, 1, 1, BLACK)
            opening(self, 1.867, 0.266, self.base + 0.491, 3.304, 2.022, 2, 1, BLACK)
            self.box(
                0, -0.209, self.base + 2.585, self.width, 0.511, 0.654, BLACK, "paint"
            )
            logo(
                self,
                "BARBERS",
                1.436,
                0.477,
                self.base + 2.919,
                1.884,
                0.231,
                WHITE,
                None,
            )
            for j in range(14):
                self.box(
                    -1.204,
                    -0.519,
                    self.base + 2.467 + 0.083 * j,
                    0.186,
                    0.204,
                    0.084,
                    (WHITE, RED, WHITE, NAVY)[j % 4],
                    "paint",
                )
            tube(
                self,
                -1.204,
                -0.517,
                [
                    (self.base + 3.621, 0.114),
                    (self.base + 3.697, 0.101),
                    (self.base + 3.731, 0.021),
                ],
                ASH,
                8,
            )
        elif self.number == "17869":
            self.pub_window()
        elif self.number in ("18684", "18677", "18683", "18680"):
            self.auction_row()
        elif s in ("house", "bayhouse", "bow", "end"):
            self.victorian()
        elif s == "triplet":
            self.waypoint()
        elif s == "endpair":
            for z in (self.base + 1.22, self.eave - 2.323):
                self.sash(1.598, z, 1.316, 1.596, DARK, 3, 3)
            opening(self, 1.598, 0.122, self.base - 0.118, 1.271, 0.721, 4, 1, WHITE)
            self.door_leaf(3.978, self.base + 0.091, HEATH)
            self.box(
                -2.521,
                -0.117,
                self.base - 0.363,
                3.752,
                0.264,
                2.593,
                CHARCOAL,
                "paint",
            )
            for z in np.arange(0.248, 2.28, 0.227):
                self.box(
                    -2.521, -0.258, self.base + z, 3.735, 0.065, 0.042, IRON, "paint"
                )
        else:
            self.mall()
            if s == "corner":
                self.corner()
        # The gallery lots have low rear car ports, and the adjoining lots
        # have narrow domestic returns with flank lights in the sale aerials.
        if self.number.startswith("178") and self.cut:
            a, b = max(
                zip(self.q, self.q[1:]),
                key=lambda pair: (
                    pair[0][0] - pair[1][0]
                    if min(pair[0][1], pair[1][1]) > self.cut
                    else 0
                ),
            )
            span = np.linalg.norm(b - a)
            if span > 1.954 and min(a[1], b[1]) > self.cut:
                self.angles.append((atan2(*(b - a)[::-1]), *((a + b) / 2)))
                if self.back > 7 and span > 3.127:
                    self.box(
                        0, -0.061, -0.219, span - 0.532, 0.144, 2.976, CHARCOAL, "paint"
                    )
                    self.box(
                        0, -0.389, 2.746, span - 0.195, 0.881, 0.176, SLATE, "tile"
                    )
                for height in (
                    [3.298, 5.846] if self.back > 7.6 else [self.back - 1.916]
                ):
                    opening(
                        self,
                        0,
                        0.105,
                        height,
                        min(1.695, span - 0.512),
                        1.236,
                        2,
                        1,
                        FRAME,
                    )
                self.angles.pop()
        self.street()


def build(m, key):
    plot = Plot(surveyed()[key], REGISTER[key])
    plot.generate()
    for role, parts in plot.parts.items():
        m.parts[role].extend(parts)
