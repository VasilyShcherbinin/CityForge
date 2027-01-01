"""Terrain patches at two presumed six-metre buildings with no roof evidence."""

import json
from itertools import pairwise
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from city_bryanston import REPORT, House

REGISTER = json.loads(Path("studies/city-pass/openyards.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
MORTIMER = "way/759907254"
MEWS = "way/809969858"


def build(m, key):
    row = next(
        r for r in json.loads(REPORT.read_bytes())["extension"] if r["id"] == key
    )
    a, b, c, d, _ = np.array(row["outline"][0])
    # Bilinear boundary interpolation keeps all four corners on the source parcel.
    lot = SimpleNamespace(origin=a, u=np.array([1.0, 0.0]), v=np.array([0.0, 1.0]), z=0)

    def p(x, y, h):
        pt = (1 - y) * ((1 - x) * a + x * b) + y * ((1 - x) * d + x * c)
        return [*pt, House.surface(lot, *(pt - a)) + h]

    for i, (x, t) in enumerate(pairwise(np.linspace(0, 1, 10))):
        for j, (y, s) in enumerate(pairwise(np.linspace(0, 1, 9))):
            col = (130, 119, 102) if key == MORTIMER else (114, 111, 93)
            # South and east edges of the lane lose their paving under grass.
            if key == MEWS and (i >= 7 or j < 2):
                col = (76, 88, 49)
            m.poly(
                [p(x, y, 0.048), p(t, y, 0.048), p(t, s, 0.048), p(x, s, 0.048)],
                col,
                "stone",
            )
