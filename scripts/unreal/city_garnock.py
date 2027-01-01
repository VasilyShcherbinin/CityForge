"""Garnock Road. Surveyed villas on both sides of the turning head."""

import json
import math
from functools import cache
from pathlib import Path

import shapely as sh
from city_bryanston import REPORT, WHITE
from city_inkerman import Plot
from city_manor import shrub
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/garnock.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
BRICK = (141, 83, 57)
DARK = (62, 56, 51)
PALE = (214, 207, 187)
TILE = (96, 78, 63)
DASH = (169, 143, 110)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


BUFF = (189, 159, 104)
IVY = (50, 72, 34)


class Villa(Terrace):
    def hip(self, main, eave, top, wall, material="brick", tile=TILE):
        # Three independent dimensions keep the gable ends out of the flank views.
        prism(self, main, -1.387, eave, wall, material, roof=tile)
        l, f, r, k = main.bounds
        l -= 0.211
        r += 0.211
        f -= 0.234
        k += 0.239
        a, c, d, e = (l, f, eave), (r, f, eave), (r, k, eave), (l, k, eave)
        p = (l + (r - l) * 0.243, (f + k) * 0.5, top)
        q = (r - (r - l) * 0.243, (f + k) * 0.5, top)
        for plane in ([a, c, q, p], [c, d, q], [d, e, p, q], [e, a, p]):
            self.poly(plane, tile, "tile")
        self.box((l + r) / 2, f + 0.115, eave - 0.172, r - l, 0.257, 0.183, WHITE)
        self.box((l + r) / 2, f + 0.063, eave - 0.031, r - l, 0.152, 0.095, DARK)
        self.eave = eave
        self.high = top
        self.peak = (f + k) / 2
        self.pitch = 0.518

    def porch(self, x, z, blue=False, timber=False):
        b = self.box
        w = 1.768 if timber else 2.435
        glass = (86, 106, 112)
        b(
            x,
            -0.739,
            z - 0.66,
            w,
            1.554,
            1.277,
            BRICK if blue else WHITE,
            "brick" if blue else "paint",
        )
        for t in (-1, 1):
            px = x + t * (w / 2 - 0.046)
            b(px, -0.722, z + 0.595, 0.101, 1.39, 1.536, glass, "glass")
            for i in range(4):
                b(px, -0.071 - 0.456 * i, z + 0.554, 0.131, 0.062, 1.628, WHITE)
            b(px, -0.762, z + 2.096, 0.16, 1.511, 0.119, WHITE)
            if not timber:
                opening(
                    self, x + t * 0.841, 1.442, z + 0.698, 0.626, 1.349, 2, 2, WHITE
                )
        b(x, -1.452, z - 0.172, 1.062, 0.178, 2.384, WHITE)
        b(x, -1.555, z, 0.895, 0.076, 2.059, (34, 69, 106) if blue else WHITE)
        opening(self, x, 1.628, z + 0.871, 0.728, 1.125, 2, 3, WHITE)
        b(x, -1.491, z + 2.068, w + 0.237, 0.176, 0.148, WHITE)
        self.poly(
            [
                (x - w * 0.5, -1.475, z + 2.186),
                (x + w * 0.5, -1.475, z + 2.186),
                (x, -1.475, z + 3.039),
            ],
            glass if blue else WHITE,
            "glass" if blue else "paint",
        )
        for t in (-1, 1):
            edge = x + t * (w * 0.5 + 0.127)
            self.poly(
                [
                    (x, -1.731, z + 3.122),
                    (edge, -1.731, z + 2.179),
                    (edge, 0.076, z + 2.179),
                    (x, 0.076, z + 3.122),
                ],
                glass if blue else TILE,
                "glass" if blue else "tile",
            )
            self.poly(
                [
                    (x, -1.75, z + 3.151),
                    (edge, -1.75, z + 2.209),
                    (edge, -1.75, z + 2.059),
                    (x, -1.75, z + 3.001),
                ],
                WHITE,
                "paint",
            )
            if blue:
                for i in range(3):
                    b(
                        x + t * (i + 1) * 0.267,
                        -1.532,
                        z + 2.156,
                        0.053,
                        0.132,
                        0.79 - i * 0.207,
                        WHITE,
                    )

    def drive(self, left, right, length, colour, depth=0.076):
        for j in range(9):
            y = -(j + 1) * length / 9
            for i in range(12):
                step = (right - left) / 12
                x = left + i * step
                self.poly(
                    [
                        (u, v, self.surface(u, v) + depth)
                        for u, v in (
                            (x, y),
                            (x + step, y),
                            (x + step, y + length / 9),
                            (x, y + length / 9),
                        )
                    ],
                    colour,
                    "stone",
                )

    def paired(self, n):
        x = -2.244 if n == 2 else 0
        half = 3.941 if n == 2 else 3.856
        main = self.shape.intersection(sh.box(x - half, -0.05, x + half, 8.916))
        annex = self.shape.difference(main)
        self.hip(main, 5.741, 7.219, (154, 83, 52))
        prism(
            self, annex, -1.279, 3.142 if n == 2 else 3.623, BRICK, "brick", roof=TILE
        )
        b = self.box
        z = self.surface(x, -0.769) + 0.189
        b(x, -0.082, z + 2.816, half * 2, 0.145, 0.183, BUFF, "brick")
        b(
            x,
            -0.046,
            z - 0.483,
            half * 2,
            0.142,
            0.673 if n == 2 else 1.062,
            BUFF if n == 2 else WHITE,
            "stone",
        )
        for t in (-1, 1):
            for i in range(23):
                b(
                    x + (half - 0.139) * t,
                    -0.079,
                    i * 0.248,
                    0.238 + 0.157 * (i % 2),
                    0.178,
                    0.246,
                    BUFF,
                    "brick",
                )
            if n == 4 or t < 0:
                opening(
                    self,
                    x + t * 2.297,
                    0.158,
                    z + 0.811,
                    1.213 if n == 2 else 1.43,
                    1.496,
                    2 if n == 2 else 3,
                    2 if n == 2 else 4,
                    WHITE,
                )
                self.crown(x + t * 2.297, z + 2.291, 1.325)
        for i in (-1, 0, 1):
            px = x + i * 2.298
            if n == 2 and i == 1:
                b(px, -0.083, 3.888, 1.014, 0.176, 1.575, PALE)
            else:
                opening(
                    self,
                    px,
                    0.083,
                    3.771,
                    1.108,
                    1.652,
                    2 if n == 2 else 3,
                    2 if n == 2 else 4,
                    WHITE,
                )
            self.crown(px, 5.394, 1.143)
        self.porch(x + (0.669 if n == 2 else 0), z, blue=n == 2)
        if n == 2:
            self.angles.append((-math.pi / 2, x - half, 3.633))
            for h in (0.879, 3.757):
                opening(self, 1.474, 0.124, h, 1.178, 1.556, 2, 2, WHITE)
                self.crown(1.474, h + 1.559, 1.249)
            self.angles.pop()
            self.drive(x - half - 2.513, x - half + 0.018, 5.482, (137, 112, 81))
            self.drive(x - half, x + half, 2.542, (161, 144, 107))
            for i in range(4):
                px = x - 3.278 + i * 0.697
                shrub(self, px, 0.746, self.surface(px, -0.746) - 0.219, 0.665, 0.937)
            Plot.chimney(self, x - 3.158)
        else:
            self.drive(-5.374, 3.276, 5.784, (160, 145, 126))
            b(3.452, -2.956, -0.523, 0.196, 5.711, 0.999, BRICK, "brick")
            self.angles.append((0, -5.737, 5.514))
            opening(self, 0, 0.117, 1.413, 2.008, 1.073, 3, 2, WHITE)
            self.angles.pop()
            Plot.chimney(self, 2.813)

    def orchard(self, n):
        b = self.box
        z = self.surface(0, -0.677) + 0.159
        white = n == 5
        x = 0 if white else -0.199
        main = self.shape.intersection(
            sh.box(-7, -0.051, 5.256 if white else 4.281, 7.165)
        )
        self.hip(
            main,
            5.886 if white else 5.653,
            7.328 if white else 6.567,
            PALE if white else BRICK,
            "paint" if white else "brick",
        )
        low = self.shape.difference(main)
        prism(
            self,
            low,
            -1.374,
            3.112 if white else 2.931,
            PALE if white else BRICK,
            "paint" if white else "brick",
            roof=DARK,
        )
        self.entry(x, -0.041, 1.061, z, False)
        self.arch_head(x, z + 2.013, WHITE)
        if white:
            for j in range(9):
                b(
                    0,
                    -0.031,
                    z + 0.239 + j * 0.305,
                    10.316,
                    0.092,
                    0.026,
                    (167, 159, 134),
                )
            for t in (-1, 1):
                opening(self, x + t * 0.358, 0.149, 3.503, 0.602, 1.867, 1, 2, WHITE)
                px = x + 1.549 * t
                b(px, -0.203, z + 1.75, 0.251, 0.333, 0.171, (123, 80, 55))
                shrub(self, px, 0.284, z + 1.83, 0.217, 0.236)
            self.drive(-5.012, 5.083, 4.764, (179, 156, 126))
            self.drive(-0.617, 0.617, 4.658, (123, 116, 104), 0.099)
        else:
            opening(self, 5.112, 0.099, z + 0.965, 1.597, 1.222, 4, 3, WHITE)
            for j in range(16):
                for i in range(15):
                    px = -5.711 + 0.638 * j
                    pz = 0.197 + i * 0.354
                    if (
                        abs(px) < 0.919
                        and pz < 2.82
                        or min(abs(px - t * 2.937) for t in (-1, 1)) < 1.332
                        and (0.63 < pz < 2.38 or pz > 3.243)
                    ):
                        continue
                    if (i + j * 3) % 11 == 0:
                        continue
                    phase = math.sin(i * 7.351 + j * 43.116)
                    shrub(
                        self,
                        px + 0.141 * phase,
                        0.153 + 0.057 * phase,
                        pz - 0.268 + 0.107 * math.sin(i * 12 + j * 29),
                        0.325 + 0.083 * phase,
                        0.646 + 0.186 * phase,
                    )
        for t in (-1, 1):
            px = x + t * (2.747 if white else 2.931)
            opening(
                self,
                px,
                0.134,
                z + 0.937,
                1.232 if white else 2.212,
                1.453,
                2 if white else 6,
                2 if white else 4,
                WHITE,
            )
            opening(
                self,
                px,
                0.138,
                3.536,
                1.223,
                1.727,
                2 if white else 3,
                2 if white else 5,
                WHITE,
            )
            self.crown(px, 5.244, 1.206)
            if not white:
                for h in (-1, 1):
                    b(px + h * 0.958, -0.163, 3.511, 0.551, 0.146, 1.717, WHITE)
                    for j in range(12):
                        b(
                            px + h * 0.958,
                            -0.251,
                            3.516 + j * 0.132,
                            0.517,
                            0.036,
                            0.038,
                            PALE,
                        )
        self.angles.append((math.pi, 0, low.bounds[3]))
        opening(self, 0, 0.119, 0.851, 1.917, 1.254, 3, 2, WHITE)
        self.angles.pop()

    def gabled(self):
        b = self.box
        z = self.surface(0.283, -0.756) + 0.149
        front = self.shape.intersection(sh.box(-3, -0.01, 2.455, 13))
        prism(self, front, -1.237, 7.751, BRICK, "brick", 0, 0, 0.81, (139, 68, 43))
        rear = self.shape.difference(front)
        # Shallow return behind the forward gable. Keep a projecting
        # eave so the tile slope remains visible from the driveway.
        prism(self, rear, -1.437, 7.507, BRICK, "brick", 1, 4.976, 0.483, (139, 68, 43))
        b(4.943, 1.514, 5.641, 5.242, 0.388, 0.243, DARK)
        self.poly(
            [
                (2.277, 1.295, 5.741),
                (7.604, 1.295, 5.741),
                (7.604, 4.976, 7.541),
                (2.277, 4.976, 7.541),
            ],
            (134, 65, 39),
            "tile",
        )
        for t in (-1, 1):
            self.poly(
                [
                    (0, -0.216, 7.891),
                    (t * 2.641, -0.216, 5.754),
                    (t * 2.641, -0.216, 5.516),
                    (0, -0.216, 7.653),
                ],
                WHITE,
                "paint",
            )
            self.poly(
                [
                    (0, -0.224, 7.901),
                    (t * 2.649, -0.224, 5.753),
                    (t * 2.649, 0.139, 5.753),
                    (0, 0.139, 7.901),
                ],
                (98, 55, 38),
                "tile",
            )
        for px, y in [(0, 0), (5.529, 1.721)]:
            self.angles.append((0, px, y))
            for h in (z + 0.803, z + 3.499):
                opening(self, 0, 0.086, h, 1.291, 1.558, 2, 2, WHITE)
                self.crown(0, h + 1.553, 1.314)
            self.angles.pop()
        self.angles.append((0, 3.489, 1.718))
        self.porch(0, z, timber=True)
        self.angles.pop()
        self.drive(0.726, 4.869, 6.49, (115, 106, 98))
        for px in (-2.049, 0.562, 5.152, 7.277):
            h = self.surface(px, -5.574)
            b(px, -5.574, h - 0.456, 0.435, 0.432, 1.732, PALE, "brick")
            b(px, -5.574, h + 1.235, 0.486, 0.489, 0.135, WHITE)
        for l, r in [(-2.133, 0.526), (5.143, 7.326)]:
            b(
                (l + r) / 2,
                -5.574,
                self.surface((l + r) / 2, -5.574) - 0.486,
                r - l,
                0.223,
                1.313,
                PALE,
                "brick",
            )

    def pair(self, n):
        b = self.box
        z = self.surface(0, -0.46) + 0.183
        main = self.shape.intersection(sh.box(-4, -0.1, 4, 8.831))
        top = 21.288 - self.z
        prism(self, main, -1.209, top, PALE, "brick", 1, 4.426, 0.463, TILE)
        prism(self, self.shape.difference(main), -1.567, 2.35, PALE, "brick", roof=TILE)
        b(
            0,
            -0.084,
            2.513,
            self.width - 0.009,
            0.194,
            top - 4.613,
            (133, 65, 44) if n == 11 else PALE,
            "tile",
        )
        for i in range(13):
            b(
                0,
                -0.194,
                2.537 + i * 0.202,
                self.width - 0.057,
                0.076,
                0.049,
                (112, 64, 49) if n == 11 else (144, 135, 122),
            )
        b(0, -0.239, top - 2.132, self.width + 0.035, 0.489, 0.169, WHITE)
        t = 1 if n == 11 else -1
        for px in (-t * 1.516, t * 1.357):
            self.light(
                px,
                0.222,
                z + 3.094,
                1.581 if px * t < 0 else 1.173,
                1.411,
                2 if px * t < 0 else 1,
            )
        self.light(-1.469 * t, 0.068, z + 0.937, 2.644, 1.18, 3)
        self.porch(t * 1.383, z, timber=True)
        self.drive(-3.131, 3.142, 4.518, (157, 149, 138))

    def draw(self):
        n = int(self.number)
        if n in (2, 4):
            self.paired(n)
        elif n in (5, 7):
            self.orchard(n)
        elif n == 6:
            self.gabled()
        elif n in (9, 11):
            self.pair(n)
        elif n == -1:
            prism(self, self.shape, -1.418, 3.386, BRICK, "brick", 0, 0, 0.412, TILE)
            self.box(0, -0.051, -0.11, self.width - 0.313, 0.129, 2.333, PALE)
        else:
            self.envelope()
            self.entry(0, 0, 1.194, self.base, True)
            for t in (-1, 1):
                for h in (self.base + 0.818, 3.471):
                    self.light(t * self.width * 0.264, 0.071, h, 1.351, 1.465, 2)
            self.light(0, 0.086, 3.612, 1.053, 1.259, 2)


def build(m, key):
    s = REGISTER[key]
    home = Villa(
        rows()[key],
        dict(
            s,
            wall="cream" if s["number"] == "3" else "brick",
            door="brown" if s["number"] == "7" else "white",
        ),
    )
    home.draw()
    for role, parts in home.parts.items():
        m.parts[role].extend(parts)
