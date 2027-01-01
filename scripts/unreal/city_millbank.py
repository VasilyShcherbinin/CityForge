"""Millbank Street warehouse and office on the surveyed industrial parcel."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from city_stmary import BLACK, DARK, FRAME, IVORY
from city_stmary import Plot as Terrace
from port_harbour import opening
from west_gate import prism

REGISTER = json.loads(Path("studies/city-pass/millbank.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@lru_cache(maxsize=1)
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {
        r["id"]: r
        for r in v["extension"] + v["buildings"]
        if r["id"] in ("way/289405947", "way/289406013")
    }


class Plot(Terrace):
    def shutter(self, x, z, w):
        self.box(x, -0.097, z, w, 0.192, 4.239, (143, 146, 148), "paint")
        for b in np.arange(z + 0.172, z + 4.16, 0.172):
            self.box(x, -0.214, b, w, 0.048, 0.027, (101, 111, 117), "paint")
        for s in (-1, 1):
            self.box(
                x + s * (w / 2 + 0.069),
                -0.184,
                z - 0.238,
                0.151,
                0.217,
                4.658,
                IVORY,
                "paint",
            )
        self.box(x, -0.173, z + 4.204, w + 0.294, 0.241, 0.144, IVORY, "paint")

    def roof(self, shape, peak, height, grade, n, span, strip, left, right):
        prism(
            self,
            shape,
            -1.642,
            height,
            self.wall,
            "brick",
            0,
            peak,
            grade,
            (170, 175, 174),
        )
        for y in np.linspace(left, right, n):
            for s in (-1, 1):
                a, b = peak + s * (span - 0.5 * strip), peak + s * (span + 0.5 * strip)
                self.poly(
                    [
                        (x, j, height - abs(x - peak) * grade + 0.034)
                        for x, j in (
                            (a, y - 0.536),
                            (b, y - 0.536),
                            (b, y + 0.536),
                            (a, y + 0.536),
                        )
                    ],
                    (120, 136, 140),
                    "glass",
                )

    def generate(self):
        # Split around the yard and use the three independent ridge runs visible
        # in the overhead view. The street office has its own flat strip.
        rest = self.shape

        def take(x, y, a, b):
            nonlocal rest
            mask = sh.box(x, y, a, b)
            part = rest.intersection(mask)
            rest = rest.difference(mask)
            return part

        self.wall = (116, 71, 53)
        office = take(-10, -1, 8, 5.641)
        self.body(office, 5.524)
        self.roof(
            take(-10, 5.641, 9, self.q[10, 1]),
            0.514,
            5.973,
            0.094,
            4,
            3.054,
            2.348,
            8.448,
            22.627,
        )
        self.roof(
            take(-10, self.q[10, 1], 21.369, self.q[5, 1]),
            7.956,
            6.711,
            0.101,
            14,
            6.793,
            6.841,
            26.839,
            69.492,
        )
        # Open side shed has a dark, set-back fenced entrance.
        store = take(21.369, 30.15, 34.0, self.q[3, 1])
        self.roof(store, 26.593, 6.158, 0.193, 6, 2.697, 1.729, 33.029, 47.811)
        self.body(rest, 4.332)
        # Office is brick to Millbank Street, with white lintels and a recessed
        # central door. The panelled metal return angles into the yard.
        z = self.base
        for x in np.linspace(-4.382, 4.382, 4):
            opening(self, x, 0.082, z + 3.513, 2.315, 1.307, 3, 1, FRAME)
        for x in (-3.79, 3.79):
            opening(self, x, 0.112, z + 1.146, 1.982, 1.329, 3, 1, FRAME)
            self.box(x, -0.121, z + 2.476, 2.258, 0.267, 0.203, IVORY, "stone")
        self.box(0, -0.082, z - 0.191, 3.117, 0.201, 2.644, (33, 38, 36), "paint")
        self.box(0, -0.166, z + 2.464, 3.324, 0.349, 0.262, IVORY, "stone")
        self.box(0, -0.13, 5.382, 12.097, 0.279, 0.167, BLACK, "paint")
        for edge, top in ((7, 5.513), (9, 5.314)):
            w = self.run(edge)
            self.box(0, -0.044, -0.793, w, 0.114, top + 0.789, (62, 65, 69), "paint")
            for x in np.arange(-w / 2 + 0.094, w / 2, 0.247):
                self.box(
                    x, -0.113, -0.716, 0.061, 0.058, top + 0.688, (81, 84, 89), "paint"
                )
            self.box(0, -0.111, top - 0.092, w + 0.113, 0.221, 0.153, IVORY, "paint")
            if edge == 9:
                self.shutter(-2.04, z, 4.294)
                self.door_leaf(-5.627, z, DARK)
            self.angles.pop()
        self.run(10)
        w = np.linalg.norm(self.q[11] - self.q[10])
        self.box(0, -0.117, 4.892, w, 0.261, 0.397, DARK, "paint")
        self.angles.pop()
        self.run(1)
        self.box(0, -0.083, z - 0.177, 10.665, 0.174, 5.049, (38, 41, 42), "paint")
        self.rail(0, 0.336, z - 0.104, 10.413, 1.97)
        self.angles.pop()


def build(m, key):
    s = REGISTER[key]
    obj = Plot(surveyed()[s["alignment"]], s)
    obj.generate()
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
