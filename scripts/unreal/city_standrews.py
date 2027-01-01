"""St Andrews Road. Surveyed roof courses at the change of terrace type.
The southern corner is mapped as two parcels behind one photographed front.
Both retain their independent geometry, IDs and provisional grades.
"""

import json
import math
from functools import cache
from pathlib import Path

from city_bryanston import DARK, HEATH, IVORY, REPORT, TILES, WHITE
from city_inkerman import Plot
from city_waverley import Terrace

REGISTER = json.loads(Path("studies/city-pass/standrews.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
STOCK = (172, 150, 114)
IRON = (53, 54, 53)


@cache
def rows():
    data = json.loads(REPORT.read_bytes())
    return {
        r["id"]: r for r in data["buildings"] + data["extension"] if r["id"] in KEYS
    }


class Andrews(Terrace):
    def draw(self):
        n = self.number
        modern = int(n.rstrip("a")) < 99
        if modern:
            self.high, self.pitch, self.peak = 16.32 - self.z, 0.54, 3.944
            self.wall = (135, 74, 52) if int(n) % 2 else IVORY
            self.role = "brick" if int(n) % 2 else "paint"
            self.tile = TILES
        else:
            self.high, self.pitch, self.peak = 16.911 - self.z, 0.461, 4.551
            self.wall = STOCK if n != "99" else (156, 128, 92)
            self.cut = min(self.shape.bounds[3], 8.819)
            self.back = (
                {"99": 15.165, "100": 13.768, "101": 13.131}.get(n, 11.481)
            ) - self.z
        self.eave = self.high - self.pitch * self.peak
        self.envelope()
        self.base = self.surface(0, -0.78)
        if modern:
            self.modern()
        else:
            self.old()

    def modern(self):
        n, t, b, w, z = self.number, self.side, self.box, self.width, self.base + 0.109
        pale = t == 1
        if n == "98":
            self.wall = WHITE
        b(0, -0.153, z + 2.284, w - 0.035, 0.361, 2.968, self.wall, self.role)
        b(0, -0.368, z + 2.229, w - 0.035, 0.152, 0.114, IVORY if pale else HEATH)
        door = t * (w / 2 - 0.881)
        x = -t * 0.912
        self.entry(door, 0, 1.526, z, False)
        self.light(x, 0.083, z + 0.724, 2.619, 1.376, 3)
        top = self.eave - 1.265
        self.light(x, 0.354, top, 2.713, 1.047, 3)
        self.light(door, 0.354, top, 1.274, 1.041)
        b(w / 2 - 0.056, -0.42, z - 0.365, 0.084, 0.106, self.eave - z + 0.374, DARK)
        if n in ("92", "94"):
            for i in (-1, 1):
                for j in (-1, 1):
                    b(
                        0.187 * i,
                        -0.351,
                        z + 3.051 + 0.169 * j,
                        0.129,
                        0.045,
                        0.134,
                        STOCK,
                    )
        if n in ("92", "96"):
            Plot.chimney(self, -w / 2 + 0.308)
        for j in range(12):
            y = -0.229 - j * 0.466
            b(
                0,
                y,
                self.surface(0, y) - 0.261,
                w - 0.046,
                0.468,
                0.307,
                (171, 142, 107) if n == "92" else (144, 137, 127),
                "stone",
            )
        if n == "96":
            b(
                x,
                -5.436,
                self.surface(x, -5.436) - 0.371,
                2.841,
                0.177,
                0.886,
                HEATH,
                "brick",
            )

    def old(self):
        n, w, b = self.number, self.width, self.box
        base = self.base
        z = base + (0.699 if n in ("99", "100", "101") else 0.978)
        end = n.startswith("108")
        x = 0 if end else 0.684
        door = -0.565 if n == "108" else -w / 2 + 0.769
        b(
            w / 2 - 0.055,
            -0.088,
            base - 0.421,
            0.083,
            0.092,
            self.eave - base + 0.366,
            DARK,
        )
        if n in ("99", "103", "106", "108a"):
            Plot.chimney(self, w / 2 - 0.377)
        if n != "108":
            narrow = n in ("99", "100", "104", "108a")
            for h in (z + 0.778, z + 3.586):
                self.light(
                    x,
                    0.081,
                    h,
                    1.094 if narrow else 1.537,
                    1.538 if narrow else 1.568,
                    1 if narrow else 2,
                )
            if n in ("105", "106", "107", "104"):
                b(x, -0.041, base - 0.61, 2.53, 0.14, 1.473, IVORY)
                self.light(x, 0.132, base + 0.071, 1.297, 0.481)
            if not end:
                for j in range(16):
                    b(
                        x - 1.491 + 0.191 * j,
                        -1.063,
                        base - 0.352,
                        0.032,
                        0.033,
                        1.422,
                        IRON,
                    )
                b(x - 0.061, -1.06, base + 0.953, 3.053, 0.042, 0.045, IRON)
        if n != "108a":
            self.entry(door, 0, 1.051, z, False)
            for j in range(16):
                self.poly(
                    [(door, -0.198, z + 2.01)]
                    + [
                        (
                            door + 0.524 * math.cos(t),
                            -0.198,
                            z + 2.01 + 0.524 * math.sin(t),
                        )
                        for t in (j * math.pi / 16, (j + 1) * math.pi / 16)
                    ],
                    (44, 49, 48),
                    "glass",
                )
            self.arch_head(door, z + 2.01, (129, 108, 76) if n == "99" else STOCK)
            for j in range(5):
                y = -0.266 - j * 0.262
                top = z - 0.196 * j
                b(
                    door,
                    y,
                    base - 0.335,
                    1.139,
                    0.283,
                    top - base + 0.338,
                    (146, 78, 50) if n in ("104", "106") else (151, 144, 133),
                    "stone",
                )
                for t in (-1, 1):
                    if n == "99":
                        b(
                            door + t * 0.589,
                            y,
                            base - 0.439,
                            0.121,
                            0.263,
                            top - base + 1.085,
                            STOCK,
                            "brick",
                        )
                    else:
                        b(door + t * 0.582, y, top - 0.088, 0.037, 0.043, 0.894, IRON)
                        b(door + t * 0.582, y, top + 0.752, 0.067, 0.267, 0.078, IRON)
        if n in ("99", "100", "101", "104", "106", "107"):
            for j in range(2):
                xx = x + j * 0.643
                y = -1.599
                bottom = self.surface(xx, y)
                b(xx, y, bottom, 0.546, 0.571, 0.912, (58, 92, 52))
                b(
                    xx,
                    y,
                    bottom + 0.892,
                    0.58,
                    0.617,
                    0.089,
                    (46, 97, 139) if j else (74, 108, 60),
                )
        if n == "107":
            xx = door + 0.846
            b(
                xx,
                -1.977,
                self.surface(xx, -1.977) - 0.271,
                0.082,
                0.082,
                7.04,
                (102, 97, 85),
            )
        if n == "108a":
            for j in range(13):
                b(
                    -0.643 + 0.122 * j,
                    -1.971,
                    base - 0.179,
                    0.112,
                    0.067,
                    1.106,
                    (108, 87, 66),
                )


def build(m, key):
    s = REGISTER[key]
    col = {"99": "brown", "104": "brown", "105": "blue"}.get(s["number"], "white")
    house = Andrews(rows()[key], dict(s, wall="brick", door=col))
    house.draw()
    for role, parts in house.parts.items():
        m.parts[role].extend(parts)
