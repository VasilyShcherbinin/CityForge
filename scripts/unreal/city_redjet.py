"""Town Quay Terminal 2 ticket-office entrance, retaining both OldPort ranges.

The survey ridge falls on the plot boundary. Remove both guessed flat
canopies, then put the common entrance in the named Red Jet mesh only.
The local roadway in the legacy quay is about 3.9 m below the real pier.
Use the inherited kerb elevation for the door, preserving measured relief.
"""

import json
from itertools import pairwise
from pathlib import Path

import numpy as np
import port_pier as pp
from precinct_north import frame, logo, panel, rod
from union_castle import Geometry

REGISTER = json.loads(Path("studies/city-pass/redjet.json").read_bytes())
KEYS = REPLACE = set(REGISTER)
OFFICE = "way/128360615"
SILVER = (199, 208, 214)
WHITE = (236, 234, 227)
DARK = (32, 39, 47)
RED = (167, 26, 50)


def retain(m, key, a, b):
    old = Geometry()
    pp.build(old, key)
    ab = b - a
    depth = np.array([-ab[1], ab[0]]) / np.linalg.norm(ab)
    removed = {}
    for role, faces in old.parts.items():
        q = np.array([v for v, _ in faces])
        y = (q[:, :, :2] - a) @ depth
        # Local depth isolates applied panels/posts from the host wall.
        # Rear rails, eaves, dormers and the long rainwater pipes survive.
        drop = (y.min(1) < -0.012) & (y.max(1) < 0.055) & (q[:, :, 2].max(1) < 3.50)
        if drop.any():
            removed[role] = int(drop.sum())
        for (v, col), skip in zip(faces, drop):
            if not skip:
                m.poly(v, col, role)
    expected = (
        {"paint": 176, "plain": 141, "glass": 2}
        if key == OFFICE
        else {"paint": 164, "plain": 40, "glass": 2}
    )
    if removed != expected:
        raise ValueError((key, "Review changes to inherited pier facade", removed))


def louvre(m, x, w, h):
    m.box(x, -0.064, 0.47, w, 0.095, h, WHITE, "paint")
    panel(m, x, 0.118, 0.54, w - 0.12, h - 0.14, DARK)
    for i in range(round((h - 0.21) / 0.093)):
        m.box(x, -0.133, 0.58 + i * 0.093, w - 0.14, 0.056, 0.058, SILVER, "paint")
    m.box(x, -0.161, 0.49, 0.044, 0.04, h - 0.04, WHITE, "paint")


def entrance(m):
    # Datum at the join. Closed sliding glazed leaves and paired sidelights.
    m.box(0, -0.144, 0.34, 4.54, 0.276, 2.99, DARK, "paint")
    cols = np.linspace(-2.19, 2.19, 7)
    for i, (left, right) in enumerate(pairwise(cols)):
        c = (left + right) / 2
        panel(
            m,
            c,
            0.296,
            0.398,
            0.725,
            2.15,
            [
                (76, 101, 106),
                (56, 87, 92),
                (37, 55, 61),
                (41, 58, 62),
                (62, 91, 94),
                (79, 105, 110),
            ][i],
            "glass",
        )
        panel(m, c, 0.296, 2.57, 0.725, 0.7, (90, 106, 111), "glass")
        panel(m, c, 0.304, 1.30, 0.725, 0.046, SILVER, "paint")
    for x in cols:
        m.box(x, -0.326, 0.37, 0.048, 0.079, 2.92, SILVER, "paint")
    for z, h in ((0.35, 0.09), (2.5, 0.13), (3.25, 0.076)):
        m.box(0, -0.336, z, 4.51, 0.072, h, WHITE, "paint")
    # Direction stripe and arrow on the outer door pane.
    panel(m, -1.45, 0.372, 0.47, 1.38, 0.69, (190, 205, 213), "paint")
    blue = (47, 84, 122)
    panel(m, -1.45, 0.383, 0.53, 0.10, 0.36, blue)
    m.poly(
        [(-1.67, -0.383, 0.855), (-1.23, -0.383, 0.855), (-1.45, -0.383, 1.086)],
        blue,
        "plain",
    )
    for s in (-1, 1):
        x = 2.45 * s
        rod(m, (x, -1.41, 0.3), (x, -1.41, 2.98), 0.143, SILVER, 14)
        for z in (0.38, 2.71):
            rod(m, (x, -1.41, z), (x, -1.41, z + 0.125), 0.172, WHITE, 14)
        # Glazed cover and pale structural truss. Glass surface rises
        # 4.1 m from the adjacent EA deck to the pair of ridge bars.
        m.poly(
            [
                (0, -1.95, 4.51),
                (s * 3.21, -1.95, 2.82),
                (s * 3.21, 0.03, 2.82),
                (0, 0.03, 4.51),
            ][::s],
            (136, 166, 181),
            "glass",
        )
        for u in (0.08, 0.93, 1.92, 2.91):
            m.box(u * s, -0.91, 4.39 - 0.526 * u, 0.098, 1.84, 0.093, pp.STEEL, "paint")
        for d in (0.34, 1.41):
            rod(m, (0, -d, 4.308), (s * 2.95, -d, 2.756), 0.101, WHITE, 4)
            rod(m, (s * 0.71, -d, 2.922), (s * 1.19, -d, 3.676), 0.062, WHITE, 4)
    for d in (0.34, 1.41):
        m.box(0, -d, 2.844, 5.4, 0.155, 0.147, WHITE, "paint")
        m.box(0, -d, 2.90, 0.117, 0.14, 1.42, WHITE, "paint")
    m.poly(
        [(-1.38, -1.53, 2.948), (1.38, -1.53, 2.948), (0, -1.53, 3.774)], WHITE, "paint"
    )
    logo(m, "RED JET", 0, 1.552, 3.15, 1.48, 0.304, DARK, None)
    panel(m, 0, 1.56, 2.787, 3.05, 0.185, RED, "paint")
    logo(m, "TICKET OFFICE", 0, 1.57, 2.88, 1.66, 0.114, WHITE, None)
    for x in (-1.09, 1.09):
        panel(m, x, 1.575, 2.866, 0.028, 0.083, WHITE)
        m.poly(
            [(x - 0.057, -1.575, 2.871), (x, -1.575, 2.81), (x + 0.057, -1.575, 2.871)],
            WHITE,
            "plain",
        )


def build(m, key):
    i = REGISTER[key]["front"]
    a, b = pp.outlines()[key][i : i + 2]
    retain(m, key, a, b)
    w = frame(m, a, b)
    sign = -1 if key == OFFICE else 1
    for z, h in ((0.48, 0.41), (1.55, 0.30), (2.39, 0.29), (3.18, 0.24)):
        m.box(sign * 1.13, -0.025, z, w - 2.26, 0.102, h, WHITE, "paint")
    if key == OFFICE:
        louvre(m, w / 2 - 3.47, 1.92, 1.89)
    for t in (6.25, 9.4, 11.59):
        louvre(m, sign * (t - w / 2), 1.29, 0.97)
    m.angles.pop()
    if key == OFFICE:
        frame(m, a, 2 * b - a)
        entrance(m)
        m.angles.pop()
