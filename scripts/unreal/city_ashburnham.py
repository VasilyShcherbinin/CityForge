"""Stepped Ashburnham Close maisonettes. Side access, shallow bays, hipped pairs."""

import json
import math
from functools import cache
from pathlib import Path

import shapely as sh
from city_bryanston import REPORT, WHITE
from city_manor import shrub
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/ashburnham.json").read_bytes())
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


class Close(Terrace):
    def draw(self):
        n, t, b = int(self.number), self.side, self.box
        if not n:
            prism(self, self.shape, -0.872, 2.158, BRICK, "brick", roof=TILE)
            b(0, -0.058, -0.269, 1.318, 0.14, 2.211, DARK)
            return
        eave, top = {
            1: (16.286, 18.781),
            3: (15.74, 18.243),
            2: (16.35, 18.845),
            4: (16.349, 18.845),
            5: (14.851, 17.41),
            7: (14.851, 17.41),
            6: (14.429, 16.998),
            8: (14.429, 16.998),
            9: (12.724, 14.76),
            10: (13.783, 16.297),
            12: (13.783, 16.297),
        }[n]
        top -= self.z
        eave -= self.z
        w = self.width
        z = self.surface(0, -0.721) + 0.195
        if n == 9:
            prism(
                self,
                self.shape,
                -1.536,
                top,
                BRICK,
                "brick",
                1,
                5.375,
                (top - eave) / 5.375,
                TILE,
            )
        else:
            main = self.shape.intersection(sh.box(-5, -1, 5, 8.182))
            prism(self, main, -1.539, eave, BRICK, "brick", roof=TILE)
            if self.shape.bounds[3] > 8.44:
                rear = self.shape.intersection(sh.box(-5, 8.182, 5, 16))
                prism(self, rear, -1.561, 2.951, BRICK, "brick", roof=TILE)
            # Three planes meet the shared ridge. The offset pair at
            # 1/3 has a short exposed party wall above the lower hip.
            outer = t * (w / 2 + 0.207)
            party = -t * (w / 2 + 0.083)
            a = (outer, -0.226, eave)
            c = (outer, 8.362, eave)
            d = (party, 8.362, eave)
            e = (party, -0.226, eave)
            p = (outer - t * 4.294, 4.068, top)
            q = (party, 4.068, top)
            for f in ([a, c, p], [c, d, q, p], [e, a, p, q]):
                self.poly(f if t > 0 else f[::-1], TILE, "tile")
            self.poly([e, q, d] if t > 0 else [d, q, e], BRICK, "brick")
            if t > 0:
                b(
                    party + 0.178,
                    4.064,
                    top - 0.781,
                    0.785,
                    0.697,
                    1.647,
                    BRICK,
                    "brick",
                )
                b(party + 0.178, 4.064, top + 0.837, 0.838, 0.746, 0.119, DARK)
        b(0, -0.162, eave - 0.141, w + 0.157, 0.187, 0.165, WHITE)
        b(0, -0.216, eave - 0.034, w + 0.159, 0.133, 0.087, DARK)
        x = t * 1.565
        bay = -t * 1.306
        col = {
            1: (192, 190, 201),
            3: PALE,
            4: PALE,
            5: (108, 107, 104),
            7: (171, 159, 133),
        }.get(n, DASH)
        flat = n in (2, 8, 10)
        depth = 0.094 if flat else 0.552
        b(
            bay,
            -depth * 0.461,
            z - 0.307,
            2.521,
            depth + 0.054,
            eave - z + 0.194,
            BRICK,
            "brick",
        )
        b(bay, -depth - 0.037, z + 2.083, 2.512, 0.181, 1.461, col, "paint")
        for h in (z + 0.882, eave - 1.546):
            upper = h > z + 2.52
            opening(
                self,
                x,
                0.073,
                h,
                1.774 if upper else 1.129,
                1.204,
                2 if upper or n in (2, 7, 8, 10) else 1,
                2 if n in (2, 6, 8) or not upper else 1,
                WHITE,
            )
            opening(
                self,
                bay,
                depth + 0.102,
                h,
                2.205 if flat else 2.124,
                1.198,
                3 if not upper else 2,
                2 if n in (6, 8, 10) else 1,
                WHITE,
            )
            if not flat:
                for side in (-1, 1):
                    self.angles.append((side * math.pi / 2, bay + side * 1.219, -0.252))
                    opening(self, 0, 0.023, h, 0.377, 1.198, 1, 1, WHITE)
                    self.angles.pop()
        for j in range(16):
            b(
                x - 0.615 + j * 0.082,
                -0.067,
                z + 2.167,
                0.073,
                0.133,
                0.154,
                (126, 69, 47),
                "brick",
            )
        if not flat:
            b(bay, -0.294, eave - 0.161, 2.718, 0.864, 0.153, WHITE)
            b(bay, -0.351, eave - 0.052, 2.819, 0.921, 0.129, TILE)
        b(t * (w / 2 - 0.105), -0.057, z - 0.525, 0.079, 0.105, eave - z + 0.493, DARK)
        self.angles.append((t * math.pi / 2, t * w / 2, 4.027))
        opening(self, -t * 1.704, 0.154, 1.051, 0.814, 0.978, 1, 1, WHITE)
        opening(self, -t * 1.704, 0.154, eave - 1.594, 0.916, 1.192, 1, 1, WHITE)
        self.entry(0.851 * t, -0.127, 1.146, 0.139)
        self.angles.pop()
        self.angles.append((math.pi, 0, self.shape.bounds[3]))
        opening(self, 0, 0.139, 0.891, 1.88, 1.091, 3, 1, WHITE)
        self.angles.pop()
        self.approach(n, t, w)

    def approach(self, n, t, w):
        b = self.box
        if n in (1, 3, 5, 8, 10, 12):
            material = {
                1: (147, 113, 89),
                5: (88, 86, 85),
                8: (152, 91, 69),
                10: (137, 133, 124),
            }.get(n, (195, 174, 134))
            for j in range(14):
                y = -(j + 1) * 0.466
                for i in range(12):
                    x = (i - 6) * w / 12
                    self.poly(
                        [
                            (u, v, self.surface(u, v) + 0.062)
                            for u, v in (
                                (x, y),
                                (x + w / 12, y),
                                (x + w / 12, y + 0.466),
                                (x, y + 0.466),
                            )
                        ],
                        material,
                        "stone",
                    )
        if n in (3, 5, 7, 12):
            for j in range(7):
                x = t * (w / 2 - 0.272)
                y = -1.638 - j * 0.664
                shrub(
                    self,
                    x,
                    -y,
                    self.surface(x, y) - 0.293,
                    0.69,
                    1.655 if n in (5, 12) else 1.056,
                )
        if n in (2, 6):
            for j in range(9):
                x = (j - 4) * 0.556
                y = -3.876
                b(
                    x,
                    y,
                    self.surface(x, y) - 0.501,
                    0.557,
                    0.171,
                    0.942,
                    (153, 125, 103),
                    "stone",
                )
        if n == 3:
            for j in range(9):
                x = -2.359 + j * 0.612
                b(
                    x,
                    -6.119,
                    self.surface(x, -6.119) - 0.346,
                    0.613,
                    0.183,
                    0.94,
                    BRICK,
                    "brick",
                )
        if n in (7, 10):
            for i in range(2):
                x = t * (1.099 + i * 0.552)
                z = self.surface(x, -1.048)
                b(x, -1.048, z, 0.497, 0.578, 0.888, (83, 111, 49))
                b(x, -1.048, z + 0.857, 0.543, 0.624, 0.085, (93, 120, 54))


def build(m, key):
    s = REGISTER[key]
    house = Close(rows()[key], dict(s, wall="brick", door="white"))
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
