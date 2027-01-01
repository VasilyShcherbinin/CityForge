"""St Mary Street, Southampton. Individual surveyed shop, pub and house lots.

Depth is positive into each front edge. The two sides of the street use
opposite orientations. All roof levels are relative to original v2 ground.
The separate evidence register marks provisional shop and house treatments.
"""

import json
from functools import lru_cache
from math import atan2, cos, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
from city_bryanston import (
    ASH,
    CHARCOAL,
    CLAY,
    DARK,
    FRAME,
    HEATH,
    IVORY,
    SLATE,
    TILES,
    WHITE,
)
from city_northam import BLACK, BUFF, NAVY, RED
from city_northam import Plot as Terrace
from city_victoria_shops import GOLD, IRON, PALETTE
from old_landmarks import tube
from port_harbour import opening
from precinct_north import logo
from west_gate import prism

STUDY = Path("studies/city-pass/stmary.json")
REGISTER = json.loads(STUDY.read_bytes())
KEYS = REPLACE = set(REGISTER)
WINE = PALETTE["wine"]
GREEN = PALETTE["green"]
TEAL = (34, 78, 93)
STONE = (154, 145, 127)
TRIM = (193, 178, 155)
CORN = (226, 195, 48)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] if r["id"] in KEYS}


class Plot(Terrace):
    def mass(self):
        front = self.shape
        if self.number == "93764":
            # Former Primitive Methodist Chapel. EA places the eaves
            # 1.95 m behind the fence and the lower hall at 18.14 m.
            house = front.intersection(sh.box(-12, 1.951, 12, 18.141))
            rear = front.intersection(sh.box(-12, 18.141, 12, 29))
            prism(self, rear, -1.445, 3.774, CLAY, "brick", 1, 18.141, 0.159, SLATE)
            prism(self, house, -1.411, 7.979, IVORY, "paint", roof=None)
            a, b, c, d = [
                (-4.403, 1.951, 7.964),
                (4.437, 1.951, 7.964),
                (4.686, 18.141, 7.964),
                (-4.319, 18.141, 7.964),
            ]
            u = (0, 6.243, 9.738)
            v = (0, 13.826, 9.738)
            for face in ((a, b, u), (b, c, v, u), (c, d, v), (d, a, u, v)):
                self.poly(face, SLATE, "tile")
            return
        if self.number == "93762":
            # No 121 continues 1.10 m beyond the mapped partition. No 122
            # has a transverse ridge and a taller coping at the street.
            low = sh.box(-9, -1, -1.179, 28)
            prism(
                self, front.intersection(low), -1.341, 4.928, IVORY, "paint", roof=SLATE
            )
            prism(
                self,
                front.difference(low),
                -1.583,
                7.528,
                CLAY,
                "brick",
                0,
                1.069,
                0.631,
                SLATE,
            )
            return
        if self.number in ("93842", "93852"):
            # The rear falls do not continue the street slope.
            unique = self.number == "93852"
            back = 10.654 if unique else 11.156
            if unique:
                strip = sh.box(-10, -1, -1.316, 11)
                prism(
                    self,
                    front.intersection(strip),
                    -1.384,
                    6.814,
                    CLAY,
                    "brick",
                    roof=SLATE,
                )
                front = front.difference(strip)
            prism(
                self,
                front.intersection(sh.box(-10, back, 10, 32)),
                -1.381,
                self.back,
                self.wall,
                "paint",
                roof=SLATE,
            )
            for a, c in ((0, back / 2), (back / 2, back)):
                portion = front.intersection(
                    sh.box(-10, a - 0.01 if not a else a, 10, c)
                )
                prism(
                    self,
                    portion,
                    -1.511,
                    self.high,
                    self.wall,
                    "paint",
                    1,
                    (a + c) / 2,
                    0.278 if unique else 0.439,
                    SLATE,
                )
            return
        if self.number == "93846":
            # Hip towards Cumberland Street. The adjoining high party
            # wall is on the south. Three separate roof planes meet it.
            mask = sh.box(-12, -1, 12, self.cut)
            self.body(front.difference(mask), self.back)
            prism(
                self,
                front.intersection(mask),
                -1.341,
                0.208,
                CHARCOAL,
                "paint",
                roof=None,
            )
            prism(
                self,
                front.intersection(mask),
                0.208,
                self.eave,
                IVORY,
                "paint",
                roof=None,
            )
            a, b = self.q[6], self.q[0]
            side = self.q[1] - b
            c = b + side * (self.cut / side[1])
            d = self.q[5] + (a - self.q[5]) * ((self.q[5, 1] - self.cut) / self.q[5, 1])
            u = (-0.071, self.peak, self.high)
            v = (*(b + side * (self.peak / side[1])), self.high)
            a, b, c, d = [(*p, self.eave) for p in (a, b, c, d)]
            for face in ((a, b, v, u), (a, u, d), (d, u, v, c)):
                self.poly(face, SLATE, "tile")
            self.poly((b, c, v), HEATH, "brick")
            return
        if self.number in ("05561", "93844"):
            homes = self.number == "05561"
            inset = 0.739 if homes else 0.837
            # EA section shows the stair link behind the pitched part.
            body = front.intersection(
                sh.box(-24, inset, 24, 9.863 if homes else 12.114)
            )
            prism(self, body, -1.346, 7.929, CLAY, "brick", roof=None)
            if homes:
                prism(
                    self,
                    front.intersection(sh.box(-24, 9.863, 24, 25)),
                    -1.346,
                    8.161,
                    CLAY,
                    "brick",
                    roof=SLATE,
                )
                roof = front.intersection(sh.box(-24, -1, 24, 9.863))
                prism(
                    self,
                    roof,
                    7.887,
                    self.high,
                    CLAY,
                    "brick",
                    1,
                    self.peak,
                    self.pitch,
                    SLATE,
                )
            else:
                for a, c, r in [
                    (-1, 1.976, 1.976),
                    (1.976, 7.276, None),
                    (7.276, 11, 7.276),
                ]:
                    prism(
                        self,
                        front.intersection(sh.box(-24, a, 24, c)),
                        7.881,
                        self.high,
                        HEATH,
                        "brick",
                        1,
                        r,
                        0.561,
                        SLATE,
                    )
            return
        if self.number == "93805":
            # Paired ridges separated by a valley, not one central pitch.
            cream = (211, 202, 178)
            prism(
                self,
                front.intersection(sh.box(-20, -1, 20, 5.462)),
                -1.418,
                9.736,
                cream,
                "paint",
                1,
                3.107,
                0.441,
                SLATE,
            )
            prism(
                self,
                front.intersection(sh.box(-20, 5.462, 20, 10.181)),
                -1.401,
                9.728,
                cream,
                "paint",
                1,
                7.826,
                0.484,
                SLATE,
            )
            prism(
                self,
                front.intersection(sh.box(-20, 10.181, 20, 23)),
                -1.43,
                7.991,
                CLAY,
                "brick",
                roof=SLATE,
            )
            return
        if self.style == "baker":
            # Northern low strip behind the bakery return.
            north = sh.box(-4, 2.12, -0.521, 9.594)
            self.body(front.intersection(north), 2.834)
            front = front.difference(north)
        if self.style == "premier":
            court = sh.Polygon(
                [
                    (-2.566, 6.782),
                    (-0.359, 6.782),
                    (-0.661, 10.388),
                    (-3.573, 12.168),
                    (-3.577, 10.272),
                ]
            )
            self.body(front.intersection(court), 3.765)
            front = front.difference(court)
        if self.style == "fish":
            # The yard is open to the sky. The narrow southern return is taller
            # than the single-storey store across the back.
            street = sh.box(-10, -2, 10, self.cut)
            yard = sh.box(-2.126, self.cut, 10, 10.37).intersection(front)
            rear = sh.box(-2.126, 10.37, 10, 26)
            self.paving(yard)
            self.body(front.intersection(rear), self.back)
            self.body(front.intersection(sh.box(-10, self.cut, -2.126, 26)), 6.673)
            front = front.intersection(street)
        if self.cut and self.style != "fish":
            mask = sh.box(-64, -42, 64, self.cut)
            self.body(front.difference(mask), self.back)
            front = front.intersection(mask)
        if self.style in ("setback", "parish"):
            shop = sh.box(-10, -1, 10, 1.943)
            self.body(front.intersection(shop), 3.682)
            front = front.difference(shop)
        if self.style == "college":
            prism(self, front, -1.345, self.high, CLAY, "brick", roof=SLATE)
            return
        if self.style == "plume":
            self.wall, self.role = STONE, "stone"
            # The principal ridge runs parallel to the market rather than the
            # street. The projecting market gable covers the middle of this span.
            prism(
                self, front, -1.682, self.high, STONE, "stone", 0, 0.661, 0.314, SLATE
            )
            return
        if self.style in ("iso", "fish"):
            prism(self, front, -1.572, self.eave, self.wall, self.role, roof=None)
            # A four-sided hip slopes to all street elevations.
            left, right = sorted(
                sh.get_coordinates(
                    front.intersection(sh.LineString([(-15, self.cut), (15, self.cut)]))
                ),
                key=lambda p: p[0],
            )
            foot = [
                (-self.width / 2, 0, self.eave),
                (self.width / 2, 0, self.eave),
                (*right, self.eave),
                (*left, self.eave),
            ]
            ridge = (
                [(0, self.peak, self.high), (0, self.cut - self.peak, self.high)]
                if self.style == "iso"
                else [(-0.559, self.peak, self.high), (0.559, self.peak, self.high)]
            )
            a, b, c, d = foot
            u, v = ridge
            shapes = (
                [(a, b, u), (b, c, v, u), (c, d, v), (d, a, u, v)]
                if self.style == "iso"
                else [(a, b, v, u), (b, c, v), (c, d, u, v), (d, a, u)]
            )
            for face in shapes:
                self.poly(face, TILES if self.style == "iso" else SLATE, "tile")
            return
        roof = TILES if self.style in ("town", "iso") else SLATE
        prism(
            self,
            front,
            -2.18,
            self.high,
            self.wall,
            self.role,
            1,
            self.peak if self.pitch else None,
            self.pitch,
            roof,
        )

    def gable_panel(self, x, d, z, w, h, c, edge=IVORY):
        self.poly(
            [(x - w * 0.5, -d, z), (x + w * 0.5, -d, z), (x, -d, z + h)], c, "paint"
        )
        for s in (-1, 1):
            self.poly(
                [
                    (x, -d - 0.022, z + h),
                    (x + s * w * 0.5, -d - 0.022, z),
                    (x + s * w * 0.5, -d - 0.022, z - 0.122),
                    (x, -d - 0.022, z + h - 0.122),
                ],
                edge,
                "paint",
            )

    def run(self, i):
        a, b = self.q[i : i + 2]
        self.angles.append((atan2(*(b - a)[::-1]), *((a + b) * 0.5)))
        return np.linalg.norm(b - a)

    def display(self, x, w, c, title="-", hand=1, shutter=False):
        b = self.base
        self.box(x, -0.112, b - 0.618, w - 0.062, 0.246, 3.349, c, "paint")
        if shutter:
            self.box(x, -0.261, b - 0.198, w - 0.266, 0.092, 2.786, c, "paint")
            for z in np.arange(0.136, 2.573, 0.174):
                self.box(x, -0.326, b + z, w - 0.291, 0.049, 0.036, IRON, "paint")
        elif hand:
            door = x + hand * (w * 0.5 - 0.707)
            self.box(door, -0.255, b - 0.326, 0.981, 0.141, 2.763, c, "paint")
            opening(self, door, 0.339, b + 0.287, 0.818, 1.952, 1, 1, c)
            opening(
                self,
                x - hand * 0.578,
                0.238,
                b + 0.451,
                w - 1.685,
                1.948,
                round(w * 0.417),
                1,
                c,
            )
        else:
            opening(self, x, 0.256, b + 0.403, w - 0.591, 2.007, round(w * 0.616), 1, c)
            if self.style == "shop":
                self.box(x, -0.402, b - 0.132, 0.981, 0.093, 2.641, c, "paint")
                opening(self, x, 0.458, b + 0.338, 0.812, 1.883, 1, 1, c)
        self.band(x, w, c, title)

    def band(self, x, w, c, title):
        self.box(x, -0.226, self.base + 2.527, w - 0.043, 0.51, 0.698, c, "paint")
        self.box(
            x, -0.311, self.base + 3.179, w - 0.033, 0.721, 0.096, CHARCOAL, "paint"
        )
        if title != "-":
            logo(
                self,
                title,
                x,
                0.508,
                self.base + 2.879,
                w * 0.88,
                0.501,
                WHITE if c not in (WHITE, IVORY) else DARK,
                None,
            )

    def upper(self, low=None, levels=2):
        z = self.base + 3.322 if low is None else low
        step = (self.eave - z - 0.115) / levels
        for j in range(levels):
            for i in range(self.count):
                x = (i + 0.5 - self.count / 2) * self.width / self.count
                h = min(1.554, step - 0.606)
                self.sash(
                    x,
                    z + j * step + (step - h) * 0.412,
                    min(1.512, 0.538 * self.width / self.count),
                    h,
                    FRAME,
                    2 if self.count == 1 else 1,
                    2,
                )
        self.box(0, -0.097, self.eave - 0.133, self.width, 0.241, 0.175, IVORY, "paint")

    def town(self):
        w, b, s = self.width, self.base, self.hand
        d = s * 1.153
        x = -d
        h = self.eave
        self.box(0, -0.11, h - 0.27, w, 0.24, 0.294, WHITE, "paint")
        self.box(0, -0.254, h - 0.033, w, 0.103, 0.103, IRON, "paint")
        self.box(
            -w * 0.5 + 0.109,
            -0.127,
            b - 0.668,
            0.087,
            0.137,
            h - b + 0.637,
            DARK,
            "paint",
        )
        self.box(0, -0.048, b + 2.408, w, 0.161, 0.157, TRIM, "stone")
        self.sash(x, b + 0.811, 1.14, 1.313)
        self.sash(x, h - 2.157, 1.146, 1.422)
        self.sash(d, h - 1.788, 1.081, 0.996)
        self.door_leaf(d, b, WHITE)
        for dx in (-0.193, 0.193):
            opening(self, d + dx, 0.188, b + 0.866, 0.211, 0.681, 1, 1, WHITE)
            self.box(d + dx, -0.195, b + 1.794, 0.252, 0.103, 0.116, SLATE)
        self.hood(d, 1.706, b + 2.156, 0.725, SLATE)
        for dx in (-0.622, 0.622):
            self.box(d + dx, -0.33, b + 1.984, 0.123, 0.532, 0.239, IVORY, "ashlar")
        # Keep a full passage at the doorstep in both handed versions.
        for a, t in [(-w * 0.5 + 0.033, d - 0.701), (d + 0.701, w * 0.5 - 0.033)]:
            centre = (a + t) / 2
            g = self.surface(centre, -1.16)
            self.box(centre, -1.16, g - 0.462, t - a, 0.164, 0.764, HEATH, "brick")
            self.rail(centre, 1.16, g + 0.222, t - a - 0.049, 0.827)
        if self.number in ("09019", "09029", "09035"):
            x = -s * 1.824
            g = self.surface(x, -1.674)
            self.box(x, -1.674, g - 0.127, 0.543, 0.569, 1.018, GREEN, "paint")
            self.box(
                x,
                -1.665,
                g + 0.839,
                0.612,
                0.654,
                0.124,
                NAVY if s > 0 else GREEN,
                "paint",
            )
        self.run(3)
        self.sash(s * 0.718, h - 2.117, 1.057, 1.33)
        opening(self, s * 1.156, 0.101, b + 0.103, 1.594, 2.114, 2, 1, FRAME)
        self.angles.pop()

    def oriel(self):
        w = self.width
        n = self.number
        b = self.base
        self.display(
            0,
            w,
            self.sign if n != "05670" else CHARCOAL,
            "-",
            self.hand,
            shutter=n == "05670",
        )
        if n == "05670":
            self.box(
                w * 0.5 - 0.597, -0.393, b - 0.216, 1.043, 0.174, 2.743, BLACK, "paint"
            )
            self.box(0, -0.314, b + 2.551, w - 0.06, 0.369, 0.631, WHITE, "paint")
            logo(
                self,
                "SHONAR",
                -w * 0.157,
                0.514,
                b + 2.891,
                w * 0.514,
                0.537,
                GREEN,
                None,
            )
            logo(
                self, "BANGLA", w * 0.254, 0.514, b + 2.843, w * 0.297, 0.316, RED, None
            )
        else:
            logo(
                self,
                self.label,
                -0.221 if n == "05652" else 0,
                0.508,
                b + 2.879,
                w * (0.701 if n == "05652" else 0.88),
                0.501,
                WHITE,
                None,
            )
            if n == "05652":
                self.box(
                    w * 0.5 - 0.321,
                    -0.505,
                    b + 2.63,
                    0.507,
                    0.074,
                    0.439,
                    CORN,
                    "paint",
                )
            if n == "05668":
                for a in (-1, 1):
                    self.box(
                        a * (w * 0.5 - 0.153),
                        -0.31,
                        b - 0.353,
                        0.19,
                        0.151,
                        2.84,
                        HEATH,
                        "paint",
                    )
        # The canted bays at 57 and 58 become rectangular at Kabul Specials.
        length = 3.747 if n == "05668" else 2.139
        self.box(0, -0.335, b + 3.278, length, 0.739, 2.324, WHITE, "paint")
        opening(
            self,
            0,
            0.754,
            b + 3.534,
            length - 0.186,
            1.765,
            3 if n == "05668" else 2,
            1,
            FRAME,
        )
        if n != "05668":
            for a in (-1, 1):
                self.angles.append((a * 0.809, a * (length * 0.5 + 0.303), -0.348))
                self.box(0, 0, b + 3.278, 0.978, 0.079, 2.324, WHITE, "paint")
                opening(self, 0, 0.036, b + 3.547, 0.716, 1.748, 1, 1, FRAME)
                self.angles.pop()
        self.box(
            0,
            -0.338,
            b + 5.595,
            3.93 if n == "05668" else 3.343,
            0.955,
            0.116,
            ASH,
            "stone",
        )
        self.sash(
            0,
            self.eave - 2.196,
            2.596 if n == "05668" else 1.373,
            1.537 if n == "05668" else 0.791,
            FRAME,
            2 if n == "05668" else 1,
            1,
        )
        self.box(
            w / 2 - 0.128,
            -0.089,
            b + 3.256,
            0.219,
            0.194,
            self.eave - b - 3.187,
            IVORY,
            "paint",
        )

    def market(self):
        b = self.base
        # The southern shop run is set back behind the main sawtooth facade.
        for i, (x, w, d, title, c) in enumerate(
            [
                (-15.76, 13.21, 2.198, "DIGITAL VILLAGE", IVORY),
                (-6.63, 5.005, 0, "DIGITAL VILLAGE", IVORY),
                (-1.74, 4.771, 0, "OASIS", DARK),
                (2.84, 4.315, 0, "A TASTE OF CHINA", RED),
                (7.055, 4.129, 0, "KUBUS", WHITE),
                (11.57, 4.622, 2.063, "-", CLAY),
            ]
        ):
            self.angles.append((0, x, d))
            self.display(0, w, c, title, -1)
            h = 7.512 if i < 3 else 7.128
            self.box(0, -0.044, b + 3.313, w, 0.162, h - b - 3.291, HEATH, "brick")
            for a in np.linspace(-w * 0.231, w * 0.231, 4 if i == 0 else 2):
                opening(self, a, 0.159, b + 3.633, 1.196, 2.483, 1, 4, IVORY)
            self.box(
                w * 0.5 - 0.074,
                -0.216,
                b - 0.351,
                0.284,
                0.528,
                h - b + 0.429,
                HEATH,
                "brick",
            )
            self.angles.pop()
        self.gable_panel(-0.124, 0.198, 7.025, 18.198, 1.714, HEATH, DARK)

    def college(self):
        # The blade of the cream cornice rises towards the brick pier.
        # The projecting grid belongs to Coleman Street, around the corner.
        b = self.base
        blue = (44, 105, 168)
        aluminium = (91, 103, 108)
        panel = (169, 80, 53)
        w = self.width
        corner = -w / 2
        self.box(-3.51, -0.145, 3.071, 7.976, 0.356, 4.582, blue, "paint")
        for x in np.linspace(-7.136, 0.282, 9):
            self.box(x, -0.334, 3.124, 0.021, 0.027, 4.128, (38, 91, 149), "paint")
        logo(self, "City", -1.466, 0.36, 4.202, 1.662, 0.663, IVORY, None)
        opening(self, -3.69, 0.209, b + 0.043, 7.313, 2.555, 5, 3, aluminium)
        for x in [-6.485, -4.882, -3.24, -1.621]:
            self.box(x, -0.334, 1.097, 1.453, 0.04, 0.813, NAVY, "paint")
            for j in range(2):
                self.box(
                    x, -0.364, 1.51 - 0.108 * j, 0.844 - 0.161 * j, 0.026, 0.029, IVORY
                )
        self.box(2.018, -0.205, -0.162, 3.311, 0.496, 7.988, panel, "brick")
        for z in (0.441, 3.566):
            opening(self, 5.449, 0.096, z, 3.467, 2.722, 3, 2, CHARCOAL)
        self.box(5.481, -0.218, 2.986, 3.552, 0.511, 0.752, aluminium, "paint")
        for z in (1.866, 4.916):
            self.box(5.517, -0.344, z, 3.533, 0.122, 0.258, BLACK, "paint")
        # Sloping white fascia and the broad soffit over the sheltered end.
        for x1, x2, z1, z2 in [
            (corner - 0.289, -2.48, 7.474, 7.474),
            (-2.48, 3.587, 7.474, 8.229),
            (3.587, 7.641, 8.229, 8.229),
        ]:
            for dz, colour in [(0, IVORY), (0.712, WHITE)]:
                self.poly(
                    [
                        (x1, -1.486, z1 + dz),
                        (x2, -1.486, z2 + dz),
                        (x2, 0.111, z2 + dz),
                        (x1, 0.111, z1 + dz),
                    ],
                    colour,
                    "paint",
                )
            for dz, h, colour in [(0, 0.713, IVORY), (0.574, 0.163, WHITE)]:
                self.poly(
                    [
                        (x1, -1.492 - dz * 0.047, z1 + dz),
                        (x2, -1.492 - dz * 0.047, z2 + dz),
                        (x2, -1.492 - dz * 0.047, z2 + dz + h),
                        (x1, -1.492 - dz * 0.047, z1 + dz + h),
                    ],
                    colour,
                    "paint",
                )
        self.box(5.214, -0.035, 7.868, 4.413, 0.161, 0.443, CHARCOAL, "paint")
        self.box(7.572, -0.716, 8.227, 0.146, 1.578, 0.724, IVORY, "paint")
        tube(
            self,
            6.319,
            -1.046,
            [
                (-0.16, 0.246),
                (0.608, 0.246),
                (0.691, 0.194),
                (7.966, 0.194),
                (8.166, 0.286),
                (8.286, 0.286),
            ],
            WHITE,
            16,
        )
        for x in np.linspace(-7.307, -0.331, 7):
            g = self.surface(x, -1.442)
            tube(
                self,
                x,
                -1.442,
                [(g - 0.16, 0.078), (g + 0.948, 0.078), (g + 1.005, 0.067)],
                (155, 157, 152),
                10,
            )
        length = self.run(7)
        end = length / 2
        self.box(end - 11.781, -0.105, 3.046, 24.148, 0.354, 4.702, blue, "paint")
        self.box(end - 11.402, -0.187, 7.465, 25.794, 0.559, 0.709, IVORY, "paint")
        self.box(end - 11.402, -0.236, 8.038, 25.878, 0.615, 0.172, WHITE, "paint")
        for i in range(12):
            x = end - 2.227 - 4.816 * i
            if i != 1:
                opening(self, x, 0.166, b + 0.094, 4.226, 2.604, 4, 3, aluminium)
            if i == 1:
                self.box(x, -0.121, 0.045, 4.827, 0.331, 3.028, panel, "brick")
                x = end - 4.842
                self.box(x, -0.448, 3.021, 3.448, 1.044, 4.486, CHARCOAL, "paint")
                opening(self, x, 1.016, 4.104, 3.187, 3.218, 3, 3, aluminium)
                for side in (-1, 1):
                    self.angles.append((side * pi / 2, x + side * 1.708, -0.644))
                    opening(self, 0, 0.028, 4.191, 0.557, 3.028, 1, 3, aluminium)
                    self.angles.pop()
                self.box(x, -0.606, 3.014, 3.743, 1.296, 1.078, IVORY, "paint")
                self.box(x, -0.609, 7.269, 3.753, 1.374, 0.168, IVORY, "paint")
            elif i >= 5:
                for z in (4.262, 8.281):
                    opening(self, x, 0.152, z, 3.567, 2.351, 3, 2, aluminium)
            elif i >= 2:
                opening(self, x, 0.354, 4.131, 3.573, 2.446, 3, 2, aluminium)
            if i == 1:
                x = end - 7.043
            if i < 5:
                self.box(x - 2.402, -0.112, 0.024, 0.636, 0.416, 3.061, panel, "brick")
        for j, c in enumerate((NAVY, (188, 81, 41), WINE)):
            x = end - 0.814 - j * 1.412
            self.box(x, -0.281, 1.105, 1.361, 0.034, 0.847, c, "paint")
            for h in (1.38, 1.56):
                self.box(x, -0.314, h, 0.782, 0.035, 0.036, IVORY, "paint")
        self.box(end - 2.227, -0.132, 6.836, 4.491, 0.421, 0.703, IVORY, "paint")
        self.box(end - 1.313, -0.358, 5.977, 0.196, 0.142, 0.224, RED, "paint")
        for x in [end - 1.658, end - 0.103]:
            self.box(x, -0.434, -0.102, 0.051, 0.068, 1.322, IRON, "paint")
        logo(
            self,
            "COLEMAN STREET",
            end - 0.878,
            0.537,
            1.069,
            1.682,
            0.337,
            BLACK,
            IVORY,
        )
        self.angles.pop()
        self.georgian_house()

    def georgian_house(self):
        # Listed No 153. Both ridges and the two tall stacks are separate
        # in the EA survey, south of the retained college polygon.
        red = (135, 68, 52)
        tile = (111, 80, 64)
        x0, x1 = 7.306, 18.573
        front = 1.167
        w = x1 - x0
        mid = (x0 + x1) / 2
        self.box(mid, 6.182, -0.236, w, 10.03, 7.536, red, "brick")
        for ridge in (3.675, 8.69):
            for side in (-1, 1):
                y = ridge + side * 2.508
                self.poly(
                    [
                        (x0, ridge, 9.562),
                        (x1, ridge, 9.562),
                        (x1, y, 7.294),
                        (x0, y, 7.294),
                    ],
                    tile,
                    "tile",
                )
            for x in (x0, x1):
                self.poly(
                    [
                        (x, ridge - 2.512, 7.284),
                        (x, ridge, 9.572),
                        (x, ridge + 2.512, 7.284),
                    ],
                    red,
                    "brick",
                )
            self.box(mid, ridge, 9.482, w, 0.196, 0.126, tile, "tile")
            self.box(8.91, ridge, 8.572, 0.794, 1.263, 2.748, red, "brick")
            self.box(8.91, ridge, 11.212, 0.881, 1.37, 0.175, BUFF, "brick")
            self.box(8.91, ridge, 11.372, 0.947, 1.433, 0.084, STONE, "stone")
        for x in (11.045, 16.312):
            self.box(x, 2.694, 7.882, 1.063, 1.227, 0.928, CHARCOAL, "paint")
            opening(self, x, -2.041, 8.041, 0.815, 0.659, 2, 1, FRAME)
            self.box(x, 2.657, 8.773, 1.193, 1.333, 0.123, SLATE, "tile")
        self.angles.append((0, 0, front))
        self.box(mid, 0.12, 7.235, w, 0.303, 0.776, red, "brick")
        for z, s, h, c in [
            (0.628, 0.143, 0.183, HEATH),
            (4.109, 0.131, 0.183, HEATH),
            (7.128, 0.179, 0.113, HEATH),
            (7.373, 0.242, 0.108, HEATH),
            (7.986, 0.087, 0.091, STONE),
        ]:
            self.box(mid, -s * 0.496, z, w + 0.094, s + 0.042, h, c, "brick")
        for x in np.arange(x0 + 0.095, x1, 0.206):
            self.box(x, -0.105, 7.228, 0.094, 0.195, 0.16, red, "brick")
        for i, x in enumerate((9.116, 11.553, 14.149, 16.823)):
            for j, (z, h) in enumerate(((1.326, 2.202), (4.619, 1.966))):
                if i == 2 and j == 0:
                    continue
                opening(self, x, 0.057, z, 1.096, h, 1, 2, WHITE)
                self.box(x, -0.149, z - 0.105, 1.392, 0.288, 0.105, WHITE, "paint")
                self.box(
                    x, -0.05, z + h + 0.089, 1.426, 0.114, 0.169, (154, 85, 66), "brick"
                )
        entry = 14.149
        self.box(entry, -0.073, 0.984, 1.318, 0.175, 2.176, (31, 41, 40), "paint")
        for side in (-1, 1):
            for z in (1.093, 2.057):
                self.box(
                    entry + side * 0.303, -0.181, z, 0.487, 0.051, 0.836, BLACK, "paint"
                )
            for dx, y, s in [(0.723, -0.116, 0.204), (0.842, -0.188, 0.098)]:
                self.box(entry + side * dx, y, 0.942, s, 0.254, 2.828, IVORY, "paint")
            self.box(
                entry + side * 0.743, -0.219, 3.534, 0.583, 0.433, 0.156, WHITE, "paint"
            )
            for dz in (0, 0.106):
                self.poly(
                    [
                        (entry, -0.419, 4.199 + dz),
                        (entry + side * 1.167, -0.419, 3.602 + dz),
                        (entry + side * 1.167, -0.419, 3.486 + dz),
                        (entry, -0.419, 4.083 + dz),
                    ],
                    IVORY,
                    "paint",
                )
        self.box(entry, -0.162, 3.037, 1.481, 0.271, 0.102, WHITE, "paint")
        for a, b in zip(np.linspace(0, pi, 17)[:-1], np.linspace(0, pi, 17)[1:]):

            def fan(t, r, y):
                return (entry + r * cos(t), y, 3.133 + r * sin(t))

            self.poly(
                [(entry, -0.134, 3.133), fan(a, 0.599, -0.134), fan(b, 0.599, -0.134)],
                DARK,
                "glass",
            )
            self.poly(
                [
                    fan(a, 0.598, -0.259),
                    fan(b, 0.598, -0.259),
                    fan(b, 0.737, -0.259),
                    fan(a, 0.737, -0.259),
                ],
                WHITE,
                "paint",
            )
        for j in range(4):
            self.box(
                entry,
                -0.187 - j * 0.316,
                0.139,
                1.792,
                0.396,
                0.884 - j * 0.177,
                STONE,
                "stone",
            )
        self.angles.pop()
        self.angles.append((pi / 2, x1, 0))
        for y in (2.654, 6.174, 9.721):
            opening(self, y, 0.073, 4.639, 1.047, 1.893, 1, 2, FRAME)
        for y in (1.45, 5.283):
            tube(self, y, -0.082, [(-0.081, 0.061), (7.486, 0.061)], CHARCOAL)
        self.angles.pop()
        for left, right in [(7.501, 13.129), (15.143, 18.491)]:
            self.box(
                (left + right) / 2,
                -0.556,
                0.045,
                right - left,
                0.284,
                0.446,
                HEATH,
                "brick",
            )
            for x in (left, right):
                self.box(x, -0.556, 0.018, 0.348, 0.412, 1.647, red, "brick")
                self.box(x, -0.556, 1.656, 0.39, 0.438, 0.077, STONE, "stone")
            for x in np.arange(left + 0.216, right - 0.195, 0.137):
                self.box(x, -0.568, 0.45, 0.026, 0.033, 1.126, GREEN, "paint")
            for z in (0.612, 1.398):
                self.box(
                    (left + right) / 2,
                    -0.568,
                    z,
                    right - left,
                    0.063,
                    0.048,
                    GREEN,
                    "paint",
                )

    def college_corner(self):
        # The white gable faces St Mary Street. The brick wing returns
        # towards the college and has its own smaller projecting gable.
        b = self.base
        z = 8.312
        self.box(0, -0.089, b - 0.391, 8.468, 0.218, z - b + 0.485, WHITE, "paint")
        self.gable_panel(0, 0.258, z + 0.059, 8.661, 2.204, IVORY, SLATE)
        for sign in (-1, 1):
            self.poly(
                [
                    (0, -0.304, 10.581),
                    (4.368 * sign, -0.304, 8.349),
                    (4.368 * sign, 5.273, 8.349),
                    (0, 5.273, 10.581),
                ],
                SLATE,
                "tile",
            )
        # The upper oriel turns across the corner of the end wall.
        self.box(-0.922, -0.457, 2.943, 2.658, 0.866, 4.867, IVORY, "paint")
        self.box(-0.922, -0.517, 7.796, 2.813, 1.034, 0.177, WINE, "paint")
        for j in range(3):
            h = b + 0.822 + 2.572 * j
            if j < 2:
                for x in (-3.166, 1.996):
                    opening(self, x, 0.303, h, 1.014, 1.281, 1, 2, FRAME)
            opening(self, -0.922, 0.923 if j else 0.297, h, 2.171, 1.423, 2, 2, FRAME)
            if j:
                for sign in (-1, 1):
                    self.angles.append((sign * pi / 2, -0.922 + sign * 1.329, -0.562))
                    opening(self, 0, 0.017, h, 0.514, 1.417, 1, 2, FRAME)
                    self.angles.pop()
        self.ring(1.721, -0.329, 6.857, 0.052, 0.441, NAVY)
        self.ring(1.721, -0.357, 6.857, 0.425, 0.553, ASH)
        self.ring(1.721, -0.382, 6.857, 0.537, 0.638, CLAY)
        self.box(1.721, -0.399, 6.422, 0.053, 0.064, 0.887, WHITE)
        self.box(1.721, -0.398, 6.834, 0.876, 0.066, 0.047, WHITE)
        for j in np.linspace(-4.204, 4.242, 53):
            self.box(j, -1.238, b - 0.157, 0.029, 0.034, 1.121, WINE)
        for h in (0.187, 0.922):
            self.box(0, -1.238, b + h, 8.481, 0.058, 0.049, WINE)
        for i in (0, 4):
            w = self.run(i)
            for j in range(3):
                for a in (-1, 1) if w > 4 else (0,):
                    self.sash(a * 1.647, b + 0.654 + j * 2.567, 1.364, 1.354)
            self.angles.pop()

        width = self.run(5)
        for h in (0.122, 2.422, 5.289):
            self.box(
                0, -0.058, h, width, 0.167, 0.167 if h > 4 else 0.327, BUFF, "brick"
            )
        for x in (-3.636, 3.641):
            for j in range(3):
                opening(
                    self, x, 0.163, b + 0.683 + j * 2.574, 1.208, 1.487, 1, 2, FRAME
                )
        self.box(0, -0.297, 2.657, 1.934, 0.706, 5.931, IVORY, "paint")
        self.gable_panel(0, 0.772, 8.572, 2.201, 0.94, IVORY, WINE)
        self.box(0, -0.092, -0.112, 2.201, 0.212, 2.947, BLACK, "paint")
        for j in (1, 2):
            opening(self, 0, 0.739, b + 0.718 + j * 2.574, 1.694, 1.423, 2, 2, FRAME)
        opening(self, 0, 0.237, b + 0.174, 1.522, 2.169, 2, 2, DARK)
        self.angles.pop()

    def coleman_front(self):
        # Front wall sits behind the canopies and roof edge. Keep the
        # audited roof outline and the red rail on the forecourt boundary.
        homes = self.number == "05561"
        b = self.base
        rail = (144, 40, 53)
        cream = (221, 212, 189)
        inset = 0.739 if homes else 0.837
        self.angles.append((0, 0, inset))
        if homes:
            bays = (-0.571, 5.037)
            for z in (2.853, 5.461):
                self.box(0, -0.027, z, 12.534, 0.11, 0.109, BUFF, "brick")
            for x in (-5.115, -3.036, 1.413, 3.123):
                for z in (0.659, 3.287, 5.911):
                    opening(self, x, 0.107, b + z, 1.042, 1.453, 1, 2, FRAME)
            for x in bays:
                opening(self, x, 0.147, b + 0.614, 1.271, 1.461, 1, 2, WHITE)
                self.box(x, -0.392, 2.622, 1.628, 0.862, 5.563, cream, "paint")
                for z in (3.254, 5.939):
                    opening(self, x, 0.864, z, 1.372, 1.526, 1, 2, FRAME)
                    for side in (-1, 1):
                        self.angles.append((side * pi / 2, x + side * 0.806, -0.422))
                        opening(self, 0, 0.012, z, 0.517, 1.526, 1, 2, FRAME)
                        self.angles.pop()
                self.box(x, -0.409, 8.019, 1.688, 0.966, 0.151, IVORY, "paint")
                self.gable_panel(x, 0.897, 8.079, 1.871, 0.857, IVORY, rail)
                for side in (-1, 1):
                    self.poly(
                        [
                            (x, -1.024, 8.986),
                            (x + side * 0.973, -1.024, 8.105),
                            (x + side * 0.973, 1.644, 8.105),
                            (x, 1.644, 8.986),
                        ],
                        SLATE,
                        "tile",
                    )
            self.box(0, -0.706, 7.984, self.width, 0.291, 0.116, rail, "paint")
        else:
            # Narrower, lower continuation beside the cream return.
            for x in (-2.382, 0.022, 2.355):
                for z in (3.962, 6.278):
                    opening(self, x, 0.103, z, 1.274, 1.271, 2, 2, FRAME)
                if x:
                    opening(self, x, 0.134, 0.732, 1.284, 1.422, 2, 2, WHITE)
                else:
                    self.door_leaf(0, b, WINE, True)
            self.box(0, -0.474, 3.558, 7.084, 1.071, 0.283, HEATH, "brick")
            self.box(0, -0.989, 3.771, 7.147, 0.155, 0.073, CHARCOAL, "paint")
        self.angles.pop()
        sides = (
            [(-self.width / 2, self.width / 2)]
            if homes
            else [(-3.498, -0.792), (0.792, 3.607)]
        )
        for a, c in sides:
            for j in (0.144, 0.931):
                self.box((a + c) / 2, 0.032, b + j, c - a, 0.061, 0.053, rail, "paint")
            for k, x in enumerate(
                np.linspace(a + 0.038, c - 0.038, round((c - a) / 0.156))
            ):
                if k % 9 == 0:
                    self.box(x, 0.032, b - 0.324, 0.058, 0.069, 1.324, rail, "paint")
                else:
                    self.box(x, 0.032, b + 0.148, 0.021, 0.037, 0.794, rail, "paint")
        if homes:
            # The green standard stands just inside the kerb in both views.
            x = -2.623
            g = self.surface(x, -0.473)
            tube(
                self,
                x,
                -0.473,
                [
                    (g - 0.28, 0.112),
                    (g + 0.62, 0.112),
                    (g + 1.07, 0.087),
                    (8.968, 0.047),
                ],
                GREEN,
                10,
            )
            self.box(x, -1.086, 8.966, 0.068, 1.268, 0.065, GREEN, "paint")
            self.box(x, -1.574, 8.898, 0.298, 0.728, 0.123, GREEN, "paint")
            self.box(x, -1.574, 8.876, 0.241, 0.67, 0.051, WHITE, "paint")

    def dwellings(self):
        b, w, n = self.base, self.width, self.number
        if n in ("05561", "93844"):
            self.coleman_front()
            return
        if n == "05603":
            self.college_corner()
            return
        if self.style == "twin":
            self.box(
                1.921,
                -0.069,
                b - 0.696,
                5.489,
                0.168,
                self.eave - b + 0.761,
                IVORY,
                "paint",
            )
            self.gable_panel(-2.814, 0.152, self.eave, 3.794, 1.77, HEATH, SLATE)
            self.gable_panel(1.951, 0.152, self.eave, 5.46, 2.019, IVORY, SLATE)
            for h in (b + 3.613, b + 6.473, b + 9.332):
                self.sash(-2.729, h, 1.084, 1.592, DARK)
                self.sash(1.961, h, 1.288, 1.526, DARK)
            self.box(-2.711, -0.093, b - 0.431, 3.153, 0.293, 3.451, DARK, "paint")
            self.display(2.522, 3.934, CHARCOAL, "-", shutter=True)
            self.door_leaf(-0.202, b, HEATH)
            return
        if self.style == "hyde":
            for a in (-1, 1):
                x = 5.214 * a
                self.box(
                    x,
                    -0.321,
                    b - 0.278,
                    6.313,
                    0.735,
                    self.eave - b + 0.293,
                    CLAY,
                    "brick",
                )
                self.gable_panel(x, 0.713, self.eave, 6.383, 1.824, CLAY, GREEN)
                for z in (b + 4.274, b + 7.992):
                    for dx in (-1.459, 1.459):
                        opening(self, x + dx, 0.782, z, 1.953, 2.523, 2, 2, GREEN)
                self.angles.append((0, 0, -0.721))
                self.display(x, 6.163, GREEN, "-", a)
                self.angles.pop()
                for z in (b + 3.5, b + 7.063, b + 11.228):
                    self.box(x, -0.71, z, 6.401, 0.162, 0.181, ASH, "stone")
            for z in (b + 3.852, b + 6.522, b + 9.256):
                for x in (-10.1, 0, 10.1):
                    self.sash(x, z, 1.656, 1.551, GREEN, 2)
            self.door_leaf(0, b, GREEN, True)
            return
        floors = 4 if self.eave - b > 10 else 3
        self.upper(b + 2.712, floors - 1)
        for j in range(max(1, self.count - 1)):
            x = -w * 0.5 + (j + 0.531) * w / self.count
            self.sash(x, b + 0.818, min(1.482, w / self.count * 0.51), 1.223)
        self.door_leaf(w * 0.5 - 0.747, b, self.sign, True)
        if n == "81225":
            for i in (0, 1):
                self.width = self.run(i)
                self.count = 2 if self.width > 4 else 1
                self.upper(b, 3)
                self.angles.pop()
            self.width = w

    def parade(self):
        b = self.base
        for x in (-13.493, -8.375, -3.296, 1.797):
            self.angles.append((0, x, 0))
            self.sash(0, b + 3.822, 1.91, 1.538, FRAME, 2, 1)
            self.sash(0, b + 6.443, 1.91, 1.511, FRAME, 2, 1)
            opening(self, 0, 0.137, b + 0.668, 2.033, 1.567, 2, 1, FRAME)
            self.door_leaf(1.763, b, WHITE, True)
            self.angles.pop()
        for x in (7.034, 12.748):
            self.box(x, -0.541, b + 3.213, 4.668, 1.184, 5.608, CHARCOAL, "paint")
            self.gable_panel(x, 1.157, b + 8.821, 4.921, 1.745, IVORY, SLATE)
            for j in (3.451, 6.613):
                opening(self, x, 1.181, b + j, 4.158, 1.853, 5, 1, HEATH)
            for dx in (-1.991, -1, 0, 1, 1.991):
                self.box(x + dx, -1.162, b + 5.441, 0.111, 0.138, 1.051, HEATH, "paint")
        self.display(9.886, 11.972, NAVY, "-", shutter=True)
        self.box(9.886, -0.563, b + 2.643, 11.926, 0.294, 0.478, BUFF, "paint")
        self.box(-4.36, -0.139, b - 0.471, 0.175, 0.277, 9.217, IRON, "paint")

    def plume(self):
        # Two distinct facades. Street entrance, clipped corner and market face.
        b = self.base

        def mullions(x, z, panes, small=False):
            span = panes * 0.528
            opening(self, x, 0.126, z, span, 1.004 if small else 1.25, panes, 1, TRIM)
            self.box(x, -0.274, z + 0.842, span, 0.087, 0.081, TRIM, "ashlar")
            self.box(
                x,
                -0.146,
                z + (1.066 if small else 1.323),
                span + 0.226,
                0.309,
                0.104,
                TRIM,
                "ashlar",
            )
            self.box(x, -0.178, z - 0.154, span + 0.293, 0.332, 0.128, TRIM, "stone")

        def oak(x):
            self.door_leaf(x, b, (67, 39, 31))
            for dx in (-0.632, 0.632):
                self.box(x + dx, -0.11, b - 0.331, 0.225, 0.273, 2.591, TRIM, "stone")
            self.box(x, -0.135, b + 2.017, 1.521, 0.318, 0.276, TRIM, "stone")

        def peak(x, w, z):
            self.gable_panel(x, 0.281, z, w, 1.862, STONE, TRIM)
            self.box(x, -0.262, z + 1.787, 0.137, 0.198, 0.306, TRIM, "stone")
            tube(
                self,
                x,
                -0.26,
                [(z + 2.041, 0.127), (z + 2.165, 0.157), (z + 2.288, 0.038)],
                TRIM,
                8,
                "stone",
            )

        def stack(x, y, h):
            self.box(x, y, h - 2.425, 0.613, 0.797, 2.293, STONE, "stone")
            self.box(x, y, h - 0.199, 0.773, 0.951, 0.263, TRIM, "stone")
            self.box(x, y, h + 0.042, 0.58, 0.85, 0.165, STONE, "stone")

        self.box(0, -0.132, b + 3.418, self.width, 0.314, 0.224, TRIM, "stone")
        self.box(0, -0.111, b + 6.177, self.width, 0.357, 0.187, TRIM, "stone")
        oak(-2.87)
        mullions(-1.009, b + 1.018, 3)
        mullions(2.066, b + 1.022, 2)
        for x, panes in ((-2.816, 1), (-1.009, 3), (2.101, 2)):
            mullions(x, b + 4.178, panes)
        logo(self, self.label, 0.011, 0.365, b + 3.123, 4.258, 0.429, IVORY, WINE)
        self.box(0, -0.732, b + 4.217, 0.091, 1.424, 0.085, DARK, "paint")
        self.box(0, -1.116, b + 3.335, 0.116, 0.744, 0.92, WINE, "paint")
        stack(-2.116, 2.173, 8.847)
        w = self.run(1)
        self.box(0, -0.089, b + 4.996, w, 0.311, 1.43, STONE, "stone")
        oak(0)
        mullions(0, b + 4.14, 2, True)
        peak(0, w, b + 6.324)
        self.angles.pop()
        w = self.run(2)
        for z in (3.347, 6.123):
            self.box(0, -0.088, b + z, 13.02, 0.216, 0.182, TRIM, "stone")
        for x, k in [(-5.317, 5), (-0.43, 4), (3.115, 2)]:
            mullions(x, b + 1.026, k)
            mullions(x, b + 4.173, k)
        for x in (-3.155, 1.893):
            oak(x)
        self.box(-0.412, -0.117, b + 3.573, 4.238, 0.286, 2.968, STONE, "stone")
        # Projected mullions stand proud of the stone gable.
        self.angles.append((0, -0.412, -0.235))
        mullions(0, b + 4.082, 4)
        peak(0, 4.283, b + 6.232)
        self.angles.pop()
        self.box(-0.412, -0.199, b + 2.745, 4.085, 0.387, 0.526, WINE, "paint")
        logo(self, self.label, -0.412, 0.443, b + 3.016, 3.723, 0.363, IVORY, None)
        for x in (-4.045, 3.857):
            stack(x, 0.53, 8.819)
            g = self.surface(x, -1.742)
            tube(
                self,
                x,
                -1.742,
                [
                    (g - 0.095, 0.133),
                    (g + 0.065, 0.271),
                    (g + 0.294, 0.327),
                    (g + 0.491, 0.286),
                    (g + 0.596, 0.173),
                    (g + 0.631, 0.047),
                ],
                ASH,
                12,
                "stone",
            )
        for x in (-5.339, -4.625):
            g = self.surface(x, -1.465)
            for a in (-0.379, 0.379):
                self.box(x, -1.465 + a, g - 0.261, 0.06, 0.059, 1.083, IRON, "paint")
            self.box(x, -1.465, g + 0.798, 0.065, 0.825, 0.059, IRON, "paint")
        self.angles.pop()

    def ascupart_bay(self, x, w, base):
        # Sash over the fascia with glazed cheeks, rebated caps and
        # contrasting quoin blocks. Shared by the two taller ends.
        inner = w - 0.863
        self.box(x, -0.408, base, w - 0.796, 0.914, 2.722, IVORY, "paint")
        opening(self, x, 0.874, base + 0.214, inner - 0.181, 2.274, 1, 2, FRAME)
        for side in (-1, 1):
            self.angles.append((side * pi / 2, x + side * (w - 0.796) / 2, -0.449))
            opening(self, 0, 0.018, base + 0.214, 0.551, 2.27, 1, 2, WHITE)
            self.angles.pop()
        for z, dx, d, h in (
            (-0.06, -0.173, 1.019, 0.172),
            (2.615, -0.176, 1.063, 0.135),
            (2.732, 0.076, 1.121, 0.116),
        ):
            self.box(x, -d * 0.483, base + z, w + dx, d, h, IVORY, "paint")

    def ascupart(self):
        n = self.number
        b = self.base
        if n == "93851":
            # UPRN 100060733934 and the low roof abut Bigland.
            x = 0.542
            w = self.width + 1.079
            self.box(x, -0.073, b - 0.561, w, 0.362, 3.778, WHITE, "paint")
            opening(self, x + 0.587, 0.244, b + 0.878, w - 1.642, 1.604, 2, 1, WHITE)
            opening(self, x - 1.909, 0.269, b + 0.083, 1.024, 2.372, 1, 1, WHITE)
            self.box(x, -0.151, b + 3.113, w, 0.721, 0.948, IVORY, "paint")
            logo(
                self,
                "MASTER FRYERS",
                x,
                0.532,
                b + 3.741,
                w - 0.234,
                0.477,
                GREEN,
                None,
            )
            logo(
                self,
                "KEBABS   FISH AND CHIPS",
                x,
                0.527,
                b + 3.323,
                w - 0.683,
                0.223,
                GREEN,
                None,
            )
            self.box(x, -0.143, b + 4.224, w - 0.167, 0.276, 0.441, FRAME, "paint")
            for j in range(10):
                self.box(
                    x - 2.16 + j * 0.474,
                    -0.298,
                    b + 4.266,
                    0.388,
                    0.044,
                    0.304,
                    ASH if j in (1, 2, 5, 8, 9) else IVORY,
                    "paint",
                )
            for side in (-1, 1):
                self.angles.append((side * pi / 2, x - 2.494, -0.724))
                logo(self, "FISH", 0, 0.11, b + 3.72, 0.795, 0.362, DARK, IVORY)
                logo(self, "CHIPS", 0, 0.11, b + 3.393, 0.795, 0.311, DARK, IVORY)
                self.angles.pop()
            # Four cycle stands, litter and utility cases beside the bakery.
            for ax in (-0.988, 0.067, 1.448, 2.366):
                g = self.surface(ax, -2.417)
                for y in (-1.941, -2.914):
                    tube(self, ax, y, [(g - 0.136, 0.029), (g + 0.816, 0.029)], IRON, 7)
                self.box(ax, -2.425, g + 0.784, 0.059, 1.014, 0.056, IRON, "paint")
            for x, c, h in [(-2.667, GREEN, 1.103), (-2.225, CHARCOAL, 0.904)]:
                g = self.surface(x, -2.884)
                self.box(x, -2.884, g - 0.084, 0.346, 0.53, h + 0.091, c, "paint")
                self.box(x, -2.884, g + h, 0.386, 0.543, 0.067, c, "paint")
            return
        if n == "93762":
            # The takeaway's right pier and canopy cross the next ID seam.
            x = 1.063
            w = 4.472
            self.box(x, 0.111, 3.431, w, 0.442, 4.246, CLAY, "brick")
            for side in (-1, 1):
                for j in range(10):
                    self.box(
                        x + side * (w / 2 - 0.143),
                        -0.162,
                        3.785 + j * 0.361,
                        0.442 if j % 2 == 0 else 0.289,
                        0.194,
                        0.353,
                        IVORY,
                        "paint",
                    )
            for z, d, c in [
                (7.277, 0.533, IVORY),
                (7.551, 0.724, WHITE),
                (7.699, 0.756, ASH),
            ]:
                self.box(x, -d * 0.42, z, w + 0.13, d, 0.162, c, "paint")
            self.ascupart_bay(x, 2.889, 4.051)
            self.box(x, -0.122, b - 0.366, w, 0.281, 3.311, (194, 175, 154), "stone")
            opening(self, x + 0.027, 0.285, b + 0.786, 2.005, 1.644, 2, 1, IVORY)
            opening(self, x - 1.508, 0.334, b + 0.089, 0.956, 2.341, 1, 1, IVORY)
            self.box(x + 1.591, -0.296, b - 0.118, 1.004, 0.199, 2.692, BLACK, "paint")
            self.box(x, -0.189, b + 2.51, w, 0.778, 1.235, IVORY, "paint")
            logo(
                self,
                "CHINA WOK",
                x,
                0.673,
                b + 2.988,
                w - 0.116,
                0.703,
                (246, 220, 143),
                (191, 44, 35),
            )
            self.box(x, -0.367, b + 3.812, w, 0.976, 0.093, HEATH, "brick")
            for side in (-1, 1):
                self.angles.append((side * pi / 2, x + 1.762, -1.022))
                logo(self, "CHINA WOK", 0, 0.074, b + 3.831, 1.212, 0.706, CORN, WINE)
                self.angles.pop()
            return
        if n == "93852":
            x = 0.543
            w = self.width - 1.069
            self.box(x, -0.088, b - 0.138, w, 0.313, 3.577, DARK, "paint")
            opening(self, x, 0.224, b + 0.237, w - 0.491, 2.239, 2, 1, BLACK)
            self.box(x, -0.208, b + 2.616, w, 0.683, 1.058, CHARCOAL, "paint")
            logo(
                self, "UNIQUE STYLE", x, 0.573, b + 3.136, w - 0.169, 0.841, ASH, IVORY
            )
            opening(self, x - 0.286, 0.112, b + 4.73, 1.516, 1.788, 3, 1, WHITE)
            self.box(x, -0.053, 7.314, w, 0.184, 0.529, (201, 185, 158), "paint")
            self.box(x, -0.122, 7.808, w, 0.241, 0.073, CHARCOAL, "paint")
            tube(self, x + 0.614, -0.238, [(7.591, 0.019), (8.737, 0.021)], IRON, 6)
            self.ring(x + 0.614, -0.259, 8.363, 0.012, 0.299, ASH)
            return
        # The blue left section has a single upper sash, a service leaf
        # and a pale shutter. Continue Atlantic's long head without a second name.
        from match_queens import BLUE

        w = self.width
        self.box(0, -0.085, b - 0.339, w, 0.288, 3.141, BLUE, "paint")
        self.box(-1.686, -0.276, b - 0.271, 0.962, 0.106, 2.764, NAVY, "paint")
        self.box(
            0.562, -0.269, b - 0.241, 3.291, 0.153, 2.762, (112, 143, 158), "paint"
        )
        for z in np.arange(0.101, 2.463, 0.159):
            self.box(0.562, -0.365, b + z, 3.287, 0.057, 0.031, (73, 108, 134), "paint")
        self.box(0, -0.287, 2.291, w, 0.636, 1.327, BLUE, "paint")
        for x in (-2.273, -1.036, 2.292):
            self.box(x, -0.294, b - 0.232, 0.126, 0.321, 2.588, WHITE, "paint")
        self.box(0, -0.156, 3.569, w, 0.358, 3.691, IVORY, "paint")
        opening(self, -0.073, 0.361, 4.013, 1.963, 1.786, 2, 2, WHITE)
        self.box(0, -0.197, 5.876, w, 0.566, 1.942, BLUE, "paint")

    def baker(self):
        w = self.width
        b = self.base
        self.box(0, -0.143, b - 0.264, w, 0.325, 3.807, TEAL, "paint")
        opening(self, -0.74, 0.398, b + 0.616, 3.301, 1.723, 1, 1, TEAL)
        self.box(-0.74, -0.471, b + 1.203, 3.336, 0.278, 0.085, TEAL, "paint")
        for y in (0.844, 1.512):
            for i in range(7):
                self.box(
                    -2.131 + i * 0.463,
                    -0.574,
                    b + y,
                    0.319,
                    0.091,
                    0.137,
                    (186, 133, 68),
                    "paint",
                )
        self.door_leaf(1.791, b, TEAL, True)
        opening(self, -0.74, 0.375, b + 2.561, 3.304, 0.556, 3, 1, TEAL)
        opening(self, 1.791, 0.375, b + 2.559, 1.123, 0.586, 1, 1, TEAL)
        for dx in (-0.39, 0, 0.39):
            self.box(1.791 + dx, -0.529, b + 2.794, 0.104, 0.051, 0.135, GOLD, "paint")
        for dx in (-2.591, 1.129, 2.548):
            self.box(dx, -0.176, b - 0.29, 0.211, 0.681, 3.833, TEAL, "paint")
            self.box(dx, -0.269, b + 3.225, 0.247, 0.731, 0.278, DARK, "paint")
        self.box(0, -0.312, b + 3.341, w + 0.263, 0.799, 0.748, TEAL, "paint")
        logo(self, self.label, 0, 0.733, b + 3.716, w - 0.683, 0.571, GOLD, None)
        self.box(0, -0.386, b + 4.022, w + 0.493, 0.952, 0.116, DARK, "paint")
        self.box(0, -0.089, self.eave - 0.377, w, 0.311, 0.27, IVORY, "paint")
        for h in np.arange(4.261, 7.237, 0.367):
            self.box(
                -w * 0.5 + 0.098, -0.086, b + h, 0.346, 0.184, 0.171, IVORY, "paint"
            )
        self.ascupart_bay(0.245, 3.094, b + 4.169)
        span = self.run(2)
        for x in (-6.586, -2.63):
            self.sash(x, b + 4.72, 1.227, 1.653)
        for x in (1.826, 5.681):
            self.sash(x, b + 0.879, 1.113, 1.168)
        logo(
            self,
            "ASCUPART ST",
            span / 2 - 1.117,
            0.141,
            b + 3.916,
            1.803,
            0.219,
            IVORY,
            DARK,
        )
        for dx in (-3, 0, 3):
            self.box(dx, -0.162, b + 0.133, 1.795, 0.381, 0.576, HEATH, "brick")
        self.angles.pop()

    def grocer(self):
        w = self.width
        b = self.base
        self.display(0, w, WINE, "KINGSLAND", 0)
        self.box(0, -0.211, b + 3.336, 2.482, 0.481, 3.023, IVORY, "paint")
        opening(self, 0, 0.496, b + 3.838, 2.213, 2.119, 3, 1, FRAME)
        self.sash(0, b + 6.813, 1.842, 1.496, FRAME, 2)
        self.gable_panel(0, 0.229, self.eave, w, 1.337, IVORY, SLATE)
        self.hood(0, w - 0.051, b + 2.084, 1.483, WINE)
        for x in np.arange(-w * 0.461, w * 0.488, 0.396):
            self.poly(
                [
                    (x, -1.482, b + 2.098),
                    (x + 0.091, -1.482, b + 2.098),
                    (x + 0.091, 0, b + 2.411),
                    (x, 0, b + 2.411),
                ],
                IVORY,
                "paint",
            )
        for i in range(6):
            x = (i - 2.5) * 0.709
            self.box(x, -0.933, b - 0.359, 0.673, 0.847, 1.109, GREEN, "paint")
            self.box(x, -0.933, b + 0.716, 0.69, 0.88, 0.158, CHARCOAL, "paint")
            for a in range(3):
                tube(
                    self,
                    x + (a - 1) * 0.189,
                    -1.171,
                    [(b + 0.851, 0.058), (b + 0.945, 0.099), (b + 1.017, 0.055)],
                    [CORN, RED, (112, 144, 64)][i % 3],
                    6,
                )
        w = self.run(4)
        self.door_leaf(0, b, WINE, True)
        self.band(0, w, WINE, "KINGSLAND")
        opening(self, 0, 0.166, b + 3.831, 1.338, 2.097, 2, 1, FRAME)
        self.angles.pop()
        w = self.run(3)
        self.display(w / 2 - 2.439, 4.875, WINE, "KINGSLAND", 0)
        for x in (1.373, 4.286):
            self.sash(x, b + 4.024, 1.334, 1.706)
            self.sash(x, b + 6.767, 1.215, 1.418)
        self.angles.pop()

    def premier(self):
        w = self.width
        b = self.base
        self.box(-w * 0.5 + 1.156, -0.116, b + 3.187, 2.32, 0.273, 3.03, HEATH, "brick")
        opening(self, -3.607, 0.291, b + 4.018, 1.118, 1.498, 1, 2, FRAME)
        self.display(-3.438, 2.522, PALETTE["purple"], "-", 0, True)
        logo(self, "PREMIER", -3.511, 0.519, b + 2.893, 2.076, 0.402, WHITE, None)
        self.box(-1.19, -0.38, b - 0.328, 2.134, 0.802, 3.139, CORN, "paint")
        opening(self, -1.19, 0.814, b + 0.641, 1.795, 1.626, 2, 1, FRAME)
        self.box(-1.196, -0.377, b + 2.523, 2.506, 0.849, 0.557, CORN, "paint")
        self.door_leaf(1.026, b, WINE, True)
        self.gable_panel(1.026, 0.266, b + 3.284, 2.285, 0.634, IVORY, ASH)
        self.display(3.246, 2.98, WHITE, "-", shutter=True)
        self.box(0, -0.106, self.eave - 0.577, w, 0.329, 0.211, IVORY, "ashlar")
        for i in (-1, 0, 1):
            x = 1.026 + i * 2.289
            self.sash(x, b + 4.417, 1.228, 2.854, DARK)
            for j in (-1, 1):
                self.box(
                    x + j * 0.794,
                    -0.102,
                    b + 4.164,
                    0.243,
                    0.313,
                    3.462,
                    IVORY,
                    "ashlar",
                )
            self.box(x, -0.11, b + 7.598, 1.944, 0.429, 0.21, TRIM, "stone")
            if i == 0:
                self.gable_panel(x, 0.316, b + 7.855, 1.934, 0.434, IVORY, ASH)
            else:
                for a, c in zip(np.linspace(0, pi, 13), np.linspace(0, pi, 13)[1:]):
                    self.poly(
                        [
                            (
                                x + r * 0.939 * cos(t),
                                -0.313,
                                b + 7.758 + r * 0.446 * sin(t),
                            )
                            for t, r in ((a, 0.683), (a, 1), (c, 1), (c, 0.683))
                        ],
                        TRIM,
                        "ashlar",
                    )

    def iso(self):
        b = self.base
        for i in (0, 1):
            w = self.run(2) if i else self.width
            for x in (-w * 0.334, 0, w * 0.334):
                self.box(x, -0.093, b - 0.394, 1.945, 0.242, 4.471, IVORY, "paint")
                if i == 0 and x < 0:
                    self.box(x, -0.213, b - 0.232, 1.536, 0.169, 2.639, DARK, "paint")
                    self.box(x, -0.324, b, 0.043, 0.073, 2.368, ASH)
                    opening(self, x, 0.254, b + 2.517, 1.509, 1.264, 1, 1, DARK)
                else:
                    opening(self, x, 0.277, b + 0.791, 1.534, 2.996, 1, 1, CHARCOAL)
            self.box(0, -0.13, b + 4.082, w, 0.315, 1.113, IVORY, "paint")
            self.box(0, -0.129, b + 5.166, w + 0.215, 0.557, 0.153, WHITE, "paint")
            for x in np.arange(-w / 2 + 0.112, w / 2 - 0.022, 0.151):
                self.box(x, -0.307, b + 5.019, 0.067, 0.094, 0.165, ASH, "stone")
            logo(self, "ISOBAR", -w * 0.154, 0.329, b + 4.592, 3.404, 0.625, BUFF, None)
            if i:
                self.angles.pop()

    def dormers(self):
        w = self.width
        b = self.base
        for x in (-3.546, 0, 3.546):
            self.dormer(x, 2.532, 1.357, 0.149)
            if x == 0:
                self.door_leaf(x, b, BLACK, True)
            else:
                opening(self, x, 0.135, b + 0.516, 1.967, 1.524, 3, 2, FRAME)
            opening(self, x, 0.125, b + 3.195, 1.877, 2.047, 3, 2, FRAME)
            for dx in (-1.482, 1.482):
                self.box(x + dx, -0.114, b - 0.211, 0.214, 0.312, 6.53, HEATH, "brick")
        self.box(0, -0.158, b + 5.884, w, 0.416, 1.221, IVORY, "paint")
        self.box(0, -0.228, b + 5.691, w, 0.563, 0.209, ASH, "stone")

    def chippy_row(self):
        n, w, b = self.number, self.width, self.base
        # One upper opening per level across each of four different shops.
        # The red brick unit and the end chippy have markedly different windows.
        x = -0.263 if n == "93781" else 0.106
        top = self.eave - 0.509
        self.box(0, -0.084, self.eave - 0.106, w, 0.269, 0.146, CHARCOAL, "paint")
        for j in range(2):
            h = 1.521 if not j else 1.206
            z = top - h - (0 if j else 2.042)
            if n == "93781":
                opening(self, x, 0.123, z, 1.489, h, 1, 2, FRAME)
            elif n == "93777":
                self.box(x, -0.123, z + h + 0.081, 2.168, 0.316, 0.148, WHITE, "paint")
                opening(self, x - 0.674, 0.131, z, 0.481, h, 1, 1, WHITE)
                opening(self, x + 0.306, 0.132, z, 1.219, h, 1, 1, WHITE)
                self.box(
                    x + 0.306,
                    -0.263,
                    z + h - 0.393,
                    1.224,
                    0.072,
                    0.047,
                    WHITE,
                    "paint",
                )
            else:
                opening(
                    self,
                    x,
                    0.124,
                    z,
                    1.207 if n == "93734" else 1.523,
                    h,
                    2 if n == "93734" else 3,
                    1,
                    FRAME,
                )
                self.box(
                    x,
                    -0.246,
                    z + h - 0.368,
                    1.216 if n == "93734" else 0.54,
                    0.059,
                    0.048,
                    WHITE,
                    "paint",
                )
                if n == "93734":
                    self.box(
                        x, -0.311, z + h - 0.061, 1.301, 0.292, 0.052, WHITE, "paint"
                    )
        tube(
            self,
            -w / 2 + 0.062,
            -0.12,
            [(-0.176, 0.047), (self.eave + 0.046, 0.047)],
            DARK,
            8,
        )
        if n == "93781":
            red = (154, 39, 43)
            self.box(0, -0.072, b - 0.624, w, 0.18, 3.693, IVORY, "paint")
            for side in (-1, 1):
                self.box(
                    side * (w / 2 - 0.133),
                    -0.14,
                    b - 0.517,
                    0.203,
                    0.244,
                    3.17,
                    red,
                    "paint",
                )
            opening(self, -2.434, 0.207, b + 0.133, 0.88, 2.179, 1, 2, FRAME)
            opening(self, -1.367, 0.201, b + 1.066, 0.812, 1.222, 1, 2, FRAME)
            opening(self, 1.062, 0.217, b + 0.533, 3.791, 1.738, 2, 1, FRAME)
            self.box(1.062, -0.358, b + 1.897, 3.816, 0.072, 0.071, WHITE, "paint")
            self.box(0, -0.255, b + 2.476, w, 0.51, 0.967, red, "paint")
            logo(
                self,
                "FISH & CHIPS",
                0,
                0.568,
                b + 2.969,
                w - 0.58,
                0.729,
                WHITE,
                (34, 56, 133),
            )
            for a in (-1, 1):
                self.angles.append((a * pi / 2, w / 2 - 0.166, -0.781))
                logo(self, "FISH", 0, 0.099, b + 3.091, 0.832, 0.302, IVORY, NAVY)
                logo(self, "CHIPS", 0, 0.099, b + 2.791, 0.832, 0.302, IVORY, NAVY)
                self.angles.pop()
            for dx in (-1.307, 1.57):
                for side in (-1, 1):
                    self.box(
                        dx + 0.159 * side,
                        -0.292,
                        b + 3.507,
                        0.175,
                        0.165,
                        0.151,
                        IRON,
                        "paint",
                    )
            return
        if n == "93777":
            self.display(0, w, BLACK, "-", shutter=True)
            for dx, width, title, h in [
                (-1.899, 0.761, "The", 0.321),
                (0, 2.667, "Loaded", 0.513),
                (1.899, 0.851, "Spud", 0.329),
            ]:
                logo(self, title, dx, 0.51, b + 2.859, width, h, WHITE, None)
            self.box(
                2.017, 0.346, self.eave - 0.217, 0.494, 0.587, 1.157, CLAY, "brick"
            )
            tube(
                self,
                2.017,
                0.346,
                [(self.eave + 0.863, 0.11), (self.eave + 1.364, 0.104)],
                BUFF,
            )
            return
        if n == "93734":
            self.display(0, w, BLACK, "-", 0)
            self.box(0, -0.549, b + 2.519, w - 0.059, 0.163, 0.649, WHITE, "paint")
            logo(self, "B fluent", -0.971, 0.645, b + 2.858, 2.326, 0.426, NAVY, None)
            logo(
                self,
                "School of English",
                1.071,
                0.645,
                b + 2.863,
                1.899,
                0.221,
                NAVY,
                None,
            )
            self.box(-1.572, -0.672, b + 2.964, 0.052, 0.051, 0.417, RED, "paint")
            for i in (-1.664, -1.067, 0.976, 1.557):
                self.box(
                    i,
                    -0.418,
                    b + 1.076,
                    0.44,
                    0.036,
                    0.323,
                    FRAME if i < 0 else BUFF,
                    "paint",
                )
            self.box(2.011, -0.161, 3.568, 0.354, 0.436, 0.311, WHITE, "paint")
            return
        self.display(-0.709, w - 1.418, ASH, "-", shutter=True)
        self.box(1.824, -0.103, b - 0.361, 1.412, 0.267, 3.231, WHITE, "paint")
        self.door_leaf(1.784, b, FRAME)
        logo(self, "DOUBLE FIVE", 0, 0.569, b + 2.861, w - 0.012, 0.732, FRAME, NAVY)

    def parish_office(self):
        self.angles.append((0, 0, 1.951))
        pale = (218, 212, 194)
        rail = (40, 39, 37)

        def arch(x, z, r, d, colour):
            for i in range(10):
                a = 0.976 + 1.19 * i / 10
                b = a + 0.119
                self.poly(
                    [
                        (x + s * cos(q), -d, z + s * sin(q))
                        for s, q in [(r, a), (r, b), (r + 0.088, b), (r + 0.088, a)]
                    ],
                    colour,
                    "paint",
                )

        for side in (-1, 1):
            mid = side * 2.721
            for j in (0, 1):
                z = 1.514 + 2.679 * j
                for dx in (-0.428, 0.428):
                    x = mid + dx
                    opening(self, x, 0.079, z, 0.491, 1.714, 1, 1, WHITE)
                    self.box(x, -0.204, z + 1.258, 0.525, 0.042, 0.044, WHITE, "paint")
                    arch(x, z + 1.383, 0.441, 0.226, ASH)
                    arch(x, z + 1.161, 0.957, 0.121, pale)
                    for k in (-0.219, 0, 0.219):
                        self.box(
                            x + k,
                            -0.139,
                            z - 0.145,
                            0.066,
                            0.214,
                            0.179,
                            STONE,
                            "stone",
                        )
            self.box(side * 1.467, -0.051, 1.151, 0.342, 0.143, 6.73, pale, "paint")
            self.box(side * 4.216, -0.072, 1.151, 0.284, 0.178, 6.767, pale, "paint")
        self.box(0, -0.107, 7.854, 8.939, 0.374, 0.174, CHARCOAL, "paint")
        self.box(0, -0.076, 0.933, 1.319, 0.236, 2.294, CHARCOAL, "paint")
        for sign in (-1, 1):
            self.box(sign * 0.733, -0.152, 0.971, 0.182, 0.349, 2.531, WHITE, "paint")
        for z in (1.424, 2.165, 2.836):
            self.box(0, -0.224, z, 0.877, 0.073, 0.392, BLACK, "paint")
        self.box(0, -0.143, 3.393, 1.734, 0.467, 0.155, WHITE, "paint")
        opening(self, 0, 0.091, 3.632, 1.329, 0.445, 3, 1, WHITE)
        self.box(0, -0.146, 4.555, 1.186, 0.186, 0.619, BUFF, "paint")
        logo(self, "135", 0, 0.261, 5.013, 1.066, 0.271, IVORY, NAVY)
        logo(self, "PARISH OFFICE", 0, 0.261, 4.741, 1.066, 0.271, IVORY, NAVY)
        self.ring(0, -0.076, 6.103, 0.011, 0.436, BLACK)
        self.ring(0, -0.123, 6.103, 0.364, 0.616, HEATH)
        self.ring(0, -0.155, 6.103, 0.368, 0.416, STONE)
        self.box(1.531, -0.187, 5.394, 0.226, 0.219, 0.236, RED, "paint")
        self.box(0, -0.035, -1.061, 8.801, 0.197, 2.147, (107, 70, 59), "brick")
        opening(self, -2.587, 0.156, 0.263, 1.38, 0.592, 2, 1, HEATH)
        self.box(2.812, -0.22, 0.372, 2.89, 0.317, 0.646, STONE, "stone")
        self.angles.pop()
        for sign in (-1, 1):
            x = sign * 0.897
            for j in range(6):
                self.box(
                    x,
                    0.164 + j * 0.327,
                    0.049 + 0.155 * j,
                    0.036,
                    0.044,
                    0.968,
                    rail,
                    "paint",
                )
            for side in (-1, 1):
                X = x + side * 0.026
                self.poly(
                    [
                        (X, 0.011, 0.902),
                        (X, 1.882, 1.798),
                        (X, 1.882, 1.862),
                        (X, 0.011, 0.966),
                    ],
                    rail,
                    "paint",
                )
        self.box(0.027, 1.019, -1.179, 1.828, 1.978, 1.184, HEATH, "brick")
        for j in range(6):
            self.box(
                0,
                0.164 + j * 0.327,
                -0.368,
                1.742,
                0.339,
                0.527 + 0.155 * j,
                (167, 82, 59),
                "brick",
            )
        for a, c in ((-4.331, -0.964), (0.966, 4.341)):
            self.box((a + c) / 2, 0.156, -0.861, c - a, 0.289, 0.969, CHARCOAL, "stone")
            for z in (0.367, 1.426):
                self.box((a + c) / 2, 0.113, z, c - a, 0.062, 0.046, rail, "paint")
            for x in np.arange(a, c, 0.145):
                self.box(x, 0.112, 0.064, 0.025, 0.029, 1.519, rail, "paint")
                tube(self, x, 0.112, [(1.541, 0.044), (1.681, 0.006)], rail, 5)
        self.angles.append((pi / 2 - 0.0155, 4.553, 9.933))
        for x in (-5.682, -1.941, 1.972, 5.729):
            for z in (1.538, 4.346):
                opening(self, x, 0.12, z, 0.891, 1.481, 1, 2, FRAME)
        self.box(0, -0.046, -0.389, 15.927, 0.123, 1.491, STONE, "stone")
        self.angles.pop()
        self.angles.append((pi, 0, 18.141))
        for x in (-2.376, 2.376):
            opening(self, x, 0.082, 3.818, 1.092, 1.532, 3, 2, IRON)
            arch(x, 4.581, 1.008, 0.179, ASH)
        self.ring(0, -0.107, 5.183, 0.012, 0.557, ASH)
        self.ring(0, -0.146, 5.183, 0.542, 0.611, IRON)
        self.angles.pop()
        self.run(0)
        for x, c in ((-2.974, NAVY), (2.293, CHARCOAL)):
            self.door_leaf(x, 0.148, c)
        opening(self, -0.965, 0.112, 1.098, 1.021, 0.842, 4, 1, FRAME)
        self.angles.pop()

    def cumberland_house(self):
        # The number plate and left light face the street. The dark base
        # turns down Cumberland Street alongside the exposed brick chimney.
        b = self.base
        for x in (-2.133, 1.961):
            opening(self, x, 0.097, b + 3.274, 1.043, 1.731, 1, 2, WHITE)
            opening(self, x - 0.379, 0.097, b + 0.626, 1.024, 1.352, 1, 2, WHITE)
        self.door_leaf(-1.126, b, BLACK)
        logo(self, "142", -3.342, 0.173, b + 1.853, 0.467, 0.193, NAVY, WHITE)
        self.box(
            0,
            -0.122,
            self.eave - 0.094,
            self.width + 0.041,
            0.269,
            0.119,
            BLACK,
            "paint",
        )
        self.run(5)
        self.box(0, -0.121, self.eave - 0.076, 7.323, 0.271, 0.115, BLACK, "paint")
        self.box(0, 0.041, b + 2.865, 7.302, 0.107, 0.052, ASH, "paint")
        self.angles.pop()
        self.box(-0.613, 3.413, self.high - 0.711, 0.696, 1.054, 1.021, CLAY, "brick")
        self.box(-0.613, 3.413, self.high + 0.241, 0.737, 1.118, 0.143, HEATH, "brick")
        for y in (3.119, 3.403, 3.687):
            tube(
                self,
                -0.613,
                y,
                [(self.high + 0.361, 0.086), (self.high + 0.667, 0.109)],
                BUFF,
                9,
            )

    def shops(self):
        w = self.width
        b = self.base
        n = self.number
        if n in ("93781", "93777", "93734", "93774"):
            self.chippy_row()
            return
        if n == "93846":
            self.cumberland_house()
            return
        if n in ("93851", "93762", "93852", "93842"):
            self.ascupart()
            return
        self.display(0, w, self.sign, self.label, self.hand)
        if self.style == "fish":
            self.upper(levels=1)
            self.run(1)
            self.display(-6.5, 4.386, NAVY, self.label, 1)
            self.sash(-6.33, b + 3.812, 1.236, 1.624)
            self.angles.pop()
        elif self.style == "setback":
            self.angles.append((0, 0, 1.917))
            for z in (b + 3.846, b + 6.134):
                self.sash(0, z, 1.956, 1.433, FRAME, 2)
            self.angles.pop()
            if n in ("93834", "93853"):
                x = -w * 0.404
                self.box(x, -0.756, b + 3.475, 0.132, 1.628, 0.129, BLACK, "paint")
                self.box(
                    x,
                    -1.031,
                    b + 2.852,
                    0.131,
                    1.244,
                    0.656,
                    TEAL if n == "93853" else BLACK,
                    "paint",
                )
                for a in (-1, 1):
                    self.angles.append((a * pi / 2, x, -1.031))
                    logo(
                        self, self.label, 0, 0.083, b + 3.158, 1.207, 0.335, WHITE, None
                    )
                    self.angles.pop()
        elif self.count:
            self.upper(levels=2 if self.eave - b > 7.72 else 1)

    def street(self):
        n = self.number
        if n in ("70495", "34033", "93843", "93745", "09035", "09005"):
            x = self.width * 0.413 if n != "09005" else 3.867
            d = -1.87
            g = self.surface(x, d)
            tube(
                self,
                x,
                d,
                [
                    (g - 0.24, 0.116),
                    (g + 0.9, 0.113),
                    (g + 1.03, 0.082),
                    (g + 5.032, 0.061),
                ],
                GREEN,
                9,
            )
            self.box(x, d - 0.287, g + 4.886, 0.134, 0.684, 0.067, IRON, "paint")
            self.box(x, d - 0.786, g + 4.767, 0.315, 0.716, 0.157, IRON, "paint")
            self.box(x, d - 0.786, g + 4.744, 0.266, 0.634, 0.053, IVORY)
        if n == "93834":
            # Historic photograph corroborated by OSM post box node 1556159289.
            delta = np.array([-444.8, 1182.2]) - self.origin
            x, y = delta @ self.u, delta @ self.v
            g = self.surface(x, y)
            tube(self, x, y, [(g - 0.283, 0.261), (g + 0.274, 0.254)], BLACK, 20)
            tube(
                self,
                x,
                y,
                [
                    (g + 0.256, 0.253),
                    (g + 1.289, 0.253),
                    (g + 1.344, 0.294),
                    (g + 1.395, 0.304),
                    (g + 1.454, 0.101),
                ],
                RED,
                20,
            )
            self.box(x, y - 0.246, g + 1.118, 0.324, 0.041, 0.074, BLACK)
            self.box(x, y - 0.248, g + 0.647, 0.167, 0.041, 0.237, IVORY)
            self.box(
                x + 0.426, y - 0.633, g - 0.174, 0.285, 0.26, 1.305, BLACK, "paint"
            )

    def generate(self):
        self.mass()
        s = self.style
        if s in (
            "plume",
            "baker",
            "grocer",
            "town",
            "market",
            "college",
            "parade",
            "iso",
            "dormers",
            "premier",
            "oriel",
        ):
            getattr(self, s)()
        elif s in ("curve", "elbow", "apartments", "flats", "twin", "hyde"):
            self.dwellings()
        elif s == "parish":
            self.parish_office()
        else:
            self.shops()
        self.street()


def build(m, key):
    plot = Plot(surveyed()[key], REGISTER[key])
    plot.generate()
    for role, parts in plot.parts.items():
        m.parts[role].extend(parts)
