"""Chambers forecourt and joinery, from the Canute Road photographic study."""

import json
import math

import numpy as np
from empress import Block
from marina_street import V2

ID = "way/184356108"
STONE = (193, 178, 154)
IVORY = (224, 219, 204)
IRON = (49, 52, 49)
BRICK = (143, 66, 52)


def build():
    m = Block()
    row = next(
        r
        for r in json.loads((V2 / "report.json").read_bytes())["buildings"]
        if r["id"] == ID
    )
    coords = np.array(row["outline"][0])
    edges = np.diff(coords, axis=0)
    edge = edges[np.argmin(edges[:, 0])]
    axis = edge / np.linalg.norm(edge)
    origin = coords[np.argmin(edges[:, 0])] + edge - 10.2 * axis
    m.angles.append((math.atan2(axis[1], axis[0]), *origin))
    # Preserve the entrance steps. Railing in two fields separated by a stone-capped pier.
    for x in (0.15, 2.58, 6.34, 10.07):
        m.box(x, -1.66, 2.61, 0.39, 0.39, 1.64, BRICK, "brick")
        for z in (3.13, 3.86, 4.17):
            m.box(x, -1.66, z, 0.42, 0.42, 0.097, STONE, "stone")
        m.box(x, -1.66, 4.27, 0.49, 0.49, 0.089, IVORY, "stone")
    for x in (4.46, 8.21):
        m.box(x, -1.66, 2.6, 3.52, 0.273, 0.61, BRICK, "brick")
        m.box(x, -1.66, 3.21, 3.52, 0.32, 0.08, STONE, "stone")
        for z in (3.36, 4.07):
            m.box(x, -1.66, z, 3.51, 0.048, 0.041, IRON, "metal")
        for u in np.linspace(-1.62, 1.62, 22):
            m.box(x + u, -1.66, 3.28, 0.024, 0.024, 0.91, IRON, "metal")
            m.box(x + u, -1.66, 4.153, 0.043, 0.043, 0.061, IRON, "metal")
    for side in [-1, 1]:
        m.box(
            1.35 + side * 0.09,
            -0.252,
            4.35,
            0.053,
            0.074,
            0.31,
            (166, 138, 84),
            "metal",
        )
        for z in (3.4, 4.25, 5.10, 5.83):
            m.box(1.35 + side * 0.91, -0.24, z, 0.245, 0.115, 0.11, STONE, "stone")
    for x in (4.67, 8.12):
        for u in (-0.87, -0.51, 0.51, 0.87):
            m.box(x + u, -0.211, 4.09, 0.028, 0.04, 1.7, IVORY, "paint")
        for z in (4.47, 5.41):
            m.box(x, -0.229, z, 2.24, 0.04, 0.05, IVORY, "paint")
        for i in range(13):

            def point(t, r, x=x):
                return (
                    x + (1.14 + r) * math.cos(t),
                    -0.233,
                    5.89 + (0.58 + r) * math.sin(t),
                )

            a = i * math.pi / 13 + 0.011
            b = (i + 1) * math.pi / 13 - 0.011
            m.poly(
                [point(a, 0), point(a, 0.2), point(b, 0.2), point(b, 0)],
                STONE if i == 6 else BRICK,
                "plain",
            )
    return {ID: m}
