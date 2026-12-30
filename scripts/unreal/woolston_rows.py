"""Centenary Quay Phase 6 townhouses, in Southampton ENU and ODN metres.

The block order follows the development plan. See woolston-rows.md.
"""

import json
import math
from pathlib import Path

import numpy as np
from union_castle import Geometry

REPORT = Path("runs/v2/glb/CityForge/report.json")
MAP = Path("studies/ocean-village/osm/itchen.geojson")

HEXHAM = [*range(1354212906, 1354212922)]
FILEY = [*range(1522867693, 1522867701), *range(1522865802, 1522865810)]
SOUTH = [1522869248, 1522869247, 1522869246, 1354229758]
IDS = {f"way/{k}" for k in HEXHAM + FILEY + SOUTH}
METAL = (55, 58, 61)
TRIM = (87, 89, 90)
ZINC = (126, 132, 130)
DARK = (33, 31, 30)
SLATE = (61, 66, 72)
CONCRETE = (157, 151, 140)


class House(Geometry):
    """+X across the street elevation, +Y into the home, Z above its sill datum."""

    def __init__(self, points, row, number, terrain):
        super().__init__()
        self.rng = np.random.default_rng(int(row["id"][4:]))
        self.filey = number in FILEY
        self.hexham = number in HEXHAM
        self.eaves = 8.28 if self.hexham else 5.65
        self.rise = 3.8 if self.filey else 1.94 if self.hexham else 2.72
        self.number = number
        self.address = int(row["address"].split()[0])
        edges = np.roll(points, -1, axis=0) - points
        distance = np.linalg.norm(points + edges / 2 - row["eye"], axis=1)
        self.points = np.roll(points, -int(np.argmin(distance)), axis=0)
        a, b, c, d = self.points
        self.w = np.linalg.norm(b - a)
        self.d = np.linalg.norm((c + d - b - a) / 2)
        if not (5 < self.w < 6 and 7.5 < self.d < 10):
            raise ValueError(row["id"])
        self.brick = np.array([173, 87, 54]) * self.rng.uniform(0.94, 1.055)
        self.terrain = terrain
        # Step neighbouring pairs with the slope rather than tilting the floor.
        z = max(
            self.surface(0, 0), self.surface(self.w, 0), self.surface(self.w / 2, -1.3)
        )
        self.zero = math.ceil((z + 0.105) / 0.15) * 0.15
        self.mirror = (self.address if self.filey else self.address // 2) % 2 == 0
        self.door = self.w - 1.28 if self.mirror else 1.28
        self.other = self.w - self.door

    def xy(self, x, y):
        a, b, c, d = self.points
        u, v = x / self.w, y / self.d
        return (a + (b - a) * u) * (1 - v) + (d + (c - d) * u) * v

    def surface(self, x, y):
        east, north = self.xy(x, y)
        u, v = (east + 2240) / 8, (1600 - north) / 8
        i, j = int(u), int(v)
        u -= i
        v -= j
        g = self.terrain
        return (
            g[j, i] * (1 - max(u, v))
            + g[j + 1, i + 1] * min(u, v)
            + g[j, i + 1] * max(0, u - v)
            + g[j + 1, i] * max(0, v - u)
        )

    def finish(self):
        # Bilinear placement preserves all four surveyed corners, including skew.
        for role, faces in self.parts.items():
            xyz = np.array([p for p, _ in faces])
            xyz[:, :, :2] = self.xy(xyz[:, :, 0:1], xyz[:, :, 1:2])
            xyz[:, :, 2] += self.zero
            self.parts[role] = [(p, c) for p, (_, c) in zip(xyz, faces, strict=True)]
        return self

    def box(self, x, y, z, w, d, h, color=METAL, role="paint"):
        super().box(x, y, z, w, d, h, color, role)

    def glazing(self, x, z, w, h, balcony=False, patio=False):
        """Recess sash behind brick jambs, with occasional part-drawn blinds."""
        b = self.box
        b(x, 0.085, z, w, 0.085, h, METAL)
        pane = self.rng.choice(
            [(67, 84, 101), (93, 103, 109), (71, 87, 98), (104, 111, 121)]
        )
        b(x, 0.039, z + 0.052, w - 0.102, 0.017, h - 0.104, pane, "glass")
        if self.rng.random() < 0.48:
            drop = self.rng.uniform(0.12, 0.58) * h
            b(
                x,
                0.025,
                z + h - drop - 0.048,
                w - 0.112,
                0.013,
                drop,
                self.rng.choice([(153, 149, 142), (125, 127, 123), (176, 172, 158)]),
                "plain",
            )
        if h > 1.7 and not patio:
            b(x, 0.019, z + 0.84, w - 0.044, 0.047, 0.049)
        if patio or w > 1.64:
            b(x, 0.016, z, 0.06, 0.053, h)
        b(x, -0.03, z - 0.032, w + 0.052, 0.186, 0.041, TRIM)
        if balcony:
            # Juliet safety glass is clear. Represent edges and fixings only
            # because the district's glass shader is opaque.
            for side in (-1, 1):
                u = x + side * (w * 0.5 + 0.23)
                b(u, -0.118, z, 0.024, 0.025, 1.068, ZINC)
                for t in (0.093, 0.992):
                    b(u, -0.06, z + t, 0.055, 0.143, 0.051, ZINC)
            b(x, -0.118, z + 1.048, w + 0.55, 0.045, 0.039, ZINC)
            b(x, -0.118, z, w + 0.46, 0.025, 0.023, (119, 142, 146), "glass")

    def entrance(self, x, z, w, h):
        b = self.box
        side = 1 if self.mirror else -1
        b(x, 0.034, z, w, 0.157, h, DARK)
        b(x, -0.043, z + 0.04, w - 0.119, 0.061, h - 0.108, (67, 66, 63))
        b(x, -0.088, z + 1.10, 0.32, 0.051, 0.78, METAL)
        b(x, -0.117, z + 1.15, 0.235, 0.022, 0.68, (61, 80, 87), "glass")
        b(x, -0.1, z + 0.73, 0.293, 0.035, 0.065, ZINC)
        b(x - side * 0.339, -0.118, z + 0.95, 0.056, 0.089, 0.224, ZINC)
        b(x, -0.54, z + h + 0.117, 1.736, 1.105, 0.163, TRIM)
        b(x, -0.542, z + h + 0.277, 1.79, 1.135, 0.041, METAL)
        b(x + side * 0.73, -0.062, z + 1.83, 0.076, 0.126, 0.21, (122, 124, 117))
        b(
            x + side * 0.73,
            -0.123,
            z + 1.854,
            0.069,
            0.034,
            0.149,
            (217, 214, 191),
            "plain",
        )
        b(x - side * 0.719, -0.029, z + 1.965, 0.22, 0.049, 0.121, DARK)
        b(x, -0.55, -0.56, 1.29, 1.18, 0.585, CONCRETE, "stone")
        ground = self.surface(x, -1.64) - self.zero
        if ground < -0.18:
            b(
                x,
                -1.284,
                ground - 0.3,
                1.36,
                0.356,
                0.312 - ground * 0.5,
                CONCRETE,
                "stone",
            )

    def wall(self, back):
        b = self.box
        if back:
            self.angles.append((math.pi, self.w, self.d))
        # Build around the openings, leaving the painted frames in shadow.
        for level in range(3 if self.hexham else 2):
            lo = 2.74 * level
            top = (
                self.eaves
                if (level == 2 or level == 1 and not self.hexham)
                else lo + 2.74
            )
            door, other = (self.other, self.door) if back else (self.door, self.other)
            if back:
                windows = (
                    [(door, 1.42, 1.21), (other, 1.41, 1.21)]
                    if level
                    else [(door, 1.57, 1.17), (other, 1.95, 2.15)]
                )
            elif not level:
                windows = [(door, 1.061, 2.15), (other, 1.206, 1.099)]
            elif level == 1:
                windows = (
                    [(door, 1.025, 2.106), (other, 1.108, 2.106)]
                    if self.hexham
                    else [(door, 1.053, 1.028), (other, 1.049, 2.106)]
                )
            else:
                windows = [(door, 1.04, 1.05), (other, 1.035, 2.14)]
            last = 0.0
            head = lo + (2.46 if level else 2.21)
            for x, w, h in sorted(windows):
                left, right = x - w / 2, x + w / 2
                b(
                    (last + left) / 2,
                    0.118,
                    lo,
                    left - last,
                    0.236,
                    top - lo,
                    self.brick,
                    "brick",
                )
                bottom = head - h
                b(x, 0.118, lo, w, 0.236, bottom - lo, self.brick, "brick")
                b(x, 0.118, head, w, 0.236, top - head, self.brick, "brick")
                if not level and not back and x == door:
                    self.entrance(x, bottom, w, h)
                else:
                    balcony = (
                        not back
                        and level == 1
                        and (x == door if self.hexham else x == other)
                    )
                    self.glazing(x, bottom, w, h, balcony, back and not level and h > 2)
                last = right
            b(
                (last + self.w) / 2,
                0.118,
                lo,
                self.w - last,
                0.236,
                top - lo,
                self.brick,
                "brick",
            )
            if level:
                b(
                    self.w / 2,
                    -0.007,
                    lo - 0.018,
                    self.w,
                    0.027,
                    0.121,
                    self.brick * 0.91,
                    "brick",
                )
        b(self.w / 2, 0, self.eaves - 0.047, self.w, 0.18, 0.135)
        b(self.w / 2, -0.122, self.eaves - 0.054, self.w, 0.126, 0.097, DARK)
        if self.mirror:
            b(0.082, -0.068, -0.21, 0.074, 0.085, self.eaves + 0.179, DARK)
            for z in (1.33, 3.72, 5.09):
                b(0.082, -0.077, z, 0.098, 0.106, 0.044, TRIM)
        if back:
            self.angles.pop()
        else:
            b(self.other + 0.787, -0.053, 1.97, 0.125, 0.114, 0.119, TRIM)
            b(self.other - 0.79, -0.032, 0.389, 0.415, 0.087, 0.519, (183, 181, 170))

    def store(self):
        # Paired ventilated brick refuse stores beside the pedestrian entrances.
        b = self.box
        x = self.w - 0.69 if self.mirror else 0.69
        y = -2.397
        low = self.surface(x, y) - self.zero
        b(x, y, low - 0.344, 1.29, 0.177, 1.273, self.brick, "brick")
        for i in range(5):
            b(
                x + (i - 2) * 0.269,
                y,
                low + 0.929,
                0.183,
                0.177,
                0.122,
                self.brick,
                "brick",
            )
        b(x, y, low + 1.051, 1.29, 0.177, 0.242, self.brick, "brick")
        b(x, y + 0.429, low + 1.293, 1.32, 1.067, 0.064, TRIM)
        for side in (-1, 1):
            b(x + side * 0.597, y + 0.491, low - 0.178, 0.077, 0.829, 1.47, METAL)
        b(x, y + 0.905, low - 0.211, 1.238, 0.089, 1.484, TRIM)

    def roof(self):
        b = self.box
        e = self.eaves
        w = self.w
        d = self.d
        top = e + self.rise
        b(w / 2, d / 2, -1.25, w, d, 1.26, self.brick * 0.85, "brick")
        for x in (0.095, w - 0.095):
            b(x, d / 2, 0, 0.19, d - 0.472, e, self.brick, "brick")
        b(w / 2, d / 2, e - 0.033, w, d, 0.107, METAL)
        for x in (0, w):
            self.poly([(x, 0, e), (x, d, e), (x, d * 0.5, top)], self.brick, "brick")
        for y in (0, d):
            z = e + 0.068
            self.poly(
                [
                    (0, y, z),
                    (w, y, z),
                    (w, d * 0.5, top + 0.075),
                    (0, d * 0.5, top + 0.075),
                ],
                SLATE,
                "tile",
            )
        b(w / 2, d / 2, top + 0.066, w, 0.176, 0.094, TRIM)
        if self.filey:
            # Centre dormer with folded metal cheek panels and a flat cap.
            left = w * 0.5 - 0.858
            y = 1.367
            z = e + 2.244
            back = (z - e) * d * 0.5 / self.rise
            for x in (left, left + 1.716):
                self.poly([(x, y, e + 0.926), (x, back, z), (x, y, z)], TRIM, "paint")
            b(w * 0.5, (y + back) / 2, z, 2.015, back - y + 0.295, 0.121, METAL)
            b(w * 0.5, (y + back) / 2, z + 0.121, 2.052, back - y + 0.315, 0.048, TRIM)
            b(w * 0.5, y, e + 0.83, 1.716, 0.167, 1.41, TRIM)
            self.angles.append((0, 0, y - 0.16))
            self.glazing(w * 0.5, e + 1.137, 1.365, 1.008)
            self.angles.pop()


def build():
    report = json.loads(REPORT.read_bytes())
    rows = {row["id"]: row for row in report["buildings"] + report["extension"]}
    grid = np.array(report["terrain"]["cm"]) * 0.01
    buildings = {}
    for feature in json.loads(MAP.read_bytes())["features"]:
        key = feature["id"]
        if key not in IDS:
            continue
        corners = np.asarray(feature["geometry"]["coordinates"][0][:-1]) - [
            442960,
            110840,
        ]
        if corners.shape != (4, 2) or not np.allclose(
            corners, rows[key]["outline"][0][:-1], rtol=0, atol=0.006
        ):
            raise ValueError(key)
        house = House(corners, rows[key], int(key[4:]), grid)
        house.wall(False)
        house.wall(True)
        house.roof()
        house.store()
        buildings[key] = house.finish()
    if buildings.keys() != IDS or len(IDS) != 36:
        raise ValueError("Incomplete Centenary Quay rows")
    return buildings
