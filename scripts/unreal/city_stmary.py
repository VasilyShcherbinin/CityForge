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
        b = self.base
        w = self.width
        self.box(0, -0.141, b + 2.751, w, 0.356, 4.634, (38, 104, 177), "paint")
        self.box(0, -0.178, self.high - 0.602, w + 0.12, 0.711, 0.653, WHITE, "paint")
        opening(self, 1.227, 0.391, b + 3.011, 5.447, 3.459, 3, 2, IRON)
        opening(self, -3.271, 0.147, b + 0.61, 8.198, 1.976, 3, 1, BLACK)
        self.run(7)
        self.box(
            20.04, -0.094, b + 2.719, 22.034, 0.225, 4.593, (38, 104, 177), "paint"
        )
        self.box(20.04, -0.182, self.high - 0.602, 22.022, 0.563, 0.653, IVORY, "paint")
        for x in np.arange(-27, 30, 4.73):
            opening(self, x, 0.165, b + 0.607, 3.743, 1.97, 3, 1, BLACK)
            opening(self, x, 0.24, b + 4.217, 2.919, 2.071, 3, 1, IRON)
            if x < 6:
                opening(self, x, 0.101, b + 8.17, 2.856, 2.118, 3, 1, IRON)
        self.angles.pop()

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

    def dwellings(self):
        b, w, n = self.base, self.width, self.number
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
        self.box(0, -0.167, b + 4.335, 2.588, 0.535, 2.579, IVORY, "paint")
        opening(self, 0, 0.447, b + 4.586, 2.313, 2.022, 3, 1, FRAME)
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

    def shops(self):
        w = self.width
        b = self.base
        n = self.number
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
            self.door_leaf(0, self.base, DARK, True)
            self.angles.append((0, 0, 1.917))
            self.upper(self.base + 3.71, 2)
            self.angles.pop()
        else:
            self.shops()
        self.street()


def build(m, key):
    plot = Plot(surveyed()[key], REGISTER[key])
    plot.generate()
    for role, parts in plot.parts.items():
        m.parts[role].extend(parts)
