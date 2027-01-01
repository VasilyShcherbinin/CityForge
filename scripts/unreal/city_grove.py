"""Golden Grove. Separate access and garden elevations, north and south courts."""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import REPORT, WHITE
from city_manor import shrub
from city_waverley import Terrace
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/grove.json").read_bytes())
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


SAND = (187, 161, 119)
FRAME = (205, 201, 183)
from itertools import pairwise


class Block(Terrace):
    def access(self, red, n):
        b, w, z = self.box, self.width, self.base
        count = 8 if red else 7 if w > 36 else 6
        h = 2.609
        step = w / count
        for j in range(3 if red else 2):
            l = z + h * (j + 1)
            b(0, -0.797, l - 0.198, w, 1.663, 0.213, FRAME)
            b(
                0,
                -1.603,
                l + 0.051,
                w,
                0.083,
                0.917,
                (148, 42, 39) if red else (139, 150, 149),
                "paint" if red else "glass",
            )
            b(0, -1.608, l + 1.003, w, 0.118, 0.079, WHITE if red else DARK)
            for k in range(count * 2 + 1):
                b((k - count) * step / 2, -1.65, l, 0.061, 0.102, 1.061, WHITE)
        b(0, -0.822, z + h * (4 if red else 3) - 0.233, w, 1.709, 0.209, FRAME)
        for i in range(count):
            x = (i + 0.5) * step - w / 2
            if n == 3786 and i == count - 1:
                # Pale end screen and two ranks of dark stair lights.
                b(w / 2 - 1.357, -1.699, z - 0.354, 2.778, 0.167, 10.571, FRAME)
                for j in range(4):
                    self.light(
                        w / 2 - 1.357, 1.846, z + 0.481 + 2.609 * j, 2.391, 1.742, 2
                    )
                continue
            if red:
                b(x - step / 2, -1.612, z - 0.561, 0.109, 0.126, 11.141, WHITE)
            for j in range(4 if red else 3):
                l = z + j * h
                b(x - 0.881, -0.063, l, 1.244, 0.19, 2.168, FRAME)
                b(
                    x - 0.881,
                    -0.178,
                    l + 0.041,
                    1.053,
                    0.07,
                    2.011,
                    (65, 78, 85) if red else (75, 109, 128) if n == 3786 else WHITE,
                )
                for f in [-1, 1]:
                    b(
                        x - 0.881 + f * 0.189,
                        -0.222,
                        l + 0.961,
                        0.205,
                        0.071,
                        0.872,
                        DARK,
                        "glass",
                    )
                self.light(x + 1.091, 0.068, l + 1.083, 1.124, 0.882, 1)
                b(x, -1.041, l + 2.314, 0.317, 0.307, 0.085, WHITE)
            l = z + (4 if red else 3) * h
            self.light(x - 1.263, 0.071, l + 0.688, 1.692, 1.267)
            self.light(x + 1.154, 0.072, l + 1.169, 1.493, 0.556, 1)

    def garden(self, n):
        b, w, z = self.box, self.width, self.base
        count = 7 if w > 36 else 6
        step = w / count
        b(0, -0.675, z + 7.515, w, 1.404, 0.221, WHITE)
        b(0, -0.094, z + 2.712, w, 0.225, 0.072, DARK)
        for i in range(count):
            x = (i + 0.5) * step - w / 2
            t = 1 if n == 3800 else -1
            a = x + t * step * 0.292
            b(a, -0.076, z - 0.191, 1.677, 0.173, 7.711, FRAME)
            b(a - t * 0.876, -0.369, z - 0.372, 0.148, 0.851, 7.968, SAND, "brick")
            b(a - t * 1.031, -0.132, z - 0.337, 0.094, 0.184, 7.945, DARK)
            for j in range(3):
                l = z + j * 2.609
                b(
                    a,
                    -0.176,
                    l + 0.074,
                    1.55,
                    0.083,
                    0.679,
                    (159, 185, 167) if j == 0 and (i % 2 or n == 3909) else PALE,
                )
                self.light(a, 0.256, l + 0.799, 1.441, 1.447, 2)
                if j < 2:
                    self.light(x - t * 0.923, 0.056, l + 1.231, 1.151, 0.535, 1)
            b(x, -1.122, z + 5.211, step, 0.062, 0.127, DARK)
            b(x, -1.093, z + 5.272, step, 0.042, 0.818, (114, 124, 123), "glass")
            b(x, -1.131, z + 6.093, step, 0.063, 0.071, FRAME)
            self.light(a, 0.074, z + 8.598, 1.524, 1.191)
            self.light(x - t * 0.881, 0.061, z + 9.135, 1.547, 0.471)
            if n in [3909, 3800, 3899]:
                for f in [-1, 1]:
                    px = x + f * 0.773
                    shrub(
                        self,
                        px,
                        1.446,
                        self.surface(px, -1.446) - 0.229,
                        0.943,
                        0.827 + (i % 3) * 0.235,
                    )
        if n in [3703, 3909]:
            for j in range(6):
                x = (j - 2.5) * 3.27
                b(
                    x,
                    -4.693,
                    self.surface(x, -4.693) - 0.351,
                    0.179,
                    0.184,
                    0.996,
                    (136, 99, 71),
                )

    def plain(self, n):
        b, w, z = self.box, self.width, self.base
        count = 8 if w > 30 else 4
        pitch = w / count
        for i in range(count):
            x = (i + 0.5) * pitch - w * 0.5
            for j in range(5):
                l = z + 0.814 + 2.597 * j
                if n == 3427 and not j and i >= 5:
                    b(x, -0.041, l - 0.293, pitch - 0.587, 0.11, 1.617, FRAME)
                    for col in range(12):
                        for row in range(4):
                            b(
                                x + (col - 5.5) * 0.354,
                                -0.102,
                                l - 0.127 + row * 0.366,
                                0.227,
                                0.056,
                                0.216,
                                DARK,
                            )
                    continue
                self.light(x - 1.164, 0.042, l, 1.936, 1.304)
                self.light(x + 0.496, 0.043, l + 0.742, 1.213, 0.554, 1)
                self.light(x + 1.705, 0.042, l + 0.193, 0.919, 1.099, 1)
            if i % 2 == 1:
                b(x - pitch / 2, -0.116, z - 0.377, 0.078, 0.189, 13.287, DARK)
            if n in (3394, 3427):
                shrub(self, x, 1.094, self.surface(x, -1.094) - 0.153, 0.951, 0.949)

    def draw(self, r, s):
        n = int(s["plot"])
        top = r["height"]
        prism(self, self.shape, -1.439, top, SAND, "brick", roof=DARK)
        for side in [
            s["style"],
            {"red": "plain", "gallery": "garden", "garden": "gallery", "plain": "red"}[
                s["style"]
            ],
        ]:
            reverse = side != s["style"]
            if reverse:
                a, c = max(pairwise(self.q), key=lambda ab: ab[0][0] - ab[1][0])
                self.angles.append((math.atan2(*(c - a)[::-1]), *(a + c) / 2))
            self.box(0, -0.074, top - 0.146, self.width, 0.181, 0.173, DARK)
            if side == "garden":
                self.garden(n)
            elif side == "plain":
                self.plain(n)
            else:
                self.access(side == "red", n)
            if reverse:
                self.angles.pop()


def build(m, key):
    s = REGISTER[key]
    r = rows()[key]
    house = Block(r, dict(s, wall="brick", door="white"))
    house.draw(r, s)
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
