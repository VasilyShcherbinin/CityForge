"""Street-facing gables on the 7–12 row, from the Walker & Waterer cover.
Use removals() and build() together. Reference and limits in photo-homes.md.
"""

import hashlib
import json
import math
from functools import lru_cache

import numpy as np
import trimesh
from frontages import MODEL, REPORT
from marina_homes import DARK, IVORY, V2, WHITE, orient, strip
from union_castle import Geometry

PAIRS = (("way/184996724", "way/184996743"), ("way/184996726", "way/184996745"))
BUFF = (187, 157, 116)
CAST = (209, 192, 164)
PANE = (46, 70, 95)


def frame(scene, row):
    first, last = row["faces"]["Masonry"]
    for a, b, c in scene.geometry["Masonry"].triangles[first:last:2, :, [0, 2, 1]] * [
        1,
        -1,
        1,
    ]:
        w = np.linalg.norm(b - a)
        if 5.15 < w < 5.22 and b[0] < a[0] and c[2] - a[2] > 9:
            t = (b - a) / w
            return a, b, c[2], w, np.array([t, [t[1], -t[0], 0], [0, 0, 1]])
    raise ValueError(row["id"])


def translate(tri, src, dst):
    """Rebase the gable to the neighbour's actual wall, eave and reveal."""
    a, _, e, w, basis = src
    b, _, z, width, out = dst
    local = (tri - [*a[:2], e]) @ basis.T
    local[:, :, 0] *= width / w
    local[:, :, 1] += 0.29
    return local @ out + [*b[:2], z]


def surround(m, x, z, r, depth, full=False):
    for j in range(32 if full else 16):
        p = []
        for i, d in [(j, r + 0.1), (j + 1, r + 0.1), (j + 1, r), (j, r)]:
            angle = i * math.pi / 16
            p.append((x + d * math.cos(angle), -depth, z + d * math.sin(angle)))
        m.poly(p, CAST, "stone")


def upper(m, wall, gabled):
    a, b, e, w, _ = wall
    orient(m, a, b)
    step = (e - a[2]) / 4
    base = e - 0.98 * step
    # Back the replacement lights just clear of the previous sills and mullions.
    face = 0.316 if gabled else 0.211
    top = e + 0.011 if gabled else e - 0.168
    m.box(w / 2, -face / 2, base, w - 0.008, face, top - base, BUFF, "buff")
    if gabled:
        surround(m, w / 2, e + 0.52, 0.293, 0.38, True)
    for sign in [-1, 1]:
        x = w * (0.5 + 0.23 * sign)
        width = 1.12 if gabled else 0.415 * w
        z = base + (0.34 if gabled else 0.59)
        h = top - z - (0.046 if gabled else 0.062)
        d = face + 0.017
        strip(m, x, z, width, h, d, IVORY)
        border = CAST if gabled else IVORY
        for side in [-1, 1]:
            m.box(
                x + side * (width / 2 + 0.048),
                -d,
                z - 0.062,
                0.1,
                0.118,
                h + 0.062,
                border,
                "paint",
            )
        m.box(x, -d, z - 0.112, width + 0.24, 0.189, 0.113, CAST, "stone")
        strip(m, x, z + 0.047, width - 0.083, h - 0.093, d + 0.01, PANE, "glass")
        strip(m, x, z + 0.019, 0.045, h - 0.056, d + 0.021, WHITE)
        if gabled:
            strip(m, x, z + h / 2 - 0.03, width, 0.059, d + 0.026, WHITE)
            r = width / 2
            arc = [
                (
                    x + r * math.cos(i * math.pi / 16),
                    -d - 0.01,
                    top + r * math.sin(i * math.pi / 16),
                )
                for i in range(17)
            ]
            m.poly(arc, PANE, "glass")
            surround(m, x, top, r, d + 0.056)
            strip(m, x, top, 0.047, r, d + 0.03, DARK)
            strip(m, x, top - 0.018, width, 0.04, d + 0.033, DARK)
    m.angles = [0]


@lru_cache(maxsize=1)
def _layers():
    for name, digest in [("model.glb", MODEL), ("report.json", REPORT)]:
        with (V2 / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Requires original v2 {name}")
    scene = trimesh.load_scene(V2 / "model.glb", process=False)
    rows = {
        b["id"]: b for b in json.loads((V2 / "report.json").read_bytes())["buildings"]
    }
    removed = []
    layers = {}
    for src, dst in PAIRS:
        origin = frame(scene, rows[src])
        target = frame(scene, rows[dst])
        if np.linalg.norm(origin[1][:2] - target[0][:2]) > 0.01:
            raise ValueError("Expected adjoining walls")
        layers[src] = Geometry()
        layers[dst] = Geometry()
        upper(layers[src], origin, False)
        upper(layers[dst], target, True)
        # v2 emits the front pediment last, after a complete unbroken wall.
        # Prism (8), two barges (2 x 12), roundel (60).
        for role, count in [("Masonry", 8), ("Joinery", 84)]:
            mesh = scene.geometry[role]
            start, end = rows[src]["faces"][role]
            tri = mesh.triangles[end - count : end, :, [0, 2, 1]].astype("f")
            tri[:, :, 1] *= -1
            a, _, e, w, basis = origin
            local = (tri - [*a[:2], e]) @ basis.T
            if np.any(local < [-0.04, -0.32, -0.06]) or np.any(
                local > [w + 0.04, 0.15, 1.49]
            ):
                raise ValueError((src, role, start, end))
            for block in (
                [tri] if role == "Masonry" else [tri[:12], tri[12:24], tri[24:]]
            ):
                if not trimesh.Trimesh(
                    block.reshape(-1, 3), np.arange(block.size // 3).reshape(-1, 3)
                ).is_watertight:
                    raise ValueError("Open component")
            removed.append(tri * 100)
            for i, p in enumerate(translate(tri, origin, target)):
                colour, material = (
                    (BUFF, "buff")
                    if role == "Masonry"
                    else ((CAST, "stone") if i < 24 else (DARK, "paint"))
                )
                layers[dst].poly(p, colour, material)
    return np.concatenate(removed), layers


def removals():
    """Exact v2 triangles in ENU centimetres for exclude_empress.subtract_group."""
    return _layers()[0].copy()


def build():
    return _layers()[1]
