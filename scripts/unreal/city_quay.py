"""Centenary Quay. Refine the frontage using the completed Victoria Road view."""

import json
import math
from functools import lru_cache

import numpy as np
from precinct_north import logo
from woolston_rows import IDS, MAP, METAL, REPORT, House

KEYS = REPLACE = IDS


class Front(House):
    def store(self):
        # Put the store beside the approach. The previous paired cupboards
        # stood across the entrance path, in front of each door.
        side = 1 if self.mirror else -1
        x = self.other + side * 0.38
        y = -2.34
        low = self.surface(x, y) - self.zero
        b = self.box
        b(x, y, low - 0.36, 1.29, 0.177, 1.28, self.brick, "brick")
        for i in range(5):
            b(
                x + (i - 2) * 0.269,
                y,
                low + 0.92,
                0.183,
                0.177,
                0.122,
                self.brick,
                "brick",
            )
        b(x, y, low + 1.042, 1.29, 0.177, 0.242, self.brick, "brick")
        b(x, y + 0.429, low + 1.284, 1.32, 1.067, 0.064, METAL)
        for s in (-1, 1):
            b(x + s * 0.597, y + 0.491, low - 0.178, 0.077, 0.829, 1.47, METAL)
            for i in range(6):
                b(
                    x + s * 0.641,
                    y + 0.496,
                    low + 0.01 + i * 0.20,
                    0.024,
                    0.804,
                    0.184,
                    (77, 80, 83),
                )
        b(x, y + 0.905, low - 0.211, 1.238, 0.089, 1.484, METAL)
        self.bounds = [
            (x + dx, y + dy, 0.27) for dx in (-0.41, 0, 0.41) for dy in (0.08, 0.68)
        ]

    def shrub(self, x, y, r):
        rng = self.rng
        h = rng.uniform(0.61, 0.80)
        z = self.surface(x, y) - self.zero
        tint = np.array([96, 119, 48]) * rng.uniform(0.74, 1.14)
        a = np.linspace(0, math.tau, 9)[:-1]
        base = np.column_stack((np.cos(a), np.sin(a))) * r
        last = None
        for scale, dz in ((0.71, -0.12), (1.0, 0.56 * h), (0.70, h * 0.92), (0.31, h)):
            xy = base * scale * rng.uniform(0.89, 1.1, (8, 1)) + [x, y]
            ring = np.column_stack((xy, z + dz + rng.uniform(-0.06, 0.06, 8)))
            if last is not None:
                for i in range(8):
                    self.poly(
                        [last[i - 1], last[i], ring[i], ring[i - 1]],
                        tint * rng.uniform(0.78, 1.16),
                        "plain",
                    )
            last = ring
        self.poly(ring, tint, "plain")
        for _ in range(65):
            a = rng.uniform(0, math.tau)
            dz = rng.uniform(0.08, 1)
            u, v = math.cos(a), math.sin(a)
            leaf = rng.uniform(0.045, 0.083)
            d = r * rng.uniform(0.89, 1.2) * (1 - max(0, dz - 0.68) * 1.15)
            centre = np.array([x + u * d, y + v * d, z + h * dz])
            t = np.array([-v, u, 0]) * leaf
            tip = np.array([u, v, 1.35]) * leaf
            self.poly(
                [centre - tip, centre + t, centre + tip, centre - t],
                tint * rng.uniform(0.72, 1.32),
                "plain",
            )

    def garden(self):
        b = self.box
        side = 1 if self.mirror else -1
        # Paving follows the local terrain triangles down to the pavement.
        for j in range(6):
            y = -1.42 - 0.47 * j
            for i in range(3):
                x = self.door + (i - 1) * 0.494
                pts = [
                    (x + u, y + v, self.surface(x + u, y + v) - self.zero + 0.049)
                    for u, v in (
                        (-0.243, -0.23),
                        (0.243, -0.23),
                        (0.243, 0.23),
                        (-0.243, 0.23),
                    )
                ]
                self.poly(
                    pts,
                    np.array([178, 168, 148]) * self.rng.uniform(0.95, 1.045),
                    "stone",
                )
        # Corbelled soldier bands and utility cabinet above the plinth.
        for k in range(1, 3 if self.hexham else 2):
            for x in np.arange(0.065, self.w - 0.06, 0.13):
                b(
                    x,
                    -0.026,
                    k * 2.74 + 0.015,
                    0.122,
                    0.043,
                    0.188,
                    self.brick * self.rng.uniform(0.91, 1.09),
                    "brick",
                )
        b(self.other + side * 0.95, -0.067, 0.34, 0.398, 0.102, 0.573, (203, 200, 188))
        b(self.other + side * 0.95, -0.126, 0.39, 0.356, 0.024, 0.474, (183, 180, 171))
        for x in (self.other - 0.8, self.other + 0.8):
            b(x, -0.088, 2.02, 0.14, 0.067, 0.141, METAL)
        logo(
            self,
            str(self.address),
            self.door - side * 0.72,
            0.102,
            2.03,
            0.33,
            0.145,
            (238, 232, 216),
            METAL,
        )
        for i in range(6):
            x = self.other + side * (i - 2) * 0.415
            y = -3.09 + self.rng.uniform(-0.08, 0.08)
            self.shrub(x, y, 0.345)
            if i % 2 == 0:
                self.bounds.append((x, y, 0.31))
        for x, y, r in self.bounds:
            yield (*self.xy(x, y), r)


@lru_cache
def homes():
    report = json.loads(REPORT.read_bytes())
    rows = {r["id"]: r for r in report["extension"]}
    terrain = np.array(report["terrain"]["cm"]) * 0.01
    result = {}
    for f in json.loads(MAP.read_bytes())["features"]:
        key = f["id"]
        if key not in KEYS:
            continue
        pts = np.array(f["geometry"]["coordinates"][0][:-1]) - [442960, 110840]
        if not np.allclose(pts, rows[key]["outline"][0][:-1], rtol=0, atol=0.006):
            raise ValueError(key)
        h = Front(pts, rows[key], int(key[4:]), terrain)
        h.wall(False)
        h.wall(True)
        h.roof()
        h.store()
        stops = list(h.garden())
        result[key] = (h.finish(), stops)
    return result


def blockers():
    return [p for _, stops in homes().values() for p in stops]


def build(m, key):
    h, _ = homes()[key]
    for role, parts in h.parts.items():
        m.parts[role].extend(parts)
