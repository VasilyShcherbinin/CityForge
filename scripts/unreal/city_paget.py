"""Paget Street parking on a spurious assumed-height footprint, in ENU metres."""

import json
from itertools import pairwise
from types import SimpleNamespace

import numpy as np
from city_bryanston import REPORT, House

KEYS = REPLACE = {"way/185010586"}


def build(m, key):
    row = next(
        r for r in json.loads(REPORT.read_bytes())["extension"] if r["id"] == key
    )
    a, b, c, _, _ = np.array(row["outline"][0])
    w = np.linalg.norm(c - b)
    length = np.linalg.norm(a - b)
    lot = SimpleNamespace(origin=b, u=(c - b) / w, v=(a - b) / length, z=0)

    def panel(x, y, x1, y1, h, colour, role="plain"):
        # Subdivide to drape the paint and the asphalt over the same DTM.
        xs = np.linspace(x, x1, int(np.ceil((x1 - x) / 0.88)) + 1)
        ys = np.linspace(y, y1, int(np.ceil((y1 - y) / 0.88)) + 1)

        def vertex(i, j):
            return [*(b + i * lot.u + j * lot.v), House.surface(lot, i, j) + h]

        for i, t in pairwise(xs):
            for j, r in pairwise(ys):
                m.poly(
                    [vertex(i, j), vertex(t, j), vertex(t, r), vertex(i, r)],
                    colour,
                    role,
                )

    panel(0, 0, w, length, 0.052, (96, 94, 87), "stone")
    chalk = (174, 166, 143)
    for i in range(7):
        x = w / 2 + (i - 3) * 2.424
        for y in (1.264, 6.215):
            panel(
                x,
                y,
                x + 0.098,
                y + 4.792,
                0.073,
                chalk if i % 3 else (158, 151, 138),
                "paint",
            )
    for y in (1.131, 6.107, 11.117):
        panel(w / 2 - 7.271, y, w / 2 + 7.358, y + 0.087, 0.074, chalk, "paint")
