"""Saltmarsh Road elevation. Keep the dedicated hangar datum from ocean/museum.py."""

import json
import math
from pathlib import Path

import numpy as np
from union_castle import Geometry

ID = "way/31861783"
BASE = 2.60


def frame():
    src = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    row = next(r for r in src["buildings"] if r["id"] == ID)
    pts = np.asarray(row["outline"][0])
    edges = np.diff(pts, axis=0)
    i = np.linalg.norm(edges, axis=1).argmax()
    a = pts[i]
    u = edges[i] / np.linalg.norm(edges[i])
    xy = (pts - a) @ np.array([u, [-u[1], u[0]]]).T
    w = np.median(xy[(xy[:, 1] > 15) & (xy[:, 1] < 25), 1])
    x, y = xy[xy[:, 1] > 25].mean(axis=0)
    return (math.atan2(u[1], u[0]), *a), w, x, y


def build():
    m = Geometry()
    angle, w, x, y = frame()
    m.angles.append(angle)
    silver = (191, 197, 201)
    dark = (64, 73, 82)
    blue = (35, 73, 119)
    # Smooth collars where the curved shoulders meet the horizontal siding.
    for side in [-1, 1]:
        for i in range(4):
            m.box(
                x + side * (2.54 + (i + 0.5) * 1.29),
                w + 0.147,
                BASE + 0.05,
                1.282,
                0.032,
                9.47,
                silver,
                "metal",
            )
        for i in range(5):
            m.box(
                x + side * (2.54 + i * 1.29),
                w + 0.17,
                BASE + 0.05,
                0.038,
                0.042,
                9.47,
                (148, 155, 158),
                "metal",
            )
        m.box(
            x + side * 2.54, y + 0.174, BASE + 0.06, 0.055, 0.07, 10.1, silver, "metal"
        )
        m.box(
            x + side * 6.26,
            y - 1.18,
            BASE + 0.06,
            0.12,
            0.09,
            3.8,
            (94, 148, 127),
            "paint",
        )
        m.box(
            x - 11.7 + side * 0.13,
            w + 0.35,
            BASE + 1.03,
            0.051,
            0.12,
            0.32,
            dark,
            "metal",
        )
    for dx in [-1.60, 0, 1.60]:
        for z in (0.38, 1.42, 2.78):
            m.box(x - 11.7 + dx, w + 0.344, BASE + z, 0.1, 0.048, 0.125, dark, "metal")
    # Scaled enamel plaque and concentric discs, deliberately no applied bitmap.
    u = x - 17.05
    z = BASE + 4.68
    m.box(u, w + 0.20, z - 0.69, 2.78, 0.11, 1.38, dark, "metal")
    m.box(u, w + 0.27, z - 0.645, 2.70, 0.06, 1.29, (235, 232, 217), "paint")
    for s in [-1, 1]:
        for i in range(3):
            span = 1.04 - i * 0.17
            m.box(
                u + s * span / 2,
                w + 0.33,
                z + 0.1 - i * 0.098,
                span,
                0.041,
                0.065,
                blue,
                "paint",
            )
    for i, (radius, color) in enumerate(
        [(0.49, blue), (0.43, silver), (0.33, (93, 155, 191)), (0.20, blue)]
    ):
        m.poly(
            [
                (
                    u + radius * math.sin(t),
                    w + 0.366 + i * 0.012,
                    z + radius * math.cos(t),
                )
                for t in np.arange(24) * math.tau / 24
            ],
            color,
            "paint",
        )
    m.box(u, w + 0.21, BASE + 2.87, 0.69, 0.1, 0.5, silver, "paint")
    m.box(u, w + 0.28, BASE + 3.19, 0.62, 0.05, 0.12, (162, 64, 58), "paint")
    return {ID: m}
