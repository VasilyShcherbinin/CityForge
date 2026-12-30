"""Admirals Quay joinery and roof edges on the actual v2 panel planes, ENU metres."""

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import trimesh
from frontages import MODEL, REPORT
from union_castle import Geometry

SOURCE = Path("runs/v2/glb/CityForge")
IDS = {"way/184359510": "Moresby Tower", "way/509291786": "Hawkins Tower"}
SILVER = (142, 150, 151)
FRAME = (45, 55, 64)
EDGE = (62, 77, 87)


def panels(scene, row, group):
    start, stop = row["faces"][group]
    mesh = scene.geometry[group]
    tr = mesh.vertices[mesh.faces[start:stop]][:, :, [0, 2, 1]] * [1, -1, 1]
    if not (
        np.array_equal(tr[::2, 0], tr[1::2, 0])
        and np.array_equal(tr[::2, 2], tr[1::2, 1])
    ):
        raise ValueError("Changed v2 panel triangulation")
    return tr[::2]


class Detail(Geometry):
    def along(self, panel):
        a, b, c = panel
        dx, dy = b[:2] - a[:2]
        self.angles = [0, (math.atan2(dy, dx), *a[:2])]
        return math.hypot(dx, dy), a[2], c[2] - a[2]

    def channel(self, x, z, w, h, colour, depth=0.054):
        # Three exposed sides of an aluminium cover section, buried back edge.
        y = -depth
        self.poly(
            [(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)],
            colour,
            "paint",
        )
        if w < h:
            for u in [x, x + w]:
                self.poly(
                    [(u, y, z), (u, 0.01, z), (u, 0.01, z + h), (u, y, z + h)],
                    colour,
                    "paint",
                )
        else:
            for v in [z, z + h]:
                self.poly(
                    [(x, y, v), (x + w, y, v), (x + w, 0.01, v), (x, 0.01, v)],
                    colour,
                    "paint",
                )

    def joinery(self, panes):
        # Pane extents come from the release, including its 56 mm joints.
        ends = {}
        for i, pane in enumerate(panes):
            w, z, h = self.along(pane)
            a, b, _ = pane
            tangent = (b[:2] - a[:2]) / w
            for p in (a[:2] - 0.028 * tangent, b[:2] + 0.028 * tangent):
                # Float-converted neighbouring panes can straddle a millimetre
                # rounding boundary. Match joints within 1 mm before export.
                key = tuple(np.round([*p, z, h], 3))
                if key not in ends:
                    for i0 in (-0.001, 0, 0.001):
                        for j0 in (-0.001, 0, 0.001):
                            other = (
                                round(key[0] + i0, 3),
                                round(key[1] + j0, 3),
                                *key[2:],
                            )
                            if other in ends:
                                key = other
                ends[key] = self.angles, (p - a[:2]) @ tangent, z, h
            self.channel(-0.026, z - 0.023, w + 0.052, 0.048, EDGE, 0.034)
            self.channel(-0.026, z + h - 0.025, w + 0.052, 0.047, FRAME, 0.037)
            if h < 1.85:
                self.channel(-0.045, z - 0.073, w + 0.09, 0.046, SILVER, 0.123)
            elif z > 9 and h > 2.65 and i % 29 == 3 and 1.05 < w < 1.6:
                # Top-hung opening lights above the existing spandrel.
                bottom, top = z + 0.67, z + h * 0.67
                screen = [
                    (0.045, -0.205, bottom),
                    (w - 0.045, -0.205, bottom),
                    (w - 0.045, -0.03, top),
                    (0.045, -0.03, top),
                ]
                self.poly(screen, (56, 80, 96), "glass")
                for x in [0.045, w - 0.08]:
                    self.poly(
                        [
                            (x, -0.21, bottom),
                            (x + 0.035, -0.21, bottom),
                            (x + 0.035, -0.032, top),
                            (x, -0.032, top),
                        ],
                        FRAME,
                        "paint",
                    )
                self.box(
                    w / 2, -0.206, bottom - 0.03, w - 0.06, 0.06, 0.047, FRAME, "paint"
                )
        for transform, x, z, h in ends.values():
            self.angles = transform
            self.channel(x - 0.031, z, 0.062, h, FRAME)

    def fins(self, panels, glass, moresby):
        # Thin raised vertical seams on the darker core panels. Stop before
        # the glazing and resume at the lintel, keeping the reveal clear.
        for a, b, c in panels:
            w, z, h = self.along((a, b, c))
            u = (b[:2] - a[:2]) / w
            normal = np.array([u[1], -u[0]])
            if moresby:
                on_core = u[0] > 0.99 and 77.8 < a[1] < 78.03
            else:
                on_core = 0.6 < u[0] < 0.7 and 110 < a[1] < 113
            if not on_core:
                continue
            rel = glass[:, :, :2] - a[:2]
            overlap = (
                (np.abs((rel[:, 0] @ normal) - 0.044) < 0.003)
                & (glass[:, 0, 2] > z)
                & (glass[:, 2, 2] < z + h)
            )
            holes = glass[overlap]
            for x in np.arange(0.056, w, 0.172):
                spans = [(0.015, h - 0.03)]
                for window in holes:
                    lo, hi = (window[:2, :2] - a[:2]) @ u
                    if lo - 0.08 < x < hi + 0.08:
                        spans = [
                            (0.015, window[0, 2] - z - 0.12),
                            (window[2, 2] - z + 0.08, z + h - window[2, 2] - 0.095),
                        ]
                for low, height in spans:
                    if height > 0.04:
                        self.channel(x, z + low, 0.024, height, (79, 48, 40), 0.041)

    def crown(self, walls, moresby):
        for panel in walls:
            w, _z, _h = self.along(panel)
            a, b, c = panel
            top = c[2]
            if w < 2 or top < (76 if moresby else 43):
                continue
            self.box(w / 2, -0.034, top - 0.065, w, 0.218, 0.10, EDGE, "paint")
            if not moresby:
                continue
            # Only the two exposed west returns carry the projecting ledges.
            if (b[1] - a[1]) / w < -0.98 and (w > 8 or top > 81):
                length = w * 0.81
                self.box(w / 2, -0.457, top - 0.25, length, 1.13, 0.155, FRAME, "paint")
                self.box(
                    w / 2, -0.976, top - 0.104, length, 0.064, 0.116, SILVER, "paint"
                )
                for x in np.linspace(0.1 * w, 0.9 * w, math.ceil(length / 1.5) + 1):
                    self.box(x, -0.936, top - 0.1, 0.05, 0.05, 0.73, EDGE, "paint")
                self.box(
                    w / 2, -0.936, top + 0.593, length, 0.056, 0.048, SILVER, "paint"
                )
                for x in (0.16 * w, 0.84 * w):
                    self.box(x, -0.43, top - 0.43, 0.11, 1.06, 0.18, FRAME, "paint")
            if (b[0] - a[0]) / w < -0.95 and w > 15 and top < 80:
                for x in np.arange(1.15, w, 4.8):
                    self.box(x, 0.31, top, 0.14, 0.38, 0.58, SILVER, "paint")
                    self.box(x, -0.19, top + 0.45, 0.14, 1.55, 0.105, SILVER, "paint")


def build():
    for name, expected in [("report.json", REPORT), ("model.glb", MODEL)]:
        with (SOURCE / name).open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != expected:
                raise ValueError("Expected the Southampton v2 " + name)
    source = trimesh.load_scene(SOURCE / "model.glb", process=False)
    rows = {
        r["id"]: r
        for r in json.loads((SOURCE / "report.json").read_bytes())["buildings"]
    }
    m = Detail()
    for key, name in IDS.items():
        row = rows[key]
        if row["name"] != name:
            raise ValueError(key)
        glass = panels(source, row, "Glass")
        m.joinery(glass)
        for panel in panels(source, row, "Balustrades"):
            w, z, _h = m.along(panel)
            m.channel(-0.012, z - 0.004, w + 0.024, 0.06, EDGE, 0.051)
            for x in [0.074, w - 0.074]:
                m.box(x, -0.018, z + 0.059, 0.065, 0.063, 0.095, SILVER, "paint")
        moresby = name == "Moresby Tower"
        m.fins(panels(source, row, "Terracotta"), glass, moresby)
        m.crown(panels(source, row, "Walls"), moresby)
    m.angles = [0]
    return m
