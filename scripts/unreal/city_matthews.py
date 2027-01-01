"""St Matthews Close maisonettes and the short Clifford Street terrace."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import REPORT, WHITE
from city_manor import shrub
from city_waverley import Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/matthews.json").read_bytes())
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


class Estate(Terrace):
    def clifford(self):
        self.wall = (188, 155, 109)
        self.tile = TILE
        self.envelope()
        n, t, b, z, w = int(self.number), self.side, self.box, self.base, self.width
        dx = t * (w * 0.5 - 1.374)
        wx = -t * (w * 0.5 - 1.507)
        b(
            wx,
            -0.034,
            z + 0.539,
            1.932,
            0.129,
            self.eave - z - 0.541,
            (153, 86, 62),
            "brick",
        )
        self.light(wx, 0.132, z + 0.787, 1.231, 1.471)
        self.light(wx, 0.132, z + 3.354, 1.231, 1.347)
        self.light(dx, 0.039, z + 3.29, 0.601, 1.265, 1)
        self.entry(dx, 0, 1.267, z, False)
        b(dx + t * 0.744, -0.371, z - 0.26, 0.347, 0.836, 2.54, BRICK, "brick")
        for j in range(5):
            b(
                dx + t * 0.391,
                -1.019 + j * 0.22,
                z + 2.253 + j * 0.117,
                2.414,
                0.28,
                0.147,
                TILE,
                "tile",
            )
        b(0, -0.093, self.eave - 0.087, w, 0.221, 0.145, DARK)
        b(t * (w * 0.5 - 0.066), -0.135, z - 0.083, 0.072, 0.087, self.eave - z, DARK)
        depth = 4.721 if n < 6 else 6.427
        for j in range(12):
            y = -depth * (j + 0.5) / 12
            b(
                dx,
                y,
                self.surface(dx, y) - 0.29,
                1.103,
                depth / 12 + 0.012,
                0.344,
                PALE,
                "stone",
            )
        for f in [-1, 1]:
            x0, x1 = sorted([f * w * 0.5, dx + f * 0.695])
            y = -depth
            b(
                (x0 + x1) / 2,
                y,
                self.surface((x0 + x1) / 2, y) - 0.361,
                x1 - x0,
                0.239,
                0.94,
                self.wall,
                "brick",
            )
        if n in (3, 5):
            b(dx + t * 0.901, -1.09, z - 0.216, 0.454, 0.584, 1.071, (48, 77, 49))
            b(dx + t * 0.901, -1.09, z + 0.834, 0.49, 0.63, 0.091, (45, 89, 117))
        if n == 7:
            b(dx + 0.997, -0.935, z + 2.127, 0.103, 0.109, 0.623, DARK)
            for j in range(14):
                self.poly(
                    [(dx + 0.997, -1.117, z + 2.59)]
                    + [
                        (
                            dx + 0.997 + 0.272 * math.cos(a * math.tau / 14),
                            -1.198,
                            z + 2.59 + 0.251 * math.sin(a * math.tau / 14),
                        )
                        for a in (j, j + 1)
                    ],
                    PALE,
                    "paint",
                )
        else:
            shrub(self, t * (w * 0.5 - 0.385), depth - 0.597, z - 0.293, 0.62, 1.669)

    def arc(self, x, y, z, r, thick, color, full=False):
        for j in range(32 if full else 16):
            self.poly(
                [
                    (
                        x + d * math.cos(a * math.pi / 16),
                        y,
                        z + d * math.sin(a * math.pi / 16),
                    )
                    for d, a in [(r, j), (r + thick, j), (r + thick, j + 1), (r, j + 1)]
                ],
                color,
                "paint",
            )

    def stairs(self, x, z):
        b = self.box
        b(x, -0.995, z - 0.49, 3.29, 2.18, 3.308, BRICK, "brick")
        b(x, -1.021, z + 5.1, 3.682, 2.529, 0.151, PALE)
        self.arc(x, -2.117, z + 1.336, 0.837, 0.216, DARK)
        b(x, -2.102, z - 0.061, 1.614, 0.106, 1.495, (92, 62, 54))
        self.arc(x, -2.38, z + 5.214, 1.079, 0.078, WHITE)
        for j in range(-5, 6):
            h = 1.629 - abs(j) * 0.275
            b(x + j * 0.273, -2.327, z + 5.216, 0.039, 0.047, h, DARK)
        for j in range(6):
            b(x, -2.319, z + 5.369 + j * 0.24, 3.231 - 0.491 * j, 0.062, 0.041, PALE)
        for f in [-1, 1]:
            self.poly(
                [
                    (x, -2.404, z + 6.949),
                    (x + f * 1.926, -2.404, z + 5.25),
                    (x + f * 1.926, 0.129, z + 5.25),
                    (x, 0.129, z + 6.949),
                ],
                TILE,
                "tile",
            )
            b(x + f * 1.522, -1.624, z + 2.793, 0.25, 0.918, 2.394, BRICK, "brick")
            b(x + f * 0.673, -0.37, z + 2.764, 1.061, 0.438, 2.143, DARK)
        for j in range(15):
            y = -6.097 + j * 0.276
            h = (j + 1) * 0.187
            b(x, y, z - 0.662, 1.663, 0.281, h + 0.662, PALE, "stone")
            for f in [-1, 1]:
                b(x + f * 0.931, y, z - 0.691, 0.241, 0.29, h + 1.427, BRICK, "brick")
                b(x + f * 0.931, y, z + h + 0.699, 0.279, 0.294, 0.131, DARK)

    def matthews(self):
        n, t, b, z, w = int(self.number), self.side, self.box, self.base, self.width
        centre = n in (3, 5, 11, 13, 19, 21)
        shift = -t * w / 2 if centre else 0.0
        high = 10.994 if centre else 9.723
        prism(
            self,
            self.shape,
            -1.293,
            high,
            (165, 82, 56),
            "brick",
            0,
            shift,
            0.486,
            TILE,
        )
        b(0, -0.026, z + 5.522, w, 0.078, 0.14, (93, 87, 81), "brick")
        b(0, -0.025, z + 3.046, w, 0.065, 0.133, (96, 87, 78), "brick")
        x = -t * (w * 0.5 - 1.072)
        bay = t * 0.603
        b(x, -0.061, z + 1.936, 1.028, 0.163, 5.812, (175, 157, 80))
        b(bay, -0.079, z + 0.769, 2.064, 0.178, 6.794, PALE)
        for j in range(3):
            l = z + 0.803 + 2.623 * j
            if j:
                self.light(x, 0.162, l + 0.187, 0.993, 1.139, 1)
            if j == 2:
                b(bay, -0.266, l - 0.21, 2.178, 0.634, 1.782, WHITE)
            self.light(bay, 0.621 if j == 2 else 0.191, l, 1.939, 1.439, 3)
        self.entry(x, 0, 1.039, z, False)
        for px, pz, r, dep in [
            (x, z + 2.147, 0.819, 1.133),
            (bay, z + 7.572, 1.097, 0.737),
        ]:
            self.poly(
                [(px - r, -dep, pz), (px + r, -dep, pz), (px, -dep, pz + 0.535)],
                WHITE,
                "paint",
            )
            for f in [-1, 1]:
                self.poly(
                    [
                        (px, -dep, pz + 0.549),
                        (px + f * r, -dep, pz),
                        (px + f * r, 0, pz),
                        (px, 0, pz + 0.549),
                    ],
                    PALE,
                    "paint",
                )
        if centre and t < 0:
            self.arc(shift, -0.178, z + 7.538, 0.749, 0.161, (106, 99, 90))
            self.arc(shift, -0.171, z + 9.117, 0.395, 0.152, (109, 99, 89), True)
        if t == 1:
            self.stairs(w / 2 + 0.751, z)
        for j in range(2):
            px = bay + (j - 0.5) * 1.163
            b(px, -3.413, z - 0.591, 1.169, 0.27, 1.409, BRICK, "brick")
            b(px, -3.417, z + 0.787, 1.181, 0.325, 0.129, DARK)
            b(px, -3.422, z + 1.364, 1.171, 0.067, 0.053, DARK)
            for off in (-0.486, -0.297, -0.094, 0.091, 0.286, 0.481):
                b(px + off, -3.429, z + 0.864, 0.032, 0.038, 0.509, DARK)
            shrub(self, px, 2.71, z - 0.234, 0.755, 1.645 + j * 0.327)
        b(t * (w / 2 - 0.189), -0.187, z - 0.041, 0.117, 0.121, 8.104, DARK)
        a, c = max(
            zip(self.q[:-1], self.q[1:], strict=True), key=lambda e: e[0][0] - e[1][0]
        )
        self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
        for f in (-1, 1):
            for j in range(3):
                opening(
                    self,
                    -f * w * 0.229,
                    0,
                    z + 0.779 + j * 2.626,
                    1.547,
                    1.421,
                    2,
                    1,
                    WHITE,
                )
        self.angles.pop()


def build(m, key):
    s = REGISTER[key]
    cliff = s["family"] == "clifford"
    house = Estate(
        rows()[key],
        dict(s, wall="brick", door="mint" if cliff and s["number"] == "7" else "white"),
    )
    if cliff:
        if s["number"] == "7":
            house.door = (36, 68, 53)
        house.clifford()
    else:
        house.matthews()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
