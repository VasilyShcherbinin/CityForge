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
                    if n in ("17870", "17872", "17873", "18688"):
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

    def grouped(self):
        b = self.base
        for i in (-1, 0, 1):
            x = i * self.width / 3
            self.box(
                x,
                -0.044,
                b - 0.64,
                self.width / 3,
                0.136,
                self.eave - b + 0.592,
                CLAY if not i else FRAME,
                "brick" if not i else "paint",
            )
            if not i:
                self.poly(
                    [
                        (-2.28, -0.117, self.eave),
                        (2.28, -0.117, self.eave),
                        (0, -0.117, self.eave + 1.286),
                    ],
                    CLAY,
                    "brick",
                )
                for a in (-1, 1):
                    self.poly(
                        [
                            (0, -0.121, self.eave + 1.291),
                            (a * 2.29, -0.121, self.eave),
                            (a * 2.29, -0.121, self.eave - 0.143),
                            (0, -0.121, self.eave + 1.148),
                        ],
                        IVORY,
                        "paint",
                    )
            self.box(
                x,
                -0.252,
                b + 2.78,
                4.511,
                0.525,
                0.54,
                self.sign if i != 1 else IVORY,
                "paint",
            )
            opening(self, x + 0.58, 0.295, b + 0.665, 2.695, 1.949, 3, 1, DARK)
            self.door_leaf(x - 1.528, b - 0.025, BLACK, True)
            for delta in (-0.897, 0.897) if i else (-1.288, 0, 1.288):
                self.sash(
                    x + delta, b + 4.115, 1.118 if i else 0.852, 1.667, FRAME, 2, 2
                )
        for x in (-1.433, -0.586):
            self.box(x, -0.789, b - 0.288, 0.668, 0.632, 1.261, self.sign, "paint")
            self.box(x, -0.768, b + 0.941, 0.725, 0.689, 0.112, DARK)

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

    def generate(self):
        self.mass()
        s = self.style
        if s == "arcade":
            self.arcade()
            return
        if s != "endpair":
            self.trim()
        if self.number == "18689":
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
            self.grouped()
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
